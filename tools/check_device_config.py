#!/usr/bin/env python3
"""Static consistency checks for the pinned legacy hanoip source set."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path


PINS = {
    "device/motorola/hanoip": "514e0261a117a0c7e7fa3cc3cd44f80819b0b779",
    "kernel/motorola/sm6150": "6614ece8e4824e8afd19d1365210f787833600d4",
    "hardware/motorola": "605bea09ab9d0a1c5ca6a0757d210461f0da185c",
}
REQUIRED_KERNEL_CONFIGS = (
    "vendor/sdmsteppe-perf_defconfig",
    "vendor/ext_config/moto-sdmsteppe.config",
    "vendor/ext_config/moto-sdmmagpie-hanoip.config",
    "vendor/debugfs.config",
    "vendor/ext_config/lineage-moto-sdmsteppe.config",
)


class Audit:
    def __init__(self, root: Path) -> None:
        self.root = root.resolve()
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.passed = 0

    def check(self, condition: bool, ok: str, problem: str) -> None:
        if condition:
            self.passed += 1
            print(f"PASS: {ok}")
        else:
            self.errors.append(problem)
            print(f"ERROR: {problem}")

    def warn(self, message: str) -> None:
        self.warnings.append(message)
        print(f"WARN: {message}")

    def git(self, *args: str) -> str | None:
        try:
            return subprocess.check_output(
                ["git", "-C", str(self.root), *args],
                stderr=subprocess.DEVNULL,
                text=True,
            ).strip()
        except (OSError, subprocess.CalledProcessError):
            return None

    def run(self) -> int:
        print("hanoip static configuration audit (not a build or compatibility test)")
        modules = self.root / ".gitmodules"
        self.check(modules.is_file(), ".gitmodules exists", "missing .gitmodules")
        git_root = self.git("rev-parse", "--show-toplevel")
        self.check(git_root is not None, "repository Git metadata is available",
                   "not a Git checkout; cannot verify submodule gitlinks")

        for rel, expected in PINS.items():
            path = self.root / rel
            self.check(path.is_dir() and any(path.iterdir()), f"{rel} is materialized",
                       f"missing or uninitialized submodule: {rel}")
            if path.is_dir() and (path / ".git").exists():
                actual = self.git("-C", str(path), "rev-parse", "HEAD")
                self.check(actual == expected, f"{rel} is at pinned revision {expected[:12]}",
                           f"{rel} HEAD is {actual or 'unavailable'}, expected {expected}")
            elif path.is_dir() and any(path.iterdir()):
                self.warn(f"{rel} has files but no detectable submodule .git metadata; pin not verified")

        device = self.root / "device/motorola/hanoip"
        board = device / "BoardConfig.mk"
        products = device / "AndroidProducts.mk"
        soong = device / "Android.bp"
        makefile = device / "Android.mk"
        product = device / "lineage_hanoip.mk"
        device_mk = device / "device.mk"
        for path in (board, products, soong, makefile, product, device_mk):
            self.check(path.is_file(), f"{path.relative_to(self.root)} exists",
                       f"missing required upstream device file: {path.relative_to(self.root)}")
        if not all(p.is_file() for p in (board, products, product, device_mk)):
            return self.summary()

        board_text = board.read_text(encoding="utf-8", errors="replace")
        product_text = product.read_text(encoding="utf-8", errors="replace")
        products_text = products.read_text(encoding="utf-8", errors="replace")
        device_text = device_mk.read_text(encoding="utf-8", errors="replace")
        soong_text = soong.read_text(encoding="utf-8", errors="replace")

        self.check("TARGET_BOARD_PLATFORM := sm6150" in board_text,
                   "platform declaration is sm6150", "unexpected TARGET_BOARD_PLATFORM")
        self.check("TARGET_ARCH := arm64" in board_text and "TARGET_CPU_ABI := arm64-v8a" in board_text,
                   "primary architecture/ABI declarations are arm64", "arm64 architecture/ABI mismatch")
        self.check("PRODUCT_DEVICE := hanoip" in product_text,
                   "PRODUCT_DEVICE is hanoip", "product identifier does not target hanoip")
        self.check("PRODUCT_NAME := lineage_hanoip" in product_text,
                   "legacy upstream product identifier is lineage_hanoip",
                   "upstream product identifier differs from audited source")
        self.check("lineage_hanoip.mk" in products_text,
                   "AndroidProducts.mk exports the audited product makefile",
                   "AndroidProducts.mk does not reference lineage_hanoip.mk")
        self.warn("No HakiHyperOS product is defined: Android 16 base, donor, and matching dependencies are not verified")

        kernel_match = re.search(r"^TARGET_KERNEL_SOURCE\s*:=\s*(\S+)", board_text, re.M)
        kernel_rel = kernel_match.group(1) if kernel_match else ""
        kernel_dir = self.root / kernel_rel if kernel_rel else self.root / "__missing_kernel__"
        self.check(bool(kernel_match) and kernel_rel == "kernel/motorola/sm6150",
                   "TARGET_KERNEL_SOURCE points to pinned SM6150 kernel",
                   "missing or unexpected TARGET_KERNEL_SOURCE")
        self.check(kernel_dir.is_dir(), f"kernel source exists at {kernel_rel or '(unset)'}",
                   f"kernel source directory missing: {kernel_rel or '(unset)'}")
        for cfg in REQUIRED_KERNEL_CONFIGS:
            self.check((kernel_dir / "arch/arm64/configs" / cfg).is_file(),
                       f"kernel config exists: {cfg}", f"missing kernel config: {cfg}")

        referenced = set()
        for text in (board_text, device_text, product_text):
            references = [m.group(1) for m in re.finditer(r"^\s*include\s+([^\n#]+)", text, re.M)]
            references += [m.group(1) for m in re.finditer(
                r"\$\(call\s+inherit-product,\s*([^\s)]+)", text)]
            for target in references:
                target = target.strip().rstrip("\\").strip()
                target = target.replace("$(DEVICE_PATH)", "device/motorola/hanoip")
                target = target.replace("$(LOCAL_PATH)", "device/motorola/hanoip")
                if "$" not in target and target and not target.startswith("//"):
                    referenced.add(target)
        for rel in sorted(referenced):
            if rel.startswith("device/motorola/hanoip/"):
                self.check((self.root / rel).is_file(), f"referenced file exists: {rel}",
                           f"missing referenced device file: {rel}")
            elif rel.startswith("vendor/") or rel.startswith("hardware/") or rel.startswith("kernel/"):
                self.check((self.root / rel).exists(), f"referenced dependency exists: {rel}",
                           f"missing referenced dependency: {rel}")
            # Android platform variables and framework paths are resolved only in a full source tree.

        imports_match = re.search(r"imports\s*:\s*\[(.*?)\]", soong_text, re.S)
        if imports_match:
            imports = re.findall(r'"([^"]+)"', imports_match.group(1))
            for rel in imports:
                self.check((self.root / rel).is_dir(), f"Soong namespace import exists: {rel}",
                           f"missing Soong namespace dependency: {rel}")
        else:
            self.warn("Soong namespace imports could not be parsed")

        fstab = device / "rootdir/etc/fstab.qcom"
        self.check(fstab.is_file(), "upstream fstab exists", "missing rootdir/etc/fstab.qcom")
        if fstab.is_file():
            fstab_text = fstab.read_text(encoding="utf-8", errors="replace")
            logical = set(re.findall(r"^(system|system_ext|product|vendor)\s+", fstab_text, re.M))
            self.check(logical == {"system", "system_ext", "product", "vendor"},
                       "fstab declares expected logical mount names",
                       f"logical fstab set is {sorted(logical)}")

        size = re.search(r"^BOARD_SUPER_PARTITION_SIZE\s*:=\s*(\d+)", board_text, re.M)
        group = re.search(r"^BOARD_MOT_DYNAMIC_PARTITIONS_SIZE\s*:=\s*(\d+)", board_text, re.M)
        if size and group:
            self.check(int(group.group(1)) <= int(size.group(1)),
                       "declared dynamic group does not exceed declared super size",
                       "dynamic partition group exceeds declared super size")
        else:
            self.warn("super/group sizes could not be parsed; partition declarations were not checked")
        self.warn("Partition numbers and fstab entries are upstream declarations, not XT2135-2 readback validation")
        self.warn("This audit cannot resolve Android make variables, VINTF, SELinux, vendor interfaces, or buildability")
        return self.summary()

    def summary(self) -> int:
        print(f"\nStatic checks passed: {self.passed}; errors: {len(self.errors)}; warnings: {len(self.warnings)}")
        print("No Android build, image validation, device query, or compatibility test was performed.")
        return 1 if self.errors else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    return Audit(args.root).run()


if __name__ == "__main__":
    sys.exit(main())

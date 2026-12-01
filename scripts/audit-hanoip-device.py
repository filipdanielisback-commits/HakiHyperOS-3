#!/usr/bin/env python3
"""Create a cautious Markdown review from collect-hanoip-device-info.sh output."""

from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


EXPECTED_FILES = {
    "metadata": "audit-metadata.txt",
    "properties": "device-properties.txt",
    "kernel": "kernel.txt",
    "verified_boot": "verified-boot.txt",
    "boot_slot": "boot-slot.txt",
    "partitions": "partitions.txt",
    "vintf": "vintf.txt",
    "dynamic_partitions": "dynamic-partitions.txt",
}

PROPERTY_FIELDS = {
    "Model": ("ro.product.model",),
    "Device codename": ("ro.product.device", "ro.product.vendor.device"),
    "Android release": ("ro.build.version.release",),
    "SDK level": ("ro.build.version.sdk",),
    "Build fingerprint": ("ro.build.fingerprint",),
    "Security patch": ("ro.build.version.security_patch",),
    "Primary ABI": ("ro.product.cpu.abi",),
    "ABI list": ("ro.product.cpu.abilist",),
    "Board platform": ("ro.board.platform",),
    "Hardware property": ("ro.hardware", "ro.boot.hardware"),
    "Verified Boot state": ("ro.boot.verifiedbootstate",),
    "VBMeta device state": ("ro.boot.vbmeta.device_state",),
    "Bootloader lock property": ("ro.boot.flash.locked",),
    "Boot slot": ("ro.boot.slot_suffix", "ro.boot.slot"),
    "Vendor SDK": ("ro.vendor.build.version.sdk",),
    "Vendor API level": ("ro.vendor.api_level",),
    "VNDK version": ("ro.vndk.version", "ro.product.vndk.version"),
    "First API level": ("ro.product.first_api_level", "ro.board.first_api_level"),
}

UPSTREAM_DECLARATIONS = [
    "Device tree: `motorola-sm6150-devs/device_motorola_hanoip` at `514e0261a117a0c7e7fa3cc3d44f80819b0b779` (LineageOS 20-era source).",
    "Kernel: `sm6150-motorola/android_kernel_motorola_sm6150` at `6614ece8e4824e8afd19d1365210f787833600d4`; its Makefile declares Linux 4.14.190.",
    "The pinned device BoardConfig requests `vendor/ext_config/lineage-moto-sdmsteppe.config`, absent from that pinned kernel tree.",
    "The device tree declares boot header v3, DTB in boot, separate DTBO, recovery-as-boot, AVB, A/B and dynamic partitions. These are source declarations, not XT2135-2 readback evidence.",
    "LineageOS 23.2 is the Android 16 base candidate; manifest commit `84e40f4b7f32360505019b1fc468392766e5003c`. Device/vendor compatibility has not been established.",
]


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def parse_properties(text: str) -> dict[str, str]:
    values: dict[str, str] = {}
    for line in text.splitlines():
        if not line or line.lstrip().startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip()
    return values


def pick_value(properties: dict[str, str], keys: tuple[str, ...]) -> str | None:
    for key in keys:
        value = properties.get(key, "")
        if value and value.upper() != "UNAVAILABLE":
            return value
    return None


def usable_file(path: Path) -> bool:
    text = read_text(path).strip()
    if not text:
        return False
    evidence = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
        and not line.lstrip().startswith("#")
        and not line.lstrip().startswith("## ")
        and not line.lstrip().startswith("### ")
    ]
    for line in evidence:
        value = line.split("=", 1)[-1].strip() if "=" in line else line
        if not line.upper().startswith("UNAVAILABLE") and value.upper() != "UNAVAILABLE":
            return True
    return False


def summarize_vintf(text: str) -> list[str]:
    summaries: list[str] = []
    parts = re.split(r"^### (.+)$", text, flags=re.MULTILINE)
    for index in range(1, len(parts), 2):
        label = parts[index].strip()
        xml_text = parts[index + 1].strip() if index + 1 < len(parts) else ""
        start = xml_text.find("<")
        if start < 0:
            continue
        try:
            root = ET.fromstring(xml_text[start:])
        except ET.ParseError:
            summaries.append(f"`{Path(label).name}`: XML was collected but could not be parsed by this summary tool.")
            continue
        level = root.attrib.get("target-level") or root.attrib.get("level") or "not declared at root"
        hals = sorted({node.findtext("name", default="").strip() for node in root.findall(".//hal") if node.findtext("name", default="").strip()})
        shown = ", ".join(f"`{name}`" for name in hals[:30]) or "none listed"
        if len(hals) > 30:
            shown += f" (+{len(hals) - 30} more)"
        summaries.append(f"`{Path(label).name}`: root `{root.tag}`, target/level `{level}`, HAL names: {shown}.")
    return summaries


def markdown_value(value: str | None) -> str:
    if value is None:
        return "Unavailable in the collected files"
    return value.replace("|", "\\|").replace("\r", " ").replace("\n", " ")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audit_directory", type=Path, help="directory created by collect-hanoip-device-info.sh")
    parser.add_argument("--output", type=Path, help="report path (default: <audit_directory>/device-audit-report.md)")
    args = parser.parse_args()

    audit_dir = args.audit_directory.expanduser().resolve()
    if not audit_dir.is_dir():
        print(f"ERROR: audit directory does not exist: {audit_dir}", file=sys.stderr)
        return 2
    if not (audit_dir / EXPECTED_FILES["metadata"]).is_file():
        print("ERROR: audit-metadata.txt is missing; this does not look like collector output.", file=sys.stderr)
        return 2

    contents = {name: read_text(audit_dir / filename) for name, filename in EXPECTED_FILES.items()}
    properties = parse_properties(contents["properties"])
    missing_files = [filename for name, filename in EXPECTED_FILES.items() if name != "metadata" and not (audit_dir / filename).is_file()]
    fields = [(label, pick_value(properties, keys)) for label, keys in PROPERTY_FIELDS.items()]
    missing_fields = [label for label, value in fields if value is None]
    kernel_lines = [line.strip() for line in contents["kernel"].splitlines()
                    if line.strip() and not line.lstrip().startswith("#")]
    kernel_value = kernel_lines[-1] if kernel_lines else ""
    if not kernel_value or kernel_value.upper().startswith("UNAVAILABLE") or kernel_value.startswith("#"):
        kernel_value = None

    findings: list[str] = []
    codename = pick_value(properties, ("ro.product.device", "ro.product.vendor.device"))
    if codename and codename.lower() != "hanoip":
        findings.append(f"Collected codename `{codename}` differs from the expected `hanoip`; confirm the exact device before using this evidence.")
    if kernel_value and re.match(r"^4\.14(?:\.|$)", kernel_value):
        findings.append("The collected kernel is from the 4.14 series. This is a compatibility risk for the Android 16 bring-up, not proof of incompatibility.")
    if not usable_file(audit_dir / EXPECTED_FILES["vintf"]):
        findings.append("No readable VINTF XML was collected. Android 16 HAL/FCM compatibility cannot be assessed from this audit.")
    if not usable_file(audit_dir / EXPECTED_FILES["dynamic_partitions"]):
        findings.append("Dynamic partition metadata is unavailable. The upstream partition declarations still need comparison with device evidence.")
    if not usable_file(audit_dir / EXPECTED_FILES["partitions"]):
        findings.append("Read-only partition metadata is unavailable; upstream partition sizes and layout remain unverified.")
    if not usable_file(audit_dir / EXPECTED_FILES["verified_boot"]):
        findings.append("Verified Boot/AVB properties were not readable; boot-chain compatibility remains unverified.")
    if not usable_file(audit_dir / EXPECTED_FILES["boot_slot"]):
        findings.append("Boot-slot metadata was not readable; the upstream A/B declaration remains unverified.")
    if not pick_value(properties, ("ro.vendor.build.version.sdk", "ro.vendor.api_level")):
        findings.append("Vendor API/SDK properties are missing; vendor interface age cannot be established from this capture.")
    vintf_summaries = summarize_vintf(contents["vintf"])
    findings.append("The pinned BoardConfig references a kernel config fragment absent from the pinned kernel tree; this upstream mismatch is confirmed independently of device data.")
    findings.append("No compatibility checker, Android build, boot test, or hardware feature test is performed by this report generator.")

    metadata = parse_properties(contents["metadata"])
    lines = [
        "# Moto G60 (`hanoip`) device evidence review",
        "",
        "This report is generated only from the allowlisted text files in the specified audit directory. Collected values are device evidence as reported by ADB; they do not prove Android 16 compatibility. No personal identifiers are requested by the collector.",
        "",
        "## Capture metadata",
        "",
        f"- Capture name: `{markdown_value(metadata.get('audit_name'))}`",
        f"- Captured at UTC: `{markdown_value(metadata.get('captured_at_utc'))}`",
        f"- Collection mode: `{markdown_value(metadata.get('collection_mode'))}`",
        "- Device serial: not collected",
        "",
        "## Device evidence from ADB",
        "",
        "| Category | Collected value |",
        "| --- | --- |",
    ]
    for label, value in fields:
        lines.append(f"| {label} | {markdown_value(value)} |")
    lines.extend([
        f"| Kernel release | {markdown_value(kernel_value)} |",
        f"| Verified Boot metadata file | {'present' if usable_file(audit_dir / EXPECTED_FILES['verified_boot']) else 'missing or unreadable'} |",
        f"| Boot-slot metadata file | {'present' if usable_file(audit_dir / EXPECTED_FILES['boot_slot']) else 'missing or unreadable'} |",
        f"| Read-only partition metadata file | {'present' if usable_file(audit_dir / EXPECTED_FILES['partitions']) else 'missing or unreadable'} |",
        f"| VINTF XML file | {'present' if usable_file(audit_dir / EXPECTED_FILES['vintf']) else 'missing or unreadable'} |",
        f"| Dynamic-partition metadata file | {'present' if usable_file(audit_dir / EXPECTED_FILES['dynamic_partitions']) else 'missing or unreadable'} |",
        "",
        "## Missing evidence",
        "",
    ])
    if missing_files or missing_fields:
        for item in missing_files:
            lines.append(f"- Expected collector file not found: `{item}`.")
        for item in missing_fields:
            lines.append(f"- Property category unavailable: {item}.")
    else:
        lines.append("- All expected collector files and listed property categories were present. This is a completeness check only.")
    lines.extend(["", "## VINTF XML summary (not a compatibility verdict)", ""])
    if vintf_summaries:
        lines.extend(f"- {item}" for item in vintf_summaries)
    else:
        lines.append("- No parseable VINTF XML was present in the collected file.")
    lines.extend([
        "",
        "## Upstream source declarations — not device evidence",
        "",
    ])
    lines.extend(f"- {item}" for item in UPSTREAM_DECLARATIONS)
    lines.extend([
        "",
        "## Possible Android 16 blockers to investigate",
        "",
    ])
    lines.extend(f"- {item}" for item in findings)
    lines.extend([
        "",
        "## Review status",
        "",
        "This is a preparation tool, not a VINTF/FCM compatibility verdict. Compare the captured vendor SDK, VINTF XML, AVB/slot, partition and kernel evidence against the selected Android 16 manifest and the pinned upstream declarations. Resolve missing values from authorized XT2135-2 sources; do not infer them from this report.",
        "",
    ])

    output = args.output.expanduser().resolve() if args.output else audit_dir / "device-audit-report.md"
    try:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text("\n".join(lines), encoding="utf-8")
    except OSError as exc:
        print(f"ERROR: could not write report: {exc}", file=sys.stderr)
        return 1
    print(f"Wrote review report: {output}")
    print(f"Missing property categories: {len(missing_fields)}; missing collector files: {len(missing_files)}")
    print("This report does not claim compatibility or a completed hardware audit.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

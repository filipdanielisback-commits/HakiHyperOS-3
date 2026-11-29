#!/usr/bin/env python3
"""Read-only donor package inventory. Never extracts or executes archive contents."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import tarfile
import zipfile
from pathlib import Path

MAX_MEMBERS = 100_000
MAX_METADATA_BYTES = 2 * 1024 * 1024
ZIP_METADATA_NAMES = {
    "META-INF/com/android/metadata",
    "META-INF/com/google/android/metadata",
    "META/misc_info.txt",
    "build.prop",
    "system/build.prop",
    "system/system/build.prop",
    "system_ext/build.prop",
    "system/system_ext/build.prop",
    "vendor/build.prop",
    "product/build.prop",
}
BUILD_KEYS = {
    "ro.build.version.release",
    "ro.build.version.sdk",
    "ro.build.version.security_patch",
    "ro.build.version.incremental",
    "ro.build.fingerprint",
    "ro.build.product",
    "ro.product.device",
    "ro.product.name",
    "ro.product.cpu.abilist",
    "ro.vendor.build.version.sdk",
    "ro.vendor.build.version.release",
    "pre-build",
    "pre-build-incremental",
    "post-build",
    "post-build-incremental",
    "ota-type",
    "ab_update",
    "use_dynamic_partitions",
    "super_partition_size",
    "dynamic_partition_list",
    "avb_enable",
    "board",
    "platform_version",
    "vendor_api_level",
}
PARTITION_NAME = re.compile(
    r"(?:^|/)(?:boot|init_boot|vendor_boot|dtbo|system|system_ext|product|vendor|odm|super|vbmeta|recovery|vendor_dlkm|odm_dlkm)(?:_[ab])?\.img$",
    re.IGNORECASE,
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(4 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def format_hint(path: Path, head: bytes) -> str:
    if head.startswith(b"PK\x03\x04") or head.startswith(b"PK\x05\x06"):
        return "ZIP-family archive (also used by OTA ZIPs and APKs)"
    if head.startswith(b"\x1f\x8b"):
        return "gzip stream (often .tar.gz/.tgz; inspect archive listing)"
    if head.startswith(b"\xfd7zXZ\x00"):
        return "XZ stream"
    if head.startswith(b"BZh"):
        return "bzip2 stream"
    if head.startswith(b"7z\xbc\xaf\x27\x1c"):
        return "7-Zip archive"
    if head.startswith(b"Rar!\x1a\x07"):
        return "RAR archive"
    if head.startswith(b"ANDROID!"):
        return "Android boot image header"
    if head.startswith(b"\x3a\xff\x26\xed"):
        return "Android sparse image header"
    if head.startswith(b"AVB0"):
        return "Android Verified Boot vbmeta structure"
    if head.startswith(b"\x7fELF"):
        return "ELF binary"
    if len(head) > 262 and head[257:262] == b"ustar":
        return "tar archive"
    suffix = path.suffix.lower()
    if suffix == ".img":
        return "image file (format not identified from known Android headers)"
    if suffix in {".zip", ".apk", ".ota"}:
        return "ZIP-like extension; archive signature not recognized"
    return f"unrecognized binary/file type (extension {suffix or '[none]'})"


def write_line(handle, value: str) -> None:
    # JSON quoting keeps control characters from archive paths out of terminal output.
    handle.write(json.dumps(value, ensure_ascii=True) + "\n")


def extract_allowed_metadata(archive: zipfile.ZipFile) -> list[str]:
    lines: list[str] = []
    found = False
    for info in archive.infolist():
        if info.filename not in ZIP_METADATA_NAMES or info.file_size > MAX_METADATA_BYTES:
            continue
        found = True
        try:
            raw = archive.read(info)
            text = raw.decode("utf-8", errors="replace")
        except (OSError, RuntimeError, zipfile.BadZipFile) as error:
            lines.append(f"{info.filename}: [could not read metadata: {type(error).__name__}]")
            continue
        lines.append(f"[{info.filename}]")
        for line in text.splitlines():
            if "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            if key in BUILD_KEYS:
                lines.append(f"{key}={value.strip()[:2048]}")
    if not found:
        lines.append("No allowlisted Android build metadata entry was present in the ZIP directory.")
    return lines


def inspect_zip(package: Path, listing: Path, partitions: Path) -> list[str]:
    summary = ["Archive listing: ZIP members; archive data was not extracted."]
    candidate_count = 0
    with zipfile.ZipFile(package, "r") as archive, listing.open("w", encoding="utf-8") as out, partitions.open("w", encoding="utf-8") as image_out:
        infos = archive.infolist()
        for index, info in enumerate(infos):
            if index >= MAX_MEMBERS:
                summary.append(f"Listing stopped at safety limit ({MAX_MEMBERS} entries).")
                break
            write_line(out, info.filename)
            if PARTITION_NAME.search(info.filename) or info.filename.rsplit("/", 1)[-1].lower() == "payload.bin":
                write_line(image_out, info.filename)
                candidate_count += 1
        summary.append(f"ZIP members listed: {min(len(infos), MAX_MEMBERS)}")
        summary.append(f"Partition-image candidates: {candidate_count}")
        summary.append("Android build metadata (allowlisted entries only):")
        summary.extend(extract_allowed_metadata(archive))
    return summary


def inspect_tar(package: Path, listing: Path, partitions: Path) -> list[str]:
    summary = ["Archive listing: tar members; archive data was not extracted."]
    count = 0
    candidate_count = 0
    with tarfile.open(package, mode="r:*") as archive, listing.open("w", encoding="utf-8") as out, partitions.open("w", encoding="utf-8") as image_out:
        for index, member in enumerate(archive):
            if index >= MAX_MEMBERS:
                summary.append(f"Listing stopped at safety limit ({MAX_MEMBERS} entries).")
                break
            write_line(out, member.name)
            count += 1
            if PARTITION_NAME.search(member.name) or member.name.rsplit("/", 1)[-1].lower() == "payload.bin":
                write_line(image_out, member.name)
                candidate_count += 1
    summary.append(f"Tar members listed: {count}")
    summary.append(f"Partition-image candidates: {candidate_count}")
    summary.append("Android build metadata was not read from tar members; nothing was extracted.")
    return summary


def main() -> int:
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    package = args.package.expanduser().resolve(strict=True)
    output_dir = args.output_dir.expanduser().resolve()
    if not package.is_file():
        parser.error("package must be a regular file")
    if package == output_dir or output_dir in package.parents:
        parser.error("choose an output directory separate from the original donor package")
    output_dir.mkdir(parents=True, exist_ok=True)
    listing = output_dir / "archive-list.jsonl"
    partitions = output_dir / "partition-image-candidates.jsonl"
    if listing.exists() or partitions.exists():
        parser.error("refusing to overwrite existing inventory files")

    with package.open("rb") as source:
        head = source.read(4096)
    print(f"Package basename: {package.name}")
    print(f"Package size bytes: {package.stat().st_size}")
    print(f"Package format: {format_hint(package, head)}")
    print(f"SHA-256: {sha256(package)}")
    print("Source handling: read-only; original package was not modified.")

    try:
        if zipfile.is_zipfile(package):
            lines = inspect_zip(package, listing, partitions)
        elif tarfile.is_tarfile(package):
            lines = inspect_tar(package, listing, partitions)
        else:
            listing.write_text("", encoding="utf-8")
            partitions.write_text("", encoding="utf-8")
            lines = ["No ZIP or tar archive listing available for this input.", "Android build metadata is unavailable for this format."]
    except (OSError, tarfile.TarError, zipfile.BadZipFile, EOFError) as error:
        print(f"Archive inspection error: {type(error).__name__}: {error}")
        return 2

    for line in lines:
        print(line)
    print(f"Archive inventory: {listing}")
    print(f"Partition image candidate list: {partitions}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

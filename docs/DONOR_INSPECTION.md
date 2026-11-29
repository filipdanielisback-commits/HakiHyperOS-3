# Donor package inspection

No donor firmware is present or selected. `scripts/inspect-donor.sh` and `tools/donor-inspector/inspect_donor.py` are offline inventory tools; they do not establish compatibility with hanoip.

## Use

```bash
bash scripts/inspect-donor.sh /path/to/authorized/donor-package.zip
```

Optional second argument chooses the output directory. By default reports are written under `work/donor-inspections/<UTC timestamp>/`, ignored by Git and created with private local permissions. The utility computes SHA-256, reports a file-signature/`file(1)` format hint, inventories ZIP and tar member names without extracting, identifies likely Android partition image names, and scans only a fixed allowlist of small ZIP metadata entries for build properties. For `.7z` and `.rar`, the wrapper uses `7z l` list mode when available and saves a separate image-candidate list; it never invokes an extraction command. The Python code never executes or extracts archive members; each metadata entry is capped at 2 MiB. A standalone image or unsupported archive receives a hash/format report and a clear note that deeper metadata is unavailable.

The wrapper reports whether optional tools (`file`, `sha256sum`, `shasum`, `unzip`, `zipinfo`, `tar`, `7z`, `timeout`, `avbtool`, `lpdump`) are installed. Python 3 is required for the bounded ZIP/tar inventory and allowlisted metadata scan. `.7z`/`.rar` list mode is time-limited and skipped if `timeout` is unavailable. The original package is only opened for reading. Outputs are local; do not commit firmware packages, proprietary binaries, extracted images, or reports that expose private source paths.

## Interpretation limits

- ZIP metadata can identify build fields only if the package includes recognized metadata files. Many OTA packages put system contents in `payload.bin`; this tool lists it but does not unpack it.
- Tar listing does not inspect nested archives. Other unsupported formats are identified when possible, but are not extracted or deeply inspected.
- It does not parse dynamic super metadata, AVB chains, sparse images, boot headers, VINTF manifests inside images, or proprietary HAL binaries. Use specialized read-only tools on copies only after selecting the donor and reviewing their behavior.
- A matching Android version or ARM64 ABI would not make Xiaomi vendor, firmware, boot, radio, kernel, DTBO, or vendor_boot images compatible with Motorola hardware.

Record the exact model/region/build, source, SHA-256, Android release/API, partitions, VINTF/FCM, vendor interface, kernel/boot format, licensing, and limitations in the donor notes before considering any system/product component.

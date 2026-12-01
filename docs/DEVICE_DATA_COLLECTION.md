# Device data collection

## Current status

Stage 5A prepares read-only collection for a future authorized Moto G60 XT2135-2 audit. No phone has been connected or queried. The existing general-purpose [`scripts/collect-device-info.sh`](../scripts/collect-device-info.sh) is retained; Stage 5A adds the hanoip-specific [`scripts/collect-hanoip-device-info.sh`](../scripts/collect-hanoip-device-info.sh) and [`scripts/audit-hanoip-device.py`](../scripts/audit-hanoip-device.py).

## Requirements and privacy

Install Android SDK Platform-Tools so `adb` is on `PATH`. Connect only an authorized device over USB. USB debugging must already be enabled; the collector does not enable it, alter settings, run `adb root`, reboot the phone, or write to it. If the device displays a computer authorization prompt, decide yourself whether to trust that computer.

The hanoip collector checks that exactly one authorized device is available, or uses `ANDROID_SERIAL` locally to select among multiple devices. It does not save or print the selected serial. It queries only allowlisted build/device/boot properties, `uname -r`, read-only partition listings, common VINTF XML paths, and `lpdump` when available. It never requests IMEI, serial number, Android ID, accounts, contacts, messages, photos, passwords, keys, personal files, or block contents.

Some properties, VINTF files, block directory listings, or `lpdump` output may be unavailable to the unprivileged shell. The collector reports unavailable data and does not ask for root. Missing output is not evidence that a feature or partition is absent.

## Run later on Linux

From the repository root in Bash:

```bash
bash scripts/collect-hanoip-device-info.sh
python3 scripts/audit-hanoip-device.py work/device-audits/hanoip-device-audit-<UTC timestamp>
```

The collector prints the actual timestamped directory. Pass that directory to the Python tool. If multiple devices are connected, set `ANDROID_SERIAL` in the local shell before running the collector; its value is never written to files. If no authorized device is connected, the script explains what is missing and exits before creating output.

## Run later on Windows

Use a Bash environment such as Git Bash or WSL with Android Platform-Tools available in that same environment. From the repository root:

```bash
bash scripts/collect-hanoip-device-info.sh
python scripts/audit-hanoip-device.py work/device-audits/hanoip-device-audit-<UTC timestamp>
```

Replace the example directory with the exact path printed by the collector. The Python audit tool uses only the Python standard library. PowerShell alone does not run the Bash collector; do not treat Windows command aliases as verified Bash/Python availability.

## Review and interpretation

The report `device-audit-report.md` is written into the audit directory. It separates values reported by the device from pinned upstream source declarations, flags missing information, and summarizes parseable VINTF XML. It does not run `checkvintf`, validate Android 16 compatibility, confirm the exact regional/SKU firmware, or establish that the device boots. Review and redact the report before sharing; fingerprints and partition names can reveal software/build details.

The collector may not access protected VINTF paths or logical partition metadata without elevated privileges, which it intentionally does not request. Full partition maps, image sizes, AVB descriptors, kernel configuration, firmware provenance and HAL behavior still require separate trusted evidence. No physical-device audit, compatibility test, build, image generation, or flash has been performed in Stage 5A.

# Moto G60 device data collection

`scripts/collect-device-info.sh` gathers a small, whitelisted set of read-only Android properties and partition listings. It does not run `adb root`, write to the phone, change settings, read user files, or retrieve IMEI/serial/account identifiers.

## Before using it

Use only a Moto G60 XT2135-2 that you own or are authorized to inspect. Install Android platform-tools on the computer. On the phone, use the existing USB debugging setting if it is already enabled. If the phone asks whether to authorize this computer, review the prompt and authorize only if you trust the computer. The script will not enable USB debugging or alter settings. Connect over USB; it does not use `adb connect` or network ADB.

## Run

```bash
bash scripts/collect-device-info.sh
```

The default report is written under `work/device-info/<UTC timestamp>/device-info.txt`, which is ignored by Git. Supply a destination directory as the first argument to choose another local location. For multiple connected devices, set `ANDROID_SERIAL` to the device you intend to inspect; its value is used only for ADB selection and is not saved in the report.

The script requires exactly one authorized connected device unless `ANDROID_SERIAL` selects one. It records a property allowlist (model/device/codename, OS release/API, security patch, build fingerprint/ID, ABI, board platform, hardware and slot suffix), `uname -r`, `/proc/partitions`, and directory listings of common by-name/mapper paths where Android grants read access. An inaccessible partition path is reported as unavailable; the script will not request elevated access.

## Privacy and safe sharing

The report includes a build fingerprint and local partition names. Review it before sharing publicly. It intentionally does not query device serial, IMEI, IMSI, Android ID, phone numbers, account properties, passwords, keys, contacts, messages, or file contents. Keep reports local unless you choose to share them.

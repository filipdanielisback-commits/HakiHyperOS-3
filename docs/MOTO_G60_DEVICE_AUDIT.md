# Moto G60 device audit preparation (Stage 5A)

**Status: preparation only. No phone was connected, queried, or audited.** Stage 5A provides a privacy-limited ADB collector and a local report generator for a later, authorized Stage 5B audit. It does not build or validate an Android ROM.

## Tools

- [`scripts/collect-hanoip-device-info.sh`](../scripts/collect-hanoip-device-info.sh) collects an explicit allowlist of Android properties and read-only metadata. It does not run `adb root`, change device settings, read user files, or read partition contents.
- [`scripts/audit-hanoip-device.py`](../scripts/audit-hanoip-device.py) reviews only the collector's text output. It identifies missing evidence and possible investigation areas; it is not a VINTF checker or compatibility verdict.
- Collection output defaults to `work/device-audits/`, which is local audit data and must not be committed. Review reports before sharing because build fingerprints and partition names can reveal device/build details.

## Evidence categories

| Category | Meaning and limits |
| --- | --- |
| Model/codename | Values exposed through selected product properties. They do not alone prove XT2135-2 SKU or region. |
| Android release/SDK/fingerprint/patch | Current software identity reported by Android. A fingerprint is not a unique personal identifier, but should be reviewed before sharing. |
| ABI/platform/kernel | Runtime architecture and kernel release, not a full kernel config or source identity. |
| Verified Boot/AVB and slot | Readable boot properties only; absent properties do not establish AVB state or partition scheme. |
| Partition metadata | `/proc/partitions` and directory listings only. No block data, GPT dump, image, or size verification is collected. Access may be denied. |
| VINTF | XML from common system/vendor/odm paths where shell access permits. This does not run framework/vendor matrix matching. |
| Dynamic partitions | Output from `lpdump` only if installed and readable. It may be unavailable on a production build. |

## Stage 4 source findings (not device readback)

The pinned device tree is a LineageOS 20-era source at `514e0261a117a0c7e7fa3cc3d44f80819b0b779`; the pinned SM6150 kernel is `6614ece8e4824e8afd19d1365210f787833600d4` and declares Linux 4.14.190. The device `BoardConfig.mk` refers to `vendor/ext_config/lineage-moto-sdmsteppe.config`, which is absent from that pinned kernel tree. The device source declares boot header v3, DTB in boot, separate DTBO, recovery-as-boot, AVB, A/B and dynamic partitions; these are source declarations, not verified XT2135-2 facts. See [UPSTREAM_AUDIT](UPSTREAM_AUDIT.md) and [ANDROID16_FOUNDATION](ANDROID16_FOUNDATION.md).

The Android 16 candidate remains LineageOS 23.2. The 4.14 kernel age, missing config reference, old vendor interface assumptions, absent device VINTF evidence, VNDK/linker changes, SELinux policy compatibility, and unverified boot/partition arrangement are open risks. None is resolved by this preparation stage.

## Stage 5B checklist

1. Use an authorized XT2135-2 and a trusted host with USB debugging already enabled; do not enable or change settings as part of this tool.
2. Run the collector using the instructions in [DEVICE_DATA_COLLECTION](DEVICE_DATA_COLLECTION.md).
3. Review the generated Markdown report and its source-versus-device-evidence distinction.
4. Confirm model/SKU/region from independent authorized records; redact build fingerprint and any locally identifying context before sharing.
5. Compare actual vendor VINTF and partition evidence against the selected Android 16 source after a valid build environment and source checkout are available.

No bootloader unlock, reboot, flash, image extraction, partition modification, or hardware feature test is part of Stage 5A or this collector.

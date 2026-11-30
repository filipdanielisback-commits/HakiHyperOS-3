# Upstream source audit

Audit performed against the GitHub submodule gitlinks in HakiHyperOS-3 and the exact referenced upstream commits. The local task workspace does not contain materialized submodule directories; GitHub's API was used to inspect the pinned commits, branch refs, trees, and source files. No source was built.

## Pinned inputs

| Project path | Upstream / branch | Exact pinned commit | Finding |
| --- | --- | --- | --- |
| `device/motorola/hanoip` | [motorola-sm6150-devs/device_motorola_hanoip, `lineage-20`](https://github.com/motorola-sm6150-devs/device_motorola_hanoip/tree/lineage-20) | `514e0261a117a0c7e7fa3cc3cd44f80819b0b779` | Shared Moto G40 Fusion/G60 device tree; product is `lineage_hanoip`; Android 13-era LineageOS 20 tree with Android 12 Moto build fingerprint |
| `kernel/motorola/sm6150` | [sm6150-motorola/android_kernel_motorola_sm6150, `lineage-20`](https://github.com/sm6150-motorola/android_kernel_motorola_sm6150/tree/lineage-20) | `6614ece8e4824e8afd19d1365210f787833600d4` | Community kernel fork; top-level Makefile says Linux 4.14.190; not verified as an official Motorola source release |
| `hardware/motorola` | [moto-common/android_hardware_motorola, `13`](https://github.com/moto-common/android_hardware_motorola/tree/13) | `605bea09ab9d0a1c5ca6a0757d210461f0da185c` | Motorola custom hardware packages for the Android 13-era tree; this is not a device vendor-blobs repository |

The branch names above are the branch refs observed pointing to the exact gitlink commits. A gitlink pins a commit, so future branch movement does not change the project revision.

## Device configuration evidence

Inspected upstream `BoardConfig.mk`, `device.mk`, `lineage_hanoip.mk`, `lineage.dependencies`, `modules.load`, and `rootdir/etc/fstab.qcom` path presence.

- SoC platform `sm6150`; primary ABI `arm64-v8a`, secondary ABI `armeabi-v7a`; CPU variants A76/A55; display density 440.
- Kernel build asks for `vendor/sdmsteppe-perf_defconfig`, Moto SM6150 and hanoip config fragments, and points at `kernel/motorola/sm6150`.
- Boot config declares boot header v3, 4 KiB pages, DTB in boot and a separate DTBO; it declares recovery-as-boot, AVB, metadata, and dynamic partitions.
- Its `fstab.qcom` declares read-only, slot-selected logical `system`, `system_ext`, `product`, and `vendor` mounts with AVB; a metadata partition; encrypted F2FS userdata; and separate bluetooth, dsp, fsg, modem, persist and prodpersist mounts. These are upstream fstab declarations, **not verified XT2135-2 readbacks**.
- The reference tree declares a 10,804,527,104-byte `super` size and 64 MiB boot/vendor_boot plus 24 MiB DTBO sizes. These are upstream build declarations, **not verified XT2135-2 readbacks**.
- Product makefile embeds Moto Android 12 fingerprint `hanoip_retail-user 12 S2RI32.32-20-9-9-2...`; it also declares `BOARD_SHIPPING_API_LEVEL := 30`, `PRODUCT_SHIPPING_API_LEVEL := 30`, and VNDK 30. Android 12 is API 31 in AOSP's version table; API/shipping 30 and VNDK 30 must not be described as Android 12/API 31. The target device's current vendor image metadata remains uncollected.
- `lineage.dependencies` explicitly lists `android_hardware_motorola` at `hardware/motorola`. The makefiles additionally require Qualcomm boot-control/device interface sources and `vendor/lineage` build sources from that source branch.
- Product and board makefiles include three absent local proprietary output paths: `vendor/motorola/hanoip`, `vendor/motorola/hanoip-firmware`, and `vendor/motorola/hanoip-vendor`. The device tree has `extract-files.sh` and `proprietary-files.txt`, but no blobs were copied into this project.
- The audited device-tree file list has no device-tree VINTF manifest XML. The exact manifest and HAL declarations therefore need to come from the authorized Moto vendor firmware and device readback.
- The tree includes a test AVB key path (`external/avb/test/data/testkey_rsa4096.pem`). This is a build reference, not a validated production signing configuration.

## Kernel configuration and scope

The 4.14.190 kernel tree contains the named `sdmsteppe` config family required by `BoardConfig.mk`. The device tree's `modules.load` includes Qualcomm audio DSP/codecs, QCA WLAN, FPC fingerprint, Ilitek touch, SAR, sensors and adaptive charging modules. The tree also declares module aliases for audio and WLAN. Exact final `.config`, built module set, boot image pairing, module signatures, source-to-stock correspondence, and hardware operation still require a real kernel build and target-device evidence.

## Other required sources and gaps

- AOSP/Lineage Android platform source and its matching manifest are not present.
- A device-specific Motorola vendor blob output and the firmware blob outputs above are absent and must be extracted locally from authorized XT2135-2 stock firmware/device data.
- `hardware/qcom-caf/bootctrl`, `device/qcom/sepolicy_vndr-legacy-um`, `vendor/lineage/config`, and other branch-matched platform dependencies are referenced by the legacy tree; the needed exact revisions must be resolved in the selected Android source manifest.
- No Android 16 hanoip device tree, kernel adaptation, VINTF manifest/matrix result, sepolicy build result, or successful product build was found in this audit.

## Android 16 conclusion

The pinned sources are a useful Android 13-era baseline for device-specific facts and extraction lists. They are **not proven adaptable to Android 16**. The existing kernel is 4.14.190, while modern Android GKI/KMI branches use much newer kernels; this raises substantial driver and module work but alone does not prove impossibility. The vendor API, FCM target, HAL inventory, VNDK compatibility, sepolicy mapping and boot chain need audit from the actual XT2135-2 images before an adaptation path can be selected. No compatibility claim is made.

## Stage 3 file-level review

This stage re-read the pinned device files and the matching kernel `lineage-20` branch through the GitHub source API. The local workspace has no submodule worktrees, so the upstream files were reviewed remotely and were not edited.

- [`BoardConfig.mk` at the pinned commit](https://github.com/motorola-sm6150-devs/device_motorola_hanoip/blob/514e0261a117a0c7e7fa3cc3cd44f80819b0b779/BoardConfig.mk) sets SM6150, arm64 plus 32-bit secondary ABI, boot header 3, a DTB in boot, separate DTBO, recovery-as-boot, ext4 logical images, and the named kernel config fragments. Its vendor BoardConfig includes require three extracted Motorola output trees.
- [`device.mk`](https://github.com/motorola-sm6150-devs/device_motorola_hanoip/blob/514e0261a117a0c7e7fa3cc3cd44f80819b0b779/device.mk) directly inherits `vendor/motorola/hanoip/hanoip-vendor.mk`, uses the branch's virtual A/B/update packages and Lineage-era overlays/packages, and selects VNDK 30. These are branch configuration facts, not a verified modern port.
- [`AndroidProducts.mk`](https://github.com/motorola-sm6150-devs/device_motorola_hanoip/blob/514e0261a117a0c7e7fa3cc3cd44f80819b0b779/AndroidProducts.mk) exports only `lineage_hanoip` lunch variants. [`lineage_hanoip.mk`](https://github.com/motorola-sm6150-devs/device_motorola_hanoip/blob/514e0261a117a0c7e7fa3cc3cd44f80819b0b779/lineage_hanoip.mk) inherits Lineage common phone configuration. A HakiHyperOS target cannot safely inherit that product as though it were AOSP or an Android 16 base.
- [`Android.bp`](https://github.com/motorola-sm6150-devs/device_motorola_hanoip/blob/lineage-20/Android.bp) defines Soong imports for `hardware/motorola` and `hardware/qcom-caf/bootctrl`. `lineage.dependencies` explicitly declares `hardware/motorola`; the boot-control path and additional Lineage/Qualcomm vendor policy sources must be pinned through the chosen platform manifest.
- [`fstab.qcom`](https://github.com/motorola-sm6150-devs/device_motorola_hanoip/blob/514e0261a117a0c7e7fa3cc3cd44f80819b0b779/rootdir/etc/fstab.qcom) declares logical system, system_ext, product and vendor mounts, AVB options, metadata, F2FS userdata encryption and separate firmware-related mounts. Values still require XT2135-2 stock/readback confirmation.
- The pinned kernel source [`Makefile`](https://github.com/sm6150-motorola/android_kernel_motorola_sm6150/blob/6614ece8e4824e8afd19d1365210f787833600d4/Makefile) identifies Linux 4.14.190, and the pinned tree contains `arch/arm64/configs/vendor/sdmsteppe-perf_defconfig` plus the named Moto/hanoip fragments. This establishes source/config paths only; no config merge or kernel build was run.

The repository's `scripts/check-device-config.sh` and `tools/check_device_config.py` are intended to check a normal clone with initialized submodules for pinned revisions, core identifiers, required config file paths, makefile references, fstab logical names, and the basic declared super/group size relation. The script reports missing checkout dependencies and returns nonzero. It does not parse GNU make fully, resolve an Android source manifest, check VINTF/SELinux, or prove build/runtime compatibility. In the Stage 3 task workspace, there was no Git checkout or materialized submodule, and Python/Bash executables were unavailable, so those checks could not be run then. No device-tree product, BoardConfig, or kernel source file was changed in Stage 3.

## Stage 4 Android 16 foundation audit

The exact pinned device and kernel sources were fetched into a Git checkout and inspected. The full kernel Git object history was fetched, although Windows-reserved `aux.*` paths require a sparse working tree.

- Android 16 base candidate: official LineageOS 23.2 manifest commit [`84e40f4b7f32360505019b1fc468392766e5003c`](https://github.com/LineageOS/android/tree/84e40f4b7f32360505019b1fc468392766e5003c). Its [`default.xml`](https://github.com/LineageOS/android/blob/84e40f4b7f32360505019b1fc468392766e5003c/default.xml) declares `refs/heads/lineage-23.2` as the default revision and `android-16.0.0_r4` for its AOSP remote. The manifest commit is pinned, but the projects' resulting exact revisions have not been frozen with `repo manifest -r`.
- The pinned hanoip BoardConfig requests `vendor/ext_config/lineage-moto-sdmsteppe.config`; this file is absent from the complete tree at the pinned kernel commit. The other four requested config fragments exist. This is a confirmed source mismatch, not a kernel build result.
- The pinned device source has no VINTF manifest or compatibility matrix, and its proprietary list does not supply VINTF XML. It does have device init, recovery/fstab, overlays and device SELinux files. Motorola vendor VINTF and policy inputs are still required.
- The upstream proprietary-file list names stock build `S2RI32.32-20-9-9-2` as its source. That does not verify this package as an XT2135-2 exact SKU/region/carrier match. No stock package or device data was available.
- No Android16 device/kernel/hardware branches were found in the pinned source projects. The device tree branch set is LineageOS 20-era; the kernel advertises branches through LineageOS 21 and no `lineage-23.2` branch. The Moto hardware repo is required by the old tree, but its pinned branch 13 is not an Android 16 port.
- LineageOS 23.2's project default refs remain branch refs. A resolved manifest lockfile, vendor extraction, VINTF comparison, SELinux build and actual Android build remain blocked by missing sources/host capacity. Full details are in [`ANDROID16_FOUNDATION.md`](ANDROID16_FOUNDATION.md).

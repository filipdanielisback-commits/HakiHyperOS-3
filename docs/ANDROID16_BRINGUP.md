# Android 16 bring-up compatibility: hanoip

This is a source-based risk assessment updated after Stage 4. The official LineageOS 23.2 manifest snapshot is pinned in [ANDROID16_FOUNDATION.md](ANDROID16_FOUNDATION.md), but no Android source checkout, XT2135-2 vendor image, VINTF data, donor package or device logs have been analyzed. **Compatibility remains untested.**

## Confirmed project-tree facts

- The pinned device tree is the `lineage-20` branch at `514e0261a117a0c7e7fa3cc3cd44f80819b0b779`; its product fingerprint names a Moto Android 12 build.
- The same makefiles declare shipping API level 30 and target/extra VNDK 30. Android 12 is API 31, while API 30 is Android 11. These build variables are separate from the later stock fingerprint and do not establish the actual current vendor partition's `ro.vendor.build.version.sdk` or `ro.vndk.version`.
- The tree inventory has no VINTF manifest XML. Its proprietary vendor outputs and their manifest fragments are absent.
- The pinned kernel is the community SM6150 tree at Linux 4.14.190; no Android 16 kernel build or boot test exists.
- `BoardConfig.mk` requests `vendor/ext_config/lineage-moto-sdmsteppe.config`, but this exact kernel commit does not contain that file. This is a confirmed source mismatch; the intended replacement or source revision is unknown.

## VINTF and FCM

VINTF compares device/framework manifests with the corresponding compatibility matrices. Android 16's AOSP FCM documentation lists framework levels 6 (Android 12), 7 (Android 13), 8 (Android 14), 202404 (Android 15), and 202504 (Android 16). That means the Android 16 framework has a declared compatibility level for Android 12 FCM devices in principle; it does **not** prove this Moto vendor stack's particular HAL inventory and framework dependencies match it. The device's actual `manifest.target-level`, HAL versions, framework-required services, and compatibility check must be collected and run. [AOSP VINTF](https://source.android.com/docs/core/architecture/vintf), [FCM lifecycle](https://source.android.com/docs/core/architecture/vintf/fcm), [matching rules](https://source.android.com/docs/core/architecture/vintf/match-rules).

## VNDK and native libraries

AOSP deprecated VNDK beginning with Android 15. The AOSP documentation says VNDK APEXes at VNDK 14 and lower remain as an exception to support existing vendor images. Therefore VNDK deprecation is a migration concern, not by itself proof that a VNDK 30 vendor image cannot run. The old tree's `PRODUCT_TARGET_VNDK_VERSION := 30` and `PRODUCT_EXTRA_VNDK_VERSIONS := 30` describe its build target. We have not verified which libraries the live vendor binaries need, the image's runtime VNDK properties, linker namespaces, or whether all dependencies can be resolved by the chosen Android 16 base. [AOSP VNDK overview](https://source.android.com/docs/core/architecture/vndk).

## HAL and vendor interfaces

Android 13 deprecated HIDL in favor of stable AIDL for new HALs; existing HIDL HALs remain supported by the platform subject to the applicable FCM and compatibility rules. AIDL system/vendor interfaces need VINTF stability and manifest declarations. A Moto Android 12 vendor stack may provide HIDL and older Qualcomm extensions. The exact camera, audio, graphics/composer, boot-control, health, power, radio/IMS, sensors, fingerprint, Wi-Fi/Bluetooth, GNSS and media interfaces must be inventoried from XT2135-2 images. New Android 16 framework clients may require newer AIDL versions or services than those images provide; whether shims/adapters can resolve any mismatch is a per-interface engineering question. [HAL overview](https://source.android.com/docs/core/architecture/hal), [AIDL HALs](https://source.android.com/docs/core/architecture/aidl/aidl-hals).

## SELinux

Treble splits platform public/private policy and supports version mappings to preserve some compatibility with older vendor policy. This does not guarantee the hanoip policy compiles or behaves correctly on Android 16. The tree's device sepolicy is present upstream, but vendor policy files and actual file/service contexts are missing here. Run policy compilation, mapping/neverallow checks, then inspect runtime denials and service startup with enforcing SELinux; do not make permissive mode a compatibility claim. [AOSP SELinux build](https://source.android.com/docs/security/features/selinux/build), [policy compatibility](https://source.android.com/docs/security/features/selinux/compatibility).

## Kernel and modules

The source pin is Linux 4.14.190, not a GKI kernel. AOSP describes GKI/KMI as a stable module ABI within a given kernel LTS and Android version, with current examples such as Android 16 / 6.12. That does not establish a hard minimum kernel version for this port: an older non-GKI kernel might be adapted with required Android features/backports, but the 4.14 tree, Qualcomm drivers, Moto modules, toolchain, binder features, module loading, and boot image must all work together. Directly swapping in a generic GKI image would not supply hanoip's SoC/board drivers. No such adaptation has been tried. [AOSP kernel overview](https://source.android.com/docs/core/architecture/kernel), [stable KMI](https://source.android.com/docs/core/architecture/kernel/stable-kmi).

## Confirmed blockers vs hypotheses

**Confirmed:** no Android 16 device product; no vendor blobs or checked-in VINTF manifest; no physical-device data; old branch targets LineageOS 20; kernel pin is 4.14.190; one requested config fragment is absent; no build or boot evidence. The selected LineageOS 23.2 manifest is a base candidate, not a device compatibility result.

**Risks to test, not established failures:** old HIDL/Qualcomm interfaces may not satisfy Android 16 framework use; native vendor library dependencies may not resolve; sepolicy may need version maps and device rules; the 4.14 kernel may lack interfaces or patches needed by the chosen base; stock boot/AVB/dynamic-partition assumptions may differ from the legacy tree.

## Required evidence before an Android 16 adaptation decision

1. Collect authorized XT2135-2 build fingerprint, vendor SDK/API properties, VINTF manifest/matrix, partition/boot metadata and kernel release.
2. Extract Motorola blobs locally and inventory every HAL/service, ELF dependency, VNDK dependency, init service, firmware/module and sepolicy context.
3. Select a pinned Android 16 base and run `checkvintf`/VINTF build checks, native dependency/linker checks, sepolicy compile/neverallow checks, and kernel/module build/ABI checks.
4. Only then try a non-flashing system bring-up; device boot testing remains a separate owner-approved stage.

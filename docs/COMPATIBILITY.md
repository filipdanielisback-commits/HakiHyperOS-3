# Compatibility assessment

## Platform gap

An official Xiaomi Community post documents one HyperOS 3.0.5.0 Xiaomi 14 Ultra build as Android 16/API 36; that does not establish the base of every donor package. The hanoip reference product fingerprint names a Motorola Android 12 build. Its build files separately set shipping API level 30 and target VNDK 30. API level 30 maps to Android 11, so these variables must not be treated as Android 12/API 31 or as proof of the currently installed vendor image. The exact vendor properties are uncollected. See [official Xiaomi Community post](https://new-ams.c.mi.com/global/post/2074436) and [AOSP API/build reference](https://source.android.com/docs/setup/reference/build-numbers).

## Hardware/vendor boundary

The donor's proprietary HALs, firmware, radio stack, boot chain, device tree, display and camera tuning are Xiaomi-hardware specific. The Moto port needs Motorola hanoip vendor blobs and Motorola kernel/device configuration. A Xiaomi donor can only contribute framework and selected system/product components after dependency and interface analysis, subject to licensing.

The older vendor stack is a compatibility risk, but its actual vendor API/FCM and runtime library properties have not been collected. Treble compatibility, VINTF declarations, VNDK libraries, SELinux policy, linker namespaces, media/camera interfaces, and vendor service versions must be checked against the chosen Android 16 framework. The old tree's target VNDK 30 and shipping API 30 describe its build configuration, not a demonstrated Android 16 solution.

## Image/partition facts from the reference tree

The LineageOS 20 BoardConfig declares boot header v3, separate DTBO, recovery-as-boot, AVB, metadata, and a dynamic `super` container of 10,804,527,104 bytes. It declares `system`, `product`, `system_ext`, and `vendor` as logical partitions. These are build-time configuration values from an upstream tree, not a verified XT2135-2 readback. The same tree declares 64 MiB boot, 24 MiB DTBO, and 64 MiB vendor_boot image sizes. Validate each against stock firmware and actual GPT before use.

Do not assume a separate recovery image is required, that vendor_boot should be flashed, or that AVB flags/keys from the reference tree are safe for this port. Determine the exact boot chain and fastboot behavior from the device's stock images and authoritative Motorola instructions.

## Status

No donor, image set, VINTF matrix, or physical-device boot result has been verified for this project. Compatibility is **unproven**.

## Stage 3 configuration work

The current upstream product is `lineage_hanoip`, not a HyperOS target. Its `device.mk` imports extracted Motorola files and Lineage/Qualcomm-era packages; its product makefile imports the Lineage common phone configuration. No HakiHyperOS product inheritance was added because the Android 16 build base, Motorola vendor integration, and donor component dependencies are unverified. `scripts/check-device-config.sh` performs static path and declaration checks only; it is not evidence of Android 16 compatibility.

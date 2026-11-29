# HyperOS 3 donor firmware investigation

## Finding

No specific donor package has been selected or inspected. Therefore this project does **not** claim a verified donor version, region, Android build fingerprint, API level, partition layout, filesystem type, boot image format, vendor interface level, kernel version, or firmware component set.

An official Xiaomi Community post describes Xiaomi 14 Ultra HyperOS 3.0.5.0.WNAMIXM as Android 16. AOSP maps Android 16 to API 36. This is a verified example only; other HyperOS 3 devices/builds can have different Android bases. No donor package has been inspected for this project, so its exact Android version/API and every image-level property remain unknown. References: [Xiaomi Community release post](https://new-ams.c.mi.com/global/post/2074436), [AOSP build numbers](https://source.android.com/docs/setup/reference/build-numbers).

## Donor selection gate

Choose a legally obtained, exact full recovery package for a Xiaomi device only after recording model, region, OS version, Android version, build fingerprint, release date and package checksum. Inspect package metadata and partition images offline. Do not publish the package, proprietary binaries, or extracted firmware. Do not use a Xiaomi vendor, boot, firmware, dtbo, vendor_boot or radio image on hanoip.

## Required inspection record

For the chosen package, record:

- Exact filename, source URL, date obtained, SHA-256 and license/redistribution terms.
- `build.prop`/fingerprint, Android release and API level, ABI, security patch and vendor security patch.
- Super metadata, logical partition names/sizes, filesystem types, sparse/raw status and AVB descriptors.
- `system`, `system_ext`, `product`, `vendor`, `odm`, `vendor_boot`, `boot`, `dtbo`, `vbmeta` contents as present.
- Framework libraries/services and proprietary dependencies; VINTF manifests/matrices and target FCM.
- Kernel version/config, boot header version, ramdisk format, compression, cmdline and signatures.
- Device-specific firmware and radio components, explicitly excluded from a cross-device port.

Until this record exists, donor characteristics remain **unknown**. No donor firmware files belong in this repository.

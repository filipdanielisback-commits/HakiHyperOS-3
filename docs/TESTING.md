# Testing plan

No build, image validation, flash, or device test has been performed for this project.

## Stages and evidence

1. **Source/build:** pinned source manifest, clean sync, successful `lunch`, complete build log and artifact hashes.
2. **Static images:** parse Android boot headers; inspect kernel/ramdisk/dtb; validate sparse/raw formats, super metadata and dynamic partition sizing; verify AVB descriptors and vbmeta chain. Compare against XT2135-2 stock GPT/readback.
3. **VINTF and policy:** run framework/vendor compatibility checks, VINTF checks, sepolicy compilation and neverallow checks. Save complete output.
4. **Recovery/boot:** only with device-owner approval and a verified recovery path. Capture bootloader output, serial/kernel logs and recovery logs. Have a known-good stock restore package first.
5. **Runtime:** capture bugreport/logcat and test display/touch, audio, camera, Wi-Fi, Bluetooth, cellular/RIL/data/SIM, sensors, fingerprint, power/charging, GPS, encryption, storage, suspend/resume and reboot.
6. **Release:** repeat install/upgrade/wipe behavior on the exact SKU and document every failure. Publish checksums and installation steps only after all relevant validation.

Never mark a feature working without a recorded test on the target device. No flashing is authorized by this testing plan.

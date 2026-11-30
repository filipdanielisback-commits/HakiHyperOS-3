# Build guide (prerequisite-gated)

## Current state

This project does not contain an Android source tree or a buildable Android 16 `hanoip` product. LineageOS 23.2 is selected as the source base candidate; its manifest snapshot and unresolved project lock are documented in [ANDROID16_FOUNDATION.md](ANDROID16_FOUNDATION.md). Motorola stock inputs, compatible device/kernel revisions, a Linux build host and a product definition are still missing. No HyperOS integration is part of the foundation build.

## Required before a first build

1. Use the pinned manifest snapshot with `repo init -u https://github.com/LineageOS/android.git -b 84e40f4b7f32360505019b1fc468392766e5003c --manifest-upstream-branch=lineage-23.2 --git-lfs`, sync, then save resolved revisions with `repo manifest -r -o manifests/lineage-23.2-resolved.xml`. These steps require Linux and have not been run here.
2. Resolve the concrete mismatch where the pinned hanoip BoardConfig requests the absent `lineage-moto-sdmsteppe.config`. Pin compatible Android 16 device/common, kernel and hardware dependencies; record their license and exact source revisions.
3. Obtain XT2135-2 stock build/partition/VINTF evidence and authorized Motorola firmware inputs. The existing upstream extraction script may be used locally after verifying the source build; keep generated proprietary files out of Git.
4. Compare the actual vendor manifests/HALs and runtime libraries against LineageOS 23.2 VINTF, linker/VNDK and SELinux requirements. Run the platform's checkvintf, policy compilation and kernel configuration checks.
5. Verify boot header, ramdisk, DTB/DTBO, AVB, partition layout and module pairing against the XT2135-2 stock images/readback before preparing an Android 16 product.
6. Provide a 64-bit Linux build host with at least 64 GB RAM and 400 GB free disk, plus branch-required packages/tools. Verify current requirements against [AOSP's build host requirements](https://source.android.com/docs/setup/start/requirements).

## Build invocation

From the root of a complete Android source checkout with this project synced to `device/motorola/hanoip`:

```bash
source build/envsetup.sh
lunch <verified-product>-userdebug
mka
```

Do not use this example until an Android 16 product exists and its dependencies are verified. Use the build target documented by LineageOS. HyperOS donor inspection and integration occur only after a Motorola-vendor baseline build is reproducible. The helper `scripts/build-rom.sh` performs only prerequisite checks and delegates to the selected build command; it does not fetch sources or fabricate an output.

## Reproducibility

Record manifest revision, all repo revisions, host OS, Java/compiler versions, build command, environment changes, log, artifact checksums and image metadata for every build. Do not call an image flashable without validating partition mapping, image format/size, AVB, boot headers and installation method for XT2135-2.

# Build guide (prerequisite-gated)

## Current state

This project does not contain an Android source tree or a buildable `hanoip` product. Android 16 / HyperOS 3 framework sources, Motorola proprietary extraction inputs, and a compatible device tree/kernel revision are missing. A ROM build cannot be attempted meaningfully yet.

## Required before a first build

1. Select a reproducible Android 16 base and record manifest/tag/revision.
2. Establish an Android 16-capable hanoip device/common tree, kernel source/config and required hardware repositories; pin revisions and verify licenses.
3. Extract blobs locally from authorized XT2135-2 Android 12 firmware/device. Keep proprietary output out of Git unless redistribution rights are proven.
4. Establish vendor/API compatibility and pass build-time VINTF checks; resolve platform policy and sepolicy issues.
5. Decide which genuine HyperOS system/product components can legally and technically be integrated, based on inspected donor files.
6. Provide a Linux build host with current Android build dependencies, Java version specified by the chosen Android branch, adequate memory and several hundred GB of free disk space. Verify exact requirements against that branch's official build docs.

## Build invocation

From the root of a complete Android source checkout with this project synced to `device/motorola/hanoip`:

```bash
source build/envsetup.sh
lunch <verified-product>-userdebug
mka bacon
```

Do not use this example until a product exists and is verified. Use the build target documented by the selected Android distribution. The helper `scripts/build-rom.sh` performs only prerequisite checks and delegates to the selected build command; it does not fetch sources or fabricate an output.

## Reproducibility

Record manifest revision, all repo revisions, host OS, Java/compiler versions, build command, environment changes, log, artifact checksums and image metadata for every build. Do not call an image flashable without validating partition mapping, image format/size, AVB, boot headers and installation method for XT2135-2.

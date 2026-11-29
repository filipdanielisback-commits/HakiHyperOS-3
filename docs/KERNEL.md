# Kernel investigation

## Available source

The LineageOS 20 hanoip BoardConfig points to `kernel/motorola/sm6150` and requests `sdmsteppe-perf_defconfig`, Moto sdmsteppe and hanoip fragments, and debugfs/Lineage fragments. A public community source tree matching that path is [sm6150-motorola/android_kernel_motorola_sm6150](https://github.com/sm6150-motorola/android_kernel_motorola_sm6150), branch `lineage-20`, observed at commit `6614ece8e4824e8afd19d1365210f787833600d4`. Its `Makefile` identifies Linux **4.14.190**; it contains `arch/arm64/configs/vendor/sdmsteppe-perf_defconfig` and related configs.

This is a candidate kernel source for the older Android 13-era community tree, not a verified official Motorola branch, nor evidence it supports an Android 16 framework or current stock firmware. Pin and inspect all submodules, build instructions, compiler requirements and license notices before integration. Motorola's official `kernel-msm` repository is public, but a matching hanoip branch/revision was not established in this inspection.

## Requirements to verify

- Exact XT2135-2 stock kernel release and source release correspondence.
- Kernel configuration, compiler/clang version and required patches for the selected Android base.
- Boot image header, DTB/DTBO arrangement, cmdline, ramdisk and signature expectations.
- Built-in vs loadable drivers and exact module list/signatures, including audio, WLAN, camera, display and power components.
- Android 16 binder, GKI/KMI and vendor module compatibility. The available 4.14 tree predates current Android kernel interfaces; compatibility cannot be presumed.
- Kernel logs and feature tests on the physical target.

The project pins this kernel source as a Git submodule, but this task workspace does not materialize submodule contents. No kernel build has been run.

# Android 16 foundation status: hanoip

**Status: source candidate identified; Android 16 foundation is not buildable or validated yet.** HyperOS framework work has not started. Nothing was built or flashed.

## Repository and source checkout

The project checkout is on `stage3/device-config` at `6ceff8ab0875c101c42d0e5b6393dfb6dba3cfd6`. Its submodule gitlinks are:

| Path | Source and pinned commit | Checkout state |
| --- | --- | --- |
| `device/motorola/hanoip` | [device_motorola_hanoip](https://github.com/motorola-sm6150-devs/device_motorola_hanoip), `514e0261a117a0c7e7fa3cc3d44f80819b0b779` | Fetched and checked out at the gitlink |
| `hardware/motorola` | [android_hardware_motorola](https://github.com/moto-common/android_hardware_motorola), `605bea09ab9d0a1c5ca6a0757d210461f0da185c` | Fetched and checked out at the gitlink |
| `kernel/motorola/sm6150` | [android_kernel_motorola_sm6150](https://github.com/sm6150-motorola/android_kernel_motorola_sm6150), `6614ece8e4824e8afd19d1365210f787833600d4` | Full Git history fetched; sparse working tree contains root files and `arch/arm64/configs/vendor` |

The root Git tree and each source revision were checked directly. A normal `git submodule update --init --recursive` did not complete: Git for Windows' bundled MSYS shell fails in this sandbox with `NtCreateDirectoryObject ... 0xC0000022`. The device and hardware source repositories were cloned individually and pinned. Windows also rejects kernel tree paths such as `drivers/.../aux.c`; the kernel worktree is sparse, while the complete Git object history is present. Do not treat this as a complete Linux build checkout.

## Build base and manifest pin

The selected Android 16 **base candidate** is LineageOS 23.2. The official [LineageOS/android manifest](https://github.com/LineageOS/android/tree/84e40f4b7f32360505019b1fc468392766e5003c) is pinned to commit `84e40f4b7f32360505019b1fc468392766e5003c`; its [`default.xml`](https://github.com/LineageOS/android/blob/84e40f4b7f32360505019b1fc468392766e5003c/default.xml) blob is `09cc95d72e35eeef08eefb432732a90254335ae2`. The manifest declares default project revision `refs/heads/lineage-23.2` and an AOSP remote tag `android-16.0.0_r4`. The manifest commit was verified as signed and current when inspected on 2026-11-30.

This pins the manifest snapshot, **not every project revision**: most projects still name branch refs. An Android source sync and `repo manifest -r` lockfile were not produced. The Lineage manifest has 993 project entries, so those resolved project SHAs must be captured after syncing from a suitable Linux host. No Android source checkout was downloaded here.

## Device tree and kernel audit

The available device tree has only LineageOS 20-era branches. Its `AndroidProducts.mk` exports `lineage_hanoip`; `lineage_hanoip.mk` inherits `vendor/lineage/config/common_full_phone.mk`, and `device.mk` inherits extracted Motorola vendor files plus branch-specific packages. It sets shipping API and target/extra VNDK values to 30. This is not an Android 16 product configuration.

One concrete source inconsistency is confirmed at the pinned commits: `BoardConfig.mk` requests `vendor/ext_config/lineage-moto-sdmsteppe.config`, but that file is absent from the entire pinned kernel Git tree. The other listed kernel config fragments exist. This must be resolved against a matching device/kernel source revision before any kernel build; no replacement fragment is guessed here.

The kernel Makefile identifies Linux 4.14.190. Its selected base config includes Android binder and binderfs, dm-crypt, dm-verity, ext4, F2FS, SELinux, and forced module signatures. Those settings show relevant facilities in the legacy config, not Android 16 compatibility. The kernel repository has no `lineage-23.2` branch in its advertised branch list; its newest listed Android-era branch is `lineage-21`.

The device source declares boot header v3, DTB in boot, separate DTBO, recovery-as-boot, AVB, A/B OTA partitions, dynamic partitions, ext4 logical images, and encrypted F2FS userdata. These are upstream build declarations only. No XT2135-2 stock boot image, GPT/super readback, AVB metadata, firmware package, or partition sizes were supplied to verify them.

The device tree contains init, fstab, recovery, overlays and a small device SELinux policy. It has no checked-in VINTF manifest or compatibility matrix. `proprietary-files.txt` does not list VINTF XML. The tree's `lineage.dependencies` names `hardware/motorola`; `Android.bp` also imports `hardware/qcom-caf/bootctrl`, while its board config references Qualcomm legacy vendor sepolicy and its product references `vendor/lineage`. Matching Android 16 revisions for these dependencies are unresolved.

## Stock firmware and local extraction

The upstream proprietary list says its files came from hanoip build `S2RI32.32-20-9-9-2`, also named in the Lineage product fingerprint. This identifies the source baseline used by that list; it does **not** verify that the package is the correct current XT2135-2 SKU, region, or carrier build. No stock package, checksum, device properties, or authorized extraction input is present.

The pinned tree already provides `device/motorola/hanoip/extract-files.sh` and `proprietary-files.txt`. The script uses LineageOS `tools/extract-utils/extract_utils.sh`, defaults to read-only ADB file copying if no source directory is supplied, and runs vendor makefile generation. It cleans its local vendor output by default. Use it only with an authorized XT2135-2 device or a locally obtained stock image set whose model/build is recorded; verify the output list, keep all extracted files in the ignored `vendor/motorola/` directories, and do not commit or publish proprietary files. The helper was inspected but not run. Motorola's [Software Fix/Rescue guidance](https://en-us.support.motorola.com/app/answers/detail/a_id/171605/p/1422%2C1450%2C2836%2C) is model- and carrier-specific and performs a full rescue update; it was not used and no device was connected.

## Compatibility gates not yet met

- **VINTF/FCM:** AOSP's [Android 16 FCM set](https://source.android.com/docs/core/architecture/vintf/fcm) includes levels 6, 7, 8, 202404 and 202504. Level 6 corresponds to Android 12, so the release level alone does not rule out an upgrade. The actual Motorola manifest, HAL versions, framework matrix matching, and `checkvintf` result are missing.
- **HALs:** Audio, camera, graphics, display, boot control, health, power, radio/IMS, sensors, fingerprint, Wi-Fi/Bluetooth and GNSS interfaces must be inventoried from the exact XT2135-2 vendor images. The device makefiles reference legacy HIDL/Qualcomm components; no Android 16 runtime or build check was performed.
- **VNDK/linker:** The legacy tree requests VNDK 30. Android 15 and newer change VNDK handling ([AOSP VNDK guidance](https://source.android.com/docs/core/architecture/vndk)). The vendor libraries, namespace configuration, runtime properties, and compatibility with the selected 23.2 platform have not been checked.
- **SELinux:** Device rules exist, but vendor policy, file labels, service contexts and version mapping from the stock image are unavailable. No Android 16 policy compile or neverallow checks were run. See [AOSP policy compatibility](https://source.android.com/docs/security/features/selinux/compatibility).
- **Kernel/modules:** Linux 4.14.190 is a non-GKI community source pin. The absent requested config fragment, stock kernel correspondence, module set/signatures, binder behavior, Android 16 patches and boot pairing remain open.
- **Boot/partitions:** Header, ramdisk, vendor_boot, DTB/DTBO, AVB, A/B and dynamic partition declarations have not been compared with XT2135-2 stock images or readback.

These are unverified compatibility questions, not demonstrated boot failures. No Android 16 product makefile has been added.

## Host capacity and build outcome

The available host is Windows x64, 8 logical CPUs and about 16 GiB RAM, with about 112 GiB free disk during inspection. WSL reports `E_ACCESSDENIED`; no usable Linux environment, `repo`, Java, `make`, ADB or Fastboot was found. The Windows Store Python/Bash command shims are not runnable in this sandbox. Current AOSP build guidance calls for 64-bit Linux, at least 400 GB free disk and 64 GB RAM. The host does not meet those requirements. The Android platform source was therefore not synced, and no build was attempted.

## Exact next stage

1. Move the build checkout to a 64-bit Linux host with at least 400 GB free disk and 64 GB RAM; initialize the exact LineageOS 23.2 manifest snapshot and produce a resolved manifest lockfile.
2. Obtain read-only XT2135-2 build/partition/boot/VINTF data and an authorized exact stock firmware package; record its origin and SHA-256.
3. Extract Motorola blobs locally with the pinned upstream list. Resolve/pin missing Qualcomm, Motorola common and policy dependencies for LineageOS 23.2.
4. Resolve the missing kernel config reference from matching upstream evidence, then run source-level config, VINTF, SELinux and kernel checks.
5. Prepare a hanoip Android 16 product only after its inheritance, blobs, boot arrangement and vendor interfaces are evidenced; then attempt the baseline build.

HyperOS components remain out of scope until this baseline is buildable and its compatibility status is known.

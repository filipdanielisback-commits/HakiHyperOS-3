# Development roadmap

## Phase 0 — repository and evidence (in progress)

- [x] Inspect GitHub contents, branches and commit history.
- [x] Record known upstream hanoip tree and initial configuration facts.
- [x] Pin the known upstream hanoip device, kernel and Motorola hardware references as submodules (legacy baseline only).
- [x] Audit exact source revisions, device config, kernel config, dependencies and Android 16 gaps.
- [x] Implement static device-source/configuration validation without altering the upstream submodule or inventing a HyperOS product.
- [x] Document the safe boundary and prerequisites for a future HyperOS integration layer.
- [ ] Materialize and validate all pinned submodules in a full repository checkout; run `scripts/check-device-config.sh` there and resolve reported missing local dependencies.
- [x] Inspect the pinned device, kernel and Motorola hardware sources in a Git checkout.
- [x] Select a maintained Android 16 base candidate and pin the manifest repository commit.
- [ ] Sync Android source on a supported Linux build host and create a resolved manifest lockfile.
- [ ] Resolve the missing kernel config fragment and Android 16 dependency revisions.
- [ ] Confirm legal/source provenance and project contribution policy.

## Phase 1 — hardware baseline

- [ ] Collect XT2135-2 exact stock build, full firmware package and checksum.
- [ ] Record read-only GPT/super/AVB/boot metadata and restore path.
- [ ] Confirm SKU-specific radio, sensors, camera and display variants.
- [ ] Obtain authorized local blob extraction inputs and keep outputs private.
- [x] Prepare safe, read-only ADB collection script; no device was queried.
- [x] Stage 5A: prepare hanoip-specific ADB collector and offline audit report tool; no phone was connected or queried.
- [ ] Stage 5B: run the collector on an authorized XT2135-2 and review real device evidence. No ADB/device command is part of Stage 5A.

## Phase 2 — Android 16 device bring-up

- [x] Identify LineageOS 23.2 as the Android 16 base candidate; its source project revisions are not yet locked.
- [ ] Verify a supported Linux build host and sync the pinned Android manifest.
- [ ] Collect authorized XT2135-2 stock firmware/device data and extract Motorola files locally.
- [ ] Resolve VINTF/HAL, VNDK, SELinux, boot, partition and kernel source/config blockers.
- [ ] Port the device/common trees and kernel integration to that base.
- [ ] Build a baseline Android 16 ROM using Motorola vendor blobs.
- [ ] Resolve VINTF, VNDK, SELinux, boot, dynamic partition and recovery issues.
- [ ] Boot-test baseline on XT2135-2 with an owner-approved procedure.

## Phase 3 — HyperOS integration

- [x] Prepare offline donor package inventory/metadata tools; no donor package was inspected.
- [ ] Inspect a legally acquired exact HyperOS 3 donor package.
- [ ] Map component dependencies and licensing for each candidate system/product component.
- [ ] Integrate only framework/app/resource components that can be adapted while retaining Motorola device vendor/kernel/hardware firmware.
- [ ] Build, compare manifests and test each integration increment.

## Phase 4 — release readiness

- [ ] Validate images and installation against confirmed XT2135-2 partition layout.
- [ ] Complete hardware test matrix and known-issues list.
- [ ] Produce a reproducible package with checksums and clear restore instructions.
- [ ] Publish only artifacts whose build and device test evidence is retained.

Stage 4 selected and pinned a LineageOS 23.2 manifest snapshot and inspected the device/kernel source checkout. The machine lacks the documented Android build resources and a usable Linux environment. Device firmware and VINTF data are still missing; the pinned kernel request also names a config fragment absent from that kernel commit. No Android build, image generation, donor inspection, device query or flash was performed. Current release status: **not bootable, not flashable**. See [ANDROID16_FOUNDATION.md](ANDROID16_FOUNDATION.md).

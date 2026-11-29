# Development roadmap

## Phase 0 — repository and evidence (in progress)

- [x] Inspect GitHub contents, branches and commit history.
- [x] Record known upstream hanoip tree and initial configuration facts.
- [x] Pin the known upstream hanoip device, kernel and Motorola hardware references as submodules (legacy baseline only).
- [x] Audit exact source revisions, device config, kernel config, dependencies and Android 16 gaps.
- [x] Implement static device-source/configuration validation without altering the upstream submodule or inventing a HyperOS product.
- [x] Document the safe boundary and prerequisites for a future HyperOS integration layer.
- [ ] Materialize and validate all pinned submodules in a full repository checkout; run `scripts/check-device-config.sh` there and resolve reported missing local dependencies.
- [ ] Create a local Android source checkout and verify submodule sync/build reproducibility.
- [ ] Confirm legal/source provenance and project contribution policy.

## Phase 1 — hardware baseline

- [ ] Collect XT2135-2 exact stock build, full firmware package and checksum.
- [ ] Record read-only GPT/super/AVB/boot metadata and restore path.
- [ ] Confirm SKU-specific radio, sensors, camera and display variants.
- [ ] Obtain authorized local blob extraction inputs and keep outputs private.
- [x] Prepare safe, read-only ADB collection script; no device was queried.

## Phase 2 — Android 16 device bring-up

- [ ] Choose a maintained Android 16 base and pin all manifests.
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

Stage 2 source audit and collection tooling are documented. Stage 3 adds a static checker; the local task workspace is not a Git checkout and does not contain the submodule worktrees, so the checker cannot verify the pins or source paths here. No device data or donor package has been collected, no build or image generation has been attempted, and no device has been flashed. Current release status: **not bootable, not flashable**.

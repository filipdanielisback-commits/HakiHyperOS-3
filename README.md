# HakiHyperOS 3 for Moto G60 (hanoip)

This repository is the engineering workspace for a real HyperOS 3 port to the Motorola Moto G60 XT2135-2 (`hanoip`). The current milestone selects LineageOS 23.2 as an Android 16 base candidate and audits the pinned legacy device/kernel source. The foundation is not buildable yet: there is no synced Android source, verified XT2135-2 vendor input, or Android 16 product configuration. HyperOS integration has not started.

## Current status

- The repository originally contained only this README.
- Pinned LineageOS 20 hanoip device and kernel source trees are included as Git submodules for source-level inspection and a legacy bring-up reference. They are not a HyperOS 3 / Android 16 device configuration.
- Exact submodule revisions, required dependencies, and Android 16 compatibility risks are recorded in [docs/UPSTREAM_AUDIT.md](docs/UPSTREAM_AUDIT.md) and [docs/ANDROID16_BRINGUP.md](docs/ANDROID16_BRINGUP.md).
- Read-only collection helpers are available in `scripts/`; they have not been run against a phone or donor package.
- `scripts/check-device-config.sh` checks a materialized checkout's submodule pins, key product/device identifiers, referenced paths, kernel config paths, and basic fstab/super declarations. It does not validate a full Android build or HyperOS compatibility.
- No HakiHyperOS product makefile has been created: the pinned product inherits LineageOS configuration, while the Android 16 base, Moto vendor interfaces, and donor dependencies are not verified. See [docs/HYPEROS_INTEGRATION.md](docs/HYPEROS_INTEGRATION.md).
- Android 16 base pin, environment limits, device/kernel blockers and the exact next stage are recorded in [docs/ANDROID16_FOUNDATION.md](docs/ANDROID16_FOUNDATION.md).
- Stage 5A prepares a privacy-limited, read-only Moto G60 ADB collector and report generator. It is preparation only: no phone was connected or queried. Stage 5B is the actual authorized device evidence collection and review; see [docs/MOTO_G60_DEVICE_AUDIT.md](docs/MOTO_G60_DEVICE_AUDIT.md).
- HyperOS 3 donor firmware has not been selected or inspected. No Xiaomi image is assumed to be compatible with this Motorola device.
- No ROM has been compiled, packaged, flashed, or boot-tested. Do not treat this repository as a flashable release.

See [docs/ROADMAP.md](docs/ROADMAP.md) for the gated development plan and [docs/KNOWN_ISSUES.md](docs/KNOWN_ISSUES.md) for current blockers.

## Repository layout

`device/motorola/hanoip`, `kernel/motorola/sm6150`, and `hardware/motorola` are pinned upstream Git submodules. Their Android 13-era baseline must be ported and reviewed before any Android 16 use. `vendor/` is intentionally not included: obtain proprietary files only from an authorized XT2135-2 source. Proprietary firmware files and generated images must not be committed.

## Build status

There is no HyperOS build target yet. The upstream device tree has a `lineage_hanoip` product for its original LineageOS branch, but that is not a HakiHyperOS product. The helper in `scripts/build-rom.sh` intentionally stops unless a complete Android source tree and a selected device product are present. Follow [docs/BUILD_GUIDE.md](docs/BUILD_GUIDE.md) only after the prerequisite work is complete.

## Safety and licensing

Never flash a device without explicit authorization from its owner and a verified device-specific procedure. Extract proprietary files from firmware that you are authorized to use; do not publish copyrighted firmware dumps. Follow the licenses in each upstream source.

# HakiHyperOS 3 for Moto G60 (hanoip)

This repository is the engineering workspace for investigating a real HyperOS 3 port to the Motorola Moto G60 XT2135-2 (`hanoip`). It is at **research and bring-up planning** stage. There is no Android source checkout, verified HyperOS donor package, proprietary vendor tree, or build output in this repository yet.

## Current status

- The repository originally contained only this README.
- A public LineageOS 20 hanoip device tree is available as a reference. It is not a HyperOS 3 / Android 16 device configuration.
- HyperOS 3 donor firmware has not been selected or inspected. No Xiaomi image is assumed to be compatible with this Motorola device.
- No ROM has been compiled, packaged, flashed, or boot-tested. Do not treat this repository as a flashable release.

See [docs/ROADMAP.md](docs/ROADMAP.md) for the gated development plan and [docs/KNOWN_ISSUES.md](docs/KNOWN_ISSUES.md) for current blockers.

## Repository layout

`device/`, `vendor/`, and `kernel/` are reserved for source imported or developed after its origin, license, revision, and compatibility are checked. Proprietary firmware files and generated images must not be committed.

## Build status

There is no build target yet. The helper in `scripts/build-rom.sh` intentionally stops unless a complete Android source tree and a device product are present. Follow [docs/BUILD_GUIDE.md](docs/BUILD_GUIDE.md) only after the prerequisite work is complete.

## Safety and licensing

Never flash a device without explicit authorization from its owner and a verified device-specific procedure. Extract proprietary files from firmware that you are authorized to use; do not publish copyrighted firmware dumps. Follow the licenses in each upstream source.

# Device information: Motorola Moto G60 (`hanoip`)

## Confirmed project target

| Field | Value | Evidence |
| --- | --- | --- |
| Model | XT2135-2 | Project target; confirm against the physical device and stock build fingerprint |
| Device codename | `hanoip` | Upstream device tree and Moto firmware naming |
| SoC platform | Qualcomm SM6150 / Snapdragon 732G family | Upstream hanoip BoardConfig |
| Android stock build named by upstream product | Android 12, API 31 | Upstream product fingerprint: `hanoip_retail-user 12 S2RI32.32-20-9-9-2` |
| Upstream build shipping API variable | 30 (Android 11 API level) | `BOARD_SHIPPING_API_LEVEL` / `PRODUCT_SHIPPING_API_LEVEL` in the LineageOS 20 product makefile; not a live device property |
| Upstream target VNDK | 30 | `PRODUCT_TARGET_VNDK_VERSION`; not proof of the current installed vendor image's runtime properties |
| Target instruction set | arm64-v8a; upstream tree also configures a 32-bit secondary ABI | Upstream BoardConfig |
| Display | 1080 × 2460; density 440 in upstream tree | Upstream product/device config |

The upstream device tree is for the shared Moto G40 Fusion / Moto G60 `hanoip` platform. SKU-specific differences must be checked before asserting XT2135-2 support.

## Source references

- [Upstream hanoip device tree (LineageOS 20)](https://github.com/motorola-sm6150-devs/device_motorola_hanoip/tree/lineage-20)
- [Upstream BoardConfig.mk](https://github.com/motorola-sm6150-devs/device_motorola_hanoip/blob/lineage-20/BoardConfig.mk)
- [Upstream device.mk](https://github.com/motorola-sm6150-devs/device_motorola_hanoip/blob/lineage-20/device.mk)
- [Motorola kernel source repository](https://github.com/MotorolaMobilityLLC/kernel-msm)

These references are an engineering starting point, not proof that this older tree builds on Android 16.

## Still to collect from XT2135-2

Record the exact retail channel, full build fingerprint, vendor SDK/API and VNDK properties, bootloader version, kernel release, slot state, read-only partition listing, dynamic-partition metadata, AVB state and boot image headers. `scripts/collect-device-info.sh` gathers the safe ADB subset; firmware/package and bootloader details still need separate authorized inspection. Never infer image sizes from another SKU.

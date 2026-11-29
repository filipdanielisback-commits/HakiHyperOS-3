# HyperOS integration boundary

## Current stage

There is no HakiHyperOS product makefile or Xiaomi system payload in this project. The available hanoip source is a pinned LineageOS 20 tree, and its product inherits `vendor/lineage/config/common_full_phone.mk`; its `device.mk` also assumes Motorola proprietary outputs and the source branch's platform packages. A donor package and an Android 16 build manifest have not been inspected. Copying that product definition or adding Xiaomi files now would imply compatibility that has not been established.

## Device-specific ownership

The following remain sourced from the Moto G60 (`hanoip`) baseline and its authorized stock firmware: boot chain, kernel and DTB/DTBO, Motorola vendor and firmware partitions, radio, device VINTF data, init/fstab, hardware configuration, and proprietary HALs. Xiaomi donor firmware must not replace these components.

## Future integration locations

After selecting and building a matching Android base, a reviewed integration layer can place eligible donor-derived framework/resource changes in product-specific overlays, product/system_ext packages, and narrowly scoped framework patches. Each candidate component must first be inventoried from a legally obtained donor, mapped to Android/API and interface dependencies, and checked for hardware coupling and redistribution terms. No donor contents are currently present. Keep any locally extracted proprietary files outside Git.

## Gate before defining a product

Before creating a HakiHyperOS lunch target, pin the Android 16 manifest, bring up hanoip against Motorola vendor files, resolve VINTF/FCM and SELinux, and prove the product inheritance graph in an actual source checkout. Then add the product makefile as a separate integration layer without treating LineageOS inheritance as interchangeable with the selected base. The static checker does not establish any of these conditions.

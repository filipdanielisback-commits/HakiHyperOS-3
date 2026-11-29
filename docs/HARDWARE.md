# Vendor and hardware integration

The device tree's upstream `device.mk` inherits `vendor/motorola/hanoip` files and the board config also includes hanoip firmware and vendor configuration. Its device tree lists vendor kernel modules and a Motorola hardware dependency. This confirms the expected source categories; it does not mean any proprietary component has been obtained or verified in this project.

Required Motorola-origin components include vendor HAL/service implementations, firmware, modem/radio support, camera configuration, graphics/display stack, audio DSP and codecs, Wi-Fi/Bluetooth, sensors, fingerprint, GNSS, power/charging and storage/encryption integration. Retain Moto firmware and vendor blobs for hanoip. Never substitute Xiaomi hardware firmware or Xiaomi vendor HALs.

The upstream `extract-files.sh` and `proprietary-files.txt` are available from the [hanoip LineageOS 20 tree](https://github.com/motorola-sm6150-devs/device_motorola_hanoip/tree/lineage-20). Their extraction list is tied to that tree's target branch and stock baseline. Import and audit them only with an authorized XT2135-2 firmware/device source; compare each blob/API and license before use. Do not place extracted proprietary output in Git.

For each subsystem, record source and hash, service/interface version, VINTF declaration, SELinux rules, required firmware/module dependencies, and observed target-device tests. Current status for every subsystem is **not integrated and untested**.

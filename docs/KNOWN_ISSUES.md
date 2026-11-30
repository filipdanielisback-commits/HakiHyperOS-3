# Known issues and blockers

- The local workspace is not a clone of the GitHub repository, and direct `git` network access is unavailable in this environment. The connected GitHub read API was used to inspect the remote repository.
- The GitHub repository began with one commit and only a 76-byte README. It now pins the known upstream device/kernel/hardware sources as submodules, but still has no vendor blobs, Android framework checkout or HakiHyperOS product.
- No HyperOS 3 donor package has been inspected. Donor version, exact Android build, partition layout and interfaces are unknown.
- The available hanoip LineageOS 20 tree is an older Android 13-era reference. It declares shipping API 30 and target VNDK 30, but has no checked-in VINTF manifest; the current installed vendor interface is unknown.
- A public community SM6150 kernel fork matching the older hanoip tree's source path contains Linux 4.14.190 and `sdmsteppe` configs; it is not an official Motorola repo pin or an Android 16 validated kernel.
- XT2135-2 stock partition map, firmware package, proprietary blobs, boot images, VINTF data and device logs are not available here.
- HyperOS framework integration, proprietary redistribution rights and the legacy Moto vendor's compatibility with Android 16/API 36 are unresolved.
- No Android source checkout or build dependencies are present. No compilation or image generation has been attempted.
- There is no installation package and no verified flash procedure.
- Stage 3's local task folder is not a Git checkout and does not materialize any pinned submodules. Python and Bash executables were unavailable, so the static checker and shell/Python syntax checks could not be run. A normal clone with initialized submodules and those runtimes is required.
- The existing upstream device tree is a LineageOS 20 product, not an Android 16 or HakiHyperOS product. Creating a new product target remains gated on a selected Android 16 manifest and a successful Motorola-vendor baseline bring-up.
- LineageOS 23.2 is selected as the Android 16 base candidate and its manifest commit is pinned, but project refs in `default.xml` still point to moving branch refs. A resolved `repo manifest -r` lockfile is still needed.
- The pinned hanoip BoardConfig requests `vendor/ext_config/lineage-moto-sdmsteppe.config`, which is missing from the pinned SM6150 kernel tree. Four other listed fragments are present.
- The active machine is Windows with 8 logical CPUs, approximately 16 GiB RAM and 112 GiB free disk. WSL is denied by the environment; AOSP's current Linux, memory and storage requirements are not met, so no platform source sync or Android build was attempted.
- Pinned source checkouts were fetched manually because Git for Windows' submodule helper fails to start in the sandbox. The kernel tree is sparse on disk due to Windows-reserved filenames, though its full Git object history is present.

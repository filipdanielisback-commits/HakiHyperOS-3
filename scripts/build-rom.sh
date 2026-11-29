#!/usr/bin/env bash
set -euo pipefail

die() { printf 'ERROR: %s\n' "$*" >&2; exit 1; }

[[ "$(uname -s)" == Linux ]] || die "Android platform builds require a supported Linux host."
[[ -f build/envsetup.sh ]] || die "Run from the root of a complete Android source checkout (build/envsetup.sh is missing)."
[[ -d device/motorola/hanoip ]] || die "device/motorola/hanoip is missing; no product configuration is available."
[[ -f device/motorola/hanoip/AndroidProducts.mk ]] || die "The hanoip product makefile is missing."

PRODUCT="${HAKI_PRODUCT:-}"
[[ -n "$PRODUCT" ]] || die "Set HAKI_PRODUCT to a verified product name after syncing a compatible device tree."
source build/envsetup.sh
lunch "${PRODUCT}-userdebug"
command -v mka >/dev/null 2>&1 || die "Build wrapper mka is unavailable after environment setup."
mka

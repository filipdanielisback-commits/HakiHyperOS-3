#!/usr/bin/env bash
# Read-only, privacy-limited Moto G60 evidence collector. Never writes to the phone.
set -u

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd -- "${SCRIPT_DIR}/.." && pwd)"

if ! command -v adb >/dev/null 2>&1; then
    echo "ERROR: adb was not found. Install Android platform-tools and add adb to PATH." >&2
    exit 127
fi
if ! command -v date >/dev/null 2>&1; then
    echo "ERROR: date is required to name the local audit directory." >&2
    exit 127
fi

device_listing="$(adb devices 2>/dev/null)" || {
    echo "ERROR: adb could not list devices. Check the platform-tools installation." >&2
    exit 1
}

authorized_count="$(printf '%s\n' "$device_listing" | awk 'NR > 1 && $2 == "device" { n++ } END { print n + 0 }')"
unauthorized_count="$(printf '%s\n' "$device_listing" | awk 'NR > 1 && $2 == "unauthorized" { n++ } END { print n + 0 }')"
selected_device=""

if [ -n "${ANDROID_SERIAL:-}" ]; then
    selected_device="$(printf '%s\n' "$device_listing" | awk -v wanted="$ANDROID_SERIAL" 'NR > 1 && $1 == wanted && $2 == "device" { print $1; exit }')"
    if [ -z "$selected_device" ]; then
        echo "ERROR: ANDROID_SERIAL does not select a connected, authorized device. Its value was not saved." >&2
        exit 2
    fi
elif [ "$authorized_count" -eq 1 ]; then
    selected_device="$(printf '%s\n' "$device_listing" | awk 'NR > 1 && $2 == "device" { print $1; exit }')"
elif [ "$authorized_count" -gt 1 ]; then
    echo "ERROR: multiple authorized devices are connected. Set ANDROID_SERIAL in your local shell and rerun; it will not be written to the audit." >&2
    exit 2
else
    if [ "$unauthorized_count" -gt 0 ]; then
        echo "No authorized device is available. If this is your XT2135-2, unlock it and review the USB debugging authorization prompt." >&2
    else
        echo "No Android device is connected. Connect your authorized Moto G60 by USB, then rerun this script." >&2
    fi
    echo "The collector did not create an audit directory or change device settings." >&2
    exit 3
fi

if ! adb -s "$selected_device" get-state >/dev/null 2>&1; then
    echo "ERROR: the selected device is not ready or authorized. Check its screen and USB connection." >&2
    exit 3
fi

output_base="${1:-${REPO_ROOT}/work/device-audits}"
timestamp="$(date -u +%Y%m%dT%H%M%SZ)"
audit_dir="${output_base%/}/hanoip-device-audit-${timestamp}"
if ! mkdir -p -- "$audit_dir"; then
    echo "ERROR: could not create the local audit directory." >&2
    exit 1
fi

cat > "${audit_dir}/audit-metadata.txt" <<EOF
audit_name=hanoip-device-audit
captured_at_utc=${timestamp}
collector=collect-hanoip-device-info.sh
collection_mode=adb-read-only
device_serial=NOT_COLLECTED
EOF

properties=(
    ro.product.model
    ro.product.device
    ro.product.vendor.device
    ro.product.name
    ro.build.version.release
    ro.build.version.sdk
    ro.build.fingerprint
    ro.build.version.security_patch
    ro.product.cpu.abi
    ro.product.cpu.abilist
    ro.board.platform
    ro.hardware
    ro.boot.hardware
    ro.vendor.build.version.sdk
    ro.vendor.api_level
    ro.vndk.version
    ro.product.vndk.version
    ro.product.first_api_level
    ro.board.first_api_level
    ro.boot.verifiedbootstate
    ro.boot.vbmeta.device_state
    ro.boot.flash.locked
    ro.boot.avb_version
    ro.boot.vbmeta.avb_version
    ro.boot.vbmeta.digest
    ro.boot.slot
    ro.boot.slot_suffix
)

{
    echo "# Allowlisted Android properties; empty values are reported as unavailable."
    for property in "${properties[@]}"; do
        value="$(adb -s "$selected_device" shell getprop "$property" 2>/dev/null | tr -d '\r\n')"
        if [ -n "$value" ]; then
            printf '%s=%s\n' "$property" "$value"
        else
            printf '%s=UNAVAILABLE\n' "$property"
        fi
    done
} > "${audit_dir}/device-properties.txt"

{
    echo "# Kernel release only; no kernel or partition image is copied."
    kernel_release="$(adb -s "$selected_device" shell uname -r 2>/dev/null | tr -d '\r')"
    if [ -n "$kernel_release" ]; then
        printf '%s\n' "$kernel_release"
    else
        echo "UNAVAILABLE"
    fi
} > "${audit_dir}/kernel.txt"

{
    echo "# Verified Boot / AVB-related allowlisted properties."
    for property in ro.boot.verifiedbootstate ro.boot.vbmeta.device_state ro.boot.flash.locked ro.boot.avb_version ro.boot.vbmeta.avb_version ro.boot.vbmeta.digest; do
        value="$(adb -s "$selected_device" shell getprop "$property" 2>/dev/null | tr -d '\r\n')"
        if [ -n "$value" ]; then printf '%s=%s\n' "$property" "$value"; else printf '%s=UNAVAILABLE\n' "$property"; fi
    done
} > "${audit_dir}/verified-boot.txt"

{
    echo "# Boot slot properties; unavailable on devices without readable slot metadata."
    for property in ro.boot.slot ro.boot.slot_suffix ro.build.ab_update; do
        value="$(adb -s "$selected_device" shell getprop "$property" 2>/dev/null | tr -d '\r\n')"
        if [ -n "$value" ]; then printf '%s=%s\n' "$property" "$value"; else printf '%s=UNAVAILABLE\n' "$property"; fi
    done
} > "${audit_dir}/boot-slot.txt"

{
    echo "# Read-only block metadata and directory listings; no block contents are read."
    echo "## /proc/partitions"
    if ! adb -s "$selected_device" shell cat /proc/partitions 2>/dev/null; then echo "UNAVAILABLE: /proc/partitions"; fi
    for path in /dev/block/by-name /dev/block/bootdevice/by-name /dev/block/mapper; do
        echo "## ${path}"
        if ! adb -s "$selected_device" shell ls -la "$path" 2>/dev/null; then echo "UNAVAILABLE: ${path}"; fi
    done
} > "${audit_dir}/partitions.txt"

{
    echo "# VINTF XML declarations only; compatibility matching is not performed by this collector."
    if ! adb -s "$selected_device" shell 'found=0; for f in /vendor/etc/vintf/manifest.xml /vendor/etc/vintf/manifest/*.xml /vendor/etc/vintf/compatibility_matrix*.xml /odm/etc/vintf/manifest.xml /odm/etc/vintf/manifest/*.xml /odm/etc/vintf/compatibility_matrix*.xml /system/etc/vintf/compatibility_matrix.xml /system/etc/vintf/compatibility_matrix.*.xml /system_ext/etc/vintf/manifest.xml /system_ext/etc/vintf/manifest/*.xml; do [ -f "$f" ] || continue; found=1; echo "### $f"; cat "$f" 2>/dev/null || echo "UNAVAILABLE: read denied"; done; [ "$found" -eq 1 ] || echo "UNAVAILABLE: no readable VINTF XML at standard paths"' 2>/dev/null; then
        echo "UNAVAILABLE: VINTF metadata could not be read"
    fi
} > "${audit_dir}/vintf.txt"

{
    echo "# Logical partition metadata only; lpdump is read-only and no image data is copied."
    if ! adb -s "$selected_device" shell 'if command -v lpdump >/dev/null 2>&1; then lpdump; else echo "UNAVAILABLE: lpdump is not installed or not accessible"; fi' 2>/dev/null; then
        echo "UNAVAILABLE: dynamic partition metadata could not be read"
    fi
} > "${audit_dir}/dynamic-partitions.txt"

echo "Read-only collection finished. Review the files in: ${audit_dir}"
echo "The device serial and personal data were not collected. Run scripts/audit-hanoip-device.py on this directory to produce a Markdown review."

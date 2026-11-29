#!/usr/bin/env bash
set -uo pipefail
umask 077

die() { printf 'ERROR: %s\n' "$*" >&2; exit 1; }

command -v adb >/dev/null 2>&1 || die "adb is not installed or not on PATH. Install Android platform-tools and retry."

# Keep device serials in memory only. Never write them into the report or console.
connected_listing="$(adb devices 2>/dev/null | awk 'NR > 1 && $2 == "device" { print $1 }')"
connected_devices=()
while IFS= read -r serial; do
    [[ -n "$serial" ]] && connected_devices+=("$serial")
done <<<"$connected_listing"
if [[ -n "${ANDROID_SERIAL:-}" ]]; then
    found=0
    for serial in "${connected_devices[@]}"; do
        [[ "$serial" == "$ANDROID_SERIAL" ]] && found=1
    done
    [[ "$found" == 1 ]] || die "ANDROID_SERIAL does not identify an authorized connected device."
    target_serial="$ANDROID_SERIAL"
else
    [[ "${#connected_devices[@]}" -eq 1 ]] || die "Connect exactly one authorized Android device, or set ANDROID_SERIAL to select one. No device identifiers were saved."
    target_serial="${connected_devices[0]}"
fi

stamp="$(date -u +%Y%m%dT%H%M%SZ)"
output_dir="${1:-$PWD/work/device-info/$stamp}"
mkdir -p -- "$output_dir" || die "Cannot create output directory."
report="$output_dir/device-info.txt"
[[ ! -e "$report" ]] || die "Refusing to overwrite an existing report: $report"
adb_cmd=(adb -s "$target_serial")

{
    printf 'Moto G60 read-only device information\n'
    printf 'Collected UTC: %s\n' "$stamp"
    printf 'Collection method: ADB shell read commands; no root, writes, or settings changes\n\n'

    printf '== Whitelisted non-sensitive Android properties ==\n'
    properties=(
        ro.product.manufacturer
        ro.product.model
        ro.product.device
        ro.product.name
        ro.build.version.release
        ro.build.version.sdk
        ro.build.version.security_patch
        ro.build.id
        ro.build.fingerprint
        ro.product.cpu.abilist
        ro.product.cpu.abilist64
        ro.product.cpu.abilist32
        ro.board.platform
        ro.boot.hardware
        ro.boot.slot_suffix
    )
    for property in "${properties[@]}"; do
        if value="$("${adb_cmd[@]}" shell getprop "$property" 2>/dev/null)"; then
            value="${value//$'\r'/}"
            printf '%s=%s\n' "$property" "$value"
        else
            printf '%s=[unavailable]\n' "$property"
        fi
    done

    printf '\n== Kernel ==\n'
    if ! "${adb_cmd[@]}" shell uname -r 2>&1; then printf '[unavailable]\n'; fi

    printf '\n== Read-only partition information ==\n'
    printf '%s\n' '-- /proc/partitions'
    if ! "${adb_cmd[@]}" shell cat /proc/partitions 2>&1; then printf '[not readable without elevated access]\n'; fi
    for path in /dev/block/by-name /dev/block/bootdevice/by-name /dev/block/mapper; do
        printf '\n%s\n' "-- $path"
        if ! "${adb_cmd[@]}" shell ls -l "$path" 2>&1; then printf '[not readable without elevated access]\n'; fi
    done

    printf '\nCollection is complete. No serial, IMEI, account, credential, key, or user file was requested.\n'
} >"$report" 2>&1

printf 'Saved read-only device report to %s\n' "$report"

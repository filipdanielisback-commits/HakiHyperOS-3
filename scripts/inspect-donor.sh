#!/usr/bin/env bash
set -uo pipefail
umask 077

usage() {
    printf 'Usage: %s <donor-package-or-image> [output-directory]\n' "$0" >&2
    exit 2
}

[[ $# -ge 1 && $# -le 2 ]] || usage
package="$1"
[[ -f "$package" && -r "$package" ]] || { printf 'ERROR: package must be a readable regular file.\n' >&2; exit 2; }
package="$(cd -- "$(dirname -- "$package")" && pwd -P)/$(basename -- "$package")"

stamp="$(date -u +%Y%m%dT%H%M%SZ)"
output_dir="${2:-$PWD/work/donor-inspections/$stamp}"
mkdir -p -- "$output_dir" || { printf 'ERROR: cannot create output directory.\n' >&2; exit 2; }
output_dir="$(cd -- "$output_dir" && pwd -P)"
[[ "$package" != "$output_dir" && "$package" != "$output_dir"/* ]] || { printf 'ERROR: output directory must not contain the original package.\n' >&2; exit 2; }
report="$output_dir/inspection-report.txt"
[[ ! -e "$report" ]] || { printf 'ERROR: refusing to overwrite %s\n' "$report" >&2; exit 2; }

inspector="$(cd -- "$(dirname -- "$0")/../tools/donor-inspector" && pwd -P)/inspect_donor.py"
status=0
{
    printf 'Read-only donor package inspection\n'
    printf 'Collected UTC: %s\n' "$stamp"
    printf 'Original package path: %s\n\n' "$package"
    printf '== Inspection tool availability ==\n'
    for tool in python3 file sha256sum shasum unzip zipinfo tar 7z timeout avbtool lpdump; do
        if command -v "$tool" >/dev/null 2>&1; then
            printf '%s: available\n' "$tool"
        else
            printf '%s: MISSING (some optional inspection paths may be unavailable)\n' "$tool"
        fi
    done
    printf '\n== Package inspection ==\n'
    if command -v file >/dev/null 2>&1; then
        printf 'file(1) identification: '
        file --brief -- "$package" 2>&1 || true
    else
        printf 'file(1) identification unavailable; signature sniffing is used by the Python utility.\n'
    fi
    if command -v python3 >/dev/null 2>&1; then
        python3 "$inspector" "$package" "$output_dir" || status=$?
        case "$package" in
            *.7z|*.7Z|*.rar|*.RAR)
                if command -v 7z >/dev/null 2>&1 && command -v timeout >/dev/null 2>&1; then
                    printf '\n== 7-Zip listing (list mode only; no extraction) ==\n'
                    if timeout 30s 7z l -slt "$package" >"$output_dir/7z-archive-list.txt" 2>&1; then
                        awk '
                            $0 == "----------" { in_entries = 1; next }
                            in_entries && /^Path = / {
                                name = substr($0, 8)
                                leaf = name
                                sub(/^.*\//, "", leaf)
                                leaf = tolower(leaf)
                                if (leaf ~ /^(boot|init_boot|vendor_boot|dtbo|system|system_ext|product|vendor|odm|super|vbmeta|recovery|vendor_dlkm|odm_dlkm)(_[ab])?\.img$/ || leaf == "payload.bin") print name
                            }
                        ' "$output_dir/7z-archive-list.txt" >"$output_dir/partition-image-candidates-7z.txt"
                        printf 'Archive listing saved to %s/7z-archive-list.txt\n' "$output_dir"
                        printf 'Partition-image candidates saved to %s/partition-image-candidates-7z.txt\n' "$output_dir"
                    else
                        printf '7-Zip could not list this package.\n'
                        status=2
                    fi
                elif command -v 7z >/dev/null 2>&1; then
                    printf '\n7-Zip/RAR contents not listed: timeout tool is missing, so list mode was skipped.\n'
                else
                    printf '\n7-Zip/RAR contents not listed: optional 7z tool is missing.\n'
                fi
                ;;
        esac
    else
        printf 'Python 3 is required for safe archive inventory and allowlisted ZIP metadata inspection.\n'
        if command -v sha256sum >/dev/null 2>&1; then
            sha256sum -- "$package" || status=$?
        elif command -v shasum >/dev/null 2>&1; then
            shasum -a 256 -- "$package" || status=$?
        elif command -v openssl >/dev/null 2>&1; then
            openssl dgst -sha256 "$package" || status=$?
        else
            printf 'SHA-256 unavailable: Python 3 and sha256sum/shasum/openssl are missing.\n'
            status=127
        fi
        printf 'No archive contents were extracted; archive listing and metadata scan were skipped because Python 3 is missing.\n'
        status=127
    fi
    printf '\nNo archive members were extracted or executed. The original package was opened read-only.\n'
} >"$report" 2>&1

printf 'Saved donor inspection report to %s\n' "$report"
exit "$status"

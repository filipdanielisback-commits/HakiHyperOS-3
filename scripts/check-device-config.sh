#!/usr/bin/env bash
# Static source/configuration audit for a materialized HakiHyperOS-3 checkout.
# This does not run the Android build system or establish ROM compatibility.
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd -- "${SCRIPT_DIR}/.." && pwd)"

if ! command -v python3 >/dev/null 2>&1; then
    echo "ERROR: python3 is required for the static configuration audit." >&2
    exit 127
fi

exec python3 "${REPO_ROOT}/tools/check_device_config.py" --root "${REPO_ROOT}" "$@"

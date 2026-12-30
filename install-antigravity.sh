#!/usr/bin/env bash
set -euo pipefail

# Install Antigravity SEO for Google Antigravity (App, IDE, agy CLI, SDK).
# Wraps scripts/install_antigravity_package.py.
#
# Examples:
#   ./install-antigravity.sh
#   ./install-antigravity.sh --skip-browser
#   ./install-antigravity.sh --no-setup
#   ./install-antigravity.sh --workspace /path/to/repo
#   ./install-antigravity.sh --uninstall

script_dir="$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
installer="${script_dir}/scripts/install_antigravity_package.py"

if [[ ! -f "${installer}" ]]; then
    echo "Antigravity SEO installer script is missing: ${installer}" >&2
    exit 2
fi

py_bin=""
if [[ -n "${ANTIGRAVITY_SEO_PYTHON:-}" ]] && command -v "${ANTIGRAVITY_SEO_PYTHON}" >/dev/null 2>&1; then
    py_bin="${ANTIGRAVITY_SEO_PYTHON}"
elif command -v python3 >/dev/null 2>&1; then
    py_bin="python3"
elif command -v python >/dev/null 2>&1; then
    py_bin="python"
else
    echo "Python 3.11 to 3.14 is required to run install-antigravity.sh." >&2
    exit 2
fi

exec "${py_bin}" "${installer}" "$@"

#!/usr/bin/env bash
set -euo pipefail

# Install, list, or uninstall optional Antigravity SEO extensions.
# Writes MCP entries to ~/.gemini/config/plugins/antigravity-seo/mcp_config.json
# (or ~/.gemini/config/mcp_config.json with --global).

script_dir="$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
installer="${script_dir}/../scripts/install_antigravity_extension.py"

if [[ ! -f "${installer}" ]]; then
    echo "Extension installer script is missing: ${installer}" >&2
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
    echo "Python 3.11 to 3.14 is required." >&2
    exit 2
fi

exec "${py_bin}" "${installer}" "$@"

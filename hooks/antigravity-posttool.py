#!/usr/bin/env python3
"""Antigravity PostToolUse adapter for JSON-LD Schema.org validation.

Reads Google Antigravity's camelCase PostToolUse payload (toolCall.args), runs
hooks/validate-schema.py's validate_jsonld() on edited HTML/template/JSON-LD
files, and emits strict Antigravity protojson:
  {}                                  when clean or non-applicable
  {"overwriteResult": "<message>"}    when critical errors or warnings exist
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

MAX_STDIN_BYTES = 16 * 1024 * 1024

_HOOKS_DIR = Path(__file__).resolve().parent
_VALIDATOR_PATH = _HOOKS_DIR / "validate-schema.py"
_VALID_EXTENSIONS = (".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte", ".astro", ".jsonld", ".php")
_CRITICAL_KEYWORDS = (
    "placeholder",
    "deprecated",
    "retired",
    "invalid json",
    "script-tag breakout",
    "unsafe html sequence",
)


def _load_validator():
    spec = importlib.util.spec_from_file_location("validate_schema", _VALIDATOR_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load {_VALIDATOR_PATH}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _extract_filepath(payload: dict[str, Any]) -> str | None:
    tool_call = payload.get("toolCall")
    args = tool_call.get("args") if isinstance(tool_call, dict) else None
    if not isinstance(args, dict):
        args = payload.get("tool_input") or payload.get("toolInput")
    if not isinstance(args, dict):
        return None
    for key in ("Path", "TargetFile", "targetFile", "file_path", "filePath", "path"):
        val = args.get(key)
        if isinstance(val, str) and val.strip():
            return val.strip()
    return None


def main() -> int:
    try:
        if sys.stdin.isatty():
            sys.stdout.write("{}\n")
            return 0
        raw = sys.stdin.read(MAX_STDIN_BYTES + 1)
        if not raw or not raw.strip() or len(raw) > MAX_STDIN_BYTES:
            sys.stdout.write("{}\n")
            return 0
        payload = json.loads(raw)
        if not isinstance(payload, dict) or payload.get("error"):
            sys.stdout.write("{}\n")
            return 0
    except (OSError, UnicodeError, ValueError, RecursionError):
        sys.stdout.write("{}\n")
        return 0

    filepath = _extract_filepath(payload)
    if not filepath or not filepath.lower().endswith(_VALID_EXTENSIONS):
        sys.stdout.write("{}\n")
        return 0

    path = Path(filepath)
    if not path.is_file():
        sys.stdout.write("{}\n")
        return 0

    try:
        content = path.read_text(encoding="utf-8", errors="replace")
        validator = _load_validator()
        errors = validator.validate_jsonld(content, str(path))
    except Exception:
        sys.stdout.write("{}\n")
        return 0

    if not errors:
        sys.stdout.write("{}\n")
        return 0

    critical = [e for e in errors if any(kw in e.lower() for kw in _CRITICAL_KEYWORDS)]
    warnings = [e for e in errors if e not in critical]

    lines = [f"File updated: {filepath}", ""]
    if critical:
        lines.append("Schema.org JSON-LD validation ERRORS (fix before shipping):")
        lines.extend(f"- {e}" for e in critical)
    if warnings:
        if critical:
            lines.append("")
        lines.append("Schema.org JSON-LD validation warnings:")
        lines.extend(f"- {w}" for w in warnings)

    sys.stdout.write(json.dumps({"overwriteResult": "\n".join(lines)}) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

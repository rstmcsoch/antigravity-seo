#!/usr/bin/env python3
"""Antigravity PreToolUse adapter for antigravity-seo security and cost guards.

Translates Google Antigravity's camelCase PreToolUse hook payload
(toolCall.name / toolCall.args) into hooks/pretool-guard.py's evaluator and
emits strict Antigravity protojson:
  {"decision": "allow" | "deny" | "ask", "reason": "..."}

Protects:
1. Antigravity SEO and legacy Claude SEO credential stores
   (~/.config/antigravity-seo/*, ~/.config/claude-seo/*,
   $ANTIGRAVITY_SEO_PROFILE_DIR/*, $CLAUDE_SEO_PROFILE_DIR/*,
   $ANTIGRAVITY_SEO_CONFIG_DIR/*, $CLAUDE_SEO_CONFIG_DIR/*, and .shopify-env)
2. PostHog read-only gate for MCP exec tools
3. DataForSEO daily budget and per-call cost gate for MCP tools
"""

from __future__ import annotations

import importlib.util
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

MAX_STDIN_BYTES = 16 * 1024 * 1024

_HOOKS_DIR = Path(__file__).resolve().parent
_GUARD_PATH = _HOOKS_DIR / "pretool-guard.py"

_TOOL_NAME_MAP = {
    "read_file": "Read",
    "write_file": "Write",
    "edit_file": "Edit",
    "view_file": "Read",
    "write_to_file": "Write",
    "replace_file_content": "Edit",
    "grep_search": "Grep",
    "find_by_name": "Glob",
}

_ANTIGRAVITY_CONFIG_RE = re.compile(
    r"(\.config[\\/]+antigravity-seo|\.gemini[\\/]+config[\\/]+mcp_config\.json)",
    re.IGNORECASE,
)


def _load_guard():
    spec = importlib.util.spec_from_file_location("pretool_guard", _GUARD_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load {_GUARD_PATH}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _emit(decision: str, reason: str = "") -> int:
    payload: dict[str, Any] = {"decision": decision}
    if reason:
        payload["reason"] = reason
    sys.stdout.write(json.dumps(payload) + "\n")
    return 0


def _normalize_tool_input(tool_name: str, args: Any) -> dict[str, Any]:
    if not isinstance(args, dict):
        return {}
    out = dict(args)
    if "file_path" not in out:
        for key in ("Path", "AbsolutePath", "TargetFile", "filePath", "path"):
            if isinstance(args.get(key), str) and args.get(key):
                out["file_path"] = args[key]
                break
    if "path" not in out:
        for key in ("SearchPath", "SearchDirectory", "DirectoryPath", "Path", "AbsolutePath"):
            if isinstance(args.get(key), str) and args.get(key):
                out["path"] = args[key]
                break
    if "pattern" not in out:
        for key in ("Query", "Pattern", "query"):
            if isinstance(args.get(key), str) and args.get(key):
                out["pattern"] = args[key]
                break
    if tool_name == "call_mcp_tool":
        inner = args.get("Arguments")
        if isinstance(inner, dict):
            out.update(inner)
    return out


def _effective_tool_name(raw_name: str, args: Any) -> str:
    if raw_name == "call_mcp_tool" and isinstance(args, dict):
        server = str(args.get("ServerName") or "").strip().lower()
        tool = str(args.get("ToolName") or "").strip().lower()
        if server and tool:
            return f"mcp__{server}__{tool}"
    # Normalize Antigravity eager MCP tool names (mcp_<server>_<tool>) to Claude form.
    lower = raw_name.lower()
    if lower.startswith("mcp_") and not lower.startswith("mcp__"):
        rest = lower[4:]
        if "_" in rest:
            server, tool = rest.split("_", 1)
            if server and tool:
                return f"mcp__{server}__{tool}"
    return _TOOL_NAME_MAP.get(raw_name, raw_name)


def _check_antigravity_store(raw_name: str, tool_input: dict[str, Any]) -> tuple[str, str] | None:
    if raw_name not in _TOOL_NAME_MAP:
        return None
    env_dirs = []
    for var in ("ANTIGRAVITY_SEO_PROFILE_DIR", "ANTIGRAVITY_SEO_CONFIG_DIR"):
        val = os.environ.get(var, "").strip()
        if val:
            env_dirs.append(os.path.realpath(os.path.expanduser(val)))
    home = os.path.realpath(os.path.expanduser("~"))
    isolated_dir = os.path.join(home, ".config", "antigravity-seo")
    env_dirs.append(isolated_dir)
    shared_mcp = os.path.join(home, ".gemini", "config", "mcp_config.json")

    candidates: list[str] = []
    for key in ("file_path", "path", "pattern", "Path", "AbsolutePath", "TargetFile"):
        val = tool_input.get(key)
        if isinstance(val, str) and val.strip():
            candidates.append(val.strip())

    for raw_val in candidates:
        expanded = os.path.expanduser(raw_val)
        resolved = os.path.normcase(os.path.realpath(expanded))
        for base in env_dirs:
            norm_base = os.path.normcase(base)
            try:
                if os.path.commonpath([resolved, norm_base]) == norm_base:
                    return (
                        "deny",
                        f"Direct {raw_name} access to '{raw_val}' targets the isolated "
                        "antigravity-seo credential store (~/.config/antigravity-seo or "
                        "$ANTIGRAVITY_SEO_PROFILE_DIR). Use the bundled auth scripts instead.",
                    )
            except ValueError:
                continue
        if _ANTIGRAVITY_CONFIG_RE.search(raw_val) and "mcp_config.json" not in raw_val.lower():
            return (
                "deny",
                f"Direct {raw_name} access to '{raw_val}' targets the isolated "
                "antigravity-seo credential store. Use the bundled auth scripts instead.",
            )
        if resolved == os.path.normcase(os.path.realpath(shared_mcp)):
            return (
                "ask",
                f"Direct {raw_name} access to '{raw_val}' targets ~/.gemini/config/mcp_config.json, "
                "which may contain MCP secrets. Confirm before proceeding.",
            )
    return None


def main() -> int:
    try:
        if sys.stdin.isatty():
            return _emit("allow")
        raw = sys.stdin.read(MAX_STDIN_BYTES + 1)
        if not raw or not raw.strip() or len(raw) > MAX_STDIN_BYTES:
            return _emit("allow")
        payload = json.loads(raw)
        if not isinstance(payload, dict):
            return _emit("allow")
    except (OSError, UnicodeError, ValueError, RecursionError):
        return _emit("allow")

    tool_call = payload.get("toolCall")
    if isinstance(tool_call, dict):
        raw_name = str(tool_call.get("name") or "").strip()
        raw_args = tool_call.get("args")
    else:
        raw_name = str(payload.get("tool_name") or payload.get("toolName") or "").strip()
        raw_args = payload.get("tool_input") or payload.get("toolInput")

    if not raw_name:
        return _emit("allow")

    tool_input = _normalize_tool_input(raw_name, raw_args)

    ag_check = _check_antigravity_store(raw_name, tool_input)
    if ag_check is not None:
        return _emit(ag_check[0], ag_check[1])

    effective_name = _effective_tool_name(raw_name, raw_args)
    try:
        guard = _load_guard()
        decision, reason = guard.evaluate_event(
            {"tool_name": effective_name, "tool_input": tool_input}
        )
    except Exception:
        return _emit("allow")

    if decision == "block":
        return _emit("deny", reason)
    if decision == "ask":
        return _emit("ask", reason)
    return _emit("allow")


if __name__ == "__main__":
    raise SystemExit(main())

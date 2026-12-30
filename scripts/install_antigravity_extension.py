#!/usr/bin/env python3
"""Install, list, or uninstall optional extensions for Antigravity SEO.

Writes MCP server definitions into Antigravity's native mcp_config.json schema:
  {"mcpServers": {"<name>": {...}}}

By default configures the plugin-scoped mcp_config.json under:
  ~/.gemini/config/plugins/antigravity-seo/mcp_config.json

Pass --global to write ~/.gemini/config/mcp_config.json instead. A timestamped
backup (.bak) is saved before modifying an existing file.

Usage:
  python3 scripts/install_antigravity_extension.py --list
  python3 scripts/install_antigravity_extension.py dataforseo --dry-run
  python3 scripts/install_antigravity_extension.py firecrawl
  python3 scripts/install_antigravity_extension.py --uninstall dataforseo
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
EXTENSIONS_DIR = ROOT / "extensions"

# Extension catalog: type ("mcp" or "api") and default MCP server definition.
# Placeholder values use ${ENV_VAR} syntax so secrets are never written into config.
EXTENSION_SPECS: dict[str, dict[str, Any]] = {
    "banana": {
        "type": "mcp",
        "description": "AI image generation via nanobanana-mcp (Gemini)",
        "mcp_name": "nanobanana",
        "mcp_config": {
            "command": "npx",
            "args": ["-y", "nanobanana-mcp"],
            "env": {"GEMINI_API_KEY": "${GEMINI_API_KEY}"},
        },
    },
    "bing-webmaster": {
        "type": "api",
        "description": "Bing Webmaster Tools API and IndexNow submission (REST, no MCP)",
    },
    "dataforseo": {
        "type": "mcp",
        "description": "Live SERP, keyword, backlink, and AI visibility data (paid account)",
        "mcp_name": "dataforseo",
        "mcp_config": {
            "command": "npx",
            "args": ["-y", "dataforseo-mcp-server"],
            "env": {
                "DATAFORSEO_USERNAME": "${DATAFORSEO_USERNAME}",
                "DATAFORSEO_PASSWORD": "${DATAFORSEO_PASSWORD}",
            },
        },
    },
    "firecrawl": {
        "type": "mcp",
        "description": "JS-heavy crawling and site mapping via Firecrawl (account required)",
        "mcp_name": "firecrawl",
        "mcp_config": {
            "command": "npx",
            "args": ["-y", "firecrawl-mcp"],
            "env": {"FIRECRAWL_API_KEY": "${FIRECRAWL_API_KEY}"},
        },
    },
    "matomo": {
        "type": "api",
        "description": "Matomo Reporting API integration (REST, no MCP)",
    },
    "posthog": {
        "type": "mcp",
        "description": "PostHog product analytics (Streamable HTTP MCP, read-only guarded)",
        "mcp_name": "posthog",
        "mcp_config": {"url": "https://mcp.posthog.com/mcp"},
    },
    "shopify": {
        "type": "api",
        "description": "Signed sitemap crawl for Shopify stores you administer (CLI, no MCP)",
    },
    "unlighthouse": {
        "type": "cli",
        "description": "Site-wide multi-page Lighthouse audits via Node.js CLI (no MCP)",
    },
}


def antigravity_config_dir() -> Path:
    override = os.environ.get("ANTIGRAVITY_CONFIG_DIR", "").strip()
    if override:
        return Path(override).expanduser()
    return Path.home() / ".gemini" / "config"


def target_plugin_dir() -> Path:
    return antigravity_config_dir() / "plugins" / "antigravity-seo"


def target_mcp_config(use_global: bool) -> Path:
    if use_global:
        return antigravity_config_dir() / "mcp_config.json"
    return target_plugin_dir() / "mcp_config.json"


def _load_json(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise SystemExit(f"Expected JSON object in {path}")
    return data


def _save_json_with_backup(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_file():
        shutil.copy2(path, path.with_suffix(path.suffix + ".bak"))
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def _mask_env(cfg: dict[str, Any]) -> dict[str, Any]:
    masked = dict(cfg)
    if isinstance(masked.get("env"), dict):
        masked["env"] = {k: "<env>" for k in masked["env"]}
    return masked


def list_extensions() -> dict[str, Any]:
    items = []
    for name in sorted(EXTENSION_SPECS):
        spec = EXTENSION_SPECS[name]
        items.append(
            {
                "name": name,
                "type": spec["type"],
                "available": (EXTENSIONS_DIR / name).is_dir(),
                "description": spec["description"],
                "mcp_name": spec.get("mcp_name"),
            }
        )
    return {"extensions": items}


def install_extension(
    name: str, *, use_global: bool = False, dry_run: bool = False
) -> dict[str, Any]:
    if name not in EXTENSION_SPECS:
        raise SystemExit(
            f"Unknown extension {name!r}. Valid options: {', '.join(sorted(EXTENSION_SPECS))}"
        )
    spec = EXTENSION_SPECS[name]
    ext_dir = EXTENSIONS_DIR / name
    if not ext_dir.is_dir():
        raise SystemExit(f"Extension directory missing: {ext_dir}")

    result: dict[str, Any] = {
        "extension": name,
        "type": spec["type"],
        "dry_run": dry_run,
    }

    if spec["type"] == "mcp":
        mcp_path = target_mcp_config(use_global)
        mcp_name = spec["mcp_name"]
        mcp_entry = spec["mcp_config"]
        result["mcp_config_path"] = str(mcp_path)
        result["mcp_server"] = mcp_name
        result["entry"] = _mask_env(mcp_entry)
        if not dry_run:
            data = _load_json(mcp_path)
            servers = data.setdefault("mcpServers", {})
            if not isinstance(servers, dict):
                raise SystemExit(f"Invalid mcpServers field in {mcp_path}")
            servers[mcp_name] = mcp_entry
            _save_json_with_backup(mcp_path, data)
    else:
        result["note"] = (
            f"{name} uses a {spec['type'].upper()} integration (no MCP server entry required). "
            f"See extensions/{name}/docs/ for setup instructions."
        )

    return result


def uninstall_extension(
    name: str, *, use_global: bool = False, dry_run: bool = False
) -> dict[str, Any]:
    if name not in EXTENSION_SPECS:
        raise SystemExit(
            f"Unknown extension {name!r}. Valid options: {', '.join(sorted(EXTENSION_SPECS))}"
        )
    spec = EXTENSION_SPECS[name]
    result: dict[str, Any] = {"extension": name, "dry_run": dry_run}
    if spec["type"] != "mcp":
        result["status"] = "no-mcp-entry"
        return result

    mcp_path = target_mcp_config(use_global)
    mcp_name = spec["mcp_name"]
    result["mcp_config_path"] = str(mcp_path)
    if not mcp_path.is_file():
        result["status"] = "not-configured"
        return result

    data = _load_json(mcp_path)
    servers = data.get("mcpServers")
    if isinstance(servers, dict) and mcp_name in servers:
        if not dry_run:
            del servers[mcp_name]
            if not servers:
                data.pop("mcpServers", None)
            _save_json_with_backup(mcp_path, data)
        result["status"] = "would-remove" if dry_run else "removed"
    else:
        result["status"] = "not-configured"
    return result


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Manage optional extensions for Antigravity SEO."
    )
    parser.add_argument("extension", nargs="?", help="Extension name to install or uninstall.")
    parser.add_argument("--list", action="store_true", help="List available extensions.")
    parser.add_argument("--uninstall", action="store_true", help="Remove extension MCP entry.")
    parser.add_argument(
        "--global",
        dest="use_global",
        action="store_true",
        help="Write to ~/.gemini/config/mcp_config.json instead of the plugin mcp_config.json.",
    )
    parser.add_argument("--dry-run", action="store_true", help="Show changes without writing.")
    args = parser.parse_args()

    if args.list:
        print(json.dumps(list_extensions(), indent=2))
        return 0
    if not args.extension:
        parser.error("Provide an extension name or pass --list.")

    if args.uninstall:
        out = uninstall_extension(args.extension, use_global=args.use_global, dry_run=args.dry_run)
    else:
        out = install_extension(args.extension, use_global=args.use_global, dry_run=args.dry_run)
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Install or uninstall the Antigravity SEO plugin for Google Antigravity.

Installs globally to ~/.gemini/config/plugins/antigravity-seo/ (overridable
with ANTIGRAVITY_CONFIG_DIR), or installs generated .agents/ files into a
specific project workspace with --workspace <path>.

Usage:
  python3 scripts/install_antigravity_package.py
  python3 scripts/install_antigravity_package.py --skip-browser
  python3 scripts/install_antigravity_package.py --no-setup
  python3 scripts/install_antigravity_package.py --workspace /path/to/repo
  python3 scripts/install_antigravity_package.py --dry-run
  python3 scripts/install_antigravity_package.py --uninstall
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_antigravity  # noqa: E402

PLUGIN_NAME = "antigravity-seo"
MANIFEST_NAME = ".antigravity-seo-manifest"


def config_dir() -> Path:
    override = os.environ.get("ANTIGRAVITY_CONFIG_DIR", "").strip()
    if override:
        return Path(override).expanduser()
    return Path.home() / ".gemini" / "config"


def plugin_dir(base: Path | None = None) -> Path:
    return (base or config_dir()) / "plugins" / PLUGIN_NAME


def _write_manifest(target: Path, entries: list[str]) -> None:
    (target / MANIFEST_NAME).write_text("\n".join(sorted(entries)) + "\n", encoding="utf-8")


def install_global(
    target_dir: Path,
    *,
    setup: bool = True,
    skip_browser: bool = False,
    dry_run: bool = False,
) -> dict[str, object]:
    if dry_run:
        return {
            "mode": "global-plugin",
            "target": str(target_dir),
            "setup": setup,
            "skip_browser": skip_browser,
            "dry_run": True,
        }

    skills_count, agents_count = build_antigravity._build_plugin_dist(
        target_dir, mode="installed"
    )
    entries = [p.name for p in sorted(target_dir.iterdir())]
    _write_manifest(target_dir, entries)

    setup_rc = None
    if setup:
        launcher = target_dir / "scripts" / "antigravity-seo"
        cmd = ["bash", str(launcher), "setup"]
        if os.name == "nt":
            cmd = [
                "powershell",
                "-ExecutionPolicy",
                "Bypass",
                "-File",
                str(target_dir / "scripts" / "antigravity-seo.ps1"),
                "setup",
            ]
        if skip_browser:
            cmd.append("--skip-browser")
        env = os.environ.copy()
        env.setdefault("ANTIGRAVITY_SEO_DATA_DIR", str(target_dir))
        setup_rc = subprocess.run(cmd, check=False, env=env).returncode

    return {
        "mode": "global-plugin",
        "target": str(target_dir),
        "skills": skills_count,
        "subagents": agents_count,
        "setup_exit_code": setup_rc,
    }


def install_workspace(workspace: Path, *, dry_run: bool = False) -> dict[str, object]:
    target = workspace.resolve() / ".agents"
    if dry_run:
        return {
            "mode": "workspace",
            "target": str(target),
            "dry_run": True,
        }
    skills_count, agents_count = build_antigravity._build_workspace_target(
        target, mode="workspace"
    )
    return {
        "mode": "workspace",
        "target": str(target),
        "skills": skills_count,
        "subagents": agents_count,
    }


def uninstall_global(target_dir: Path, *, dry_run: bool = False) -> dict[str, object]:
    if not target_dir.exists():
        return {"status": "not-installed", "target": str(target_dir)}
    if not (target_dir / MANIFEST_NAME).is_file() and not (
        target_dir / build_antigravity.MARKER
    ).is_file():
        raise SystemExit(
            f"Refusing to remove {target_dir}: missing {MANIFEST_NAME} / generated marker."
        )
    if dry_run:
        return {"status": "would-remove", "target": str(target_dir)}
    shutil.rmtree(target_dir)
    return {"status": "removed", "target": str(target_dir)}


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Install or uninstall Antigravity SEO for Google Antigravity."
    )
    parser.add_argument(
        "--workspace",
        type=Path,
        help="Install generated .agents/skills and .agents/subagents into a workspace directory.",
    )
    parser.add_argument(
        "--no-setup",
        action="store_true",
        help="Copy files without running Python runtime setup.",
    )
    parser.add_argument(
        "--skip-browser",
        action="store_true",
        help="Skip Playwright Chromium download during setup.",
    )
    parser.add_argument("--dry-run", action="store_true", help="Print actions without modifying disk.")
    parser.add_argument("--uninstall", action="store_true", help="Remove the global plugin install.")
    args = parser.parse_args()

    if args.uninstall:
        result = uninstall_global(plugin_dir(), dry_run=args.dry_run)
        print(json.dumps(result, indent=2))
        return 0

    if args.workspace:
        result = install_workspace(args.workspace, dry_run=args.dry_run)
        print(json.dumps(result, indent=2))
        return 0

    result = install_global(
        plugin_dir(),
        setup=not args.no_setup,
        skip_browser=args.skip_browser,
        dry_run=args.dry_run,
    )
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Generate the Google Antigravity target from canonical skills/ and agents/.

The repository keeps canonical skills/ and agents/ so existing cross-platform
harnesses and upstream tests keep working. Google Antigravity uses different
tool names, model inheritance (no Anthropic sonnet/opus pins), root plugin.json
and hooks.json, and the antigravity-seo launcher instead of
${CLAUDE_PLUGIN_ROOT}/scripts/claude-seo.

Outputs:
  .agents/skills/        30 Antigravity-ready skills
  .agents/agents/        20 Antigravity subagent profiles (model: inherit)
  dist/antigravity-seo/  (optional --dist) self-contained installable plugin

Usage:
  python3 scripts/build_antigravity.py           # refresh .agents/
  python3 scripts/build_antigravity.py --check   # verify zero drift (for CI)
  python3 scripts/build_antigravity.py --dist    # also build dist/antigravity-seo/
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AGENTS_DIR = ROOT / ".agents"
SKILL_SOURCE = ROOT / "skills"
AGENT_SOURCE = ROOT / "agents"
DIST_ROOT = ROOT / "dist" / "antigravity-seo"
MARKER = ".antigravity-seo-generated"

TOOL_MAP = {
    "read": "read_file",
    "read_file": "read_file",
    "view_file": "read_file",
    "write": "write_file",
    "write_file": "write_file",
    "write_to_file": "write_file",
    "edit": "edit_file",
    "edit_file": "edit_file",
    "multiedit": "edit_file",
    "replace_file_content": "edit_file",
    "bash": "run_command",
    "run_command": "run_command",
    "glob": "run_command",
    "find_by_name": "run_command",
    "grep": "run_command",
    "grep_search": "run_command",
    "webfetch": "search_web",
    "websearch": "search_web",
    "search_web": "search_web",
    "google:browse": "search_web",
    "google_search": "search_web",
    "task": "invoke_subagent",
    "agent": "invoke_subagent",
    "invoke_subagent": "invoke_subagent",
    "call_mcp_tool": "call_mcp_tool",
    "send_message": "send_message",
}

TEXT_SUFFIXES = frozenset(
    {
        ".css",
        ".csv",
        ".html",
        ".htm",
        ".js",
        ".json",
        ".lock",
        ".md",
        ".mjs",
        ".ps1",
        ".py",
        ".sh",
        ".svg",
        ".toml",
        ".ts",
        ".txt",
        ".xml",
        ".yaml",
        ".yml",
    }
)

ENV_RENAMES = (
    ("CLAUDE_SEO_PROFILE_DIR", "ANTIGRAVITY_SEO_PROFILE_DIR"),
    ("CLAUDE_SEO_CONFIG_DIR", "ANTIGRAVITY_SEO_CONFIG_DIR"),
    ("CLAUDE_SEO_DATA_DIR", "ANTIGRAVITY_SEO_DATA_DIR"),
    ("CLAUDE_SEO_PYTHON", "ANTIGRAVITY_SEO_PYTHON"),
    ("CLAUDE_SEO_GOOGLE_AUTH", "ANTIGRAVITY_SEO_GOOGLE_AUTH"),
    ("CLAUDE_SEO_LOCAL_TARGETS", "ANTIGRAVITY_SEO_LOCAL_TARGETS"),
    ("CLAUDE_SEO_TRUSTED_PROXIES", "ANTIGRAVITY_SEO_TRUSTED_PROXIES"),
    ("CLAUDE_SEO_CHROMIUM_NO_SANDBOX", "ANTIGRAVITY_SEO_CHROMIUM_NO_SANDBOX"),
    ("CLAUDE_SEO_CHROMIUM_REQUIRE_SANDBOX", "ANTIGRAVITY_SEO_CHROMIUM_REQUIRE_SANDBOX"),
    ("CLAUDE_SEO_WIN_SID", "ANTIGRAVITY_SEO_WIN_SID"),
)

SUBAGENT_PROTOCOL = """## Antigravity Subagent Protocol

Use `define_subagent` (when creating a specialist definition for the session)
and `invoke_subagent` for parallel specialist audits.

- Always use `Model: "inherit"` so specialists run on the active Antigravity
  session model (Gemini Neon, Helium, Carbon, Hydrogen, Argon, or Orchestrator)
  unless the user explicitly requests another tier.
- Always use `Workspace: "inherit"`.
- Launch independent specialists in parallel in one `invoke_subagent` call.
- Instruct each specialist to reuse cached files in `{domain}-audit/raw/`
  instead of re-fetching, and to write its report under `{domain}-audit/findings/`.
- Wait reactively for subagent completion notifications (never poll in a loop).
- If subagent tools are unavailable (for example in single-agent Gemini CLI
  sessions), execute each specialist section inline in order.
- Specialist profiles are generated under `.agents/agents/` (or `agents/`
  in an installed plugin).
"""

FRONTMATTER_RE = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n?", re.DOTALL)


def _normalize_text(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n")


def _launcher_for(mode: str) -> str:
    if mode == "installed":
        return '"$HOME/.gemini/config/plugins/antigravity-seo/scripts/antigravity-seo"'
    if mode == "plugin":
        return '"$PLUGIN_ROOT/scripts/antigravity-seo"'
    return "./scripts/antigravity-seo"


def _root_prefix_for(mode: str) -> str:
    if mode == "installed":
        return "$HOME/.gemini/config/plugins/antigravity-seo/"
    if mode == "plugin":
        return "$PLUGIN_ROOT/"
    return "./"


def _rewrite_body(text: str, mode: str, *, is_skill_entry: bool = False, skill_name: str = "") -> str:
    text = _normalize_text(text)
    launcher = _launcher_for(mode)
    prefix = _root_prefix_for(mode)

    # Replace canonical Claude launcher references first.
    text = text.replace('"${CLAUDE_PLUGIN_ROOT}/scripts/claude-seo"', launcher)
    text = text.replace("'${CLAUDE_PLUGIN_ROOT}/scripts/claude-seo'", launcher)
    text = text.replace("${CLAUDE_PLUGIN_ROOT}/scripts/claude-seo", launcher)
    text = text.replace('"$HOME/.claude/skills/seo/scripts/claude-seo"', launcher)
    text = text.replace("~/.claude/skills/seo/scripts/claude-seo", launcher)
    text = text.replace("./scripts/claude-seo", launcher)
    text = text.replace("${CLAUDE_PLUGIN_ROOT}/", prefix)
    text = text.replace("$CLAUDE_PLUGIN_ROOT/", prefix)
    text = text.replace("${CLAUDE_PLUGIN_ROOT}", prefix.rstrip("/"))
    text = text.replace("$CLAUDE_PLUGIN_ROOT", prefix.rstrip("/"))

    # Replace config/cache paths (runtime scripts keep legacy fallback).
    text = text.replace("~/.config/claude-seo", "~/.config/antigravity-seo")
    text = text.replace("~/.cache/claude-seo", "~/.cache/antigravity-seo")

    # Replace user-facing env var names.
    for old_env, new_env in ENV_RENAMES:
        text = text.replace(old_env, new_env)

    # Replace Claude-specific runtime instructions paragraph in skills/seo/SKILL.md.
    if is_skill_entry and skill_name == "seo":
        runtime_note = (
            "**Runtime:** Run bundled Python tools through "
            f"`{launcher} run <script.py>`. "
            "On Windows PowerShell use `.\\scripts\\antigravity-seo.ps1 run <script.py>`. "
            "Never invoke bundled scripts with a bare Python interpreter."
        )
        text = re.sub(
            r"\*\*Runtime:\*\*.*?(?=\n\n)",
            lambda _: runtime_note,
            text,
            count=1,
            flags=re.DOTALL,
        )

    # Inject Antigravity Subagent Protocol into orchestrator and audit skills.
    if is_skill_entry and skill_name in ("seo", "seo-audit"):
        if "## Antigravity Subagent Protocol" not in text:
            text = text.rstrip() + "\n\n" + SUBAGENT_PROTOCOL

    return text


def _map_tools_tokens(tokens: list[str]) -> list[str]:
    mapped: list[str] = []
    seen: set[str] = set()
    for item in tokens:
        token = item.strip()
        if not token:
            continue
        lower = token.lower()
        if lower.startswith(("mcp__", "mcp_", "dataforseo/", "dataforseo-", "posthog/", "posthog-")):
            target = "call_mcp_tool"
        else:
            target = TOOL_MAP.get(lower, token)
        if target not in seen:
            seen.add(target)
            mapped.append(target)
    if "send_message" not in seen:
        mapped.append("send_message")
    return mapped


def _map_tools_list(raw: str) -> list[str]:
    # Drop inline YAML comment so strict parsers never read comment words as tools.
    cleaned = raw.split("#", 1)[0].strip()
    if not cleaned:
        return []
    return _map_tools_tokens(cleaned.split(","))


def _transform_agent(src: Path, mode: str) -> str:
    raw = _normalize_text(src.read_text(encoding="utf-8"))
    match = FRONTMATTER_RE.match(raw)
    if not match:
        return _rewrite_body(raw, mode)

    fm_lines = match.group(1).splitlines()
    body = raw[match.end() :]
    new_fm: list[str] = []
    has_model = False
    has_subagent = False
    has_main_agent = False
    i = 0
    while i < len(fm_lines):
        line = fm_lines[i]
        if re.match(r"^maxTurns\s*:", line):
            i += 1
            continue
        if re.match(r"^model\s*:", line):
            new_fm.append("model: inherit")
            has_model = True
            i += 1
            continue
        if re.match(r"^subagent\s*:", line):
            has_subagent = True
            new_fm.append(line)
            i += 1
            continue
        if re.match(r"^mainAgent\s*:", line):
            has_main_agent = True
            new_fm.append(line)
            i += 1
            continue
        if re.match(r"^tools\s*:", line):
            _, _, value = line.partition(":")
            tokens: list[str] = []
            if value.strip():
                tokens.extend(value.split("#", 1)[0].split(","))
            i += 1
            while i < len(fm_lines) and re.match(r"^\s+-\s+", fm_lines[i]):
                item = re.sub(r"^\s+-\s+", "", fm_lines[i]).split("#", 1)[0].strip()
                if item:
                    tokens.append(item)
                i += 1
            mapped = _map_tools_tokens(tokens)
            if mapped:
                new_fm.append("tools:")
                for tool_name in mapped:
                    new_fm.append(f"  - {tool_name}")
            continue
        new_fm.append(line)
        i += 1
    if not has_model:
        new_fm.append("model: inherit")
    if not has_subagent:
        new_fm.append("subagent: true")
    if not has_main_agent:
        new_fm.append("mainAgent: false")

    rewritten_body = _rewrite_body(body, mode)
    return "---\n" + "\n".join(new_fm) + "\n---\n\n" + rewritten_body.lstrip("\n")


def _transform_skill_md(src: Path, mode: str, skill_name: str) -> str:
    raw = _normalize_text(src.read_text(encoding="utf-8"))
    match = FRONTMATTER_RE.match(raw)
    if not match:
        return _rewrite_body(raw, mode, is_skill_entry=True, skill_name=skill_name)

    fm_lines = match.group(1).splitlines()
    body = raw[match.end() :]
    new_fm: list[str] = []
    for line in fm_lines:
        if re.match(r"^maxTurns\s*:", line):
            continue
        if re.match(r"^tools\s*:", line):
            _, _, value = line.partition(":")
            mapped = _map_tools_list(value)
            if mapped:
                new_fm.append("tools:")
                for tool_name in mapped:
                    new_fm.append(f"  - {tool_name}")
            continue
        new_fm.append(line)

    rewritten_body = _rewrite_body(body, mode, is_skill_entry=True, skill_name=skill_name)
    return "---\n" + "\n".join(new_fm) + "\n---\n\n" + rewritten_body.lstrip("\n")


def _write_text(dest: Path, content: str) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(_normalize_text(content).encode("utf-8"))


def _copy_asset(src: Path, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if src.suffix.lower() in TEXT_SUFFIXES:
        try:
            text = src.read_text(encoding="utf-8")
            dest.write_bytes(_normalize_text(text).encode("utf-8"))
            return
        except UnicodeDecodeError:
            pass
    shutil.copy2(src, dest)


def _generate_skills(target_skills: Path, mode: str) -> int:
    count = 0
    for skill_dir in sorted(p for p in SKILL_SOURCE.iterdir() if p.is_dir()):
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.is_file():
            continue
        count += 1
        out_dir = target_skills / skill_dir.name
        for src in sorted(p for p in skill_dir.rglob("*") if p.is_file()):
            rel = src.relative_to(skill_dir)
            dest = out_dir / rel
            if rel.name == "SKILL.md" and len(rel.parts) == 1:
                _write_text(dest, _transform_skill_md(src, mode, skill_dir.name))
            elif src.suffix.lower() == ".md":
                text = src.read_text(encoding="utf-8")
                _write_text(dest, _rewrite_body(text, mode))
            else:
                _copy_asset(src, dest)
    return count


def _generate_subagents(target_agents: Path, mode: str) -> int:
    count = 0
    target_agents.mkdir(parents=True, exist_ok=True)
    for agent_file in sorted(AGENT_SOURCE.glob("*.md")):
        count += 1
        _write_text(target_agents / agent_file.name, _transform_agent(agent_file, mode))
    return count


def _write_marker(target: Path) -> None:
    _write_text(
        target / MARKER,
        "Generated by scripts/build_antigravity.py from canonical skills/ and agents/.\n"
        "Do not edit directly; run python3 scripts/build_antigravity.py instead.\n",
    )


def _sync_generated_subdir(src: Path, dest: Path) -> None:
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(src, dest)


def _build_workspace_target(target_root: Path, mode: str = "workspace") -> tuple[int, int]:
    with tempfile.TemporaryDirectory(prefix="antigravity-seo-build-") as tmp:
        stage = Path(tmp)
        skills_count = _generate_skills(stage / "skills", mode)
        agents_count = _generate_subagents(stage / "agents", mode)
        _write_marker(stage)

        target_root.mkdir(parents=True, exist_ok=True)
        _sync_generated_subdir(stage / "skills", target_root / "skills")
        _sync_generated_subdir(stage / "agents", target_root / "agents")
        legacy_subagents = target_root / "subagents"
        if legacy_subagents.exists():
            shutil.rmtree(legacy_subagents)
        shutil.copy2(stage / MARKER, target_root / MARKER)
    return skills_count, agents_count


def _build_plugin_dist(dist_root: Path, mode: str = "installed") -> tuple[int, int]:
    with tempfile.TemporaryDirectory(prefix="antigravity-seo-dist-") as tmp:
        stage = Path(tmp)
        skills_count = _generate_skills(stage / "skills", mode)
        agents_count = _generate_subagents(stage / "agents", mode)

        # Copy native plugin root files.
        for name in ("plugin.json", "hooks.json", "GEMINI.md", "AGENTS.md", "requirements.txt", "pyproject.toml", "LICENSE", "PRIVACY.md", "SECURITY.md"):
            src = ROOT / name
            if src.is_file():
                _copy_asset(src, stage / name)

        # Copy plugin directories.
        for dirname in (".antigravity-plugin", "rules", "hooks", "scripts", "schema", "data", "assets", "extensions"):
            src_dir = ROOT / dirname
            if not src_dir.is_dir():
                continue
            for src in sorted(p for p in src_dir.rglob("*") if p.is_file()):
                if "__pycache__" in src.parts or src.suffix == ".pyc":
                    continue
                if dirname == "hooks" and src.name in ("hooks.json", "run-python-hook.js"):
                    continue
                rel = src.relative_to(src_dir)
                dest = stage / dirname / rel
                _copy_asset(src, dest)
                if src.suffix == ".sh" or src.name in ("antigravity-seo", "claude-seo"):
                    os.chmod(dest, 0o755)

        _write_marker(stage)

        if dist_root.exists():
            shutil.rmtree(dist_root)
        dist_root.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(stage, dist_root)
    return skills_count, agents_count


def _read_comparable_bytes(path: Path) -> bytes:
    raw = path.read_bytes()
    if path.suffix.lower() in TEXT_SUFFIXES or path.name == MARKER:
        return raw.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    return raw


def _compare_dirs(expected: Path, actual: Path) -> list[str]:
    diffs: list[str] = []
    exp_files = {
        p.relative_to(expected): p
        for p in sorted(expected.rglob("*"))
        if p.is_file()
    }
    act_files = (
        {
            p.relative_to(actual): p
            for p in sorted(actual.rglob("*"))
            if p.is_file()
        }
        if actual.is_dir()
        else {}
    )

    for rel in sorted(set(exp_files) - set(act_files)):
        diffs.append(f"missing: {rel.as_posix()}")
    for rel in sorted(set(act_files) - set(exp_files)):
        diffs.append(f"extra:   {rel.as_posix()}")
    for rel in sorted(set(exp_files) & set(act_files)):
        if _read_comparable_bytes(exp_files[rel]) != _read_comparable_bytes(act_files[rel]):
            diffs.append(f"changed: {rel.as_posix()}")
    return diffs


def _check_workspace_target(target_root: Path, mode: str = "workspace") -> int:
    with tempfile.TemporaryDirectory(prefix="antigravity-seo-check-") as tmp:
        stage = Path(tmp)
        _generate_skills(stage / "skills", mode)
        _generate_subagents(stage / "agents", mode)
        _write_marker(stage)

        diffs: list[str] = []
        for sub in ("skills", "agents"):
            for line in _compare_dirs(stage / sub, target_root / sub):
                diffs.append(f"{sub}/{line}")
        if (target_root / "subagents").exists():
            diffs.append("extra:   subagents/ (legacy directory; replaced by agents/)")
        marker_exp = _read_comparable_bytes(stage / MARKER)
        marker_act_path = target_root / MARKER
        if not marker_act_path.is_file() or _read_comparable_bytes(marker_act_path) != marker_exp:
            diffs.append(f"changed: {MARKER}")

        if diffs:
            print("Antigravity generated target is out of date:", file=sys.stderr)
            for item in diffs[:40]:
                print(f"  {item}", file=sys.stderr)
            if len(diffs) > 40:
                print(f"  ... and {len(diffs) - 40} more", file=sys.stderr)
            print("Run: python3 scripts/build_antigravity.py", file=sys.stderr)
            return 1
    print(json.dumps({"status": "ok", "target": str(target_root), "drift": 0}))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build the native Google Antigravity target from canonical skills/ and agents/."
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify that .agents/skills and .agents/agents match canonical sources.",
    )
    parser.add_argument(
        "--dist",
        action="store_true",
        help="Also build a self-contained installable plugin under dist/antigravity-seo/.",
    )
    parser.add_argument(
        "--mode",
        choices=("workspace", "plugin", "installed"),
        default="workspace",
        help="Launcher path style for generated .agents/ files (default: workspace).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=AGENTS_DIR,
        help="Output directory for generated workspace files (default: .agents/).",
    )
    args = parser.parse_args()

    if args.check:
        return _check_workspace_target(args.output, mode=args.mode)

    skills_count, agents_count = _build_workspace_target(args.output, mode=args.mode)
    result = {
        "status": "built",
        "output": str(args.output),
        "mode": args.mode,
        "skills": skills_count,
        "subagents": agents_count,
    }
    if args.dist:
        d_skills, d_agents = _build_plugin_dist(DIST_ROOT, mode="installed")
        result["dist"] = str(DIST_ROOT)
        result["dist_skills"] = d_skills
        result["dist_subagents"] = d_agents
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

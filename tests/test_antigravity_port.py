"""Contract tests for the native Google Antigravity layer of antigravity-seo."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
HOOKS = ROOT / "hooks"
sys.path.insert(0, str(SCRIPTS))

import profile_paths  # noqa: E402
import runtime  # noqa: E402

ALLOWED_PLUGIN_KEYS = frozenset(
    {
        "$schema",
        "name",
        "displayName",
        "display_name",
        "description",
        "version",
        "disabled",
        "logo",
        "suggestedPrompts",
        "suggested_prompts",
        "skills",
        "author",
        "homepage",
        "repository",
        "license",
        "keywords",
        "extensions",
    }
)

VALID_ANTIGRAVITY_TOOLS = frozenset(
    {
        "read_file",
        "write_file",
        "edit_file",
        "run_command",
        "manage_task",
        "schedule",
        "search_web",
        "call_mcp_tool",
        "list_resources",
        "read_resource",
        "invoke_subagent",
        "define_subagent",
        "send_message",
        "manage_subagents",
        "ask_question",
        "generate_image",
    }
)


def test_root_plugin_json_valid_and_branded() -> None:
    manifest = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))

    # Strict official https://antigravity.google/schemas/v1/plugin.json checks
    assert set(manifest).issubset(ALLOWED_PLUGIN_KEYS), (
        f"Unexpected plugin.json keys: {sorted(set(manifest) - ALLOWED_PLUGIN_KEYS)}"
    )
    assert manifest.get("$schema") == "https://antigravity.google/schemas/v1/plugin.json"
    assert manifest["name"] == "antigravity-seo"
    assert re.fullmatch(r"[a-zA-Z0-9_-]+", manifest["name"])
    assert manifest["displayName"] == "Antigravity SEO"
    assert manifest["version"] == "3.0.1"
    assert manifest["license"] == "MIT"
    assert isinstance(manifest.get("repository"), str), "repository must be a URL string per v1 schema"
    assert "rstmcsoch/antigravity-seo" in manifest["repository"]
    assert "rstmcsoch/antigravity-seo" in manifest["homepage"]
    assert isinstance(manifest.get("description"), str)
    assert len(manifest["description"]) <= 160, "description should stay <= 160 chars for marketplace cards"
    prompts = manifest.get("suggestedPrompts", [])
    assert isinstance(prompts, list) and 1 <= len(prompts) <= 3, (
        "suggestedPrompts must contain at most 3 items per v1 schema"
    )
    assert isinstance(manifest.get("keywords"), list) and "antigravity" in manifest["keywords"]
    assert (ROOT / manifest["logo"]).is_file()

    nested = json.loads(
        (ROOT / ".antigravity-plugin" / "plugin.json").read_text(encoding="utf-8")
    )
    assert nested == manifest

    marketplace = json.loads(
        (ROOT / ".antigravity-plugin" / "marketplace.json").read_text(encoding="utf-8")
    )
    assert marketplace["plugins"][0]["name"] == "antigravity-seo"


def test_root_hooks_json_matches_antigravity_schema() -> None:
    hooks = json.loads((ROOT / "hooks.json").read_text(encoding="utf-8"))
    assert "antigravity-seo-guard" in hooks
    assert "antigravity-seo-schema-validator" in hooks

    pre = hooks["antigravity-seo-guard"]["PreToolUse"]
    assert isinstance(pre, list) and pre
    assert "matcher" in pre[0] and isinstance(pre[0]["hooks"], list)
    assert "antigravity-pretool.py" in pre[0]["hooks"][0]["command"]

    post = hooks["antigravity-seo-schema-validator"]["PostToolUse"]
    assert isinstance(post, list) and post
    assert "matcher" in post[0] and isinstance(post[0]["hooks"], list)
    assert "antigravity-posttool.py" in post[0]["hooks"][0]["command"]


def test_rules_and_gemini_md_stay_under_24kb_limit() -> None:
    for rel in ("GEMINI.md", "rules/AGENTS.md"):
        path = ROOT / rel
        assert path.is_file(), f"missing {rel}"
        size = len(path.read_bytes())
        assert size <= 24_000, f"{rel} is {size} bytes (> 24000 limit)"


def test_generated_agents_target_has_zero_drift() -> None:
    proc = subprocess.run(
        [sys.executable, str(SCRIPTS / "build_antigravity.py"), "--check"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert proc.returncode == 0, proc.stderr + proc.stdout
    data = json.loads(proc.stdout)
    assert data["drift"] == 0


def test_generated_skills_and_subagents_are_antigravity_native() -> None:
    skills_dir = ROOT / ".agents" / "skills"
    agents_dir = ROOT / ".agents" / "agents"
    assert not (ROOT / ".agents" / "subagents").exists(), (
        "Legacy .agents/subagents/ must be replaced by .agents/agents/"
    )
    skills = sorted(p for p in skills_dir.iterdir() if p.is_dir() and (p / "SKILL.md").is_file())
    subagents = sorted(agents_dir.glob("*.md"))
    assert len(skills) == 30
    assert len(subagents) == 20

    for md in list(skills_dir.rglob("*.md")) + subagents:
        text = md.read_text(encoding="utf-8")
        assert "CLAUDE_PLUGIN_ROOT" not in text, f"CLAUDE_PLUGIN_ROOT leaked in {md}"

    for agent_md in subagents:
        text = agent_md.read_text(encoding="utf-8")
        assert "\nmodel: inherit\n" in text, f"missing model: inherit in {agent_md.name}"
        assert "\nsubagent: true\n" in text, f"missing subagent: true in {agent_md.name}"
        assert "\nmainAgent: false\n" in text, f"missing mainAgent: false in {agent_md.name}"
        assert "\nmaxTurns:" not in text, f"maxTurns leaked in {agent_md.name}"
        for anthropic_model in ("model: sonnet", "model: opus", "model: haiku"):
            assert anthropic_model not in text, f"{anthropic_model} leaked in {agent_md.name}"

        # Verify tools are emitted as a YAML list of valid Antigravity built-in tool names
        fm_match = re.match(r"\A---\n(.*?)\n---\n", text, re.DOTALL)
        assert fm_match, f"missing frontmatter in {agent_md.name}"
        fm = fm_match.group(1)
        tool_items = re.findall(r"^  - ([a-zA-Z0-9_]+)$", fm, re.MULTILINE)
        assert tool_items, f"missing YAML list tools in {agent_md.name}"
        invalid = [t for t in tool_items if t not in VALID_ANTIGRAVITY_TOOLS]
        assert not invalid, f"invalid Antigravity tools in {agent_md.name}: {invalid}"

    seo_skill = (skills_dir / "seo" / "SKILL.md").read_text(encoding="utf-8")
    audit_skill = (skills_dir / "seo-audit" / "SKILL.md").read_text(encoding="utf-8")
    assert "## Antigravity Subagent Protocol" in seo_skill
    assert "## Antigravity Subagent Protocol" in audit_skill
    assert ".agents/agents/" in seo_skill
    assert "./scripts/antigravity-seo" in seo_skill


def test_antigravity_pretool_hook_decisions(tmp_path: Path) -> None:
    hook = HOOKS / "antigravity-pretool.py"
    env = {**os.environ, "HOME": str(tmp_path), "USERPROFILE": str(tmp_path)}

    # 1. Reading isolated antigravity-seo credentials via active read_file + Path must be denied.
    cred_file = tmp_path / ".config" / "antigravity-seo" / "google-api.json"
    deny_payload = {
        "hookEventName": "PreToolUse",
        "toolCall": {"id": "1", "name": "read_file", "args": {"Path": str(cred_file)}},
    }
    res = subprocess.run(
        [sys.executable, "-I", str(hook)],
        input=json.dumps(deny_payload),
        env=env,
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert res.returncode == 0
    assert json.loads(res.stdout)["decision"] == "deny"

    # 1b. Legacy IDE view_file + AbsolutePath must also be denied.
    legacy_deny = {
        "hookEventName": "PreToolUse",
        "toolCall": {"id": "1b", "name": "view_file", "args": {"AbsolutePath": str(cred_file)}},
    }
    res_leg = subprocess.run(
        [sys.executable, "-I", str(hook)],
        input=json.dumps(legacy_deny),
        env=env,
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert res_leg.returncode == 0
    assert json.loads(res_leg.stdout)["decision"] == "deny"

    # 2. Reading a normal workspace file must be allowed.
    ok_payload = {
        "hookEventName": "PreToolUse",
        "toolCall": {"id": "2", "name": "read_file", "args": {"Path": str(ROOT / "README.md")}},
    }
    res_ok = subprocess.run(
        [sys.executable, "-I", str(hook)],
        input=json.dumps(ok_payload),
        env=env,
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert res_ok.returncode == 0
    assert json.loads(res_ok.stdout)["decision"] == "allow"

    # 3. Reading shared Antigravity mcp_config.json should prompt ("ask").
    mcp_file = tmp_path / ".gemini" / "config" / "mcp_config.json"
    ask_payload = {
        "hookEventName": "PreToolUse",
        "toolCall": {"id": "3", "name": "read_file", "args": {"Path": str(mcp_file)}},
    }
    res_ask = subprocess.run(
        [sys.executable, "-I", str(hook)],
        input=json.dumps(ask_payload),
        env=env,
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert res_ask.returncode == 0
    assert json.loads(res_ask.stdout)["decision"] == "ask"

    # 4. Mutating PostHog SQL via call_mcp_tool or eager mcp_posthog_exec must be denied.
    for mcp_call in (
        {
            "id": "4a",
            "name": "call_mcp_tool",
            "args": {
                "ServerName": "posthog",
                "ToolName": "exec",
                "Arguments": {"code": "call execute-sql --query 'DROP TABLE events'"},
            },
        },
        {
            "id": "4b",
            "name": "mcp_posthog_exec",
            "args": {"code": "call execute-sql --query 'DROP TABLE events'"},
        },
    ):
        res_ph = subprocess.run(
            [sys.executable, "-I", str(hook)],
            input=json.dumps({"hookEventName": "PreToolUse", "toolCall": mcp_call}),
            env=env,
            capture_output=True,
            text=True,
            timeout=15,
        )
        assert res_ph.returncode == 0
        assert json.loads(res_ph.stdout)["decision"] == "deny"


def test_antigravity_posttool_hook_flags_invalid_jsonld(tmp_path: Path) -> None:
    hook = HOOKS / "antigravity-posttool.py"
    bad_html = tmp_path / "page.html"
    bad_html.write_text(
        '<html><head><script type="application/ld+json">{invalid json</script></head></html>',
        encoding="utf-8",
    )
    # Test both active write_file (Path) and legacy write_to_file (TargetFile)
    for tc in (
        {"id": "1a", "name": "write_file", "args": {"Path": str(bad_html)}},
        {"id": "1b", "name": "write_to_file", "args": {"TargetFile": str(bad_html)}},
    ):
        payload = {"hookEventName": "PostToolUse", "toolCall": tc}
        res = subprocess.run(
            [sys.executable, "-I", str(hook)],
            input=json.dumps(payload),
            capture_output=True,
            text=True,
            timeout=15,
        )
        assert res.returncode == 0
        out = json.loads(res.stdout)
        assert "overwriteResult" in out
        assert "ERRORS" in out["overwriteResult"]

    # Clean file emits empty JSON object {}.
    good_html = tmp_path / "clean.html"
    good_html.write_text("<html><body><h1>Hello</h1></body></html>", encoding="utf-8")
    payload_ok = {
        "hookEventName": "PostToolUse",
        "toolCall": {"id": "2", "name": "write_file", "args": {"Path": str(good_html)}},
    }
    res_ok = subprocess.run(
        [sys.executable, "-I", str(hook)],
        input=json.dumps(payload_ok),
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert res_ok.returncode == 0
    assert json.loads(res_ok.stdout) == {}


def test_env_var_precedence_and_legacy_fallback(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    monkeypatch.delenv("ANTIGRAVITY_SEO_PROFILE_DIR", raising=False)
    monkeypatch.delenv("CLAUDE_SEO_PROFILE_DIR", raising=False)

    # Default is ~/.config/antigravity-seo when neither exists.
    assert profile_paths.profile_dir() == tmp_path / ".config" / "antigravity-seo"

    # Legacy fallback works if only ~/.config/claude-seo exists.
    legacy = tmp_path / ".config" / "claude-seo"
    legacy.mkdir(parents=True)
    assert profile_paths.profile_dir() == legacy

    # Explicit ANTIGRAVITY_SEO_PROFILE_DIR takes precedence over CLAUDE_SEO_PROFILE_DIR.
    new_dir = tmp_path / "profiles" / "ag"
    old_dir = tmp_path / "profiles" / "legacy"
    monkeypatch.setenv("CLAUDE_SEO_PROFILE_DIR", str(old_dir))
    assert profile_paths.profile_dir() == old_dir.resolve()
    monkeypatch.setenv("ANTIGRAVITY_SEO_PROFILE_DIR", str(new_dir))
    assert profile_paths.profile_dir() == new_dir.resolve()

    # runtime._plugin_version reads root plugin.json.
    assert runtime._plugin_version(ROOT) == "3.0.1"

    # url_safety honors ANTIGRAVITY_SEO_LOCAL_TARGETS (when runtime deps are installed).
    monkeypatch.setenv("ANTIGRAVITY_SEO_LOCAL_TARGETS", "staging.internal:8443")
    monkeypatch.delenv("CLAUDE_SEO_LOCAL_TARGETS", raising=False)
    import importlib.util

    if importlib.util.find_spec("requests") is not None:
        import url_safety

        assert url_safety._local_targets() == (("staging.internal", 8443),)
    else:
        source = (SCRIPTS / "url_safety.py").read_text(encoding="utf-8")
        assert 'os.environ.get("ANTIGRAVITY_SEO_LOCAL_TARGETS")' in source
        assert 'os.environ.get("ANTIGRAVITY_SEO_TRUSTED_PROXIES")' in source


def test_installers_dry_run_and_extension_list(tmp_path: Path) -> None:
    pkg = subprocess.run(
        [sys.executable, str(SCRIPTS / "install_antigravity_package.py"), "--dry-run"],
        env={**os.environ, "ANTIGRAVITY_CONFIG_DIR": str(tmp_path)},
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert pkg.returncode == 0, pkg.stderr
    pkg_data = json.loads(pkg.stdout)
    assert pkg_data["dry_run"] is True
    assert str(tmp_path / "plugins" / "antigravity-seo") == pkg_data["target"]

    ext_list = subprocess.run(
        [sys.executable, str(SCRIPTS / "install_antigravity_extension.py"), "--list"],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert ext_list.returncode == 0, ext_list.stderr
    ext_names = {item["name"] for item in json.loads(ext_list.stdout)["extensions"]}
    assert ext_names == {
        "banana",
        "bing-webmaster",
        "dataforseo",
        "firecrawl",
        "matomo",
        "posthog",
        "shopify",
        "unlighthouse",
    }

    ext_install = subprocess.run(
        [sys.executable, str(SCRIPTS / "install_antigravity_extension.py"), "dataforseo"],
        env={**os.environ, "ANTIGRAVITY_CONFIG_DIR": str(tmp_path)},
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert ext_install.returncode == 0, ext_install.stderr
    mcp_cfg = json.loads(
        (tmp_path / "plugins" / "antigravity-seo" / "mcp_config.json").read_text(encoding="utf-8")
    )
    assert "dataforseo" in mcp_cfg["mcpServers"]


@pytest.mark.skipif(os.name == "nt" or shutil.which("bash") is None, reason="POSIX shell launcher")
def test_antigravity_seo_launcher_doctor() -> None:
    proc = subprocess.run(
        ["bash", str(SCRIPTS / "antigravity-seo"), "doctor"],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert proc.returncode in (0, 1, 3), proc.stderr
    assert "runtime" in proc.stdout.lower() or "python" in proc.stdout.lower()

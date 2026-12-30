"""Contract tests for the native Google Antigravity layer of antigravity-seo."""

from __future__ import annotations

import json
import os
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


def test_root_plugin_json_valid_and_branded() -> None:
    manifest = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
    assert manifest["name"] == "antigravity-seo"
    assert manifest["displayName"] == "Antigravity SEO"
    assert manifest["version"] == "3.0.1"
    assert manifest["license"] == "MIT"
    assert "rstmcsoch/antigravity-seo" in manifest["homepage"]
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
    subagents_dir = ROOT / ".agents" / "subagents"
    skills = sorted(p for p in skills_dir.iterdir() if p.is_dir() and (p / "SKILL.md").is_file())
    subagents = sorted(subagents_dir.glob("*.md"))
    assert len(skills) == 30
    assert len(subagents) == 20

    for md in list(skills_dir.rglob("*.md")) + subagents:
        text = md.read_text(encoding="utf-8")
        assert "CLAUDE_PLUGIN_ROOT" not in text, f"CLAUDE_PLUGIN_ROOT leaked in {md}"

    for agent_md in subagents:
        text = agent_md.read_text(encoding="utf-8")
        assert "\nmodel: inherit\n" in text, f"missing model: inherit in {agent_md.name}"
        assert "\nmaxTurns:" not in text, f"maxTurns leaked in {agent_md.name}"
        for anthropic_model in ("model: sonnet", "model: opus", "model: haiku"):
            assert anthropic_model not in text, f"{anthropic_model} leaked in {agent_md.name}"

    seo_skill = (skills_dir / "seo" / "SKILL.md").read_text(encoding="utf-8")
    audit_skill = (skills_dir / "seo-audit" / "SKILL.md").read_text(encoding="utf-8")
    assert "## Antigravity Subagent Protocol" in seo_skill
    assert "## Antigravity Subagent Protocol" in audit_skill
    assert "./scripts/antigravity-seo" in seo_skill


def test_antigravity_pretool_hook_decisions(tmp_path: Path) -> None:
    hook = HOOKS / "antigravity-pretool.py"
    env = {**os.environ, "HOME": str(tmp_path)}

    # 1. Reading isolated antigravity-seo credentials must be denied.
    cred_file = tmp_path / ".config" / "antigravity-seo" / "google-api.json"
    deny_payload = {
        "hookEventName": "PreToolUse",
        "toolCall": {"id": "1", "name": "view_file", "args": {"AbsolutePath": str(cred_file)}},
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

    # 2. Reading a normal workspace file must be allowed.
    ok_payload = {
        "hookEventName": "PreToolUse",
        "toolCall": {"id": "2", "name": "view_file", "args": {"AbsolutePath": str(ROOT / "README.md")}},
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
        "toolCall": {"id": "3", "name": "view_file", "args": {"AbsolutePath": str(mcp_file)}},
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


def test_antigravity_posttool_hook_flags_invalid_jsonld(tmp_path: Path) -> None:
    hook = HOOKS / "antigravity-posttool.py"
    bad_html = tmp_path / "page.html"
    bad_html.write_text(
        '<html><head><script type="application/ld+json">{invalid json</script></head></html>',
        encoding="utf-8",
    )
    payload = {
        "hookEventName": "PostToolUse",
        "toolCall": {"id": "1", "name": "write_to_file", "args": {"TargetFile": str(bad_html)}},
    }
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
        "toolCall": {"id": "2", "name": "write_to_file", "args": {"TargetFile": str(good_html)}},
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

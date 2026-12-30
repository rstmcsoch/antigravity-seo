"""MCP agent permission and fail-closed regressions (Antigravity format)."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AGENTS = (
    ROOT / "agents" / "seo-dataforseo.md",
    ROOT / "extensions" / "dataforseo" / "agents" / "seo-dataforseo.md",
)


def _text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _tools_block(path: Path) -> str:
    frontmatter = _text(path).split("---", 2)[1]
    if "tools:" not in frontmatter:
        return ""
    after = frontmatter.split("tools:", 1)[1]
    lines = []
    for line in after.splitlines():
        if line.strip() == "":
            continue
        if line.startswith((" ", "\t", "-")):
            lines.append(line.strip())
        else:
            break
    return " ".join(lines)


def test_dataforseo_agent_mirrors_allow_only_sanctioned_mcp_path():
    core_tools = _tools_block(AGENTS[0])
    assert "call_mcp_tool" in core_tools
    assert "run_command" not in core_tools
    assert "Bash" not in core_tools


def test_dataforseo_agent_mirrors_fail_closed_without_mcp():
    required = (
        "fail closed",
        "Never inspect credential or",
        "never bypass MCP with curl, raw HTTP, or another client",
    )
    for path in AGENTS:
        text = _text(path)
        for phrase in required:
            assert phrase in text


def test_dataforseo_agent_bodies_stay_mirrored():
    public_body = _text(AGENTS[0]).split("---", 2)[2]
    extension_body = _text(AGENTS[1]).split("---", 2)[2]
    assert public_body == extension_body


def test_dataforseo_installers_use_matching_mcp_server_name():
    installer = _text(ROOT / "scripts" / "install_antigravity_extension.py")
    assert '"mcp_name": "dataforseo"' in installer


def test_maps_agent_keeps_bash_and_mcp_separate():
    path = ROOT / "agents" / "seo-maps.md"
    tools_text = _tools_block(path)
    assert "run_command" in tools_text
    assert "call_mcp_tool" not in tools_text
    assert "mcp__" not in tools_text
    text = _text(path)
    assert "you have no MCP tools" in text
    assert "try `business_data_business_listings_search`" not in text
    assert "Never reach DataForSEO with curl, raw HTTP, or another client" in text
    assert "Capability tier used" in text


def test_hub_routes_maps_paid_tier_through_mcp_and_reports_tier():
    hub = _text(ROOT / "skills" / "seo" / "SKILL.md")
    assert "through the seo-dataforseo agent or your own DataForSEO MCP tools" in hub
    assert "pass that data in the seo-maps prompt" in hub
    assert "must say which tier was used" in hub


def test_posthog_agent_is_read_only_and_names_both_tool_spellings():
    ext_agent = ROOT / "extensions" / "posthog" / "agents" / "seo-posthog.md"
    core_tools = _tools_block(ROOT / "agents" / "seo-posthog.md")
    assert "call_mcp_tool" in core_tools
    assert "run_command" not in core_tools
    text = _text(ext_agent)
    assert "Read-only, with no exceptions." in text
    assert "never send a query that is not" in text
    installer = _text(ROOT / "scripts" / "install_antigravity_extension.py")
    assert '"mcp_name": "posthog"' in installer
    assert "https://mcp.posthog.com/mcp" in installer


def test_posthog_docs_recommend_read_only_access():
    setup = _text(ROOT / "extensions/posthog/docs/POSTHOG-SETUP.md")
    skill = _text(ROOT / "extensions/posthog/skills/seo-posthog/SKILL.md")
    assert "Use read-only access." in setup
    security = skill.split("## Security", 1)[1]
    assert "read-only PostHog login or API key" in security

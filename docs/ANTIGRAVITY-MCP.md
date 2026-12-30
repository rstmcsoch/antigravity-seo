# Antigravity MCP and Extensions Guide

Google Antigravity loads MCP servers from `mcp_config.json`:

- **Plugin-scoped** (default, active when `antigravity-seo` plugin is enabled):
  `~/.gemini/config/plugins/antigravity-seo/mcp_config.json`
- **Global** (active in all sessions, enabled with `--global`):
  `~/.gemini/config/mcp_config.json`

## Quick Start

List all 8 optional extensions:

```bash
./extensions/install-antigravity.sh --list
```

Preview an extension MCP entry without writing (env secrets are masked):

```bash
./extensions/install-antigravity.sh dataforseo --dry-run
```

Install an MCP extension into the plugin's `mcp_config.json`:

```bash
./extensions/install-antigravity.sh dataforseo
./extensions/install-antigravity.sh firecrawl
./extensions/install-antigravity.sh banana
./extensions/install-antigravity.sh posthog
```

Install into global `~/.gemini/config/mcp_config.json` instead:

```bash
./extensions/install-antigravity.sh dataforseo --global
```

Remove an extension MCP entry:

```bash
./extensions/install-antigravity.sh --uninstall dataforseo
```

On Windows PowerShell, use `.\extensions\install-antigravity.ps1` with the same arguments.

A `.bak` backup is saved automatically before modifying any existing `mcp_config.json`.

## Extension Types

| Extension | Type | Transport / Auth |
|---|---|---|
| `banana` | MCP | Stdio (`npx -y nanobanana-mcp`), `GEMINI_API_KEY` |
| `dataforseo` | MCP | Stdio (`npx -y dataforseo-mcp-server`), `DATAFORSEO_USERNAME` / `DATAFORSEO_PASSWORD` |
| `firecrawl` | MCP | Stdio (`npx -y firecrawl-mcp`), `FIRECRAWL_API_KEY` |
| `posthog` | MCP | Streamable HTTP (`https://mcp.posthog.com/mcp`), OAuth in Antigravity |
| `bing-webmaster` | REST API | `BING_WEBMASTER_API_KEY` or `~/.config/antigravity-seo/bing-webmaster.json` |
| `matomo` | REST API | `~/.config/antigravity-seo/matomo.json` |
| `shopify` | CLI | Signed crawl via `.shopify-env` (isolated by `PreToolUse` hook) |
| `unlighthouse` | CLI | Local Node.js CLI (`unlighthouse_run.py`) |

## Managing MCP Servers in Antigravity UI

- **Antigravity App**: open **Plugins > Installed > MCP Servers** (in the **Software Engineering** layout) to inspect, restart, or authenticate OAuth MCP servers such as PostHog.
- **Antigravity CLI (`agy`)**: run `/mcp`.
- **Antigravity IDE**: click **... > MCP Servers**.

## Security Guards

The root `hooks.json` registers `hooks/antigravity-pretool.py`, which enforces:

- **Credential store isolation**: blocks direct LLM reads/edits of `~/.config/antigravity-seo/`, legacy `~/.config/claude-seo/`, `$ANTIGRAVITY_SEO_PROFILE_DIR/`, and `.shopify-env`.
- **Shared config prompt**: prompts (`ask`) before reading/editing `~/.gemini/config/mcp_config.json`.
- **PostHog read-only gate**: allows metadata inspection and read-only `SELECT`/`WITH` queries only.
- **DataForSEO budget guard**: enforces daily spend caps and per-call cost checks via `scripts/dataforseo_costs.py`.

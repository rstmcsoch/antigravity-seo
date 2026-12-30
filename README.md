<!--
  Antigravity SEO (antigravity-seo): open-source SEO audit plugin and skill suite for Google Antigravity and Gemini.
  Technical SEO, Core Web Vitals (INP), E-E-A-T, Schema.org, AI search (GEO/AEO), agent readiness, local SEO, e-commerce, and international SEO.
  30 sub-skills, 20 specialist subagent profiles, 71 Python scripts, native Antigravity hooks, and 8 optional extensions. MIT licensed.
-->

<p align="center">
  <img src="assets/readme/antigravity-seo-hero.svg" width="1200" height="420" alt="Antigravity SEO: universal SEO plugin built natively for Google Antigravity and Gemini, featuring 30 skills, 20 subagents, 71 Python scripts, and 8 extensions." />
</p>

<h1 align="center">Antigravity SEO</h1>

<p align="center">
  <b>Open-source SEO analysis plugin and skill suite built natively for Google Antigravity (App, IDE, <code>agy</code> CLI, SDK) and Gemini CLI.</b><br />
  Technical SEO, Core Web Vitals, E-E-A-T, Schema.org, AI search (GEO/AEO), and agent readiness.
</p>

<p align="center">
  <a href="https://github.com/rstmcsoch/antigravity-seo/actions/workflows/antigravity.yml"><img src="https://github.com/rstmcsoch/antigravity-seo/actions/workflows/antigravity.yml/badge.svg" alt="Antigravity CI" /></a>
  <img src="https://img.shields.io/badge/Google%20Antigravity-Native%20Plugin-4285F4" alt="Google Antigravity Native Plugin" />
  <img src="https://img.shields.io/badge/Gemini%20CLI-Compatible-7C3AED" alt="Gemini CLI Compatible" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License: MIT" /></a>
  <a href="https://github.com/rstmcsoch/antigravity-seo/releases"><img src="https://img.shields.io/github/v/release/rstmcsoch/antigravity-seo" alt="Version" /></a>
</p>

<p align="center">
  <a href="#origin-and-credits">Origin</a> ·
  <a href="#what-was-adapted-for-antigravity">Antigravity Layer</a> ·
  <a href="#install">Install</a> ·
  <a href="#what-is-inside">What Is Inside</a> ·
  <a href="#workflows">Workflows</a> ·
  <a href="#extensions">Extensions</a> ·
  <a href="#verification">Verification</a> ·
  <a href="#faq">FAQ</a>
</p>

## What this is

**Antigravity SEO** is a **Google Antigravity-native fork of [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo)**, with cross-platform generator and packaging architecture inspired by [MADEVAL/opencode-seo](https://github.com/MADEVAL/opencode-seo).

Where the upstream repository targets Claude Code and the `opencode-seo` fork targets OpenCode V2, **this repository targets Google Antigravity and Gemini CLI first**. It keeps all 30 sub-skills, 20 specialist subagent definitions, 71 Python execution scripts, SSRF-safe fetchers, references, and schemas, and wraps them in a native Antigravity plugin layer (`plugin.json`, root `hooks.json`, `GEMINI.md`, `rules/AGENTS.md`, `.agents/skills/`, `.agents/subagents/`, Antigravity launchers, and `mcp_config.json` extension wiring).

| | Repository |
|---|---|
| **This fork** | [rstmcsoch/antigravity-seo](https://github.com/rstmcsoch/antigravity-seo) (Google Antigravity and Gemini CLI) |
| **Upstream** | [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) (Claude Code, MIT License) |
| **Reference port** | [MADEVAL/opencode-seo](https://github.com/MADEVAL/opencode-seo) (OpenCode V2 adaptation) |
| **License** | MIT, inherited from upstream |

## Origin and credits

- **Original project:** Claude SEO by [Agrici Daniel](https://agricidaniel.com/about) (MIT License). The SEO methodology, skill bodies, specialist agent prompts, reference docs, Python scripts, JSON-LD schemas, and SSRF protections originate upstream.
- **Architectural inspiration:** [MADEVAL/opencode-seo](https://github.com/MADEVAL/opencode-seo) demonstrated keeping canonical `skills/` and `agents/` intact while generating a clean harness-native target layer with drift checking and dedicated installers.
- **This repository:** adds the native Google Antigravity plugin manifest, lifecycle hook adapters, `GEMINI.md` and plugin rules, Antigravity target generator, `.agents/` workspace output, `ANTIGRAVITY_SEO_*` env vars with legacy fallbacks, launchers, installers, MCP extension manager, tests, and documentation.
- **Upstream demos and marketing assets:** videos, star history, Search Console screenshots, and community links from the original Claude SEO project are not presented here as claims about this fork.

## What was adapted for Antigravity

### Native Google Antigravity plugin layer

- **`.antigravity-plugin/` and root `plugin.json`**: official Antigravity plugin manifest (`antigravity-seo`) and marketplace manifest mirroring `.claude-plugin/` and `.codex-plugin/`, with display name, logo, keywords, and suggested prompts.
- **Root `hooks.json`**: native Antigravity protojson lifecycle hooks:
  - `PreToolUse` (`hooks/antigravity-pretool.py`): blocks direct LLM reads/edits of isolated credential stores (`~/.config/antigravity-seo/`, legacy `~/.config/claude-seo/`, `$ANTIGRAVITY_SEO_PROFILE_DIR/`, `.shopify-env`), enforces read-only PostHog queries, and enforces DataForSEO budget checks.
  - `PostToolUse` (`hooks/antigravity-posttool.py`): validates JSON-LD Schema.org blocks after editing HTML/JSX/TSX/Astro/Vue/Svelte/JSON-LD/PHP files.
- **`GEMINI.md` and `rules/AGENTS.md`**: native instructions automatically discovered by Google Antigravity (App, IDE, `agy` CLI, SDK) and Gemini CLI.
- **Generated `.agents/` workspace layer** (built by `scripts/build_antigravity.py`):
  - **`.agents/skills/`**: all 30 skills rewritten to use `./scripts/antigravity-seo` (zero `${CLAUDE_PLUGIN_ROOT}` placeholders), `ANTIGRAVITY_SEO_*` env vars, `~/.config/antigravity-seo/` paths, and Antigravity's `define_subagent` / `invoke_subagent` protocol.
  - **`.agents/subagents/`**: all 20 specialist profiles stripped of Anthropic-only `model: sonnet`/`opus` and `maxTurns` fields, set to `model: inherit` so they run on your active Antigravity session model (Gemini Neon, Helium, Carbon, Hydrogen, Argon, or Orchestrator), and mapped to native Antigravity tool names (`view_file`, `write_to_file`, `replace_file_content`, `run_command`, `find_by_name`, `grep_search`, `google:browse`, `google_search`, `invoke_subagent`).

### Runtime, launchers, and configuration

- **`scripts/antigravity-seo`** (Unix/macOS) and **`scripts/antigravity-seo.ps1`** (Windows PowerShell) launchers forwarding to `scripts/runtime.py` using Python 3.11 to 3.14.
- **`ANTIGRAVITY_SEO_*` environment variables** with automatic fallback to legacy `CLAUDE_SEO_*`:
  - `ANTIGRAVITY_SEO_PYTHON`
  - `ANTIGRAVITY_SEO_DATA_DIR`
  - `ANTIGRAVITY_SEO_PROFILE_DIR`
  - `ANTIGRAVITY_SEO_CONFIG_DIR`
  - `ANTIGRAVITY_SEO_GOOGLE_AUTH`
  - `ANTIGRAVITY_SEO_LOCAL_TARGETS`
  - `ANTIGRAVITY_SEO_TRUSTED_PROXIES`
  - `ANTIGRAVITY_SEO_CHROMIUM_NO_SANDBOX` / `ANTIGRAVITY_SEO_CHROMIUM_REQUIRE_SANDBOX`
  - `ANTIGRAVITY_SEO_WIN_SID`
- **Credentials and cache paths**: default to `~/.config/antigravity-seo/` and `~/.cache/antigravity-seo/`, automatically falling back to existing `~/.config/claude-seo/` or `~/.cache/claude-seo/` directories so existing setups are never lost.
- **Installers and MCP wiring**:
  - `install-antigravity.sh` / `install-antigravity.ps1` (`scripts/install_antigravity_package.py`) install globally to `~/.gemini/config/plugins/antigravity-seo/` or into any workspace with `--workspace <dir>`.
  - `extensions/install-antigravity.sh` / `extensions/install-antigravity.ps1` (`scripts/install_antigravity_extension.py`) configure optional MCP extensions in Antigravity's native `mcp_config.json` format with automatic `.bak` backups.

### Pure Antigravity repository

Claude Code and Codex plugin directories (`.claude-plugin/`, `.codex-plugin/`, `CLAUDE.md`, `install.sh`, `hooks/hooks.json`, `scripts/claude-seo`) and upstream marketing assets have been removed so this repository stays focused on **Google Antigravity** and **Gemini CLI**. For Claude Code or OpenCode V2, use [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) or [MADEVAL/opencode-seo](https://github.com/MADEVAL/opencode-seo) directly.

## Install

### Requirements

- **Google Antigravity** (App, IDE, `agy` CLI, or SDK) or **Gemini CLI**.
- **Python 3.11 to 3.14**.
- **Node.js 22+** only if you install MCP extensions or Unlighthouse.
- **Git** to clone the repository.

### Global Antigravity plugin install (macOS / Linux)

```bash
git clone https://github.com/rstmcsoch/antigravity-seo.git
cd antigravity-seo
./install-antigravity.sh
```

Skip Chromium download (raw HTTP audits still work):

```bash
./install-antigravity.sh --skip-browser
```

### Global Antigravity plugin install (Windows PowerShell)

```powershell
git clone https://github.com/rstmcsoch/antigravity-seo.git
cd antigravity-seo
.\install-antigravity.ps1
```

Override the config directory with `ANTIGRAVITY_CONFIG_DIR` (defaults to `~/.gemini/config`).

### Workspace-only install (open in Antigravity or Gemini CLI)

You can open this repository directly in Antigravity or Gemini CLI, or install `.agents/skills/` and `.agents/subagents/` into another project:

```bash
./install-antigravity.sh --workspace /path/to/your/project
```

### Set up or check the Python runtime

```bash
./scripts/antigravity-seo setup          # isolated .venv + Playwright Chromium
./scripts/antigravity-seo setup --skip-browser
./scripts/antigravity-seo doctor         # read-only runtime check
```

### Uninstall

```bash
./install-antigravity.sh --uninstall
```

Credentials in `~/.config/antigravity-seo/` and caches in `~/.cache/antigravity-seo/` are preserved on uninstall; remove them manually if desired.

See [docs/ANTIGRAVITY-INSTALL.md](docs/ANTIGRAVITY-INSTALL.md) for detailed instructions and troubleshooting.

## What is inside

| Component | Count | Location |
|---|---:|---|
| Antigravity plugin manifest | 1 | `.antigravity-plugin/`, `plugin.json` |
| SEO sub-skills (Antigravity-native) | 30 | `skills/`, `.agents/skills/` |
| Specialist subagents (`model: inherit`) | 20 | `agents/`, `.agents/subagents/` |
| Python execution scripts | 71 | `scripts/` |
| Optional extensions | 8 | `extensions/` |
| Native lifecycle hooks | 2 | `hooks.json`, `hooks/antigravity-*.py` |

Areas covered:

- **Technical SEO:** crawlability, indexability, redirects, security headers, TLS, sitemaps, robots.txt, JS rendering, and Core Web Vitals (**LCP**, **INP**, **CLS**).
- **Content quality:** E-E-A-T evaluation, readability, information density, templated metadata detection, cross-page fact consistency, and content briefs.
- **Structured data:** Schema.org detection, JSON-LD validation, rich-result checks, and markup generation.
- **GEO / AEO and agent readiness:** AI Overviews / ChatGPT / Perplexity citability, AI crawler access, `llms.txt`, WebMCP, and Lighthouse Agentic Browsing.
- **Local, e-commerce, and international SEO:** Google Business Profile signals, geo-grids, product schema, merchant checks, and hreflang/i18n parity.
- **Growth and monitoring:** backlinks (Bing Webmaster, Common Crawl), Google APIs (GSC, PageSpeed, CrUX, Indexing, GA4), semantic clustering, SXO, drift monitoring, programmatic SEO, competitor comparison pages, and the FLOW framework.

## Workflows

Ask Antigravity naturally or invoke a skill by workflow name:

```text
Run a full SEO audit of https://example.com
Run a technical SEO and Core Web Vitals check on https://example.com
Analyze AI search (GEO) and agent readiness for https://example.com
Validate and generate Schema.org markup for https://example.com
Check sitemap and robots.txt for https://example.com
Audit local SEO signals for https://example.com
Capture a drift baseline for https://example.com
```

Or run scripts directly from the terminal:

```bash
./scripts/antigravity-seo run fetch_page.py https://example.com
./scripts/antigravity-seo run parse_html.py --url https://example.com
./scripts/antigravity-seo run page_checks.py --url https://example.com
./scripts/antigravity-seo run transport_check.py https://example.com
./scripts/antigravity-seo run sitemap_discovery.py https://example.com --json
./scripts/antigravity-seo run pagespeed_check.py https://example.com --json
./scripts/antigravity-seo run drift_baseline.py https://example.com
```

See [docs/COMMANDS.md](docs/COMMANDS.md) for the complete command reference.

## How a full audit works

1. **Initial crawl and fetch.** Antigravity fetches target pages through SSRF-safe Python scripts (`url_safety.py`), automatically using headless Playwright Chromium when JavaScript rendering is required, and saves artifacts under `{domain}-audit/raw/`.
2. **Parallel specialist subagents.** Independent specialist profiles from `.agents/subagents/` run in parallel via `invoke_subagent` using `Model: "inherit"` (your active Gemini/Antigravity model). Each specialist writes to `{domain}-audit/findings/`.
3. **Merge and prioritize.** Findings are combined into a scored report and prioritized action plan (Critical, High, Medium, Low), with optional HTML/PDF/XLSX exports.
4. **Single-agent fallback.** In hosts without subagent dispatch (such as standalone Gemini CLI), specialists execute inline in sequence.

## Extensions

Antigravity SEO works out of the box with no API keys. Eight optional extensions add live data when you provide your own accounts:

| Extension | Type | Purpose |
|---|---|---|
| `banana` | MCP | AI image generation via `nanobanana-mcp` (Gemini) |
| `dataforseo` | MCP | Live SERP, keyword, backlink, and AI visibility data (paid per use) |
| `firecrawl` | MCP | JavaScript-heavy full-site crawling and mapping |
| `posthog` | MCP | Product analytics (Streamable HTTP, read-only guarded) |
| `bing-webmaster` | REST API | Bing Webmaster Tools data and IndexNow submission |
| `matomo` | REST API | Matomo Reporting API integration |
| `shopify` | CLI | Signed sitemap crawl of a Shopify store you administer |
| `unlighthouse` | CLI | Multi-page Lighthouse audits via Node.js |

Manage extensions for Antigravity with:

```bash
./extensions/install-antigravity.sh --list
./extensions/install-antigravity.sh dataforseo --dry-run
./extensions/install-antigravity.sh dataforseo
./extensions/install-antigravity.sh --uninstall dataforseo
```

See [docs/ANTIGRAVITY-MCP.md](docs/ANTIGRAVITY-MCP.md) and [docs/MCP-INTEGRATION.md](docs/MCP-INTEGRATION.md).

## Verification

```bash
python3 scripts/build_antigravity.py --check
python3 scripts/portability_check.py
pytest tests/test_antigravity_port.py tests/test_portability.py tests/test_no_em_dash.py -q
```

## FAQ

<details>
<summary><b>Do I need API keys?</b></summary>
<br />

No. Core audits work without API keys. Optional free Google APIs (PageSpeed Insights, CrUX, Search Console, GA4) and optional extensions can be connected when you want field data or live SERP/backlink intelligence. Keys stay local on your machine in `~/.config/antigravity-seo/`.

</details>

<details>
<summary><b>Which models does Antigravity SEO use?</b></summary>
<br />

Every generated subagent in `.agents/subagents/` uses `model: inherit`, so it automatically uses whichever model you select in Google Antigravity (Gemini Neon, Gemini Helium, Gemini Carbon, Gemini Hydrogen, Gemini Argon, or Orchestrator) with no Anthropic model pins.

</details>

<details>
<summary><b>Does it handle JavaScript SPAs like Next.js, React, or Vue?</b></summary>
<br />

Yes. When a page requires JavaScript to render its content, the runtime automatically falls back to Playwright Chromium (installed by `./scripts/antigravity-seo setup`).

</details>

<details>
<summary><b>Does my data leave my computer?</b></summary>
<br />

Reports and caches are stored locally on your machine. Analyzed page content is processed by whichever model/provider your Antigravity or Gemini CLI session uses. No third-party SEO API receives your data unless you connect an extension or Google API yourself. See [PRIVACY.md](PRIVACY.md).

</details>

<details>
<summary><b>What about Claude Code or OpenCode?</b></summary>
<br />

This repository is dedicated solely to **Google Antigravity** and **Gemini CLI** (all Claude Code and Codex plugin files have been removed). Use [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) for Claude Code or [MADEVAL/opencode-seo](https://github.com/MADEVAL/opencode-seo) for OpenCode V2.

</details>

## Docs

[Antigravity Install](docs/ANTIGRAVITY-INSTALL.md) · [Antigravity MCP](docs/ANTIGRAVITY-MCP.md) · [Installation](docs/INSTALLATION.md) · [Commands](docs/COMMANDS.md) · [Architecture](docs/ARCHITECTURE.md) · [Troubleshooting](docs/TROUBLESHOOTING.md) · [Security](SECURITY.md) · [Privacy](PRIVACY.md) · [Contributing](CONTRIBUTING.md) · [Contributors](CONTRIBUTORS.md)

## License

MIT License. See [LICENSE](LICENSE). Original Claude SEO copyright (c) Agrici Daniel; Antigravity SEO adaptation maintained by [@rstmcsoch](https://github.com/rstmcsoch).

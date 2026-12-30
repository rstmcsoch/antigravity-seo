<!--
  Antigravity SEO: free, open-source SEO audit plugin built natively for Google Antigravity and Gemini.
  30 sub-skills, 20 subagent profiles, 71 Python scripts, native hooks, and 8 optional extensions. MIT licensed.
-->

<p align="center">
  <img src="assets/readme/antigravity-seo-hero.svg" width="720" alt="Antigravity SEO: Turn Google Antigravity into a full SEO team. 30 skills, 20 agents, 74 scripts." />
</p>

<h3 align="center">Free, open-source SEO audits, AI search (GEO), and schema checks inside Google Antigravity.</h3>

<p align="center">
  <a href="https://github.com/rstmcsoch/antigravity-seo/actions/workflows/antigravity.yml"><img src="https://github.com/rstmcsoch/antigravity-seo/actions/workflows/antigravity.yml/badge.svg" alt="Antigravity CI" /></a>
  <img src="https://img.shields.io/badge/Google%20Antigravity-Native%20Plugin-3186FF" alt="Google Antigravity Native Plugin" />
  <img src="https://img.shields.io/badge/Gemini-model%3A%20inherit-00B95C" alt="Gemini model inherit" />
  <img src="https://img.shields.io/badge/Python-3.11--3.14-FBBC04" alt="Python 3.11 to 3.14" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-FC413D.svg" alt="License: MIT" /></a>
</p>

<p align="center">
  <a href="antigravity://open?prompt=Run%20a%20full%20SEO%20audit%20of%20https%3A%2F%2Fexample.com%20using%20Antigravity%20SEO">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://antigravity.google/assets/image/buttons/open_dark_32.svg" />
      <source media="(prefers-color-scheme: light)" srcset="https://antigravity.google/assets/image/buttons/open_light_32.svg" />
      <img height="32" alt="Open in Antigravity" src="https://antigravity.google/assets/image/buttons/open_dark_32.svg" />
    </picture>
  </a>
</p>

<p align="center">
  <a href="#install-in-30-seconds">Install</a> ·
  <a href="#architecture">Architecture</a> ·
  <a href="#how-an-audit-runs">Pipeline</a> ·
  <a href="#20-parallel-subagents">Subagents</a> ·
  <a href="#30-seo-skills">Skills</a> ·
  <a href="#security-and-hooks">Hooks</a> ·
  <a href="#extensions">Extensions</a> ·
  <a href="#faq">FAQ</a>
</p>

---

Give Antigravity any URL. It crawls the site, renders JavaScript pages when needed, fans out up to **20 specialist SEO agents** on your active **Gemini** model, and hands back a clear fix plan ranked from **Critical** to **Low**.

No API keys required. No per-site limits. Everything stays local.

---

## Install in 30 seconds

<p align="center">
  <img src="assets/readme/cli-terminal.svg" width="560" alt="Animated terminal showing install-antigravity.sh, doctor health check, and live SEO audit fan-out" />
</p>

Requires **Google Antigravity** (App, IDE, `agy` CLI, or SDK) or **Gemini CLI**, **Git**, and **Python 3.11 to 3.14**.

**macOS / Linux**

```bash
git clone https://github.com/rstmcsoch/antigravity-seo.git
cd antigravity-seo
./install-antigravity.sh
```

**Windows (PowerShell)**

```powershell
git clone https://github.com/rstmcsoch/antigravity-seo.git
cd antigravity-seo
.\install-antigravity.ps1
```

> **Tip:** Add `--skip-browser` for a fast install without Playwright Chromium, or `--workspace /path/to/repo` to drop `.agents/` into a single project.

---

## Architecture

Everything is structured natively for **Google Antigravity** and **Gemini CLI**. No Claude Code or Codex plugin files remain.

<p align="center">
  <img src="assets/readme/architecture.svg" width="560" alt="Antigravity SEO architecture: Surfaces, Plugin layer, 30 skills, 20 subagents, 74 scripts, local outputs, and optional MCP extensions" />
</p>

---

## How an audit runs

<p align="center">
  <img src="assets/readme/workflow.svg" width="560" alt="Animated 4-step SEO audit pipeline: Fetch and Render, Run Specialists, Score and Prioritize, Report and Track" />
</p>

1. **Fetch once, reuse everywhere.** SSRF-safe Python scripts crawl the page and automatically switch to Playwright Chromium for React, Next.js, or Vue SPAs.
2. **Parallel specialists.** Independent subagents launch together via `invoke_subagent` and share cached `raw/` artifacts instead of re-fetching.
3. **Evidence first.** Verified findings are merged into a scored report and prioritized fix plan (HTML, PDF, or XLSX).
4. **Track regressions.** Snapshot baselines before shipping and diff after deploy with `drift_baseline.py` and `drift_compare.py`.

---

## 20 parallel subagents

<p align="center">
  <img src="assets/readme/agents-swarm.svg" width="560" alt="Animated multi-agent swarm diagram showing 20 SEO specialist subagents orchestrated by Gemini" />
</p>

## Powered by your Gemini model

Every subagent uses `model: inherit` with zero hardcoded third-party model pins, so audits automatically run on whichever model is active in your Antigravity session.

<p align="center">
  <img src="assets/readme/gemini-models.svg" width="560" alt="Gemini model inheritance diagram showing Neon, Helium, Carbon, Hydrogen, Argon, and Orchestrator" />
</p>

---

## 30 SEO skills

<p align="center">
  <img src="assets/readme/skills-map.svg" width="560" alt="Visual IDE tree map of all 30 SEO skills grouped into 6 modules" />
</p>

| Goal | Copy-paste prompt |
|---|---|
| **Full site audit** | `Run a full SEO audit of https://example.com and prioritize fixes by impact` |
| **Technical & speed** | `Check technical SEO, security headers, and Core Web Vitals for https://example.com` |
| **AI search & agents** | `Analyze AI search (GEO) and agent readiness (llms.txt, WebMCP) for https://example.com` |
| **Schema markup** | `Validate existing Schema.org JSON-LD and draft fixes for https://example.com` |
| **Sitemaps & robots** | `Discover and validate sitemaps and robots.txt for https://example.com` |
| **Content quality** | `Audit E-E-A-T, readability, and duplicate metadata on https://example.com/blog` |
| **Local SEO** | `Audit local SEO signals and NAP consistency for https://example.com` |
| **Drift check** | `Capture an SEO drift baseline for https://example.com` |

---

## Security and hooks

Root `hooks.json` registers native Antigravity lifecycle hooks that guard credentials, budgets, network egress, and structured data automatically.

<p align="center">
  <img src="assets/readme/hooks-security.svg" width="560" alt="Security and quality gate pipeline: PreToolUse guard, SSRF url_safety.py, and PostToolUse JSON-LD validator" />
</p>

---

## Extensions

Core audits work out of the box with **zero API keys**. Connect optional extensions only when you want live external data from your own accounts (Node.js 22+ required for MCP servers):

<p align="center">
  <img src="assets/readme/extensions-hub.svg" width="560" alt="Extensions hub diagram connecting 4 MCP servers, 2 REST APIs, and 2 CLIs into Antigravity SEO" />
</p>

```bash
./extensions/install-antigravity.sh --list
./extensions/install-antigravity.sh dataforseo --dry-run
./extensions/install-antigravity.sh dataforseo
```

Entries merge safely into Antigravity's `mcp_config.json` with automatic `.bak` backups. See [docs/ANTIGRAVITY-MCP.md](docs/ANTIGRAVITY-MCP.md).

---

## More technical details

<details>
<summary><b>Run scripts directly from your terminal</b></summary>
<br />

```bash
./scripts/antigravity-seo doctor
./scripts/antigravity-seo run fetch_page.py https://example.com
./scripts/antigravity-seo run parse_html.py --url https://example.com
./scripts/antigravity-seo run page_checks.py --url https://example.com
./scripts/antigravity-seo run transport_check.py https://example.com
./scripts/antigravity-seo run sitemap_discovery.py https://example.com --json
./scripts/antigravity-seo run pagespeed_check.py https://example.com --json
./scripts/antigravity-seo run drift_baseline.py https://example.com
```

On Windows PowerShell, use `.\scripts\antigravity-seo.ps1` instead. Full list: [docs/COMMANDS.md](docs/COMMANDS.md).

</details>

<details>
<summary><b>Environment variables</b></summary>
<br />

Legacy `CLAUDE_SEO_*` variable names still work as fallbacks:

- `ANTIGRAVITY_SEO_PYTHON`: force a specific Python 3.11 to 3.14 interpreter
- `ANTIGRAVITY_SEO_PROFILE_DIR`: isolate credentials per client/project
- `ANTIGRAVITY_SEO_CONFIG_DIR`: isolate DataForSEO budget config and ledger
- `ANTIGRAVITY_SEO_LOCAL_TARGETS`: allowlist private/staging hosts for SSRF-guarded scripts
- `ANTIGRAVITY_SEO_GOOGLE_AUTH=adc`: prefer `gcloud` Application Default Credentials

</details>

<details>
<summary><b>Verify repository & assets</b></summary>
<br />

```bash
python3 scripts/build_antigravity.py --check
python3 scripts/portability_check.py
pytest tests/test_antigravity_port.py tests/test_portability.py tests/test_no_em_dash.py -q
```

</details>

<details>
<summary><b>Lottie animation asset (responsive web &amp; docs embed)</b></summary>
<br />

GitHub strips JavaScript/Lottie players inside Markdown, so all diagrams above use **mobile-first SMIL-animated SVGs** (`560px` wide with `15px-22px` typography) that animate live and stay readable on phones. A matching Lottie v5.7 JSON animation is included at [`assets/readme/lottie/seo-audit-flow.json`](assets/readme/lottie/seo-audit-flow.json) for docs or websites:

```html
<div id="seo-lottie" style="width:100%;max-width:240px;aspect-ratio:1/1;margin:auto"></div>
```

</details>

<details>
<summary><b>Uninstall</b></summary>
<br />

```bash
./install-antigravity.sh --uninstall
```

Credentials (`~/.config/antigravity-seo/`) and caches (`~/.cache/antigravity-seo/`) stay intact unless you delete them manually.

</details>

---

## FAQ

<details>
<summary><b>Do I need any API keys?</b></summary>
<br />

No. Everything runs without keys. Connect free Google APIs (Search Console, PageSpeed Insights, CrUX, GA4) or optional extensions only when you want field or live SERP data.

</details>

<details>
<summary><b>Does it handle React, Next.js, or Vue SPAs?</b></summary>
<br />

Yes. When a page requires JavaScript to render, the runtime automatically opens it in headless Playwright Chromium.

</details>

<details>
<summary><b>Where are my reports and keys stored?</b></summary>
<br />

Reports stay in your workspace, credentials live in `~/.config/antigravity-seo/`, and caches live in `~/.cache/antigravity-seo/`. There is no telemetry. See [PRIVACY.md](PRIVACY.md).

</details>

<details>
<summary><b>Looking for Claude Code or OpenCode instead?</b></summary>
<br />

This repo is dedicated purely to **Google Antigravity** and **Gemini CLI**. Use [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) for Claude Code or [MADEVAL/opencode-seo](https://github.com/MADEVAL/opencode-seo) for OpenCode V2.

</details>

---

## Credits & License

<p align="center">
  <img src="assets/antigravity-icon.svg" width="36" height="36" alt="Google Antigravity icon" />
  &nbsp;&nbsp;&nbsp;
  <img src="assets/gemini-icon.svg" width="36" height="36" alt="Google Gemini icon" />
  &nbsp;&nbsp;&nbsp;
  <img src="assets/gemini-cli-icon.svg" width="36" height="36" alt="Gemini CLI icon" />
</p>

- **Upstream project:** [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) by [Agrici Daniel](https://agricidaniel.com/about) (MIT License)
- **Port architecture inspiration:** [MADEVAL/opencode-seo](https://github.com/MADEVAL/opencode-seo)
- **Icons:** Google Antigravity symbol from [antigravity.google/press](https://antigravity.google/press/); Gemini and Gemini CLI icons via [theSVG](https://thesvg.org)
- **Antigravity SEO fork:** maintained by [@rstmcsoch](https://github.com/rstmcsoch) · MIT License ([LICENSE](LICENSE))

[Install Guide](docs/ANTIGRAVITY-INSTALL.md) · [MCP Guide](docs/ANTIGRAVITY-MCP.md) · [Commands](docs/COMMANDS.md) · [Architecture](docs/ARCHITECTURE.md) · [Troubleshooting](docs/TROUBLESHOOTING.md) · [Security](SECURITY.md) · [Privacy](PRIVACY.md) · [Contributing](CONTRIBUTING.md)

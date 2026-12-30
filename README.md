<!--
  Antigravity SEO: free, open-source SEO audit plugin built natively for Google Antigravity and Gemini.
  30 sub-skills, 20 subagent profiles, 71 Python scripts, native hooks, and 8 optional extensions. MIT licensed.
-->

<p align="center">
  <img src="assets/readme/antigravity-seo-hero.svg" width="100%" alt="Antigravity SEO: Turn Google Antigravity into a full SEO team. 30 skills, 20 agents, 71 scripts." />
</p>

<h3 align="center">Free, open-source SEO audits, AI search (GEO), and schema checks inside Google Antigravity.</h3>

<p align="center">
  <a href="https://github.com/rstmcsoch/antigravity-seo/actions/workflows/antigravity.yml"><img src="https://github.com/rstmcsoch/antigravity-seo/actions/workflows/antigravity.yml/badge.svg" alt="Antigravity CI" /></a>
  <img src="https://img.shields.io/badge/Google%20Antigravity-Native%20Plugin-3186FF" alt="Google Antigravity Native Plugin" />
  <img src="https://img.shields.io/badge/Python-3.11--3.14-00B95C" alt="Python 3.11 to 3.14" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-FBBC04.svg" alt="License: MIT" /></a>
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
  <a href="#what-it-checks">What It Checks</a> ·
  <a href="#how-it-works">How It Works</a> ·
  <a href="#prompts-to-try">Prompts</a> ·
  <a href="#extensions">Extensions</a> ·
  <a href="#faq">FAQ</a>
</p>

---

Give Antigravity any URL. It crawls the site, renders JavaScript pages when needed, fans out up to **20 specialist SEO agents** on your active Gemini model, and hands back a clear fix plan ranked from **Critical** to **Low**.

No API keys required. No per-site limits. Everything stays local.

| | |
|---|---|
| **Find what is actually broken** | Crawlability, indexing, sitemaps, robots.txt, redirects, TLS, security headers, and Core Web Vitals (**LCP**, **INP**, **CLS**). |
| **Rank in AI search too** | Check if Google AI Overviews, ChatGPT, and Perplexity can crawl and cite your pages, plus `llms.txt`, WebMCP, and agent readiness. |
| **Fix content & schema fast** | Audit E-E-A-T, thin pages, templated titles, cross-page fact contradictions, and generate valid Schema.org JSON-LD. |
| **Built for Antigravity** | Ships `.antigravity-plugin/`, root `plugin.json`, `hooks.json`, `GEMINI.md`, and `.agents/`. Zero Claude Code or Codex clutter. |

---

## Install in 30 seconds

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

> **Tip:** Add `--skip-browser` for a fast install without Playwright Chromium (raw HTML audits still work), or `--workspace /path/to/repo` to drop `.agents/` into a single project.

Check that everything is healthy anytime:

```bash
./scripts/antigravity-seo doctor
```

---

## What it checks

| Category | What you get |
|---|---|
| **Technical SEO** | Crawlability, canonicals, status codes, redirect chains, robots.txt, sitemaps, HTTPS/headers, and SPA rendering |
| **Speed & Core Web Vitals** | **LCP**, **INP**, **CLS** analysis (INP replaced FID in 2024), preload checks, and optional PageSpeed/CrUX field data |
| **Content & E-E-A-T** | Experience/trust signals, readability, thin content, templated metadata, content briefs, and fact consistency |
| **Structured Data** | Schema.org detection, retired-type warnings, JSON-LD generation, and automatic post-edit validation |
| **AI Search (GEO) & Agents** | Citation readiness, AI crawler access, brand entity signals, `llms.txt`, WebMCP, and Lighthouse Agentic Browsing |
| **Local, Store & Global** | Google Business Profile signals, geo-grids, product/merchant schema, and hreflang/i18n parity |
| **Growth & Monitoring** | Backlinks (Bing + Common Crawl), semantic keyword clustering, SXO, competitor pages, and SEO drift tracking |

---

## How it works

<p align="center">
  <img src="assets/readme/workflow.svg" width="100%" alt="4-step workflow: Fetch and Render, Run Specialists, Score and Prioritize, Report and Track" />
</p>

1. **Fetch once, reuse everywhere.** Pages are fetched through SSRF-safe Python scripts (`url_safety.py`), automatically switching to headless Chromium for React, Next.js, or Vue SPAs.
2. **Parallel specialists.** Independent agents from `.agents/subagents/` run together with `model: inherit`, so they automatically use whichever Gemini/Antigravity model you pick.
3. **Evidence first.** Findings are merged into a scored report and prioritized action plan, with optional HTML, PDF, and XLSX exports.
4. **Track regressions.** Save a baseline before shipping and diff after deployment with `drift_baseline.py` and `drift_compare.py`.

---

## Prompts to try

Once installed, just ask Antigravity in plain English:

```text
Run a full SEO audit of https://example.com
```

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

## Inside the box

| Component | Count | Where it lives |
|---|---:|---|
| Antigravity plugin manifests | 1 | `.antigravity-plugin/`, `plugin.json` |
| SEO skills | 30 | `skills/`, `.agents/skills/` |
| Specialist subagents (`model: inherit`) | 20 | `agents/`, `.agents/subagents/` |
| Python audit scripts | 71 | `scripts/` |
| Native lifecycle hooks | 2 | `hooks.json`, `hooks/antigravity-*.py` |
| Optional extensions | 8 | `extensions/` |

---

## Extensions

Everything works out of the box with **zero API keys**. Connect optional extensions only when you want extra live data from your own accounts (Node.js 22+ required for MCP extensions):

| Extension | Type | What it adds |
|---|---|---|
| **DataForSEO** | MCP | Live SERP, keyword volume, backlink, and AI visibility data |
| **Firecrawl** | MCP | Deep crawling for JavaScript-heavy sites |
| **Banana** | MCP | AI image generation (Gemini) for OG previews and hero images |
| **PostHog** | MCP | Organic traffic and landing-page analytics (read-only guarded) |
| **Bing Webmaster** | API | Bing search data and instant IndexNow submissions |
| **Matomo** | API | Self-hosted Matomo Reporting API traffic data |
| **Shopify** | CLI | Signed, sitemap-complete crawl of a Shopify store you own |
| **Unlighthouse** | CLI | Multi-page Lighthouse audits across your site |

```bash
./extensions/install-antigravity.sh --list
./extensions/install-antigravity.sh dataforseo --dry-run
./extensions/install-antigravity.sh dataforseo
```

Config entries are written safely to Antigravity's `mcp_config.json` with automatic `.bak` backups. See [docs/ANTIGRAVITY-MCP.md](docs/ANTIGRAVITY-MCP.md).

---

## Deep dive

<details>
<summary><b>Run scripts directly from your terminal</b></summary>
<br />

```bash
./scripts/antigravity-seo run fetch_page.py https://example.com
./scripts/antigravity-seo run parse_html.py --url https://example.com
./scripts/antigravity-seo run page_checks.py --url https://example.com
./scripts/antigravity-seo run transport_check.py https://example.com
./scripts/antigravity-seo run sitemap_discovery.py https://example.com --json
./scripts/antigravity-seo run pagespeed_check.py https://example.com --json
./scripts/antigravity-seo run drift_baseline.py https://example.com
```

On Windows PowerShell, use `.\scripts\antigravity-seo.ps1` instead. See [docs/COMMANDS.md](docs/COMMANDS.md) for every command.

</details>

<details>
<summary><b>Safety hooks & environment variables</b></summary>
<br />

Root `hooks.json` enables two native Antigravity hooks automatically:

- **PreToolUse (`hooks/antigravity-pretool.py`)**: blocks direct reads/edits of credential stores (`~/.config/antigravity-seo/`, legacy `~/.config/claude-seo/`, `.shopify-env`), prompts before touching `~/.gemini/config/mcp_config.json`, enforces read-only PostHog queries, and checks DataForSEO budget limits.
- **PostToolUse (`hooks/antigravity-posttool.py`)**: validates JSON-LD Schema.org blocks whenever you edit HTML, JSX, TSX, Vue, Svelte, Astro, JSON-LD, or PHP files.

Common overrides (`CLAUDE_SEO_*` names still work as legacy fallbacks):

- `ANTIGRAVITY_SEO_PYTHON`: force a specific Python 3.11 to 3.14 interpreter
- `ANTIGRAVITY_SEO_PROFILE_DIR`: isolate credentials per client/project
- `ANTIGRAVITY_SEO_CONFIG_DIR`: isolate DataForSEO budget config and ledger
- `ANTIGRAVITY_SEO_LOCAL_TARGETS`: allowlist private/staging hosts for SSRF-guarded scripts
- `ANTIGRAVITY_SEO_GOOGLE_AUTH=adc`: prefer `gcloud` Application Default Credentials

</details>

<details>
<summary><b>Verify the repository locally</b></summary>
<br />

```bash
python3 scripts/build_antigravity.py --check
python3 scripts/portability_check.py
pytest tests/test_antigravity_port.py tests/test_portability.py tests/test_no_em_dash.py -q
```

</details>

<details>
<summary><b>Uninstall</b></summary>
<br />

```bash
./install-antigravity.sh --uninstall
```

Your credentials in `~/.config/antigravity-seo/` and caches in `~/.cache/antigravity-seo/` are preserved unless you delete them manually.

</details>

---

## FAQ

<details>
<summary><b>Do I need any API keys?</b></summary>
<br />

No. Everything runs without keys. Free Google APIs (Search Console, PageSpeed Insights, CrUX, GA4) and optional extensions can be connected later if you want real field data.

</details>

<details>
<summary><b>Which AI models does it use?</b></summary>
<br />

All 20 subagent profiles use `model: inherit`, so they run on whichever model your Antigravity session uses (Gemini Neon, Helium, Carbon, Hydrogen, Argon, or Orchestrator).

</details>

<details>
<summary><b>Does it handle React, Next.js, or Vue SPAs?</b></summary>
<br />

Yes. When a page needs JavaScript to render content, the runtime automatically opens it in headless Playwright Chromium.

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

- **Upstream project:** [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) by [Agrici Daniel](https://agricidaniel.com/about) (MIT License)
- **Port architecture inspiration:** [MADEVAL/opencode-seo](https://github.com/MADEVAL/opencode-seo)
- **Google Antigravity icon:** official symbol from [antigravity.google/press](https://antigravity.google/press/)
- **Antigravity SEO fork:** maintained by [@rstmcsoch](https://github.com/rstmcsoch) · MIT License ([LICENSE](LICENSE))

[Install Guide](docs/ANTIGRAVITY-INSTALL.md) · [MCP Guide](docs/ANTIGRAVITY-MCP.md) · [Commands](docs/COMMANDS.md) · [Architecture](docs/ARCHITECTURE.md) · [Troubleshooting](docs/TROUBLESHOOTING.md) · [Security](SECURITY.md) · [Privacy](PRIVACY.md) · [Contributing](CONTRIBUTING.md)

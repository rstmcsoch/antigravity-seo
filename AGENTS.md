# Antigravity SEO: Multi-Platform Agent Instructions

> Built first for **Google Antigravity** (App, IDE, `agy` CLI, SDK) and **Gemini CLI**,
> while remaining compatible with **Cursor**, **Cursor Cloud Agents**, **Grok Build**,
> **OpenAI Codex CLI**, **Cline**, **Aider**, and **Claude Code**.
>
> Antigravity / Gemini users: see `GEMINI.md` and `plugin.json` for native plugin details.
> Claude Code legacy layer: see `CLAUDE.md`.

## Cross-platform portability (v3.0.1)

Every canonical skill in `skills/*/SKILL.md` is authored to a portable subset of the
Agent Skills spec. Validate compatibility via:

```bash
./scripts/antigravity-seo run portability_check.py
```

The check confirms each `SKILL.md` has the minimum frontmatter every harness
expects (`name`, `description`, optional `model`, optional `tools`) and warns
on harness-specific features (`maxTurns`, inline comments in `tools`) that other
harnesses may ignore.

For the generated Google Antigravity target (`.agents/skills/` and
`.agents/subagents/`), run:

```bash
python3 scripts/build_antigravity.py --check
```

### Per-harness notes

| Harness | How to load antigravity-seo |
|---|---|
| **Google Antigravity** | **Primary target.** Ships root `plugin.json`, root `hooks.json`, `GEMINI.md`, `rules/AGENTS.md`, and generated `.agents/skills/` + `.agents/subagents/`. Install globally via `./install-antigravity.sh` (`~/.gemini/config/plugins/antigravity-seo/`). |
| **Gemini CLI** | Open this repository in Gemini CLI; it loads `GEMINI.md` and `AGENTS.md`. Skills activate via `activate_skill <name>` or by referencing `skills/<name>/SKILL.md`. |
| **Cursor** | Symlink or copy `skills/` and `agents/` into `.cursor/rules/`. Commands run as text prompts; the harness reads `SKILL.md` as context. |
| **Cursor Cloud Agents** | Push the repo; Cloud Agents read `AGENTS.md` automatically at session start. |
| **Grok Build** | Open this repository in Grok Build. It reads `AGENTS.md` and compatible plugins/skills without a separate layout. |
| **OpenAI Codex CLI** | Reads `AGENTS.md` from project root and `.codex-plugin/plugin.json`. |
| **Cline** | Loads `AGENTS.md` from project root. Skills appear as system messages; subagent delegation falls back to inline execution. |
| **Aider** | Reads `AGENTS.md` if present; otherwise falls back to `README.md`. Runs `seo-*` skills inline. |
| **Claude Code** | Retains canonical `CLAUDE.md`, `.claude-plugin/`, `hooks/hooks.json`, `skills/`, and `agents/` for backward compatibility. |

### Tool-name compatibility

Where canonical skills mention `Read`, `Write`, `Edit`, `Bash`, `Glob`, `Grep`, or
`WebFetch`, each harness maps to its equivalent:

| Canonical / Claude Code | Google Antigravity | Codex | Cline | Aider |
|---|---|---|---|---|
| Read | `view_file` | `read_file` | `read_file` | (inline) |
| Write | `write_to_file` | `write_file` | `write_file` | `/add` then edit |
| Edit | `replace_file_content` | `apply_diff` | `replace_in_file` | `/edit` |
| Bash | `run_command` | `bash` | `execute_command` | `/run` |
| Glob | `find_by_name` | `glob` | `search_files` | (inline) |
| Grep | `grep_search` | `grep` | `search_files` | `/grep` |
| WebFetch | `google:browse` / `google_search` | fetch / browse | (browser tool) | (n/a) |
| Task / Agent | `define_subagent` / `invoke_subagent` | inline | inline | inline |

## Overview

Antigravity SEO is a comprehensive SEO analysis plugin and skill suite with
30 sub-skills (23 core + 1 orchestrator + 1 framework integration + 5 extension
mirrors), 20 specialist subagent profiles, 71 Python execution scripts, native
Antigravity lifecycle hooks, and 8 optional extensions.

## Quick Reference

| Workflow / Command | What it does |
|---|---|
| `seo audit <url>` | Full website audit with parallel subagent delegation |
| `seo page <url>` | Deep single-page analysis |
| `seo technical <url>` | Technical SEO audit (9 categories) |
| `seo content <url>` | E-E-A-T and content quality analysis |
| `seo content-brief <topic>` | Generate a content brief for a topic |
| `seo publish <file> [repo]` | Pre-publish checks, then a Git branch and PR in your site repo |
| `seo schema <url>` | Schema.org detection, validation, generation |
| `seo sitemap <url>` | XML sitemap analysis or generation |
| `seo images <url>` | Image SEO: on-page audit, SERP analysis, file optimization |
| `seo geo <url>` | AI Overviews / Generative Engine Optimization |
| `seo agentic <url>` | Agentic commerce and AI browsing readiness (WebMCP, Lighthouse Agentic) |
| `seo plan <type>` | Strategic SEO planning |
| `seo cluster <keyword>` | SERP-based semantic clustering and content architecture |
| `seo sxo <url>` | Search Experience Optimization: page-type analysis, personas |
| `seo drift baseline <url>` | Capture SEO baseline for change monitoring |
| `seo drift compare <url>` | Compare current state to stored baseline |
| `seo drift history <url>` | Show drift history over time |
| `seo ecommerce <url>` | E-commerce SEO: product schema, marketplace intelligence |
| `seo programmatic [url]` | Programmatic SEO at scale |
| `seo competitor-pages [url]` | Competitor comparison pages |
| `seo flow [stage]` | FLOW framework prompts (Find, Leverage, Optimize, Win, Local) |
| `seo local <url>` | Local SEO analysis (GBP, citations, reviews) |
| `seo maps [cmd] [args]` | Maps intelligence (geo-grid, GBP audit, competitors) |
| `seo hreflang <url>` | Hreflang/i18n SEO audit, cultural profiles, content parity |
| `seo google [cmd] [url]` | Google SEO APIs (GSC, PageSpeed, CrUX, Indexing, GA4) |
| `seo backlinks <url>` | Backlink profile analysis |
| `seo dataforseo [cmd]` | Live SEO data via DataForSEO (extension) |
| `seo image-gen [use-case]` | AI image generation for SEO assets (extension) |
| `seo firecrawl [cmd] <url>` | Full-site crawling and site mapping (extension) |
| `seo bing [cmd] <url>` | Bing Webmaster data and IndexNow (extension) |
| `seo matomo [cmd] [args]` | Matomo Reporting API (extension) |
| `seo posthog [cmd]` | PostHog analytics via MCP (extension) |
| `seo unlighthouse <url>` | Multi-page Lighthouse audits (extension) |
| `seo shopify [crawl\|check] <url>` | Signed crawl of a Shopify store you administer (extension) |

## Running Scripts Directly

```bash
# Runtime setup and diagnostics
./scripts/antigravity-seo setup
./scripts/antigravity-seo doctor

# Page fetching with SSRF protection
./scripts/antigravity-seo run fetch_page.py https://example.com

# HTML parsing for SEO elements
./scripts/antigravity-seo run parse_html.py --url https://example.com

# PageSpeed Insights
./scripts/antigravity-seo run pagespeed_check.py https://example.com --json

# Drift baseline
./scripts/antigravity-seo run drift_baseline.py https://example.com
```

## Architecture

```text
plugin.json                # Native Google Antigravity plugin manifest
hooks.json                 # Native Antigravity lifecycle hooks (root)
GEMINI.md                  # Root instructions for Antigravity and Gemini CLI
AGENTS.md                  # Multi-platform agent instructions
rules/AGENTS.md            # Plugin-scoped rules loaded by Antigravity
.agents/                   # Generated native Antigravity workspace layer
  skills/                  # 30 skills rewritten for Antigravity tools/launcher
  subagents/               # 20 subagent profiles (model: inherit)
skills/                    # 30 canonical sub-skills
agents/                    # 20 canonical subagent definitions
hooks/                     # Antigravity adapters + legacy Claude hooks
scripts/                   # 71 Python scripts + antigravity-seo launchers
schema/                    # JSON-LD templates
data/                      # Google updates dataset
extensions/                # 8 optional extensions + Antigravity installer
```

## Key Principles

1. **Progressive Disclosure**: Read `SKILL.md` for routing, load references on demand.
2. **Industry Detection**: Auto-detect SaaS, e-commerce, local, publisher, agency.
3. **Security**: All scripts enforce SSRF protection via `scripts/url_safety.py`.
4. **Config location**: `~/.config/antigravity-seo/` (falls back to `~/.config/claude-seo/`), or `$ANTIGRAVITY_SEO_PROFILE_DIR`.

## Attribution

- **Antigravity SEO fork**: maintained by [@rstmcsoch](https://github.com/rstmcsoch).
- **Upstream project**: [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo), created by [@AgriciDaniel](https://github.com/AgriciDaniel) (MIT License).
- **Cross-platform port architecture inspiration**: [MADEVAL/opencode-seo](https://github.com/MADEVAL/opencode-seo).

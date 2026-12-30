# Antigravity SEO

Universal SEO analysis plugin and skill suite for **Google Antigravity** (App, IDE, `agy` CLI, and SDK) and **Gemini CLI**.

Derived from [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) (MIT License) with native Antigravity integration architecture inspired by [MADEVAL/opencode-seo](https://github.com/MADEVAL/opencode-seo).

## Runtime Launcher

Always run bundled Python scripts through the Antigravity SEO launcher (never call a bare `python` interpreter for audit scripts):

```bash
# Inside this repository
./scripts/antigravity-seo run <script.py> [args]

# Global Antigravity plugin install
"$HOME/.gemini/config/plugins/antigravity-seo/scripts/antigravity-seo" run <script.py> [args]

# Windows PowerShell
.\scripts\antigravity-seo.ps1 run <script.py> [args]
```

Setup and diagnostics:

```bash
./scripts/antigravity-seo setup          # create isolated .venv + Playwright Chromium
./scripts/antigravity-seo setup --skip-browser
./scripts/antigravity-seo doctor         # read-only runtime check
```

## Tool Mapping (Antigravity Native)

Canonical skills in `skills/` use portable references. The generated `.agents/` layer maps them to native Antigravity tools:

| Canonical / Claude Name | Google Antigravity Tool |
|---|---|
| `Read` | `view_file` |
| `Write` | `write_to_file` |
| `Edit` | `replace_file_content` |
| `Bash` | `run_command` |
| `Glob` | `find_by_name` |
| `Grep` | `grep_search` |
| `WebFetch` / `WebSearch` | `google:browse` / `google_search` |
| `Task` / `Agent` | `define_subagent` + `invoke_subagent` |

## Subagent Delegation Protocol

Antigravity SEO includes **20 specialist subagent profiles** in `.agents/subagents/` (generated from `agents/*.md` with Anthropic model pins removed so they inherit your active Antigravity session model: Gemini Neon, Helium, Carbon, Hydrogen, Argon, or Orchestrator).

When running a full site audit (`seo-audit`):

1. Run the initial crawl/fetch once and save raw artifacts under `{domain}-audit/raw/`.
2. Define/launch independent specialists in parallel with `invoke_subagent` (using `Model: "inherit"` unless the user requests another model tier) and `Workspace: "inherit"`.
3. Ask each specialist to write its findings under `{domain}-audit/findings/` and reuse cached `raw/` files instead of re-fetching.
4. Wait for notifications reactively (never poll in a loop) and merge all completed findings into the prioritized report.
5. In single-agent hosts (such as Gemini CLI or when subagent tools are unavailable), execute each specialist section inline in order.

## Configuration, Credentials, and Safety

- Preferred env vars: `ANTIGRAVITY_SEO_*` (with automatic fallback to legacy `CLAUDE_SEO_*`).
  - `ANTIGRAVITY_SEO_PYTHON`: override Python interpreter (3.11 to 3.14).
  - `ANTIGRAVITY_SEO_DATA_DIR`: override managed runtime directory.
  - `ANTIGRAVITY_SEO_PROFILE_DIR`: isolate credentials per client/project.
  - `ANTIGRAVITY_SEO_CONFIG_DIR`: override DataForSEO budget config/ledger directory.
  - `ANTIGRAVITY_SEO_GOOGLE_AUTH`: set to `adc` to use `gcloud` Application Default Credentials.
  - `ANTIGRAVITY_SEO_LOCAL_TARGETS`: opt-in allowlist for private/staging hosts in SSRF-guarded tools.
- Default config directory: `~/.config/antigravity-seo/` (falls back to `~/.config/claude-seo/` if present).
- Default cache directory: `~/.cache/antigravity-seo/` (falls back to `~/.cache/claude-seo/` if present).
- Root `hooks.json` registers Antigravity lifecycle hooks:
  - `PreToolUse` (`hooks/antigravity-pretool.py`): blocks direct LLM reads/edits of credential stores, enforces PostHog read-only queries, and enforces DataForSEO budget limits.
  - `PostToolUse` (`hooks/antigravity-posttool.py`): validates JSON-LD Schema.org blocks after editing HTML/template/JSON-LD files.
- Never inspect, print, or commit API keys, OAuth tokens, `.shopify-env`, or files under `~/.config/antigravity-seo/`.
- All fetchers enforce SSRF protection via `scripts/url_safety.py`.

## Refreshing the Generated `.agents/` Target

Whenever you edit canonical files under `skills/` or `agents/`:

```bash
python3 scripts/build_antigravity.py           # regenerate .agents/
python3 scripts/build_antigravity.py --check   # verify zero drift
python3 scripts/build_antigravity.py --dist    # build dist/antigravity-seo/ plugin bundle
```

## Key SEO Rules

- **INP** replaced FID on March 12, 2024; never cite FID as a live Core Web Vitals metric.
- Follow Google's current documentation and September 2025 Quality Rater Guidelines.
- Never fabricate metrics, scores, rankings, or crawl results; mark unavailable data explicitly.
- Keep prose free of em dashes (`test_no_em_dash.py` enforces this house style).

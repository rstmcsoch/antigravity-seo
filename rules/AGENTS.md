# Antigravity SEO Plugin Rules

This plugin provides 30 SEO skills, 20 specialist subagent profiles, 71 Python scripts, native Antigravity lifecycle hooks, and 8 optional extensions for Google Antigravity.

## Running Bundled Scripts

Run every bundled Python script through the Antigravity SEO launcher, never bare `python`:

- Workspace checkout: `./scripts/antigravity-seo run <script.py> [args]`
- Installed plugin: `"$HOME/.gemini/config/plugins/antigravity-seo/scripts/antigravity-seo" run <script.py> [args]`
- Windows PowerShell: `.\scripts\antigravity-seo.ps1 run <script.py> [args]`

Run `./scripts/antigravity-seo setup` (or `setup --skip-browser`) once if the virtual environment is missing, and `./scripts/antigravity-seo doctor` for read-only diagnostics.

## Native Antigravity Tool Mapping

- `Read` -> `view_file`
- `Write` -> `write_to_file`
- `Edit` -> `replace_file_content`
- `Bash` -> `run_command`
- `Glob` -> `find_by_name`
- `Grep` -> `grep_search`
- `WebFetch` / `WebSearch` -> `google:browse` / `google_search`
- `Task` / `Agent` -> `define_subagent` + `invoke_subagent`

## Subagent Audits

- Inherit the active session model (`Model: "inherit"`) for specialist subagents (Gemini Neon, Helium, Carbon, Hydrogen, Argon, or Orchestrator). Do not hardcode Anthropic model names.
- Reuse `{domain}-audit/raw/` artifacts across specialists instead of re-fetching.
- Write specialist outputs to `{domain}-audit/findings/`.
- Fall back to inline execution if subagent delegation is unavailable.

## Security and House Rules

- Credentials live in `~/.config/antigravity-seo/` (legacy fallback: `~/.config/claude-seo/`) or `$ANTIGRAVITY_SEO_PROFILE_DIR`. Never read, print, or edit credential files directly.
- DataForSEO calls are budget-checked by the `PreToolUse` hook (`hooks/antigravity-pretool.py`); PostHog MCP exec tools are restricted to read-only queries.
- Post-edit JSON-LD checks run via `PostToolUse` (`hooks/antigravity-posttool.py`).
- All network fetches must go through SSRF-safe scripts backed by `scripts/url_safety.py`.
- Use INP (not FID) for Core Web Vitals interactivity.
- Never fabricate metrics, rankings, or test results; clearly label lab vs. field data.

# Contributing to Antigravity SEO

Thanks for your interest in contributing! Here is how to get involved.

## Reporting Bugs

Open a [GitHub Issue](https://github.com/rstmcsoch/antigravity-seo/issues) with:

- Your OS, Antigravity surface (App / IDE / `agy` CLI / Gemini CLI), and Python version
- The full error output (copy from terminal)
- The command or step that failed
- The URL you were analyzing (if applicable)

## Suggesting Features

Use [GitHub Discussions](https://github.com/rstmcsoch/antigravity-seo/discussions) for feature ideas and questions.

## Pull Requests

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/my-feature`)
3. Make your changes
4. If you edited files under `skills/` or `agents/`, regenerate `.agents/`:
   ```bash
   python3 scripts/build_antigravity.py
   ```
5. Run checks before submitting:
   ```bash
   python3 scripts/build_antigravity.py --check
   python3 scripts/portability_check.py
   pytest tests/test_antigravity_port.py tests/test_portability.py tests/test_no_em_dash.py -q
   ```
6. Submit a PR with a clear description of what changed and why.

### Development Setup

#### Option A: Local setup

```bash
git clone https://github.com/rstmcsoch/antigravity-seo.git
cd antigravity-seo
./scripts/antigravity-seo setup
```

#### Option B: Global Antigravity plugin install

```bash
./install-antigravity.sh
```

#### Option C: GitHub Codespaces / VS Code Dev Containers

A `.devcontainer/devcontainer.json` is included so you can develop with Python 3.12, `requirements.txt`, and Playwright Chromium preinstalled.

### Guidelines

- Python scripts should output structured JSON when `--json` is passed.
- Shell scripts should use `set -euo pipefail` and quote variables.
- Keep `SKILL.md` files under 500 lines and reference files focused.
- Follow kebab-case naming for directories and files.
- Keep `GEMINI.md` and `rules/AGENTS.md` under Antigravity's 24 KB rule limit.
- Avoid em dashes (U+2014) in code, docs, and tests (`tests/test_no_em_dash.py` enforces this).
- All URL-fetching scripts must route through `scripts/url_safety.py` (`validate_url()`, `safe_requests_session()`); never fetch user-supplied URLs directly.
- Never commit API keys, OAuth tokens, or credential files.

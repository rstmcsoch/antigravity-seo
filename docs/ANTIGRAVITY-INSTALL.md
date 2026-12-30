# Installing Antigravity SEO

Antigravity SEO supports three ways to run with **Google Antigravity** (App, IDE, `agy` CLI, SDK) and **Gemini CLI**:

1. **Global Antigravity Plugin** (recommended for all projects)
2. **Workspace Install** (`.agents/` inside a specific repository)
3. **Direct Repository Checkout** (open this repo directly in Antigravity or Gemini CLI)

## Requirements

- Google Antigravity (App, IDE, `agy` CLI, or SDK) or Gemini CLI
- Python **3.11 to 3.14**
- Git
- Node.js **22+** (only needed for MCP extensions or Unlighthouse)

## 1. Global Plugin Install

### macOS and Linux

```bash
git clone https://github.com/rstmcsoch/antigravity-seo.git
cd antigravity-seo
./install-antigravity.sh
```

Options:

```bash
./install-antigravity.sh --skip-browser   # skip Playwright Chromium download
./install-antigravity.sh --no-setup       # copy files only, run setup later
./install-antigravity.sh --dry-run        # preview install without writing
./install-antigravity.sh --uninstall      # remove global plugin install
```

### Windows (PowerShell)

```powershell
git clone https://github.com/rstmcsoch/antigravity-seo.git
cd antigravity-seo
.\install-antigravity.ps1
```

### Custom Config Directory

By default, the installer places the plugin at:

- `~/.gemini/config/plugins/antigravity-seo/`

Override the parent config directory with `ANTIGRAVITY_CONFIG_DIR`:

```bash
ANTIGRAVITY_CONFIG_DIR=/custom/antigravity/config ./install-antigravity.sh
```

## 2. Workspace Install

Install the generated `.agents/skills/` (30 skills) and `.agents/subagents/` (20 specialist profiles) into any repository:

```bash
./install-antigravity.sh --workspace /path/to/your/project
```

Windows PowerShell:

```powershell
.\install-antigravity.ps1 --workspace C:\path\to\your\project
```

## 3. Direct Repository Checkout

Clone and open the repository root directly in Google Antigravity or Gemini CLI. The root contains:

- `.antigravity-plugin/plugin.json` and root `plugin.json`: native Antigravity plugin manifests (plus `.antigravity-plugin/marketplace.json`)
- `hooks.json`: native Antigravity lifecycle hooks (`PreToolUse` and `PostToolUse`)
- `GEMINI.md`: root instructions for Antigravity and Gemini CLI
- `AGENTS.md`: multi-platform instructions
- `rules/AGENTS.md`: plugin-scoped rules
- `.agents/skills/` and `.agents/subagents/`: generated Antigravity-native layer

## Verify Installation

```bash
# Inside a checkout
./scripts/antigravity-seo doctor

# Global plugin install
"$HOME/.gemini/config/plugins/antigravity-seo/scripts/antigravity-seo" doctor

# Check generated .agents/ matches canonical sources
python3 scripts/build_antigravity.py --check
```

## Credentials and Legacy Migration

Antigravity SEO reads configuration and credentials from:

- `$ANTIGRAVITY_SEO_PROFILE_DIR` (if set)
- `~/.config/antigravity-seo/` (default)
- `~/.config/claude-seo/` (automatic read fallback if the new directory does not exist)

Cache directories default to `~/.cache/antigravity-seo/` (falling back to existing `~/.cache/claude-seo/`).

If `python3` on your system is outside 3.11 to 3.14, set:

```bash
export ANTIGRAVITY_SEO_PYTHON=/path/to/python3.12
```

## Uninstall

```bash
./install-antigravity.sh --uninstall
```

Credentials (`~/.config/antigravity-seo/`) and caches (`~/.cache/antigravity-seo/`) are kept intact so reinstalling does not lose your configuration.

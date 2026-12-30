# Installation Guide

See [ANTIGRAVITY-INSTALL.md](ANTIGRAVITY-INSTALL.md) for the full Google Antigravity and Gemini CLI setup guide, and [ANTIGRAVITY-MCP.md](ANTIGRAVITY-MCP.md) for optional MCP/API extensions.

## Prerequisites

- **Python 3.11 to 3.14** with pip. Python 3.10 reached end of life in October 2026, and 3.15 waits on the Google Ads client library
- **Git** for cloning the repository
- **Google Antigravity** (App, IDE, `agy` CLI, or SDK) or **Gemini CLI**
- **Node.js 22+** only if you install MCP extensions or Unlighthouse

## Quick Install

### macOS / Linux

```bash
git clone https://github.com/rstmcsoch/antigravity-seo.git
cd antigravity-seo
./install-antigravity.sh
```

### Windows PowerShell

```powershell
git clone https://github.com/rstmcsoch/antigravity-seo.git
cd antigravity-seo
.\install-antigravity.ps1
```

### Workspace-only Install

```bash
./install-antigravity.sh --workspace /path/to/your/project
```

### Runtime Setup and Diagnostics

```bash
./scripts/antigravity-seo setup          # isolated .venv + Playwright Chromium
./scripts/antigravity-seo setup --skip-browser
./scripts/antigravity-seo doctor         # read-only runtime check
```

## For Claude Code or OpenCode

This repository is dedicated solely to **Google Antigravity** and **Gemini CLI**. For other platforms, use:

- Claude Code: [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo)
- OpenCode V2: [MADEVAL/opencode-seo](https://github.com/MADEVAL/opencode-seo)

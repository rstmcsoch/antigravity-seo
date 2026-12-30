<#
.SYNOPSIS
Install Antigravity SEO for Google Antigravity on Windows.

.DESCRIPTION
Forwards all arguments to scripts\install_antigravity_package.py.

.EXAMPLE
.\install-antigravity.ps1
.\install-antigravity.ps1 --skip-browser
.\install-antigravity.ps1 --no-setup
.\install-antigravity.ps1 --workspace C:\path\to\repo
.\install-antigravity.ps1 --uninstall
#>

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$Installer = Join-Path $ScriptDir "scripts\install_antigravity_package.py"

if (-not (Test-Path -LiteralPath $Installer -PathType Leaf)) {
    Write-Error "Antigravity SEO installer script is missing: $Installer"
    exit 2
}

$Py = $env:ANTIGRAVITY_SEO_PYTHON
if (-not $Py) {
    if (Get-Command py -ErrorAction SilentlyContinue) {
        & py -3 $Installer @args
        exit $LASTEXITCODE
    }
    if (Get-Command python3 -ErrorAction SilentlyContinue) {
        $Py = "python3"
    } elseif (Get-Command python -ErrorAction SilentlyContinue) {
        $Py = "python"
    } else {
        Write-Error "Python 3.11 to 3.14 is required to run install-antigravity.ps1."
        exit 2
    }
}

& $Py $Installer @args
exit $LASTEXITCODE

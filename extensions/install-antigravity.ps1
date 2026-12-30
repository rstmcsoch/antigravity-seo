<#
.SYNOPSIS
Install, list, or uninstall optional Antigravity SEO extensions on Windows.
#>

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$Installer = Join-Path $ScriptDir "..\scripts\install_antigravity_extension.py"

if (-not (Test-Path -LiteralPath $Installer -PathType Leaf)) {
    Write-Error "Extension installer script is missing: $Installer"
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
        Write-Error "Python 3.11 to 3.14 is required."
        exit 2
    }
}

& $Py $Installer @args
exit $LASTEXITCODE

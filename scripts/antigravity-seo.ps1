<#
.SYNOPSIS
Stable Windows PowerShell entry point for Antigravity SEO bundled Python tools.

.DESCRIPTION
Forwards all arguments to scripts\runtime.py using ANTIGRAVITY_SEO_PYTHON
(with fallback to CLAUDE_SEO_PYTHON) or the first supported Python 3.11-3.14
interpreter found on PATH.
#>

$ErrorActionPreference = "Stop"
$LauncherDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$Runtime = Join-Path $LauncherDir "runtime.py"

if (-not (Test-Path -LiteralPath $Runtime -PathType Leaf)) {
    Write-Error "Antigravity SEO runtime is missing. Reinstall Antigravity SEO."
    exit 2
}

$MinMinor = 11
$MaxMinor = 14
$RangeText = "3.$MinMinor to 3.$MaxMinor"

function Get-PyMinor {
    param([string[]]$Cmd)
    try {
        $exe = $Cmd[0]
        $prefix = @()
        if ($Cmd.Count -gt 1) { $prefix = $Cmd[1..($Cmd.Count - 1)] }
        $out = & $exe @prefix -c "import sys; print('%d.%d' % sys.version_info[:2])" 2>$null
        if ($LASTEXITCODE -ne 0 -or -not $out) { return $null }
        return ($out | Select-Object -First 1).ToString().Trim()
    } catch {
        return $null
    }
}

function Test-InRange {
    param([string]$Ver)
    if (-not $Ver) { return $false }
    if ($Ver -match '^3\.(\d+)$') {
        $m = [int]$Matches[1]
        return ($m -ge $MinMinor -and $m -le $MaxMinor)
    }
    return $false
}

$Override = $env:ANTIGRAVITY_SEO_PYTHON
$OverrideName = "ANTIGRAVITY_SEO_PYTHON"
if (-not $Override -and $env:CLAUDE_SEO_PYTHON) {
    $Override = $env:CLAUDE_SEO_PYTHON
    $OverrideName = "CLAUDE_SEO_PYTHON"
}

if ($Override) {
    $found = Get-PyMinor @($Override)
    if (Test-InRange $found) {
        & $Override $Runtime @args
        exit $LASTEXITCODE
    }
    Write-Error "$OverrideName must be Python $RangeText. Found $(if ($found) { $found } else { 'no usable Python' }) at $Override."
    exit 2
}

$Candidates = @(
    @("py", "-3"),
    @("python3"),
    @("python")
)
for ($minor = $MaxMinor; $minor -ge $MinMinor; $minor--) {
    $Candidates += ,(@("py", "-3.$minor"))
    $Candidates += ,(@("python3.$minor"))
}

$Seen = @()
foreach ($cmd in $Candidates) {
    if (-not (Get-Command $cmd[0] -ErrorAction SilentlyContinue)) { continue }
    $ver = Get-PyMinor $cmd
    if (Test-InRange $ver) {
        $exe = $cmd[0]
        $prefix = @()
        if ($cmd.Count -gt 1) { $prefix = $cmd[1..($cmd.Count - 1)] }
        & $exe @prefix $Runtime @args
        exit $LASTEXITCODE
    }
    if ($ver) { $Seen += "$ver ($($cmd -join ' '))" }
}

$SeenText = if ($Seen.Count -gt 0) { $Seen -join ", " } else { "no Python" }
Write-Error "Antigravity SEO needs Python $RangeText. Found: $SeenText. Install Python 3.$MaxMinor from python.org or set ANTIGRAVITY_SEO_PYTHON."
exit 2

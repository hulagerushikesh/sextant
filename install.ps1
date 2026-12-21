# sextant installer for Windows (PowerShell).
#
#   powershell -ExecutionPolicy ByPass -c "irm https://github.com/hulagerushikesh/sextant/releases/latest/download/install.ps1 | iex"
#
# 1. Installs uv (astral.sh), which brings its own Python, if it is missing.
# 2. Installs sextant as a command of its own, with Python 3.12.
# 3. Runs `sextant-kb --install`: asks which folder to search, downloads the
#    search models, and adds sextant to every AI tool it finds (Claude Code,
#    Claude Desktop, Codex, VS Code, Cursor).
#
# Run as a file, it passes its options on: .\install.ps1 --folder C:\Notes --yes
$ErrorActionPreference = "Stop"

$package = if ($env:SEXTANT_PACKAGE) { $env:SEXTANT_PACKAGE } else { "sextant-kb>=0.14.0" }

if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    $localUv = Join-Path $env:USERPROFILE ".local\bin\uv.exe"
    if (-not (Test-Path $localUv)) {
        Write-Host "Installing uv, which installs sextant and the Python it needs..."
        powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
    }
    $env:Path = (Join-Path $env:USERPROFILE ".local\bin") + ";" + $env:Path
}

Write-Host "Installing sextant..."
# tokenizers 1.0 (2026-12-15) removed calls that search makes; 0.14.0 on PyPI
# does not cap it, and a fresh install of it fails at the first search.
uv tool install --upgrade --python 3.12 --with "tokenizers<1" $package
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

$bin = (uv tool dir --bin).Trim()
$sextant = Join-Path $bin "sextant-kb.exe"
if (-not (Test-Path $sextant)) {
    Write-Host "sextant was installed but $sextant is missing. Please report this:"
    Write-Host "https://github.com/hulagerushikesh/sextant/issues"
    exit 1
}

& $sextant --install @args
exit $LASTEXITCODE

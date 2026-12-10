$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
$Source = Join-Path $RepoRoot ".agents\skills"
$Target = Join-Path $RepoRoot ".claude\skills"

if (-not (Test-Path $Source)) {
    throw "Source skills folder not found: $Source"
}

if (Test-Path $Target) {
    Remove-Item $Target -Recurse -Force
}
New-Item -ItemType Directory -Path $Target -Force | Out-Null
Copy-Item (Join-Path $Source "*") -Destination $Target -Recurse -Force
Write-Host "[OK] Synced .agents/skills -> .claude/skills"

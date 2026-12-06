<#
.SYNOPSIS  Add networkingMode=mirrored to %USERPROFILE%\.wslconfig (safe to re-run).
#>
param([string]$Path = (Join-Path $env:USERPROFILE '.wslconfig'))
$lines = @()
if (Test-Path $Path) { $lines = @(Get-Content $Path) }
if ($lines -match '^\s*networkingMode\s*=\s*mirrored') {
    Write-Host 'Already set to mirrored; no change needed.'; return
}
if ($lines -match '^\s*\[wsl2\]') {
    $out = foreach ($l in $lines) { $l; if ($l -match '^\s*\[wsl2\]') { 'networkingMode=mirrored' } }
} else {
    $out = $lines + '[wsl2]' + 'networkingMode=mirrored'
}
$out | Set-Content -Encoding ASCII $Path
Write-Host "Wrote $Path . Run 'wsl --shutdown' and reopen WSL for it to take effect."

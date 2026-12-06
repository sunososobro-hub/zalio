<#
.SYNOPSIS  在 %USERPROFILE%\.wslconfig 加入 networkingMode=mirrored（可重複執行）。
#>
param([string]$Path = (Join-Path $env:USERPROFILE '.wslconfig'))
$lines = @()
if (Test-Path $Path) { $lines = @(Get-Content $Path) }
if ($lines -match '^\s*networkingMode\s*=\s*mirrored') {
    Write-Host '已設定 mirrored，無需變更。'; return
}
if ($lines -match '^\s*\[wsl2\]') {
    $out = foreach ($l in $lines) { $l; if ($l -match '^\s*\[wsl2\]') { 'networkingMode=mirrored' } }
} else {
    $out = $lines + '[wsl2]' + 'networkingMode=mirrored'
}
$out | Set-Content -Encoding ASCII $Path
Write-Host "已寫入 $Path 。請執行 'wsl --shutdown' 後重新開啟 WSL 才會生效。"

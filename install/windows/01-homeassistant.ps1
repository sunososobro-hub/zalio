<#
.SYNOPSIS  以 Docker Desktop 啟動 Home Assistant（port 8123）。
.NOTES     防火牆規則需要「系統管理員」身分執行。
#>
param(
    [string]$ConfigDir = 'C:\ha-config',
    [string]$Name = 'homeassistant',
    [string]$TimeZone = 'Asia/Taipei'
)
New-Item -ItemType Directory -Force $ConfigDir | Out-Null
docker rm -f $Name 2>$null | Out-Null
docker run -d --name $Name --restart unless-stopped `
    -e TZ=$TimeZone `
    -v "${ConfigDir}:/config" `
    -p 8123:8123 `
    ghcr.io/home-assistant/home-assistant:stable
if (-not (Get-NetFirewallRule -DisplayName 'Zalio HomeAssistant 8123' -ErrorAction SilentlyContinue)) {
    New-NetFirewallRule -DisplayName 'Zalio HomeAssistant 8123' -Direction Inbound -Protocol TCP `
        -LocalPort 8123 -Action Allow -Profile Private | Out-Null
}
Write-Host "完成。開啟 http://localhost:8123 。切勿對外 port-forward 8123。"

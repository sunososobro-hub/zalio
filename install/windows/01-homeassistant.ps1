<#
.SYNOPSIS  Start Home Assistant with Docker Desktop (port 8123).
.NOTES     Firewall rules require running as Administrator.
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
Write-Host "Done. Open http://localhost:8123 . Never port-forward 8123 to the internet."

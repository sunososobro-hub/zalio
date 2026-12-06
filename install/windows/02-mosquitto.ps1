<#
.SYNOPSIS  Start Mosquitto with Docker (1883; optional websockets 9001 bound to 127.0.0.1 only, for the monitor page).
.NOTES     Firewall rules require running as Administrator.
#>
param(
    [string]$BaseDir = 'C:\mosquitto',
    [string]$Name = 'mosquitto'
)
$conf = Join-Path $BaseDir 'config'
New-Item -ItemType Directory -Force $conf, (Join-Path $BaseDir 'data') | Out-Null
@"
listener 1883
allow_anonymous true
persistence true
persistence_location /mosquitto/data/

listener 9001
protocol websockets
"@ | Set-Content -Encoding ASCII (Join-Path $conf 'mosquitto.conf')

docker rm -f $Name 2>$null | Out-Null
docker run -d --name $Name --restart unless-stopped `
    -p 1883:1883 `
    -p 127.0.0.1:9001:9001 `
    -v "${conf}:/mosquitto/config" `
    -v "$(Join-Path $BaseDir 'data'):/mosquitto/data" `
    eclipse-mosquitto:2
if (-not (Get-NetFirewallRule -DisplayName 'Zalio MQTT 1883' -ErrorAction SilentlyContinue)) {
    New-NetFirewallRule -DisplayName 'Zalio MQTT 1883' -Direction Inbound -Protocol TCP `
        -LocalPort 1883 -Action Allow -Profile Private | Out-Null
}
Write-Host "Done. allow_anonymous is only suitable for a home LAN; never expose 1883 to the internet."

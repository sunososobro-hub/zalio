<#
.SYNOPSIS  以 Docker 啟動 Mosquitto（1883；可選 websockets 9001 僅綁 127.0.0.1 給監視頁）。
.NOTES     防火牆規則需要「系統管理員」身分執行。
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
Write-Host "完成。allow_anonymous 只適合家用區網；切勿對外開放 1883。"

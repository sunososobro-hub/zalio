[繁體中文](README.zh-TW.md)

# ESP32 (ESPresense)

## Flashing

1. Open https://espresense.com/firmware in Chrome, connect the ESP32 over USB, and follow the instructions on the page.
2. Open the ESP32 settings page (first time via its WiFi hotspot, afterwards at `http://<ESP32_IP>`).

## Settings

| Item | Value |
|---|---|
| Room name | Room name (lowercase, underscores, e.g. `bedroom`) |
| MQTT server | `<PC_IP>` |
| Max distance | 4 m |
| Report early if moved | 0.1 m |
| Skip reporting if age less than | 200 ms |
| RSSI smoothing window | 500 ms |

The default 15-second smoothing window makes entering a room about 10 seconds slower, so be sure to change it to 500 ms.

## Find your iBeacon ID

After enabling BLE Transmitter in the phone app, run this on the PC:

```powershell
docker exec mosquitto mosquitto_sub -t 'espresense/devices/#' -v
```

Look for a topic in the form `iBeacon:<uuid>-<major>-<minor>`; this is your `<YOUR_IBEACON_ID>`.

## Adjust the max distance

```powershell
docker exec mosquitto mosquitto_pub -t espresense/rooms/<room>/max_distance/set -m 4
```

## Phone side

HA Companion app → Settings → Companion app → BLE Transmitter: enable it, type iBeacon, Transmit power High, Advertise mode Low Latency.

[English](README.md)

# ESP32（ESPresense）

## 燒錄

1. 用 Chrome 開啟 https://espresense.com/firmware ，以 USB 接上 ESP32，依頁面指示燒錄。
2. 連上 ESP32 的設定頁（首次為其 WiFi 熱點，之後為 `http://<ESP32_IP>`）。

## 設定值

| 項目 | 值 |
|---|---|
| Room name | 房間名（小寫、底線，如 `bedroom`） |
| MQTT server | `<PC_IP>` |
| Max distance | 4 m |
| Report early if moved | 0.1 m |
| Skip reporting if age less than | 200 ms |
| RSSI smoothing window | 500 ms |

預設的 15 秒平滑視窗會讓進房間慢約 10 秒，務必改成 500 ms。

## 找出你的 iBeacon ID

手機 App 開啟 BLE Transmitter 後，在 PC 上執行：

```powershell
docker exec mosquitto mosquitto_sub -t 'espresense/devices/#' -v
```

找 `iBeacon:<uuid>-<major>-<minor>` 這種格式的 topic，這就是 `<YOUR_IBEACON_ID>`。

## 調整最大距離

```powershell
docker exec mosquitto mosquitto_pub -t espresense/rooms/<room>/max_distance/set -m 4
```

## 手機端

HA Companion app → 設定 → Companion app → BLE Transmitter：開啟、類型 iBeacon、Transmit power 設 High、Advertise mode 設 Low Latency。

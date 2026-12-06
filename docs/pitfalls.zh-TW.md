[English](pitfalls.md)

# 踩雷紀錄

1. **Matter 配對逾時**：Docker Desktop 的 VM 擋 mDNS，容器內找不到 Matter 裝置。解法：matter-server 改跑在 WSL Ubuntu 的 docker.io，使用 `--network=host`，並在 `.wslconfig` 設 `networkingMode=mirrored`。
2. **HA「新增共用裝置」只吃 8 位數 PIN**：裝置上印的是 11 位數手動配對碼，用 `install/windows/pin-from-pairing-code.ps1` 轉換。
3. **mqtt_room 延遲 10-40 秒**：`mqtt_room` 約每 30 秒輪詢一次。改用 mqtt `binary_sensor`（`value_template: "ON"`、`off_delay`），有訊息即時變 ON。
4. **Android BLE 發射預設功率最低**：在房間內會讀到 14-23 公尺。把 Transmit power 設 High、Advertise mode 設 Low Latency。
5. **ESPresense RSSI 平滑 15 秒**：進房間要約 10 秒才反應。把 RSSI smoothing window 調成 500 ms。
6. **門口位置分不出門內外**：單一節點無法判斷在門內還是門外。把 ESP32 放在房間離門最遠的一側，並用 max distance 限制範圍。
7. **off_delay 1 秒會閃爍**：燈在 3 秒內亮、滅、亮。off_delay 請設 5 秒以上。

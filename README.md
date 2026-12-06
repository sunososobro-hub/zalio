# Zalio

**English summary:** Zalio is a fully local kit that turns on a light about 1-2 seconds after you walk into a room carrying your phone, and turns it off after you leave. An Android phone broadcasts an iBeacon (Home Assistant Companion app), an ESP32 running ESPresense reports it over MQTT (Mosquitto), Home Assistant switches your existing Matter wall switch through python-matter-server. Everything runs on one Windows PC; no cloud. Docs are in Traditional Chinese. Licensed under Apache-2.0.

---

## 這是什麼

帶著手機走進房間，燈約 1-2 秒內亮；離開後自動關。全程在區網內運作，不需要雲端，使用你現有的 Matter 智慧開關。「Zalio」是自創品牌名，沒有特別含意。

## 架構

```
 Android 手機                    房間內 ESP32                 Windows PC
 HA Companion App   BLE         ESPresense        MQTT       ┌─────────────────────────────┐
 "BLE Transmitter" ───────────▶ (房間名、4m)  ───────────▶   │ Mosquitto (Docker) :1883     │
 iBeacon, High,                                              │   └─ ws :9001 (僅 127.0.0.1) │
 Low Latency                                                 │ Home Assistant (Docker) :8123│
                                                             │   └─ mqtt binary_sensor      │
                                                             │ WSL Ubuntu + docker.io       │
                                                             │   python-matter-server :5580 │
                                                             └──────────────┬──────────────┘
                                                                  Matter    │ ws://<PC_IP>:5580/ws
                                                                            ▼
                                                      Matter 閘道（任何品牌） ─▶ 牆壁開關 ─▶ 燈
```

為什麼 matter-server 放在 WSL：Docker Desktop 的 VM 會擋掉 mDNS，Matter 配對會逾時。WSL 使用 `networkingMode=mirrored` 加 `--network=host` 即可解決。

## 實測時間

| 動作 | 時間 | 備註 |
|---|---|---|
| 進房間 → 燈亮 | 約 1-2 秒 | demo 實測 |
| 離開 → 燈滅 | 約 5-8 秒 | 估計值（off_delay 5 秒 + 偵測與開關延遲） |

## 硬體清單

- 一顆 ESP32 開發板（約 NT$150）
- Android 手機（安裝 Home Assistant Companion app）
- 一台常開的 Windows PC（Docker Desktop、WSL2）
- 既有的 Matter 智慧開關與 Matter 閘道

## 快速開始

1. 以系統管理員開 PowerShell 5.1，依序執行 `install/windows/01-homeassistant.ps1`、`02-mosquitto.ps1`、`03-wsl-mirrored.ps1`（之後 `wsl --shutdown`）。
2. 進入 WSL Ubuntu，執行 `install/windows/04-matter-server.sh`；並參考 `keep-wsl-awake.md`。
3. 在 HA 加入 Matter 整合，網址 `ws://<PC_IP>:5580/ws`。若配對碼是 11 位數，用 `pin-from-pairing-code.ps1` 轉成 8 位數 PIN。
4. 依 `esp32/README.md` 燒錄 ESP32 並設定；手機 App 開啟 BLE Transmitter（iBeacon、功率 High、Low Latency）。
5. 把 `homeassistant/*.example.yaml` 合併進你的 HA 設定，替換 `<YOUR_IBEACON_ID>`、`<room>`、`<YOUR_SWITCH_ENTITY>`，重新載入。
6. 用 `monitor/ble.html` 即時檢查距離與訊號（需 Mosquitto 的 9001）。

踩雷請先看 `docs/pitfalls.md`。

## 限制

- 偵測的是「手機」，不是「人」；手機放著不動，燈就一直亮。
- PC 必須保持開機（HA、MQTT、matter-server 都在上面）。
- 單一節點分不出門內或門外，請把 ESP32 放在房間離門最遠的一側。
- 手機電量與藍牙省電設定可能影響廣播。

## 安全注意

- 所有 port（8123、5580、1883）僅限區網，**絕對不要** port-forward 8123/5580/1883。
- 需要遠端存取請用 Tailscale 之類的 VPN。
- Mosquitto 範例是 `allow_anonymous true`，僅適合可信任的家用網路；防火牆規則限定 Private 設定檔。
- WebSocket 9001 只綁 127.0.0.1。

## 授權

Apache-2.0，見 `LICENSE` 與 `NOTICE`。

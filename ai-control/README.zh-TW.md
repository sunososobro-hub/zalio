[English](README.md)

# 用 AI 助理控制家電（選用）

跟 Claude 或 Muse 說「客廳冷氣開 26 度」「電視搜尋貓咪影片」「哪些燈開著」，它就照做。
這部分需要網際網路和你自己的 AI 助理帳號，指令和家電狀態會經過該 AI 服務，不屬於 Zalio 本體的「不需要雲端」。

## 架構

```
你 → AI 助理 ──帶暗號──▶ 公開網址（Tailscale Funnel, HTTPS）
                              │
        ┌─────────────────────▼──────── 你家電腦 ──┐
        │ proxy.py（對暗號、只放行白名單工具）       │
        │        │ 帶 HA 權杖                       │
        │ Home Assistant（MCP Server 整合、腳本）    │
        └────────┬─────────────────────────────────┘
                 ▼
            燈、電視、冷氣
```

## 需要什麼

- 常開的電腦，跑 Home Assistant。
- Home Assistant 認得的家電：Matter 開關、Android TV、日立雲端模組冷氣等。
- Python 3、Tailscale 帳號。
- 支援遠端 MCP 的 AI 助理。

## 步驟

### 1. 家電接進 Home Assistant

- **燈**：Matter 開關照主 [README](../README.zh-TW.md) 的 Matter Server 步驟。
- **Android TV**：內建的 Android TV Remote 整合。先在路由器把電視 IP 固定。
- **台灣日立冷氣**：第三方整合 `qqaatw/JciHitachiHA`（非官方），用 HACS 裝，或把 `custom_components/jcihitachi_tw` 複製到 HA 設定資料夾後重啟。它是個人維護的程式，拿得到你的日立帳密，安裝和更新前自己看過。

### 2. 開啟 MCP Server

設定 → 裝置與服務 → 新增整合 → Model Context Protocol Server。裝好後按「設定」，關掉「全部 LLM API」，**只選 Assist**（畫面可能寫 Device control）。
再到「語音助理 → 公開」，只勾要給 AI 控制的裝置。公開清單就是 AI 的權限：門鎖、車庫門、保全不要勾。

### 3. 寫腳本補功能

內建工具不一定做得到搜尋影片這類事。把 [`scripts.example.yaml`](scripts.example.yaml) 併進 `scripts.yaml`、換成你的 entity id、公開給 Assist。腳本要有 `description` 和 `fields`，AI 才知道怎麼用。

### 4. 架中間層

在 HA 個人檔案 → 安全性建一個長期存取權杖。[`proxy.py`](proxy.py) 旁邊放兩個檔：

- `ha_token.txt`：HA 權杖。管理員帳號的權杖等於整個家的管理權，不要給任何人、不要貼進聊天、不要放進 git。
- `client_key.txt`：自己產的暗號，給 AI 助理用。

`proxy.py` 裡的 `TOOLS` 改成你要放行的工具名稱（名稱可能隨 HA 版本不同）。

```powershell
python -c "import secrets; print(secrets.token_urlsafe(32), end='')" | Out-File -Encoding ascii client_key.txt
pythonw proxy.py
```

中間層只聽 `127.0.0.1`，不要改成 `0.0.0.0`。

### 5. 開公開網址

```powershell
tailscale funnel --bg 8787
tailscale funnel status
tailscale funnel --https=443 off   # 關閉
```

第一次會要你到後台啟用 Funnel。電腦的網址名稱會寫進公開憑證紀錄，之後刪不掉。

### 6. 接 AI 助理

- **Claude**：新增自訂連接器，網址 `https://<電腦名>.<網域>.ts.net/mcp`。登入方式選 **API key**（不是 OAuth），用 `Authorization: Bearer`。
- **Muse**：在聊天裡請它新增自訂 MCP 連接器、給網址；暗號只貼在它跳出的安全頁面。

## 安全

- 拿到暗號的人能看你家狀態、控制所有公開的裝置。看燈就猜得出有沒有人在家。
- 公開網址一定會被機器人掃。這支中間層是簡單版，沒有限流；Python 內建網頁伺服器本來就不建議直接對外。
- HA 的 MCP 可能同時給出管理工具，所以一定要保留白名單。
- 路由器不要對 HA（8123）、MQTT（1883）做連接埠轉發。
- 不要讓別人或別人的 AI 加入你的 Tailscale 網路，走公開網址就夠。
- 接電暖器、熱水器的開關不要公開。
- 換暗號：重寫 `client_key.txt` 立刻生效。

## 踩過的坑

| 狀況 | 原因與解法 |
|---|---|
| Claude 連接失敗 | 預設選到 OAuth，改選 API key。 |
| 新腳本看不到 | AI 端存著舊工具清單，把連接器刪掉重加。 |
| AI 說「沒有公開的腳本」 | 狀態查詢只列裝置，要看工具清單。 |
| 腳本回成功但冷氣沒開 | 條件模板要回傳是／否。`{{ mode is defined and mode }}` 會回傳字串，那步就被跳過。 |
| 電視變 unavailable | 電視換了 IP。到整合裡「重新設定」，並在路由器固定 IP。 |
| 裝完整合出現 import error | 套件剛更新、HA 還載著舊的，再重啟一次。 |
| 重開機後 AI 連不上 | 中間層沒有自動啟動，要手動開或自己設排程。 |

各家介面會改版，畫面名稱可能不同。

# Zalio 語音（選用）
n[English](README.md)

喊「Okay Nabu」，用台灣口語跟它聊天、叫它開關燈。

```
麥克風 → openWakeWord（本機） → OpenAI Realtime → HA webhook → Matter 開關
```

**這部分會用到雲端**：喚醒後的聲音會送到 OpenAI，並依用量收費。待機時聲音只在本機。

## 安裝（Windows）

1. 跑 openWakeWord：
   `docker run -d --name openwakeword --restart unless-stopped -p 127.0.0.1:10400:10400 rhasspy/wyoming-openwakeword --preload-model ok_nabu`
2. `python -m venv venv; .\venv\Scripts\pip install -r requirements.txt`
3. 把 `automation.example.yaml` 併入 HA，換掉 webhook_id 與開關實體。產生亂數：
   `python -c "import secrets; print(secrets.token_urlsafe(24))"`
4. 複製 `lights.example.json` 成 `lights.json` 並填好。
5. 設定環境變數 `OPENAI_API_KEY`（麥克風要指定的話再設 `ZALIO_MIC`）。
6. `.\venv\Scripts\python talk.py --standby`

選用：放 `awake.wav`（叫醒時）與 `bye.wav`（掛斷時），沒有就用嗶聲。

## 費用（粗估，以 OpenAI 現行價目為準）

gpt-realtime-2.1-mini，一次短問答約 US$0.002-0.007。程式沒有每日上限，請在 OpenAI 後台設提醒。

## 注意

- webhook 沒有密碼，靠亂數網址與 `local_only`；`lights.json` 不要分享。
- 它講話時不收音，所以不能打斷它。

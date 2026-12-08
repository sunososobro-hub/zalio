# Zalio Voice (optional)

[繁體中文](README.zh-TW.md)

Say "Okay Nabu", then chat with it (Taiwanese Mandarin persona) and tell it to switch lights.

```
mic -> openWakeWord (local) -> OpenAI Realtime -> HA webhook -> Matter switches
```

**This part uses the cloud**: audio after the wake word goes to OpenAI and is billed by usage. While on standby, audio stays on your PC.

## Setup (Windows)

1. Run openWakeWord:
   `docker run -d --name openwakeword --restart unless-stopped -p 127.0.0.1:10400:10400 rhasspy/wyoming-openwakeword --preload-model ok_nabu`
2. `python -m venv venv; .\venv\Scripts\pip install -r requirements.txt`
3. Merge `automation.example.yaml` into HA and replace the webhook_id and switch entities. Generate a random id:
   `python -c "import secrets; print(secrets.token_urlsafe(24))"`
4. Copy `lights.example.json` to `lights.json` and fill it in.
5. Set the `OPENAI_API_KEY` environment variable (and `ZALIO_MIC` to pick a microphone by name).
6. `.\venv\Scripts\python talk.py --standby`

Optional: add `awake.wav` (played on wake) and `bye.wav` (played on hang-up); otherwise it beeps.

The persona and prompt live in `PROMPT` in `talk.py`.

## Cost (rough; check OpenAI's current pricing)

With gpt-realtime-2.1-mini, one short exchange is about US$0.002-0.007. There is no daily cap in the script, so set a spend alert in your OpenAI account.

## Notes

- The webhook has no password; it relies on the random URL and `local_only`. Do not share `lights.json`.
- It does not listen while it is speaking, so you cannot interrupt it.

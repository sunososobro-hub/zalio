"""Zalio 語音：喊喚醒詞後用 OpenAI 即時語音聊天、開關燈（Windows）。
用法：talk.py --standby  待機，喊 Okay Nabu 才連線；說「掰掰」或 15 秒沒聲音就斷線。
      talk.py [--selftest]  直接開聊／只用文字自測。
"""
import asyncio, base64, json, os, sys, time, urllib.request

import websockets

MODEL = "gpt-realtime-2.1-mini"
RATE = 24000
MAX_SECONDS, IDLE_SECONDS = (180, 15) if "--standby" in sys.argv else (300, 45)
WAKE_WORD = "ok_nabu"
PROMPT = (
    "你是「阿寶」，這個家的語音管家，個性像很熟的台灣朋友。"
    "用台灣人講中文的口音和語氣，口語、自然，可以嘴砲、吐槽、用語助詞（啦、欸、喔、齁），偶爾夾台語。"
    "對方嗆你就嗆回去，但不人身攻擊。每次只講一句，越短越好。"
    "你只能開關燈，用 set_lights 工具，沒呼叫工具就不能說做好了。其他家電還沒接上。不確定是哪一盞就先問。"
    "呼叫工具前不要先講話，做完只回一句。對方說掰掰、閉嘴、不聊了就呼叫 end_chat。"
    "聽到雜音、咳嗽或不是在跟你講話就簡短帶過。不知道的事就說不知道。"
)


HERE = os.path.dirname(os.path.abspath(__file__))
MIC_NAME = os.environ.get("ZALIO_MIC", "")  # 麥克風名稱的一部分；空白＝系統預設


def api_key():
    return os.environ["OPENAI_API_KEY"]


def find_mic(sd):
    if not MIC_NAME:
        return None
    return next((i for i, d in enumerate(sd.query_devices())
                 if MIC_NAME in d["name"] and d["max_input_channels"] and d["hostapi"] == 0), None)


def cue(name, freq):
    """放 voice/<name> 的音檔；沒有就嗶一聲。"""
    import winsound
    path = os.path.join(HERE, name)
    if os.path.exists(path):
        winsound.PlaySound(path, winsound.SND_FILENAME)
    else:
        winsound.Beep(freq, 200)


with open(os.path.join(HERE, "lights.json"), encoding="utf-8") as f:
    HOME = json.load(f)
TOOLS = [{
    "type": "function", "name": "set_lights",
    "description": "開或關家裡的燈。" + HOME.get("hint", ""),
    "parameters": {"type": "object", "required": ["lights", "on"], "properties": {
        "lights": {"type": "array", "items": {"type": "string", "enum": list(HOME["lights"])}},
        "on": {"type": "boolean"}}},
}, {"type": "function", "name": "end_chat", "description": "結束這次對話。", "parameters": {"type": "object", "properties": {}}}]


def set_lights(arguments):
    try:
        a = json.loads(arguments)
        body = {"action": "on" if a["on"] else "off", "entities": [HOME["lights"][n] for n in a["lights"]]}
        req = urllib.request.Request(HOME["url"], json.dumps(body).encode(), {"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=5)
        log("開關燈", body["action"], a["lights"])
        return "指令已送出"
    except Exception as e:
        log("開關燈失敗", type(e).__name__)
        return "失敗，沒送出去"


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


async def main(selftest):
    url = f"wss://api.openai.com/v1/realtime?model={MODEL}"
    async with websockets.connect(url, additional_headers={"Authorization": "Bearer " + api_key()}, max_size=None) as ws:
        async def send(**event):
            await ws.send(json.dumps(event))

        await send(type="session.update", session={
            "type": "realtime", "instructions": PROMPT, "tools": TOOLS, "tool_choice": "auto", "output_modalities": ["audio"],
            "audio": {
                "input": {"format": {"type": "audio/pcm", "rate": RATE},
                          "turn_detection": {"type": "semantic_vad", "eagerness": "high"}},
                "output": {"format": {"type": "audio/pcm", "rate": RATE}, "voice": "marin"},
            }})

        loop = asyncio.get_running_loop()
        playing = bytearray()          # 待播放的聲音
        state = {"busy": False, "quiet_until": 0.0, "last": time.time()}
        mic = speaker = sender = None

        if selftest:
            await send(type="conversation.item.create", item={
                "type": "message", "role": "user", "content": [{"type": "input_text", "text": sys.argv[-1] if sys.argv[-1] != "--selftest" else "衝三小啦"}]})
            await send(type="response.create")
        else:
            import sounddevice as sd
            device = find_mic(sd)
            q = asyncio.Queue()

            def on_mic(data, frames, t, status):
                loop.call_soon_threadsafe(q.put_nowait, bytes(data))

            def on_speaker(out, frames, t, status):
                n = min(len(out), len(playing))
                out[:n] = bytes(playing[:n])
                out[n:] = b"\0" * (len(out) - n)
                del playing[:n]
                if n:
                    state["quiet_until"] = state["last"] = time.time()
                    state["quiet_until"] += 0.5

            async def pump():
                while True:
                    chunk = await q.get()
                    # 它講話時不送麥克風，避免聽到自己
                    if state["busy"] or playing or time.time() < state["quiet_until"]:
                        continue
                    await send(type="input_audio_buffer.append", audio=base64.b64encode(chunk).decode())

            mic = sd.RawInputStream(samplerate=RATE, channels=1, dtype="int16", blocksize=1200,
                                    device=device, callback=on_mic)
            speaker = sd.RawOutputStream(samplerate=RATE, channels=1, dtype="int16", callback=on_speaker)
            cue("awake.wav", 880)  # 播完才開麥
            state["last"] = time.time()
            mic.start(); speaker.start()
            sender = asyncio.create_task(pump())
            log("可以講話了")

        start = asked = time.time()
        got_audio = 0
        try:
            while time.time() - start < MAX_SECONDS:
                if not state["busy"] and not playing and time.time() - state["last"] > IDLE_SECONDS:
                    break
                try:
                    ev = json.loads(await asyncio.wait_for(ws.recv(), 1))
                except asyncio.TimeoutError:
                    continue
                kind = ev["type"]
                if kind == "input_audio_buffer.speech_started":
                    state["last"] = time.time()
                elif kind == "input_audio_buffer.speech_stopped":
                    asked = time.time()
                elif kind == "response.created":
                    state["busy"] = True
                    got_audio = 0
                elif kind == "response.output_audio.delta":
                    data = base64.b64decode(ev["delta"])
                    if not got_audio:
                        log(f"開口延遲 {time.time() - asked:.1f}s")
                    got_audio += len(data)
                    if not selftest:
                        playing.extend(data)
                elif kind == "response.output_audio_transcript.done":
                    log("阿寶：", ev["transcript"])
                elif kind == "response.done":
                    state["busy"] = False
                    state["last"] = time.time()
                    r = ev["response"]
                    log("用量", r.get("status"), json.dumps(r.get("usage")))
                    calls = [o for o in r.get("output", []) if o.get("type") == "function_call"]
                    if any(c["name"] == "end_chat" for c in calls):
                        while playing:
                            await asyncio.sleep(0.2)
                        break
                    for c in calls:
                        result = await asyncio.to_thread(set_lights, c["arguments"])
                        await send(type="conversation.item.create", item={
                            "type": "function_call_output", "call_id": c["call_id"], "output": result})
                    if calls:
                        state["busy"] = True
                        await send(type="response.create")
                    elif selftest:
                        log(f"聲音 {got_audio / 2 / RATE:.1f}s")
                        break
                elif kind == "error":
                    log("錯誤：", ev["error"].get("code"), ev["error"].get("message"))
                    if selftest:
                        break
        finally:
            if sender:
                sender.cancel()
            for s in (mic, speaker):
                if s:
                    s.stop(); s.close()
            log("結束")


async def wait_wake():
    """待機：聲音只送本機的 openwakeword，不出電腦、不花錢。"""
    import array
    import sounddevice as sd
    from wyoming.audio import AudioChunk, AudioStart
    from wyoming.client import AsyncTcpClient
    from wyoming.wake import Detect, Detection

    device = find_mic(sd)
    loop, q = asyncio.get_running_loop(), asyncio.Queue()

    def on_mic(data, frames, t, status):
        loop.call_soon_threadsafe(q.put_nowait, bytes(data))

    async with AsyncTcpClient("127.0.0.1", 10400) as client:
        await client.write_event(Detect(names=[WAKE_WORD]).event())
        await client.write_event(AudioStart(rate=16000, width=2, channels=1).event())

        async def pump():
            while True:
                pcm = array.array("h", await q.get())
                loud = array.array("h", (max(-32768, min(32767, int(x * 2.5))) for x in pcm))  # +8dB
                await client.write_event(AudioChunk(rate=16000, width=2, channels=1, audio=loud.tobytes()).event())

        with sd.RawInputStream(samplerate=16000, channels=1, dtype="int16", blocksize=1280,
                               device=device, callback=on_mic):
            sender = asyncio.create_task(pump())
            try:
                while True:
                    event = await client.read_event()
                    if event is None:
                        raise ConnectionError("openwakeword closed")
                    if Detection.is_type(event.type):
                        return
            finally:
                sender.cancel()


async def standby():
    while True:
        try:
            log("待機")
            await wait_wake()
            await main(False)
            cue("bye.wav", 440)  # 這聲＝已掛斷
        except Exception as e:
            log("出錯，5 秒後重試：", type(e).__name__)
            await asyncio.sleep(5)


asyncio.run(standby() if "--standby" in sys.argv else main("--selftest" in sys.argv))

[繁體中文](README.zh-TW.md)

# Zalio

Zalio is a fully local kit that turns on a light about 1-2 seconds after you walk into a room carrying your phone, and turns it off after you leave. An Android phone broadcasts an iBeacon (Home Assistant Companion app), an ESP32 running ESPresense reports it over MQTT (Mosquitto), and Home Assistant switches your existing Matter wall switch through python-matter-server. Everything runs on one Windows PC; no cloud.

## What is this

Walk into a room with your phone and the light turns on within about 1-2 seconds; it turns off automatically after you leave. Everything runs on your local network, with no cloud, and uses the Matter smart switch you already have. "Zalio" is a made-up brand name with no particular meaning.

## Architecture

```
 Android phone                   ESP32 in the room            Windows PC
 HA Companion App   BLE         ESPresense        MQTT       ┌─────────────────────────────┐
 "BLE Transmitter" ───────────▶ (room name, 4m) ───────────▶ │ Mosquitto (Docker) :1883     │
 iBeacon, High,                                              │   └─ ws :9001 (127.0.0.1 only)│
 Low Latency                                                 │ Home Assistant (Docker) :8123│
                                                             │   └─ mqtt binary_sensor      │
                                                             │ WSL Ubuntu + docker.io       │
                                                             │   python-matter-server :5580 │
                                                             └──────────────┬──────────────┘
                                                                  Matter    │ ws://<PC_IP>:5580/ws
                                                                            ▼
                                                  Matter gateway (any brand) ─▶ wall switch ─▶ light
```

Why matter-server runs in WSL: the Docker Desktop VM blocks mDNS, so Matter pairing times out. Using WSL with `networkingMode=mirrored` plus `--network=host` fixes it.

## Measured timing

| Action | Time | Notes |
|---|---|---|
| Enter room → light on | about 1-2 s | measured in a demo |
| Leave room → light off | about 5-8 s | estimate (off_delay 5 s + detection and switch latency) |

## Hardware

- One ESP32 dev board (about NT$150)
- An Android phone (with the Home Assistant Companion app installed)
- An always-on Windows PC (Docker Desktop, WSL2)
- An existing Matter smart switch and Matter gateway

## Quick start

1. Open PowerShell 5.1 as Administrator and run `install/windows/01-homeassistant.ps1`, `02-mosquitto.ps1`, `03-wsl-mirrored.ps1` in order (then `wsl --shutdown`).
2. Enter WSL Ubuntu and run `install/windows/04-matter-server.sh`; also see `install/windows/keep-wsl-awake.md`.
3. In HA, add the Matter integration with the URL `ws://<PC_IP>:5580/ws`. If your pairing code is 11 digits, use `pin-from-pairing-code.ps1` to convert it to an 8-digit PIN.
4. Flash and configure the ESP32 following `esp32/README.md`; on the phone, enable BLE Transmitter in the app (iBeacon, power High, Low Latency).
5. Merge `homeassistant/*.example.yaml` into your HA configuration, replace `<YOUR_IBEACON_ID>`, `<room>`, `<YOUR_SWITCH_ENTITY>`, and reload.
6. Use `monitor/ble.html` to check distance and signal live (requires port 9001 on Mosquitto).

Read `docs/pitfalls.md` first for known gotchas.

## Limitations

- It detects the phone, not the person; if the phone sits still, the light stays on.
- The PC must stay powered on (HA, MQTT and matter-server all run on it).
- A single node cannot tell inside the door from outside it; place the ESP32 on the side of the room farthest from the door.
- Phone battery and Bluetooth power-saving settings can affect the broadcast.

## Security notes

- All ports (8123, 5580, 1883) are LAN-only. **Never** port-forward 8123/5580/1883.
- For remote access, use a VPN such as Tailscale.
- The Mosquitto example uses `allow_anonymous true`, which is only suitable for a trusted home network; the firewall rules are limited to the Private profile.
- WebSocket 9001 is bound to 127.0.0.1 only.

## Voice control (optional)

Wake word, then chat and switch lights: see [`voice/`](voice/README.md). Unlike the setup above, this sends audio after the wake word to OpenAI and costs money.

## AI assistant control (optional)

Control lights, TV and AC by talking to Claude or Muse, see [`ai-control/`](ai-control/README.md). It needs the internet and your AI service, so it is not part of the "no cloud" setup above.

## License

Apache-2.0; see `LICENSE` and `NOTICE`.

[繁體中文](README.zh-TW.md)

# Control your home from an AI assistant (optional)

Tell Claude or Muse "set the living room AC to 26", "search cat videos on the TV" or "which lights are on" and it does it.
This part needs the internet and your own AI assistant account; your commands and device states pass through that service. It is not covered by Zalio's "no cloud" claim.

## Architecture

```
You → AI assistant ──secret key──▶ public URL (Tailscale Funnel, HTTPS)
                                        │
              ┌─────────────────────────▼──── your PC ──┐
              │ proxy.py (checks key, tool allowlist)    │
              │        │ with HA token                   │
              │ Home Assistant (MCP Server, scripts)     │
              └────────┬────────────────────────────────┘
                       ▼
                 lights, TV, AC
```

## Requirements

An always-on PC running Home Assistant, devices it already knows (Matter switches, Android TV, etc.), Python 3, a Tailscale account, and an AI assistant that supports remote MCP.

## Steps

1. **Add your devices to Home Assistant.** For Matter switches follow the main [README](../README.md). For Android TV use the Android TV Remote integration and give the TV a fixed IP. Taiwan Hitachi AC units need the unofficial third-party integration `qqaatw/JciHitachiHA`; it receives your Hitachi login, so review it before installing or updating.
2. **Enable MCP.** Add the *Model Context Protocol Server* integration, open *Configure*, turn off "all LLM APIs" and **select only Assist** (may be labelled *Device control*). Under *Voice assistants → Expose*, expose only what the AI may control. That list is the AI's permission set: leave out locks, garage doors and alarms.
3. **Add scripts.** Merge [`scripts.example.yaml`](scripts.example.yaml) into `scripts.yaml`, replace the entity ids and expose the scripts. The `description` and `fields` tell the AI how to use them. Aliases are in Traditional Chinese; rename as you like.
4. **Run the proxy.** Create a long-lived access token in your HA profile. Next to [`proxy.py`](proxy.py) put `ha_token.txt` (an admin token controls your whole home: never share, paste into a chat or commit it) and `client_key.txt` (a random secret for the assistant). Edit `TOOLS` to the tools you allow (names may differ between HA versions).

   ```powershell
   python -c "import secrets; print(secrets.token_urlsafe(32), end='')" | Out-File -Encoding ascii client_key.txt
   pythonw proxy.py
   ```

   The proxy listens on `127.0.0.1` only. Keep it that way.
5. **Open the public URL.** `tailscale funnel --bg 8787` (close with `tailscale funnel --https=443 off`). Your machine name ends up in public certificate logs permanently.
6. **Connect the assistant** to `https://<machine>.<tailnet>.ts.net/mcp`. In Claude, add a custom connector with **API key** auth (not OAuth), `Authorization: Bearer`. In Muse, ask it to add a custom MCP connector and paste the key only into its secure prompt.

## Security

- Anyone with the key can read your home's state and control everything exposed, including guessing whether you are home.
- Bots will scan the public URL. The proxy is minimal: no rate limiting, and Python's built-in HTTP server is not recommended for direct exposure.
- Keep the allowlist: HA's MCP server can offer administrative tools.
- Never port-forward 8123 or 1883. Do not add other people or their AI agents to your tailnet.
- Do not expose switches that power heaters or water heaters.
- To rotate the key, rewrite `client_key.txt`; it applies immediately.

## Pitfalls

- Claude fails to connect: it defaulted to OAuth; choose API key.
- New script missing: the assistant cached the tool list; remove and re-add the connector.
- Script succeeds but the AC does nothing: an `if` template must return true/false, not a string.
- TV unavailable: its IP changed; reconfigure the integration.
- Nothing works after a reboot: the proxy does not start by itself.

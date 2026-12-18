# PC Streaming (Moonlight + Sunshine)

## Pairing (automate it)
1. Moonlight > Add PC **by IP**. mDNS discovery often fails on hosts.
2. Moonlight shows a 4-digit PIN (screenshot it).
3. Send it to Sunshine instead of asking the user to type it: `curl -k -u USER:PASS -X POST https://HOST:47990/api/pin -d '{"pin":"1234","name":"<device>"}'`. The user supplies the Sunshine login; don't echo it.

## Known problems

| Symptom | Cause | Fix |
|---|---|---|
| Start+Select doesn't open the Steam menu | The built-in pad advertises a MODE/guide key it never sends, so Moonlight disables its Start+Select guide combo | On the host, add `back_button_timeout = 1000` to `sunshine.conf` and restart Sunshine (**this drops streams; warn first**). Holding Select for 1 s now sends Guide |
| Black screen after switching Steam users | Steam/gamescope loses the capture | End the stream (Start+Select+L1+R1) and connect again |
| Black stream on a SteamOS/gamescope host during fullscreen games | Direct scanout; KMS capture gets no framebuffer | Sunshine app prep command `gamescopectl composite_force 1` (undo `0`) |
| Washed-out stream from HDR games | Sunshine encodes 8-bit SDR | prep command `gamescopectl hdr_enabled 0` (undo `1`) |
| Black stream with audio when the host's TV/splitter is off | No connected display | Force an EDID on the connector (debugfs `edid_override` + `force on`) or use a dummy HDMI plug |

Moonlight shortcuts: Start+Select+L1+R1 quits the stream. Put both of these on the cheat sheet.

## Away from home
Tailscale on the handheld and the host; add the host by its Tailscale IP. Wake-on-LAN from off-site needs a device at home that forwards the magic packet.

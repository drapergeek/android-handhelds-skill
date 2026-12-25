# Apps

Everything is in `kit/apps.toml` (source + package). Nothing needs the Play Store. Offer these, recommended first; install only what the user picked.

| Job | Recommended | Why | Alternatives |
|---|---|---|---|
| App updates | Obtainium | Updates GitHub/F-Droid apps with no store | none needed if they re-run setup.py |
| Home screen | Cocoon | Console-like tiles, art, play-time tracking | Lawnchair, ES-DE as home, stock |
| Game library | ES-DE (paid, `apks/`) | Best game lists; per-system emulator choice | Argosy (RomM users) |
| Retro (NES-PS1, arcade) | RetroArch | One app, one hotkey scheme for every retro system | standalone emulators |
| PS1 | RetroArch PCSX ReARMed core | Same hotkeys as other retro systems | DuckStation (better, needs a BIOS) |
| PS2 | ARMSX2 | Maintained AetherSX2 successor | - |
| GameCube / Wii | Dolphin | | - |
| PSP | PPSSPP | | - |
| DS | melonDS | | - |
| 3DS | Azahar | Maintained Citra successor | - |
| Dreamcast | Flycast | | - |
| PC streaming | Moonlight | Pairs with Sunshine; see `streaming.md` | - |
| PS5 / PS4 | Momiji | See `ps5.md` | Chiaki |
| Away from home | Tailscale | Streams work off Wi-Fi at home | - |
| Browser | Firefox (F-Droid build) | Chrome needs Play services | - |
| Files | MaterialFiles, LocalSend | | - |

## Per-app setup (automate these)

- **Cocoon**: setup.py grants `GET_USAGE_STATS` (play time) and storage. Menus take DPAD key events; its on-screen keyboard ignores `input text`, so tap keys from a screenshot. Per-tile art: highlight a tile, Y > Edit > Edit app artwork (SteamGridDB/IGDB search). The "Hero background > Vertical split" look (banner above one row) is popular. If Vertical split is missing from that page, turn on System & advance > Single screen mode: with it off, Cocoon hides the option. It is easy to switch off by accident: the R1 quick-settings panel on the home screen has a Single screen tile (handheld icon, green = on). The home-screen zoom is the left stick click (cycles row count); X toggles a full-screen art view. It keeps its own play history; Settings > Reset game tracking wipes it.
- **ES-DE**: setup.py writes theme, settings, per-system emulators, and `.app` entries so Android apps show in the list. ES-DE ignores injected key events (SDL); drive it by touch. ScreenScraper login comes from env vars named in `[esde.secrets]`.
- **RetroArch**: config path `/storage/emulated/0/Android/data/com.retroarch.aarch64/files/retroarch.cfg`. Hotkey button numbers are Android keycodes (Select 109, Start 108, L1 102, R1 103, L3 106, R3 107), so they're the same on every device. Triggers vary; check them.
- **Standalone emulators**: each has its own pause menu on Back. Map controls once in-app.
- **Preinstalled duplicates** (vendor builds of Dolphin, Citra, AetherSX2 and so on): list them, ask, and keep the one holding saves.

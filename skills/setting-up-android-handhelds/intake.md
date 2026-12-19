# Intake Questions

Ask all of these before touching the device. Put the recommended option first with "(Recommended)" and a one-line reason. Use multiSelect for app lists. Record every answer in `devices/<name>.toml`.

## Round 1: the device and who it's for

1. **Which device and Android version?** (Free text via "Other" is fine.) Sets the ARMSX2 build, `confirm_tap`, and button-layout options.
2. **Who plays on it?** Adult / kid (age?) / shared. Kids get a shorter screen timeout and the "Ask first" page on the cheat sheet.
3. **How will you connect?** Wireless debugging (Recommended: no cable, and you can fix things later from the couch) / USB.
4. **Play Store and Google services?** Leave them as they are (Recommended: everything here installs without them) / avoid using them. Never disable them unless the user asks.

## Round 2: what's on it

5. **Home screen** (single select):
   - **Cocoon** (Recommended): console-style tiles with game art, play-time tracking, controller-first. Free; GitHub.
   - **Lawnchair**: a normal Android home screen, very customizable.
   - **ES-DE as home**: one big game list, nothing else.
   - **Keep the stock launcher.**
6. **Game library**: ES-DE (Recommended: the best box-art game lists, per-system emulator picks; paid via the ES-DE Patreon; they drop the APK in `apks/`) / Argosy (only if they run a RomM server) / none.
7. **Systems** (multiSelect): retro (NES-PS1, via RetroArch) / N64 / PSP / DS / 3DS / GameCube-Wii / PS2 / Dreamcast. Install only matching emulators (see `apps.md`).
8. **Extras** (multiSelect): PC streaming (Moonlight) / PS5 Remote Play / Tailscale (play streams away from home) / Firefox / LocalSend (send files from a phone) / a file manager.

## Round 3: controls and extras

9. **Button layout**: the device default / Xbox style (A bottom). Only offer it if the device has a system setting for it (Retroid: `flip_button_layout`). Never also flip it in a launcher; that double-swaps.
10. **RetroArch hotkeys**: Select-based (Recommended: Select+R1 save, Select+L1 load, Select+D-pad slot, Select+L2 screenshot, Select+R2 fast forward, Select+Start quit, L3+R3 menu) / RetroArch defaults.
11. **Where are your games?** A local folder or `host:/path` over ssh.
12. **PS5 app** (if chosen): Momiji (Recommended, see `ps5.md`) / Chiaki. If their device's built-in pad can't vibrate, stock Momiji 1.1.9+ handles it (Rumble on This Device). If their PS5 profile has a login passcode, offer the patched Momiji with Remember PIN. It needs Docker on the computer; without Docker, install the stock build.
13. **Printable cheat sheet?** Yes, play page only / yes, plus the "Tinker Zone" back page / no.
14. **Lock to landscape and dark mode?** Yes (Recommended) / no.

If the request already answers a question (e.g. "stream from my PS5"), don't ask it; state the assumption in one line in the next round so they can correct it. Don't re-ask between rounds.

## Known devices

| Device | Android | Button-layout setting | `confirm_tap` (landscape) | RetroArch L2/R2 (verify) |
|---|---|---|---|---|
| Retroid Pocket 5 | 13 | `flip_button_layout` (0 Retroid, 1 Xbox) | `[1440, 972]` | axes `+8` / `+9` |
| Retroid Pocket Flip 2 | 13 | `flip_button_layout` | `[1440, 972]` | axes `+8` / `+9` |

Other devices: read the Android version with `getprop ro.build.version.release`, find `confirm_tap` from a screenshot of the backup-confirm dialog, check triggers in RetroArch's binds, and add a row here.

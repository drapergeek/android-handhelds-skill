---
name: setting-up-android-handhelds
description: Use when setting up, configuring, or fixing an Android gaming handheld (Retroid Pocket, AYN Odin/Thor, Anbernic, AYANEO, or similar) over adb - emulators, a console-style home screen, RetroArch hotkeys, ES-DE, Moonlight/Sunshine PC streaming, PS5 Remote Play (Momiji/Chiaki), or a printable controls cheat sheet. Also when Moonlight's Start+Select Steam button does nothing, stream rumble doesn't vibrate a built-in controller, or the screen keeps rotating.
---

# Setting Up Android Handhelds

## Overview

One command per device, re-runnable, with no manual click-lists. The bundled `kit/` (setup.py, apps.toml, devices/*.toml) installs apps from GitHub/F-Droid/project sites, applies settings, installs RetroArch cores, writes RetroArch and ES-DE config, and syncs games from a folder the user already has.

**Core principle:** ask every choice up front, with a recommended default and the reason, then automate everything. The user overrides; you don't guess.

## Workflow

1. **Intake first. Touch nothing until it's answered.** Run the questions in `intake.md` with AskUserQuestion (recommended option first, labelled "(Recommended)"). Batch them: at most 4 per call, 2-3 calls total. Never decide a launcher, frontend or streaming app for them. Recommendations are offers.
2. **Workspace.** Copy `kit/` into a folder the user owns (e.g. `~/handhelds`), suggest `git init`, and write `devices/<name>.toml` from their answers (start from `devices/example.toml`; only list the apps they chose).
3. **Connect.** The only on-device steps you hand over: Build number x7, Developer options, Wireless debugging > Pair with code. Then you run `adb pair IP:PORT CODE`, `adb connect`, `adb tcpip 5555`, `adb connect IP:5555`.
4. **Run** `./setup.py <name>` (or `--only apps|settings|cores|roms|config`). Python 3.11+. `ADB="..."` overrides the adb command.
5. **Per-app follow-ups** from `apps.md`, `streaming.md`, `ps5.md`: pairing, registration, artwork. Automate them over adb (screencap + `input tap` when there's no API).
6. **Cheat sheet** if they wanted one: `cheatsheet.md`.
7. **Verify on the device** (screencap, `dumpsys`) before saying something works.

## Rules

- **Warn before touching a device that may be in use.** Installing, launching apps, force-stopping, or restarting a streaming host kills whatever they're playing. Check `adb shell dumpsys activity activities | grep topResumed` and ask first. Read-only adb (getprop, dumpsys, `settings get`) is fine.
- **Automate, don't hand off.** If adb can do it (settings, permissions, appops, file pushes, taps), do it. Hand over only physical steps, the user's own secrets (passwords, PINs, logins), and files only they have (a paid APK). Never print secrets.
- **One app per job.** No duplicate emulators or launchers. Ask before uninstalling anything preinstalled; it may hold saves.
- **Outward actions need an OK:** posting issues or PRs, pairing accounts, sharing files.
- **Games sync only from the folder or share the user names.**

## Quick Reference

| Need | Do |
|---|---|
| Landscape lock | `settings put system accelerometer_rotation 0` + `user_rotation 1` (most panels are portrait-native). Re-check later; it can get switched back on. |
| UI automation | `uiautomator dump` often fails ("null root node"): use `exec-out screencap -p` + read the image + `input tap X Y` |
| RetroArch cores | setup.py does adb backup -> inject cores -> restore, auto-tapping the confirm button at `confirm_tap`. Find it once from a screenshot. |
| Install fails from a container path | push to `/data/local/tmp` + `pm install -r` (setup.py does this) |
| Steam button over Moonlight | Sunshine `back_button_timeout = 1000`: hold Select 1 s (`streaming.md`) |
| Stream rumble on a built-in pad | Momiji "Rumble on This Device" (`ps5.md`) |

## Common Mistakes

- Picking Daijisho/ES-DE/Cocoon for the user instead of asking.
- Handing over PS5 registration or Sunshine config as manual steps. Both are automatable (`ps5.md`, `streaming.md`).
- Assuming Start+Select opens the Steam menu in Moonlight: dead on pads that advertise a MODE key.
- Assuming the L2/R2 axis numbers: triggers are `+8/+9` axes on some pads, buttons 104/105 on others. Check RetroArch's Input > Port 1 binds.
- Launching an app "to test" while they're mid-game.
- Wireless debugging's pairing port changes every time; after a reboot `adb tcpip 5555` must be redone.

More device pitfalls: `gotchas.md`.

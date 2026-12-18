# Device Gotchas

## adb and automation
- Wireless debugging pairs on a random port that changes each time. After pairing, `adb tcpip 5555` gives a fixed port until the next reboot. After a reboot, re-pair.
- adb running in a container: `adb install` can't see host paths, so push to `/data/local/tmp` and `pm install -r` (setup.py does this). Paths you pass must be inside the container's mounts.
- `uiautomator dump` fails on some builds ("null root node"). Use `adb exec-out screencap -p > s.png`, read the image, then `input tap X Y`. Screens are often portrait-native: tap coordinates follow the current rotation.
- Some apps ignore `input text`/key events (SDL apps like ES-DE; custom keyboards like Cocoon's). Tap the on-screen keys instead.
- Settings activities are often not exported, so `am start` fails. Navigate via the app's UI.
- `adb backup` of an app returns empty if the app was force-stopped first ("not eligible"). Launch it once, go Home, then back up. `adb restore` wipes runtime storage permissions; re-grant them.
- Never run two ROM syncs at once (they share `cache/roms-stage`).

## Display
- Landscape lock = `accelerometer_rotation 0` + `user_rotation 1`. A quick-settings Auto-rotate tap turns it back on. Re-check when the user says it rotates.
- Dark mode: `cmd uimode night yes`.

## Controllers
- Built-in controllers usually report as EXTERNAL gamepads (some even as "Xbox Wireless Controller"). Apps can't tell they're built in.
- They often have no vibrator Android can drive, while the device itself has one (`dumpsys vibrator_manager`). Rumble meant for "the controller" goes nowhere.
- Some advertise a MODE/guide key in their key layout that no physical button sends. Apps that hide their own guide combo when a MODE key exists (Moonlight) lose it. See `streaming.md`.
- Button-layout swaps: use one place only (system setting or launcher), or A/B double-flip.
- Check RetroArch trigger binds (axis `+8/+9` vs buttons 104/105) before setting L2/R2 hotkeys.

## Reading state without disturbing play
`getprop ro.build.version.release`, `dumpsys input` (controllers), `dumpsys vibrator_manager`, `settings get system <key>`, `dumpsys activity activities | grep topResumed` (what's on screen now).

# PS5 / PS4 Remote Play

## Recommend Momiji, offer Chiaki
**Momiji** (`io.github.yazanj082.momiji`, F-Droid) is the default. Tell the user why:
- Actively maintained Chiaki fork focused on PS5.
- Signs in to PSN inside the app, so there's no hunting for an account ID.
- Has a controller stream menu (L1+R1+Start+Select): PS button, stats, upscaling/sharpening, quit.
- Supports DualSense haptics/adaptive triggers, and "Touchscreen as touchpad" (tap the screen = touchpad press).

**Chiaki** (`com.metallic.chiaki`, F-Droid 2.2.x) is older and simpler, and it works. Offer it if they prefer. Install one, never both.

## Registration (automate it)
1. PS5: Settings > System > Remote Play > Enable, then Pair Device. The TV shows an 8-digit PIN; the user reads it to you.
2. On the handheld: sign in to PSN (the user types the password), add the console (auto-discovered, or by IP), enter the PIN by tapping from a screenshot.
3. Give the PS5 a DHCP reservation so manual hosts keep working.
4. **Moving to a second device:** Settings > Export settings (JSON with registration keys) > push it to the other device's Download folder > Import > delete the file. No new PIN needed. adb backup of these apps comes back empty.

## Known problems

| Symptom | Fix |
|---|---|
| Login PIN asked on every connect | That's the PS5 profile's login passcode. Remove it on the PS5, or build the patched Momiji with Remember PIN (below) |
| No vibration on a built-in controller | Built-in pads (Retroid, others) show up as *external* controllers with no motor, so rumble goes nowhere. Build the patched Momiji and turn on Settings > Rumble on This Device |
| Remote Play away from home via PSN fails | Sony requires a passkey/QR sign-in that needs Play services. Use Tailscale + the PS5's IP instead |
| On-screen controls cover the game | Swipe from the edge in-stream > turn off On-Screen Controls |

## Patched Momiji (optional, until upstream merges)
`kit/momiji/`: `rumble-device-fallback.patch` (upstream PR: github.com/yazanj082/momiji/pull/5), `remember-login-pin.patch`, a Dockerfile, and `build.sh`.
1. `git clone --recursive https://github.com/yazanj082/momiji kit/momiji/src`, check out the latest release tag, then `git -C src apply ../<patch>` for each patch.
2. `docker build -t momiji-build kit/momiji` (one time), create a keystore with `keytool -genkeypair`, and put `chiakiKeystore`, `chiakiKeystorePW`, `chiakiKeyAlias`, `chiakiKeyPW` and `sdk.dir=/opt/android-sdk` in `src/android/local.properties`.
3. Run `kit/momiji/build.sh`. The APK is in `src/android/app/build/outputs/apk/fdroid/release/`.
4. Self-signed: uninstall the F-Droid build first (Settings > Export keeps registrations), and reuse the same keystore for every update. F-Droid updates won't apply to it. Check whether upstream has merged the patches before building.

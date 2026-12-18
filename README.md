# android-handhelds

A Claude Code skill that sets up Android gaming handhelds (Retroid Pocket, AYN Odin/Thor, Anbernic, AYANEO and similar) over adb, without the Play Store:

- Emulators from GitHub, F-Droid and project sites, plus RetroArch cores and a Select-button hotkey scheme
- A console-style home screen (Cocoon, Lawnchair, or ES-DE), and ES-DE game lists with themes and emulator picks
- PC streaming with Moonlight/Sunshine, and PS5 Remote Play with Momiji or Chiaki
- Games synced from a folder or ssh share you point it at
- A printable two-page controls cheat sheet

Claude asks all its questions up front, recommends a default for each, and you can override any of them. Then it automates the rest. Re-running is safe.

## Install

### Through the plugin marketplace

In Claude Code:

```
/plugin marketplace add drapergeek/android-handhelds-skill
/plugin install android-handhelds@android-handhelds
```

Update later with `/plugin marketplace update android-handhelds`.

### By hand (no marketplace)

Copy the skill folder into your personal skills directory:

```bash
mkdir -p ~/.claude/skills
curl -L https://github.com/drapergeek/android-handhelds-skill/archive/refs/heads/main.tar.gz \
  | tar -xz -C ~/.claude/skills --strip-components=2 android-handhelds-skill-main/skills/setting-up-android-handhelds
```

Or with git:

```bash
git clone https://github.com/drapergeek/android-handhelds-skill
cp -r android-handhelds-skill/skills/setting-up-android-handhelds ~/.claude/skills/
```

Restart Claude Code. To update, re-run the same command.

## Use

Tell Claude something like "set up my Retroid Pocket 5". It walks you through enabling wireless debugging, asks its questions, and gets going.

## Needs

- `adb` (Android platform-tools) and Python 3.11+
- Chromium or Chrome, for the cheat sheet
- Docker, only to build the patched Momiji

## License

MIT, except `kit/momiji/*.patch`, which modify Momiji and are AGPL-3.0 like it.

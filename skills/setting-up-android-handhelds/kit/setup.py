#!/usr/bin/env python3
"""Set up a handheld from apps.toml + devices/<name>.toml over adb.

    ./setup.py <device> [--serial IP:5555] [--only fetch|apps|settings|cores|roms|config]

Safe to re-run: installs only missing/outdated APKs (by file hash cache),
settings are idempotent `settings put` / `appops set` calls.
"""
import argparse, copy, hashlib, io, json, os, re, shlex, shutil, subprocess, sys, tarfile, time, tomllib, urllib.request, zipfile, zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "cache"
ADB = os.environ.get("ADB", "adb").split()


def get(url, binary=False):
    req = urllib.request.Request(url, headers={"User-Agent": "handhelds-setup"})
    if "api.github.com" in url and os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", f"Bearer {os.environ['GITHUB_TOKEN']}")
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    return data if binary else data.decode()


# Sites without a release API: return the {ver} for the app's url template.
LATEST = {
    "retroarch": lambda: sorted(set(re.findall(r"/stable/([0-9.]+)/", get("https://buildbot.libretro.com/stable/"))),
                                key=lambda v: [int(x) for x in v.split(".")])[-1],
    "duckstation": lambda: re.search(r'href="(downloads/duckstation-\d+\.apk)"',
                                     get("https://downloads.duckstation.org/android-testing/")).group(1),
    "dolphin": lambda: next(a["url"] for a in json.loads(get("https://dolphin-emu.org/update/latest/beta/"))["artifacts"]
                            if a["system"] == "Android"),
    "ppsspp": lambda: re.search(r"(/files/[0-9_]+/ppsspp\.apk)", get("https://www.ppsspp.org/download/")).group(1),
}


def resolve(name, app):
    """Return (download_url_or_local_path, version_label)."""
    if "local" in app:
        hits = sorted((ROOT / "apks").glob(app["local"]))
        if not hits:
            print(f"  !! {name}: skipped, put {app['local']} in apks/")
            return None, None
        return hits[-1], hits[-1].name
    if "gh" in app:
        rels = json.loads(get(f"https://api.github.com/repos/{app['gh']}/releases?per_page=10"))
        for rel in rels:
            if rel["prerelease"] and not app.get("pre"):
                continue
            if rel["tag_name"] == "nightly":
                continue
            for a in rel["assets"]:
                if re.search(app["asset"], a["name"]):
                    return a["browser_download_url"], rel["tag_name"]
        sys.exit(f"{name}: no asset matching {app['asset']} in {app['gh']}")
    if app.get("fdroid"):
        vc = json.loads(get(f"https://f-droid.org/api/v1/packages/{app['pkg']}"))["suggestedVersionCode"]
        return f"https://f-droid.org/repo/{app['pkg']}_{vc}.apk", str(vc)
    ver = LATEST[app["latest"]]()
    return app["url"].format(ver=ver), ver


def fetch(name, app):
    src, ver = resolve(name, app)
    if src is None or isinstance(src, Path):
        return src
    dest = CACHE / f"{name}-{re.sub(r'[^A-Za-z0-9._-]', '_', ver)}.apk"
    if not dest.exists():
        print(f"  download {name} {ver}")
        CACHE.mkdir(exist_ok=True)
        tmp = dest.with_suffix(".part")
        tmp.write_bytes(get(src, binary=True))
        tmp.rename(dest)
    return dest


def adb(serial, *args, check=True):
    r = subprocess.run([*ADB, "-s", serial, *args], capture_output=True, text=True)
    if check and r.returncode:
        sys.exit(f"adb {' '.join(args)} failed: {r.stderr or r.stdout}")
    return r.stdout.strip()


def install(serial, name, apk, state):
    digest = hashlib.sha256(apk.read_bytes()).hexdigest()
    if state.get(name) == digest:
        return
    print(f"  install {name}")
    remote = f"/data/local/tmp/{name}.apk"
    # adb install streams through the container's view of the host path; push+pm works everywhere
    subprocess.run([*ADB, "-s", serial, "push", str(apk), remote], check=True, capture_output=True)
    out = adb(serial, "shell", "pm", "install", "-r", remote, check=False)
    adb(serial, "shell", "rm", "-f", remote)
    if "Success" not in out:
        print(f"  !! {name}: {out}")
        return
    state[name] = digest


def apply_settings(serial, dev, apps):
    for ns, kv in dev.get("settings", {}).items():
        for k, v in kv.items():
            adb(serial, "shell", "settings", "put", ns, k, str(v))
    if "night_mode" in dev:
        adb(serial, "shell", "cmd", "uimode", "night", dev["night_mode"])
    installed = set(adb(serial, "shell", "pm", "list", "packages").replace("package:", "").split())
    for name, app in apps.items():
        pkg = app["pkg"]
        if pkg not in installed:
            continue
        for op in app.get("appops", ["MANAGE_EXTERNAL_STORAGE", "REQUEST_INSTALL_PACKAGES"]):
            adb(serial, "shell", "appops", "set", pkg, op, "allow", check=False)
        for perm in ("POST_NOTIFICATIONS", "READ_EXTERNAL_STORAGE", "WRITE_EXTERNAL_STORAGE"):
            adb(serial, "shell", "pm", "grant", pkg, f"android.permission.{perm}", check=False)
    if dev.get("home") not in apps:
        return
    home = apps[dev["home"]]["pkg"]
    comp = adb(serial, "shell", "cmd", "package", "resolve-activity", "--brief",
               "-a", "android.intent.action.MAIN", "-c", "android.intent.category.HOME", home).splitlines()[-1]
    if "/" in comp:
        adb(serial, "shell", "cmd", "package", "set-home-activity", comp)
        print(f"  home = {comp}")
    for d in dev.get("dirs", []):
        adb(serial, "shell", "mkdir", "-p", d)


RA = "com.retroarch.aarch64"
CORE_URL = "https://buildbot.libretro.com/nightly/android/latest/arm64-v8a/{}_libretro_android.so.zip"
INFO_URL = "https://buildbot.libretro.com/assets/frontend/info.zip"
AB_HEADER = b"ANDROID BACKUP\n5\n1\nnone\n"


def confirmed(serial, cmd, tap):
    adb(serial, "shell", "input keyevent WAKEUP; wm dismiss-keyguard", check=False)
    p = subprocess.Popen([*ADB, "-s", serial, *cmd], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    for _ in range(30):
        time.sleep(2)
        if "BackupRestoreConfirmation" in adb(serial, "shell", "dumpsys window | grep mCurrentFocus", check=False):
            time.sleep(2)
            adb(serial, "shell", "input", "tap", *map(str, tap))
            break
    p.wait(timeout=600)


def install_cores(serial, dev, state):
    ra = dev.get("retroarch", {})
    cores = sorted(ra.get("cores", []))
    if not cores or state.get("cores") == cores:
        return
    print(f"  cores: {' '.join(cores)}")
    d = CACHE / "cores"
    d.mkdir(parents=True, exist_ok=True)
    files = {}
    for c in cores:
        z = zipfile.ZipFile(io.BytesIO(get(CORE_URL.format(c), binary=True)))
        files[f"cores/{z.namelist()[0]}"] = z.read(z.namelist()[0])
    info = zipfile.ZipFile(io.BytesIO(get(INFO_URL, binary=True)))
    files.update({f"info/{n}": info.read(n) for n in info.namelist() if n.endswith(".info")})

    adb(serial, "shell", "monkey", "-p", RA, "-c", "android.intent.category.LAUNCHER", "1", check=False)
    time.sleep(5)
    adb(serial, "shell", "input", "keyevent", "HOME")
    ab = CACHE / f"retroarch-{dev['name']}.ab"
    ab.unlink(missing_ok=True)
    confirmed(serial, ["backup", "-f", str(ab), "-noapk", RA], dev["confirm_tap"])
    raw = ab.read_bytes().split(b"\n", 4)[4]
    src = tarfile.open(fileobj=io.BytesIO(zlib.decompress(raw)))
    pre = f"apps/{RA}/r/"
    if not any(n.startswith(pre) for n in src.getnames()):
        sys.exit("retroarch backup came back empty; was the confirm button tapped?")
    out = io.BytesIO()
    dst = tarfile.open(fileobj=out, mode="w", format=tarfile.USTAR_FORMAT)
    members = src.getmembers()
    for m in members:
        if m.name[len(pre):] not in files:
            dst.addfile(m, src.extractfile(m) if m.isfile() else None)
    tmpl = next(m for m in members if m.name.startswith(pre) and m.isfile())
    for name, data in files.items():
        i = copy.copy(tmpl)
        i.name, i.size, i.mode = pre + name, len(data), 0o600
        dst.addfile(i, io.BytesIO(data))
    dst.close()
    ab.write_bytes(AB_HEADER + zlib.compress(out.getvalue(), 6))
    adb(serial, "shell", "am", "force-stop", RA)
    confirmed(serial, ["restore", str(ab)], dev["confirm_tap"])
    for perm in ("READ_EXTERNAL_STORAGE", "WRITE_EXTERNAL_STORAGE"):
        adb(serial, "shell", "pm", "grant", RA, f"android.permission.{perm}", check=False)
    state["cores"] = cores


KEEP = ("systeminfo.txt", ".app")


def listing(cmd):
    out = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
    return dict((n, int(sz)) for sz, n in (l.split(" ", 1) for l in out.splitlines() if l))


def sync_roms(serial, dev):
    r = dev.get("roms")
    if not r:
        return
    host, src = r["src"].split(":", 1) if ":" in r["src"] and not r["src"].startswith("/") else (None, r["src"])
    on_src = (lambda cmd: ["ssh", host, cmd]) if host else (lambda cmd: ["sh", "-c", cmd])
    dst, old = dev["esde"]["roms"], dev["esde"]["roms"] + "-old"
    ren = r.get("rename", {})
    lib = listing(on_src(f"cd {shlex.quote(src)} && find . -type f ! -name '.*' -printf '%s %P\\n'")) if host else {
        str(f.relative_to(src)): f.stat().st_size for f in Path(src).rglob("*") if f.is_file() and not f.name.startswith(".")}
    lib = {f"{ren.get(k.split('/', 1)[0], k.split('/', 1)[0])}/{k.split('/', 1)[1]}": (k, sz) for k, sz in lib.items() if "/" in k}
    systems = sorted({k.split("/", 1)[0] for k in lib} | set(r.get("retire", [])))
    have = listing([*ADB, "-s", serial, "shell",
                    f"cd {dst} && for d in {' '.join(systems)}; do [ -d $d ] && find $d -type f -exec stat -c '%s %n' {{}} +; done; true"])
    stray = [f for f in have if f not in lib and not f.endswith(KEEP)]
    want = [f for f in lib if have.get(f) != lib[f][1]]
    print(f"  roms: {len(lib)} in library, {len(stray)} to {old}, {len(want)} to copy")
    if stray:
        script = "".join(f"mkdir -p {shlex.quote(os.path.dirname(f'{old}/{f}'))} && mv -f {shlex.quote(f'{dst}/{f}')} {shlex.quote(f'{old}/{f}')}\n" for f in stray)
        tmp = CACHE / "roms-mv.sh"
        tmp.write_text(script)
        subprocess.run([*ADB, "-s", serial, "push", str(tmp), "/data/local/tmp/roms-mv.sh"], check=True, capture_output=True)
        adb(serial, "shell", "sh", "/data/local/tmp/roms-mv.sh")
        adb(serial, "shell", f"for d in {' '.join(systems)}; do [ -d {dst}/$d ] && find {dst}/$d -mindepth 1 -depth -type d -exec rmdir {{}} + 2>/dev/null; done; true")
    stage = CACHE / "roms-stage"
    for system in sorted({f.split("/", 1)[0] for f in want}):
        files = [lib[f][0] for f in want if f.startswith(system + "/")]
        shutil.rmtree(stage, ignore_errors=True)
        stage.mkdir(parents=True)
        tar = subprocess.Popen(on_src(f"tar -C {shlex.quote(src)} -cf - -T -"), stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        untar = subprocess.Popen(["tar", "-C", str(stage), "-xf", "-"], stdin=tar.stdout)
        tar.stdout.close()
        tar.stdin.write("\n".join(files).encode() + b"\n")
        tar.stdin.close()
        if tar.wait() or untar.wait():
            sys.exit(f"copy of {system} from {r['src']} failed")
        print(f"  push {system}: {len(files)}")
        sysdir = stage / files[0].split("/", 1)[0]
        adb(serial, "shell", "mkdir", "-p", f"{dst}/{system}")
        for attempt in range(3):
            r = subprocess.run([*ADB, "-s", serial, "push", f"{sysdir}/.", f"{dst}/{system}/"], capture_output=True, text=True)
            if r.returncode == 0:
                break
            print(f"  push {system} failed, retrying: {(r.stderr or r.stdout).strip()[-200:]}")
        else:
            sys.exit(f"push {system} failed three times")
    shutil.rmtree(stage, ignore_errors=True)


def apply_retroarch(serial, dev):
    cfg = f"/storage/emulated/0/Android/data/{RA}/files/retroarch.cfg"
    kv = dev.get("retroarch", {}).get("cfg", {})
    if not kv:
        return
    adb(serial, "shell", "am", "force-stop", RA)
    script = "".join(
        f'if grep -q "^{k} = " {cfg}; then sed -i "s|^{k} = .*|{k} = \\"{v}\\"|" {cfg}; '
        f'else echo "{k} = \\"{v}\\"" >> {cfg}; fi; '
        for k, v in ((k, str(v).lower() if isinstance(v, bool) else v) for k, v in kv.items()))
    adb(serial, "shell", script)


def secret(env):
    return os.environ.get(env) or sys.exit(f"set ${env} (named in [esde.secrets])")


def apply_esde(serial, dev, apps):
    es = dev.get("esde")
    if not es:
        return
    adb(serial, "shell", "am", "force-stop", "org.es_de.frontend")
    roms, home = es["roms"], es["home"]
    for name, url in es.get("themes", {}).items():
        if adb(serial, "shell", f"test -d {home}/themes/{name} && echo y", check=False) == "y":
            continue
        src = CACHE / "themes" / name
        if not src.exists():
            print(f"  download theme {name}")
            z = zipfile.ZipFile(io.BytesIO(get(url, binary=True)))
            top = z.namelist()[0].split("/")[0]
            z.extractall(CACHE / "themes")
            (CACHE / "themes" / top).rename(src)
        print(f"  push theme {name}")
        subprocess.run([*ADB, "-s", serial, "push", str(src), f"{home}/themes/"], check=True, capture_output=True)
    for name, app in apps.items():
        if "esde" in app:
            system, label = app["esde"]
            adb(serial, "shell", f'mkdir -p "{roms}/{system}" && printf %s {app["pkg"]} > "{roms}/{system}/{label}.app"')
    for f in (ROOT / "esde").rglob("*.xml"):
        rel = f.relative_to(ROOT / "esde")
        subprocess.run([*ADB, "-s", serial, "push", str(f), f"{home}/{rel}"], check=True, capture_output=True)
    subprocess.run([*ADB, "-s", serial, "push", str(ROOT / "esde-emulators.sh"), "/data/local/tmp/"],
                   check=True, capture_output=True)
    adb(serial, "shell", "sh", "/data/local/tmp/esde-emulators.sh", home,
        *(f'"{s}={l}"' for s, l in es.get("emulators", {}).items()))
    sets = {**es.get("settings", {}), **{k: secret(v) for k, v in es.get("secrets", {}).items()}}
    for k, v in sets.items():
        v = str(v).lower() if isinstance(v, bool) else v
        v = re.sub(r"([|&\\])", r"\\\1", str(v).replace('"', "&quot;")).replace("'", "'\\''")
        adb(serial, "shell", f'sed -i \'s|name="{k}" value="[^"]*"|name="{k}" value="{v}"|\' {home}/settings/es_settings.xml')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("device")
    ap.add_argument("--serial", default=os.environ.get("ANDROID_SERIAL"))
    ap.add_argument("--only", choices=["fetch", "apps", "settings", "cores", "roms", "config"])
    a = ap.parse_args()

    dev = tomllib.loads((ROOT / "devices" / f"{a.device}.toml").read_text())
    dev["name"] = a.device
    apps = {n: x for n, x in tomllib.loads((ROOT / "apps.toml").read_text()).items()
            if n in dev.get("apps", [n]) and n not in dev.get("skip", [])}
    serial = a.serial or dev.get("serial") or sys.exit("no --serial")
    if "SDCARD-ID" in json.dumps(dev):
        sys.exit(f"devices/{a.device}.toml: replace SDCARD-ID with the SD card id (adb shell ls /storage)")

    print(f"{a.device}: {len(apps)} apps")
    apks = {n: p for n, x in apps.items() if (p := fetch(n, x))} if a.only in (None, "fetch", "apps") else {}
    if a.only == "fetch":
        return
    state_file = CACHE / f"installed-{a.device}.json"
    state = json.loads(state_file.read_text()) if state_file.exists() else {}
    if a.only in (None, "apps"):
        for n, apk in apks.items():
            install(serial, n, apk, state)
            state_file.write_text(json.dumps(state, indent=1))
    if a.only in (None, "settings"):
        apply_settings(serial, dev, apps)
    if a.only in (None, "cores"):
        install_cores(serial, dev, state)
        state_file.write_text(json.dumps(state, indent=1))
    if a.only in (None, "roms"):
        sync_roms(serial, dev)
    if a.only in (None, "config"):
        apply_retroarch(serial, dev)
        apply_esde(serial, dev, apps)
    print("done")


if __name__ == "__main__":
    main()

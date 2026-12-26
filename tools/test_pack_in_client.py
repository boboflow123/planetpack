#!/usr/bin/env python3
"""Start a real vanilla client headlessly with a resource pack and print the reload result.
Usage: run.py <version> <pack.zip> [seconds]"""
import json, os, re, shutil, subprocess, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path.home() / "mcrun"
ver, pack = sys.argv[1], Path(sys.argv[2]).resolve()
limit = int(sys.argv[3]) if len(sys.argv) > 3 else 150

def get(url):
    return urllib.request.urlopen(url, timeout=60).read()

def fetch(url, dest):
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_name(dest.name + ".part")
        tmp.write_bytes(get(url))
        tmp.rename(dest)
    return dest

manifest = json.loads(get("https://piston-meta.mojang.com/mc/game/version_manifest_v2.json"))
meta = json.loads(get(next(v["url"] for v in manifest["versions"] if v["id"] == ver)))

def allowed(lib):
    ok = not lib.get("rules")
    for r in lib.get("rules", []):
        if r.get("os", {}).get("name", "linux") == "linux" and "arch" not in r.get("os", {}):
            ok = r["action"] == "allow"
    return ok

cp = [fetch(meta["downloads"]["client"]["url"], ROOT / "clients" / f"{ver}.jar")]
for lib in meta["libraries"]:
    art = lib.get("downloads", {}).get("artifact")
    if art and allowed(lib):
        cp.append(fetch(art["url"], ROOT / "libraries" / art["path"]))

ai = meta["assetIndex"]
assets = ROOT / "assets"
index = json.loads(fetch(ai["url"], assets / "indexes" / f"{ai['id']}.json").read_text())
want = {o["hash"] for n, o in index["objects"].items() if not n.endswith(".ogg")}
with ThreadPoolExecutor(16) as ex:
    list(ex.map(lambda h: fetch(f"https://resources.download.minecraft.net/{h[:2]}/{h}", assets / "objects" / h[:2] / h), want))

game = ROOT / "game" / ver
shutil.rmtree(game, ignore_errors=True)
(game / "resourcepacks").mkdir(parents=True)
shutil.copy(pack, game / "resourcepacks" / "test.zip")
(game / "options.txt").write_text(
    'resourcePacks:["vanilla","file/test.zip"]\nincompatibleResourcePacks:[]\n'
    "onboardAccessibility:false\nskipMultiplayerWarning:true\nsoundCategory_master:0.0\n"
    "preferredGraphicsBackend:\"opengl\"\nnarrator:0\n")

major = meta["javaVersion"]["majorVersion"]
java = "/usr/lib/jvm/java-25-openjdk-amd64/bin/java" if major > 21 else "/usr/lib/jvm/java-21-openjdk-amd64/bin/java"
cmd = ["xvfb-run", "-a", "-s", "-screen 0 1280x720x24", java, "-Xmx3G",
       f"-Djava.library.path={game/'natives'}", "-cp", ":".join(map(str, cp)), meta["mainClass"],
       "--username", "tester", "--version", ver, "--gameDir", str(game), "--assetsDir", str(assets),
       "--assetIndex", ai["id"], "--uuid", "0" * 32, "--accessToken", "0", "--versionType", "release"]
env = dict(os.environ, XDG_RUNTIME_DIR="/tmp", SDL_VIDEO_FORCE_EGL="1")
log = game / "client-output.txt"
proc = subprocess.Popen(cmd, stdout=log.open("w"), stderr=subprocess.STDOUT, cwd=game, env=env, start_new_session=True)
start = time.time()
done_at = None
while time.time() - start < limit and proc.poll() is None:
    time.sleep(3)
    text = log.read_text(errors="replace")
    # the final GUI atlas / sound engine lines appear once the reload has finished
    if done_at is None and re.search(r"Sound engine started|OpenAL initialized|Error loading OpenAL|Failed to open OpenAL|Caught error loading resourcepacks|Resource reload failed", text):
        done_at = time.time()
    if done_at and time.time() - done_at > 20:
        break
try:
    os.killpg(proc.pid, 9)
except ProcessLookupError:
    pass
text = log.read_text(errors="replace")
failed = bool(re.search(r"removing all assigned resourcepacks|Caught error loading resourcepacks|Resource reload failed", text))
print(f"== {ver}: {'FAILED' if failed else 'no reload failure'} (finished={done_at is not None}, exit={proc.poll()})")
print("loaded packs:", re.findall(r"Reloading ResourceManager: (.*)", text)[:3])
bad = [l for l in text.splitlines() if re.search(r"ERROR|Couldn't compile|shader|pipeline|Exception|removing all", l, re.I)]
print("\n".join(l[:300] for l in bad[:25]))

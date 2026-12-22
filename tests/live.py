"""Everything the add-on asks YouTube for, for real, without an account:
python3 tests/live.py <built add-on folder>. Needs the internet."""
import json
import os
import subprocess
import sys
import tempfile

work = tempfile.mkdtemp()
env = {k: v for k, v in os.environ.items() if k != "RAAG_LOGIN"}
p = subprocess.Popen([os.path.join(sys.argv[1], "run")], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
                     env=dict(env, RAAG_CACHE_DIR=os.path.join(work, "cache")))
bad = 0


def ask(cmd, arg, right, show=lambda d: ""):
    global bad
    p.stdin.write(json.dumps({"id": 1, "cmd": cmd, "arg": arg}) + "\n")
    p.stdin.flush()
    a = json.loads(p.stdout.readline())
    ok = a["ok"] and bool(right(a["data"]))
    bad += not ok
    print("ok  " if ok else "FAIL", cmd, show(a["data"]) if ok else json.dumps(a)[:300], flush=True)
    return a.get("data")


found = ask("search", "kevin macleod carefree", lambda d: d["songs"] and d["artists"], lambda d: f"{len(d['songs'])} songs, {len(d['albums'])} albums")
song = next(s for s in found["songs"] if "MacLeod" in " ".join(s["artists"]))  # his music is CC BY
thumbs = [x["thumb"] for x in found["songs"] + found["albums"] + found["artists"] if x.get("thumb")][:8]
ask("covers", {"thumbs": thumbs + ["https://example.com/x.jpg"], "dir": work}, lambda d: len(d) == len(set(thumbs)), lambda d: f"{len(d)} pictures")
if found["albums"]:
    ask("album", found["albums"][0]["browseId"], lambda d: d["tracks"], lambda d: f"{len(d['tracks'])} songs")
ask("artist", found["artists"][0]["browseId"], lambda d: d["songs"], lambda d: d["name"])
ask("artist_photo", "Kevin MacLeod", lambda d: d["artists"])
ask("lyrics", {"videoId": None, "title": "Bohemian Rhapsody", "artist": "Queen", "duration": 354}, lambda d: d and d["lrc"], lambda d: f"timed: {d['synced']}")
ask("fetch", {"videoId": song["videoId"], "dir": work}, lambda d: os.path.getsize(d["path"]) > 100_000, lambda d: os.path.basename(d["path"]))
ask("download", {"videoId": song["videoId"], "dir": work, "lyrics": False}, lambda d: d["title"] and os.path.getsize(d["path"]) > 100_000, lambda d: f"{d['title']}, {d['album']}")
ask("version", None, lambda d: d["version"], lambda d: d["version"])
p.stdin.close()
p.wait(5)
sys.exit(bad > 0)

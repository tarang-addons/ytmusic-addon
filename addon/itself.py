"""The add-on's own updates: the newest release on GitHub, only when asked.

A release has ytmusic-<version>.tar.gz and SHA256SUMS. The download is checked,
unpacked beside the add-on, tried out, and only then swapped in. The one it
replaces waits in "previous", so Go Back can bring it back."""

import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import tarfile
import tempfile
import urllib.error
import urllib.request

LATEST = "https://api.github.com/repos/tarang-addons/ytmusic-addon/releases/latest"
FILES = "https://github.com/tarang-addons/ytmusic-addon/releases/download/"
# Where GitHub keeps the files themselves.
HOSTS = ("https://api.github.com/", "https://github.com/", "https://release-assets.githubusercontent.com/",
         "https://objects.githubusercontent.com/")
LARGEST = 60 * 1024 * 1024
VERSION = re.compile(r"[0-9]+(\.[0-9]+)+")
# Yours: these move along to the new version.
MINE = ("cookies.txt", "settings.json", "updates")


def key(version):
    return tuple(int(n) for n in version.split("."))


def version_of(folder):
    try:
        with open(os.path.join(folder, "VERSION")) as f:
            found = f.read().strip()
    except OSError:
        return "0.0"
    return found if VERSION.fullmatch(found) else "0.0"


def get(url):
    ask = urllib.request.Request(url, headers={"User-Agent": "ytmusic-addon"})
    with urllib.request.urlopen(ask, timeout=30) as r:
        if not r.geturl().startswith(HOSTS):
            raise ValueError("GitHub sent the download elsewhere")
        data = r.read(LARGEST + 1)
    if len(data) > LARGEST:
        raise ValueError("the download is far too big")
    return data


def newer(folder):
    """The newest release's version, if it's newer than the one in folder."""
    try:
        tag = json.loads(get(LATEST)).get("tag_name") or ""
    except urllib.error.HTTPError as e:
        if e.code == 404:  # nothing released yet
            return None
        raise
    version = tag.removeprefix("v")
    if not VERSION.fullmatch(version):
        raise ValueError("the newest release has an odd version number")
    return version if key(version) > key(version_of(folder)) else None


def unpack(data, to):
    """The add-on's folder out of the release, as plain files only."""
    top = "ytmusic/"
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as t:
        for entry in t:
            if not entry.name.startswith(top) or entry.isdir():
                continue
            name = entry.name[len(top):]
            if not entry.isfile() or not name or ".." in name.split("/") or name.startswith("/"):
                raise ValueError("something in the download doesn't belong there")
            path = os.path.join(to, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as f:
                shutil.copyfileobj(t.extractfile(entry), f)
            os.chmod(path, 0o755 if entry.mode & 0o100 else 0o644)


def works(folder, version):
    """It says who it is when started, and is made for the same Raag."""
    def protocol(where):
        with open(os.path.join(where, "addon.json")) as f:
            return json.load(f)["protocol"]

    if version_of(folder) != version:
        raise ValueError("the download isn't the version it says it is")
    if protocol(folder) != protocol(os.path.dirname(os.path.realpath(__file__))):
        raise ValueError(f"version {version} needs another version of Raag")
    env = {k: v for k, v in os.environ.items() if k != "RAAG_LOGIN"}
    with tempfile.TemporaryDirectory() as cache:
        tried = subprocess.run([os.path.join(folder, "run")], input='{"id": 1, "cmd": "version"}\n', text=True,
                               capture_output=True, timeout=60, env=dict(env, RAAG_CACHE_DIR=cache))
    try:
        fine = json.loads(tried.stdout)["ok"]
    except (ValueError, KeyError):
        fine = False
    if not fine:
        raise ValueError(f"version {version} doesn't run here, so this one stays")


def bring_mine(old, new):
    for name in MINE:
        a, b = os.path.join(old, name), os.path.join(new, name)
        if os.path.isdir(a):
            shutil.rmtree(b, ignore_errors=True)
            shutil.copytree(a, b)
        elif os.path.isfile(a):
            shutil.copy2(a, b)


def swap(folder, new):
    """new becomes folder; what was there is returned. If the second step
    fails, the first is undone."""
    aside = tempfile.mkdtemp(dir=os.path.dirname(folder), prefix=".ytmusic-")
    old = os.path.join(aside, "old")
    os.rename(folder, old)
    try:
        os.rename(new, folder)
    except OSError:
        os.rename(old, folder)
        os.rmdir(aside)
        raise
    return old


def update(folder):
    """Put the newest release in folder's place. Returns its version, or None
    when this is the newest."""
    version = newer(folder)
    if not version:
        return None
    name = f"ytmusic-{version}.tar.gz"
    sums = get(f"{FILES}v{version}/SHA256SUMS").decode()
    right = next((s for s, f in (line.split()[:2] for line in sums.splitlines() if len(line.split()) > 1)
                  if f.lstrip("*") == name), None)
    data = get(f"{FILES}v{version}/{name}")
    if not right or hashlib.sha256(data).hexdigest() != right:
        raise ValueError("the download doesn't match its checksum")
    beside = tempfile.mkdtemp(dir=os.path.dirname(folder), prefix=".ytmusic-")
    try:
        new = os.path.join(beside, "ytmusic")
        unpack(data, new)
        works(new, version)
        bring_mine(folder, new)
        old = swap(folder, new)
        shutil.rmtree(os.path.join(old, "previous"), ignore_errors=True)
        os.rename(old, os.path.join(folder, "previous"))
        os.rmdir(os.path.dirname(old))
    finally:
        shutil.rmtree(beside, ignore_errors=True)
    return version


def has_previous(folder):
    return os.path.isfile(os.path.join(folder, "previous", "addon.json"))


def go_back(folder):
    """The version before this one, with what's yours as it is now."""
    before = os.path.join(folder, "previous")
    bring_mine(folder, before)
    beside = tempfile.mkdtemp(dir=os.path.dirname(folder), prefix=".ytmusic-")
    try:
        new = os.path.join(beside, "ytmusic")
        os.rename(before, new)
        old = swap(folder, new)
        shutil.rmtree(os.path.dirname(old), ignore_errors=True)
    finally:
        shutil.rmtree(beside, ignore_errors=True)

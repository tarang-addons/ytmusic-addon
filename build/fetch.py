#!/usr/bin/env python3
"""Fetch and build what the add-on brings along:

    fetch.py <folder>

makes <folder>/python (yt-dlp, ytmusicapi and theirs) and <folder>/bin/qjs.
What to fetch, and the checksums, are in python.json and quickjs.json."""

import hashlib
import io
import json
import pathlib
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.request
import zipfile

HERE = pathlib.Path(__file__).resolve().parent


def sources(name):
    return json.loads((HERE / name).read_text())["sources"]


def fetch(source):
    for attempt in range(4):
        try:
            with urllib.request.urlopen(source["url"], timeout=60) as r:
                data = r.read()
            break
        except OSError as e:
            if attempt == 3:
                sys.exit(f"Can't download {source['url']}: {e}")
            time.sleep(3 * (attempt + 1))
    if hashlib.sha256(data).hexdigest() != source["sha256"]:
        sys.exit(f"{source['url']} isn't the file it should be: wrong checksum")
    return data


def main(dest):
    python = dest / "python"
    python.mkdir(parents=True)
    for source in sources("python.json"):
        name = source["url"].rsplit("/", 1)[1]
        # Pure Python only: it has to run on whatever Python is there.
        if not name.endswith("-none-any.whl"):
            sys.exit(f"{name} is made for one kind of computer")
        with zipfile.ZipFile(io.BytesIO(fetch(source))) as z:
            z.extractall(python)
    # Command-line programs and manual pages, which are no use here.
    for extra in python.glob("*.data"):
        shutil.rmtree(extra)

    (source,) = sources("quickjs.json")
    with tempfile.TemporaryDirectory() as work:
        with tarfile.open(fileobj=io.BytesIO(fetch(source))) as t:
            # (Older Pythons have no filter; the checksum already vouches for it.)
            t.extractall(work, **({"filter": "data"} if hasattr(tarfile, "data_filter") else {}))
        (code,) = pathlib.Path(work).iterdir()
        build = pathlib.Path(work) / "build"
        subprocess.run(["cmake", "-S", code, "-B", build, "-DCMAKE_BUILD_TYPE=Release", "-DBUILD_SHARED_LIBS=OFF"],
                       check=True, stdout=subprocess.DEVNULL)
        subprocess.run(["cmake", "--build", build, "--target", "qjs_exe", "-j4"], check=True, stdout=subprocess.DEVNULL)
        (dest / "bin").mkdir()
        shutil.copy(build / "qjs", dest / "bin/qjs")
        shutil.copy(code / "LICENSE", dest / "bin/LICENSE-quickjs")
    subprocess.run(["strip", dest / "bin/qjs"], check=True)


main(pathlib.Path(sys.argv[1]))

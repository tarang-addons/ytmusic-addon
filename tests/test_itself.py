"""Updating the add-on itself, with a made-up GitHub."""

import hashlib
import io
import json
import os
import sys
import tarfile
import tempfile
import unittest
import urllib.error
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../addon"))
import itself  # noqa: E402

RUN = "#!/bin/sh\nread -r line; echo '{\"id\": 1, \"ok\": true, \"data\": {}}'\n"


def folder(at, version, run=RUN, protocol=1):
    os.makedirs(at)
    for name, text in (("VERSION", version), ("run", run), ("addon.json", json.dumps({"protocol": protocol}))):
        with open(os.path.join(at, name), "w") as f:
            f.write(text)
    os.chmod(os.path.join(at, "run"), 0o755)


def packed(version, extra=None, **how):
    with tempfile.TemporaryDirectory() as work:
        folder(os.path.join(work, "a"), version, **how)
        data = io.BytesIO()
        with tarfile.open(fileobj=data, mode="w:gz") as t:
            t.add(os.path.join(work, "a"), "ytmusic")
            if extra:
                t.addfile(extra)
        return data.getvalue()


class Itself(unittest.TestCase):
    def setUp(self):
        self.addons = tempfile.TemporaryDirectory()
        self.addCleanup(self.addons.cleanup)
        self.here = os.path.join(self.addons.name, "ytmusic")
        folder(self.here, "0.1.0")
        with open(os.path.join(self.here, "cookies.txt"), "w") as f:
            f.write("mine")
        os.chmod(os.path.join(self.here, "cookies.txt"), 0o600)

    def github(self, version, data=b"", right=None):
        def get(url):
            if url == itself.LATEST:
                return json.dumps({"tag_name": "v" + version}).encode()
            if url.endswith("SHA256SUMS"):
                return f"{right or hashlib.sha256(data).hexdigest()}  ytmusic-{version}.tar.gz\n".encode()
            return data
        return mock.patch.object(itself, "get", get)

    def read(self, path):
        with open(path) as f:
            return f.read()

    def untouched(self):
        self.assertEqual(itself.version_of(self.here), "0.1.0")
        self.assertEqual(os.listdir(self.addons.name), ["ytmusic"])

    def test_a_new_release_is_used_and_can_be_undone(self):
        with self.github("0.2.0", packed("0.2.0")):
            self.assertEqual(itself.newer(self.here), "0.2.0")
            self.assertEqual(itself.update(self.here), "0.2.0")
            self.assertIsNone(itself.update(self.here))
        self.assertEqual(itself.version_of(self.here), "0.2.0")
        cookies = os.path.join(self.here, "cookies.txt")
        self.assertEqual(self.read(cookies), "mine")
        self.assertEqual(os.stat(cookies).st_mode & 0o777, 0o600)
        self.assertTrue(itself.has_previous(self.here))
        itself.go_back(self.here)
        self.assertFalse(itself.has_previous(self.here))
        self.assertEqual(self.read(cookies), "mine")
        self.untouched()

    def test_only_one_old_version_is_kept(self):
        for version in ("0.2.0", "0.10.0"):
            with self.github(version, packed(version)):
                self.assertEqual(itself.update(self.here), version)
        self.assertEqual(itself.version_of(os.path.join(self.here, "previous")), "0.2.0")
        self.assertFalse(os.path.exists(os.path.join(self.here, "previous", "previous")))

    def test_a_bad_download_changes_nothing(self):
        link = tarfile.TarInfo("ytmusic/link")
        link.type, link.linkname = tarfile.SYMTYPE, "/etc/passwd"
        climbs = tarfile.TarInfo("ytmusic/../../up")
        for why, data, right in (
            ("checksum", packed("0.2.0"), "0" * 64),
            ("doesn't run", packed("0.2.0", run="#!/bin/sh\nexit 1\n"), None),
            ("another version of Raag", packed("0.2.0", protocol=2), None),
            ("belong", packed("0.2.0", extra=link), None),
            ("belong", packed("0.2.0", extra=climbs), None),
        ):
            with self.subTest(why), self.github("0.2.0", data, right), self.assertRaisesRegex(ValueError, why):
                itself.update(self.here)
            self.untouched()

    def test_nothing_newer_and_nothing_released(self):
        with self.github("0.1.0"):
            self.assertIsNone(itself.newer(self.here))
        none = urllib.error.HTTPError(itself.LATEST, 404, "Not Found", {}, None)
        with mock.patch.object(itself, "get", side_effect=none):
            self.assertIsNone(itself.newer(self.here))


if __name__ == "__main__":
    unittest.main()

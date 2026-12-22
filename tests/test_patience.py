"""Songs YouTube refuses now and then. Needs ./build.sh first."""

import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../dist/ytmusic"))
import helper  # noqa: E402

REFUSED = helper.yt_dlp.utils.DownloadError("HTTP Error 403: Forbidden")


@mock.patch.object(helper.time, "sleep")
@mock.patch.object(helper, "clear_partial")
class Patience(unittest.TestCase):
    def test_a_song_refused_twice_still_comes(self, _clear, _sleep):
        get = mock.Mock(side_effect=[REFUSED, REFUSED, "song"])
        self.assertEqual(helper.patiently({}, "x", get), "song")

    def test_it_gives_up_with_a_plain_sentence(self, _clear, _sleep):
        get = mock.Mock(side_effect=REFUSED)
        with self.assertRaisesRegex(RuntimeError, "refused this song just now"):
            helper.patiently({}, "x", get)
        self.assertEqual(get.call_count, 3)

    def test_other_troubles_are_told_at_once(self, _clear, _sleep):
        get = mock.Mock(side_effect=helper.yt_dlp.utils.DownloadError("Video unavailable"))
        with self.assertRaises(helper.yt_dlp.utils.DownloadError):
            helper.patiently({}, "x", get)
        self.assertEqual(get.call_count, 1)


if __name__ == "__main__":
    unittest.main()

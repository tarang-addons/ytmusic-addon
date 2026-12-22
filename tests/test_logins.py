"""python3 -m unittest discover tests"""
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "addon"))
import logins


def cookie(domain, name):
    return f"{domain}\tTRUE\t/\tTRUE\t1900000000\t{name}\tv"


class Logins(unittest.TestCase):
    def test_every_browser_install_with_a_login(self):
        with tempfile.TemporaryDirectory() as home:
            def touch(p):
                p = pathlib.Path(home, p)
                p.parent.mkdir(parents=True, exist_ok=True)
                p.touch()
            touch(".var/app/com.brave.Browser/config/BraveSoftware/Brave-Browser/Default/Cookies")
            touch(".var/app/io.gitlab.librewolf-community/config/librewolf/librewolf/abc.default-release/cookies.sqlite")
            touch(".mozilla/firefox/xyz.default/cookies.sqlite")
            touch("snap/firefox/common/.mozilla/firefox/q.default/cookies.sqlite")
            touch(".config/google-chrome/Default/Network/Cookies")
            # A leftover folder without a login isn't listed.
            pathlib.Path(home, ".config/vivaldi/Default").mkdir(parents=True)
            found = [(b["key"], b["id"], b["name"]) for b in logins.browsers(home)]
            self.assertEqual(found, [
                ("brave-flatpak", "brave", "Brave"),
                ("chrome", "chrome", "Google Chrome"),
                ("firefox", "firefox", "Firefox"),
                ("firefox-snap", "firefox", "Firefox (Snap)"),
                ("librewolf-flatpak", "firefox", "LibreWolf"),
            ])
            none = str(pathlib.Path(home, "no"))
            self.assertEqual(logins.pick("", home, none)["key"], "brave-flatpak")
            self.assertEqual(logins.pick("chrome", home, none)["key"], "chrome")
            # A chosen browser that's gone isn't swapped for another account.
            self.assertIsNone(logins.pick("edge", home, none))

    def test_cookies_files_keep_only_a_youtube_login(self):
        text = "\r\n".join(["# Netscape HTTP Cookie File", "# a comment", "",
                            cookie(".youtube.com", "__Secure-3PAPISID"), cookie(".google.com", "SID"),
                            "#HttpOnly_" + cookie(".youtube.com", "LOGIN_INFO"), cookie("music.youtube.com", "PREF")])
        kept = logins.youtube_only(text)
        self.assertEqual(len(kept.splitlines()), 4)
        self.assertNotIn("google.com", kept)
        self.assertNotIn("\r", kept)
        for bad in ("hello\nworld", cookie(".youtube.com", "PREF"), cookie(".notyoutube.com", "__Secure-3PAPISID"),
                    cookie(".youtube.com", "SAPISID")):
            with self.assertRaises(ValueError):
                logins.youtube_only(bad)


if __name__ == "__main__":
    unittest.main()

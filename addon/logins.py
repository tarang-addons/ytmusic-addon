"""The logins this add-on can use: browsers installed for this person (as a
package, a Flatpak or a Snap) that have cookies, and a cookies file.

Each is {"key", "name", "id", "root"}: what Raag saves, what people see,
yt-dlp's name for the browser and its user data folder. Chromium-based
browsers have to be ones yt-dlp can decrypt the cookies of; any Firefox-based
one works, its cookies aren't encrypted. Tor and Mullvad Browser keep no
logins, so they aren't here."""

import os
import pathlib

N, F, S = ("", ""), ("-flatpak", " (Flatpak)"), ("-snap", " (Snap)")

KNOWN = [
    ("brave", "brave", "Brave", [
        (N, ".config/BraveSoftware/Brave-Browser"),
        (F, ".var/app/com.brave.Browser/config/BraveSoftware/Brave-Browser"),
        (S, "snap/brave/current/.config/BraveSoftware/Brave-Browser")]),
    ("chrome", "chrome", "Google Chrome", [
        (N, ".config/google-chrome"), (N, ".config/google-chrome-beta"), (N, ".config/google-chrome-unstable"),
        (F, ".var/app/com.google.Chrome/config/google-chrome")]),
    ("chromium", "chromium", "Chromium", [
        (N, ".config/chromium"),
        (F, ".var/app/org.chromium.Chromium/config/chromium"),
        (F, ".var/app/io.github.ungoogled_software.ungoogled_chromium/config/chromium"),
        (S, "snap/chromium/common/chromium")]),
    ("edge", "edge", "Microsoft Edge", [
        (N, ".config/microsoft-edge"), (N, ".config/microsoft-edge-beta"),
        (F, ".var/app/com.microsoft.Edge/config/microsoft-edge")]),
    ("vivaldi", "vivaldi", "Vivaldi", [
        (N, ".config/vivaldi"), (F, ".var/app/com.vivaldi.Vivaldi/config/vivaldi")]),
    ("opera", "opera", "Opera", [
        (N, ".config/opera"), (F, ".var/app/com.opera.Opera/config/opera"),
        (S, "snap/opera/current/.config/opera")]),
    ("whale", "whale", "Naver Whale", [(N, ".config/naver-whale")]),
    ("firefox", "firefox", "Firefox", [
        (N, ".config/mozilla/firefox"), (N, ".mozilla/firefox"),
        (F, ".var/app/org.mozilla.firefox/config/mozilla/firefox"),
        (F, ".var/app/org.mozilla.firefox/.mozilla/firefox"),
        (S, "snap/firefox/common/.mozilla/firefox")]),
    ("librewolf", "firefox", "LibreWolf", [
        (N, ".config/librewolf/librewolf"), (N, ".librewolf"),
        (F, ".var/app/io.gitlab.librewolf-community/config/librewolf/librewolf"),
        (F, ".var/app/io.gitlab.librewolf-community/.librewolf")]),
    ("zen", "firefox", "Zen", [
        (N, ".config/zen"), (N, ".zen"),
        (F, ".var/app/app.zen_browser.zen/config/zen"), (F, ".var/app/app.zen_browser.zen/.zen")]),
    ("floorp", "firefox", "Floorp", [(N, ".floorp"), (F, ".var/app/one.ablaze.floorp/.floorp")]),
    ("waterfox", "firefox", "Waterfox", [
        (N, ".waterfox"), (F, ".var/app/net.waterfox.waterfox/.waterfox")]),
]


def has_cookies(root, engine):
    """Where yt-dlp looks inside a folder: Chromium's "Default/Cookies" or
    "Default/Network/Cookies", Firefox's "<profile>/cookies.sqlite"."""
    name = "cookies.sqlite" if engine == "firefox" else "Cookies"
    for folder, dirs, files in os.walk(root):
        if name in files:
            return True
        if len(pathlib.Path(folder).relative_to(root).parts) >= 2:
            dirs.clear()
    return False


def browsers(home):
    out = []
    for key, engine, name, places in KNOWN:
        found = {}
        for kind, place in places:
            root = os.path.join(home, place)
            # One folder per kind of install: the first one in use.
            if kind not in found and has_cookies(root, engine):
                found[kind] = root
        for (suffix, label), root in found.items():
            shown = name + label if len(found) > 1 else name
            out.append({"key": key + suffix, "name": shown, "id": engine, "root": root})
    return out


def every(home, cookies_file):
    out = browsers(home)
    if os.path.isfile(cookies_file):
        out.append({"key": "cookies-file", "name": "Cookies File", "id": "file", "root": cookies_file})
    return out


def pick(key, home, cookies_file):
    """The login Raag asks for, or the first one there is. Nothing else
    stands in for a chosen one that's gone."""
    all_of_them = every(home, cookies_file)
    if not key:
        return all_of_them[0] if all_of_them else None
    return next((x for x in all_of_them if x["key"] == key), None)


def youtube_only(text):
    """The youtube.com lines of an exported cookies.txt (Netscape format),
    which have to hold a login."""
    kept, login = ["# Netscape HTTP Cookie File"], False
    for line in text.splitlines():
        # "#HttpOnly_" marks a cookie, not a comment.
        fields = line.removeprefix("#HttpOnly_").split("\t")
        if len(fields) != 7 or fields[0].startswith("#"):
            continue
        domain = fields[0].lstrip(".")
        if domain != "youtube.com" and not domain.endswith(".youtube.com"):
            continue
        # ytmusicapi signs requests with this one; without it, no login.
        login = login or fields[5] == "__Secure-3PAPISID"
        kept.append(line)
    if len(kept) == 1:
        raise ValueError("this isn't a cookies.txt file with YouTube cookies")
    if not login:
        raise ValueError("these cookies hold no YouTube login: export them while signed in to music.youtube.com")
    return "\n".join(kept) + "\n"

# YouTube Music add-on

An unofficial add-on for the [Raag](https://github.com/taara-apps/raag) music
player: search YouTube Music, play it, and keep what you're allowed to keep.
It is its own project. It isn't part of Raag, and Raag doesn't come with it.

## Disclaimer

> [!IMPORTANT]
> **This add-on is not affiliated with YouTube.** It is an independent project, not
> made, endorsed or supported by YouTube or Google. "YouTube" and "YouTube
> Music" are trademarks of Google LLC, named here only to say what the feature
> connects to.

- **It goes against YouTube's Terms of Service.** They don't allow downloading,
  or playing through unofficial apps like this one, without YouTube's
  permission. If you sign in, YouTube could limit or close your account.
- **The music belongs to the people who made it.** It gives you no rights to
  any song. Only download what you're allowed to, such as your own uploads,
  music in the public domain, or songs whose licence or owner permits it. Don't
  share or sell the files.
- **The law depends on where you live.** Streaming or downloading this way may
  be against it. Checking that, and what you do with the feature, is up to you.
- **It hosts no music,** and has no server. Your computer connects to YouTube
  directly.
- **It may stop working at any time,** whenever YouTube changes something. It comes
  with [no warranty](#licence).

If you enjoy an artist, buy their music or go and see them play.

This is a plain explanation, not legal advice.

## Install

1. Download [the add-on](https://github.com/tarang-addons/ytmusic-addon/releases/latest):
   the file called `ytmusic-<version>.tar.gz`. Leave it packed.
2. In [Raag](https://github.com/taara-apps/raag/releases/latest) 0.4 or later, open
   Preferences → Online and press **Install From File…**
3. Choose the file. That's it.

**Remove**, in the same place, takes it out again. It needs Python 3.10 or later,
which the Flatpak has and nearly every distro does; everything else is inside.

## Signing in

You don't have to. Signed in, you get your likes and playlists, and downloads
at the quality your plan has. In Raag, turn on "Sign in with your account" and
choose the browser you're signed in to music.youtube.com with: Firefox or one
built on it (LibreWolf, Zen, Floorp, Waterfox), or Brave, Chrome, Chromium,
Edge, Opera, Vivaldi or Whale. The login is read when needed, kept in memory
and sent only to YouTube.

**With Raag's Flatpak** the add-on can't see your browsers, because Raag can't.
Export a `cookies.txt` from music.youtube.com with a browser extension while
signed in, then choose it with "Sign in with a file" in the same place.

Only YouTube's cookies are kept, in the add-on's folder, readable only by you.
Treat that file like a password.

Chromium-based browsers also need PyGObject and libsecret for their keyring
(Fedora: `python3-gobject-base libsecret`, Debian and Ubuntu: `python3-gi
gir1.2-secret-1`). Square covers on downloads need Pillow or `ffmpeg`.

## When songs stop loading

YouTube refuses a song now and then for no good reason; the add-on asks up to
three times before it gives up. If it keeps happening, YouTube has probably
changed something: update.

## Updating

In Raag, press **Check for Updates** in Preferences → Online. It asks GitHub for
a newer version of this add-on and pypi.org for a newer yt-dlp, and says what it
found. Only when you then press **Update** does it download anything. Each file is
checked against its checksum and tried out before it's used, and your sign-in and
settings stay. **Go Back** returns to the version before. It never checks by
itself.

If songs still don't load, put `{"fast": false}` in a file called
`settings.json` in the add-on's folder.

## Coming from Raag 0.3

YouTube Music was part of Raag up to 0.3.2. Songs you downloaded then stay
where they are, and this add-on recognises them. You have to sign in
again, if you were.
`youtube-env` and `youtube-tools` in `~/.local/share/raag` are no longer used
and can be deleted.

## What's inside

| What | Licence |
| --- | --- |
| [yt-dlp](https://github.com/yt-dlp/yt-dlp), yt-dlp-ejs | Unlicense (and MIT, ISC for parts of the solver) |
| [ytmusicapi](https://github.com/sigma67/ytmusicapi) | MIT |
| [QuickJS-ng](https://github.com/quickjs-ng/quickjs) | MIT |
| [mutagen](https://github.com/quodlibet/mutagen) | GPL-2.0-or-later |
| requests, urllib3, idna, charset-normalizer, certifi | Apache-2.0, MIT, BSD-3-Clause, MIT, MPL-2.0 |

Versions and checksums are in `build/python.json` and `build/quickjs.json`;
`./build.sh` puts it all together (it needs podman), and `./release.sh 0.2.0`
tests, tags and publishes a version, which everybody's Check for Updates then
finds. `python3 -m unittest
discover tests` runs the tests after a build, and `python3 tests/live.py
dist/ytmusic` tries the real thing without an account. How Raag talks to an add-on is in Raag's
`docs/addons.md`.

## Licence

GPL-3.0-or-later, see [COPYING](COPYING). The code began as part of Raag.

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

You need Raag 0.4 or later, opened at least once. Unpack
`ytmusic-<version>.tar.gz`, then in its folder:

```sh
./install.sh
```

Turn it on in Raag under Preferences → Online (and turn Work Offline off).
`./install.sh --remove` takes it out again. It needs Python 3.10 or later,
which nearly every distro has; everything else is inside.

## Signing in

You don't have to. Signed in, you get your likes and playlists, and downloads
at the quality your plan has. In Raag, turn on "Sign in with your account" and
choose the browser you're signed in to music.youtube.com with: Firefox or one
built on it (LibreWolf, Zen, Floorp, Waterfox), or Brave, Chrome, Chromium,
Edge, Opera, Vivaldi or Whale. The login is read when needed, kept in memory
and sent only to YouTube.

**With Raag's Flatpak** the add-on can't see your browsers, because Raag can't.
Export a `cookies.txt` from music.youtube.com with a browser extension while
signed in, then:

```sh
./install.sh --cookies ~/Downloads/cookies.txt
```

Only YouTube's cookies are kept, in the add-on's folder, readable only by you.
Treat that file like a password.

Chromium-based browsers also need PyGObject and libsecret for their keyring
(Fedora: `python3-gobject-base libsecret`, Debian and Ubuntu: `python3-gi
gir1.2-secret-1`). Square covers on downloads need Pillow or `ffmpeg`.

## When songs stop loading

YouTube refuses a song now and then for no good reason; the add-on asks up to
three times before it gives up. If it keeps happening, YouTube has probably
changed something. Press **Update** in Preferences → Online: it downloads
the newest yt-dlp from pypi.org, checks it against PyPI's checksums, tries it
out and uses it. **Go Back** returns to the one that came with the add-on. If
that doesn't help, put `{"fast": false}` in a file called `settings.json` in
the add-on's folder.

## Coming from Raag 0.3

YouTube Music was part of Raag up to 0.3.2. Songs you downloaded then stay
where they are, and this add-on recognises them. The installer takes over a
cookies file you'd given Raag; a browser sign-in has to be chosen again.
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
`./build.sh` puts it all together (it needs podman). `python3 -m unittest
discover tests` runs the tests after a build, and `python3 tests/live.py
dist/ytmusic` tries the real thing without an account. How Raag talks to an add-on is in Raag's
`docs/addons.md`.

## Licence

GPL-3.0-or-later, see [COPYING](COPYING). The code began as part of Raag.

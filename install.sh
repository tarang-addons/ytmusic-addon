#!/usr/bin/env bash
# The same as Install From File… in Raag, for people who like a terminal. It
# installs the YouTube Music add-on for every Raag you have:
#
#   ./install.sh                  install or update it
#   ./install.sh --cookies FILE   sign in with an exported cookies.txt
#   ./install.sh --remove         take it out again
#
# It only touches the add-on's own folder inside Raag's data folder.
set -euo pipefail
cd "$(dirname "$0")"
# In the add-on's own folder, or beside the source after ./build.sh.
from=.; [ -f addon.json ] || from=dist/ytmusic
data="${XDG_DATA_HOME:-$HOME/.local/share}"
places=()
[ -d "$data/raag" ] && places+=("$data/raag")
for app in io.github.taara_apps.Raag io.github.taara_apps.Raag.Devel; do
  [ -d "$HOME/.var/app/$app/data/raag" ] && places+=("$HOME/.var/app/$app/data/raag")
done
[ ${#places[@]} -gt 0 ] || { echo "Open Raag (0.4 or later) once first, then run this again." >&2; exit 1; }

case "${1:-}" in
  --remove)
    for p in "${places[@]}"; do rm -rf "$p/addons/ytmusic"; echo "Removed from $p"; done ;;
  --cookies)
    [ -f "${2:-}" ] || { echo "Say which file: ./install.sh --cookies cookies.txt" >&2; exit 2; }
    for p in "${places[@]}"; do
      to="$p/addons/ytmusic"
      [ -d "$to" ] || { echo "Install the add-on first: ./install.sh" >&2; exit 1; }
      (umask 077; python3 -B -c 'import sys; sys.path.insert(0, sys.argv[1]); import logins
try: text = logins.youtube_only(open(sys.argv[2]).read())
except (ValueError, OSError) as e: sys.exit(f"Not saved: {e}")
open(sys.argv[3], "w").write(text)' "$to" "$2" "$to/cookies.txt.part")
      mv "$to/cookies.txt.part" "$to/cookies.txt"
      echo "Saved for $p"
    done
    echo "In Raag: Preferences → Online → Sign in with → Cookies File" ;;
  "")
    [ -x "$from/run" ] && [ -d "$from/python" ] || { echo "Nothing built yet: run ./build.sh first." >&2; exit 1; }
    for p in "${places[@]}"; do
      to="$p/addons/ytmusic"; new="$p/addons/.ytmusic-new"
      rm -rf "$new"; mkdir -p "$p/addons"; cp -r "$from" "$new"
      # Keep what's yours: the sign-in, your settings, a newer yt-dlp.
      for mine in cookies.txt settings.json updates; do [ -e "$to/$mine" ] && cp -a "$to/$mine" "$new/"; done
      # Raag 0.3 kept a cookies file itself.
      [ -e "$new/cookies.txt" ] || { [ -f "$p/youtube-cookies.txt" ] && install -m600 "$p/youtube-cookies.txt" "$new/cookies.txt"; } || true
      rm -rf "$to"; mv "$new" "$to"
      echo "Installed for $p"
    done
    echo "Now turn it on in Raag: Preferences → Online." ;;
  *) sed -n '2,9p' "$0"; exit 2 ;;
esac

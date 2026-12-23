#!/usr/bin/env bash
# Publish a version: ./release.sh 0.2.0 ["What's new, in a line or two"]
# Everybody's Check for Updates finds it a moment later. Needs podman, gh
# (signed in) and everything committed.
set -euo pipefail
cd "$(dirname "$0")"
repo=tarang-addons/ytmusic-addon
version="${1:-}"
[[ "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || { echo "Say which version: ./release.sh 0.2.0" >&2; exit 2; }
[ -z "$(git status --porcelain)" ] || { echo "Commit your changes first." >&2; exit 1; }
git fetch -q --tags origin
! git rev-parse -q --verify "refs/tags/v$version" >/dev/null || { echo "v$version is already out." >&2; exit 1; }
if [ "$(cat VERSION)" != "$version" ]; then
  echo "$version" > VERSION
  git commit -q -m "Version $version" VERSION
fi
./build.sh
python3 -m unittest discover tests
python3 tests/live.py dist/ytmusic
git tag -a "v$version" -m "Version $version"
git push -q origin HEAD "v$version"
notes="${2:-Fixes and a fresh yt-dlp.}

**New here?** Download \`ytmusic-$version.tar.gz\` below and leave it packed. In Raag 0.4 or later: Preferences → Online → Install From File…

**Have it already?** In the same place, press Check for Updates.

Unofficial, and not affiliated with YouTube or Google. Read the [disclaimer](https://github.com/tarang-addons/ytmusic-addon#disclaimer) first."
gh release create "v$version" -R "$repo" --draft --verify-tag --title "$version" --notes "$notes" \
  "dist/ytmusic-$version.tar.gz" dist/SHA256SUMS
./publish.sh "$version"

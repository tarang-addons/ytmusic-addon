#!/usr/bin/env bash
# Put the add-on together: ./build.sh  makes dist/ytmusic/ and
# dist/ytmusic-<version>.tar.gz. Needs podman and the internet. Everything
# it downloads is checked against the checksums in build/.
set -euo pipefail
cd "$(dirname "$0")"
version=$(cat VERSION)
rm -rf dist; mkdir -p dist/ytmusic
find addon -maxdepth 1 -type f -exec cp -t dist/ytmusic/ {} +
# An older Debian, so QuickJS runs on any system Raag does.
podman run --rm --security-opt label=disable -v "$PWD/build:/build:ro" -v "$PWD/dist/ytmusic:/out" docker.io/library/debian:bookworm bash -c '
  apt-get update -qq >/dev/null
  apt-get install -y -qq --no-install-recommends python3 ca-certificates cmake make gcc libc6-dev binutils >/dev/null 2>&1
  python3 /build/fetch.py /out && chmod -R u+w /out'
cp COPYING README.md dist/ytmusic/
cp install.sh dist/ytmusic/
echo "$version" > dist/ytmusic/VERSION
printf '{"id":1,"cmd":"check"}\n{"id":2,"cmd":"version"}\n' | RAAG_CACHE_DIR=$(mktemp -d) dist/ytmusic/run
tar -C dist --owner=0 --group=0 --exclude=__pycache__ -czf "dist/ytmusic-$version.tar.gz" ytmusic
(cd dist && sha256sum "ytmusic-$version.tar.gz" > SHA256SUMS)
ls -lh "dist/ytmusic-$version.tar.gz"

#!/usr/bin/env bash
# The last step of release.sh: GitHub's own robot publishes the release that
# was prepared for a version, so it's in the project's name and nobody's own.
# On its own, to try again when that step failed: ./publish.sh 0.2.0
set -euo pipefail
repo=tarang-addons/ytmusic-addon
version="${1:-}"
[[ "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || { echo "Say which version: ./publish.sh 0.2.0" >&2; exit 2; }
last() { gh run list -R "$repo" -w release.yml -L 1 --json databaseId --jq '.[0].databaseId // 0'; }
before=$(last)
gh workflow run release.yml -R "$repo" -f "tag=v$version" >/dev/null
echo "Asking GitHub to publish v$version…"
run=$before
for _ in $(seq 30); do
  sleep 2
  run=$(last)
  [ "$run" = "$before" ] || break
done
[ "$run" != "$before" ] || { echo "The robot didn't start. Look at https://github.com/$repo/actions" >&2; exit 1; }
gh run watch "$run" -R "$repo" --exit-status --interval 5 >/dev/null || {
  gh run view "$run" -R "$repo" --log-failed | tail -20 >&2
  echo "Not published. Put it right, then: ./publish.sh $version" >&2
  exit 1
}
# The record of the run names whoever started it, and has done its job.
gh run delete "$run" -R "$repo" >/dev/null
gh release view "v$version" -R "$repo" --json url,author --jq '"Published by \(.author.login): \(.url)"'

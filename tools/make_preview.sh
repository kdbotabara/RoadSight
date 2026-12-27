#!/usr/bin/env bash
# Build the preview copy of the app from a branch, without touching the live site.
#   tools/make_preview.sh BRANCH
# Writes preview/index.html (served at https://kdbotabara.github.io/RoadSight/preview/), with its data files
# (climate, places, stops) read from the main folder and a "Preview version" tag in the header.
# The preview shares saved trips and settings with the live site (same address, same browser storage).
set -euo pipefail
cd "$(dirname "$0")/.."
br="${1:?usage: tools/make_preview.sh BRANCH}"
mkdir -p preview
git show "$br:index.html" \
  | sed -e "s#fetch('climate.bin.gz'#fetch('../climate.bin.gz'#" \
        -e "s#fetch('places.tsv.gz'#fetch('../places.tsv.gz'#" \
        -e "s#getJSON('stops/index.json'#getJSON('../stops/index.json'#" \
        -e "s#getJSON(\`stops/#getJSON(\`../stops/#" \
        -e "s#<h1>RoadSight#<h1>RoadSight <small style=\"font-size:.45em;vertical-align:middle;background:\#f47b00;color:\#fff;padding:2px 8px;border-radius:9px\">Preview version: $br</small>#" \
  > preview/index.html
if git cat-file -e "$br:gates.json" 2>/dev/null; then git show "$br:gates.json" > preview/gates.json; fi   # the preview uses its own copy
for p in "../climate.bin.gz" "../places.tsv.gz" "../stops/index.json" "../stops/" "Preview version"; do
  grep -q -- "$p" preview/index.html || { echo "preview build: '$p' not found; the app's file paths may have changed" >&2; exit 1; }
done
echo "preview/index.html built from $br ($(git rev-parse --short "$br"))"

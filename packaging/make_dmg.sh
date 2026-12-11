#!/usr/bin/env bash
# Wrap dist/photoface.app in a drag-to-Applications disk image.
#   usage: packaging/make_dmg.sh [dist_dir] [output.dmg]
# Unsigned unless the app was signed beforehand (see docs/SIGNING.md).
set -euo pipefail
DIST="${1:-dist}"
OUT="${2:-photoface-macOS.dmg}"
STAGE="$(mktemp -d "${TMPDIR:-/tmp}/photoface-dmg.XXXXXX")"
trap 'rm -rf "$STAGE"' EXIT
cp -R "$DIST/photoface.app" "$STAGE/"
ln -s /Applications "$STAGE/Applications"
cp LICENSE "$STAGE/LICENSE.txt"
cp packaging/THIRD-PARTY-NOTICES.txt "$STAGE/"
rm -f "$OUT"
hdiutil create -volname "photoface" -srcfolder "$STAGE" -fs HFS+ \
  -format UDZO -imagekey zlib-level=9 "$OUT"
echo "wrote $OUT"

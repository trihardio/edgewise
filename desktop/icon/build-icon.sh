#!/bin/bash
# Rebuilds icon.icns from icon.svg using tools that ship with macOS plus Google Chrome.
set -euo pipefail
cd "$(dirname "$0")"

CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

# SVG -> 1024 px PNG with a transparent background
"$CHROME" --headless=new --disable-gpu --hide-scrollbars \
  --default-background-color=00000000 --window-size=1024,1024 \
  --screenshot="$WORK/master.png" "file://$PWD/icon.svg" >/dev/null 2>&1

# every size macOS asks for
SET="$WORK/icon.iconset"
mkdir "$SET"
for size in 16 32 128 256 512; do
  sips -z $size $size "$WORK/master.png" --out "$SET/icon_${size}x${size}.png" >/dev/null
  sips -z $((size * 2)) $((size * 2)) "$WORK/master.png" --out "$SET/icon_${size}x${size}@2x.png" >/dev/null
done

iconutil -c icns "$SET" -o icon.icns
echo "wrote $PWD/icon.icns"

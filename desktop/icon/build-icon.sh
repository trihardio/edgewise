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

# Windows (D-203): one 256 px PNG inside an ICO, which Windows Vista and later read
node -e '
const fs = require("fs"); const png = fs.readFileSync(process.argv[1]);
const head = Buffer.alloc(22); head.writeUInt16LE(1, 2); head.writeUInt16LE(1, 4);
head.writeUInt16LE(1, 10); head.writeUInt16LE(32, 12); head.writeUInt32LE(png.length, 14); head.writeUInt32LE(22, 18);
fs.writeFileSync("icon.ico", Buffer.concat([head, png]));' "$SET/icon_256x256.png"
echo "wrote $PWD/icon.ico"

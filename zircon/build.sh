#!/bin/sh
# Build the zircon boot logo and the flashable zip.
#   zircon/build.sh        -> out/RRSplash-zircon.zip
# Needs: python3 + Pillow, zip
set -e
cd "$(dirname "$0")"
OUT=../out
mkdir -p "$OUT" img
python3 tools/make.py ../assets/source.png ../assets/rr_swoosh_mask.png boot_logo_1220x2712.png
python3 tools/mtklogo.py blobs boot_logo_1220x2712.png img
rm -f "$OUT/RRSplash-zircon.zip"
zip -r -X -9 "$OUT/RRSplash-zircon.zip" META-INF bin img >/dev/null
echo "Built out/RRSplash-zircon.zip"

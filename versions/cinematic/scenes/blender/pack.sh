#!/bin/sh
# Compresses the Blender output for the web:  ./pack.sh <blender output folder> <folder holding node_modules with @gltf-transform>
set -e
IN="$1"; GT="$2"; DEST="$(cd "$(dirname "$0")/.." && pwd)/kit"; mkdir -p "$DEST"
GT="$GT" node "$(dirname "$0")/pack.mjs" "$IN/kit-raw.glb" "$DEST/kit.glb"
python3 - "$IN" "$DEST" <<'PY'
import sys
from PIL import Image
i, d = sys.argv[1:]
for name, mode, q in (('ao', 'L', 82), ('relief', 'RGB', 84), ('mirror', 'RGB', 80)): Image.open(f'{i}/{name}.png').convert(mode).convert('RGB').save(f'{d}/{name}.webp', quality=q, method=6)
PY
ls -l "$DEST"

#!/bin/sh
# Rebuilds scenes.min.js from src/. Needs esbuild (npm i esbuild) and the three.js 0.188.0
# package unpacked somewhere; point THREE at its folder (the one holding package.json).
#   THREE=/path/to/three/package ESBUILD=/path/to/node_modules/.bin/esbuild ./build.sh
set -e
cd "$(dirname "$0")"
THREE="${THREE:-/tmp/claude-0/s/083696304103/scratchpad/three/package}"
ESBUILD="${ESBUILD:-/tmp/claude-0/s/083696304103/scratchpad/scenes-build/node_modules/.bin/esbuild}"
"$ESBUILD" src/index.js --bundle --format=esm --minify --tree-shaking=true --target=es2020 \
  --legal-comments=none \
  --alias:three="$THREE/build/three.module.js" \
  --alias:three/addons="$THREE/examples/jsm" \
  --banner:js="/* MDG cinematic scenes. Includes three.js 0.188.0, (c) 2010-2026 three.js authors, MIT licence: see THREE-LICENSE.txt */" \
  --outfile=scenes.min.js
cp "$THREE/LICENSE" THREE-LICENSE.txt
ls -l scenes.min.js; gzip -9c scenes.min.js | wc -c

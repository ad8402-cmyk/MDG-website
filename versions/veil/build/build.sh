#!/bin/sh
# Bundles the three scripts with esbuild. ESBUILD can point to any esbuild binary (npm i esbuild).
cd "$(dirname "$0")/.." || exit 1; ES="${ESBUILD:-npx esbuild}"
$ES src/site.js --bundle --minify --format=iife --target=es2020 "--external:./veil.js" --outfile=js/site.js
$ES src/veil.js --bundle --minify --format=esm --target=es2020 --outfile=js/veil.js
$ES src/lengths.js --bundle --minify --format=iife --target=es2020 --outfile=js/fabric.js

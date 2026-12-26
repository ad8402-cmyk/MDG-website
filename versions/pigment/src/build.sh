#!/bin/sh
# Bundles src/hero.js (with powder.js) into js/hero.js. Needs esbuild:  ESBUILD=/path/to/esbuild sh src/build.sh
cd "$(dirname "$0")/.." && "${ESBUILD:-esbuild}" src/hero.js --bundle --minify --format=iife --target=es2020 --outfile=js/hero.js

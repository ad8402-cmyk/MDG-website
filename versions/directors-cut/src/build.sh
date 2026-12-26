#!/bin/bash
# Bundles the live picture into js/set.min.js:  src/build.sh [out]
# Needs esbuild (npm i esbuild) on the path or in $ESBUILD.
cd "$(dirname "$0")" && out="${1:-../js/set.min.js}" && "${ESBUILD:-esbuild}" index.js --bundle --minify --format=iife --target=es2022 --legal-comments=none --outfile="$out.tmp" --log-level=warning && mv "$out.tmp" "$out" && echo "$out $(wc -c < "$out") bytes, $(gzip -9c "$out" | wc -c) zipped"

#!/bin/sh
# Bundles src/*.js into js/. Needs esbuild (npm i -g esbuild, or set ESBUILD to its path).
cd "$(dirname "$0")" && for f in site table home strips filter line pricing enlarger contact; do [ -f $f.js ] && ${ESBUILD:-esbuild} $f.js --bundle --minify --format=iife --target=es2020 --outfile=../js/$f.js --log-level=warning; done; true

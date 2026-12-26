#!/bin/sh
# Bundle the scripts. Needs esbuild (npm i -g esbuild, or set ESBUILD to its path).
cd "$(dirname "$0")" && ${ESBUILD:-esbuild} main.js --bundle --minify --format=iife --target=es2020 --legal-comments=none --outfile=../js/strand.js

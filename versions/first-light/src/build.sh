#!/bin/bash
# Bundles the light into js/first-light.min.js. Needs esbuild (npm i esbuild) on the path or in $ESBUILD.
cd "$(dirname "$0")" && "${ESBUILD:-esbuild}" day.js --bundle --minify --format=iife --target=es2021 --outfile=../js/first-light.min.js

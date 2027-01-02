#!/bin/sh
# Сборка 3D-машины: нужны three@0.188.0 и esbuild (npm i three@0.188.0 esbuild) в папке рядом.
# Запуск: NODE_PATH=<папка>/node_modules sh _src/car3d/build.sh <папка>/node_modules/.bin/esbuild
cd "$(dirname "$0")"
"$1" car3d.src.js --bundle --format=esm --minify --target=es2019 --outfile=../assets/car3d.js --legal-comments=none

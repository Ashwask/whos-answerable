#!/bin/bash
# usage: ocr.sh pdf outdir lang ; 400 dpi gray, psm 4 (single column of variable sizes, best for tables)
f="$1"; o="$2"; l="${3:-eng}"; n=$(basename "$f" .pdf); mkdir -p "$o/$n"
pdftoppm -r 300 -gray -png "$f" "$o/$n/p"
for p in "$o/$n"/p-*.png; do tesseract "$p" "${p%.png}" -l $l --psm 4 >/dev/null 2>&1; rm "$p"; done
echo done $n

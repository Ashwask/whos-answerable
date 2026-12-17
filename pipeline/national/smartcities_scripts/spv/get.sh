#!/bin/bash
# usage: get.sh <slug> <url> [outname]  -> downloads into raw/spv_<slug>/
R=./work/national/smartcities/raw
d=$R/spv_$1; mkdir -p $d; n=${3:-$(basename "${2%%\?*}")}; [ -z "$n" ] && n=index.html
sleep 1
curl -sS -L --max-time 90 -A "whos-answerable-civic/0.1 (transparency research)" -o "$d/$n" -w "%{http_code} %{size_download} $d/$n\n" "$2"

#!/bin/bash
# usage: get.sh <slug> <url> [outname]  -> downloads into raw/spv_<slug>/
R=/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/smartcities/raw
d=$R/spv_$1; mkdir -p $d; n=${3:-$(basename "${2%%\?*}")}; [ -z "$n" ] && n=index.html
sleep 1
curl -sS -L --max-time 90 -A "whos-answerable-civic/0.1 (transparency research)" -o "$d/$n" -w "%{http_code} %{size_download} $d/$n\n" "$2"

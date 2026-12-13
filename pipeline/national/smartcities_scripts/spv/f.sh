#!/bin/bash
# usage: f.sh slug url outname
B=/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/smartcities/raw/spv_$1
mkdir -p $B; sleep 1
curl -sSL --max-time 25 -A "whos-answerable-civic/0.1 (transparency research)" -o "$B/$3" -w "%{http_code} %{url_effective} %{size_download}\n" "$2"

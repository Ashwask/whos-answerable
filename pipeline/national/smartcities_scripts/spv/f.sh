#!/bin/bash
# usage: f.sh slug url outname
B=./work/national/smartcities/raw/spv_$1
mkdir -p $B; sleep 1
curl -sSL --max-time 25 -A "whos-answerable-civic/0.1 (transparency research)" -o "$B/$3" -w "%{http_code} %{url_effective} %{size_download}\n" "$2"

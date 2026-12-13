#!/bin/bash
UA="whos-answerable-civic/0.1 (transparency research)"
for u in "$@"; do
  r=$(curl -s -o /dev/null -m 12 -A "$UA" -L -w "%{http_code} %{url_effective}" "$u" 2>&1)
  echo "$u -> $r"
done

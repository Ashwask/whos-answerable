#!/bin/bash
# probe candidate hosts: one request each, in parallel (distinct hosts)
UA="whos-answerable-civic/0.1 (transparency research)"
for h in "$@"; do
 ( r=$(curl -sS -o /dev/null -L --max-time 15 -A "$UA" -w "%{http_code} %{url_effective}" "https://$h/" 2>&1 | tail -c 200); echo "$h => $r" ) &
done; wait

#!/bin/zsh
cd "$1"
while read id url; do
  [ -s "$id.parquet" ] && continue
  curl -sS --fail -A "whos-answerable-civic/0.1 (transparency research)" -o "$id.parquet.part" "$url" && mv "$id.parquet.part" "$id.parquet" && echo "ok $id $(stat -f %z $id.parquet)" || echo "FAIL $id"
  sleep 1
done < urls.txt
echo DONE

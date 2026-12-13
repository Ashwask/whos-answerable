#!/bin/zsh
# OCR every downloaded PDF in all/pdf that has no OCR text yet (Apple Vision via the pilot's tool).
A=/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/eci_aff
for f in $A/all/pdf/*.pdf; do
  b=$(basename $f .pdf)
  [[ -s $A/all/ocr/$b.txt ]] && continue
  $A/bin/ocr $f $A/all/ocr/$b >/dev/null 2>&1 && python3 -I $A/bin/totext.py $A/all/ocr/$b && echo "ocr $b"
done

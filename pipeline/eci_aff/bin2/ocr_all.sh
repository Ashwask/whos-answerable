#!/bin/zsh
# OCR every downloaded PDF in all/pdf that has no OCR text yet (Apple Vision via the pilot's tool).
A=./work/eci_aff
for f in $A/all/pdf/*.pdf; do
  b=$(basename $f .pdf)
  [[ -s $A/all/ocr/$b.txt ]] && continue
  $A/bin/ocr $f $A/all/ocr/$b >/dev/null 2>&1 && python3 -I $A/bin/totext.py $A/all/ocr/$b && echo "ocr $b"
done

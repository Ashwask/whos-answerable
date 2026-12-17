#!/bin/sh
W=./work/national/deepdig
for f in $W/dl/works_pdf/bmc_*.pdf; do
  b=$(basename $f .pdf); mkdir -p $W/ocr/$b
  [ -f $W/ocr/$b/.done ] && continue
  cd $W/ocr/$b
  ls p-*.png >/dev/null 2>&1 || pdftoppm -r 200 -png $f p
  ls p-*.png | xargs -n1 -P4 sh -c 'tesseract "$0" "$0.ocr" -l eng >/dev/null 2>&1 && rm -f "$0"'
  touch .done; echo $b
done
echo ALLDONE

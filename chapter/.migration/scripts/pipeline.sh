#!/usr/bin/env bash
# usage: pipeline.sh NAME  -> staging/NAME.docx (final candidate), rendered/NAME/NAME_word.pdf + page PNGs (100 dpi), sha256 record
set -euo pipefail
cd /home/naslouby/Projects/ctk-android/chapter/.migration
N=$1
.venv/bin/python scripts/ltx_ir.py >/dev/null
.venv/bin/python scripts/render_cites.py >/dev/null
.venv/bin/python scripts/build_docx.py staging/$N.raw.docx >/dev/null
.venv/bin/python scripts/finalize_docx.py staging/$N.raw.docx staging/$N.docx >/dev/null
mkdir -p rendered/$N; rm -f rendered/$N/*.png
bash scripts/word_render.sh staging/$N.docx rendered/$N/${N}_word.pdf | tee rendered/$N/word_stats.txt
pdftoppm -r 100 -png rendered/$N/${N}_word.pdf rendered/$N/pg
sha256sum staging/$N.docx | tee rendered/$N/docx.sha256

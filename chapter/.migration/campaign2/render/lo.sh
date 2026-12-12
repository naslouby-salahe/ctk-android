#!/usr/bin/env bash
# usage: lo.sh IN.docx OUTDIR  -> LibreOffice 24.2 (user-local Writer overlay in /tmp/claude-1000/lo_full) PDF render
set -euo pipefail
/tmp/claude-1000/lo_full/program/soffice -env:UserInstallation=file:///tmp/claude-1000/lo_prof2 --headless --convert-to pdf --outdir "$2" "$1" 2>&1 | tail -1

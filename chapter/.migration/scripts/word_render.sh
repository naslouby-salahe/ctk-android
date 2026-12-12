#!/usr/bin/env bash
# usage: word_render.sh IN.docx OUT.pdf   -> renders with host Microsoft Word (PowerShell COM over \\wsl.localhost paths)
set -euo pipefail
IN=$(realpath "$1"); OUT=$(realpath -m "$2")
WT=/home/naslouby/Projects/ctk-android/chapter/.migration/rendered/_word; mkdir -p "$WT"
cp "$IN" "$WT/in.docx"; rm -f "$WT/out.pdf"
cat > "$WT/r.ps1" <<'PS'
param([string]$in,[string]$out)
$ErrorActionPreference='Stop'
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
  $doc = $word.Documents.Open($in, $false, $true)
  "word_version=" + $word.Version + " build=" + $word.Build
  "pages=" + $doc.ComputeStatistics(2)
  "words_main=" + $doc.ComputeStatistics(0, $false)
  "words_with_notes=" + $doc.ComputeStatistics(0, $true)
  "compat_mode=" + $doc.CompatibilityMode + " protection=" + $doc.ProtectionType + " track_revisions=" + $doc.TrackRevisions
  "omath_objects=" + $doc.OMaths.Count + " tables=" + $doc.Tables.Count + " inline_shapes=" + $doc.InlineShapes.Count + " shapes=" + $doc.Shapes.Count + " fields=" + $doc.Fields.Count + " footnotes=" + $doc.Footnotes.Count + " sections=" + $doc.Sections.Count
  "paragraphs=" + $doc.Paragraphs.Count
  "revisions=" + $doc.Revisions.Count + " comments=" + $doc.Comments.Count
  $doc.ExportAsFixedFormat($out, 17)
  $doc.Close(0)
} finally { $word.Quit() }
PS
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$(wslpath -w "$WT/r.ps1")" -in "$(wslpath -w "$WT/in.docx")" -out "$(wslpath -w "$WT/out.pdf")" | tr -d '\r'
cp "$WT/out.pdf" "$OUT"

#!/usr/bin/env python3
"""Export publication TIFFs straight from the original vector figure PDFs (no redesign, no upscaling of raster)."""
import hashlib, json, os, sys
import pymupdf
from PIL import Image
M = '/home/naslouby/Projects/ctk-android/chapter/.migration'
SRC = '/home/naslouby/Projects/ctk-android/chapter/latex'
OUT = '/home/naslouby/Projects/ctk-android/chapter/figures_submission'
DPI = 600
ir = json.load(open(f'{M}/staging/ir.json'))
os.makedirs(OUT, exist_ok=True)
rows = []
for b in ir['blocks']:
    if b['type'] != 'figure': continue
    n = b['number']; src = f"{SRC}/{b['image']}"
    page = pymupdf.open(src)[0]
    pix = page.get_pixmap(dpi=DPI, alpha=False)
    im = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
    out = f'{OUT}/Figure_{n}.tif'
    im.save(out, format='TIFF', compression='tiff_lzw', dpi=(DPI, DPI))
    chk = Image.open(out)
    rows.append({'figure': n, 'file': f'Figure_{n}.tif', 'source': b['image'], 'px': list(chk.size), 'dpi': [round(x) for x in chk.info['dpi']],
                 'inches': [round(chk.size[0] / DPI, 3), round(chk.size[1] / DPI, 3)], 'mode': chk.mode, 'compression': chk.info.get('compression'),
                 'bytes': os.path.getsize(out), 'sha256': hashlib.sha256(open(out, 'rb').read()).hexdigest(),
                 'src_sha256': hashlib.sha256(open(src, 'rb').read()).hexdigest()})
json.dump(rows, open(f'{M}/evidence/tiff_report.json', 'w'), indent=1)
for r in rows: print(r['file'], r['px'], r['dpi'], r['inches'], r['mode'], r['compression'], r['bytes'] // 1024, 'KB')

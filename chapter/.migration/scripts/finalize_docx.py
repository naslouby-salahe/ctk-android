#!/usr/bin/env python3
"""Post-process python-docx output: strip template residue (thumbnail, app.xml identity, customXml), deterministic zip."""
import re, sys, zipfile
src, dst = sys.argv[1], sys.argv[2]
zin = zipfile.ZipFile(src)
drop = {'docProps/thumbnail.jpeg'}
out = zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED)
names = zin.namelist()
names.sort(key=lambda n: (n != '[Content_Types].xml', n != '_rels/.rels', n))
APP = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" '
       'xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes"><Template>Normal.dotm</Template><DocSecurity>0</DocSecurity>'
       '<ScaleCrop>false</ScaleCrop><LinksUpToDate>false</LinksUpToDate><SharedDoc>false</SharedDoc><HyperlinksChanged>false</HyperlinksChanged></Properties>')
for n in names:
    if n in drop or n.startswith('customXml/') or n == 'word/stylesWithEffects.xml': continue
    data = zin.read(n)
    if n == 'docProps/app.xml': data = APP.encode()
    elif n == '_rels/.rels':
        data = re.sub(rb'<Relationship [^>]*thumbnail[^>]*/>', b'', data)
    elif n == '[Content_Types].xml':
        data = re.sub(rb'<Override PartName="/customXml/[^>]*/>', b'', data)
        data = re.sub(rb'<Override PartName="/word/stylesWithEffects.xml"[^>]*/>', b'', data)
        data = re.sub(rb'<Default Extension="jpeg"[^>]*/>', b'', data)
    elif n == 'word/_rels/document.xml.rels':
        data = re.sub(rb'<Relationship [^>]*(customXml|stylesWithEffects)[^>]*/>', b'', data)
    zi = zipfile.ZipInfo(n, date_time=(2026, 12, 12, 12, 0, 0)); zi.compress_type = zipfile.ZIP_DEFLATED
    out.writestr(zi, data)
out.close(); print('finalized ->', dst)

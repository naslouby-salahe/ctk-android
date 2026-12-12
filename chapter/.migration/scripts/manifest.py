#!/usr/bin/env python3
"""Create (once) or verify the immutable SOURCE_MANIFEST.json for chapter/latex and figure sources."""
import hashlib, json, os, sys, time
ROOT = '/home/naslouby/Projects/ctk-android/chapter'
MAN = f'{ROOT}/.migration/SOURCE_MANIFEST.json'
DIRS = ['latex', 'figures', 'figures_tif', 'humanization']
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()
def scan():
    out = {}
    for d in DIRS:
        for dp, _, fs in os.walk(f'{ROOT}/{d}'):
            for f in sorted(fs):
                p = os.path.join(dp, f); out[os.path.relpath(p, ROOT)] = {'sha256': sha(p), 'bytes': os.path.getsize(p)}
    return out
if __name__ == '__main__':
    cur = scan()
    if sys.argv[1:] == ['create']:
        if os.path.exists(MAN): sys.exit('manifest exists; immutable')
        json.dump({'created': time.strftime('%Y-%m-%dT%H:%M:%S'), 'files': cur}, open(MAN, 'w'), indent=1, sort_keys=True)
        print('created', len(cur), 'files')
    else:
        ref = json.load(open(MAN))['files']; bad = [k for k in set(ref) | set(cur) if ref.get(k) != cur.get(k)]
        print('MANIFEST OK' if not bad else f'MANIFEST MISMATCH: {sorted(bad)}'); sys.exit(1 if bad else 0)

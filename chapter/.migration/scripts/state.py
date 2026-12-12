#!/usr/bin/env python3
"""Atomic STATE.json helper. usage: state.py set KEY JSON | done TASK [note] | show"""
import json, os, sys, time, tempfile
P = '/home/naslouby/Projects/ctk-android/chapter/.migration/STATE.json'
def load():
    return json.load(open(P)) if os.path.exists(P) else {'phase': 'A', 'completed': [], 'pending': [], 'blockers': [], 'hashes': {}, 'log': []}
def save(s):
    s['updated'] = time.strftime('%Y-%m-%dT%H:%M:%S')
    fd, t = tempfile.mkstemp(dir=os.path.dirname(P)); os.write(fd, json.dumps(s, indent=1).encode()); os.close(fd); os.replace(t, P)
if __name__ == '__main__':
    s = load(); a = sys.argv[1:]
    if a[0] == 'set': s[a[1]] = json.loads(a[2])
    elif a[0] == 'done': s['completed'].append({'task': a[1], 'at': time.strftime('%H:%M:%S'), 'note': a[2] if len(a) > 2 else ''}); s['pending'] = [t for t in s['pending'] if t != a[1]]
    elif a[0] == 'hash': s['hashes'][a[1]] = a[2]
    if a[0] != 'show': save(s)
    print(json.dumps(s, indent=1)[:1500])

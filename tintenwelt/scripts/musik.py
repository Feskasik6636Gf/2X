#!/usr/bin/env python3
"""Musik finden und den besten Einstieg hoeren lassen. Quelle: incompetech.com (Kevin MacLeod, CC BY 4.0: mit Nennung auch in monetarisierten Videos erlaubt).
  python3 scripts/musik.py suche Bouncy,Humorous [--bpm 100-140] [--n 15]   Gefuehle: Action Aggressive Bouncy Bright Calming Dark Driving Eerie Epic Grooving Humorous Intense Mysterious Mystical Relaxed Somber Suspenseful Unnerving Uplifting
  python3 scripts/musik.py profil "Sneaky Snitch"                            Lautheit je 2 s: ruhige und volle Stellen fuer den Einstieg (5. Zahl in MUSIK)
  python3 scripts/musik.py probe ORDNER "Titel@12" "Titel@0" ...             -> ORDNER/proben/musik_1.mp3 (12 s ab Sekunde 12)"""
import sys, os, json, re, subprocess, urllib.request, urllib.parse
CACHE = os.path.expanduser('~/.cache/tintenwelt'); URL = 'https://incompetech.com/music/royalty-free/'


def hole(url, z):
    if not os.path.exists(z): os.makedirs(os.path.dirname(z), exist_ok=True); urllib.request.urlretrieve(url, z + '.t'); os.replace(z + '.t', z)
    return z


def datei(t): return hole(URL + 'mp3-royaltyfree/' + urllib.parse.quote(t) + '.mp3', os.path.join(CACHE, t + '.mp3'))


def main():
    w = sys.argv[1]; a = sys.argv[2:]
    if w == 'suche':
        g = [q.strip().lower() for q in a[0].split(',')]; lo, hi = map(int, a[a.index('--bpm') + 1].split('-')) if '--bpm' in a else (0, 999); n = int(a[a.index('--n') + 1]) if '--n' in a else 15; o = 0
        for q in json.load(open(hole(URL + 'pieces.json', os.path.join(CACHE, 'pieces.json')))):
            b = int(re.sub(r'\D', '', q.get('bpm') or '') or 0); f = (q.get('feel') or '').lower()
            if all(k in f for k in g) and lo <= b <= hi: print(f"{q['title']} | {b} bpm | {q['length'][3:]} | {q['feel']} | {q['instruments']} | {re.sub(chr(10), ' ', q['description'] or '')[:110]}"); o += 1
            if o >= n: break
        return
    if w == 'profil':
        import numpy as np
        r = subprocess.run(['ffmpeg', '-v', 'error', '-i', datei(a[0]), '-f', 'f32le', '-ac', '1', '-ar', '8000', '-'], capture_output=True).stdout; x = np.frombuffer(r, np.float32); n = 16000; e = [10 * np.log10((x[i:i + n] ** 2).mean() + 1e-9) for i in range(0, len(x) - n, n)]; m = np.median(e); [print(f'{i * 2 // 60}:{i * 2 % 60:02d} {v - m:+5.1f} ' + '#' * int(max(0, v - m + 14))) for i, v in enumerate(e[:60])]; return
    z = os.path.join(a[0], 'proben'); os.makedirs(z, exist_ok=True)
    for i, q in enumerate(a[1:], 1): t, _, s = q.partition('@'); p = os.path.join(z, f'musik_{i}.mp3'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', s or '0', '-t', '12', '-i', datei(t), '-af', 'afade=t=in:d=0.05,afade=t=out:st=11:d=1,loudnorm=I=-18', '-b:a', '160k', p], check=True); print(p, t, 'ab', s or 0)


if __name__ == '__main__':
    try: main()
    except BrokenPipeError: pass

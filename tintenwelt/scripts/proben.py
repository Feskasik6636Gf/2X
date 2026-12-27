#!/usr/bin/env python3
"""Stimmproben zum Aussuchen: derselbe Satz mit mehreren Fish-Audio-Stimmen.
  python3 scripts/proben.py suche  narration,young [--titel Erzähler] [--n 15]      deutsche Stimmen finden (Nummer, Name, Merkmale)
  python3 scripts/proben.py ORDNER "Satz, am besten der echte Anfang." ID ID ID     -> ORDNER/proben/1_Name.mp3 ... und liste.md
Echte, bekannte Menschen (Politiker, Schauspieler, Musiker) und Filmfiguren nie nehmen, auch wenn sie in der Suche stehen."""
import sys, os, json, re, subprocess, urllib.request, urllib.parse
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER)
from stimme import hole, lufs, schneide, SR


def frage(pfad, **k):
    h = {'Authorization': 'Bearer ' + os.environ['FISH_API_KEY']} if os.environ.get('FISH_API_KEY') else {}; return json.load(urllib.request.urlopen(urllib.request.Request('https://api.fish.audio/' + pfad + ('?' + urllib.parse.urlencode(k, doseq=True) if k else ''), headers=h), timeout=60))


def suche(a):
    n = int(a[a.index('--n') + 1]) if '--n' in a else 15; k = dict(page_size=60, language='de', sort_by='task_count'); m = a[0].split(',') if a and not a[0].startswith('--') else []
    if '--titel' in a: k['title'] = a[a.index('--titel') + 1]
    if m: k['tag'] = m[0]
    o = 0
    for q in frage('model', **k)['items']:
        if q['languages'] != ['de'] or not all(t in q['tags'] for t in m): continue
        print(q['_id'], '|', q['title'][:32], '|', q['task_count'], '|', ', '.join(q['tags'][:9])); o += 1
        if o >= n: break


def main():
    if sys.argv[1] == 'suche': return suche(sys.argv[2:])
    import soundfile as sf, numpy as np
    O, satz, ids = sys.argv[1], sys.argv[2], sys.argv[3:]; z = os.path.join(O, 'proben'); os.makedirs(z, exist_ok=True); L = ['| Nr. | Stimme | Merkmale | Wörter/min | id |', '|---|---|---|---|---|']; text = re.sub(r'\s*\[[^\]]*\]\s*', ' ', satz)
    for i, d in enumerate(ids, 1):
        q = frage('model/' + d); name = re.sub(r'\W+', '_', q['title'])[:24].strip('_'); p = os.path.join(z, f'{i}_{name}.mp3'); open(p + '.t', 'wb').write(hole(satz, d)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p + '.t', '-ac', '1', '-ar', str(SR), p + '.wav'], check=True); os.remove(p + '.t')
        x, _ = sf.read(p + '.wav', dtype='float32'); x = schneide(x); x = x * 10 ** ((-16 - lufs(np.tile(x, max(1, int(np.ceil(3 * SR / len(x))))))) / 20); sf.write(p + '.wav', np.clip(x, -.97, .97), SR); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p + '.wav', '-b:a', '160k', p], check=True); os.remove(p + '.wav')      # alle gleich laut, sonst gewinnt die lauteste
        L.append(f"| {i} | {q['title']} | {', '.join(q['tags'][:7])} | {len(text.split()) / (len(x) / SR) * 60:.0f} | `{d}` |"); print(L[-1], flush=True)
    open(os.path.join(z, 'liste.md'), 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__': main()

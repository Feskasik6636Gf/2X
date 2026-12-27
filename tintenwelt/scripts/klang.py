#!/usr/bin/env python3
"""Klaenge finden. Zuerst der eingebaute Katalog (ohne Netz), dann Openverse. Suchwoerter auf Englisch.
  python3 scripts/klang.py suche "zipper bag" [--n 12] [--ui]     eingebaut: earshot (echte Dinge), ui (Spiel- und App-Klaenge), grund (alte Sammlung)
  python3 scripts/klang.py netz "fire truck horn" [--n 8]         Openverse: nur CC0, Public Domain und CC BY (monetarisierbar); Nummern merken
  python3 scripts/klang.py holen FILM name 3                      Treffer 3 der letzten Netzsuche -> FILM/klang/name.mp3 + FILM/klang_quellen.json
  python3 scripts/klang.py holen FILM name https://freesound.org/people/X/sounds/123/     dasselbe mit einer Freesound-Seite (Lizenz wird geprueft)
  python3 scripts/klang.py probe FILM step/gravel ui/organic/success ...                   alles nacheinander in FILM/proben/klang.mp3
Im Film: b.ton(t, 'step/gravel', dB) oder b.ton(t, 'name', dB); dieselbe Schreibweise geht in atmo='...'."""
import sys, os, json, re, subprocess, urllib.request, urllib.parse, urllib.error
HIER = os.path.dirname(os.path.abspath(__file__)); KL = os.path.join(HIER, '..', 'assets', 'klang'); KAT = os.path.join(HIER, '..', 'assets', 'klang_katalog.json'); LETZTE = os.path.expanduser('~/.cache/tintenwelt/netz.json')
FREI = {'cc0': 'CC0', 'pdm': 'Public Domain', 'by': 'CC BY'}; KOPF = {'User-Agent': 'tintenwelt/2'}


def katalog():
    if not hasattr(katalog, 'k'): katalog.k = json.load(open(KAT))
    return katalog.k


def dateien(name, film=None):
    """Alle Fassungen eines Klangs: eigener Film-Ordner, dann Katalog. Leer = gibt es nicht."""
    if film:
        q = [p for p in (os.path.join(film, 'klang', name + e) for e in ('.ogg', '.mp3', '.wav')) if os.path.exists(p)]
        if q: return q
    return [os.path.join(KL, f) for f in katalog().get(name, {}).get('d', [])]


def quelle(name):
    a = name.split('/')[0]
    if a == 'ui': return ['uisfx (Clipwing/skills)', 'https://uisfx.com', 'CC0']
    if a == 'grund': return json.load(open(os.path.join(HIER, '..', 'assets', 'klang_quellen.json'))).get(name[6:])
    return ['earshot', 'https://github.com/Leonxlnx/earshot', 'frei, ohne Nennung'] if name in katalog() and katalog()[name]['q'] == 'earshot' else None


def stamm(w): return re.sub(r'(ing|es|s|ed|y|e)$', '', w) if len(w) > 3 else w


def suche(text, n=12, ui=None):
    W = [stamm(w) for w in re.findall(r'[a-z]+', text.lower()) if w not in ('a', 'an', 'the', 'of', 'on', 'in', 'with')]; L = []
    for k, q in katalog().items():
        if ui is not None and (q['q'] == 'ui') != ui: continue
        na = [stamm(w) for w in re.findall(r'[a-z]+', k.lower())]; be = [[stamm(w) for w in re.findall(r'[a-z]+', s.lower())] for s in q['s']]
        p = sum(4 * (w in na) + 3 * any(w in b[:6] for b in be) + (1.5 if any(w in b for b in be) else 0) for w in W); t = sum(w in na or any(w in b for b in be) for w in W)
        if t: L.append((t * 9 + p - (1.5 if q['q'] == 'ui' else 0), k, dict(q, voll=t == len(W))))
    PACK = ['rubber', 'organic', 'arcade', 'soft', 'mechanical', 'glass', 'cinematic', 'dreamy', 'studio', 'scifi', 'zen', 'minimal']; rang = lambda k: PACK.index(k.split('/')[1]) if k.startswith('ui/') else 0
    L.sort(key=lambda x: (-x[0], rang(x[1]), x[1])); A, da = [], set()
    for x in L:                                                             # ui: denselben Klang nur einmal zeigen, er existiert in 12 Materialien
        g = x[1].split('/')[-1] if x[1].startswith('ui/') else x[1]
        if g not in da or not x[1].startswith('ui/'): A.append(x)
        da.add(g)
    return A[:n]


def netz(text, n=8):
    h = dict(KOPF)
    if os.environ.get('OPENVERSE_TOKEN'): h['Authorization'] = 'Bearer ' + os.environ['OPENVERSE_TOKEN']
    u = 'https://api.openverse.org/v1/audio/?' + urllib.parse.urlencode(dict(q=text, license='cc0,pdm,by', category='sound_effect', page_size=min(n, 20)))
    try: R = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=h), timeout=30))['results']
    except urllib.error.HTTPError as e:
        if e.code == 429: sys.exit('Openverse: Tageslimit ohne Anmeldung erreicht. Weiter mit: klang.py suche, oder eine Freesound-Seite (CC0) per Websuche finden und mit "holen" laden. Mit eigenem Zugang (OPENVERSE_TOKEN) ist das Limit hoeher.')
        sys.exit(f'Openverse antwortet nicht ({e.code}).')
    A = [dict(titel=q['title'], von=q.get('creator') or '?', seite=q['foreign_landing_url'], url=q['url'], liz=FREI[q['license']] + (' ' + (q.get('license_version') or '') if q['license'] == 'by' else ''), dauer=(q.get('duration') or 0) / 1000) for q in R if q['license'] in FREI]
    os.makedirs(os.path.dirname(LETZTE), exist_ok=True); json.dump(A, open(LETZTE, 'w')); return A


def seite(u):
    """Eine Freesound-Seite lesen; nur CC0 und CC BY werden angenommen."""
    t = urllib.request.urlopen(urllib.request.Request(u, headers=KOPF), timeout=30).read().decode('utf8', 'replace'); lz = re.search(r'creativecommons\.org/(publicdomain/zero|licenses/([a-z-]+))/([\d.]+)', t); m = re.search(r'data-mp3="([^"]+)"', t)
    if not lz or not m: sys.exit('Keine Lizenz oder Datei auf der Seite gefunden: nicht verwenden.')
    if lz.group(2) not in (None, 'by'): sys.exit(f'Lizenz CC {lz.group(2).upper()}: fuer monetarisierte Videos nicht verwenden.')
    ti = re.search(r'<title>([^<]*)', t); vo = re.search(r'/people/([^/]+)/', u); return dict(titel=re.sub(r'^Freesound - | by [^ ]+$', '', ti.group(1).strip()).strip() if ti else u, von=vo.group(1) if vo else '?', seite=u, url=m.group(1), liz='CC0' if lz.group(2) is None else 'CC BY ' + lz.group(3))


def holen(film, name, was):
    q = seite(was) if was.startswith('http') else json.load(open(LETZTE))[int(was) - 1]; z = os.path.join(film, 'klang', name + '.mp3'); os.makedirs(os.path.dirname(z), exist_ok=True); roh = z + '.t'
    open(roh, 'wb').write(urllib.request.urlopen(urllib.request.Request(q['url'], headers=KOPF), timeout=60).read()); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', roh, '-af', 'silenceremove=start_periods=1:start_threshold=-50dB', '-ar', '48000', '-b:a', '192k', z], check=True); os.remove(roh)
    p = os.path.join(film, 'klang_quellen.json'); K = json.load(open(p)) if os.path.exists(p) else {}; K[name] = [f"{q['titel']} von {q['von']}", q['seite'], q['liz']]; json.dump(K, open(p, 'w'), ensure_ascii=False, indent=1); print(name, '|', *K[name], sep=' | ')


def probe(film, namen):
    import numpy as np, soundfile as sf; from ton import lies, laut, SR
    X = []
    for i, n in enumerate(namen, 1):
        d = dateien(n, film)
        if not d: print('FEHLT:', n); continue
        x = lies(d[0])[:int(4 * SR)]; t = sum(len(y) for y in X) / SR; X += [np.clip(x * 10 ** ((-18 - laut(x)) / 20), -.97, .97), np.zeros((int(.7 * SR), 2), np.float32)]; print(f'{t:5.1f} s  {n}')
    if X: os.makedirs(os.path.join(film, 'proben'), exist_ok=True); w = os.path.join(film, 'proben', 'klang.wav'); sf.write(w, np.concatenate(X), SR); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', w, '-b:a', '160k', w[:-3] + 'mp3'], check=True); os.remove(w); print(w[:-3] + 'mp3')


def main():
    w, a = sys.argv[1], sys.argv[2:]; n = int(a.pop(a.index('--n') + 1)) if '--n' in a else 0; ui = True if '--ui' in a else None; a = [q for q in a if not q.startswith('--')]
    if w == 'suche':
        L = suche(' '.join(a), n or 12, ui)
        for _, k, q in L: print(f"{k:<30} {q['l']:>5.1f} s {'Schleife ' if q.get('o') else ''}x{len(q['d'])}  {'' if q['voll'] else '[NUR TEILWEISE] '}{q['s'][0][:110]}")
        if any(k.startswith('ui/') for _, k, _ in L): print('ui/... gibt es in 12 Materialien: rubber organic arcade soft mechanical glass cinematic dreamy studio scifi zen minimal')
        L or print('Nichts eingebaut: klang.py netz "..."')
    elif w == 'netz':
        for i, q in enumerate(netz(' '.join(a), n or 8), 1): print(f"{i}. {q['titel'][:50]} | {q['von']} | {q['dauer']:.1f} s | {q['liz']} | {q['seite']}")
    elif w == 'holen': holen(*a[:3])
    elif w == 'probe': sys.path.insert(0, HIER); probe(a[0], a[1:])
    else: sys.exit(__doc__)


if __name__ == '__main__': main()

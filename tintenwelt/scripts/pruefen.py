#!/usr/bin/env python3
"""Qualitaetspruefung.
  python3 scripts/pruefen.py ORDNER plan        vor dem Rendern: Laengen, Wort-Treffer, Fuesse, Kopf im Bild, leere Felder
  python3 scripts/pruefen.py ORDNER film        nach dem Rendern: Standbilder, Schwarz, Lautheit, Farben gegen style.json
  python3 scripts/pruefen.py ORDNER detail      nach dem Rendern: ist jeder Plan so voll wie das Vorbild (keine einfarbigen Flaechen)
  python3 scripts/pruefen.py ORDNER vergleich   Blatt "Referenz | mein Bild" aus VERGLEICH in film.py -> vergleich.jpg
  python3 scripts/pruefen.py ORDNER streifen p03 [n]   n Bilder hintereinander aus dem fertigen Film (Bewegung ansehen)"""
import sys, os, json, math, re, subprocess
HIER = os.path.dirname(os.path.abspath(__file__)); WURZEL = os.path.join(HIER, '..'); sys.path[:0] = [HIER, os.path.join(WURZEL, 'engine'), os.path.join(WURZEL, 'assets')]
import numpy as np


def zeit(t): return f'{int(t // 60)}:{t % 60:05.2f}'


def sicht(p, u, punkt):
    """Punkt der Welt -> Bild (0-1) ohne Platte, mit Zoom zur Zeit u (0-1)."""
    pos, ziel, fov = p.kamera; pos, ziel, q = np.array(pos, float), np.array(ziel, float), np.array(punkt, float); v = ziel - pos; v /= np.linalg.norm(v); r = np.cross(v, [0, 0, 1]); r /= np.linalg.norm(r); o = np.cross(r, v); e = u * u * (3 - 2 * u) * .35 + u * .65; fa = getattr(p, 'fahrt', None); pos = pos + (sum((fa[0][j] + (fa[1][j] - fa[0][j]) * e) * a for j, a in enumerate((r, o, v))) if fa else 0); d = q - pos; t = max(.05, d @ v); f = .5 / math.tan(math.radians(fov) / 2); x, y = .5 + f * (d @ r) / t, .5 - f * (d @ o) / t * 16 / 9
    e = u * u * (3 - 2 * u) * .35 + u * .65; z = p.zoom[0] + (p.zoom[1] - p.zoom[0]) * e; m = [p.mitte[0][j] + (p.mitte[1][j] - p.mitte[0][j]) * e for j in (0, 1)]; return .5 + (x - m[0]) * z, .5 + (y - m[1]) * z


def ereignisse(b):
    o = []
    for q in b.spieler: o += [(t, t + .7 * d) for t, d, _, _ in q.ep] + [(t, t + d) for t, d, _, _ in q.em] + [(a, a + .2) for a, *_ in q.rede] + [(a, z) for a, z, *_ in q.wege] + [(t, t + .1) for t, *_ in q.spr] + [(t, t + d) for t, d, _ in q.ef] + [(a, a + .1) for a, *_ in q.extra] + [(a, a + .1) for a, *_ in q.zusatz]
    return [e for e in o + [(f[7], f[7] + .1) for f in b.flache if f[7] > b.t0] + [(t, t) for t, _, _ in b.toene] if b.t0 - .05 <= e[1] and e[0] <= b.t1]


def plan(R, O):
    from bewegung import pruefe; import puppe as PU
    G = R.grenzen(); fehler = 0; saetze = [w['t0'] for i, w in enumerate(R.WOERTER) if i == 0 or re.search(r'[.!?:…]["“”»«]?$', R.WOERTER[i - 1]['w'])]; L = [b - a for a, b in G]; nah = 0; versatz = []
    def sag(n, s): nonlocal fehler; fehler += 1; print(f'  {n}: {s}')
    for i, p in enumerate(R.PLAENE):
        t0, t1 = G[i]; b = R.buehne(i); l = t1 - t0
        if l > 4.05: sag(p.name, f'{l:.1f} s lang (Vorbild: Median 1.4-2.0, hoechstens 4)')
        if l < .4: sag(p.name, f'nur {l:.2f} s')
        leer = [f for f, _ in R.FELDER if not p.felder[f]]
        if leer: sag(p.name, 'Storyboard unvollstaendig: ' + ', '.join(leer))
        if p.treff:
            try: w = R.wort(p.treff, ab=t0 - .05)
            except KeyError: sag(p.name, f'treff "{p.treff}" kommt nicht vor'); continue
            if not t0 - .1 <= w <= t1 + .05: sag(p.name, f'Wort "{p.treff}" liegt bei {w:.2f}, Plan {t0:.2f}-{t1:.2f}')
            elif b.bild2d is None or b.toene:
                a = min([x - w for x, _ in ereignisse(b)] or [9], key=abs); versatz.append(abs(a))      # Beginn zaehlt, nicht "laeuft gerade"
                if abs(a) > .2: sag(p.name, f'keine Aktion beginnt bei "{p.treff}" ({w:.2f} s), naechste {a:+.2f} s')
        nah += any(abs(t0 - s) < .2 for s in saetze)
        for q in b.spieler:
            if q.wege: g = pruefe(q, max(t0, q.wege[0][0]), t1); g > .012 and sag(p.name, f'Fuss von {q.name} rutscht {g:.3f} H je Bild')
            if q.name == 'x' or not p.kamera: continue
            for u in (.05, .95):
                t = t0 + l * u
                if not q.sicht[0] <= t < q.sicht[1]: continue
                f, po, m, x, y, h = q.stand(t); J = PU.knochen(f, po); k = .5 * q.k; kx, ky = J['kopf']; hu = f.get('hut'); hoch = {'strick': .90, 'koch': 1.0, 'zylinder': .95, 'krone': .82, 'stroh': .68, 'polizei': .68, 'muetze': .74}.get(hu[0] if isinstance(hu, (tuple, list)) else hu, .5); X, Y = sicht(p, u, (x + kx * k, y, q.z + (h - ky) * k)); _, Yo = sicht(p, u, (x, y, q.z + (h - ky + hoch) * k))
                if not -.02 < X < 1.02 or Y > 1.02: sag(p.name, f'{q.name} ist bei {t:.2f} s nicht im Bild (x={X:.2f}, y={Y:.2f})')
                elif Yo < -.06: sag(p.name, f'Kopf von {q.name} oben angeschnitten bei {t:.2f} s ({-Yo * 100:.0f} %)')
    ein = sum(R.buehne(i).bild2d is not None for i in range(len(G))); S = sorted(L); print(f'{len(G)} Plaene, {len(G) / G[-1][1] * 60:.0f}/min, Median {S[len(S) // 2]:.2f} s, Schnitt am Satzanfang {nah / len(G) * 100:.0f} %, Einblendungen {ein}, Kulissen {len({p.kulisse for p in R.PLAENE if p.kulisse})}, Aktion-Wort hoechstens {max(versatz or [0]):.2f} s, Hinweise {fehler}'); return fehler


def brett(R, O):
    G = R.grenzen(); Z = ['| Zeit | Plan | ' + ' | '.join(b for _, b in R.FELDER) + ' |', '|' + '---|' * (len(R.FELDER) + 2)]
    for (a, b), p in zip(G, R.PLAENE): Z.append(f'| {zeit(a)}-{zeit(b)} | {p.name} | ' + ' | '.join(str(p.felder[f]).replace('|', '/') or '**FEHLT**' for f, _ in R.FELDER) + ' |')
    open(os.path.join(O, 'brett.md'), 'w').write('# Storyboard\n\n' + '\n'.join(Z) + '\n'); print('brett.md geschrieben'); return plan(R, O)


def bilder_aus(film, zeiten, w=640):
    o = []
    for t in zeiten: r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', film, '-frames:v', '1', '-vf', f'scale={w}:-2', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout; o.append(np.frombuffer(r, np.uint8).reshape(-1, w, 3))
    return o


def film(R, O, datei):
    r = lambda *a: subprocess.run(['ffmpeg', '-hide_banner', '-i', datei, *a, '-f', 'null', '-'], capture_output=True, text=True).stderr; G = R.grenzen(); e = 0
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height,r_frame_rate,duration,codec_type', '-of', 'json', datei], capture_output=True, text=True).stdout)['streams']; v = next(s for s in j if s['codec_type'] == 'video'); a = next(s for s in j if s['codec_type'] == 'audio'); print(f"Bild {v['width']}x{v['height']} {v['r_frame_rate']} {float(v['duration']):.2f} s | Ton {float(a['duration']):.2f} s | Plan {G[-1][1]:.2f} s"); abs(float(v['duration']) - G[-1][1]) > .06 and print('  LAENGE STIMMT NICHT')
    o = r('-vf', 'freezedetect=n=0.0004:d=0.6,blackdetect=d=0.08:pix_th=0.06', '-af', 'ebur128=peak=true:framelog=quiet')
    for m in re.findall(r'freeze_start: ([\d.]+)', o): t = float(m); p = next((p.name for (x, y), p in zip(G, R.PLAENE) if x <= t < y), '?'); print(f'  STANDBILD ab {t:.2f} s ({p})'); e += 1
    for m in re.findall(r'black_start:([\d.]+)', o): print('  SCHWARZ ab', m); e += 1
    I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1]); lra = float(re.findall(r'LRA:\s+(-?[\d.]+) LU', o)[-1]); tp = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)[-1]); print(f'Lautheit {I:.1f} LUFS (Vorbild -14.1 bis -16.6), LRA {lra:.1f} (25-s-Stuecke im Vorbild 1.8-4.8, Mitte 2.9), Spitze {tp:.1f} dBFS'); e += not -17 < I < -13.5; n = len(getattr(sys.modules['film'], 'STILLE', [])) + sum(len(R.buehne(i).stillen) for i in range(len(G))); print(f'Musikpausen {n / G[-1][1] * 60:.1f}/min (Vorbild 2-6)'); (lra < 2 or n / G[-1][1] * 60 < 1.5) and print('  TON ZU FLACH: klang.md 3 (Pausen der Musik, Lautstaerke je Zeile)')
    S = json.load(open(os.path.join(WURZEL, 'references', 'style.json')))['paletten']; import cv2; ref = {'tag': 'улица_день', 'zimmer': 'комната_день', 'abend': 'вечер_закат', 'nacht': 'ночь_улица', 'mond': 'комната_ночь', 'lampe': 'комната_лампа', 'wasser': 'под_водой', 'regen': 'пасмурно_дождь'}; T = {}
    ZIEL = {'tag': (.57, .41), 'zimmer': (.53, .39), 'abend': (.49, .42), 'nacht': (.32, .49), 'mond': (.24, .51), 'lampe': (.42, .59), 'wasser': (.54, .56), 'regen': (.32, .25), '2D': (.61, .42)}
    for i, ((x, y), p) in enumerate(zip(G, R.PLAENE)): im = bilder_aus(datei, [(x + y) / 2], 320)[0]; h = cv2.cvtColor(im, cv2.COLOR_RGB2HSV); k = '2D' if R.buehne(i).bild2d else p.licht; T.setdefault(k, []).append((im.astype(float) @ [.2126, .7152, .0722] / 255, h[..., 1] / 255.))
    for k, L in T.items(): hell, satt, tief = np.mean([l.mean() for l, _ in L]), np.mean([s.mean() for _, s in L]), np.mean([np.percentile(l, 2) for l, _ in L]); z = ZIEL.get(k, (0, 0)); print(f'Licht {k:7s} Helligkeit {hell:.2f} (Vorbild {z[0]}), Saettigung {satt:.2f} ({z[1]}), tiefstes Dunkel {tief:.2f} (.05-.17)' + ('   <- ABWEICHUNG' if abs(hell - z[0]) > .14 or abs(satt - z[1]) > .17 else ''))
    return e


def masse(b):
    """Detailmass (RGB): flach = Anteil 24-px-Kacheln fast ohne Struktur, fein = mittlere Feinstruktur, kanten = Kantenanteil, farben = Zahl der Farbtoene."""
    import cv2; b = cv2.resize(b, (960, 540), interpolation=cv2.INTER_AREA); L = cv2.cvtColor(b, cv2.COLOR_RGB2GRAY).astype(np.float32); k = lambda x: x[:528, :960].reshape(22, 24, 40, 24).transpose(0, 2, 1, 3).reshape(-1, 576).std(1); lab = cv2.cvtColor(cv2.resize(b, (240, 135), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2LAB) // 10
    return (k(L - cv2.GaussianBlur(L, (0, 0), 6)) < 1.6).mean(), np.median(k(L - cv2.GaussianBlur(L, (0, 0), 1.5))), (cv2.Canny(L.astype(np.uint8), 40, 110) > 0).mean(), len(np.unique(lab.reshape(-1, 3), axis=0))


def detail(R, O, datei):
    """Ist die Welt so voll wie im Vorbild? Vorbild = 270 Bilder aus 15 Rollen, Viertel / Mitte / Dreiviertel: flach .10 / .20 / .33, fein 1.5 / 3.3 / 5.5, kanten .037 / .059 / .090, farben 368 / 544 / 725."""
    Z = []; e = 0
    for (x, y), p in zip(R.grenzen(), R.PLAENE):
        m = masse(bilder_aus(datei, [(x + y) / 2], 960)[0]); Z.append(m); leer = m[0] > .38 or m[1] < .9; e += leer; print(f'{p.name} flach {m[0]:.2f} fein {m[1]:5.2f} kanten {m[2]:.3f} farben {m[3]:4d}' + ('   <- ZU LEER: Muster, Material mit Streuung oder Gegenstaende ergaenzen (welt.md 2)' if leer else ''))
    m = np.median(np.array(Z), 0); print(f'Mitte: flach {m[0]:.2f} (Vorbild .20)  fein {m[1]:.2f} (3.3)  kanten {m[2]:.3f} (.059)  farben {m[3]:.0f} (544)'); return e


def vergleich(R, O, datei):
    """VERGLEICH = [(Zeit, 'Blatt:Zeile,Spalte', 'Titel'), ...], Blatt = Nummer in references/frames (4x4 Felder)."""
    import cv2, glob
    V = sys.modules['film'].VERGLEICH; Z = []
    for t, wo, titel in V:
        bl, zs = wo.split(':'); z, s = [int(q) - 1 for q in zs.split(',')]; q = cv2.imread(glob.glob(os.path.join(WURZEL, 'references', 'frames', bl + '*.jpg'))[0]); h, w = q.shape[0] // 4, q.shape[1] // 4; a = cv2.resize(q[z * h:(z + 1) * h, s * w:(s + 1) * w], (960, 540), interpolation=cv2.INTER_CUBIC); b = cv2.resize(bilder_aus(datei, [t], 1920)[0][..., ::-1], (960, 540), interpolation=cv2.INTER_AREA).copy(); b[:] = b
        for im, txt in ((a, 'REFERENZ'), (b, 'MEIN BILD ' + zeit(t) + ' ' + titel)): cv2.putText(im, txt, (14, 526), 0, .7, (0, 0, 0), 5, 16); cv2.putText(im, txt, (14, 526), 0, .7, (255, 255, 255), 2, 16)
        Z.append(np.hstack([a, np.zeros((540, 8, 3), np.uint8), b]))
    n = 5
    for k in range(0, len(Z), n): p = os.path.join(O, f'vergleich_{k // n + 1}.jpg'); cv2.imwrite(p, np.vstack(Z[k:k + n]), [1, 90]); print(p)


def main():
    O = os.path.abspath(sys.argv[1]); import rendern; R = rendern.laden(O); w = sys.argv[2]; f = os.path.join(O, 'film.mp4'); f = f if os.path.exists(f) and '--entwurf' not in sys.argv else os.path.join(O, 'film_entwurf.mp4')
    if w == 'plan': plan(R, O)
    elif w == 'film': film(R, O, f)
    elif w == 'detail': detail(R, O, f)
    elif w == 'vergleich': vergleich(R, O, f)
    elif w == 'streifen':
        import cv2
        i = [p.name for p in R.PLAENE].index(sys.argv[3]); n = int(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[4].isdigit() else 12; a, b = R.grenzen()[i]; B = bilder_aus(f, [a + (b - a - .03) * k / (n - 1) for k in range(n)], 480); B += [np.zeros_like(B[0])] * (-n % 4); z = os.path.join(O, 'bau', f'streifen_{sys.argv[3]}.jpg'); cv2.imwrite(z, np.vstack([np.hstack(B[k:k + 4]) for k in range(0, len(B), 4)])[..., ::-1]); print(z)


if __name__ == '__main__': main()

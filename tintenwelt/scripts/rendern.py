#!/usr/bin/env python3
"""Rendert einen Film in Teilen. Jeder Schritt ist wiederholbar und macht nur, was fehlt.
  python3 scripts/rendern.py ORDNER brett               Storyboard pruefen und als brett.md schreiben
  python3 scripts/rendern.py ORDNER platten [--entwurf] Kulissen in Blender rendern (2 Prozesse)
  python3 scripts/rendern.py ORDNER bogen  [--entwurf]  je Plan 2 Standbilder -> bau/bogen_*.jpg
  python3 scripts/rendern.py ORDNER bilder [--entwurf]  Bilder malen, Teile von 40 Bildern, 4 Prozesse
  python3 scripts/rendern.py ORDNER film   [--entwurf]  Teile und Ton zusammenfuegen -> film.mp4
Zusatz: --nur p03,p07   --neu (platten: nach Aenderungen an assets/; bilder: nach Aenderungen an film.py oder engine/)"""
import sys, os, json, subprocess, time, argparse, importlib.util
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HIER, '..', 'engine'), os.path.join(HIER, '..', 'assets')]


def laden(ordner):
    import regie as R
    R.PLAENE.clear(); R.lade(ordner); s = importlib.util.spec_from_file_location('film', os.path.join(ordner, 'film.py')); m = importlib.util.module_from_spec(s); sys.modules['film'] = m; s.loader.exec_module(m); return R


def eine_platte(ordner, i, res, sp):
    """Laeuft im eigenen Prozess: Blender behaelt sonst alte Szenen im Speicher."""
    R = laden(ordner); import welt as W; p = R.PLAENE[i]; b = R.buehne(i)
    for k, ka in enumerate(p.kameras()):                                    # bei einer Fahrt zwei Platten: Anfang und Ende
        ziel = R.pfad_platte(p, res, k)
        if not os.path.exists(ziel): W.neu(); R.KULISSEN[p.kulisse](); W.licht(p.licht, **p.lichtwerte); W.kamera(ka[0], ka[1], fov=ka[2]); W.platte(ziel + '.tmp.npz', res, res * 9 // 16, sp); os.replace(ziel + '.tmp.npz', ziel)
    for bau, weg, name, s2 in b.d3:
        z2 = R.pfad_sprite(p, name, res)
        if not os.path.exists(z2): x, y = weg((b.t0 + b.t1) / 2); W.neu(); bau(x, y); W.licht(p.licht, **p.lichtwerte); W.kamera(p.kamera[0], p.kamera[1], fov=p.kamera[2]); W.sprite(z2 + '.tmp.npz', x, y, res, res * 9 // 16, min(sp, s2)); os.replace(z2 + '.tmp.npz', z2)


def fehlt(R, i, res):
    p = R.PLAENE[i]; b = R.buehne(i)
    if b.bild2d: return False
    return any(not os.path.exists(R.pfad_platte(p, res, k)) for k in range(len(p.kameras()))) or any(not os.path.exists(R.pfad_sprite(p, n, res)) for _, _, n, _ in b.d3)


def schlange(jobs, n):
    """Startet Befehle, hoechstens n zugleich."""
    lauf, schlecht = [], 0; jobs = list(jobs)
    while jobs or lauf:
        while jobs and len(lauf) < n: k, c = jobs.pop(0); lauf.append((k, subprocess.Popen(c, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True), time.time()))
        time.sleep(.3)
        for q in list(lauf):
            if q[1].poll() is not None:
                lauf.remove(q); o = q[1].stdout.read()
                if q[1].returncode: schlecht += 1; print(q[0], 'FEHLER\n', o[-1800:], flush=True)
                else: print(q[0], f'{time.time() - q[2]:.0f}s', ' '.join(l for l in o.splitlines() if l.startswith('Platte'))[-90:], flush=True)
    return schlecht


def teil(ordner, i, a, e, W, res, ziel):
    import cv2; cv2.setNumThreads(1); R = laden(ordner); b = R.buehne(i); H = W * 9 // 16; f = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '25', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '13', '-pix_fmt', 'yuv420p', '-threads', '1', ziel + '.tmp.mp4'], stdin=subprocess.PIPE)
    for k in range(a, e): f.stdin.write(R.malen(b, k / 25, W, H, res).tobytes())
    f.stdin.close(); assert f.wait() == 0; os.replace(ziel + '.tmp.mp4', ziel)


def main():
    a = argparse.ArgumentParser(); a.add_argument('ordner'); a.add_argument('was'); a.add_argument('rest', nargs='*'); a.add_argument('--entwurf', action='store_true'); a.add_argument('--nur'); a.add_argument('--neu', action='store_true'); a.add_argument('--samples', type=int); a = a.parse_args(); O = os.path.abspath(a.ordner)
    if a.was == '_platte': return eine_platte(O, *[int(q) for q in a.rest])
    if a.was == '_teil': return teil(O, *[int(q) for q in a.rest[:5]], a.rest[5])
    if a.was == '_bogen': return bogen_teil(O, *[int(q) for q in a.rest])
    R = laden(O); os.makedirs(os.path.join(O, 'bau', 'platten'), exist_ok=True); os.makedirs(os.path.join(O, 'bau', 'teile'), exist_ok=True); res, W = (960, 960) if a.entwurf else (1920, 1920); nur = set(a.nur.split(',')) if a.nur else None; I = [i for i, p in enumerate(R.PLAENE) if not nur or p.name in nur]; ich = [sys.executable, '-W', 'ignore', os.path.abspath(__file__), O]
    if a.was == 'brett': import pruefen; return pruefen.brett(R, O)
    if a.was == 'platten':
        J, da = [], set()
        if a.neu: [os.remove(q) for i in I for q in [R.pfad_platte(R.PLAENE[i], res, k) for k in range(len(R.PLAENE[i].kameras()) if R.PLAENE[i].kamera else 0)] if os.path.exists(q)]                # nach Aenderungen an assets/
        for i in I:
            p = R.PLAENE[i]; k = '+'.join(p.schluessel_(q) for q in range(len(p.kameras()) if p.kamera else 0)) + (p.name if R.buehne(i).d3 else '')
            if fehlt(R, i, res) and k not in da: da.add(k); J.append((p.name, ich + ['_platte', str(i), str(res), str(a.samples or (10 if a.entwurf else p.samples))]))
        print(len(J), 'Platten zu rendern', flush=True); sys.exit(schlange(J, 2))
    if a.was == 'bogen':
        n = 4; J = [(f'bogen{k}', ich + ['_bogen', str(k), str(n), str(res)]) for k in range(n)]; s = schlange(J, n); import cv2, numpy as np
        B = [cv2.imread(os.path.join(O, 'bau', f'b_{p.name}_{q}.jpg')) for i, p in enumerate(R.PLAENE) if i in I for q in (0, 1)]; B = [q for q in B if q is not None]; leer = np.zeros_like(B[0])
        for k in range(0, len(B), 12): q = B[k:k + 12]; q += [leer] * (-len(q) % 4); z = os.path.join(O, 'bau', f'bogen_{k // 12 + 1}.jpg'); cv2.imwrite(z, np.vstack([np.hstack(q[j:j + 4]) for j in range(0, len(q), 4)]), [1, 88]); print(z)
        sys.exit(s)
    if a.was in ('bilder', 'film'):
        J, liste = [], []; G = R.grenzen(); art = 'e' if a.entwurf else 'f'
        for i, p in enumerate(R.PLAENE):
            x, y = round(G[i][0] * 25), round(G[i][1] * 25)
            for s in range(x, y, 40): z = os.path.join(O, 'bau', 'teile', f'{art}_{p.name}_{s:06d}_{min(y, s + 40)}.mp4'); liste.append(z); i in I and (nur or a.neu or not os.path.exists(z)) and a.was == 'bilder' and J.append((os.path.basename(z), ich + ['_teil', str(i), str(s), str(min(y, s + 40)), str(W), str(res), z]))
        if a.was == 'bilder': print(len(J), 'Teile', flush=True); sys.exit(schlange(J, 4))
        l = os.path.join(O, 'bau', 'liste.txt'); open(l, 'w').write(''.join(f"file '{z}'\n" for z in liste)); ton = os.path.join(O, 'ton.wav') if os.path.exists(os.path.join(O, 'ton.wav')) else os.path.join(O, 'stimme.wav'); ziel = os.path.join(O, 'film_entwurf.mp4' if a.entwurf else 'film.mp4')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-i', ton, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-r', '25', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', ziel], check=True); print(ziel, os.path.getsize(ziel) // 1024, 'KB')


def bogen_teil(O, k, n, res):
    import cv2; cv2.setNumThreads(1); R = laden(O); G = R.grenzen()
    for i, p in enumerate(R.PLAENE):
        if i % n != k: continue
        b = R.buehne(i)
        for q, u in ((0, .22), (1, .80)):
            t = G[i][0] + (G[i][1] - G[i][0]) * u
            try: im = R.malen(b, t, 960, 540, res)
            except FileNotFoundError: continue
            im = cv2.resize(im, (640, 360), interpolation=cv2.INTER_AREA)[..., ::-1].copy(); cv2.putText(im, f'{p.name} {t:.2f}s', (8, 352), 0, .5, (0, 0, 0), 3, 16); cv2.putText(im, f'{p.name} {t:.2f}s', (8, 352), 0, .5, (0, 255, 255), 1, 16); cv2.imwrite(os.path.join(O, 'bau', f'b_{p.name}_{q}.jpg'), im)


if __name__ == '__main__': main()

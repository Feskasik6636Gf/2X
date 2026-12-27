#!/usr/bin/env python3
"""text.txt -> stimme.wav  (Fish Audio). Zeilen: ROLLE: Satz.   Rollen stehen in sprecher.json: {"ERZ": {"id": "...", "tempo": 1.0, "db": 0}}.
Zeile genauer:  ROLLE(+.4,-3): [flüsternd] Satz.   +.4 = so viel Sekunden mehr Pause davor, -3 = so viel dB leiser (Gefuehl hoerbar machen).
Gefuehl steht in eckigen Klammern am Satzanfang, wird gespielt, nicht gesprochen und nie untertitelt.
Benutzung: python3 scripts/stimme.py FILMORDNER [--pause .26] [--neu] [--zeile 3,7]   (--zeile: nur diese Zeilen neu sprechen, Zaehlung ab 1)
Kein Schluessel im Code: in der Claude-Umgebung setzt der Proxy ihn ein, sonst Umgebungsvariable FISH_API_KEY."""
import sys, os, json, re, subprocess, hashlib, urllib.request, time, argparse
import numpy as np, soundfile as sf
SR = 48000


def hole(text, vid, modell='s2.1-pro-free'):
    k = {'Content-Type': 'application/json', 'model': modell}; os.environ.get('FISH_API_KEY') and k.update(Authorization='Bearer ' + os.environ['FISH_API_KEY'])
    for i in range(5):
        try: return urllib.request.urlopen(urllib.request.Request('https://api.fish.audio/v1/tts', json.dumps(dict(text=text, reference_id=vid, format='mp3')).encode(), k), timeout=120).read()
        except Exception as e: print('  noch einmal:', e, flush=True); time.sleep(3 * (i + 1))
    raise SystemExit('Fish Audio antwortet nicht')


def schneide(x, schwelle=.012, vor=.02, nach=.06):
    n = SR // 100; r = np.array([np.abs(x[i:i + n]).max() for i in range(0, len(x) - n, n)]); q = np.where(r > schwelle)[0]
    return x if not len(q) else x[max(0, q[0] * n - int(vor * SR)):min(len(x), (q[-1] + 1) * n + int(nach * SR))]


def lufs(x):
    p = '/tmp/_l%d.wav' % os.getpid(); sf.write(p, x, SR); o = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr; os.remove(p); m = re.findall(r'I:\s+(-?[\d.]+) LUFS', o); return float(m[-1]) if m else -20


def main():
    a = argparse.ArgumentParser(); a.add_argument('ordner'); a.add_argument('--pause', type=float, default=.26); a.add_argument('--neu', action='store_true'); a.add_argument('--zeile', default=''); a = a.parse_args(); os.chdir(a.ordner); os.makedirs('bau/stimme', exist_ok=True)
    S = json.load(open('sprecher.json')); Z = [z.strip() for z in open('text.txt', encoding='utf8') if z.strip() and not z.startswith('#')]; T, zeilen, t = [], [], .12; T.append(np.zeros(int(t * SR), np.float32))
    nochmal = {int(q) for q in a.zeile.split(',') if q}
    for nr, z in enumerate(Z, 1):
        m = re.match(r'([A-ZÄÖÜ_0-9]+)\s*(?:\(([-+.\d]*)(?:,\s*([-+.\d]+))?\))?\s*:\s*(.*)', z); assert m, 'Zeile %d nicht lesbar: %s' % (nr, z); rolle, extra, laut, satz = m.groups(); s = S[rolle]; k = hashlib.md5((satz + s['id']).encode()).hexdigest()[:10]; p = f'bau/stimme/{k}.mp3'
        if a.neu or nr in nochmal or not os.path.exists(p): open(p, 'wb').write(hole(satz, s['id']))
        w = p[:-4] + '.wav'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-ac', '1', '-ar', str(SR), '-af', f"highpass=f=70,atempo={s.get('tempo', 1.)}", w], check=True); x, _ = sf.read(w, dtype='float32'); x = schneide(x); x = x * 10 ** ((-19 + s.get('db', 0) + float(laut or 0) - lufs(np.tile(x, max(1, int(np.ceil(3 * SR / len(x))))))) / 20)
        pause = a.pause + (float(extra) if extra else 0)
        if zeilen: n = max(0, int(pause * SR)); T.append(np.zeros(n, np.float32)); t += n / SR
        zeilen.append(dict(nr=nr, rolle=rolle, text=re.sub(r'\s*\[[^\]]*\]\s*', ' ', satz).strip(), t0=round(t, 3), t1=round(t + len(x) / SR, 3))); T.append(x); t += len(x) / SR; print(f"{zeilen[-1]['t0']:6.2f}-{t:6.2f} {rolle:8s} {satz}", flush=True)
    x = np.concatenate(T + [np.zeros(int(.3 * SR), np.float32)]); sf.write('stimme.wav', np.clip(x, -.98, .98), SR); json.dump(zeilen, open('zeilen.json', 'w'), ensure_ascii=False, indent=1); n = sum(len(z['text'].split()) for z in zeilen); print(f'{t:.1f} s, {n} Woerter, {n / t * 60:.0f} je Minute')


if __name__ == '__main__': main()

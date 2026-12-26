#!/usr/bin/env python3
"""stimme.wav (oder fertige Aufnahme) -> woerter.json mit Anfang und Ende jedes Worts.
Benutzung: python3 scripts/zeiten.py FILMORDNER [--sprache de] [--modell small]
Gibt es zeilen.json oder text.txt, bleibt der Wortlaut genau so; sonst zaehlt, was gehoert wurde."""
import sys, os, json, re, argparse, difflib
def norm(s): return re.sub(r'[^a-zäöüß0-9]', '', s.lower())


def main():
    a = argparse.ArgumentParser(); a.add_argument('ordner'); a.add_argument('--sprache', default='de'); a.add_argument('--modell', default='small'); a = a.parse_args(); os.chdir(a.ordner)
    if not os.path.exists('stimme.wav'):
        import glob, subprocess
        q = [p for e in ('mp3', 'm4a', 'wav', 'ogg', 'opus') for p in glob.glob('*.' + e)]; assert q, 'Keine Aufnahme im Ordner'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', q[0], '-ac', '1', '-ar', '48000', 'stimme.wav'], check=True)
    from faster_whisper import WhisperModel
    import soundfile as sf, numpy as np
    M = WhisperModel(a.modell, device='cpu', compute_type='int8', cpu_threads=4); Z = json.load(open('zeilen.json')) if os.path.exists('zeilen.json') else None; x, sr = sf.read('stimme.wav', dtype='float32'); x = x if x.ndim == 1 else x.mean(1); O = []

    def hoere(y, vers, prompt=None):
        import scipy.signal as ss
        y16 = ss.resample_poly(y, 16000, sr).astype(np.float32); s, _ = M.transcribe(y16, language=a.sprache, word_timestamps=True, beam_size=3, condition_on_previous_text=False, initial_prompt=prompt); return [dict(w=w.word.strip(), t0=w.start + vers, t1=w.end + vers) for q in s for w in q.words]
    if Z:
        for i, z in enumerate(Z):                                            # jede Zeile fuer sich: keine Verschiebung
            v = max(0, z['t0'] - .15); h = hoere(np.concatenate([x[int(v * sr):int((z['t1'] + .15) * sr)], np.zeros(int(.4 * sr), np.float32)]), v, z['text']); O += angleichen(z['text'].split(), h, z['t0'], z['t1'], i, z['rolle'])
    else:
        h = hoere(x, 0); t = open('text.txt', encoding='utf8').read() if os.path.exists('text.txt') else None; O = angleichen(re.sub(r'(?m)^[A-ZÄÖÜ_0-9]+\s*(\([^)]*\))?:', '', t).split(), h, h[0]['t0'], h[-1]['t1'], 0, 'ERZ') if t else [dict(**w, zeile=0, rolle='ERZ') for w in h]
        n = 0
        for w in O: w['zeile'] = n; n += bool(re.search(r'[.!?…]["“”»«]?$', w['w']))
    json.dump(dict(woerter=[{**w, 't0': round(w['t0'], 3), 't1': round(w['t1'], 3)} for w in O]), open('woerter.json', 'w'), ensure_ascii=False, indent=0); print(len(O), 'Woerter;', ' '.join(f"{w['w']}@{w['t0']:.2f}" for w in O))


def angleichen(soll, h, t0, t1, zeile, rolle):
    """Legt den bekannten Wortlaut auf die gehoerten Zeiten, Luecken werden nach Laenge gefuellt."""
    A, B = [norm(w) for w in soll], [norm(w['w']) for w in h]; T = [None] * len(soll)
    for op, i0, i1, j0, j1 in difflib.SequenceMatcher(None, A, B, False).get_opcodes():
        if op == 'equal' or (op == 'replace' and i1 - i0 == j1 - j0):
            for i, j in zip(range(i0, i1), range(j0, j1)): T[i] = (h[j]['t0'], h[j]['t1'])
        elif op == 'replace':
            a, b = h[j0]['t0'], h[j1 - 1]['t1']; L = [len(q) + 1 for q in A[i0:i1]]; s = a
            for i, l in zip(range(i0, i1), L): e = s + (b - a) * l / sum(L); T[i] = (s, e); s = e
    i = 0
    while i < len(T):
        if T[i] is None:
            j = i
            while j < len(T) and T[j] is None: j += 1
            a = T[i - 1][1] if i else t0; b = T[j][0] if j < len(T) else t1; L = [len(q) + 1 for q in A[i:j]]; s = a
            for k, l in zip(range(i, j), L): e = s + max(.05, (b - a)) * l / sum(L); T[k] = (s, e); s = e
            i = j
        i += 1
    if T: T[0] = (min(T[0][0], max(t0, T[0][0] - .2)) if T[0][0] - t0 > .4 else max(t0, min(T[0][0], T[0][1])), T[0][1])
    return [dict(w=w, t0=max(t0, a), t1=min(max(b, a + .04), t1 + .05), zeile=zeile, rolle=rolle) for w, (a, b) in zip(soll, T)]


if __name__ == '__main__': main()

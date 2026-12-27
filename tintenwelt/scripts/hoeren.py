#!/usr/bin/env python3
"""Hoert die Aufnahme ab und vergleicht sie mit dem Text: falsche Woerter, verschluckte Enden, zu schnell, zu lange Pausen.
Benutzung: python3 scripts/hoeren.py FILMORDNER [--modell large-v3-turbo]
Schlechte Zeilen danach: python3 scripts/stimme.py FILMORDNER --zeile 3,7   (Schreibweise aendern, wenn es zweimal falsch bleibt)"""
import sys, os, json, re, argparse, difflib
EINER = 'null eins zwei drei vier fünf sechs sieben acht neun zehn elf zwölf dreizehn vierzehn fünfzehn sechzehn siebzehn achtzehn neunzehn'.split(); ZEHN = '_ _ zwanzig dreißig vierzig fünfzig sechzig siebzig achtzig neunzig'.split()


def zahl(n):
    if n < 20: return EINER[n]
    if n < 100: e = '' if n % 10 == 0 else ('ein' if n % 10 == 1 else EINER[n % 10]) + 'und'; return e + ZEHN[n // 10]
    if n < 1000: return ('ein' if n // 100 == 1 else EINER[n // 100]) + 'hundert' + (zahl(n % 100) if n % 100 else '')
    if n < 1000000: return ('ein' if n // 1000 == 1 else zahl(n // 1000)) + 'tausend' + (zahl(n % 1000) if n % 1000 else '')
    return str(n)


def norm(s): s = re.sub(r'(?<=\d)[.](?=\d{3})', '', s); s = s.replace('€', ' euro ').replace('%', ' prozent '); s = re.sub(r'\d+', lambda m: zahl(int(m[0])), s); return re.sub(r'[^a-zäöüß]', '', s.lower()).replace('ß', 'ss')      # zusammen: "Bus fahren" = "Busfahren"


def main():
    a = argparse.ArgumentParser(); a.add_argument('ordner'); a.add_argument('--modell', default='large-v3-turbo'); a = a.parse_args(); O = a.ordner
    import soundfile as sf, numpy as np, scipy.signal as ss
    from faster_whisper import WhisperModel
    M = WhisperModel(a.modell, device='cpu', compute_type='int8', cpu_threads=4); Z = json.load(open(os.path.join(O, 'zeilen.json'))); x, sr = sf.read(os.path.join(O, 'stimme.wav'), dtype='float32'); x = x if x.ndim == 1 else x.mean(1); schlecht = []; tempo = []; T = ['| Nr. | Rolle | Text | Gehört | gleich | W/min | Pause davor | Urteil |', '|---|---|---|---|---|---|---|---|']; vor = 0
    for i, z in enumerate(Z):
        y = np.concatenate([np.zeros(sr // 5, np.float32), x[int(max(0, z['t0'] - .04) * sr):int((z['t1'] + .06) * sr)], np.zeros(sr // 2, np.float32)]); s, _ = M.transcribe(ss.resample_poly(y, 16000, sr).astype(np.float32), language='de', beam_size=5, condition_on_previous_text=False); g = ' '.join(q.text.strip() for q in s); A, B = norm(z['text']), norm(g); k = difflib.SequenceMatcher(None, A, B, False).ratio(); d = z['t1'] - z['t0']; w = len(z['text'].split()); v = w / d * 60; grund = []
        if k < .90: grund.append('anders gehört')
        if A and B and A[-3:] != B[-3:]: grund.append('Ende prüfen')
        if w >= 5 and not 130 <= v <= 290: grund.append('Tempo')
        grund and schlecht.append(z.get('nr', i + 1)); w >= 5 and tempo.append(v); T.append(f"| {z.get('nr', i + 1)} | {z['rolle']} | {z['text']} | {g} | {k * 100:.0f} % | {v:.0f} | {z['t0'] - vor:.2f} s | {', '.join(grund) or 'ok'} |"); vor = z['t1']; print(T[-1], flush=True)
    open(os.path.join(O, 'hoeren.md'), 'w').write('\n'.join(T) + '\n'); print(f'{len(Z)} Zeilen, auffaellig: {schlecht or "keine"}, Tempo im Satz {np.mean(tempo or [0]):.0f} W/min')


if __name__ == '__main__': main()

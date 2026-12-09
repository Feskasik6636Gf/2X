# Shrink voice pauses >=0.3 s to 0.2 s (energy-based, PITFALLS 87), remap Whisper word times. Writes public/audio/vo.wav, _work/words.json, _work/timemap.json
import json, subprocess, numpy as np, soundfile as sf, sys, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(R, "_work/vo_src.mp3"); tmp = os.path.join(R, "_work/vo48.wav")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-ar", "48000", "-ac", "1", tmp], check=True)
a, sr = sf.read(tmp, dtype="float32")
hop = int(sr * 0.01); n = len(a) // hop
db = 20 * np.log10(np.sqrt(np.mean(a[:n * hop].reshape(n, hop) ** 2, axis=1)) + 1e-9)
sil = db < -45
runs = []; i = 0
while i < n:
    if sil[i]:
        j = i
        while j < n and sil[j]: j += 1
        runs.append((i, j)); i = j
    else: i += 1
KEEP = 0.2
segs = []  # (src_start, src_end) kept
cur = 0.0; cuts = []
for i, j in runs:
    t0, t1 = i * 0.01, j * 0.01
    if t0 == 0: cur = max(cur, t1 - 0.0); continue   # leading silence: drop fully
    if j == n: segs.append((cur, t0 + 0.15)); cur = None; break
    if t1 - t0 >= 0.3:
        mid = (t0 + t1) / 2
        segs.append((cur, mid - KEEP / 2)); cur = mid + KEEP / 2
if cur is not None: segs.append((cur, len(a) / sr))
out = []; tmap = []; T = 0.0
for s0, s1 in segs:
    i0, i1 = int(s0 * sr), int(s1 * sr); c = a[i0:i1].copy(); f = min(240, len(c) // 4)
    c[:f] *= np.linspace(0, 1, f); c[-f:] *= np.linspace(1, 0, f)
    out.append(c); tmap.append([s0, s1, T]); T += (i1 - i0) / sr
vo = np.concatenate(out)
os.makedirs(os.path.join(R, "public/audio"), exist_ok=True)
sf.write(os.path.join(R, "public/audio/vo.wav"), vo, sr, subtype="PCM_24")
def mp(t):
    for s0, s1, T0 in tmap:
        if t <= s1: return T0 + max(0, t - s0)
    return T
W = json.load(open(os.path.join(R, "_work/words_raw.json")))
WW = [[w, round(mp(s), 3), round(mp(e), 3)] for w, s, e in W]
json.dump(WW, open(os.path.join(R, "_work/words.json"), "w"), ensure_ascii=False)
json.dump(tmap, open(os.path.join(R, "_work/timemap.json"), "w"))
print("dur %.2f -> %.2f s, %d cuts, %d words" % (len(a) / sr, T, len(tmap) - 1, len(WW)))

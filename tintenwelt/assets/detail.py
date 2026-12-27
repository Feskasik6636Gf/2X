"""Feinzeug, das die Welt voll macht: Blaetter, Rasenhalme, Efeu, Kiesel, Laub am Boden, Waren, Kabel, Kleinkram.
Alles Kleine steckt in EINEM Gitter mit Farbe je Ecke (vfarbe), darum kosten 50 000 Halme fast keine Zeit."""
import math, random, bpy, numpy as np
from mathutils import noise, Vector
from welt import *
import welt as WE
import zeichnen as Z


def _lin(farben): return np.array([lin(c) for c in farben], np.float32)


def netz(V, F, C, mat=None, name='fein'):
    """Ein Gitter aus numpy: V (n,3), F (m,3 oder 4), C (n,3) lineare Farbe je Punkt."""
    V, F, C = np.asarray(V, np.float32), np.asarray(F, np.int32), np.asarray(C, np.float32); me = bpy.data.meshes.new(name); n, m, k = len(V), len(F), F.shape[1]
    me.vertices.add(n); me.vertices.foreach_set('co', V.ravel()); me.loops.add(m * k); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(m); me.polygons.foreach_set('loop_start', np.arange(0, m * k, k, dtype=np.int32)); me.update(calc_edges=True); me.validate()
    a = me.color_attributes.new('f', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.column_stack([np.clip(C, 0, 1), np.ones(n)]).astype(np.float32).ravel()); return WE._setze(me, mat or vfarbe(), name=name)


def streuen(V0, F0, P, dreh_, skal, farbe, C0=None, mat=None, kipp=None):
    """Eine kleine Form (V0, F0) an vielen Orten P (n,3), gedreht um z (rad), skaliert, je Stueck eine Farbe (n,3). C0 = Helligkeit je Punkt."""
    V0, P, F0 = np.asarray(V0, np.float32), np.asarray(P, np.float32), np.asarray(F0, np.int32); n, k = len(P), len(V0); q = V0[None] * np.asarray(skal, np.float32).reshape(n, 1, -1); c, s = np.cos(dreh_)[:, None], np.sin(dreh_)[:, None]
    if kipp is not None: ck, sk = np.cos(kipp)[:, None], np.sin(kipp)[:, None]; q = np.dstack([q[..., 0], q[..., 1] * ck - q[..., 2] * sk, q[..., 1] * sk + q[..., 2] * ck])
    q = np.dstack([q[..., 0] * c - q[..., 1] * s, q[..., 0] * s + q[..., 1] * c, q[..., 2]]) + P[:, None]; F = (F0[None] + (np.arange(n) * k)[:, None, None]).reshape(-1, F0.shape[1]); C = np.repeat(np.asarray(farbe, np.float32)[:, None], k, 1) * (1 if C0 is None else np.asarray(C0, np.float32)[None, :, None]); return netz(q.reshape(-1, 3), F, C.reshape(-1, 3), mat)


# ---------------------------------------------------------------- Blaetter
def blaetter(P, NN, groesse=.10, farben=('#4f9a35', '#6fb53f', '#3f8630', '#8cc44c'), seed=1, schlank=.62, streuung=.55, haengen=.5):
    """Einzelne Blaetter an Punkten P mit Richtung NN: Raute mit Mittelrippe, haengen leicht nach unten. Farbe je Blatt."""
    r = np.random.default_rng(seed); P, NN = np.asarray(P, np.float32), np.asarray(NN, np.float32); n = len(P); N_ = NN + r.normal(0, streuung, (n, 3)); N_ /= np.linalg.norm(N_, axis=1, keepdims=True) + 1e-6
    t = np.array([0, 0, -haengen], np.float32) + r.normal(0, .55, (n, 3)) + NN * .25; t -= (t * N_).sum(1, keepdims=True) * N_; t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-6; b = np.cross(N_, t); g = (groesse * r.uniform(.65, 1.3, n))[:, None]
    a = P - t * g * .3; sp = P + t * g * .75 - N_ * g * .16; m = P + t * g * .16 - N_ * g * .02; l = m - b * g * schlank * .5 + N_ * g * .10; q = m + b * g * schlank * .5 + N_ * g * .10; V = np.stack([a, l, sp, q, m], 1).reshape(-1, 3); B = (np.arange(n) * 5)[:, None, None]
    F = (np.array([[0, 4, 1], [1, 4, 2], [0, 3, 4], [4, 3, 2]])[None] + B).reshape(-1, 3); c = _lin(farben)[r.integers(0, len(farben), n)] * r.uniform(.75, 1.25, (n, 1)); C = np.stack([c * .72, c * 1.0, c * 1.18, c * .92, c * .86], 1).reshape(-1, 3); return netz(V, F, C, vfarbe(.62, .28))


def krone(kugeln, dicht=1., groesse=.10, farben=('#4f9a35', '#6fb53f', '#3f8630', '#8cc44c'), seed=1, kern='#2f6a2a'):
    """Laub um mehrere Kugeln (x, y, z, r): dunkler Kern, darauf Tausende Blaetter nur aussen."""
    r = np.random.default_rng(seed); K = np.array(kugeln, np.float32); PP, NN = [], []; km = laub(kern)
    for i, (x, y, z, q) in enumerate(K):
        kugel(x, y, z, q * .90, km, (1, 1, .95), 3, .12, i % 7); n = int(4 * math.pi * q * q / (groesse * groesse * .30) * dicht); d = r.normal(0, 1, (n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); p = K[i, :3] + d * q * r.uniform(.90, 1.10, (n, 1)); ok = np.ones(n, bool)
        for j, o in enumerate(K): ok &= (np.linalg.norm(p - o[:3], axis=1) > o[3] * .88) if j != i else True
        PP.append(p[ok]); NN.append(d[ok])
    return blaetter(np.vstack(PP), np.vstack(NN), groesse, farben, seed)


def efeu(b=1.6, h=2.4, groesse=.085, dicht=.55, seed=1, farben=('#3f7f35', '#5a9a3f', '#2f6a30', '#79b04a'), von='unten'):
    """Ranken an einer Wand in der Ebene y = 0 (Vorderseite -y), x-Mitte 0, ab z = 0. In ort() setzen. von = 'unten' oder 'oben' (haengt)."""
    r = np.random.default_rng(seed); n = int(b * h / (groesse ** 2 * .34) * dicht * 2.2); x, z = r.uniform(-b / 2, b / 2, n), r.uniform(0, h, n); u = z / h if von == 'unten' else 1 - z / h; f = np.array([noise.noise(Vector((a * 1.7 + seed * 9.1, c * 1.3, 0))) + .5 * noise.noise(Vector((a * 4.3, c * 3.7, seed * 1.0))) for a, c in zip(x, z)]); ok = f * .75 + .62 - u * 1.05 - np.abs(x / b * 2) ** 3 * .5 > 0; x, z = x[ok], z[ok]; n = len(x)
    P = np.column_stack([x, -r.uniform(.02, .11, n), z]); blaetter(P, np.tile([0, -1., .25], (n, 1)), groesse, farben, seed, .8, .45, .8); m = holz('#6b4a2a', 'z'); R = random.Random(seed)
    for i in range(3): x0 = R.uniform(-b * .3, b * .3); rohr([(x0 + math.sin(j * 1.1 + i) * .10, -.015, h * .8 * j / 9 if von == 'unten' else h - h * .8 * j / 9) for j in range(10)], .012, m, 6)


def rasen(x0, x1, y0, y1, n=26000, z=0., h=.085, seed=2, farben=('#6fae35', '#5a9a2e', '#86c040', '#4c8a2c', '#a5cc4e'), frei=None, innen=None, nah=0., blumen=0., steine=0):
    """Einzelne Halme in Bueschelinseln. frei(x, y) oder innen(x, y) -> bool-Feld. nah > 0 legt mehr Halme an den vorderen Rand. blumen = Anteil Gaensebluemchen und Loewenzahn."""
    r = np.random.default_rng(seed); u = r.random(n); y = y0 + (y1 - y0) * u ** (1 + nah); x = r.uniform(x0, x1, n); nb = max(1, n // 14); k = r.integers(0, nb, n // 2); x[:n // 2] = x[k] + r.normal(0, .035, n // 2); y[:n // 2] = y[k] + r.normal(0, .035, n // 2); ok = np.ones(n, bool)
    if innen is not None: ok &= innen(x, y)
    if frei is not None: ok &= ~frei(x, y)
    x, y = x[ok], y[ok]; n = len(x)
    if not n: return
    in_b = (np.arange(len(ok)) < len(ok) // 2)[ok]; hh = h * r.uniform(.45, 1.1, n) * np.where(in_b, 1.45, .8); a = r.uniform(0, 2 * math.pi, n); w = .0055 + hh * .035; nx, ny = np.cos(a), np.sin(a); bx, by = r.normal(0, .35, n) * hh, r.normal(0, .35, n) * hh; P = np.column_stack([x, y, np.full(n, z)]); s = np.column_stack([nx * w, ny * w, 0 * w]); mi = P + np.column_stack([bx * .35, by * .35, hh * .58]); sp = P + np.column_stack([bx, by, hh]); V = np.stack([P - s, P + s, mi + s * .75, mi - s * .75, sp], 1).reshape(-1, 3); B = (np.arange(n) * 5)[:, None, None]; F = (np.array([[0, 1, 2], [0, 2, 3], [3, 2, 4]])[None] + B).reshape(-1, 3); c = _lin(farben)[r.integers(0, len(farben), n)] * r.uniform(.8, 1.2, (n, 1)); C = np.stack([c * .55, c * .55, c * .95, c * .95, c * 1.25], 1).reshape(-1, 3); netz(V, F, C, vfarbe(.7, .3))
    if blumen:
        m = int(n * blumen); i = r.choice(n, m, replace=False); bluete(np.column_stack([x[i], y[i], z + h * r.uniform(.8, 1.5, m)]), seed=seed)
    if steine: i = r.choice(n, steine); kiesel(np.column_stack([x[i], y[i], np.full(steine, z)]), .035, seed=seed)


def bluete(P, r_=.024, seed=1, arten=(('#ffffff', '#ffcf3a'), ('#ffffff', '#ffcf3a'), ('#ffd83a', '#f2a81e'), ('#f58ab0', '#ffe08a'), ('#c9a4f0', '#ffe08a')), stiel=True):
    """Kleine Wiesenblumen: fuenf Blaetter und Mitte, Stiel bis zum Boden."""
    r = np.random.default_rng(seed); P = np.asarray(P, np.float32); n = len(P); k = r.integers(0, len(arten), n); V, F, H = [], [], []
    for j in range(6): a = j * math.pi / 3; b0 = len(V); V += [(0, 0, 0), (math.cos(a - .42) * .72, math.sin(a - .42) * .72, .10), (math.cos(a) * 1.05, math.sin(a) * 1.05, .06), (math.cos(a + .42) * .72, math.sin(a + .42) * .72, .10)]; F.append((b0, b0 + 1, b0 + 2, b0 + 3)); H += [.85, 1, 1, 1]
    kp = r.normal(.35, .3, n); d = r.uniform(0, 6.28, n); s = r_ * r.uniform(.7, 1.25, n); streuen(V, F, P, d, s, _lin([a[0] for a in arten])[k] * r.uniform(.9, 1.05, (n, 1)), H, vfarbe(.8, .25), kp)
    q = [(math.cos(j * math.pi / 3) * .36, math.sin(j * math.pi / 3) * .36, .10) for j in range(6)] + [(0, 0, .34)]; streuen(q, [(j, (j + 1) % 6, 6) for j in range(6)], P, d, s, _lin([a[1] for a in arten])[k], None, None, kp)
    if stiel: h = .12; streuen([(-.0025, 0, -h), (.0025, 0, -h), (.0025, 0, 0), (-.0025, 0, 0)], [(0, 1, 2, 3)], P, d, np.ones(n), np.tile(_lin(['#5a9a34']), (n, 1)))


def _ico():
    t = (1 + 5 ** .5) / 2; V = np.array([(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)], np.float32); V /= np.linalg.norm(V[0]); F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]; L, G, W_ = {}, [], [tuple(q) for q in V]
    def m(a, b):
        k = (min(a, b), max(a, b))
        if k not in L: q = np.array(W_[a]) + np.array(W_[b]); W_.append(tuple(q / np.linalg.norm(q))); L[k] = len(W_) - 1
        return L[k]
    for a, b, c in F: x, y, z = m(a, b), m(b, c), m(c, a); G += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
    return np.array(W_, np.float32), np.array(G)


def kiesel(P, r_=.03, farben=('#b9b0a2', '#9a948c', '#d6ccba', '#8a8078', '#c9b89a'), seed=1):
    """Flache runde Steinchen; P = Punkte am Boden."""
    r = np.random.default_rng(seed); P = np.asarray(P, np.float32); n = len(P); V, F = _ico(); s = r_ * r.uniform(.45, 1.5, (n, 1)) * np.column_stack([r.uniform(.8, 1.4, n), r.uniform(.8, 1.2, n), r.uniform(.4, .75, n)]); streuen(V, F, P, r.uniform(0, 6.28, n), s, _lin(farben)[r.integers(0, len(farben), n)] * r.uniform(.85, 1.12, (n, 1)), .8 + .25 * V[:, 2])


def kies(x0, x1, y0, y1, n=900, z=0., r_=.022, seed=3, rand=None, **k):
    r = np.random.default_rng(seed); y = r.uniform(y0, y1, n)
    if rand: m = n // 2; y[:m] = np.where(r.random(m) < .5, y0, y1) + r.normal(0, rand, m)
    kiesel(np.column_stack([r.uniform(x0, x1, n), y, np.full(n, z)]), r_, seed=seed, **k)


def laubstreu(x0, x1, y0, y1, n=60, z=.004, seed=1, farben=('#d9a03a', '#c9702a', '#8fae3f', '#e0b84a', '#a8582a'), groesse=.055):
    """Einzelne gefallene Blaetter auf Pflaster oder Rasen."""
    r = np.random.default_rng(seed); P = np.column_stack([r.uniform(x0, x1, n), r.uniform(y0, y1, n), np.full(n, z + .006)]); blaetter(P, np.tile([0, 0, 1.], (n, 1)), groesse, farben, seed, .7, .22, 0)


def fugengras(x0, x1, y0, y1, n=40, z=0., seed=1, h=.05):
    """Gras und Moos in Fugen und an Mauerfuessen."""
    r = np.random.default_rng(seed); m = 9; cx, cy = np.repeat(r.uniform(x0, x1, n), m), np.repeat(r.uniform(y0, y1, n), m); q = np.column_stack([cx + r.normal(0, .022, n * m), cy + r.normal(0, .012, n * m)]); _halme(q, z, h, seed)


def _halme(q, z, h, seed, farben=('#6f9a3a', '#86b048', '#5a8430')):
    r = np.random.default_rng(seed); n = len(q); hh = h * r.uniform(.5, 1.2, n); a = r.uniform(0, 6.28, n); w = .005; P = np.column_stack([q, np.full(n, z)]); s = np.column_stack([np.cos(a) * w, np.sin(a) * w, 0 * a]); sp = P + np.column_stack([r.normal(0, .4, n) * hh, r.normal(0, .4, n) * hh, hh]); V = np.stack([P - s, P + s, sp], 1).reshape(-1, 3); c = _lin(farben)[r.integers(0, len(farben), n)] * r.uniform(.8, 1.2, (n, 1)); C = np.stack([c * .6, c * .6, c * 1.2], 1).reshape(-1, 3); netz(V, np.arange(n * 3).reshape(-1, 3), C, vfarbe(.75, .25))


# ---------------------------------------------------------------- Bluehendes und Buschiges
def blumenbeet(x, y, z=0, b=1., t=.3, h=.26, farben=('#d92e2a', '#f07a3a', '#ffffff'), seed=1, dicht=1.):
    """Beet, Kasten oder Topf voller Blaetter und Blueten."""
    r = np.random.default_rng(seed); n = int(b * t * 2600 * dicht) + 40; P = np.column_stack([x + r.uniform(-b / 2, b / 2, n), y + r.uniform(-t / 2, t / 2, n), z + h * r.uniform(.1, .85, n)]); blaetter(P, np.column_stack([r.normal(0, .5, n), -np.abs(r.normal(.5, .4, n)), np.full(n, .7)]), .06, ('#4c8a34', '#63a43f', '#3c7a30'), seed, .7, .4, .2); m = int(b * t * 330 * dicht) + 8; Q = np.column_stack([x + r.uniform(-b / 2, b / 2, m), y + r.uniform(-t / 2, t / 2, m) - .02, z + h * r.uniform(.72, 1.12, m)]); bluete(Q, .036, seed, tuple((c, '#ffd24a' if c != '#ffd24a' else '#a8652a') for c in farben), False)


def topf(x, y, z=0, r=.16, h=.24, farbe='#c2643a', art='blumen', seed=1, farben=('#d92e2a', '#ffffff', '#f2a02e')):
    """Terrakottatopf mit Blumen, Kugelbusch oder Kraeutern."""
    dreh(x, y, z, [(0, 0), (r * .70, 0), (r * .94, h * .82), (r * 1.06, h * .82), (r * 1.06, h), (r * .88, h), (r * .85, h * .86), (0, h * .86)], matt(farbe, .85, .14, 3.), 26)
    if art == 'busch': krone([(x, y, z + h + r * .95, r * 1.35)], 1.2, r * .34, seed=seed)
    else: blumenbeet(x, y, z + h * .8, r * 1.7, r * 1.7, r * 1.7, farben, seed, 1.5)


def ampel(x, y, z, r=.17, seed=1, farben=('#e94f8a', '#ffffff', '#c22e6a')):
    """Haengekorb mit Blumen, z = Haken."""
    m = matt('#2a2540', .5); [rohr([(x, y, z), (x + math.cos(a) * r, y + math.sin(a) * r, z - .34)], .004, m, 6) for a in (0, 2.1, 4.2)]; dreh(x, y, z - .50, [(0, 0), (r * .6, .03), (r * 1.02, .16), (0, .16)], holz('#8a5a34', 'z'), 18); krone([(x, y, z - .32, r * 1.05)], .7, .06, seed=seed); g = np.random.default_rng(seed); d = g.normal(0, 1, (46, 3)); d[:, 1] = -np.abs(d[:, 1]); d /= np.linalg.norm(d, axis=1, keepdims=True); bluete(np.array([x, y, z - .32]) + d * r * 1.22, .034, seed, tuple((c, '#ffe08a') for c in farben), False)


# ---------------------------------------------------------------- Waren und Kleinkram
def flaschen(x, y, z, b=.6, seed=1, n=None):
    R = random.Random(seed); n = n or max(2, int(b / .10)); [dreh(x - b / 2 + b * (i + .5) / n, y + R.uniform(-.02, .02), z, [(0, 0), (.032, 0), (.034, .02), (.034, .15 * q), (.013, .20 * q), (.013, .26 * q), (.017, .26 * q), (.017, .28 * q), (0, .28 * q)], matt(R.choice(['#3f7a4a', '#7a2f2a', '#d9b04a', '#2f5f7a', '#a8b84a']), .15, .05), 14) for i in range(n) for q in [R.uniform(.8, 1.05)]]


def glaeser(x, y, z, b=.6, seed=1, h=.15):
    """Marmelade, Gewuerze, Nudeln: Glas mit Etikett und Deckel."""
    R = random.Random(seed); n = max(2, int(b / .13)); WC = ['#c23a2a', '#e08a2a', '#7a2a4a', '#d9c06a', '#5a8a3a', '#8a5a34']; DC = ['#d9342a', '#f1ece0', '#2f6fb8', '#e9b23a']
    for i in range(n): q = x - b / 2 + b * (i + .5) / n; k = h * R.uniform(.8, 1.15); zyl(q, y, z, .046, k, matt(R.choice(WC), .15, .08), seg=18, rund=.01); zyl(q, y, z + k, .049, .026, matt(R.choice(DC), .5), seg=18, rund=.004); zyl(q, y, z + k * .28, .0475, k * .42, matt('#fbf4e2', .8), seg=18, rund=0)


def brote(x, y, z, b=.8, seed=1):
    R = random.Random(seed); n = max(2, int(b / .19)); c = ['#c98a45', '#b9743a', '#d9a55a', '#a8622e']
    for i in range(n):
        q = x - b / 2 + b * (i + .5) / n
        if R.random() < .45: kugel(q, y, z + .055, .088, matt(R.choice(c), .7, .22, 6), (1, .9, .68), 3, .03, i); [kasten(q + u * .035, y - .02, z + .108, .012, .10, .008, matt('#f0dcae', .9), .003, rot=(0, 0, 24)) for u in (-1, 0, 1)]
        else: [kugel(q + u * .045, y, z + .12, .034, matt(R.choice(c), .7, .22, 6), (1, .9, 3.6), 3, .03, i + u) for u in (-1, 0, 1)]


def obstkiste(x, y, z=0, rot=0, art=0, b=.52, t=.36, h=.17, kipp=14):
    """Holzkiste voller Obst oder Gemuese, schraeg zum Kunden."""
    F = [('#d9342a', '#e8604a'), ('#f2a02e', '#f7b84a'), ('#7ab648', '#a5c545'), ('#f2d23a', '#f7e06a'), ('#7a4a9a', '#5a3a8a'), ('#c8452e', '#d9622e')][art % 6]
    with ort(x, y, z, rot, rx=kipp):
        m = holz('#c9965c', 'x'); mz = holz('#b9854a', 'y'); [kasten(0, v * t / 2, q, b, .016, h * .42, m, .004) for v in (-1, 1) for q in (.01, h * .54)]; [kasten(u * b / 2, 0, q, .016, t, h * .42, mz, .004) for u in (-1, 1) for q in (.01, h * .54)]; kasten(0, 0, 0, b, t, .014, m, 0); r = np.random.default_rng(art); nx, ny = int(b / .082), int(t / .082); P = [(-b / 2 + b * (i + .5 + .5 * (j % 2)) / (nx + .5), -t / 2 + t * (j + .5) / ny, h * .86 + k * .05 + r.uniform(-.008, .008)) for k in (0, 1) for i in range(nx) for j in range(ny) if k == 0 or r.random() < .55]; V, Q = _ico(); V2 = V * np.array([1, 1, .93]); c = _lin(F)[r.integers(0, 2, len(P))] * r.uniform(.82, 1.12, (len(P), 1)); streuen(V2, Q, P, r.uniform(0, 6, len(P)), np.full(len(P), .044), c, .72 + .36 * (V[:, 2] * .5 + .5), WE._neu_mat('obst', _obstbau))


def _obstbau(nt, b): a = N(nt, 'VertexColor'); a.layer_name = 'f'; nt.links.new(a.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .35


def pizza(x, y, z, r=.17, seed=1, rot=(0, 0, 0)):
    """Pizza als gemalte Scheibe mit dickem Rand."""
    R = random.Random(seed)
    def m(g, w, k):
        g.clear(Z.farbe('#c98a45')); g.drawPath(Z.kreis(w / 2, k / 2, w * .40), Z.P('#d9482a')); [g.drawPath(Z.kreis(w / 2 + math.cos(a) * q * w * .36, k / 2 + math.sin(a) * q * w * .36, w * R.uniform(.03, .08)), Z.P(R.choice(['#ffe6a0', '#ffd97a', '#fff0c4']), .9)) for a, q in [(R.uniform(0, 6.28), R.random() ** .5) for _ in range(60)]]; [g.drawPath(Z.kreis(w / 2 + math.cos(i * 2.4) * w * .30 * (i / 9) ** .5, k / 2 + math.sin(i * 2.4) * w * .30 * (i / 9) ** .5, w * .055), Z.P('#b8302a')) for i in range(9)]; [g.drawPath(Z.kreis(w * R.uniform(.28, .72), k * R.uniform(.28, .72), w * .02), Z.P('#3f7a34')) for _ in range(12)]
    with ort(x, y, z, rot[2], rx=rot[0]): zyl(0, 0, 0, r, .022, matt('#c98a45', .8, .2, 8.), seg=36, rund=.01); flaeche(0, 0, .0235, r * 1.86, r * 1.86, bild(('pizza', seed), 384, 384, lambda g, w, k: (g.clipPath(Z.kreis(w / 2, k / 2, w * .5)), m(g, w, k)), .6, 0, True), (0, 0, 0))


def kreidetafel(x, y, z=0, rot=0, zeilen=('Heute', 'Kaffee 2 €', 'Kuchen 3 €'), name=None, h=.85):
    """Klapptafel vor dem Laden."""
    from haeuser import tafel
    def m(g, w, k): g.clear(Z.farbe('#2f3a3a')); [g.drawPath(Z.kreis(w * a, k * b, w * .2), Z.P('#ffffff', .035, blur=w * .06)) for a, b in ((.3, .3), (.7, .6), (.4, .8))]; [Z.text(g, t, w / 2, k * (.24 + .24 * i), min(w * .82 / max(.1, Z.breite(t, 1, 'hand')), k * .19), ('#ffe08a', '#ffffff', '#bfe0f2', '#ffc0a8')[i % 4], 'hand') for i, t in enumerate(zeilen)]
    with ort(x, y, z, rot):
        with ort(0, 0, 0, 0, rx=-9): tafel(0, 0, h / 2, h * .62, h * .84, m, ('klapp', name or zeilen), .035, '#a8713e'); [kasten(u * h * .30, .02, 0, .035, .035, h * .12, holz('#a8713e', 'z'), .005) for u in (-1, 1)]
        with ort(0, .26, 0, 0, rx=9): kasten(0, 0, .04, h * .64, .03, h * .86, holz('#8f5c30', 'z'), .008)


def gulli(x, y, z=0, r=.22): m = metall('#5a5866', .5); zyl(x, y, z, r, .008, m, seg=36, rund=.003); [kasten(x, y + q * r * .24, z + .006, 2 * (r * r - (q * r * .24) ** 2) ** .5 * .88, .022, .006, matt('#25222f', .8), .002) for q in range(-3, 4)]


def kabel(p0, p1, durch=.25, r=.008, farbe='#2a2540'): rohr([(p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u, p0[2] + (p1[2] - p0[2]) * u - durch * 4 * u * (1 - u)) for u in [i / 20 for i in range(21)]], r, matt(farbe, .7, 0), 6)


def waescheleine(p0, p1, n=6, seed=1, durch=.22, farben=('#ffffff', '#4f8fc0', '#e8604a', '#f2c23a', '#8fc0a8')):
    """Leine mit Hemden, Tuechern, Socken."""
    R = random.Random(seed); kabel(p0, p1, durch, .006, '#e6dcc6'); w = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
    for i in range(n):
        u = (i + .7) / (n + .4); q = [p0[k] + (p1[k] - p0[k]) * u for k in range(3)]; q[2] -= durch * 4 * u * (1 - u); c = stoff(farben[(i + seed) % len(farben)]); a = R.random()
        with ort(q[0], q[1], q[2], w, ry=R.uniform(-3, 3)):
            if a < .45: prisma([(-.17, 0), (-.30, -.14), (-.24, -.22), (-.16, -.16), (-.16, -.46), (.16, -.46), (.16, -.16), (.24, -.22), (.30, -.14), (.17, 0), (.06, -.05), (-.06, -.05)], .02, c, r=.004)
            elif a < .8: kasten(0, 0, -.44, .36, .016, .44, c, .006); [kasten(0, -.010, -.44 + k, .36, .004, .03, stoff('#ffffff'), 0) for k in (.05, .10)]
            else: [prisma([(k - .03, 0), (k + .03, 0), (k + .03, -.18), (k + .09, -.22), (k + .06, -.26), (k - .03, -.22)], .016, c, r=.004) for k in (-.08, .08)]
            [kasten(k, 0, -.03, .014, .03, .06, holz('#d9a566', 'z'), .003) for k in (-.13, .13)]


def wandlampe(x, y, z, an=False, farbe='#2a2f45', watt=0):
    """Laterne am Arm, y = Wandflaeche."""
    m = matt(farbe, .45); kasten(x, y - .015, z - .12, .07, .03, .24, m, .008); rohr([(x, y - .02, z + .06), (x, y - .16, z + .13), (x, y - .27, z + .08), (x, y - .27, z + .03)], .011, m, 8); dreh(x, y - .27, z - .23, [(0, 0), (.05, 0), (.085, .18), (0, .18)], leucht('#ffcf80', 6) if an else matt('#f6ecd0', .3), 6); dreh(x, y - .27, z - .05, [(0, 0), (.11, 0), (.03, .08), (0, .09)], m, 6)
    if an and watt: lampe(x, y - .34, z - .2, '#ffb765', watt, .08)


def ausleger(x, y, z, malen, name, d=.52, rund_=True):
    """Ladenschild, das quer zur Wand haengt; von der Strasse lesbar. y = Wand."""
    from haeuser import tafel
    m = matt('#2a2540', .5); rohr([(x, y, z + .06), (x, y - d - .16, z + .06)], .013, m, 8); rohr([(x, y, z + .30), (x, y - d * .6, z + .07)], .008, m, 6); [rohr([(x, y - .13 - q, z + .06), (x, y - .13 - q, z)], .006, m, 6) for q in (.06, d - .06)]
    for u in (-1, 1):
        with ort(x + u * .021, y - .13 - d / 2, z - d / 2, 90 * u): flaeche(0, 0, 0, d, d, bild((name, 'ausl'), 384, 384, malen, .6), (90, 0, 0))
    kasten(x, y - .13 - d / 2, z - d - .02, .036, d + .05, d + .04, m, .01)

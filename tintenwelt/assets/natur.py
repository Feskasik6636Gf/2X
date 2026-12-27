"""Pflanzen, Boden, Berge. Alles in Metern, z = Unterkante."""
import math, random
from welt import *
import zeichnen as Z
from detail import krone, blaetter, rasen, bluete, kiesel, kies, laubstreu, blumenbeet

GRUEN = ['#5f9f36', '#6fae35', '#4f8f3a', '#79b240']; HERBST = ['#d9822e', '#c9562a', '#e0a531', '#b8482a']


def boden(b=60, t=60, mat=None, y=0, z=-.012): kasten(0, y, z - .3, b, t, .3, mat or gras(), 0)


def _farben(c): return (c, Z.hell(c, .16), Z.dunkel(c, .16), Z.mix(c, '#d9d24a', .22))


def baum(x, y, z=0, h=3.2, farbe=None, seed=1, art='kugel', fein=1.):
    """art 'kugel' = mehrere Laubballen mit einzelnen Blaettern, 'rund' = eine Krone, 'tanne'. fein < 1 = weniger, groessere Blaetter (Ferne)."""
    R = random.Random(seed); c = farbe or R.choice(GRUEN)
    if art == 'tanne':
        import numpy as np
        from detail import streuen, _lin
        c = farbe or R.choice(('#2f6b3c', '#357544', '#28593a')); zyl(x, y, z, h * .035, h * .25, holz('#7a4a28', 'z')); r = np.random.default_rng(seed); n, P_, A_, S_, D_ = 7, [], [], [], []; dreh(x, y, z + h * .13, [(0, 0), (h * .15, h * .03), (h * .09, h * .40), (0, h * .80)], laub(Z.dunkel(c, .42)), 9)
        for i in range(n):
            u = i / n; q = h * (.265 - .215 * u); m = int((150 if fein >= .6 else 46) * (1 - .62 * u)); w = r.uniform(0, 6.283, m); f = np.where(r.random(m) < .55, r.uniform(.86, 1.02, m), r.uniform(.25, .86, m)) * (1 + .10 * np.sin(w * 5 + i * 1.7)); P_.append(np.column_stack([x + np.cos(w) * q * f * .62, y + np.sin(w) * q * f * .62, z + h * (.145 + .122 * i) + h * .145 * (1 - f) + r.normal(0, h * .006, m)])); A_.append(w + r.normal(0, .22, m)); S_.append(q * r.uniform(.36, .60, m) * (1 if fein >= .6 else 1.25)); D_.append(f)
        P_, A_, S_, D_ = np.vstack(P_), np.concatenate(A_), np.concatenate(S_), np.concatenate(D_); V0 = np.array([(0, 0, .10), (.42, -.24, .02), (1.0, 0, -.26), (.42, .24, .02), (.45, 0, .13)]); streuen(V0, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], P_, A_, np.column_stack([S_ * 1.05, S_ * .80, S_]), _lin((c, Z.hell(c, .10), Z.dunkel(c, .12), Z.mix(c, '#6f9a4a', .35)))[r.integers(0, 4, len(P_))] * (.62 + .55 * np.clip(D_, 0, 1.1))[:, None], (.55, .92, 1.35, .92, .85))
        return
    b = holz('#8a5a34', 'z', .3); rohr([(x, y, z), (x + h * .012, y, z + h * .22), (x - h * .01, y, z + h * .55)], h * .036, b, 12); dreh(x, y, z, [(h * .062, 0), (h * .045, h * .035), (h * .034, h * .10)], b, 14)
    for i in range(5): a = i * 1.26 + R.random(); q = h * R.uniform(.13, .22); rohr([(x, y, z + h * (.34 + .04 * i)), (x + math.cos(a) * q * .5, y + math.sin(a) * q * .5, z + h * (.45 + .04 * i)), (x + math.cos(a) * q, y + math.sin(a) * q, z + h * (.55 + .04 * i))], h * .013, b, 8)
    if art == 'rund': K = [(x, y, z + h * .68, h * .30), (x - h * .14, y - h * .05, z + h * .60, h * .20), (x + h * .15, y - h * .03, z + h * .62, h * .19)]
    else: K = [(x + math.cos(w) * r, y + math.sin(w) * r * .8, z + h * (.58 + .045 * i), h * R.uniform(.16, .21)) for i in range(8) for w, r in [(i * 2.4 + R.random(), h * (.12 + .15 * (i % 3) / 2))]]
    krone(K, 1.0, h * .034 / fein ** .5, _farben(c), seed, Z.dunkel(c, .34))


def busch(x, y, z=0, r=.4, farbe=None, seed=1, bluehend=None):
    R = random.Random(seed); c = farbe or R.choice(GRUEN); K = [(x + (i - 1.5) * r * .55, y + R.uniform(-.1, .1), z + r * (.45 + .12 * (i % 2)), r * R.uniform(.5, .68)) for i in range(4)]; krone(K, 1.0, r * .16, _farben(c), seed, Z.dunkel(c, .34))
    if bluehend: q = [(a + math.sin(k * 2.4) * d * .9, b - abs(math.cos(k * 1.7)) * d * .85, w + d * .62 * math.sin(k * .9)) for a, b, w, d in K for k in range(9)]; bluete([(a, b, w) for a, b, w in q], .045, seed, tuple((k, '#ffe08a') for k in ((bluehend,) if isinstance(bluehend, str) else bluehend)), False)


def hecke(x, y, z=0, l=3., h=.7, t=.45, farbe='#5c9a34'):
    """Geschnittene Hecke: Quader aus Blaettern."""
    import numpy as np
    r = np.random.default_rng(int(abs(x * 7 + y * 3)) + 1); kasten(x, y, z, l - .06, t - .06, h - .04, laub(Z.dunkel(farbe, .34)), .06); g = .055; PP, NN = [], []
    for nx, ny, nz, A in ((0, -1, 0, l * h), (0, 0, 1, l * t), (-1, 0, 0, t * h), (1, 0, 0, t * h)):
        n = int(A / (g * g * .3)); a, b, c = r.uniform(-.5, .5, n) * l, r.uniform(-.5, .5, n) * t, r.uniform(0, 1, n) * h
        if nx: a[:] = nx * l / 2
        elif ny: b[:] = ny * t / 2
        else: c[:] = h
        PP.append(np.column_stack([x + a, y + b, z + c]) + r.normal(0, .018, (n, 3))); NN.append(np.tile([nx, ny, nz + .2], (n, 1)))
    blaetter(np.vstack(PP), np.vstack(NN), g, _farben(farbe), 3, .7, .5, .3)


def grashalme(x, y, z=0, seed=0, n=7, h=.13):
    R = random.Random(seed); m = matt(R.choice(['#6fae35', '#5f9f30', '#83bd45']), .9, 0)
    for i in range(n): a = R.uniform(0, 6.28); q = R.uniform(0, .05); prisma([(-.010, 0), (.010, 0), (R.uniform(-.04, .04), h * R.uniform(.6, 1.1))], .003, m, x + math.cos(a) * q, y + math.sin(a) * q, z, (R.uniform(-22, 22), R.uniform(-22, 22), R.uniform(0, 180)), 0)


def wiese(x0, x1, y0, y1, n=90, seed=2, z=0, blumen=True, frei=None):
    """Rasenhalme, Blumen, Steinchen. n = Dichte (90 = locker, 260 = dicht). frei = (x0,x1,y0,y1) bleibt leer."""
    rasen(x0, x1, y0, y1, n * 260, z, seed=seed, nah=.6, blumen=.012 if blumen else 0, steine=n // 3, frei=(lambda a, b: (a > frei[0]) & (a < frei[1]) & (b > frei[2]) & (b < frei[3])) if frei else None)


def blumen(x, y, z=0, b=.6, farben=('#d92e2a', '#e8504a'), seed=1, h=.16):
    """Blumenreihe mit Blattwerk, fuer Kasten und Beet."""
    blumenbeet(x, y, z, b, .16, h * 1.15, farben, seed, 1.5)


def weg(punkte, breite=1.6, z=.006, farbe='#dcc59a', kante=True, seed=1):
    """Geschwungener Kiesweg durch Punkte (x, y): Sand mit Koernung, Steinchen, Randsteine einzeln gesetzt."""
    import numpy as np
    from detail import netz, kiesel, _halme
    from welt import _neu_mat, _welt, _rausch, _spanne, _mal, _rgb_, _variation, _bump
    r = np.random.default_rng(seed); P = np.array(punkte, float); t = np.linspace(0, 1, len(P)); u = np.linspace(0, 1, 90); k = min(3, len(P) - 1); X, Y = np.polyval(np.polyfit(t, P[:, 0], k), u), np.polyval(np.polyfit(t, P[:, 1], k), u); T = np.stack([np.gradient(X), np.gradient(Y)], 1); T /= np.linalg.norm(T, axis=1, keepdims=True); N_ = np.stack([-T[:, 1], T[:, 0]], 1); C = np.stack([X, Y], 1); b = breite / 2 * (1 + .06 * np.sin(u * 23))
    def bau(nt, bs): w = _welt(nt); q = _rausch(nt, w, 46., 3., .75); nt.links.new(_mal(nt, _variation(nt, _rgb_(nt, farbe), w, .12, .8), _spanne(nt, q, .32, .68, .74, 1.20)), bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .95; _bump(nt, bs, q, .5, .012)
    V = np.concatenate([np.column_stack([C - N_ * b[:, None], np.full(90, z)]), np.column_stack([C + N_ * b[:, None], np.full(90, z)])]); i = np.arange(89); netz(V, np.stack([i, i + 1, i + 91, i + 90], 1), np.ones((180, 3)), _neu_mat(('weg', farbe), bau), 'weg')
    j = r.integers(0, 90, 700); f = r.uniform(-1, 1, 700); kiesel(np.column_stack([C[j] + N_[j] * (b[j] * f)[:, None], np.full(700, z)]), .016, seed=seed)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); n = int(L[-1] / .27)
    if kante: q = np.interp((np.arange(n) + .5) / n * L[-1], L, np.arange(90)); [kasten(float(C[int(a), 0] + d * N_[int(a), 0] * b[int(a)]), float(C[int(a), 1] + d * N_[int(a), 1] * b[int(a)]), -.02, .235, .12, .085, matt(('#b9b0a2', '#a59c90', '#cbc2b2', '#978e86')[(int(a) + (d > 0)) % 4], .9, .16, 3), .03, rot=(0, 0, math.degrees(math.atan2(T[int(a), 1], T[int(a), 0])) + R_)) for d in (-1, 1) for a, R_ in zip(q, r.normal(0, 4, n))]
    m = 520; j = r.integers(0, 90, m); d = r.choice([-1, 1], m); _halme(C[j] + N_[j] * (d * (b[j] + r.uniform(.03, .16, m)))[:, None], 0, .13, seed)


def rundbeet(x, y, r=1., seed=1, farben=(('#d92e2a', '#f2c23a'), ('#ffffff', '#e94f8a'), ('#8a5ad0', '#f2c23a')), z=0):
    """Rundes Blumenbeet mit Steinring und Farbringen."""
    zyl(x, y, z - .02, r, .10, matt('#5f4030', .95, .16, 5), seg=40); R = random.Random(seed); n = int(6.28 * r / .22); [kasten(x + math.cos(a) * r, y + math.sin(a) * r, z - .02, .19, .13, .16 + R.uniform(0, .03), matt(R.choice(('#b9b0a2', '#a59c90', '#cbc2b2')), .9, .16, 3), .035, rot=(0, 0, math.degrees(a) + 90)) for a in [6.283 * i / n for i in range(n)]]
    for k, f in enumerate(farben):
        q = r * (.80 - .30 * k); m = max(1, int(6.28 * q / .42)); [blumenbeet(x + math.cos(a) * q, y + math.sin(a) * q, z + .06, .36, .34, .20 + .09 * k, f, seed + i + 9 * k, 1.5) for i, a in enumerate([6.283 * i / m + k for i in range(m)])]


def teich(x, y, r=2.6, seed=1, z=.0):
    """Teich: Steinrand, Seerosen, Schilf."""
    import numpy as np
    R = random.Random(seed); q = [(x + math.cos(a) * r * (1 + .12 * math.sin(a * 3 + seed)), y + math.sin(a) * r * .55 * (1 + .1 * math.sin(a * 2 + seed))) for a in [6.283 * i / 44 for i in range(44)]]
    kugel(x, y, z + .004, r * .98, matt('#4f9ab0', .08, .16, .8), (1, .55, .012), 5); from detail import kiesel, _halme; [kugel(a, b, z + .02, R.uniform(.12, .22), matt(R.choice(('#a59c90', '#8d8794', '#b9b0a2')), .9, .16, 3), (1.2, 1, .7), 2, .12, i) for i, (a, b) in enumerate(q)]; [(zyl(x + R.uniform(-.6, .6) * r, y + R.uniform(-.3, .3) * r, z + .02, R.uniform(.10, .18), .01, matt('#5fa04a', .5, .14, 5), seg=14)) for _ in range(12)]; r_ = np.random.default_rng(seed); w = r_.uniform(2.2, 3.9, 260); _halme(np.column_stack([x + np.cos(w) * r * .95 + r_.normal(0, .1, 260), y + np.sin(w) * r * .5 + r_.normal(0, .06, 260)]), z, .75, seed)


def lattenzaun(x0, x1, y, z=0, h=.8, farbe='#f7f1e6'):
    """Weisser Lattenzaun, jede Latte etwas anders."""
    R = random.Random(int(x0 * 7 + y)); n = int((x1 - x0) / .19); [prisma([(-.055, 0), (.055, 0), (.055, h * .86), (0, h), (-.055, h * .86)], .025, matt(farbe, .8, .14, 4), x0 + (x1 - x0) * (i + .5) / n, y, z + R.uniform(-.02, .02), (0, R.uniform(-1.5, 1.5), 0), .008) for i in range(n)]; [kasten((x0 + x1) / 2, y + .03, z + h * q, x1 - x0, .035, .07, holz(farbe, 'x'), .008) for q in (.24, .64)]


def spielplatz(x, y, z=0, rot=0):
    """Schaukel und Rutsche mit Sand darunter."""
    with ort(x, y, z, rot):
        zyl(.4, 0, .0, 2.3, .03, matt('#ecd9a8', .95, .16, 3), seg=36); st = matt('#d9342a', .4, .12, 3); [rohr([(u * 1.1 - .8, v * .5, 0), (u * 1.1 - .8, 0, 1.9)], .045, st, 12) for u in (-1, 1) for v in (-1, 1)]; rohr([(-1.95, 0, 1.9), (.35, 0, 1.9)], .05, matt('#f2b82e', .4, .1), 12); [(rohr([(q, 0, 1.9), (q, .08, .55)], .010, metall(), 6), rohr([(q + .36, 0, 1.9), (q + .36, .08, .55)], .010, metall(), 6), kasten(q + .18, .08, .52, .42, .18, .04, holz(f, 'x'), .01)) for q, f in ((-1.6, '#2f6fb8'), (-.75, '#3c8a6a'))]
        [rohr([(1.0 + .5 * u, .55, 0), (1.0 + .5 * u, .55, 2.0)], .045, matt('#2f6fb8', .4, .1), 12) for u in (-1, 1)]; kasten(1.0, .55, 1.25, 1.0, .7, .07, holz('#c98a4a', 'x'), .01); [kasten(1.0, .95 + .16 * k, .22 + .25 * k, .7, .05, .05, holz('#c98a4a', 'x'), .01, ) for k in range(0)]; prisma([(-.62, .75), (.62, .75), (0, 1.25)], .9, matt('#d9342a', .6, .12), 1.0, .1, 1.3, r=.02); prisma([(0, 1.28), (.10, 1.28), (1.75, .16), (2.05, .14), (2.05, .08), (1.70, .10)], .52, matt('#f2b82e', .3, .1), .74, .20, 0, (0, 0, -90), .02)


def berg(x, y, b, h, farbe='#7d8a78', schnee=True, seed=1, z=0):
    """Ferner Berg: Grate, Felsbaender, Schneefelder in den flachen Stellen, gruener Fuss."""
    import numpy as np
    from mathutils import noise, Vector as V
    from welt import _neu_mat, _welt, _rausch, _spanne, _mal, _misch, _rechne, _rgb_, _bump, _variation
    from detail import netz
    n = 72; u = np.linspace(-1, 1, n + 1); H = np.zeros((n + 1, n + 1))
    for i in range(n + 1):
        for j in range(n + 1):
            a, c = float(u[i]), float(u[j]); q = max(0, 1 - math.hypot(a, c)) ** 1.05
            if q: H[i, j] = h * q * (1 + .50 * noise.noise(V((a * 2.6 + seed, c * 2.6, 0))) + .30 * (1 - 2 * abs(noise.noise(V((a * 5 + seed, c * 5, 3))))) - .15 + .12 * (1 - 2 * abs(noise.noise(V((a * 12 + seed, c * 12, 5))))))
    X, Y = np.meshgrid(u * b / 2, u * b / 2, indexing='ij'); i = np.arange((n + 1) ** 2).reshape(n + 1, n + 1); F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    def bau(nt, bs):
        bs.inputs['Roughness'].default_value = .95; w = _welt(nt); k = 14. / b; g = N(nt, 'NewGeometry'); no = N(nt, 'SeparateXYZ'); nt.links.new(g.outputs['Normal'], no.inputs[0]); a = N(nt, 'VertexColor'); a.layer_name = 'f'; ho = N(nt, 'SeparateColor'); nt.links.new(a.outputs[0], ho.inputs[0]); r = _rausch(nt, w, k * 2.2, 6., .65, .6); ba = _rausch(nt, _welt(nt, (k * .5, k * .5, k * 5)), 1., 5., .6, .8); f = _mal(nt, _variation(nt, _rgb_(nt, farbe), w, .14, k), _spanne(nt, ba, .3, .7, .70, 1.18)); f = _misch(nt, _spanne(nt, _rechne(nt, 'ADD', ho.outputs[0], _rechne(nt, 'MULTIPLY', r, .22)), .28, .40, .8, 0.), f, _mal(nt, _rgb_(nt, '#6f8f5a'), _spanne(nt, r, .3, .7, .7, 1.15)))
        if schnee: f = _misch(nt, _spanne(nt, _rechne(nt, 'ADD', _rechne(nt, 'ADD', _rechne(nt, 'MULTIPLY', ho.outputs[0], .75), _rechne(nt, 'MULTIPLY', no.outputs['Z'], .55)), _rechne(nt, 'MULTIPLY', r, .45)), .86, .96, 0., 1.), f, '#f6f8fd')
        nt.links.new(f, bs.inputs['Base Color']); _bump(nt, bs, r, .6, b * .02)
    o = netz(np.stack([x + X, y + Y, z + H], -1).reshape(-1, 3), F, np.repeat((np.clip(H / h, 0, 1)).reshape(-1, 1), 3, 1), _neu_mat(('berg', farbe, schnee, b, h), bau), 'berg'); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))


def huegel(x, y, b, t, h, farbe='#7ab648', z=0): kugel(x, y, z, 1, gras(farbe, '#5f9a38', .12), (b / 2, t / 2, h), 5)


def wald(x0, x1, y, n=16, seed=5, h=(3, 5), z=0, tiefe=4):
    R = random.Random(seed); P_ = [(R.uniform(x0, x1), y + R.uniform(0, tiefe), z, R.uniform(0, 360), R.uniform(*h) / 4) for _ in range(n)]
    for k, c in enumerate(('#2f6b3c', '#3b7a42', '#28593a')): viele(P_[k::3], lambda: baum(0, 0, 0, 4, c, k, 'tanne'))


def stein(x, y, z=0, r=.3, farbe='#9a948c', seed=1): kugel(x, y, z + r * .45, r, matt(farbe, .95, .15, 3), (1.15, .9, .7), 3, .22, seed)


def topfpflanze(x, y, z=0, h=.9, topf='#c24a2a', seed=1, art='palme'):
    """Zimmerpflanze mit langen Blaettern."""
    R = random.Random(seed); r = h * .16; dreh(x, y, z, [(0, 0), (r * .72, 0), (r, h * .26), (r * 1.1, h * .26), (r * 1.1, h * .31), (r * .9, h * .31), (r * .85, h * .27), (0, h * .27)], matt(topf, .6)); g = matt('#4c8f3c', .6, .12, 6); g2 = matt('#69a848', .6, .12, 6)
    if art == 'busch':
        for i in range(9): a = i * 2.4; kugel(x + math.cos(a) * h * .15, y + math.sin(a) * h * .15, z + h * (.42 + .05 * i), h * .12, laub('#4c8f3c'), (1, 1, .9), 3, .15, i)
        return
    for i in range(13):
        a = i * 2.4 + R.random() * .4; l = h * R.uniform(.45, .72); hoch = R.uniform(.35, .95); pts = []
        for j in range(7): u = j / 6; pts.append((x + math.cos(a) * l * u * (1.1 - hoch * .5), y + math.sin(a) * l * u * (1.1 - hoch * .5), z + h * .28 + l * (hoch * 1.5 * u - 1.0 * u * u * (1.1 - hoch * .4))))
        _blatt(pts, h * .055, g if i % 2 else g2)


def _blatt(pts, b, mat):
    import bmesh, bpy
    from mathutils import Vector as V
    from welt import _setze, _glatt
    bm = bmesh.new(); L = []; n = len(pts)
    for i, p in enumerate(pts): p = V(p); d = V(pts[min(n - 1, i + 1)]) - V(pts[max(0, i - 1)]); q = d.cross(V((0, 0, 1))); q = q.normalized() if q.length > 1e-6 else V((1, 0, 0)); w = b * math.sin(math.pi * min(1, .12 + .88 * i / (n - 1))) ** .7; L.append((bm.verts.new(p - q * w), bm.verts.new(p + V((0, 0, -w * .25))), bm.verts.new(p + q * w)))
    for a, c in zip(L, L[1:]): bm.faces.new((a[0], a[1], c[1], c[0])); bm.faces.new((a[1], a[2], c[2], c[1]))
    me = bpy.data.meshes.new('blatt'); bm.to_mesh(me); bm.free(); _setze(_glatt(me, 60), mat)

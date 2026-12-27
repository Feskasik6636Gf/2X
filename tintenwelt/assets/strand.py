"""Einsame Insel: Sand mit Rippeln und Spuren, Palmen, Strandgut, Unterstand, SOS aus Steinen, Lagerfeuer. z = 0 ist die Standflaeche."""
import math, random
import numpy as np
from mathutils import noise, Vector
from welt import *
import welt as WE, zeichnen as Z, detail as D, kueste as KU
from welt import _welt, _rausch, _spanne, _mal, _misch, _rechne, _variation, _bump, _rgb_, _neu_mat


def sandmat(c='#f0cf92', nass=-.40):
    """Sand: Koerner, Windrippeln, hellere und dunklere Flecken, nasser Rand am Wasser (nass = Hoehe)."""
    def bau(nt, b):
        w = _welt(nt); b.inputs['Roughness'].default_value = .93; korn = _rausch(nt, w, 60., 3., .8); fl = _rausch(nt, w, 1.1, 4., .6, .4); a = N(nt, 'VertexColor'); a.layer_name = 'f'
        f = _variation(nt, _rgb_(nt, c), w, .13, .9); f = _mal(nt, f, _spanne(nt, korn, .3, .7, .80, 1.17)); f = _mal(nt, f, _spanne(nt, fl, .3, .7, .88, 1.10)); f = _mal(nt, f, a.outputs[0])
        z = N(nt, 'SeparateXYZ'); nt.links.new(w, z.inputs[0]); n = _spanne(nt, _rechne(nt, 'ADD', z.outputs['Z'], _rechne(nt, 'MULTIPLY', fl, .16)), nass, nass + .10, 0., 1.); f = _mal(nt, f, _spanne(nt, n, 0., 1., .56, 1.)); nt.links.new(f, b.inputs['Base Color']); nt.links.new(_spanne(nt, n, 0., 1., .28, .93), b.inputs['Roughness']); _bump(nt, b, _rechne(nt, 'ADD', korn, _rausch(nt, _welt(nt, (1.2, 5.5, 1)), 1.6, 3., .5, .6)), .55, .02)
    return _neu_mat(('sand', c, nass), bau)


def sandhoehe(x, y, r=5.2, sy=.8, seed=1):
    """Hoehe des Sandes: innen eben (0), aussen sanft unter Wasser."""
    w = np.arctan2(y / sy, x); q = np.hypot(x, y / sy) / (r * (1 + .06 * np.sin(w * 3 + seed) + .035 * np.sin(w * 7 + 2 * seed))); u = np.clip((q - .60) / .62, 0, None); return -1.05 * u ** 1.55


def sandinsel(r=5.2, sy=.8, seed=1, spuren=(), meer_z=-.52):
    """Flache Sandinsel. spuren = [((x0, y0), (x1, y1)), …]: Fussstapfen von A nach B."""
    n = 330; g = np.linspace(-1, 1, n); X, Y = np.meshgrid(g * r * 1.45, g * r * 1.45 * sy); H = sandhoehe(X, Y, r, sy, seed); W = np.sin(Y * 21 + 1.6 * np.sin(X * 1.5 + seed) + .8 * np.sin(X * 3.7)); fl = np.clip(np.sin(X * .9 + seed) * np.sin(Y * 1.3 + 2) + .45, 0, 1); H = H + .010 * W * fl; C = 1 + .055 * W * fl
    for (a, b), (c, d) in spuren:
        L = math.hypot(c - a, d - b); k = max(2, int(L / .34)); v = ((c - a) / L, (d - b) / L)
        for i in range(k):
            s = (-1) ** i * .11; px, py = a + (c - a) * (i + .5) / k - v[1] * s, b + (d - b) * (i + .5) / k + v[0] * s; dx, dy = X - px, Y - py; l, q = dx * v[0] + dy * v[1], -dx * v[1] + dy * v[0]; m = np.hypot(l / .15, q / .075); H -= .034 * np.exp(-m ** 4); H += .014 * np.exp(-((m - 1.35) / .28) ** 2); C *= 1 - .30 * np.exp(-m ** 4)
    i = np.arange(n * n).reshape(n, n); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); o = D.netz(np.stack([X, Y, H], -1).reshape(-1, 3), F, np.repeat(np.clip(C, 0, 1.2).reshape(-1, 1) * .84, 3, 1), sandmat(nass=meer_z + .06), 'sand'); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    R = np.random.default_rng(seed); m = 900; a = R.uniform(0, 6.283, m); q = r * np.sqrt(R.uniform(.02, 1.05, m)); P = np.column_stack([np.cos(a) * q, np.sin(a) * q * sy]); D.kiesel(np.column_stack([P, sandhoehe(P[:, 0], P[:, 1], r, sy, seed) + .004]), .016, ('#d9b987', '#fff1d6', '#b8946a', '#c98f7a', '#f7dcc0'), seed)
    KU.schaum(0, 0, meer_z + .03, r * 1.02, 46, seed, .10, 1, sy); KU.schaum(0, 0, meer_z + .015, r * 1.13, 26, seed + 3, .06, 1, sy)


def _faecher(P0, a, e, L, seed, farben, V, F, C, breite_=.36):
    """Ein Palmwedel: gebogene Mittelrippe, links und rechts einzelne Fiederblaetter, die haengen."""
    r = np.random.default_rng(seed); n = 24; u = np.linspace(0, 1, 40); ho = L * (np.sin(e) * u - (.62 + .25 * np.cos(e)) * u ** 2.1); wx = L * np.cos(e * .7) * u * (1 - .16 * u); d = np.array([math.cos(a), math.sin(a)]); q = np.array([-d[1], d[0]]); R_ = np.column_stack([P0[0] + d[0] * wx, P0[1] + d[1] * wx, P0[2] + ho]); c0 = np.array(lin(farben[seed % len(farben)]))
    for i in range(39):                                                    # Rippe
        w = .017 * L * (1 - .8 * u[i]); w2 = .017 * L * (1 - .8 * u[i + 1]); k = len(V); V += [R_[i] - np.r_[q, 0] * w + (0, 0, .01), R_[i] + np.r_[q, 0] * w + (0, 0, .01), R_[i + 1] + np.r_[q, 0] * w2 + (0, 0, .01), R_[i + 1] - np.r_[q, 0] * w2 + (0, 0, .01)]; F.append((k, k + 1, k + 2, k + 3)); C += [np.array(lin('#b9b04a'))] * 4
    for i in range(n):
        uu = .10 + .90 * i / (n - 1); b = np.array([np.interp(uu, u, R_[:, j]) for j in range(3)]); l = L * breite_ * (math.sin(math.pi * min(1, .16 + .80 * uu)) ** .7) * r.uniform(.88, 1.08)
        for s in (-1, 1):
            v = q * s * (1 - .35 * uu) + d * (.42 + .75 * uu); v = v / np.linalg.norm(v); w = .030 * L * (1 - .35 * uu); nn = np.array([-v[1], v[0]]); hell_ = r.uniform(.78, 1.18); k = len(V); hang = r.uniform(.30, .55)
            for t, br in ((0, .35), (.30, 1.), (.66, .82), (1., .05)):
                m = b + np.r_[v * l * t, -hang * l * t ** 1.7 + .05 * l * math.sin(math.pi * t)]; V += [m - np.r_[nn * w * br, 0] - (0, 0, .25 * w * br), m + np.r_[nn * w * br, 0] + (0, 0, .25 * w * br)]; C += [c0 * hell_ * (.62 + .60 * t)] * 2
            F += [(k + 2 * j, k + 2 * j + 1, k + 2 * j + 3, k + 2 * j + 2) for j in range(3)]


def palme(x, y, z=0, h=4.2, neig=(.9, -.2), seed=1, nuesse=3, L=None, wedel=13):
    """Kokospalme: gebogener Stamm mit Ringen, Wedel aus einzelnen Fiederblaettern, trockene Wedel unten, Kokosnuesse. neig = Versatz der Krone."""
    R = random.Random(seed); L = L or h * .52; n = 90; S = 22; V, F, C = [], [], []; pts = []
    for i in range(n + 1):
        u = i / n; pts.append((x + neig[0] * u ** 1.7, y + neig[1] * u ** 1.7, z - .1 + h * u)); saw = (u * 26) % 1; rr = h * (.048 - .020 * u + .030 * max(0, .10 - u) * 10) * (1 + .13 * (1 - saw)); c = np.array(lin(('#a87c50', '#9a7048', '#b88a5a')[int(u * 26) % 3])) * (.55 + .62 * (1 - saw)) * R.uniform(.94, 1.06)
        for j in range(S): a = 2 * math.pi * j / S; V.append((pts[-1][0] + math.cos(a) * rr, pts[-1][1] + math.sin(a) * rr, pts[-1][2])); C.append(c * (1 + .10 * math.sin(j * 2.1 + i * .3)))
        if i: k = i * S; F += [(k - S + j, k - S + (j + 1) % S, k + (j + 1) % S, k + j) for j in range(S)]
    D.netz(V, F, C, name='palmstamm'); P0 = np.array(pts[-1]); V, F, C = [], [], []
    for i in range(wedel): _faecher(P0, i * 2.399 + R.uniform(-.2, .2), R.uniform(.55, 1.15) if i % 3 else R.uniform(.05, .45), L * R.uniform(.86, 1.08), seed * 31 + i, ('#4f9a3a', '#67b044', '#3f8636', '#86c050'), V, F, C)
    for i in range(4): _faecher(P0 - (0, 0, .06), i * 1.7 + .6, R.uniform(-.75, -.45), L * .58, seed * 57 + i, ('#b98f4a', '#a87a3c'), V, F, C, .26)
    D.netz(V, F, C, vfarbe(.6, .28), 'wedel')
    for i in range(nuesse): a = i * 2.2 + seed; kokosnuss(P0[0] + math.cos(a) * h * .045, P0[1] + math.sin(a) * h * .045 - .03, P0[2] - h * .045, h * .026 + .02, '#6f8a3a' if i % 3 else '#8a5a34')


def strandbusch(x, y, z=0, r=.6, seed=1, n=16):
    """Tropenbusch: Faecherwedel in alle Richtungen, aussen flach, innen steil. Statt geschnittener Hecke."""
    R = random.Random(seed); V, F, C = [], [], []
    for i in range(n): _faecher(np.array([x + R.uniform(-.05, .05), y + R.uniform(-.05, .05), z + .02]), i * 2.399 + R.uniform(-.25, .25), lerp_(.55, 1.35, i / (n - 1)), r * R.uniform(1.05, 1.45), seed * 41 + i, ('#4f9a3a', '#67b044', '#3f8636', '#86c050'), V, F, C, .30)
    D.netz(V, F, C, vfarbe(.6, .28), 'strandbusch')


def lerp_(a, b, t): return a + (b - a) * t


def kokosnuss(x, y, z=0, r=.10, c='#7a4a28'): kugel(x, y, z, r, holz(c, 'z', .45), (1, 1, 1.12), 3, .06, 3)


def muscheln(P, seed=1):
    """Muscheln, Schnecken und Seesterne einzeln: P = Punkte (x, y, z)."""
    R = random.Random(seed)
    for i, (x, y, z) in enumerate(P):
        w = R.uniform(0, 360); c = R.choice(('#fff3e2', '#f7c2b0', '#e8a07a', '#f0dcc2'))
        if i % 3 == 0: prisma([(math.sin(math.pi * k / 5) * (.105 if k % 2 == 0 else .046), math.cos(math.pi * k / 5) * (.105 if k % 2 == 0 else .046)) for k in range(10)], .030, matt(R.choice(('#e8703a', '#d9543a', '#f0a03c')), .85, .2, 9), x, y, z, (0, 0, w), .012, 'xy')
        elif i % 3 == 1: prisma([(0, -.05)] + [(.075 * math.sin(a) * (1 + .05 * (k % 2)), .02 + .06 * math.cos(a) * (1 + .05 * (k % 2))) for k, a in enumerate(np.linspace(1.7, -1.7, 15))], .022, matt(c, .5, .2, 14), x, y, z, (R.uniform(-8, 8), 0, w), .008, 'xy')
        else:
            with WE.ort(x, y, z + .03, w, ry=90): dreh(0, 0, -.08, [(0, 0), (.040, .03), (.036, .05), (.046, .06), (.030, .09), (.034, .10), (.016, .14), (0, .17)], matt(c, .45, .2, 14), 14)


def gras_buesche(P, h=.34, seed=1):
    r = np.random.default_rng(seed)
    for x, y in P: q = np.column_stack([r.normal(x, .11, 46), r.normal(y, .09, 46)]); D._halme(q, -.01, h, seed + int(abs(x * 97 + y * 31)), ('#8fae4a', '#a9bf5a', '#6f9440', '#d0c474'))


def treibholz(x, y, z=.05, rot=0, s=1.):
    h = holz('#b7a58c', 'x', .4)
    with WE.ort(x, y, z, rot, s): rohr([(-.8, 0, .02), (-.3, .05, .05), (.3, -.02, .06), (.85, .06, .16)], .065, h, 12); rohr([(.15, 0, .06), (.35, -.14, .20), (.48, -.18, .36)], .030, h, 8); rohr([(-.3, .05, .05), (-.42, .20, .15)], .026, h, 8)


def floss(x, y, z=0, rot=0, kaputt=True):
    """Zerbrochenes Floss: Staemme, Seile, Mast mit zerrissenem Segel."""
    R = random.Random(5); t = KU.tau()
    with WE.ort(x, y, z, rot, rx=4):
        for i in range(6): l = R.uniform(1.5, 1.9) if kaputt else 1.9; WE.zyl(-l / 2, -.55 + .21 * i, .09, .10, l, holz(('#a8753f', '#b9854a', '#94642f')[i % 3], 'x', .3), rot=(0, 90, 0), seg=16)
        for q in (-.55, .5): kasten(q, -.03, .175, .12, 1.32, .05, holz('#8a5a34', 'y'), .012); [WE.zyl(q, -.55 + .21 * i, .11, .117, .05, t, rot=(0, 90, 0), seg=14, mitte=True) for i in range(6)]
        with WE.ort(0, .05, .18, 0, ry=13): zyl(0, 0, 0, .05, 2.2, holz('#8a5530', 'z'), seg=12); rohr([(-.62, 0, 1.92), (.62, 0, 2.0)], .034, holz('#8a5530', 'x'), 10); prisma([(-.56, 1.88), (.56, 1.96), (.52, 1.15), (.34, 1.34), (.22, .82), (.02, 1.06), (-.16, .70), (-.34, 1.10), (-.52, .92)], .018, stoff('#efe4cc'), 0, .04, 0, r=0); [rohr([(u * .58, 0, 1.94), (u * .5, -.1, .02)], .010, t, 6) for u in (-1, 1)]; kasten(.12, .028, 1.42, .30, .012, .24, stoff('#c8503a'), .003, rot=(0, 9, 0))


def unterstand(x, y, z=0, rot=0, s=1.):
    """Schraeges Dach aus Palmwedeln auf Aesten, darunter eine Matte."""
    h = holz('#8f6238', 'z', .35)
    with WE.ort(x, y, z, rot, s):
        [rohr([(u * .95, -.55, -.1), (u * .93, -.55, .8), (u * .95, -.52, 1.52)], .038, h, 10) for u in (-1, 1)]; rohr([(-1.15, -.54, 1.46), (1.15, -.54, 1.50)], .036, holz('#8f6238', 'x', .35), 10); [rohr([(q, -.60, 1.55), (q * 1.02, .85, .02)], .024, h, 8) for q in (-.9, -.45, 0, .45, .9)]; [WE.kugel(u * .94, -.54, 1.48, .062, KU.tau(), fein=2) for u in (-1, 1)]
        V, F, C = [], [], []; M_ = WE.STAPEL[-1]
        for i in range(15): p = M_ @ Vector((-1.15 + .165 * i, -.72 + .03 * (i % 3), 1.66 - .02 * (i % 2))); d = M_.to_3x3() @ Vector((.02 * (i % 3 - 1), 1, 0)); _faecher(np.array(p), math.atan2(d.y, d.x), -.40, 2.05 * s, 70 + i, ('#8fae4a', '#a89a48', '#7a9a40', '#b9a050'), V, F, C, .20)
        WE.STAPEL.append(WE.STAPEL[0].copy()); D.netz(V, F, C, vfarbe(.7, .15), 'dach'); WE.STAPEL.pop()
        kasten(0, .05, .015, 1.5, .72, .03, stoff('#c9a562'), .01); [kasten(-.7 + .1 * i, .05, .033, .012, .72, .004, matt('#a8823f'), 0) for i in range(15)]; kugel(.55, .08, .10, .15, stoff('#e8dcc4'), (1.2, 1.5, .55), 3, .06, 2)


def steine_legen(text_, x, y, z=0, s=.5, seed=1):
    """Buchstaben aus Steinen im Sand, z. B. SOS."""
    B = {'S': [(1, 1.0), (.5, 1.12), (0, .9), (.12, .66), (.5, .56), (.9, .42), (1, .18), (.5, 0), (0, .1)], 'O': [(.5 + .5 * math.cos(a), .56 + .56 * math.sin(a)) for a in np.linspace(0, 6.283, 13)[:-1]], 'H': [(0, 0), (0, .28), (0, .56), (0, .84), (0, 1.12), (.33, .56), (.66, .56), (1, 0), (1, .28), (1, .56), (1, .84), (1, 1.12)], 'I': [(.5, q) for q in (0, .28, .56, .84, 1.12)]}; R = random.Random(seed)
    for i, c in enumerate(text_): [WE.kugel(x + (i * 1.45 + a) * s + R.uniform(-.015, .015), y + b * s * 1.1, z + .03, s * R.uniform(.12, .165), KU.felsmat(R.choice(('#8d8794', '#a39a94', '#77707f')), .0), (1.2, 1., .62), 3, .2, R.randrange(9)) for a, b in B[c]]


def feuerstelle(x, y, z=0, an=False, seed=1):
    R = random.Random(seed); [WE.kugel(x + math.cos(a) * .27, y + math.sin(a) * .25, z + .03, R.uniform(.065, .095), KU.felsmat('#8a8490', 0.), (1.2, 1, .8), 3, .2, i) for i, a in enumerate(np.linspace(0, 6.283, 12)[:-1])]; WE.zyl(x, y, z + .004, .21, .012, matt('#3a3038', .95, .3, 9), seg=24); [rohr([(x + math.cos(a) * .19, y + math.sin(a) * .19, z + .03), (x - math.cos(a) * .03, y - math.sin(a) * .03, z + .17)], .022, holz('#5a4030', 'z', .5), 8) for a in np.linspace(0, 6.283, 6)[:-1]]
    if an: [dreh(x + dx, y, z + .05, [(0, 0), (.055 * k, .06), (.045 * k, .17 * k), (0, .34 * k)], leucht(c, 5.), 12) for dx, k, c in ((0, 1., '#ffb03a'), (-.06, .7, '#ff7a2a'), (.07, .62, '#ffd35a'))]; WE.lampe(x, y - .1, z + .4, '#ff9a4a', 36, .15)


def krabbenloch(P):
    for x, y in P: WE.zyl(x, y, .002, .035, .004, matt('#7a5a3a', .95), seg=14, rund=0); D.kiesel([(x + .06 + .02 * math.cos(q * 2.4), y - .05 + .03 * math.sin(q * 2.4), .006) for q in range(9)], .013, ('#e2bf85', '#cfa870'), 4)

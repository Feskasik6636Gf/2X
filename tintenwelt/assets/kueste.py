"""Kueste und See: Meer, Felseninsel, Leuchtturm, Laternenraum, Turmstube, Schiff, Steg. Alles aus den Koerpern in welt.py."""
import math, random, bpy, bmesh, skia
from mathutils import noise, Vector
import numpy as np
from welt import *
import welt as WE
import zeichnen as Z
import detail as D
from welt import _welt, _rausch, _spanne, _mal, _misch, _rechne, _ton, _variation, _bump, _rgb_, _neu_mat, _objkoord


def meer(z=-.9, welle=.10, farbe='#1f86a8', kamm='#8fd8dc', y0=-14, y1=170, b=130, seed=1, tempo=0., flach=(), seicht='#4fc9bd', gischt=None):
    """Wasser: Duenung als Gitter, darauf Kraeuselwellen, Farbbaender bis zum Horizont, Schaumstreifen, Spiegelung.
    welle .06 = ruhig, .45 = Sturm. flach = [(x, y, r)]: Untiefen um Inseln und Felsen, dort tuerkis mit Lichtnetz. gischt 0-1 = Schaum auf den Kaemmen."""
    nx, ny = 260, 240; gischt = min(1., welle * 2.2) if gischt is None else gischt; u = np.linspace(0, 1, ny); Y = y0 + (y1 - y0) * u ** 2.0; br = 20 + (b - 20) * u; X = (np.linspace(0, 1, nx) - .5)[None] * 2 * br[:, None]; Y = np.repeat(Y[:, None], nx, 1); d = np.minimum(1, 26 / (Y - y0 + 8)); H = np.zeros_like(X)
    for j in range(ny):
        for i in range(nx): x, y = float(X[j, i]), float(Y[j, i]); H[j, i] = .8 * noise.noise(Vector((x * .42, y * .75, seed * 3.1))) + .35 * noise.noise(Vector((x * 1.3, y * 2.1, seed)))
    H += .55 * np.sin(X * .55 + Y * .9 + seed) + .45 * np.sin(-X * .38 + Y * 1.35 + 1.7 * seed); V = np.stack([X, Y, z + welle * H * (.5 + .5 * d)], -1).reshape(-1, 3); k = np.clip(.42 + .42 * H, 0, 1); fl = np.zeros_like(X)
    for a, c, r in flach: fl = np.maximum(fl, np.clip(1.45 - np.hypot(X - a, (Y - c) * 1.12) / r, 0, 1))
    q = np.geomspace(1.02, 7., 14); m_ = len(q); weit = np.stack([X[-1][None] * q[:, None], np.repeat((y1 * q)[:, None], nx, 1), np.full((m_, nx), z)], -1).reshape(-1, 3); V = np.concatenate([V, weit]); k = np.vstack([k, np.full((m_, nx), .42)]); fl = np.vstack([fl, np.zeros((m_, nx))]); ny += m_           # glatte Flaeche bis zum wahren Horizont
    i = np.arange(nx * ny).reshape(ny, nx); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    def bau(nt, bs):
        a = N(nt, 'VertexColor'); a.layer_name = 'f'; sp = N(nt, 'SeparateColor'); nt.links.new(a.outputs[0], sp.inputs[0]); hoch, unt = sp.outputs[0], sp.outputs[1]; n1 = _rausch(nt, _welt(nt, (.55, 2.0, 1)), 1.25, 5., .62, .5); n2 = _rausch(nt, _welt(nt, (1.6, 6.5, 1)), 1., 4., .6, .4); n3 = _rausch(nt, _welt(nt, (.022, .13, 1)), 1., 5., .6); n4 = _rausch(nt, _welt(nt, (.10, .75, 1)), 1., 4., .6)
        w = _rechne(nt, 'ADD', _rechne(nt, 'MULTIPLY', hoch, .42), _rechne(nt, 'ADD', _rechne(nt, 'MULTIPLY', n1, .30), _rechne(nt, 'ADD', _rechne(nt, 'MULTIPLY', n2, .16), _rechne(nt, 'MULTIPLY', n4, .22))))
        r = N(nt, 'ValToRGB'); e = r.color_ramp; e.elements[0].position, e.elements[1].position = .36, .80; e.elements[0].color = (*lin(Z.dunkel(farbe, .30)), 1); e.elements[1].color = (*lin(kamm), 1); q = e.elements.new(.52); q.color = (*lin(farbe), 1); q = e.elements.new(.64); q.color = (*lin(Z.mix(farbe, kamm, .38)), 1); nt.links.new(w, r.inputs[0]); f = _ton(nt, _mal(nt, r.outputs[0], _spanne(nt, n3, .3, .7, .74, 1.20)), _spanne(nt, n3, .3, .7, .485, .515))
        if flach:
            m = _spanne(nt, _rechne(nt, 'ADD', unt, _rechne(nt, 'MULTIPLY', n1, .30)), .20, .95, 0., .80); f = _misch(nt, m, f, _mal(nt, _rgb_(nt, seicht), _spanne(nt, w, .35, .75, .62, 1.25))); vm = N(nt, 'VectorMath', operation='ADD'); nt.links.new(_welt(nt, (1.05, 1.9, 1)), vm.inputs[0]); nt.links.new(_rechne(nt, 'MULTIPLY', n1, 1.6), vm.inputs[1]); vo = N(nt, 'TexVoronoi', feature='DISTANCE_TO_EDGE', inp={'Randomness': 1.}); nt.links.new(vm.outputs[0], vo.inputs['Vector']); netz_ = _rechne(nt, 'MULTIPLY', _spanne(nt, vo.outputs['Distance'], 0., .075, 1., 0.), _rechne(nt, 'MULTIPLY', m, .50)); f = _misch(nt, netz_, f, '#d9fff4')
        su = _rechne(nt, 'MULTIPLY', _spanne(nt, _rechne(nt, 'ADD', _rechne(nt, 'MULTIPLY', n2, .55), _rechne(nt, 'MULTIPLY', n1, .45)), .575 - .035 * max(0, gischt - .5), .64 - .04 * max(0, gischt - .5), 0., 1.), _spanne(nt, hoch, .50 - .12 * gischt, .92 - .16 * gischt, .10, 1.)); f = _misch(nt, _rechne(nt, 'MULTIPLY', su, .25 + .70 * gischt), f, Z.mix(kamm, '#ffffff', .62))
        nt.links.new(f, bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .13; bs.inputs['Specular IOR Level'].default_value = .55; _bump(nt, bs, _rechne(nt, 'ADD', n1, _rechne(nt, 'MULTIPLY', n2, .5)), .55, .10)
    o = D.netz(V, F, np.stack([k, fl, 0 * k], -1).reshape(-1, 3), _neu_mat(('meer', farbe, kamm, bool(flach), seicht, round(gischt, 2)), bau), 'meer'); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); return o


def ferne_kueste(y=120, x0=-95, x1=-8, z=-.95, seed=3, dorf=True, berge=True, wald_=True, licht_=False, h=9.):
    """Ufer am Horizont: Huegel, Tannen, Dorf mit Kirchturm, Schneeberge dahinter. Wie 10 12:52."""
    from natur import berg, baum
    R = random.Random(seed); L = x1 - x0; g = ['#7fae54', '#6a9a4a', '#8ab85c']
    for i in range(5): u = (i + .5) / 5; kugel(x0 + L * u, y + 9 + R.uniform(-2, 4), z - 1, 1, gras(g[i % 3], '#5f8f42', .10), (L * R.uniform(.17, .25), 12, h * R.uniform(.55, 1.0)), 5)
    kasten((x0 + x1) / 2, y + 6, z - .5, L, 9, 1.1, matt('#d9c79c', .95, .15, .4), .4)
    if berge: [berg(x0 + L * u, y + 55, L * b, h * q, '#8f97ad', True, i + seed, z - 1) for i, (u, b, q) in enumerate(((.12, .62, 1.5), (.45, .80, 2.1), (.80, .66, 1.6)))]
    if wald_:
        P_ = [(x0 + L * R.random(), y + 5 + R.uniform(0, 12), z + h * R.uniform(.20, .55), R.uniform(0, 360), R.uniform(.7, 1.25)) for _ in range(90)]
        for k, c in enumerate(('#2f6b3c', '#3b7a42', '#28593a')): viele(P_[k::3], lambda: baum(0, 0, 0, 4.2, c, k, 'tanne'))
    if dorf:
        F = ['#f3e6c8', '#eadcbc', '#e8b7a0', '#f0cf6a', '#dfe3e6']
        for i in range(13): x, b, k = x0 + L * (.16 + .68 * (i + R.uniform(.1, .9)) / 13), R.uniform(3.0, 4.6), R.uniform(2.2, 3.4); yy = y + 1.5 + R.uniform(0, 3); _haus_fern(x, yy, z + .5 + R.uniform(0, .8), b, k, F[i % 5], licht_ and R.random() < .8)
        x = x0 + L * .47; kasten(x, y + 3.5, z + .6, 2.2, 2.2, 7.5, putz('#eadcbc'), .05); dreh(x, y + 3.5, z + 8.1, [(1.8, 0), (.8, 1.6), (0, 4.2)], matt('#5a6f8a', .7), 4, (0, 0, 45)); zyl(x, y + 2.36, z + 6.6, .6, .06, matt('#ffffff'), rot=(90, 0, 0), seg=24)


def _haus_fern(x, y, z, b, h, farbe, an=False):
    kasten(x, y + 1.4, z, b, 2.8, h, putz(farbe, boden=z), .04); prisma([(-b * .56, 0), (b * .56, 0), (b * .42, 1.35), (-b * .42, 1.35)], 3.2, matt('#c65a35', .8, .16, 1.2), x, y - .2, z + h - .03, r=.03); kasten(x + b * .2, y + 1.4, z + h + .7, .5, .5, 1.2, matt('#b5583c'), .02); n = max(2, int(b / 1.1)); [kasten(x - b / 2 + b * (i + .5) / n, y - .01, z + q, .48, .06, .72, leucht('#ffcf7a', 1.6) if an else glas('#3a4f78', False), .01) for i in range(n) for q in (.55, 1.75) if q + .7 < h]


def segelboot(x, y, z=-.95, s=1., rot=0, farbe='#d9482e', segel='#fdf6e6'):
    with ort(x, y, z, rot, s):
        prisma([(-1.5, .0), (1.25, .0), (1.85, .62), (-1.65, .55)], .9, matt(farbe, .5), 0, -.45, -.15, r=.12); kasten(-.1, 0, .40, 2.7, .72, .05, holz('#c9965c', 'x'), .01); zyl(.15, 0, .3, .035, 4.3, holz('#8a5530', 'z')); prisma([(.22, .95), (1.75, .75), (.24, 4.4)], .015, stoff(segel), r=.002); prisma([(.05, .85), (-1.5, .85), (.05, 4.3)], .015, stoff(Z.mix(segel, farbe, .10)), r=.002); prisma([(.18, 4.5), (.18, 4.85), (.62, 4.68)], .01, matt(farbe), r=0)


def treibgut(x, y, z=-.75, seed=1, n=7):
    """Was der Sturm uebrig laesst: Planken, Fass, Mast mit Segelfetzen, Kisten im Wasser."""
    R = random.Random(seed); [kasten(x + R.uniform(-1.6, 1.6), y + R.uniform(-1.1, 1.1), z + R.uniform(.02, .10), R.uniform(.8, 1.9), .20, .06, holz(R.choice(('#a8713e', '#8a5a34', '#c9965c')), 'x'), .01, rot=(R.uniform(-9, 9), R.uniform(-8, 8), R.uniform(-40, 40))) for _ in range(n)]
    with ort(x + 1.1, y - .5, z + .02, 30, rx=78): fass(0, 0, -.3)
    with ort(x - .9, y + .3, z - .1, 0, ry=24): zyl(0, 0, 0, .07, 2.5, holz('#8a5530', 'z'), seg=14); rohr([(-.55, 0, 1.9), (.55, 0, 2.0)], .04, holz('#8a5530', 'x'), 10); prisma([(-.5, 1.85), (.5, 1.95), (.42, 1.2), (.20, 1.35), (.05, .95), (-.18, 1.25), (-.42, .85)], .02, stoff('#d9d2c4'), 0, .05, 0, r=0); [rohr([(u * .5, 0, 1.9), (u * .15, 0, .3)], .012, tau(), 6) for u in (-1, 1)]


def boje(x, y, z=-.95, farbe='#d9342a', s=1., an=False, watt=60):
    if an: kugel(x + .18 * s, y, z + 1.42 * s, .13 * s, leucht('#ffcf7a', 9.)); lampe(x + .3 * s, y - .5, z + 2.3 * s, '#ffb35a', watt, .12)
    with ort(x, y, z, 0, s, ry=8): dreh(0, 0, -.2, [(.0, 0), (.42, .05), (.46, .45), (.18, .62), (.10, 1.4), (0, 1.4)], matt(farbe, .45, .12), 20); zyl(0, 0, .62, .31, .12, matt('#f7f1e6'), r2=.24); dreh(0, 0, 1.2, [(.14, 0), (.14, .16), (0, .24)], leucht('#ffe08a', 2.), 12)


def schaum(x, y, z, r, n=30, seed=1, dicke=.09, sx=1., sy=1.):
    """Brandung: geschlossener, zerfranster Schaumsaum aus Hunderten Blasen, aussen feine Streifen."""
    g = np.random.default_rng(seed); dn = dicke; dicke = min(dicke, .15); m = int(n * 26 * max(1, (dn / dicke) ** 1.3)); a = g.uniform(0, 2 * math.pi, m); w = np.array([noise.noise(Vector((math.cos(q) * 2.2, math.sin(q) * 2.2, seed * 1.7))) for q in a]); w2 = np.array([noise.noise(Vector((math.cos(q) * 7, math.sin(q) * 7, seed * 2.9))) for q in a]); aus = np.abs(g.normal(0, 1, m)); q = r * (1.0 + .05 * w) + dn * (aus * 1.9 - .6) * (1 + 1.3 * w2); s = dicke * g.uniform(.14, .55, m) * np.clip(1.25 - aus * .42, .18, 1.2) * (.75 + .9 * np.clip(w2 + .3, 0, 1)); V, F = D._ico(); V = V * np.array([1.25, 1.1, .55]); P = np.column_stack([x + np.cos(a) * q * sx, y + np.sin(a) * q * sy, np.full(m, z)]); c = np.array(lin('#f4fcff')) * g.uniform(.86, 1.05, (m, 1)); D.streuen(V, F, P, a, s, c, .80 + .25 * V[:, 2], vfarbe(.6, .2))


def felsmat(c='#8d8794', moos=.5, nass=None):
    """Fels: Schichten, Risse, Flechten, Moos auf waagerechten Stellen, unten dunkel und nass (nass = Hoehe der Wasserlinie)."""
    def bau(nt, b):
        b.inputs['Roughness'].default_value = .92; w = _welt(nt); sch = _rausch(nt, _welt(nt, (.8, .8, 5.)), 1., 5., .62, 1.2); gr = _rausch(nt, w, 1.6, 5., .65, .5); f = _variation(nt, _rgb_(nt, c), w, .16, .9); f = _mal(nt, f, _spanne(nt, sch, .3, .7, .78, 1.16)); vm = N(nt, 'VectorMath', operation='ADD'); nt.links.new(_welt(nt, (.75, .75, 1.3)), vm.inputs[0]); nt.links.new(_rechne(nt, 'MULTIPLY', gr, 1.5), vm.inputs[1]); vo = N(nt, 'TexVoronoi', feature='DISTANCE_TO_EDGE', inp={'Randomness': 1.}); nt.links.new(vm.outputs[0], vo.inputs['Vector']); ri = _rechne(nt, 'MAXIMUM', _spanne(nt, vo.outputs['Distance'], 0., .045, 0., 1.), _spanne(nt, _rausch(nt, w, 1.1, 3.), .44, .56, 0., 1.)); f = _mal(nt, f, _spanne(nt, ri, 0., 1., .55, 1.02)); f = _misch(nt, _spanne(nt, _rausch(nt, w, 5.2, 4., .6), .60, .66, 0., .42), f, '#c9c39a')
        if moos: g = N(nt, 'NewGeometry'); z = N(nt, 'SeparateXYZ'); nt.links.new(g.outputs['Normal'], z.inputs[0]); f = _misch(nt, _rechne(nt, 'MULTIPLY', _spanne(nt, _rechne(nt, 'ADD', z.outputs['Z'], _rechne(nt, 'MULTIPLY', _rechne(nt, 'SUBTRACT', gr, .5), 1.6)), .62, .82, 0., 1.), moos), f, _mal(nt, _rgb_(nt, '#7f9a48'), _spanne(nt, _rausch(nt, w, 14., 3.), .3, .7, .7, 1.25)))
        if nass is not None: z2 = N(nt, 'SeparateXYZ'); nt.links.new(w, z2.inputs[0]); f = _mal(nt, f, _spanne(nt, _rechne(nt, 'ADD', z2.outputs['Z'], _rechne(nt, 'MULTIPLY', gr, .3)), nass + .22, nass + .52, .42, 1.))
        nt.links.new(f, b.inputs['Base Color']); _bump(nt, b, _rechne(nt, 'ADD', _rechne(nt, 'MULTIPLY', ri, .5), _rechne(nt, 'ADD', sch, gr)), .75, .07)
    return _neu_mat(('fels', c, moos, nass), bau)


def fels(x, y, z=0, r=1., farbe='#8d8794', seed=1, s=(1.15, 1, .8), moos=.45, nass=None):
    """Fels aus grossem Block und Brocken am Fuss."""
    R = random.Random(seed * 7 + 1); m = felsmat(farbe, moos, nass); kugel(x, y, z, r, m, s, 5, .24, seed); r > .5 and [kugel(x + math.cos(a) * r * s[0] * .92, y + math.sin(a) * r * s[1] * .92, z - r * .15 + R.uniform(-.1, .15) * r, r * R.uniform(.22, .42), m, (1.1, 1, .85), 4, .22, seed + i) for i, a in enumerate([R.uniform(0, 6.28) for _ in range(5)])]


def insel(r=5.2, z=-.9, farbe='#8d8794', gruen=True, schaum_=True, seed=2, sy=.8, offen=None, dicht=1.):
    """Felsplateau: Oberseite z = 0. offen = (Winkel von, bis) ohne Randfelsen, z. B. wo die Kamera steht (270 = vorn)."""
    R = random.Random(seed); m = felsmat(farbe, .5, z); n = 40; pr = [(math.cos(2 * math.pi * i / n) * r * (1 + .07 * math.sin(i * 1.9 + seed) + .05 * math.sin(i * .8)), math.sin(2 * math.pi * i / n) * r * sy * (1 + .07 * math.sin(i * 1.9 + seed) + .05 * math.sin(i * .8))) for i in range(n)]
    prisma(pr, 1.6, m, 0, 0, -1.6, r=.09, ebene='xy')
    if gruen:
        prisma([(a * .74, b * .74 + .3) for a, b in pr], .05, gras('#7fae4a', '#5f8f38', .35), 0, 0, -.012, r=.02, ebene='xy'); rr = lambda x, y: np.hypot(x, (y - .3) / sy); W_ = lambda x, y: .74 + .10 * np.sin(np.arctan2(y, x) * 7 + seed) + .05 * np.sin(np.arctan2(y, x) * 17); rq = r * .78
        if dicht: D.rasen(-rq, rq, -rq * sy + .3, rq * sy + .3, int(62000 * dicht), .03, .10, seed, ('#7fae45', '#699a3c', '#93bd50', '#5a8a35', '#b0cc62'), innen=lambda x, y: rr(x, y) < r * W_(x, y), nah=.35, blumen=.010, steine=26); g = np.random.default_rng(seed); k = 90; a = g.uniform(0, 6.28, k); q = r * g.uniform(.70, .95, k); D.kiesel(np.column_stack([np.cos(a) * q, np.sin(a) * q * sy, np.full(k, .0)]), .055, ('#9a94a2', '#b5afb5', '#7f7a8a', '#c9c2b8'), seed)
    for i in range(24):
        a = 360 * i / 24 + R.uniform(-5, 5)
        w = math.radians(a); q = r * R.uniform(.95, 1.10)
        if offen and offen[0] < a % 360 < offen[1]: fels(math.cos(w) * q * 1.02, math.sin(w) * q * sy * 1.02, z - .18, R.uniform(.34, .55), Z.mix(farbe, '#6f6a86', .25), i % 6, (1.3, 1, .75), nass=z); continue      # vorn nur niedrige Brocken am Wasser
        fels(math.cos(w) * q, math.sin(w) * q * sy, R.uniform(-.85, -.35), R.uniform(.42, .85), Z.mix(farbe, '#6f6a86', round(R.uniform(0, .5) * 4) / 4), i % 6, nass=z)
    if schaum_: schaum(0, 0, z + .05, r * 1.17, 60, seed, .13, 1, sy)


def mauerlack(c='#d9382e', r=1.4, alt=.5, rost=0., stein=(.46, .17)):
    """Gestrichene Ziegelmauer am runden Turm: Fugen druecken durch, jeder Stein anders satt, Regenspuren, abgeplatzte Stellen, Salzrand unten."""
    def bau(nt, b):
        b.inputs['Roughness'].default_value = .72; t = N(nt, 'TexCoord'); sp = N(nt, 'SeparateXYZ'); nt.links.new(t.outputs['Object'], sp.inputs[0]); wi = _rechne(nt, 'MULTIPLY', _rechne(nt, 'ARCTAN2', sp.outputs['Y'], sp.outputs['X']), r); w = _welt(nt); zw = N(nt, 'SeparateXYZ'); nt.links.new(w, zw.inputs[0]); co = N(nt, 'CombineXYZ'); nt.links.new(_rechne(nt, 'ADD', wi, 60.), co.inputs[0]); nt.links.new(_rechne(nt, 'ADD', zw.outputs['Z'], 40.), co.inputs[1])
        br = N(nt, 'TexBrick', inp={'Scale': 1., 'Mortar Size': .009, 'Mortar Smooth': .5, 'Bias': 0., 'Brick Width': stein[0], 'Row Height': stein[1]}); br.inputs['Color1'].default_value = (.80, .80, .80, 1); br.inputs['Color2'].default_value = (1.08, 1.08, 1.08, 1); br.inputs['Mortar'].default_value = (.70, .70, .72, 1); nt.links.new(co.outputs[0], br.inputs['Vector']); f = _variation(nt, _rgb_(nt, c), w, .065, .9); f = _mal(nt, f, br.outputs[0]); st = N(nt, 'CombineXYZ'); nt.links.new(_rechne(nt, 'MULTIPLY', wi, 5.5), st.inputs[0]); nt.links.new(_rechne(nt, 'MULTIPLY', zw.outputs['Z'], .35), st.inputs[1]); reg = _rausch(nt, st.outputs[0], 1., 4., .6); f = _misch(nt, _spanne(nt, reg, .52, .74, 0., .55), f, _mal(nt, f, _spanne(nt, reg, .5, .8, .85, .55)))
        ab = _rausch(nt, w, 2.1, 6., .66, .4); ma = _spanne(nt, ab, .655 - .05 * alt, .672 - .05 * alt, 0., 1.); f = _misch(nt, ma, f, _mal(nt, _mal(nt, _rgb_(nt, '#c9ab8c'), br.outputs[0]), _spanne(nt, _rausch(nt, w, 9., 3.), .3, .7, .75, 1.1)))
        if rost: f = _misch(nt, _rechne(nt, 'MULTIPLY', _spanne(nt, reg, .54, .66, 0., 1.), rost), f, '#a8562a')
        fuss = _rechne(nt, 'ADD', _spanne(nt, zw.outputs['Z'], .25, 1.5, .85, 0.), _spanne(nt, _rausch(nt, w, 3., 4.), .3, .7, -.45, .20)); f = _misch(nt, _spanne(nt, fuss, 0., 1., 0., .75), f, _mal(nt, f, _spanne(nt, reg, .2, .8, .50, .80))); nt.links.new(f, b.inputs['Base Color']); _bump(nt, b, _rechne(nt, 'SUBTRACT', _rechne(nt, 'ADD', _rechne(nt, 'SUBTRACT', 1., br.outputs[1]), _rechne(nt, 'MULTIPLY', _rausch(nt, w, 30., 3.), .35)), _rechne(nt, 'MULTIPLY', ma, .6)), .45, .02)
    return _neu_mat(('mauerlack', c, round(r, 2), alt, rost, stein), bau)


def leuchtturm(x, y, z=0, h=8.2, r=1.45, c1='#cf443a', c2='#f7f1e6', an=False, tuer=True, watt=900, schmuck=True):
    """Rot-weisser Turm aus gestrichenen Ziegeln mit Gesimsen, Fenstern, Umgang, Laterne, Leitung, Lampe, Schild und Efeu."""
    n = 5; q = lambda k: r * (1 - .30 * k); zyl(x, y, z, r * 1.22, .34, bruchstein('#b9ae9c', '#857a6c', 2.2), rund=.05, seg=48); hw = matt('#efe6d4', .6, .10, 2.)
    for i in range(n):
        a, b_ = i / n, (i + 1) / n; zyl(x, y, z + .3 + h * a, q(a), h / n + .004, mauerlack(c1 if i % 2 == 0 else c2, q((a + b_) / 2), .5 if i % 2 == 0 else .35, .45 if i == n - 1 else 0.), r2=q(b_), seg=64, rund=.004); i and zyl(x, y, z + .3 + h * a - .035, q(a) + .035, .07, hw, seg=64, rund=.02)
    zyl(x, y, z + .30, r + .06, .10, hw, seg=64, rund=.03); o = z + .3 + h; rt = q(1); w = matt('#2f2a4a', .5); ro = matt(c1, .4, .10)
    [kasten(x + math.cos(t) * rt * 1.12, y + math.sin(t) * rt * 1.12, o - .26, .30, .07, .26, hw, .02, rot=(0, 0, math.degrees(t))) for t in [2 * math.pi * i / 16 for i in range(16)]]; zyl(x, y, o, rt * 1.42, .16, matt('#efe6d4', .7, .12, 2.), seg=48, rund=.04); zyl(x, y, o + .02, rt * 1.45, .05, ro, seg=48, rund=.02); [zyl(x + math.cos(t) * rt * 1.34, y + math.sin(t) * rt * 1.34, o + .16, .022 if i % 3 else .032, .55, w, seg=8) for i, t in enumerate([2 * math.pi * i / 30 for i in range(30)])]; [rohr([(x + math.cos(t) * rt * 1.34, y + math.sin(t) * rt * 1.34, o + k) for t in [2 * math.pi * i / 36 for i in range(36)]], .022, w, zu=True) for k in (.30, .50, .71)]
    zyl(x, y, o + .16, rt * .84, .36, mauerlack(c1, rt * .84, .3), seg=40); zyl(x, y, o + .5, rt * .70, 1.0, leucht('#ffe08a', 7.) if an else matt('#bfe3ee', .12, .16, 2.), seg=32); an or dreh(x, y, o + .55, [(.10, 0), (.26, .2), (.30, .45), (.26, .7), (.10, .9)], leucht('#ffe7a4', .9), 24); [kasten(x + math.cos(t) * rt * .74, y + math.sin(t) * rt * .74, o + .5, .05, .05, 1.0, w, .008, rot=(0, 0, math.degrees(t))) for t in [2 * math.pi * i / 10 for i in range(10)]]; [rohr([(x + math.cos(t) * rt * .735, y + math.sin(t) * rt * .735, o + k) for t in [2 * math.pi * i / 30 for i in range(30)]], .016, w, 6, True) for k in (.52, .84, 1.17, 1.49)]
    dreh(x, y, o + 1.5, [(rt * .98, 0), (rt * .96, .09), (rt * .62, .50), (rt * .16, .78), (rt * .10, .95), (0, .97)], ro, 40); [rohr([(x + math.cos(t) * k * rt, y + math.sin(t) * k * rt, o + 1.505 + v) for k, v in ((.965, .09), (.80, .29), (.625, .50), (.38, .645), (.165, .78))], .016, matt(Z.dunkel(c1, .2), .5), 6) for t in [2 * math.pi * i / 12 for i in range(12)]]; kugel(x, y, o + 2.52, .10, metall('#e9b23a', .3)); rohr([(x, y, o + 2.5), (x, y, o + 3.15)], .014, w, 6); prisma([(0, 0), (.42, .06), (.42, .16), (0, .22)], .012, metall('#e9b23a', .3), x, y, o + 2.86, r=.002)
    for k, a in ((.30, -14), (.56, 10), (.80, -6)):
        t = math.radians(a - 90); rr = q(k) + .0; ort_ = (x + math.cos(t) * rr, y + math.sin(t) * rr, z + .3 + h * k)
        with ort(*ort_, a):
            kasten(0, .02, -.34, .46, .16, .74, hw, .03); kasten(0, -.045, -.26, .32, .08, .56, leucht('#ffcf6a', 2.4) if an else glas('#3a4f78'), .02); kasten(0, -.09, -.26, .03, .02, .56, hw, .004); kasten(0, -.09, -.02, .32, .02, .03, hw, .004); kasten(0, -.12, -.40, .58, .26, .07, matt('#d9cbb0', .85), .02); kasten(0, -.06, .40, .60, .20, .06, matt('#d9cbb0', .85), .02); [kasten(u * .38, -.03, -.30, .22, .05, .64, holz('#2f6f8a', 'z'), .01) for u in (-1, 1)]; [kasten(u * .38, -.062, -.22 + v * .16, .17, .015, .10, matt('#255a72', .6), .004) for u in (-1, 1) for v in range(3)]; [kasten(u * .16, -.05, -.24, .055, .02, .5, stoff('#efe0c0'), .008) for u in (-1, 1) if not an]
    if tuer:
        with ort(x, y - r * 1.02, z, 0):
            kasten(0, .06, 0, 1.02, .28, 2.05, bruchstein('#e0d4bc', '#a89a84', 3.2), .05); [kasten(-.29 + i * .145, -.06, 0, .140, .12, 1.88, holz('#2f6f8a', 'z', .24), .012) for i in range(5)]; [kasten(-.05, -.13, k, .60, .02, .06, metall('#3a3850', .5), .005) or [kugel(-.30 + j * .13, -.142, k + .03, .014, metall('#6a6880'), fein=1) for j in range(5)] for k in (.32, 1.42)]; kugel(.27, -.15, .95, .04, metall('#d9a93a')); kasten(.27, -.128, .80, .09, .012, .26, metall('#b98a30'), .01); kasten(0, -.34, 0, 1.2, .5, .14, bruchstein('#c9beaa', '#8f8474', 2.6), .03); kasten(0, -.75, 0, 1.5, .4, .07, bruchstein('#b9ae9c', '#857a6c', 2.4), .03); zyl(0, -.128, 1.50, .13, .03, metall('#d9a540', .3), rot=(90, 0, 0), seg=28); zyl(0, -.145, 1.50, .10, .02, glas('#3a4f78'), rot=(90, 0, 0), seg=28); kasten(0, .0, 2.02, 1.24, .42, .09, matt('#d9cbb0', .85, .12), .03)
            if schmuck: kasten(0, -.38, .141, .62, .30, .014, stoff('#8a6a3a'), .005); D.wandlampe(-.74, .16, 1.78, an, watt=14); D.topf(.86, -.42, .02, .15, .24, '#b9563a', 'blumen', 3); D.topf(-.86, -.38, .02, .13, .20, '#c98a5a', 'busch', 5); rettungsring_(.90, -.02, 1.30, .23)
    if schmuck:
        for t, st in ((math.radians(-38), .045), (math.radians(-141), .03)): m = metall('#8f8a96', .5); rohr([(x + math.cos(t) * (q(k) + .05), y + math.sin(t) * (q(k) + .05), z + .3 + h * k) for k in (0, .5, .97)], st, m, 8); [kasten(x + math.cos(t) * (q(k) + .04), y + math.sin(t) * (q(k) + .04), z + .3 + h * k, .14, .14, .04, m, .01, rot=(0, 0, math.degrees(t))) for k in [i / 9 for i in range(1, 9)]]
        with ort(x + math.cos(math.radians(-118)) * (r + .02), y + math.sin(math.radians(-118)) * (r + .02), z + .3, -28): D.efeu(1.0, 2.7, .085, .75, 4)
        k = np.random.default_rng(2); a = k.uniform(0, 6.28, 60); D._halme(np.column_stack([x + np.cos(np.repeat(a, 8)) * r * 1.25 + k.normal(0, .03, 480), y + np.sin(np.repeat(a, 8)) * r * 1.25 + k.normal(0, .03, 480)]), z + .02, .16, 5)
    if an: lampe(x, y - rt * 1.9, o + 1.0, '#ffd98a', watt, .4)


def rettungsring_(x, y, z, r=.27, rot=0): rettungsring(x, y, z, r, rot)


def _glut(c1, c2, st):
    """Leuchtendes Glas: Mitte hell, Rand satt; Riffel."""
    def bau(nt, b):
        lw = N(nt, 'LayerWeight', inp={'Blend': .42}); w = _welt(nt, (1, 1, 1)); z = N(nt, 'SeparateXYZ'); nt.links.new(w, z.inputs[0]); ri = _rechne(nt, 'SINE', _rechne(nt, 'MULTIPLY', z.outputs['Z'], 210.)); f = _misch(nt, _spanne(nt, lw.outputs['Facing'], .10, .85, 0., 1.), c1, c2); b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Roughness'].default_value = .15; nt.links.new(f, b.inputs['Emission Color']); nt.links.new(_rechne(nt, 'MULTIPLY', _spanne(nt, lw.outputs['Facing'], .05, .95, st * 1.25, st * .55), _spanne(nt, ri, -1., 1., .86, 1.08)), b.inputs['Emission Strength'])
    return _neu_mat(('glut', c1, c2, st), bau)


def linse(x, y, z=0, an=True, h=1.5, watt=170):
    """Grosse Fresnel-Linse: geschliffene Ringe im Messingkorb, Gluehlampe, Drehwerk mit Zahnrad auf genietetem Sockel."""
    messing = metall('#d9a540', .28); so = matt('#2f6f6a', .45, .14, 2.); dreh(x, y, z, [(.52, 0), (.50, .10), (.30, .22), (.26, .52), (.44, .62), (.46, .72), (0, .72)], so, 36); zyl(x, y, z + .70, .52, .06, messing, seg=44); [kugel(x + math.cos(a) * .505, y + math.sin(a) * .505, z + .05, .018, messing, fein=1) for a in [2 * math.pi * i / 20 for i in range(20)]]; [prisma([(0, 0), (.20, 0), (.05, .30), (0, .34)], .04, so, x + math.cos(a) * .24, y + math.sin(a) * .24 , z + .16, (0, 0, math.degrees(a)), .01) for a in [2 * math.pi * i / 6 + .3 for i in range(6)]]; zyl(x, y, z + .56, .30, .05, messing, seg=36); [kasten(x + math.cos(a) * .30, y + math.sin(a) * .30, z + .565, .05, .035, .04, messing, .004, rot=(0, 0, math.degrees(a))) for a in [2 * math.pi * i / 22 for i in range(22)]]; kasten(x, y - .40, z + .28, .22, .05, .14, messing, .01); kasten(x, y - .43, z + .30, .17, .01, .10, matt('#1f3a44', .5), .004)
    rr = lambda k: .28 + .30 * max(0, 1 - (k * 2 - 1) ** 2) ** .7; n = 17                # Tonnenform, Korb und Glas nutzen dieselbe Kurve
    for i in range(n):
        q = [((rr(k) - .010 - (.008 if e else 0)), h * k) for k, e in (((i + 0) / n, 1), ((i + .22) / n, 0), ((i + .5) / n, 0), ((i + .78) / n, 0), ((i + 1) / n, 1))]; mitte = 1 - abs((i + .5) / n * 2 - 1)
        dreh(x, y, z + .76, q, _glut(('#fff3cf', '#ffe7a8')[i % 2], ('#ffb93e', '#ffa62e')[i % 2], round(.95 + 1.5 * mitte, 2)) if an else matt(('#a9cfd8', '#8fbccb')[i % 2], .12, .12, 3.), 56)
    [zyl(x, y, z + .76 + h * k - .013, rr(k) + .012, .026, messing, seg=56) for k in (.01, .17, .335, .5, .667, .83, .99)]
    [rohr([(x + math.cos(a) * (rr(k) + .012), y + math.sin(a) * (rr(k) + .012), z + .76 + h * k) for k in [j / 20 for j in range(21)]], .018, messing) for a in [math.radians(20 + 45 * i) for i in range(8)]]; dreh(x, y, z + .76 + h, [(.30, 0), (.32, .05), (.10, .20), (0, .22)], messing, 28); rohr([(x, y, z + .95 + h), (x, y, z + 3.2)], .02, messing, 8)
    if an: lampe(x, y - .85, z + 1.5, '#ffd27a', watt, .3); lampe(x, y + .9, z + 1.5, '#ffd27a', watt * .5, .3)


def laterne_innen(an=True, r=2.6, h=2.9, nacht=False, see=True, welle=.10, voll=True):
    """Raum oben im Turm: Linse in der Mitte (0, 0), rundum Fenster, Meer tief unten. Kamera bei y < 0. voll = Einrichtung des Waerters."""
    import moebel as M
    kasten(0, -1.0, -.12, 9, 9, .12, dielen('#9a6a42', '#7f5433'), 0); br = 24; pf = matt('#f1e9da', .55, .12, 2.); see_f = ('#1f2f78', '#5a6fc0') if nacht else ('#1f86a8', '#9fdce0'); ni = metall('#d9a540', .35); D.netz([(math.cos(a) * q, math.sin(a) * q + .35, .004) for q in (.62, .80) for a in [2 * math.pi * i / 48 for i in range(48)]], [(i, (i + 1) % 48, 48 + (i + 1) % 48, 48 + i) for i in range(48)], np.tile(np.array(lin('#c98a3a')) * .8, (96, 1)))
    for i in range(br):
        a = math.radians(-20 + 220 * (i + .5) / br); bb = 2 * r * math.sin(math.radians(110 / br)) + .02
        with ort(math.cos(a) * r, math.sin(a) * r, 0, math.degrees(a) - 90):
            [kasten(-bb / 2 + bb * (k + .5) / 3, 0, .10, bb / 3 - .008, .11, .68, holz(('#c9402f', '#bf3a2a', '#d14a36')[(i + k) % 3], 'z', .14), .010) for k in range(3)]; kasten(0, .03, 0, bb, .08, .78, matt('#7a2420', .9), 0); kasten(0, -.03, 0, bb + .02, .16, .12, holz('#7a3426', 'x', .15), .012); kasten(0, -.02, .76, bb + .02, .22, .06, pf, .012); kasten(0, 0, h - .34, bb, .12, .34, holz('#c9402f', 'x', .14), 0); [kugel(-bb / 2 + bb * (k + .5) / 3, -.065, h - .10, .013, ni, fein=1) for k in range(3)]; kasten(0, -.02, h - .38, bb + .02, .18, .05, pf, .01); (i % 2 == 0) and [kasten(-bb / 2, 0, .78, .06, .09, h - 1.1, pf, .01), kugel(-bb / 2, -.05, .90, .013, ni, fein=1), kugel(-bb / 2, -.05, h - .46, .013, ni, fein=1)]; (i % 2 == 0) and kasten(bb / 2, .01, 1.62, bb * 2, .025, .028, pf, .004); i % 4 == 1 and (kasten(0, -.12, .785, .10, .03, .035, ni, .006), rohr([(-.04, -.14, .81), (.05, -.17, .83)], .008, ni, 6))
    zyl(0, 0, h, r + .10, .1, dielen('#a8443a', '#93392f', '#4a2020', 2.2, .22), seg=72, rund=0).visible_shadow = False; [rohr([(0, .35, h - .02), (math.cos(a) * r, math.sin(a) * r, h - .06)], .045, holz('#6b2a22', 'x', .15), 8) for a in [math.radians(-10 + 25 * i) for i in range(9)]]; [rohr([(0, .35, h - .10), (math.cos(a) * r * .98, math.sin(a) * r * .98, h - .16)], .014, ni, 6) for a in [math.radians(3 + 25 * i) for i in range(8)]]
    if see: meer(-9.5, welle * 1.6, *see_f, y0=6, y1=260, b=220, seed=3); segelboot(26, 62, -9.4, 1.6, 12); segelboot(-34, 88, -9.4, 1.9, -8, '#2f6fb8'); nacht or ferne_kueste(170, -150, 20, -9.4, 5, h=11); [fels(q, w_, -9.8, k, seed=i, nass=-9.5) for i, (q, w_, k) in enumerate(((-13, 34, 2.4), (-9.5, 37, 1.4), (17, 42, 2.0)))]
    linse(0, .35, 0, an)
    if voll:                                                                # links und rechts entlang der Bruestung: Fernrohr, Werkzeug, Karte, Laterne
        with ort(-1.55, 1.35, 0, 18): [rohr([(0, 0, 1.02), (math.cos(a) * .30, math.sin(a) * .30, 0)], .018, holz('#8a5530', 'z'), 8) for a in (0.4, 2.5, 4.6)]; zyl(-.05, -.30, 1.10, .055, .62, ni, r2=.075, rot=(-82, 0, 0), seg=22); zyl(-.05, -.42, 1.085, .036, .16, matt('#2a2540', .4), rot=(-82, 0, 0), seg=18)
        with ort(1.98, 1.05, 0, -62): kasten(0, 0, 0, .62, .30, .52, holz('#8a5530', 'x'), .015); [kasten(0, -.155, .05 + k * .16, .56, .02, .14, holz('#a8713e', 'x'), .008) for k in range(3)]; [kugel(0, -.172, .12 + k * .16, .014, ni, fein=1) for k in range(3)]; M.buecher(-.12, 0, .52, .30, .20, 4); zyl(.20, 0, .52, .055, .13, metall('#b9562a', .4), seg=18); dreh(.20, 0, .65, [(.055, 0), (.015, .06), (.012, .14), (0, .14)], metall('#b9562a', .4), 16)
        with ort(-2.12, .30, 0, 82): kasten(0, -.10, 1.02, .05, .05, .0001, pf, 0); [rohr([(k * .16, -.09, .74), (k * .16, -.13, .70), (k * .16, -.12, .67)], .008, ni, 6) for k in (-1, 0, 1)]; [kasten(-.16 + i * .16, -.15, .22, .13, .06, .46, stoff(c), .03) for i, c in enumerate(('#e9b23a', '#2f4f8a'))]
        [rohr([(1.18 + math.cos(a) * q, .95 + math.sin(a) * q, .03 + .035 * i) for a in [2 * math.pi * k / 24 for k in range(24)]], .024, matt('#d9b67a', .9, .16, 9), 8, True) for i, q in enumerate((.20, .19, .20))]; D.kies(-1.9, 1.9, -1.4, 1.2, 0) if False else None


def rettungsring(x, y, z, r=.27, rot=0):
    with ort(x, y, z, rot):
        for i in range(8): a0 = math.pi / 4 * i; rohr([(math.sin(a0 + k * math.pi / 28) * r, 0, math.cos(a0 + k * math.pi / 28) * r) for k in range(8)], .068, matt('#e0402f' if i % 2 else '#fbf6ea', .6), 14)


def fass(x, y, z=0, r=.27, h=.68, farbe='#a8693a'): dreh(x, y, z, [(r * .82, 0), (r, h * .5), (r * .82, h), (0, h)], holz(farbe, 'z'), 28); [zyl(x, y, z + h * k - .02, r * f + .006, .045, metall('#5a5f70', .4), seg=30) for k, f in ((.14, .90), (.86, .90), (.38, .985), (.62, .985))]


def konserven(x, y, z=0, n=3, seed=1):
    R = random.Random(seed); F = ('#d9382e', '#2f7f9a', '#e9b23a', '#4f9a5a')
    for s in range(n):
        for i in range(n - s): q = x + (i - (n - s - 1) / 2) * .135; zyl(q, y, z + s * .15, .060, .148, metall('#c3c8d4', .35), seg=20, rund=.006); zyl(q, y, z + s * .15 + .022, .0615, .10, matt(F[(i + s * 2 + seed) % 4], .5), seg=20, rund=.002)


def ofen(x, y, z=0, an=True):
    m = matt('#3a3850', .5); zyl(x, y, z + .12, .30, .62, m, seg=30, rund=.05); [kasten(x + a * .2, y + b * .2, z, .06, .06, .14, m) for a in (-1, 1) for b in (-1, 1)]; zyl(x, y, z + .74, .34, .05, m, seg=30, rund=.02); rohr([(x, y, z + .76), (x, y, z + 2.05), (x, y + .5, z + 2.3)], .065, m, 14); kasten(x, y - .30, z + .24, .28, .06, .26, matt('#2a2840'), .02); kasten(x, y - .335, z + .29, .19, .02, .15, leucht('#ff8a3a', 4.) if an else matt('#1a1830'), .01); an and lampe(x, y - .55, z + .4, '#ff8a3a', 9, .1)


def stube(nacht=False, bett_=True, voll=True):
    """Kleines Zimmer im Turm: Bett, Ofen, rundes Fenster, Tisch. Rueckwand y = 0."""
    import raeume as RA, moebel as M, deko as DE
    RA.raum(5.0, 4.0, 2.75, '#3f7f8a', '#efe2c4', dielen('#b07a48', '#96623a'), fenster_links=(-1.4, 1.0, .9, 1.0), muster='streifen', muster_farbe='#d9c398')
    m = metall('#c9963a', .3)
    def see_(g, w, k):
        R = random.Random(3); o, u, a, b = ('#5fb4ea', '#d9f1fb', '#1f86a8', '#5fc0c8') if not nacht else ('#141a4a', '#39468a', '#1a2560', '#33448a'); g.drawPaint(Z.P('#fff', shader=Z.verlauf((0, 0), (0, k), [(0, o, 1), (.56, u, 1), (.57, a, 1), (1, b, 1)]))); [g.drawPath(Z.kreis(w * x + i * w * .06, k * y - abs(math.sin(i * 1.4)) * k * .04, k * .055), Z.P('#ffffff' if not nacht else '#5a66a8', .92)) for x, y in ((.12, .30), (.52, .20)) for i in range(5)]; g.drawPath(Z.kurve([(w * .55, k * .57), (w * .70, k * .46), (w * .85, k * .50), (w * 1.05, k * .44), (w * 1.05, k * .57)], True), Z.P('#8fae9a' if not nacht else '#2a3470')); [g.drawPath(Z.poly([(w * x, k * y), (w * (x + .10), k * y)], False), Z.P('#e6fbff' if not nacht else '#6a7ac0', .7, k * .006)) for x, y in [(R.random(), R.uniform(.60, .98)) for _ in range(34)]]; g.drawPath(Z.poly([(w * .28, k * .59), (w * .40, k * .59), (w * .38, k * .63), (w * .30, k * .63)]), Z.P('#c8352a')); g.drawPath(Z.poly([(w * .34, k * .40), (w * .34, k * .58), (w * .41, k * .58)]), Z.P('#ffffff'))
    rohr([(.15 + math.cos(a) * .46, -.05, 1.72 + math.sin(a) * .46) for a in [2 * math.pi * i / 40 for i in range(40)]], .065, m, 14, True); flaeche(.15, -.024, 1.72, .92, .92, bild(('stubensee', nacht), 512, 512, lambda g, w, k: (g.clipPath(Z.kreis(w / 2, k / 2, w * .49), skia.ClipOp.kIntersect, True), see_(g, w, k)), .3, 1.15, True)); [kugel(.15 + math.cos(a) * .47, -.115, 1.72 + math.sin(a) * .47, .017, m, fein=2) for a in [2 * math.pi * i / 10 for i in range(10)]]; [kasten(.15, -.05, 1.30, .03, .03, .86, m), kasten(.15, -.05, 1.705, .86, .03, .03, m)]
    bett_ and M.bett(1.72, -1.02, 0, 1.05, 1.9, 0, '#8a5530', '#c8402e', 'sterne'); ofen(-1.0, -.45); rettungsring(1.75, -.10, 1.80); M.regal(-2.05, -.18, 1.15, .8, .85, .26, 0, '#8a5530', 2); konserven(-1.95, -.28, 0, 4, 2); fass(-2.1, -1.15); M.lampe_decke(.1, -1.5, 2.75, nacht, '#2f6f8a'); M.teppich(-.1, -1.75, 0, 2.0, 1.2, '#2f6f8a', '#f0e2c0', 'rahmen')
    if voll:
        [kasten(x, -2.0, 2.60, .13, 4.0, .15, holz('#8a5a34', 'y'), .02) for x in (-1.9, -.65, .65, 1.9)]; DE.karte(1.02, 1.78, .52, .42, 'see') if bett_ else None; DE.wandregal(-.95 + 1.42, 1.02, .0001) if False else None; DE.wandregal(.88 if not bett_ else .15, 1.0, .95, .17, inhalt=('topf', 'boot', 'glas', 'buch'), seed=3); DE.korb(-.42, -.42, 0, .17, .22, 'holz'); D.kabel((-2.4, -.05, 2.50), (2.4, -.05, 2.50), .10, .008, '#d9b67a'); [kasten(-.55 + i * .20, -.055, 2.12 - .02 * (i % 2), .15, .02, .26, stoff(c), .01) for i, c in enumerate(('#e9b23a', '#ffffff'))]; M.bild_wand(2.24, 0, 1.38, .28, .22, 'boot', '#8a5530', seed=3); DE.schuhe(.72, -1.05, 0, '#e9b23a', 20) if bett_ else None; [rohr([(-1.32 + .16 * k, -.03, 1.62), (-1.32 + .16 * k, -.09, 1.60)], .008, m, 6) for k in range(2)]
        for k, r_ in ((-1.40, .10), (-1.62, .075)): zyl(k, -.06, 1.46, r_, .03, metall('#b9562a', .4), rot=(90, 0, 0), seg=26); kasten(k, -.075, 1.46 + r_, .025, .012, .16, metall('#3a3850', .5), .004)
        with ort(-.34, -.55, .78): pass
        dreh(-1.0, -.45, .79, [(0, 0), (.10, 0), (.12, .05), (.10, .13), (.03, .16), (.02, .18), (0, .18)], matt('#2f6fb8', .3, .12, 4), 22); rohr([(-.90, -.45, .85), (-.82, -.45, .92), (-.80, -.45, .95)], .014, matt('#2f6fb8', .3), 8); rohr([(-1.09, -.45, .92), (-1.05, -.45, 1.04), (-.95, -.45, 1.04), (-.91, -.45, .92)], .008, metall('#8a8f9c'), 8)


def schiff(x=0, y=0, z=0, rot=0, farbe='#2f5f9a', L=9., licht_=True, deck=True, name='FRIEDA'):
    """Kleiner Frachter, Bug zeigt nach +x: Platten, Nieten, Rost, Bullaugen, Anker, Kran, Kisten, Antennen."""
    with ort(x, y, z, rot):
        w = L / 2; B = 2.5; ru = blech(farbe, .5); rumpf_ = [(-w, .15), (-w * 1.02, 1.75), (w * .74, 1.75), (w * 1.05, 2.25), (w * .80, .15)]; prisma(rumpf_, B, ru, 0, -B / 2, 0, r=.22); prisma([(-w * .985, 0), (-w * 1.0, .42), (w * .87, .42), (w * .79, 0)], B * 1.004, blech('#c8402e', .7), 0, -B / 2 * 1.004, 0, r=.05); weiss = matt('#fbf4e4', .5, .10, 1.); kasten(-.12, 0, 1.70, L * .93, B * 1.02, .10, weiss, .03); kasten(-.12, 0, 1.28, L * .90, B * 1.012, .05, weiss, .02); deck and kasten(-.15, 0, 1.79, L * .86, B * .86, .02, dielen('#b9793e', '#a86a34'), 0)
        fl = leucht('#ffd98a', 3.4) if licht_ else glas('#3a4f78'); me = metall('#c9963a', .35); [(zyl(-w * .1 + k * .62, -B / 2 - .012, 1.02, .13, .05, me, rot=(90, 0, 0), seg=22, mitte=True), zyl(-w * .1 + k * .62, -B / 2 - .03, 1.02, .095, .04, fl, rot=(90, 0, 0), seg=22, mitte=True)) for k in range(5)]; tafel_(-w * .62, -B / 2 - .012, 1.0, 1.5, .30, name); rohr([(w * .80, -B / 2 - .04, 1.55), (w * .80, -B / 2 - .05, 1.05)], .03, metall('#5a5f70'), 8); prisma([(-.20, .10), (-.13, -.04), (0, -.10), (.13, -.04), (.20, .10), (.09, .02), (.03, -.01), (.03, .30), (-.03, .30), (-.03, -.01), (-.09, .02)], .05, metall('#5a5f70'), w * .80, -B / 2 - .08, .88, r=.008)
        hc = blech('#f4ecda', .35); kasten(-w * .52, 0, 1.78, 2.5, 1.9, 1.35, hc, .08); kasten(-w * .50, 0, 3.10, 1.9, 1.7, .95, hc, .07); kasten(-w * .50, 0, 4.03, 2.2, 1.95, .12, matt('#c8402e', .5, .12), .04); kasten(-w * .52, 0, 3.06, 2.66, 2.06, .06, matt('#c8402e', .5, .12), .02); [(kasten(-w * .50 + k * .56, .845 * u, 3.32, .48, .06, .54, weiss, .03), kasten(-w * .50 + k * .56, .87 * u, 3.36, .42, .06, .46, fl, .03)) for k in (-1, 0, 1) for u in (-1, 1)]; [(zyl(-w * .52 + k * .6, .935 * u, 2.42, .21, .06, me, rot=(90, 0, 0), seg=24, mitte=True), zyl(-w * .52 + k * .6, .95 * u, 2.42, .16, .06, fl, rot=(90, 0, 0), seg=24, mitte=True)) for k in (-1, 0, 1) for u in (-1, 1)]; [rohr([(-w * .52 - 1.33, -1.0, 3.12 + q), (-w * .52 + 1.33, -1.0, 3.12 + q)], .014, weiss, 6) for q in (.18, .34)]
        zyl(-w * .82, 0, 1.8, .34, 2.1, blech('#c8402e', .6), seg=26); zyl(-w * .82, 0, 3.35, .352, .38, weiss, seg=26); zyl(-w * .82, 0, 3.88, .36, .10, matt('#2a2540', .6), seg=26); kisten = ((w * .02, '#e08a3a'), (w * .30, '#3f8f7a')); [(kasten(k, 0, 1.78, 1.05, 1.5, .62, matt(c, .6, .12, 2.), .03), [kasten(k - .42 + j * .14, -.765, 1.82, .05, .02, .54, matt(Z.dunkel(c, .14), .6), .008) for j in range(7)]) for k, c in kisten]; kasten(w * .02, 0, 2.41, .8, 1.1, .5, matt('#8a5a9a', .6, .12, 2.), .03); [kasten(w * .47 + a, b, 1.80, .36, .36, .34, holz('#b9854a', 'x'), .015) for a, b in ((0, -.5), (.1, .1))]; fass(w * .47, .62, 1.80)
        zyl(w * .62, 0, 1.8, .06, 2.5, holz('#8a5530', 'z')); kugel(w * .62, 0, 4.32, .13, leucht('#ff7a5a', 6.) if licht_ else matt('#c8402e')); sl = matt('#3a3448'); [rohr(q, .02, sl, 6) for q in ([(w * .62, 0, 4.2), (w * 1.0, 0, 2.3)], [(w * .62, 0, 4.2), (-w * .25, 0, 4.1)], [(w * .62, 0, 3.4), (w * .18, 0, 2.7)], [(w * .62, 0, 3.9), (w * .55, -1.15, 1.8)], [(w * .62, 0, 3.9), (w * .55, 1.15, 1.8)])]; rohr([(w * .62, 0, 2.2), (w * .22, 0, 3.5)], .045, holz('#c9965c', 'z'), 8); [rohr([(-w * .50 + a, .4, 4.1), (-w * .50 + a, .4, 4.1 + b)], .015, sl, 6) for a, b in ((-.6, 1.1), (-.3, .8), (.5, 1.3))]; D.kabel((-w * .50 + .5, .4, 5.3), (w * .62, 0, 4.4), .25, .01); [prisma([(0, 0), (.22, -.02), (.22, .14), (0, .16)], .01, stoff(c), -w * .50 + .5 + (i + 1) * .75, .33 - i * .06, 5.0 - .16 * i - .05 * i * (4 - i) * .3, r=0) for i, c in enumerate(('#d9342a', '#f2c23a', '#2f6fb8', '#ffffff'))]
        [zyl(q, -B / 2 * .97, 1.8, .018, .42, weiss, seg=8) for q in [-w * .05 + .32 * i for i in range(12)]]; [rohr([(-w * .05, -B / 2 * .97, 1.8 + k), (w * .73, -B / 2 * .97, 1.8 + k)], .014, weiss, 6) for k in (.2, .42)]; rettungsring(-w * .52 + 1.05, -.99, 2.42, .17)


def tafel_(x, y, z, b, h, txt):
    from haeuser import schriftzug
    flaeche(x, y, z, b, h, bild(('bootsname', txt), 768, int(768 * h / b), lambda g, w, k: Z.text(g, txt, w / 2, k * .82, k * .95, '#ffffff', 'fett'), .6, 0, True))


def blech(c, rost=.4, w=1.15, h=.62):
    """Schiffsblech: Platten mit Naht, Nietenreihen, Rostlaeufer, Salzflecken."""
    def bau(nt, b):
        b.inputs['Roughness'].default_value = .5; v = _welt(nt); t = _objkoord(nt); sp = N(nt, 'SeparateXYZ'); nt.links.new(t, sp.inputs[0]); X = _rechne(nt, 'ADD', sp.outputs['X'], sp.outputs['Y']); co = N(nt, 'CombineXYZ'); nt.links.new(_rechne(nt, 'ADD', X, 30.), co.inputs[0]); nt.links.new(_rechne(nt, 'ADD', sp.outputs['Z'], 30.), co.inputs[1]); br = N(nt, 'TexBrick', inp={'Scale': 1., 'Mortar Size': .010, 'Mortar Smooth': .3, 'Bias': 0., 'Brick Width': w, 'Row Height': h}); br.inputs['Color1'].default_value = (.88, .88, .88, 1); br.inputs['Color2'].default_value = (1.08, 1.08, 1.08, 1); br.inputs['Mortar'].default_value = (.55, .55, .58, 1); nt.links.new(co.outputs[0], br.inputs['Vector']); f = _mal(nt, _variation(nt, _rgb_(nt, c), v, .055, .9), br.outputs[0])
        st = N(nt, 'CombineXYZ'); nt.links.new(_rechne(nt, 'MULTIPLY', X, 6.), st.inputs[0]); nt.links.new(_rechne(nt, 'MULTIPLY', sp.outputs['Z'], .5), st.inputs[1]); re = _rausch(nt, st.outputs[0], 1., 5., .65); fl = _rausch(nt, v, 1.7, 5., .65); f = _misch(nt, _rechne(nt, 'MULTIPLY', _rechne(nt, 'MULTIPLY', _spanne(nt, re, .50, .64, 0., 1.), _spanne(nt, fl, .45, .60, 0., 1.)), rost), f, '#9a5230'); f = _mal(nt, f, _spanne(nt, re, .3, .7, .90, 1.08)); nt.links.new(f, b.inputs['Base Color']); _bump(nt, b, _rechne(nt, 'ADD', _rechne(nt, 'SUBTRACT', 1., br.outputs[1]), _rechne(nt, 'MULTIPLY', fl, .3)), .4, .02)
    return _neu_mat(('blech', c, rost, w, h), bau)


def deck(nacht=False, farbe='#2f5f9a', voll=True):
    """An Deck: Reling vorn und hinten, Steuerhaus links, offene See. Boden z = 0."""
    import moebel as M
    kasten(0, .4, -.12, 13, 4.8, .12, dielen('#b9834e', '#a26f3f', quer=True), 0); w = matt('#fbf4e4', .5, .10, 1.2); zaun_y = 2.7; [(zyl(x, zaun_y, 0, .035, 1.0, w, seg=12), kugel(x, zaun_y, 1.02, .05, w, fein=2), zyl(x, zaun_y, 0, .07, .04, w, seg=12)) for x in [-6 + .85 * i for i in range(15)]]; [rohr([(-6.3, zaun_y, k), (6.3, zaun_y, k)], .032 if k == 1. else .018, w) for k in (.25, .50, .75, 1.0)]; kasten(0, zaun_y + .05, -.05, 13, .1, .22, blech(farbe, .5), .03)
    hc = blech('#f4ecda', .4); me = metall('#c9963a', .3); kasten(-4.0, 1.5, 0, 2.6, 2.0, 2.75, hc, .06); kasten(-4.0, 1.4, 2.72, 3.0, 2.5, .14, matt('#c8402e', .5, .12), .05); kasten(-4.0, .49, 0, 2.62, .06, .18, matt('#c8402e', .6, .12), .01); [zyl(-4.4 + k * .9, .48, 1.62, .25, .08, me, rot=(90, 0, 0), seg=30, mitte=True) or zyl(-4.4 + k * .9, .44, 1.62, .19, .06, leucht('#ffd98a', 1.6) if nacht else glas('#3a4f78'), rot=(90, 0, 0), seg=30, mitte=True) for k in (0, 1)]; [kugel(-4.4 + k * .9 + math.cos(a) * .225, .43, 1.62 + math.sin(a) * .225, .013, me, fein=1) for k in (0, 1) for a in [i * .785 for i in range(8)]]
    rettungsring(2.7, 2.62, .66); fass(3.75, 2.0); fass(4.35, 1.75, 0, .27, .68, '#8a5a3a'); [rohr([(2.0 + math.cos(a) * r_, 1.95 + math.sin(a) * r_, .05 + .05 * i) for a in [2 * math.pi * k / 26 for k in range(26)]], .035, tau(), 10, True) for i, r_ in enumerate((.30, .29, .27))]
    if voll:
        [M.kiste(x, y, 0, b, t, h, r, c) for x, y, b, t, h, r, c in ((-2.05, 2.15, .62, .5, .45, 6, '#b9854a'), (-1.55, 2.25, .45, .4, .32, -12, '#c9965c'), (-2.0, 2.15, .4, .35, .0001, 0, '#c9965c'))]; D.obstkiste(-1.62, 1.72, 0, 8, 1, kipp=0); netzhaufen(-.85, 2.25); [(zyl(x, 2.25, 0, .07, .26, metall('#3a3850', .5), seg=18), zyl(x, 2.25, .24, .11, .05, metall('#3a3850', .5), seg=18)) for x in (1.15, 1.42)]; rohr([(1.15, 2.18, .16), (1.30, 2.12, .13), (1.42, 2.32, .15), (1.28, 2.36, .17), (1.15, 2.30, .18)], .025, tau(), 8, True); lk = [(-6, 2.7, 2.6), (6, 2.7, 2.6)]; [zyl(x, 2.7, 0, .035, 2.62, w, seg=12) for x in (-2.6, 4.9)]; from haeuser import wimpel; wimpel((-2.6, 2.68, 2.55), (4.9, 2.68, 2.55), 20, .22); M.eimer(3.1, 2.15, 0, '#2f8f9a', .13, .24); rohr([(3.3, 2.5, .02), (3.55, 2.62, 1.35)], .018, holz('#c9965c', 'z'), 8); kasten(3.29, 2.48, 0, .24, .06, .16, matt('#e6dcc6', .95, .2, 20), .02); D.wandlampe(-3.05, .46, 2.25, True, watt=0)


def tau(c='#d9b67a'):
    """Gedrehtes Tau: schraege Riffel."""
    def bau(nt, b):
        b.inputs['Roughness'].default_value = .95; v = _welt(nt); w = N(nt, 'TexWave', wave_type='BANDS', bands_direction='DIAGONAL', inp={'Scale': 22., 'Distortion': 1.}); nt.links.new(v, w.inputs['Vector']); nt.links.new(_mal(nt, _variation(nt, _rgb_(nt, c), v, .12, 4.), _spanne(nt, w.outputs[0], 0., 1., .62, 1.12)), b.inputs['Base Color']); _bump(nt, b, w.outputs[0], .8, .01)
    return _neu_mat(('tau', c), bau)


def netzhaufen(x, y, z=0, r=.36, farbe='#3f8f8a'):
    """Fischernetz als Haufen mit Korken."""
    R = random.Random(3); m = matt(farbe, .9, .16, 6); [rohr([(x + math.cos(a + i) * r * (.35 + .65 * R.random()), y + math.sin(a * 1.3 + i * 2) * r * .55, z + .03 + R.random() * r * .55 * math.exp(-((a - 3) ** 2) * .1)) for a in [j * .5 for j in range(13)]], .008, m, 5) for i in range(34)]; [zyl(x + R.uniform(-r, r), y - R.uniform(.0, r * .6), z + R.uniform(.03, .16), .05, .07, matt(c, .7, .12, 5), rot=(R.uniform(0, 90), R.uniform(0, 90), 0), seg=16) for c in ('#d9342a', '#f2a02e', '#f2a02e', '#ffffff', '#d9342a', '#f2a02e')]


def steuerhaus():
    """Bruecke eines Schiffs im Sturm: Holz, drei grosse Scheiben, Pult mit Instrumenten, Karten, Funkgeraet."""
    import raeume as RA, moebel as M, deko as DE
    RA.raum(4.8, 3.4, 2.6, '#8a5a34', '#c99a64', dielen('#a8703e', '#8f5a30'), leiste=.88, rail='#5a3a24', aussen=False, muster='rauten', muster_farbe='#a8763e'); r_ = holz('#5a3a24', 'x', .25); rz = holz('#5a3a24', 'z', .25); me = metall('#c9963a', .3)
    for i, x in enumerate((-1.35, 0, 1.35)): kasten(x, -.03, 1.12, 1.16, .05, .92, rz, .03); DE.sturmfenster(x, 1.18, 1.04, .80, -.062, i + 1); kasten(x, -.085, 1.18, .035, .03, .80, rz, .004); kasten(x, -.10, 1.08, 1.24, .10, .05, r_, .015); [kugel(x + u * .53, -.062, 1.15 + v * .86, .014, me, fein=1) for u in (-1, 1) for v in (0, 1)]; rohr([(x + .18, -.075, 1.99), (x + .03, -.080, 1.52)], .008, matt('#1f1c2e'), 6)
    kasten(0, -.42, 0, 3.9, .55, .86, holz('#7a4a2a'), .04); [kasten(-1.65 + i * .66, -.705, .12, .56, .02, .34, holz('#8f5a34', 'x'), .015) for i in range(6)]; [kasten(-1.65 + i * .66, -.722, .28, .14, .015, .022, me, .006) for i in range(6)]; kasten(0, -.42, .85, 4.0, .62, .05, holz('#a8713e'), .02); [M.uhr(x, -.72, .66, .13, 3 + i * 3, 20) for i, x in enumerate((-1.5, -1.1, 1.3))]
    with ort(-1.42, -.42, .90): kasten(0, .06, 0, .52, .26, .30, matt('#3a4a5a', .5, .10), .02); [zyl(-.17 + k * .085, -.075, .08, .022, .02, matt(c, .4), rot=(90, 0, 0), seg=14) for k, c in enumerate(('#d9342a', '#e9b23a', '#f1ece0', '#3f9a6a', '#f1ece0'))]; kasten(-.10, -.072, .16, .24, .008, .10, leucht('#8fe0a8', 1.6), .004); kasten(.15, -.072, .15, .14, .008, .12, matt('#1f1c2e', .9), .004); rohr([(.26, .05, .1), (.38, .0, .02), (.44, -.08, .0), (.36, -.16, .01)], .008, matt('#1f1c2e'), 6)
    with ort(-.55, -.46, .90): dreh(0, 0, 0, [(0, 0), (.15, 0), (.13, .04), (.10, .16), (.14, .20), (.14, .26), (0, .26)], me, 28); zyl(0, 0, .262, .115, .006, matt('#fbf4e2', .4), seg=28); kasten(0, 0, .268, .015, .17, .004, matt('#d9342a'), 0, rot=(0, 0, 30))
    [(kasten(.55 + i * .16, -.46, .90, .11, .16, .05, matt('#3a3850', .5), .01), rohr([(.55 + i * .16, -.46, .94), (.55 + i * .16, -.46 - .06 + .05 * i, 1.12)], .010, me, 6), kugel(.55 + i * .16, -.46 - .06 + .05 * i, 1.13, .026, matt(c, .35), fein=2)) for i, c in enumerate(('#d9342a', '#e9b23a', '#2f8f5a'))]; flaeche(1.35, -.42, .904, .62, .42, bild(('karte', 'see'), 900, 600, DE._seekarte, .9), (0, 0, 8)); kugel(1.62, -.36, 1.0, .10, me); zyl(1.08, -.50, .90, .035, .085, matt('#d9342a', .35), seg=20); M.buecher(1.80, -.22, .90, .24, .2, 6)
    lampe(.0, -1.6, 2.25, '#ffb765', 46, .2); dreh(0, -1.6, 2.32, [(.16, 0), (.05, .16), (0, .17)], me); rettungsring(-2.05, -.10, 1.75, .22); [kasten(x, -1.6, 2.44, .14, 3.4, .16, holz('#6b4226', 'y'), .02) for x in (-1.9, -.68, .68, 1.9)]; DE.karte(2.12, 1.72, .36, .48, 'see'); [rohr([(-2.35, -.06, q), (2.35, -.06, q)], .018, metall('#b9562a', .45), 8) for q in (2.12, 2.20)]; [kasten(k, -.06, 2.08, .04, .05, .18, me, .006) for k in (-1.9, -.68, .68, 1.9)]


def galerie(nacht=True):
    """Aussen auf dem Umgang des Leuchtturms: Riffelblech, Gelaender, Laternenhaus mit sichtbarer Linse, Sturmsee tief unten."""
    ne = ('#232f78', '#6f80cc') if nacht else ('#1f86a8', '#9fdce0'); meer(-9.0, .8 if nacht else .2, *ne, y0=-2, y1=260, b=220, seed=5); [fels(x, y, -9.4, r, '#5f5a80', i, nass=-9) for i, (x, y, r) in enumerate(((-15, 30, 3.), (-10, 34, 1.8), (13, 42, 2.6)))]; [schaum(x, y, -8.6, r * 1.2, 26, i, .5) for i, (x, y, r) in enumerate(((-15, 30, 3.), (-10, 34, 1.8), (13, 42, 2.6)))]
    zyl(0, .6, -.16, 3.4, .16, riffelblech('#a9a4b8'), seg=72); zyl(0, .6, -.13, 3.46, .10, blech('#c9402f', .5), seg=72); w = matt('#2f2a4a', .5, .10, 3.); G = [math.radians(a) for a in range(0, 360, 10)]; [(zyl(math.cos(a) * 3.2, .6 + math.sin(a) * 3.2, 0, .024, .66, w, seg=8), kugel(math.cos(a) * 3.2, .6 + math.sin(a) * 3.2, .68, .040, w, fein=2), zyl(math.cos(a) * 3.2, .6 + math.sin(a) * 3.2, 0, .055, .03, w, seg=10)) for a in G]; [rohr([(math.cos(a) * 3.2, .6 + math.sin(a) * 3.2, k) for a in G], .028 if k > .6 else .016, w, zu=True) for k in (.17, .34, .51, .67)]
    X, Y = 1.7, 2.0; zyl(X, Y, 0, 1.25, .75, blech('#c9402f', .5, .60, .75), seg=48); me = metall('#d9a540', .35); zyl(X, Y, .72, 1.30, .07, matt('#efe6d4', .6, .1), seg=48); [kugel(X + math.cos(a) * 1.26, Y + math.sin(a) * 1.26, .66, .018, me, fein=1) for a in [2 * math.pi * i / 40 for i in range(40)]]; linse(X, Y, .02, not nacht, 1.45); [kasten(X + math.cos(a) * 1.15, Y + math.sin(a) * 1.15, .74, .07, .07, 2.2, matt('#e6dfee', .6, .1), .01, rot=(0, 0, math.degrees(a))) for a in [math.pi * i / 6 for i in range(12)]]; [rohr([(X + math.cos(a) * 1.14, Y + math.sin(a) * 1.14, k) for a in [2 * math.pi * i / 48 for i in range(48)]], .016, matt('#e6dfee', .6), 6, True) for k in (1.45, 2.15)]; zyl(X, Y, 2.9, 1.5, .2, blech('#c9402f', .5, .6, .4), seg=48)
    [rohr([(-2.0 + math.cos(a) * q, 1.7 + math.sin(a) * q, .03 + .04 * i) for a in [2 * math.pi * k / 24 for k in range(24)]], .028, tau(), 8, True) for i, q in enumerate((.24, .23, .24))]; kasten(-1.25, 2.2, 0, .5, .36, .32, holz('#8a5a34', 'x'), .02); rettungsring(-.3, 3.68, .34, .20)


def riffelblech(c='#a9a4b8'):
    def bau(nt, b):
        b.inputs['Roughness'].default_value = .45; b.inputs['Metallic'].default_value = .25; v = _welt(nt); m = N(nt, 'Mapping'); m.inputs['Rotation'].default_value = (0, 0, .785); m.inputs['Scale'].default_value = (13., 13., 13.); nt.links.new(v, m.inputs['Vector']); k = N(nt, 'TexChecker', inp={'Scale': 1.}); nt.links.new(m.outputs[0], k.inputs['Vector']); e = _rechne(nt, 'MULTIPLY', k.outputs[1], 1.); pl = N(nt, 'TexBrick', inp={'Scale': 1., 'Mortar Size': .014, 'Brick Width': 1.2, 'Row Height': 1.2}); pl.inputs['Color1'].default_value = (.92, .92, .92, 1); pl.inputs['Color2'].default_value = (1.06, 1.06, 1.06, 1); pl.inputs['Mortar'].default_value = (.4, .4, .45, 1); nt.links.new(v, pl.inputs['Vector']); f = _mal(nt, _mal(nt, _variation(nt, _rgb_(nt, c), v, .13, 1.2), _spanne(nt, e, 0., 1., .82, 1.10)), pl.outputs[0]); f = _misch(nt, _spanne(nt, _rausch(nt, v, 2.2, 5., .65), .58, .72, 0., .5), f, '#8a5a48'); nt.links.new(f, b.inputs['Base Color']); _bump(nt, b, e, .5, .01)
    return _neu_mat(('riffel', c), bau)


def liegestuhl(x, y, z=0, rot=0, c1='#e0402f', c2='#fbf4e4'):
    with ort(x, y, z, rot):
        h = holz('#c9965c', 'x'); st = [(.62, .30), (.20, .22), (-.18, .30), (-.62, .92)]; [rohr([(a, u * .27, b) for a, b in ((.72, .36), (-.72, 1.02))], .024, h) or rohr([(a, u * .27, b) for a, b in ((-.42, 0), (.40, .34))], .022, h) or rohr([(.55, u * .27, 0), (-.36, u * .27, .68)], .022, h) for u in (-1, 1)]
        for i in range(5):
            y0 = -.23 + i * .092
            for (a, b), (c, d) in zip(st, st[1:]): prisma([(a, b), (c, d), (c, d + .018), (a, b + .018)], .092, stoff(c1 if i % 2 == 0 else c2), 0, y0, 0, r=.002)

"""Pflanzen, Boden, Berge. Alles in Metern, z = Unterkante."""
import math, random
from welt import *

GRUEN = ['#5f9f36', '#6fae35', '#4f8f3a', '#79b240']; HERBST = ['#d9822e', '#c9562a', '#e0a531', '#b8482a']


def boden(b=60, t=60, mat=None, y=0, z=-.012): kasten(0, y, z - .3, b, t, .3, mat or gras(), 0)


def baum(x, y, z=0, h=3.2, farbe=None, seed=1, art='kugel'):
    """art 'kugel' = Wolke aus buschigen Kugeln, 'rund' = eine Krone, 'tanne'."""
    R = random.Random(seed); c = farbe or R.choice(GRUEN)
    if art == 'tanne':
        zyl(x, y, z, h * .035, h * .25, holz('#7a4a28', 'z')); n = 5
        for i in range(n): u = i / n; q = h * (.26 - .20 * u); dreh(x, y, z + h * (.14 + .17 * i), [(0, 0), (q, .0), (q * .96, h * .025), (q * .42, h * .15), (0, h * .27)], laub(farbe or '#2f6b3c'), 14, (0, 0, i * 25))
        return
    zyl(x, y, z, h * .045, h * .55, holz('#8a5a34', 'z'), r2=h * .03); rohr([(x, y, z + h * .4), (x + h * .1, y, z + h * .55)], h * .018, holz('#8a5a34', 'z'))
    if art == 'rund': kugel(x, y, z + h * .68, h * .30, laub(c), (1.1, 1.1, .95), 5, .10, seed); return
    for i in range(8):
        w = i * 2.4 + R.random(); r = h * (.12 + .15 * (i % 3) / 2); q = h * R.uniform(.16, .22); kugel(x + math.cos(w) * r, y + math.sin(w) * r * .8, z + h * (.58 + .045 * i), q, laub(c), (1, 1, .88), 4, .09, seed + i)


def busch(x, y, z=0, r=.4, farbe=None, seed=1):
    R = random.Random(seed); c = farbe or R.choice(GRUEN)
    for i in range(4): kugel(x + (i - 1.5) * r * .55, y + R.uniform(-.1, .1), z + r * (.45 + .12 * (i % 2)), r * R.uniform(.5, .68), laub(c), (1, 1, .92), 4, .09, seed + i)


def hecke(x, y, z=0, l=3., h=.7, t=.45, farbe='#5c9a34'):
    n = max(2, int(l / .32))
    for i in range(n): kugel(x + (i - (n - 1) / 2) * l / n, y, z + h * .5, .30, laub(farbe), (1, t / .55, h / .56), 4, .10, i % 5)


def grashalme(x, y, z=0, seed=0, n=7, h=.13):
    R = random.Random(seed); m = matt(R.choice(['#6fae35', '#5f9f30', '#83bd45']), .9, 0)
    for i in range(n): a = R.uniform(0, 6.28); q = R.uniform(0, .05); prisma([(-.010, 0), (.010, 0), (R.uniform(-.04, .04), h * R.uniform(.6, 1.1))], .003, m, x + math.cos(a) * q, y + math.sin(a) * q, z, (R.uniform(-22, 22), R.uniform(-22, 22), R.uniform(0, 180)), 0)


def wiese(x0, x1, y0, y1, n=90, seed=2, z=0, blumen=True, frei=None):
    """Grasbueschel und Bluemchen verstreut. frei = (x0,x1,y0,y1) bleibt leer."""
    R = random.Random(seed); P_ = []
    while len(P_) < n:
        q = (R.uniform(x0, x1), R.uniform(y0, y1))
        if frei and frei[0] < q[0] < frei[1] and frei[2] < q[1] < frei[3]: n -= 1; continue
        P_.append((*q, z, R.uniform(0, 360), R.uniform(.7, 1.5)))
    for k in range(3): viele(P_[k::3], lambda: grashalme(0, 0, 0, k))
    if blumen: viele([(R.uniform(x0, x1), R.uniform(y0, y1), z, R.uniform(0, 360), R.uniform(.7, 1.2)) for _ in range(n // 4)], lambda: (zyl(0, 0, 0, .004, .09, matt('#5f9f30')), kugel(0, 0, .095, .024, matt('#ffffff'), (1, 1, .5), 2), kugel(0, 0, .105, .011, matt('#ffcf3a'), fein=1)))


def blumen(x, y, z=0, b=.6, farben=('#d92e2a', '#e8504a'), seed=1, h=.16):
    """Blumenreihe mit Blattwerk, fuer Kasten und Beet."""
    R = random.Random(seed); n = max(3, int(b / .07))
    for i in range(n): px = x + (i - (n - 1) / 2) * b / n; kugel(px, y, z + h * .35, .055, laub('#4c8a34'), (1, 1, 1), 2, .15, i % 4); c = matt(R.choice(farben), .7, 0); [kugel(px + R.uniform(-.03, .03), y + R.uniform(-.05, .05), z + h * R.uniform(.7, 1.05), R.uniform(.024, .036), c, fein=1) for _ in range(3)]


def berg(x, y, b, h, farbe='#7d8a78', schnee=True, seed=1, z=0):
    """Ferner Berg mit Schneekappe."""
    import bmesh
    from mathutils import noise, Vector as V
    import bpy
    n = 34; bm = bmesh.new(); vs = [[None] * (n + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        for j in range(n + 1): u, v = i / n * 2 - 1, j / n * 2 - 1; r = math.hypot(u, v); q = max(0, 1 - r) ** 1.15; k = 1 + .55 * noise.noise(V((u * 3 + seed, v * 3, 0))) + .28 * noise.noise(V((u * 8 + seed, v * 8, 3))); vs[i][j] = bm.verts.new((u * b / 2, v * b / 2, h * q * k))
    for i in range(n):
        for j in range(n): bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    me = bpy.data.meshes.new('berg'); bm.to_mesh(me); bm.free()
    def bau(nt, bs):
        bs.inputs['Roughness'].default_value = .95; t = N(nt, 'TexCoord'); sp = N(nt, 'SeparateXYZ'); nt.links.new(t.outputs['Object'], sp.inputs[0]); nz = N(nt, 'TexNoise', inp={'Scale': 8. / b}); nt.links.new(t.outputs['Object'], nz.inputs['Vector']); a = N(nt, 'Math', operation='MULTIPLY_ADD'); a.inputs[1].default_value = h * .5; nt.links.new(nz.outputs[0], a.inputs[0]); nt.links.new(sp.outputs['Z'], a.inputs[2]); mr = N(nt, 'MapRange', inp={'From Min': h * .78, 'From Max': h * .9}); nt.links.new(a.outputs[0], mr.inputs['Value']); m = N(nt, 'Mix', data_type='RGBA'); m.inputs[6].default_value = (*lin(farbe), 1); m.inputs[7].default_value = (*lin('#f4f6fb'), 1) if schnee else (*lin(farbe), 1); nt.links.new(mr.outputs[0], m.inputs[0]); nt.links.new(m.outputs[2], bs.inputs['Base Color'])
    from welt import _neu_mat, _setze
    _setze(me, _neu_mat(('berg', farbe, schnee, b, h), bau), x, y, z)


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

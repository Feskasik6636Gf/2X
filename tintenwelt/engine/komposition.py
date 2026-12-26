"""Setzt flache Tinten-Figuren in die 3D-Platte: Verdeckung, echter Schattenwurf, Kontaktschatten, Lichtfarbe, Tiefenschaerfe, Entwicklung."""
import math, json, numpy as np, cv2, skia
from numba import njit, prange
import puppe as PU
from zeichnen import *

M = .5                                                                     # 1 H = 0.5 m


def srgb(x): x = np.clip(x, 0, None); return np.where(x <= .0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - .055)
def lin3(c): return np.array([(q / 255 / 12.92 if q <= 10 else ((q / 255 + .055) / 1.055) ** 2.4) for q in rgb(c)], np.float32)
def f3(c): return np.array(rgb(c), np.float32) / 255


GRAD = {'tag': dict(belichtung=1.42, gelbgruen=.42), 'abend': dict(gelbgruen=.20), 'lampe': dict(belichtung=1.42), 'mond': dict(belichtung=1.95, ton=(1.18, 1.0, .92)), 'nacht': dict(belichtung=2.35, ton=(1.18, 1.0, .92), grau=.45), 'zimmer': dict(gelbgruen=.10)}      # Entwicklung je Stimmung, gemessen gegen style.json; wirkt ohne neues Rendern


def entwickeln(x, st):
    """Linear -> Bild: weiche Schulter, damit Weiss nicht ausbrennt; Gruen wird waermer (Wiese im Vorbild #a5c545)."""
    st = {**GRAD.get(st.get('name'), {}), **st}
    x = np.maximum(x.astype(np.float32), 0) * st.get('belichtung', 1.) * np.float32(st.get('ton', (1, 1, 1))); q = st.get('grau', 0.); q = q and q * np.clip((x[..., 2:] - x[..., :1]) / (x[..., 2:] + 1e-6) * 1.6, 0, 1); x = x if isinstance(q, float) else x * (1 - q) + q * 1.7 * (x @ np.float32([[.2126], [.7152], [.0722]])) * np.float32([1.06, .98, 1.12]); L = x.max(2, keepdims=True) + 1e-6; w = 1.12; y = L / np.power(1 + np.power(L / w, 3.2), 1 / 3.2); o = srgb(x * (y / L)).astype(np.float32); k = st.get('gelbgruen', 0.)
    if k: d = np.clip(o[..., 1] - np.maximum(o[..., 0], o[..., 2]), 0, 1); o[..., 0] += k * d; o[..., 2] -= .35 * k * d; np.clip(o, 0, 1, out=o)
    return o


def himmel_malen(w, h, st, seed=3, horizont=.62):
    """Himmel mit Verlauf und runden Wolken oder Sternen, wie im Vorbild."""
    import random
    R = random.Random(seed); sf = skia.Surface.MakeRasterN32Premul(w, h); g = sf.getCanvas(); o, u = st['oben'], st['unten']; g.drawPaint(P('#fff', shader=verlauf((0, 0), (0, h * horizont), [(0, o, 1), (.55, mix(o, u, .55), 1), (1, u, 1)])))
    if st.get('sterne'):
        for _ in range(150): x, y = R.random() * w, R.random() ** 1.4 * h * .6; g.drawPath(kreis(x, y, R.uniform(.5, 1.7) * w / 1920), P('#ffffff', R.uniform(.25, .95)))
        mx, my = w * .76, h * .15; g.drawPath(kreis(mx, my, h * .10), P('#cfd4ff', .16, blur=h * .03)); g.drawPath(kreis(mx, my, h * .042), P('#eef0ff'))
    else:
        for i in range(st.get('wolken', 7)):
            cx, cy, s = w * (R.random() * 1.1 - .05), h * R.uniform(.10, .44), h * R.uniform(.05, .11); weich = st.get('wolkenfarbe', '#ffffff')
            for a in (0, 1):
                q = None
                for j in range(6): p = kreis(cx + (j - 2.5) * s * .8, cy - abs(math.sin(j * 1.3 + i)) * s * .5 + (s * .13 if a == 0 else 0), s * (.62 + .3 * math.sin(j * 2.1 + i) ** 2), s * .5); q = plus(q, p) if q else p
                g.drawPath(q, P(mix(u, o, .25) if a == 0 else weich, .75, blur=s * .07))
    return sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3].astype(np.float32) / 255


def _fleckfrei(o, n=3):
    """Einzelne dunkle Bildpunkte an Kanten weg."""
    md = cv2.medianBlur(o, n); L = o.max(2); w = (L < .62 * md.max(2)) & (md.max(2) > .30); w &= cv2.boxFilter(w.astype(np.float32), -1, (7, 7), normalize=False) < 9; o[w] = md[w]; return o


class Platte:
    def __init__(s, pfad, fokus=None, unschaerfe=0., himmel=None):
        z = np.load(pfad); s.m = json.loads(str(z['meta'])); st = s.st = s.m['stimmung']; s.w, s.h = s.m['w'], s.m['h']; s.Mk = np.array(s.m['Mk'], np.float64); s.f = s.w / 2 / math.tan(math.radians(s.m['kam']['fov']) / 2)
        s.pos = z['pos']; al = z['alpha'].astype(np.float32)[..., None]; tief = -(s.pos @ s.Mk[2, :3].astype(np.float32) + np.float32(s.Mk[2, 3])); tief[al[..., 0] < .5] = 1e5; s.tief = tief.astype(np.float32); s.pos[al[..., 0] < .97] = 1e4; s.sk = z['sk']                # Randpunkte zum Himmel haben gemittelte Orte: keinen Schatten annehmen
        s.kam = np.linalg.inv(s.Mk); s.rechts = s.kam[:3, 0]; s.hoch = s.kam[:3, 1]; s.kpos = s.kam[:3, 3]; hor = s.h / 2 + s.f * math.tan(math.asin(np.clip(s.kam[2, 2] * -1, -1, 1))) * -1
        hm = himmel if himmel is not None else himmel_malen(s.w, s.h, st, horizont=float(np.clip(hor / s.h, .25, 1.4)))
        def fertig(x):
            x = entwickeln(x, st)
            if st.get('dunst'): c, k = st['dunst']; q = 1 - np.exp(-np.maximum(s.tief - 7, 0) * k); q = np.clip(q, 0, .8)[..., None]; x = x * (1 - q) + f3(c) * q
            o = (x * al + hm * (1 - al)).astype(np.float32)                 # Combined ist vormultipliziert, Rand passt
            return _fleckfrei(o)
        s.a, s.b = fertig(z['a']), fertig(z['b']); s.fokus, s.staerke = fokus, unschaerfe
        if unschaerfe > 0 and fokus: s.a, s.b = s._tiefe(s.a), s._tiefe(s.b)
        d = s.m['zur_sonne']; s.sonne = np.array(d, np.float64); s.licht_x = float(np.dot(s.sonne, s.rechts))

    def coc(s, d): return s.staerke * s.w / 1920 * 26 * np.abs(1 - s.fokus / np.maximum(d, .2)) if s.fokus else 0 * d

    def _tiefe(s, x):
        c = np.minimum(s.coc(s.tief), 30 * s.w / 1920); c = cv2.GaussianBlur(np.maximum(c, cv2.erode(c, np.ones((3, 3)))).astype(np.float32), (0, 0), 2); stufen = [0, 1.6, 3.6, 8, 17]; bl = [x] + [cv2.GaussianBlur(x, (0, 0), q * s.w / 1920) for q in stufen[1:]]; e = np.array([0, 2., 5., 12., 28.]) * s.w / 1920; o = x.copy()
        for i in range(4): u = np.clip((c - e[i]) / (e[i + 1] - e[i]), 0, 1)[..., None]; o = np.where(c[..., None] > e[i], bl[i] * (1 - u) + bl[i + 1] * u, o)
        return o.astype(np.float32)

    def projiziere(s, p):
        q = s.Mk @ np.array([*p, 1.]); d = max(1e-3, -q[2]); return s.w / 2 + q[0] / d * s.f, s.h / 2 - q[1] / d * s.f, d


@njit(cache=True, fastmath=True)
def _abtasten(T, x, y):
    h, w = T.shape
    if x < 0 or y < 0 or x >= w - 1 or y >= h - 1: return 0.
    i, j = int(x), int(y); a, b = x - i, y - j; return (T[j, i] * (1 - a) + T[j, i + 1] * a) * (1 - b) + (T[j + 1, i] * (1 - a) + T[j + 1, i + 1] * a) * b


@njit(cache=True, fastmath=True, parallel=False)
def _schatten(S, AO, pos, tief, T0, T1, T2, F, ziel, punkt, k, s0, ox, oy, rx, ry, hoch, boden, reich):
    """Verfolgt jeden Bildpunkt zum Licht und fragt, ob die Figur dazwischen steht."""
    H, W = tief.shape
    for j in range(H):
        for i in range(W):
            if tief[j, i] > 9e4: continue
            px, py, pz = pos[j, i, 0], pos[j, i, 1], pos[j, i, 2]
            ex, ey = (px - F[0]), (py - F[1]); u0 = (ex * rx + ey * ry) / (.30 * k * 2); v0 = (ex * -ry + ey * rx) / (.17 * k * 2); e = u0 * u0 + v0 * v0; dz = abs(pz - boden)
            if e < 6 and dz < .12:
                q = .60 * math.exp(-e * 1.5) * (1 - dz / .12) * max(0., 1 - hoch * 1.6)
                if q > AO[j, i]: AO[j, i] = q
            if punkt: dx, dy, dz2 = ziel[0] - px, ziel[1] - py, ziel[2] - pz; L = math.sqrt(dx * dx + dy * dy + dz2 * dz2) + 1e-6; dx /= L; dy /= L; dz2 /= L
            else: dx, dy, dz2 = ziel[0], ziel[1], ziel[2]; L = 1e9
            nl = math.sqrt(dx * dx + dy * dy) + 1e-6; nx, ny = dx / nl, dy / nl; den = nl; t = ((F[0] - px) * nx + (F[1] - py) * ny) / den
            if t < .004 or t > L or t > reich: continue
            qx, qy, qz = px + t * dx, py + t * dy, pz + t * dz2; ax, ay = -ny, nx
            if ax * rx + ay * ry < 0: ax, ay = -ax, -ay
            u = ((qx - F[0]) * ax + (qy - F[1]) * ay) / k; v = (qz - F[2]) / k; tx, ty = ox + u * s0, oy - v * s0
            if t < .5: a = _abtasten(T0, tx, ty); b = _abtasten(T1, tx, ty); m = t / .5; r = a * (1 - m) + b * m
            else: a = _abtasten(T1, tx, ty); b = _abtasten(T2, tx, ty); m = min(1., (t - .5) / 2.5); r = a * (1 - m) + b * m
            r *= max(0., 1 - max(0., t - reich * .6) / (reich * .4))
            if r > S[j, i]: S[j, i] = r


SIL = 72                                                                   # Aufloesung des Schattenbilds: Punkte je H


class Akteur:
    """Eine Figur oder ein flaches Ding an einem Weltort. fn(g) malt in H-Einheiten um (0,0) = Boden."""
    def __init__(s, fn, x, y, z=0, k=1., hoch=0., farbig=1., licht_fn=None, schatten=1., tol=.22, breit=2.4, oben=4.3, unten=.7): s.__dict__.update(locals()); del s.__dict__['s']


def bild(pl, akteure, W=1920, H=1080, cx=.5, cy=.5, zoom=1., rolle=0., wackel=(0, 0), t=0., nach=None, hell_=1., vorn=None):
    """Ein fertiges Bild. cx, cy = Mitte des Ausschnitts in der Platte (0-1), zoom 1 = ganze Platte."""
    k = W / pl.w * zoom; zx, zy = cx * pl.w + wackel[0] * pl.w, cy * pl.h + wackel[1] * pl.h; hw, hh = W / 2 / k, H / 2 / k; zx, zy = min(max(zx, hw), pl.w - hw), min(max(zy, hh), pl.h - hh); A = np.array([[k, 0, W / 2 - zx * k], [0, k, H / 2 - zy * k]], np.float64)
    if rolle: R = cv2.getRotationMatrix2D((W / 2, H / 2), rolle, 1 + abs(rolle) * .02); A = (np.vstack([R, [0, 0, 1]]) @ np.vstack([A, [0, 0, 1]]))[:2]
    warp = lambda x, w, h, m, fl: cv2.warpAffine(x, m, (w, h), flags=fl, borderMode=cv2.BORDER_REPLICATE)
    a = warp(pl.a, W, H, A, cv2.INTER_LINEAR); b = warp(pl.b, W, H, A, cv2.INTER_LINEAR) if pl.st['kraft'] > .01 else a; tief = warp(pl.tief, W, H, A, cv2.INTER_LINEAR)
    A2 = A * .5; pos2 = warp(pl.pos, W // 2, H // 2, A2, cv2.INTER_NEAREST); t2 = warp(pl.tief, W // 2, H // 2, A2, cv2.INTER_NEAREST); S = np.zeros((H // 2, W // 2), np.float32); AO = np.zeros_like(S); st = pl.st; lampen = pl.m['lampen']; rx, ry = float(pl.rechts[0]), float(pl.rechts[1]); n = math.hypot(rx, ry) or 1; rx, ry = rx / n, ry / n
    Sl = np.zeros_like(S); akteure = sorted(akteure, key=lambda q: -pl.projiziere((q.x, q.y, q.z))[2])
    for q in akteure:                                                       # 1. Schatten aller Figuren
        if q.schatten <= 0: continue
        w0, h0 = int(q.breit * 2 * SIL), int((q.oben + q.unten) * SIL); sf = skia.Surface.MakeRasterN32Premul(w0, h0); g = sf.getCanvas(); g.clear(0); g.translate(q.breit * SIL, q.oben * SIL); g.scale(SIL, SIL); q.fn(g); T = sf.makeImageSnapshot().toarray()[..., 3].astype(np.float32) / 255 * q.schatten
        T0, T1, T2 = cv2.GaussianBlur(T, (0, 0), .9), cv2.GaussianBlur(T, (0, 0), 2.4), cv2.GaussianBlur(T, (0, 0), 7); F = np.array([q.x, q.y, q.z + q.hoch * M * q.k], np.float64); boden = q.z
        if st['kraft'] > .01: _schatten(S, AO, pos2, t2, T0, T1, T2, F, pl.sonne, False, M * q.k, float(SIL), q.breit * SIL, q.oben * SIL, rx, ry, q.hoch * M, boden, 40.)
        for l in lampen[:2]:
            d = math.dist(l['p'][:2], (q.x, q.y))
            if d < 6 and l['p'][2] > q.z + .4: X = np.zeros_like(S); _schatten(X, AO, pos2, t2, T1, T1, T2, F, np.array(l['p']), True, M * q.k, float(SIL), q.breit * SIL, q.oben * SIL, rx, ry, q.hoch * M, boden, 6.); np.maximum(Sl, X * min(.55, .9 * l['watt'] / 60 / (1 + d * d * .35)), out=Sl)
        if st['kraft'] <= .01 and not lampen: _schatten(np.zeros_like(S), AO, pos2, t2, T0, T1, T2, F, np.array([0., -.3, .95]), False, M * q.k, float(SIL), q.breit * SIL, q.oben * SIL, rx, ry, q.hoch * M, boden, 6.)
    if Sl.max() > .01:                                                      # was selbst leuchtet oder dicht an einer Lampe steht, nimmt keinen Lampenschatten an
        for l in lampen: dl = np.sqrt(((pos2 - np.array(l['p'], np.float32)) ** 2).sum(-1)); Sl = Sl * np.clip((dl - .32) / .5, 0, 1)
    up = lambda x: cv2.resize(x, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]; S, AO, Sl = up(S), up(AO), up(Sl)
    o = a * (1 - S) + (b + .06 * (a - b)) * S; o = o * (1 - AO * (1 - np.array([.03, .05, .0], np.float32))) * (1 - Sl * np.array([.95, .9, .72], np.float32))
    for q in akteure:                                                       # 2. Figuren von hinten nach vorn
        X, Y, d = pl.projiziere((q.x, q.y, q.z + q.hoch * M * q.k)); dm = pl.projiziere((q.x, q.y, q.z + .75 * q.k))[2]; s = M * q.k * pl.f / dm * k; X, Y = A[0, 0] * X + A[0, 1] * Y + A[0, 2], A[1, 0] * X + A[1, 1] * Y + A[1, 2]
        x0, x1, y0, y1 = max(0, int(X - q.breit * s)), min(W, int(X + q.breit * s) + 1), max(0, int(Y - q.oben * s)), min(H, int(Y + q.unten * s) + 1)
        if x1 - x0 < 2 or y1 - y0 < 2: continue
        sf = skia.Surface.MakeRasterN32Premul(x1 - x0, y1 - y0); g = sf.getCanvas(); g.clear(0); g.translate(X - x0, Y - y0); rolle and g.rotate(-rolle); g.scale(s, s); q.fn(g); im = sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType).astype(np.float32) / 255; c, al = im[..., :3], im[..., 3:]
        r = float(pl.coc(np.array(d))) * k * .32
        if r > .8: c = cv2.GaussianBlur(c, (0, 0), r); al = cv2.GaussianBlur(al, (0, 0), r)[..., None]
        z = tief[y0:y1, x0:x1]; sicht = np.clip((z - (d - q.tol)) / (q.tol * .35), 0, 1)[..., None]
        tint = _lichtfarbe(pl, q, X, Y, s, x0, y0, x1, y1, d, st, lampen); c = c * (1 - q.farbig + q.farbig * tint)
        rand = st.get('rand', .30 if st['name'] in ('nacht', 'abend', 'mond', 'lampe') else .0)
        if rand and s > 60:                                                 # Lichtkante auf der Lichtseite
            ld = np.sign(pl.licht_x or 1) if st['kraft'] > .01 or not lampen else np.sign(pl.projiziere(lampen[0]['p'])[0] - pl.projiziere((q.x, q.y, q.z))[0]); sh = s * .045; Q = np.float32([[1, 0, -ld * sh], [0, 1, sh * .5]]); e = np.clip(al[..., 0] - cv2.warpAffine(al[..., 0], Q, (al.shape[1], al.shape[0])), 0, 1); e = cv2.GaussianBlur(e, (0, 0), max(.8, s * .012))[..., None] * al; c = c + (al - c) * e * rand * f3(st['sonnenfarbe'] if st['kraft'] > .01 else '#ffc27a')
        o[y0:y1, x0:x1] = o[y0:y1, x0:x1] * (1 - al * sicht) + c * sicht
    if vorn: o = vorn(o, A, t)
    return fertig(o * hell_, st, t, nach)


def _lichtfarbe(pl, q, X, Y, s, x0, y0, x1, y1, d, st, lampen):
    """Weisse Haut nimmt die Farbe des Orts an; Schatten der Kulisse fallen auf die Figur."""
    hf, sf = f3(st['fig']), f3(st['fig_s']); step = 4; ys, xs = np.mgrid[y0:y1:step, x0:x1:step].astype(np.float32); u = (xs - X) / s * M * q.k; v = -(ys - Y) / s * M * q.k + q.z + q.hoch * M * q.k; wx, wy, wz = q.x + u * pl.rechts[0], q.y + u * pl.rechts[1], v; hell = np.ones_like(xs)
    if pl.m.get('sk') and st['kraft'] > .01:
        I = np.array(pl.m['sk']['M']); sc = pl.m['sk']['scale']; N = pl.sk.shape[0]; lx = I[0, 0] * wx + I[0, 1] * wy + I[0, 2] * wz + I[0, 3]; ly = I[1, 0] * wx + I[1, 1] * wy + I[1, 2] * wz + I[1, 3]; e = wx * pl.sonne[0] + wy * pl.sonne[1] + wz * pl.sonne[2]; mx, my = (lx / sc + .5) * N, (.5 - ly / sc) * N; dk = cv2.remap(pl.sk, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=-1e6); hell = 1 - np.clip((dk - e - .28) / .05, 0, 1).astype(np.float32)
        hell = cv2.GaussianBlur(hell, (0, 0), max(.7, s * .018 / step)); hell = hell * st.get('schattenkraft', .85) + 1 - st.get('schattenkraft', .85)
    t = sf + (hf - sf) * hell[..., None]
    for l in lampen:
        r2 = (wx - l['p'][0]) ** 2 + (wy - l['p'][1]) ** 2 + (wz - l['p'][2]) ** 2; w = np.clip(l['watt'] / 60 * .9 / (.55 + r2 * .42), 0, 1)[..., None]
        if st['name'] in ('lampe', 'mond', 'nacht', 'abend'): t = t * (1 - w) + np.maximum(t, (.45 * f3(l['farbe']) + .55)) * w if st['name'] != 'lampe' else (sf * .86) * (1 - w) + (.42 * f3(l['farbe']) + .58) * w if l is lampen[0] else t + (np.maximum(t, .42 * f3(l['farbe']) + .58) - t) * w
    fy = np.clip((ys - (Y - 1.2 * s)) / (1.2 * s), 0, 1)[..., None]; t = t * (1 - .13 * fy)     # zu den Fuessen etwas dunkler
    return cv2.resize(t.astype(np.float32), (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR)


_vig = {}


def fertig(o, st, t=0., nach=None):
    """Gluehen, Kontrast, Saettigung, Vignette."""
    H, W = o.shape[:2]; kl = cv2.resize(o, (W // 6, H // 6), interpolation=cv2.INTER_AREA); L = kl.max(2, keepdims=True); gl = cv2.GaussianBlur(kl * np.clip((L - .80) / .2, 0, 1), (0, 0), W / 6 * .018); o = o + cv2.resize(gl, (W, H)) * st.get('gluehen', .10)
    lu = o @ np.array([.299, .587, .114], np.float32); sa = st.get('satt', 1.08); o = lu[..., None] + (o - lu[..., None]) * sa; kn = st.get('kontrast', 1.06); o = (o - .5) * kn + .5 - (kn - 1) * .12
    k = (W, H, st['vig'])
    if k not in _vig: y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot((x / W - .5) * 1.04, (y / H - .5) * .92) / .69; v = np.clip((r - .42) / .62, 0, 1) ** 1.6 * st['vig'] * 1.25; _vig[k] = 1 - v[..., None] * np.array([1., 1.06, .80], np.float32)
    o = o * _vig[k]
    if nach: o = nach(o)
    return (np.clip(o, 0, 1) * 255 + .5).astype(np.uint8)


class Sprite:
    """Einzeln gerendertes 3D-Ding (Auto, Bus), das als flaches Bild durch die Szene faehrt und echten Schatten wirft."""
    def __init__(s, pfad, pl):
        z = np.load(pfad); m = json.loads(str(z['meta'])); al = z['alpha'].astype(np.float32)[..., None]; c = entwickeln(z['a'], pl.st) * 1.0; X, Y, d = pl.projiziere((m['x'], m['y'], 0)); X, Y = X - m['x0'], Y - m['y0']; k = M * pl.f / d
        q = np.dstack([np.clip(np.minimum(c, al), 0, 1), al]); s.im = skia.Image.fromarray((q * 255 + .5).astype(np.uint8), skia.kRGBA_8888_ColorType) if False else skia.Image.fromarray((q * 255 + .5).astype(np.uint8), colorType=skia.kRGBA_8888_ColorType); s.r = skia.Rect(-X / k, -Y / k, (al.shape[1] - X) / k, (al.shape[0] - Y) / k); s.breit = max(X, al.shape[1] - X) / k + .1; s.oben = Y / k + .1; s.unten = max(.2, (al.shape[0] - Y) / k + .1)
    def mal(s, g): g.drawImageRect(s.im, s.r, skia.SamplingOptions(skia.CubicResampler.Mitchell()))
    def akteur(s, x, y): return Akteur(s.mal, x, y, 0, 1, farbig=0., tol=.9, breit=s.breit, oben=s.oben, unten=s.unten)


def figur_akteur(fig, pose, mim, x, y, z=0, t=0., licht=None, pl=None, hoch=0., k=None, **kw):
    li = licht if licht is not None else (1 if (pl is None or pl.licht_x >= 0) else -1); return Akteur(lambda g: PU.zeichne(g, fig, pose, mim, t, li), x, y, z, k or fig['mass'], hoch, **kw)


def speichern(p, im, q=92): cv2.imwrite(p, im[..., ::-1], [1, q])

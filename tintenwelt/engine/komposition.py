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


def _fbm(r, w, h, k=(4, 9, 20), a=(1, .5, .25)): return sum(q * cv2.resize(r.normal(0, 1, (max(2, int(n * h / w) + 2), n + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) for n, q in zip(k, a))


def _wolke(im, cx, cy, b, h, r, dunkel_, koerper, licht_, seite=-1, a=1., weich=1.):
    """Haufenwolke als Relief: Ballen + Rauschen ergeben eine Hoehe, die Sonne beleuchtet die Woelbung. Unterseite flach und dunkler."""
    cx, cy, b, h = float(cx), float(cy), float(b), float(h); W, H = im.shape[1], im.shape[0]; x0, x1, y0, y1 = int(cx - b * .62), int(cx + b * .62), int(cy - h * 1.45), int(cy + h * .45); w, k = x1 - x0, y1 - y0
    if w < 8 or k < 8 or x1 <= 0 or x0 >= W or y1 <= 0 or y0 >= H: return
    m = max(1., w / 520); ww, kk = int(w / m), int(k / m); Y, X = np.mgrid[0:kk, 0:ww].astype(np.float32) * m; X += x0 - cx; Y += y0 - cy; q = h * .060; X = X + q * _fbm(r, ww, kk, (7, 15, 34), (1, .55, .32)); Y = Y + q * _fbm(r, ww, kk, (7, 15, 34), (1, .55, .32)); Z = np.zeros((kk, ww), np.float32); n = max(5, int(b / h * 2.6))
    for i in range(n * 3):
        u = (i % n + .5) / n * 2 - 1 + r.uniform(-.12, .12); ho = max(0., 1 - u * u) ** .7; lage = i // n; rr = h * (.46, .36, .22)[lage] * r.uniform(.8, 1.15) * (.55 + .5 * ho); by = -h * ho * (.12, .48, .86)[lage] * r.uniform(.8, 1.1); d2 = (X - u * b * .43) ** 2 + ((Y - by) * 1.12) ** 2; Z = np.maximum(Z, np.sqrt(np.maximum(rr * rr - d2, 0)) + (rr * .15 if lage else 0) * (d2 < rr * rr))
    Z = Z.astype(np.float32); al = np.clip(cv2.GaussianBlur(Z, (0, 0), float(max(.7, h * .010 * weich ** 2 / m))) / (h * .10 * weich ** 1.5), 0, 1); al = al * al * (3 - 2 * al) * np.clip((h * .20 - Y) / (h * .26), 0, 1); S = cv2.GaussianBlur(Z, (0, 0), float(max(.8, h * .020 * weich ** 1.6 / m))); S = S + np.float32(h * .020 / weich ** 2) * _fbm(r, ww, kk, (22, 48), (1, .6)); S = S.astype(np.float32); gx, gy = cv2.Sobel(S, 5, 1, 0, scale=.125 / m), cv2.Sobel(S, 5, 0, 1, scale=.125 / m); nn = np.sqrt(gx * gx + gy * gy + .55); v = (-gx * -seite * -.55 - gy * -.62 + .74 * .52) / nn; v = np.clip(.5 + .62 * (v - .35) - .30 * np.clip(Y / h + .28, 0, 1) + .16 * np.clip(-Y / h, 0, 1), 0, 1); v = cv2.GaussianBlur(v.astype(np.float32), (0, 0), float(max(.6, h * .010 * weich / m)))[..., None]
    f = np.where(v < .5, f3(dunkel_) + (f3(koerper) - f3(dunkel_)) * v * 2, f3(koerper) + (f3(licht_) - f3(koerper)) * (v * 2 - 1)); f, al = cv2.resize(f, (w, k), interpolation=cv2.INTER_LINEAR), cv2.resize(al, (w, k), interpolation=cv2.INTER_LINEAR)[..., None] * a; X0, X1, Y0, Y1 = max(0, x0), min(W, x1), max(0, y0), min(H, y1); t = (slice(Y0 - y0, Y1 - y0), slice(X0 - x0, X1 - x0)); z = im[Y0:Y1, X0:X1]; im[Y0:Y1, X0:X1] = z * (1 - al[t]) + f[t] * al[t]


def himmel_malen(w, h, st, seed=3, horizont=.62):
    """Himmel mit Verlauf, Dunstband, Schleierwolken und plastischen Haufenwolken; Sturm: geschlossene Decke in Lagen; Nacht: Sterne, Mond, Wolkenbaenke."""
    import random
    R = random.Random(seed); sf = skia.Surface.MakeRasterN32Premul(w, h); g = sf.getCanvas(); o, u = st['oben'], st['unten']; H = h * horizont; g.drawPaint(P('#fff', shader=verlauf((0, 0), (0, H), [(0, dunkel(o, .06), 1), (.30, o, 1), (.62, mix(o, u, .50), 1), (.88, u, 1), (1, hell(u, .30), 1)])))
    nacht = st.get('sterne') or st['name'] in ('nacht', 'mond', 'lampe'); wf = st.get('wolkenfarbe') or (mix(u, '#8f9af0', .25) if nacht else '#ffffff' if st['name'] != 'abend' else '#fff0dc')
    if st.get('sterne'):
        for i in range(9): x = w * (i / 8); g.drawPath(kreis(x, h * (.42 - .30 * i / 8), w * .10, h * .055), P('#8f8ae0', .07, blur=h * .05))                       # Milchstrasse
        for i in range(340): x, y = R.random() * w, R.random() ** 1.3 * H; q = R.random(); g.drawPath(kreis(x, y, (.45 + 1.5 * q ** 6) * w / 1920), P(R.choice(('#ffffff', '#ffffff', '#cfd8ff', '#ffe9c4')), .25 + .7 * q)); q > .97 and [g.drawPath(poly([(x - a, y - b), (x + a, y + b)], False), P('#ffffff', .5, 1. * w / 1920)) for a, b in ((7 * w / 1920, 0), (0, 7 * w / 1920))]
        mx, my, r = w * .76, h * .15, h * .046; [g.drawPath(kreis(mx, my, r * q), P('#cfd4ff', .13, blur=r * q * .35)) for q in (1.5, 2.6, 4.2)]; g.drawPath(kreis(mx, my, r), P('#eef0ff')); [g.drawPath(kreis(mx + a * r, my + b * r, c * r), P('#c9cdf0', .75)) for a, b, c in ((-.35, -.2, .24), (.3, .25, .3), (.15, -.45, .15), (-.25, .45, .17), (.55, -.15, .1))]
    im = sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3].astype(np.float32) / 255; r = np.random.default_rng(seed); decke = nacht and not st.get('sterne') or st['name'] == 'regen'; yy = np.arange(h, dtype=np.float32)[:, None, None]; dun = lambda x, k: x + (f3(hell(u, .3)) - x) * np.clip((yy - H * .72) / (H * .28), 0, 1) * k * (yy < H * 1.02)
    if decke:                                                               # Sturm: Baenke von hinten nach vorn ueber den ganzen Himmel
        for k in range(4):
            y, s = H * (.96 - .25 * k), h * (.10 + .06 * k)
            for i in range(5): _wolke(im, w * (i / 4 + r.uniform(-.1, .1)), y + r.uniform(-.03, .03) * h, w * r.uniform(.36, .56), s * r.uniform(.9, 1.3), r, dunkel(mix(o, wf, .16), .10), mix(o, wf, .72), hell(wf, .34 - .05 * k), 1, .84, 1.7)
        im = dun(im, .25); X = np.arange(w, dtype=np.float32)[None, :, None] / w; z = _fbm(r, w, h, (5, 11, 26), (1, .7, .4))[..., None]; z = (z - z.mean()) / z.std()
        for cx, cy, b, k, c in ((.24, .34, .20, .55, '#9aa4ff'), (.82, .18, .15, .38, '#c9b4ff')): q = np.exp(-((X - cx) / b) ** 2 - ((yy / H - cy) / (b * 1.25)) ** 2) * np.clip(.62 + .42 * z, 0, 1.4) * k; im = im + (f3(c) - im) * np.clip(q, 0, .8)      # Wetterleuchten hinter den Wolken
        sch = cv2.resize(r.normal(0, 1, (3, 150)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); M_ = np.float32([[1, .34, -.34 * H], [0, 1, 0]]); sch = cv2.warpAffine(sch, M_, (w, h), borderMode=cv2.BORDER_REFLECT)[..., None]; vor = np.clip((yy / H - .70) / .10, 0, 1) * np.clip((1.0 - yy / H) / .02, 0, 1); fl = np.exp(-((X - .16) / .11) ** 2) + .9 * np.exp(-((X - .66) / .09) ** 2) + .7 * np.exp(-((X - .93) / .06) ** 2); im = im + (f3(dunkel(o, .05)) - im) * np.clip(vor * fl * (.55 + .22 * sch), 0, .85)      # Regenschleier unter der Decke
    else:
        sch = dict(tag='#9fb9e6', zimmer='#afc8e8', abend='#b57aa8', wasser='#9fdce8').get(st['name'], mix(o, wf, .45)); kp = mix(wf, sch, .30 if not nacht else .45); schl = _fbm(r, w, h, (3, 7), (1, .6)); c = np.clip(cv2.resize(r.normal(0, 1, (46, 7)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * .5 + schl * .5 - .25, 0, 1)[..., None] * np.clip(1 - np.abs(yy / H - .36) / .34, 0, 1) * (.42 if not nacht else .16); im = im * (1 - c) + f3(wf) * c
        for i in range(9): _wolke(im, w * (i / 8 + r.uniform(-.05, .05)), H * r.uniform(.93, .99), w * r.uniform(.14, .26), h * r.uniform(.035, .062), r, mix(sch, u, .45), mix(kp, u, .30), mix(wf, u, .10), -1, .80)
        n = st.get('wolken', 6); im = dun(im, .45)
        for i in range(n): f = (i + .5) / n; _wolke(im, w * ((f * 2.3 + r.uniform(-.07, .07)) % 1.10 - .05), H * (.72 - .52 * f + r.uniform(-.04, .04)), w * r.uniform(.17, .27) * (.60 + .75 * f), h * r.uniform(.070, .100) * (.70 + .95 * f), r, sch, kp, wf, -1, .97)
    return np.clip(im * (1 + .012 * _fbm(r, w, h, (9, 30), (1, .6))[..., None]), 0, 1).astype(np.float32)


def _fleckfrei(o, n=3):
    """Einzelne dunkle Bildpunkte an Kanten weg."""
    md = cv2.medianBlur(o, n); L = o.max(2); w = (L < .62 * md.max(2)) & (md.max(2) > .30); w &= cv2.boxFilter(w.astype(np.float32), -1, (7, 7), normalize=False) < 9; o[w] = md[w]; return o


def _fernrand(x, al, tief):
    """Randpunkte weit entfernter Dinge (Horizont, Berge) bekommen die Farbe ihrer vollen Nachbarn: keine dunklen Punktreihen am Himmel."""
    x = x.astype(np.float32); a = al[..., 0]; fern = cv2.erode(np.where(a > .985, np.minimum(tief, 1e5), 1e5).astype(np.float32), np.ones((5, 5), np.uint8)) > 38; w = (a > .985).astype(np.float32); n = cv2.boxFilter(w, -1, (7, 7), normalize=False); m = cv2.boxFilter(x * w[..., None], -1, (7, 7), normalize=False) / np.maximum(n, 1)[..., None]; rand = cv2.dilate(((a > .002) & (a < .985)).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; b = rand & fern & (n > 2) & ((a < .985) | (x.max(2) < .85 * m.max(2))); x[b] = m[b]; return x


@njit(cache=True, fastmath=True)
def _umlegen(tief, f, rx, ho, vo):
    """Fuer jeden Zielpunkt der Quellpunkt (U, V) nach einer Kamerafahrt."""
    H, W = tief.shape; Z = np.full((H, W), 1e9, np.float32); U = np.zeros((H, W), np.float32); V = np.zeros((H, W), np.float32); cx, cy = W / 2, H / 2
    for j in range(H):
        for i in range(W):
            d = tief[j, i]; z = d - vo
            if z < .15: continue
            k = d / z; x = cx + (i - cx) * k - rx * f / z; y = cy + (j - cy) * k + ho * f / z; x0, y0 = int(math.floor(x)), int(math.floor(y))
            for b in (y0, y0 + 1):
                if b < 0 or b >= H: continue
                for a in (x0, x0 + 1):
                    if a < 0 or a >= W: continue
                    e = abs(a - x) + abs(b - y); q = z * (1 + .004 * e)         # bei gleicher Flaeche gewinnt der naehere Punkt
                    if q < Z[b, a]: Z[b, a] = q; U[b, a] = i + (a - x) / k; V[b, a] = j + (b - y) / k
    return U, V, Z


class Platte:
    def __init__(s, pfad, fokus=None, unschaerfe=0., himmel=None):
        z = np.load(pfad); s.m = json.loads(str(z['meta'])); st = s.st = s.m['stimmung']; s.w, s.h = s.m['w'], s.m['h']; s.Mk = np.array(s.m['Mk'], np.float64); s.f = s.w / 2 / math.tan(math.radians(s.m['kam']['fov']) / 2)
        s.pos = z['pos']; al = z['alpha'].astype(np.float32)[..., None]; tief = -(s.pos @ s.Mk[2, :3].astype(np.float32) + np.float32(s.Mk[2, 3])); tief[al[..., 0] < .5] = 1e5; s.tief = tief.astype(np.float32); s.pos[al[..., 0] < .97] = 1e4; s.sk = z['sk']                # Randpunkte zum Himmel haben gemittelte Orte: keinen Schatten annehmen
        s.kam = np.linalg.inv(s.Mk); s.rechts = s.kam[:3, 0]; s.hoch = s.kam[:3, 1]; s.kpos = s.kam[:3, 3]; hor = s.h / 2 + s.f * math.tan(math.asin(np.clip(-s.kam[2, 2], -1, 1)))      # Blick nach oben schiebt den Horizont nach unten
        hm = himmel if himmel is not None else himmel_malen(s.w, s.h, st, horizont=float(np.clip(hor / s.h, .25, 1.4)))
        def fertig(x):
            x = entwickeln(x, st)
            if st.get('dunst'): c, k = st['dunst']; q = 1 - np.exp(-np.maximum(s.tief - 7, 0) * k); q = np.clip(q, 0, .8)[..., None]; x = x * (1 - q) + f3(c) * q
            x = _fernrand(x, al, s.tief); o = (x * al + hm * (1 - al)).astype(np.float32)                 # Combined ist vormultipliziert, Rand passt
            return _fleckfrei(o)
        s.a, s.b = fertig(z['a']), fertig(z['b']); s.fokus, s.staerke = fokus, unschaerfe
        s.a0, s.b0 = s.a, s.b                                               # scharf, fuer Fahrten
        if unschaerfe > 0 and fokus: s.a, s.b = s._tiefe(s.a), s._tiefe(s.b)
        d = s.m['zur_sonne']; s.sonne = np.array(d, np.float64); s.licht_x = float(np.dot(s.sonne, s.rechts))

    def coc(s, d): return s.staerke * s.w / 1920 * 26 * np.abs(1 - s.fokus / np.maximum(d, .2)) if s.fokus else 0 * d

    def _tiefe(s, x):
        c = np.minimum(s.coc(s.tief), 30 * s.w / 1920); c = cv2.GaussianBlur(np.maximum(c, cv2.erode(c, np.ones((3, 3)))).astype(np.float32), (0, 0), 2); stufen = [0, 1.6, 3.6, 8, 17]; bl = [x] + [cv2.GaussianBlur(x, (0, 0), q * s.w / 1920) for q in stufen[1:]]; e = np.array([0, 2., 5., 12., 28.]) * s.w / 1920; o = x.copy()
        for i in range(4): u = np.clip((c - e[i]) / (e[i + 1] - e[i]), 0, 1)[..., None]; o = np.where(c[..., None] > e[i], bl[i] * (1 - u) + bl[i + 1] * u, o)
        return o.astype(np.float32)

    def _verlegt(s, v):
        """Farben, Orte und Tiefe dieser Platte, gesehen aus einer um v = (rechts, hoch, vor) Meter verschobenen Kamera. g = Vertrauen: 1 sicher, .001 weicher Rand, 0 leer."""
        rx, ho, vo = (float(q) for q in v); h, w = s.h, s.w
        if not hasattr(s, '_nah'): s._nah = np.minimum(s.tief, 1e5).astype(np.float32); q = np.ones((3, 3), np.uint8); s._saum = ((cv2.erode(s._nah, np.ones((5, 5), np.uint8)) < .72 * s._nah) | (cv2.dilate(s._nah, q) > 1.12 * cv2.erode(s._nah, q))).astype(np.float32)      # Kanten: gemittelte Tiefe und Mischfarbe, nur nehmen, wenn die andere Platte dort auch unsicher ist
        U, V, Z = _umlegen(s._nah, float(s.f), rx, ho, vo); leer = (Z >= 1e9) | (U < 0) | (U > w - 1) | (V < 0) | (V > h - 1); neu = lambda x, i: cv2.remap(x, U, V, i, borderMode=cv2.BORDER_REPLICATE)
        t = neu(s.tief, cv2.INTER_NEAREST); t = np.where(t < 9e4, np.maximum(.05, t - vo), t); g = np.where(neu(s._saum, cv2.INTER_NEAREST) > .5, .001, 1.).astype(np.float32); g[leer] = 0; t[leer] = 1e6; return neu(s.a0, cv2.INTER_CUBIC), neu(s.b0, cv2.INTER_LINEAR), neu(s.pos, cv2.INTER_NEAREST), t.astype(np.float32), g

    def fahren(s, ende, v0, v1, e):
        """Kamerafahrt zwischen zwei echten Platten (s = Anfang, ende = Ende): beide werden an den Ort e (0-1) verlegt; was die eine nicht sieht, sieht die andere."""
        import copy
        v = [a + (b - a) * e for a, b in zip(v0, v1)]; da, db = [q - r for q, r in zip(v, v0)], [q - r for q, r in zip(v, v1)]; A, B = s._verlegt(da), ende._verlegt(db); n = copy.copy(s); ta, tb = A[3], B[3]; ka, kb = A[4], B[4]; ga, gb = (ka > 0) * (1 - e + 1e-6), (kb > 0) * (e + 1e-6); sa, sb = ka > 50 * kb, kb > 50 * ka; gl = ~sa & ~sb; ga = np.where(sb | (gl & (ta > tb * 1.06 + .05)), 0, ga); gb = np.where(sa | (gl & (tb > ta * 1.06 + .05)), 0, gb); g = ga + gb; einig = np.abs(ta - tb) < .06 * np.minimum(ta, tb) + .05; geist = (ka < .5) & (kb < .5) & ~((ka > 0) & (kb > 0) & einig) & (min(e, 1 - e) > .06); leer = (g <= 0) | geist; m = (gb / np.where(leer, 1, g))[..., None].astype(np.float32)
        n.a, n.b = A[0] + (B[0] - A[0]) * m, A[1] + (B[1] - A[1]) * m; q = m[..., 0] > .5; n.tief = np.where(q, tb, ta); n.pos = np.where(q[..., None], B[2], A[2])
        if leer.any():                                                      # winzige Reste, die keine der beiden sieht
            sicher = ~leer & (np.maximum(ka, kb) > .5); tt = np.where(sicher, np.minimum(n.tief, 1e5), 0).astype(np.float32); f = (sicher & (tt > .7 * cv2.dilate(tt, np.ones((61, 61), np.uint8)))).astype(np.float32)      # nur sicherer, ferner Hintergrund darf fuellen
            G = [cv2.GaussianBlur(f, (0, 0), q) for q in (3., 14.)]; w = np.clip(G[0] * 12, 0, 1)[..., None]; n.tief[leer] = 1e5; n.pos[leer] = 1e4
            for x in (n.a, n.b): y = [cv2.GaussianBlur(x * f[..., None], (0, 0), q) / (g_[..., None] + 1e-6) for q, g_ in zip((3., 14.), G)]; x[leer] = (y[0] * w + y[1] * (1 - w))[leer]
        rx, ho, vo = da; n.Mk = s.Mk.copy(); n.Mk[:3, 3] -= np.array([rx, ho, -vo]); n.kpos = np.linalg.inv(n.Mk)[:3, 3]
        if s.staerke > 0 and s.fokus: n.fokus = max(.3, s.fokus - vo); n.a = n._tiefe(n.a); n.b = n._tiefe(n.b) if n.st['kraft'] > .01 else n.a      # Schaerfe erst nach der Fahrt, sonst zieht der weiche Rand Schlieren
        return n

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

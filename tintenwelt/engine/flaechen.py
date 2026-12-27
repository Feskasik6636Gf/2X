"""Echte Unterlagen fuer 2D-Einblendungen: Holztisch, Tischdecke, Stein, Kork, Marmor, Leinen, Seekarte. Nie eine einfarbige Flaeche.
bild_von(art) gibt ein skia-Bild 2112x1188 (etwas groesser als der Film, damit es langsam wandern kann). Alles rechnet mit festem Zufall."""
import math, functools, numpy as np, cv2, skia
from zeichnen import rgb
B, H = 2112, 1188


def rauschen(r, w, h, k=(4, 9, 20, 45), a=(1, .5, .28, .16)):
    """Weiches Mehrfach-Rauschen, Mittel 0, Streuung 1."""
    z = sum(q * cv2.resize(r.normal(0, 1, (max(2, int(n * h / w) + 2), n + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) for n, q in zip(k, a)); return (z - z.mean()) / (z.std() + 1e-6)


def f(c): return np.array(rgb(c), np.float32) / 255
def mische(a, b, w): return a + (b - a) * np.clip(w, 0, 1)[..., None]
def relief(z, kraft=.5, dx=-1., dy=-1.): gx = cv2.Sobel(z.astype(np.float32), cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(z.astype(np.float32), cv2.CV_32F, 0, 1, ksize=3); return np.clip(1 - kraft * (gx * dx + gy * dy) * -.25, .45, 1.5)[..., None]
def als_bild(im): a = np.empty(im.shape[:2] + (4,), np.uint8); a[..., :3] = np.clip(im * 255 + .5, 0, 255); a[..., 3] = 255; return skia.Image.fromarray(a.copy(), colorType=skia.kRGBA_8888_ColorType)


def holz(c, c2, r, bretter=6, lack=None):
    """Tischplatte: Bretter mit eigenem Ton, Maserung, Astloecher, Fugen, Kratzer. lack = Farbe mit abgestossenen Stellen."""
    im = np.zeros((H, B, 3), np.float32); hoehe = np.zeros((H, B), np.float32); y = 0; h0 = H / bretter
    for i in range(bretter):
        e = H if i == bretter - 1 else int(y + h0 * r.uniform(.86, 1.14)); h = e - y; Y, X = np.mgrid[0:h, 0:B].astype(np.float32); v = Y / h0 * 5.5 + .55 * cv2.resize(r.normal(0, 1, (4, 9)).astype(np.float32), (B, h), interpolation=cv2.INTER_CUBIC) + r.uniform(0, 9)
        for _ in range(r.integers(1, 3)): ax, ay = r.uniform(0, B), r.uniform(.25, .75) * h; d = np.hypot((X - ax) * .36, Y - ay); v += 2.6 * np.exp(-(d / (h * .24)) ** 2)
        ring = .5 + .5 * np.sin(v * 6.283); faser = cv2.resize(r.normal(0, 1, (h, 90)).astype(np.float32), (B, h), interpolation=cv2.INTER_LINEAR); ton = mische(np.broadcast_to(f(c), (h, B, 3)), f(c2), .20 + .50 * ring ** 2 + .13 * faser + r.uniform(-.16, .20))
        if lack: ab = rauschen(r, B, h, (6, 16, 40, 110)); ton = mische(ton, f(lack) * (1 + .05 * faser[..., None] + r.uniform(-.09, .07)), (1.25 - ab) * 3.); hoehe[y:e] += np.clip((1.25 - ab) * 3, 0, 1) * 1.6
        im[y:e] = ton; hoehe[y:e] += .5 * faser + .5 * ring; im[max(y - 2, 0):y + 4] *= .34; im[y + 4:y + 9] *= 1.12; y = e
    for _ in range(26): x, q, l = r.uniform(0, B), r.uniform(0, H), r.uniform(30, 190); s = np.zeros((H, B), np.uint8); cv2.line(s, (int(x), int(q)), (int(x + l), int(q + r.uniform(-24, 24))), 255, 1, cv2.LINE_AA); im = mische(im, f('#fff0d8'), s.astype(np.float32) / 255 * .28)
    return im * relief(hoehe, .16)


def stein(c, c2, fuge, r, b=300, h=196):
    """Bruchsteinwand: jeder Stein eigener Ton, Kantenlicht, Risse, Moos in den Fugen."""
    im = np.broadcast_to(f(fuge), (H, B, 3)).copy(); im *= 1 + .10 * rauschen(r, B, H, (60, 140, 300), (1, .7, .5))[..., None]; hoehe = np.zeros((H, B), np.float32)
    for j in range(int(H / h) + 1):
        x = -r.uniform(.1, .7) * b
        while x < B:
            w = b * r.uniform(.66, 1.30); m = np.zeros((H, B), np.float32); g = r.uniform(5, 9); n = 40; q = [(x + w / 2 + (w / 2 - g) * np.sign(math.cos(a)) * abs(math.cos(a)) ** .32 + r.normal(0, 2.2), j * h + h / 2 + (h / 2 - g) * np.sign(math.sin(a)) * abs(math.sin(a)) ** .32 + r.normal(0, 2.2)) for a in np.linspace(0, 6.283, n, False)]; cv2.fillPoly(m, [np.array(q, np.float32).round().astype(np.int32)], 1., cv2.LINE_AA)
            x0, x1, y0, y1 = max(0, int(x)), min(B, int(x + w) + 1), j * h, min(H, (j + 1) * h)
            if x1 > x0 and y1 > y0: k = m[y0:y1, x0:x1]; t = mische(np.broadcast_to(f(c), k.shape + (3,)), f(c2), np.full(k.shape, r.uniform(0, 1), np.float32)) * r.uniform(.88, 1.10); t = t * (1 + .075 * rauschen(r, x1 - x0, y1 - y0, (4, 12, 40, 110, 260), (1, .5, .4, .35, .3))[..., None]); im[y0:y1, x0:x1] = mische(im[y0:y1, x0:x1], t, k)
            hoehe += m; x += w
    hoehe = cv2.GaussianBlur(hoehe, (0, 0), 5) * 9 + .55 * rauschen(r, B, H, (30, 80, 200), (1, .7, .5)); moos = rauschen(r, B, H, (5, 14, 60, 200), (1, .6, .5, .5)); im = mische(im, f('#7f9058'), (moos - 1.15) * 1.6 * (1.15 - np.clip(hoehe / 9, 0, 1))); s = np.zeros((H, B), np.uint8)
    for _ in range(9):
        x, y, a = r.uniform(0, B), r.uniform(0, H), r.uniform(0, 6.28)
        for _ in range(int(r.uniform(8, 20))): a += r.normal(0, .5); x2, y2 = x + 13 * math.cos(a), y + 13 * math.sin(a); cv2.line(s, (int(x), int(y)), (int(x2), int(y2)), 255, 2, cv2.LINE_AA); x, y = x2, y2
    return mische(im * relief(hoehe, .30), f('#4a3f48'), s.astype(np.float32) / 255 * .55)


def decke(c, r, k=132):
    """Karierte Tischdecke: Faeden, zwei Streifenlagen, weiche Falten, Kruemel."""
    Y, X = np.mgrid[0:H, 0:B].astype(np.float32); fl = 3.2 * rauschen(r, B, H, (3, 6, 11), (1, .5, .3)); X2, Y2 = X + 3.5 * fl, Y + 3.0 * fl[::-1]; a, b = (np.mod(X2, 2 * k) < k).astype(np.float32), (np.mod(Y2, 2 * k) < k).astype(np.float32); im = mische(np.broadcast_to(f('#fbf3e6'), (H, B, 3)), f(c), .47 * a + .47 * b); faden = .5 + .25 * np.sin(X2 * 1.35) + .25 * np.sin(Y2 * 1.35); return im * (.93 + .12 * faden[..., None]) * relief(fl * 5, .30) * (1 + .03 * rauschen(r, B, H, (90, 240), (1, 1))[..., None])


def kork(r): z = rauschen(r, B, H, (60, 150, 330), (1, .9, .6)); im = mische(np.broadcast_to(f('#d3a56c'), (H, B, 3)), f('#9a6a38'), .35 + .30 * z); im = mische(im, f('#5f3d22'), (rauschen(r, B, H, (110, 260), (1, .8)) - 1.7) * 2); return im * relief(z, .18) * (1 + .06 * rauschen(r, B, H, (3, 7), (1, .5))[..., None])
def marmor(c, c2, r): z = rauschen(r, B, H, (3, 6, 13, 38), (1, .5, .2, .06)); a = np.exp(-(np.abs(z) * 7) ** 1.1); b = np.exp(-(np.abs(rauschen(r, B, H, (4, 9, 24), (1, .4, .12))) * 11) ** 1.1); return mische(np.broadcast_to(f(c), (H, B, 3)) * (1 + .055 * z[..., None] + .03 * rauschen(r, B, H, (60, 200), (1, 1))[..., None]), f(c2), .62 * a + .35 * b)
def leinen(c, r): Y, X = np.mgrid[0:H, 0:B].astype(np.float32); z = rauschen(r, B, H, (3, 6, 12), (1, .5, .3)); w = np.sin((X + 2 * z) * 1.5) * .5 + np.sin((Y + 2 * z) * 1.5) * .5; return np.broadcast_to(f(c), (H, B, 3)) * (1 + .055 * w + .045 * cv2.resize(r.normal(0, 1, (H, 60)).astype(np.float32), (B, H)) + .045 * cv2.resize(r.normal(0, 1, (40, B)).astype(np.float32), (B, H)))[..., None] * relief(z * 9, .30)
def nacht(r):
    Y, X = np.mgrid[0:H, 0:B].astype(np.float32); im = mische(np.broadcast_to(f('#12123c'), (H, B, 3)), f('#4a4a9a'), (Y / H) ** 1.4); z = rauschen(r, B, H); im = mische(im, f('#6a5fb0'), (z - .4) * .28); s = np.zeros((H, B), np.float32)
    for _ in range(420): cv2.circle(s, (int(r.uniform(0, B)), int(r.uniform(0, H))), int(r.choice([1, 1, 1, 2, 3])), float(r.uniform(.3, 1)), -1, cv2.LINE_AA)
    return mische(im, f('#fff4d8'), s)


def sand(r):
    """Strandsand von oben: Koerner, Windrippeln, Muschelsplitter."""
    Y, X = np.mgrid[0:H, 0:B].astype(np.float32); z = rauschen(r, B, H, (3, 7, 16), (1, .6, .4)); w = np.sin((Y + 34 * z + X * .10) / 21.) * np.clip(.55 + .45 * rauschen(r, B, H, (4, 8), (1, .6)), 0, 1); korn = cv2.resize(r.normal(0, 1, (H, B)).astype(np.float32), (B, H)); korn = .6 * korn + 1.1 * cv2.GaussianBlur(korn, (0, 0), 1.3); im = mische(np.broadcast_to(f('#efcd90'), (H, B, 3)), f('#d9a867'), np.clip(.30 + .30 * z, 0, 1)) * relief(w * 3.2 + .9 * korn, .20)
    for _ in range(260): c = f(['#fff2dc', '#c98f6a', '#a87a50', '#f2b8a0'][int(r.integers(0, 4))]); x, y, k = int(r.uniform(0, B)), int(r.uniform(0, H)), int(r.integers(2, 6)); im = np.ascontiguousarray(im); cv2.ellipse(im, (x + 2, y + 3), (k + 1, max(1, k * 2 // 3)), float(r.uniform(0, 180)), 0, 360, tuple(float(q) for q in f('#a8783f')), -1, cv2.LINE_AA); cv2.ellipse(im, (x, y), (k, max(1, k * 2 // 3)), float(r.uniform(0, 180)), 0, 360, tuple(float(q) for q in c), -1, cv2.LINE_AA)
    return im


# Name im Film -> Unterlage. Alte Farbnamen bleiben gueltig.
ARTEN = {
    'orange': lambda r: holz('#e2a25e', '#a8632e', r), 'gelb': lambda r: holz('#efc583', '#c08a45', r), 'blau': lambda r: holz('#d9b98c', '#a57f55', r, 6, '#6fa9cf'), 'tuerkis': lambda r: holz('#d9b98c', '#a57f55', r, 6, '#5fb5b2'), 'gruen': lambda r: holz('#d9b98c', '#a57f55', r, 6, '#8cbf86'),
    'violett': lambda r: holz('#7a5648', '#452c38', r, 5), 'dunkel': lambda r: holz('#7a5648', '#452c38', r, 5), 'grau': lambda r: marmor('#c9c5d2', '#8d88a0', r), 'rot': lambda r: decke('#d8432f', r), 'karo_blau': lambda r: decke('#3f77b8', r), 'nacht': nacht,
    'sand': sand, 'stein': lambda r: stein('#bfb09a', '#94846f', '#6f6258', r), 'ziegel': lambda r: stein('#cf7a58', '#a8523c', '#d6c3ac', r, 230, 100), 'kork': kork, 'leinen': lambda r: leinen('#e6d8ba', r), 'marmor': lambda r: marmor('#f1ede6', '#b0a79e', r)}


@functools.lru_cache(None)
def feld(art, seed=1):
    """Fertige Unterlage mit Licht von oben links und dunklem Rand unten rechts (float RGB)."""
    r = np.random.default_rng(seed * 101 + sum(map(ord, art))); im = ARTEN[art](r).astype(np.float32); Y, X = np.mgrid[0:H, 0:B].astype(np.float32); X, Y = X / B, Y / H; l = 1.13 - .50 * np.clip((X * .55 + Y * .75) - .25, 0, 1) ** 1.3; fe = np.zeros((H, B), np.float32)
    for q in range(2): x = .06 + .34 * q; cv2.fillPoly(fe, [np.array([(x * B, 0), ((x + .27) * B, 0), ((x + .57) * B, H), ((x + .30) * B, H)], np.int32)], 1.)       # Fensterlicht faellt schraeg ueber den Tisch
    fe = cv2.GaussianBlur(fe, (0, 0), 26); return np.clip(im * (l * (.90 + .20 * fe) if art != 'nacht' else np.ones_like(fe))[..., None] * np.array([1.02, 1., .97], np.float32), 0, 1)


@functools.lru_cache(None)
def bild_von(art, seed=1): return als_bild(feld(art, seed))


@functools.lru_cache(None)
def faser(art='papier'):
    """Papier-, Teig- oder Filzstruktur als halb durchsichtiges Bild (dunkel und hell getrennt im Alpha)."""
    r = np.random.default_rng(7); w, h = 1400, 1000; z = {'papier': lambda: .7 * rauschen(r, w, h, (160, 420), (1, 1)) + .8 * rauschen(r, w, h, (3, 7, 15), (1, .6, .4)), 'teig': lambda: rauschen(r, w, h, (9, 22, 50, 120), (1, .9, .6, .4)) * 1.5, 'stoff': lambda: np.tile(np.sin(np.arange(w) * 1.6), (h, 1)).astype(np.float32) + np.tile(np.sin(np.arange(h) * 1.6)[:, None], (1, w)).astype(np.float32)}[art](); a = np.zeros((h, w, 4), np.uint8); st = {'papier': 10, 'teig': 34, 'stoff': 22}[art]; al = np.clip(np.abs(z) * st, 0, 110); d = np.array([120, 84, 60], np.float32); a[..., :3] = np.where(z[..., None] < 0, d, 255.) * (al[..., None] / 255); a[..., 3] = al; return skia.Image.fromarray(a.copy(), colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType) if hasattr(skia, 'kPremul_AlphaType') else skia.Image.fromarray(a.copy(), colorType=skia.kRGBA_8888_ColorType)


def struktur(g, p, art='papier', a=1.):
    """Legt die Struktur in die Form p (Pixelmass)."""
    b = p.getBounds(); g.save(); g.clipPath(p, skia.ClipOp.kIntersect, True); q = skia.Paint(AntiAlias=True, Alphaf=a); im = faser(art); s = max(1., b.width() / im.width(), b.height() / im.height()); g.drawImageRect(im, skia.Rect.MakeXYWH(b.left(), b.top(), im.width() * s, im.height() * s), skia.SamplingOptions(skia.FilterMode.kLinear), q); g.restore()

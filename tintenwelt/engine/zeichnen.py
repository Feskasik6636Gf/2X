"""Grundwerkzeug zum Zeichnen mit Tinte (skia). Einheit ist H = Kopfdurchmesser, y zeigt nach unten, Boden = 0."""
import math, os, skia

TINTE = '#2a0a6e'
LINIE = .022                       # Konturbreite in H (gemessen 1.7-2 % H)
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'fonts')
_tf = {}


def schrift(name='fett', size=.1):
    f = {'fett': 'OpenSans-ExtraBold.ttf', 'halb': 'OpenSans-SemiBold.ttf', 'hand': 'PatrickHand.ttf', 'rund': 'Fredoka-SemiBold.ttf'}[name]
    if f not in _tf: _tf[f] = skia.Typeface.MakeFromFile(os.path.join(FONTS, f))
    F = skia.Font(_tf[f], size); F.setSubpixel(True); F.setEdging(skia.Font.Edging.kAntiAlias); return F


def clamp(x, a=0., b=1.): return a if x < a else b if x > b else x
def lerp(a, b, u): return a + (b - a) * u
def rgb(h):
    if isinstance(h, (tuple, list)): return tuple(h[:3])
    h = h.lstrip('#'); h = ''.join(c * 2 for c in h) if len(h) == 3 else h; return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def hexa(c): return '#%02x%02x%02x' % tuple(int(clamp(round(x), 0, 255)) for x in c)
def mix(a, b, u): a, b = rgb(a), rgb(b); return hexa([lerp(x, y, u) for x, y in zip(a, b)])
def dunkel(c, u=.25): return mix(c, '#1a0a50', u)          # Schatten kippt ins Blauviolett
def hell(c, u=.2): return mix(c, '#ffffff', u)
def farbe(c, a=1.):
    r, g, b = rgb(c); return skia.Color(int(r), int(g), int(b), int(clamp(a) * 255))


def P(c, a=1., w=None, blur=0, cap='r', join='r', shader=None):
    p = skia.Paint(AntiAlias=True, Color=farbe(c, a))
    if w is not None:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w)
        p.setStrokeCap({'r': skia.Paint.kRound_Cap, 'b': skia.Paint.kButt_Cap, 's': skia.Paint.kSquare_Cap}[cap])
        p.setStrokeJoin({'r': skia.Paint.kRound_Join, 'm': skia.Paint.kMiter_Join}[join])
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    if shader: p.setShader(shader)
    return p


def verlauf(p0, p1, stops):
    return skia.GradientShader.MakeLinear([skia.Point(*p0), skia.Point(*p1)], [farbe(c, a) for _, c, a in stops], [s for s, _, _ in stops])
def radial(c, r, stops):
    return skia.GradientShader.MakeRadial(skia.Point(*c), r, [farbe(q, a) for _, q, a in stops], [s for s, _, _ in stops])


# --- Pfade ---------------------------------------------------------------------------------
def poly(pts, zu=True):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    if zu: p.close()
    return p


def rund(pts, r, zu=True):
    """Vieleck mit runden Ecken. r = Zahl oder Liste je Ecke."""
    n = len(pts); R = r if isinstance(r, (list, tuple)) else [r] * n; p = skia.Path(); first = True
    for i in range(n):
        a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]
        if not zu and i in (0, n - 1):
            (p.moveTo if first else p.lineTo)(*b); first = False; continue
        la, lc = math.dist(a, b) or 1e-6, math.dist(b, c) or 1e-6; k = min(R[i], la * .49, lc * .49)
        s = (b[0] + (a[0] - b[0]) * k / la, b[1] + (a[1] - b[1]) * k / la); e = (b[0] + (c[0] - b[0]) * k / lc, b[1] + (c[1] - b[1]) * k / lc)
        (p.moveTo if first else p.lineTo)(*s); first = False; p.quadTo(b[0], b[1], e[0], e[1])
    if zu: p.close()
    return p


def kurve(pts, zu=False, k=.5):
    """Weiche Linie durch alle Punkte (Catmull-Rom)."""
    n = len(pts); p = skia.Path(); p.moveTo(*pts[0]); g = lambda i: pts[i % n] if zu else pts[max(0, min(n - 1, i))]
    for i in range(n if zu else n - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); f = k / 3
        p.cubicTo(b[0] + (c[0] - a[0]) * f, b[1] + (c[1] - a[1]) * f, c[0] - (d[0] - b[0]) * f, c[1] - (d[1] - b[1]) * f, c[0], c[1])
    if zu: p.close()
    return p


def kreis(x, y, r, ry=None):
    ry = r if ry is None else ry; p = skia.Path(); p.addOval(skia.Rect.MakeLTRB(x - r, y - ry, x + r, y + ry)); return p


def rechteck(x, y, w, h, r=0):
    p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r)); return p


def plus(*ps):
    o = skia.Path(ps[0])
    for q in ps[1:]:                                                      # Skia verliert selten eine Haelfte: pruefen, sonst winzig verschoben noch einmal
        for i in range(6):
            q2 = q
            if i: q2 = skia.Path(q); q2.offset(.0011 * i * (-1) ** i, .0007 * i)
            z = skia.Op(o, q2, skia.PathOp.kUnion_PathOp)
            if z is not None and _ganz(o, q, z): break
        o = z if z is not None else o
    return o


def _ganz(a, b, z):
    p, q, r = a.getBounds(), b.getBounds(), z.computeTightBounds(); l, t, u, v = min(p.left(), q.left()), min(p.top(), q.top()), max(p.right(), q.right()), max(p.bottom(), q.bottom())
    if r.width() < .8 * (u - l) or r.height() < .8 * (v - t): return False
    for i in range(1, 6):
        for j in range(1, 6):
            x, y = l + (u - l) * i / 6, t + (v - t) * j / 6
            if (a.contains(x, y) or b.contains(x, y)) and not z.contains(x, y): return False
    return True



def minus(a, b):
    z = skia.Op(a, b, skia.PathOp.kDifference_PathOp); return z if z is not None else a
def schnitt(a, b):
    z = skia.Op(a, b, skia.PathOp.kIntersect_PathOp); return z if z is not None else a


def kapsel(a, b, wa, wb=None):
    """Kapsel von a nach b mit Breite wa..wb."""
    wb = wa if wb is None else wb; d = math.dist(a, b)
    if d < 1e-5: return kreis(a[0], a[1], max(wa, wb) / 2)
    ux, uy = (b[0] - a[0]) / d, (b[1] - a[1]) / d; ra, rb = wa / 2, wb / 2; s = clamp((ra - rb) / d, -.99, .99); c = math.sqrt(1 - s * s)
    n1 = (ux * s - uy * c, uy * s + ux * c); n2 = (ux * s + uy * c, uy * s - ux * c)
    q = poly([(a[0] + n1[0] * ra, a[1] + n1[1] * ra), (b[0] + n1[0] * rb, b[1] + n1[1] * rb), (b[0] + n2[0] * rb, b[1] + n2[1] * rb), (a[0] + n2[0] * ra, a[1] + n2[1] * ra)])
    return plus(q, kreis(*a, ra), kreis(*b, rb))


def drehen(p, w):
    c, s = math.cos(w), math.sin(w); return (p[0] * c - p[1] * s, p[0] * s + p[1] * c)


def ik(a, z, l1, l2, seite):
    """Zwei Knochen von a zum Ziel z. seite +1/-1 = Richtung der Beugung. Gibt (Gelenk, Ende)."""
    dx, dy = z[0] - a[0], z[1] - a[1]; d = math.hypot(dx, dy) or 1e-6; m = (l1 + l2) * .999
    if d > m: dx, dy, d = dx * m / d, dy * m / d, m
    lo = abs(l1 - l2) + .02
    if d < lo: dx, dy, d = dx * lo / d, dy * lo / d, lo
    ca = clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1); w = math.atan2(dy, dx) + seite * math.acos(ca)
    return (a[0] + l1 * math.cos(w), a[1] + l1 * math.sin(w)), (a[0] + dx, a[1] + dy)


# --- Zeichnen mit Kontur -------------------------------------------------------------------
def tinte(g, p, f, lw=LINIE, a=1.):
    """Kontur hinter die Flaeche, dann Flaeche. f = Farbe oder Paint."""
    if lw: g.drawPath(p, P(TINTE, a, lw * 2))
    g.drawPath(p, f if isinstance(f, skia.Paint) else P(f, a))


def in_form(g, p, fn):
    g.save(); g.clipPath(p, skia.ClipOp.kIntersect, True); fn(); g.restore()


def strich(g, pts, w=.01, c=TINTE, a=1., weich=True):
    g.drawPath(kurve(pts) if weich and len(pts) > 2 else poly(pts, False), P(c, a, w))


def text(g, s, x, y, size, c=TINTE, font='fett', mitte=True, a=1.):
    F = schrift(font, 100); k = size / 100; w = F.measureText(s) * k      # gross setzen, dann verkleinern: saubere Buchstaben
    g.save(); g.translate(x - (w / 2 if mitte else 0), y); g.scale(k, k); g.drawString(s, 0, 0, F, P(c, a)); g.restore(); return w
def breite(s, size, font='fett'): return schrift(font, 100).measureText(s) * size / 100

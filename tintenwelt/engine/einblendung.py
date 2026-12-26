"""2D-Einblendungen in voller Bildgroesse (Vorbild 14 %): Ding oder Papier gross auf weichem, farbigem Grund, dazu eine grosse Hand.
Jede Funktion gibt fn(g, t) zurueck; Flaeche 1920x1080, t = Sekunden seit Beginn des Plans."""
import math, random, skia
from zeichnen import *
import puppe as PU
W, H = 1920, 1080
STRICH = 7                                                                 # Kontur in Pixeln
GRUND = {'orange': ('#eec08a', '#b9713e'), 'blau': ('#a9d2ee', '#5d8fc4'), 'violett': ('#8d8fdc', '#4d3f9a'), 'rot': ('#ec9268', '#b9492e'), 'gruen': ('#bfe0b4', '#5f9a78'), 'grau': ('#d8d6e2', '#8f8cab'), 'nacht': ('#3f3f8a', '#17143f'), 'gelb': ('#fbe3a0', '#dba247'), 'tuerkis': ('#a6e4e0', '#3f9aa8')}


def raus(u): u = clamp(u, 0, 1); return 1 - (1 - u) ** 3
def pop(t, t0=0., d=.28):                                                  # Groesse beim Erscheinen, leichter Ueberschwung
    u = clamp((t - t0) / d, 0, 1); return 0 if t < t0 else 1 - (1 - u) ** 2 * math.cos(u * 4.6)


_grund = {}


def grund(g, farbe='orange', t=0., seed=1):
    """Weicher Verlauf mit hellen Kreisen, treibt langsam."""
    a, e = GRUND.get(farbe, farbe) if isinstance(farbe, str) else farbe
    if (a, e) not in _grund: sf = skia.Surface.MakeRasterN32Premul(W // 4, H // 4); q = sf.getCanvas(); q.scale(.25, .25); q.drawPaint(P('#fff', shader=verlauf((W * .2, 0), (W * .75, H), [(0, a, 1), (1, e, 1)]))); q.drawPath(kreis(W * .5, H * .42, W * .36, H * .5), P('#ffffff', .20, blur=170)); _grund[a, e] = sf.makeImageSnapshot()
    g.drawImageRect(_grund[a, e], skia.Rect(0, 0, W, H), skia.SamplingOptions(skia.FilterMode.kLinear)); R = random.Random(seed)
    for i in range(11): x, y, r = R.random() * W, R.random() * H, R.uniform(38, 130); g.drawPath(kreis(x + 14 * math.sin(t * .5 + i), y - t * R.uniform(3, 11), r), P('#ffffff', R.uniform(.07, .17), blur=5))


def schatten(g, p, a=.30, d=20): g.save(); g.translate(d * .7, d); g.drawPath(p, P('#2a1a5a', a, blur=d * .9)); g.restore()
def rahmen(g, p, farbe='#ffffff', lw=STRICH, a=.30): schatten(g, p, a); tinte(g, p, P(farbe), lw)


def hand_gross(g, x, y, winkel=0, art='griff', groesse=640, aermel='#0b4be0', spiegel=1, haut='#ffffff', ding=None, laenge=2.4):
    """Grosse Hand mit Aermel. (x,y) = Handgelenk, winkel = Richtung des Unterarms (0 = nach rechts)."""
    g.save(); g.translate(x, y); g.rotate(winkel); g.scale(groesse, groesse); lw = STRICH / groesse; schatten_ = kapsel((-laenge, 0), (.2, 0), .26)
    if aermel: p = rechteck(-laenge, -.135, laenge - .02, .27, .03); tinte(g, p, P('#fff', shader=verlauf((0, -.135), (0, .135), [(0, hell(aermel, .22), 1), (.4, aermel, 1), (1, dunkel(aermel, .28), 1)])), lw); [strich(g, [(-.45 - i * .3, -.06 + .05 * (i % 2)), (-.52 - i * .3, .09)], .008, TINTE, .45) for i in range(3)]; q = rechteck(-.115, -.15, .13, .30, .03); tinte(g, q, P(dunkel(aermel, .08)), lw); [strich(g, [(-.09, -.11 + i * .044), (-.01, -.11 + i * .044)], .006, TINTE, .5) for i in range(6)]
    PU.hand(g, art, haut, spiegel, ding, 1., lw); g.restore()


# ---------------------------------------------------------------- Papier, Handy, Karten
def tafel_zeichnung(inhalt, grundfarbe='violett', titel=None, papier='#fbf8f0', spirale=False, b=1560, h=860):
    """Weisse Skizzentafel mit doppeltem Tintenrahmen. inhalt(g, t) malt in Pixeln um die Mitte (0,0)."""
    def f(g, t):
        grund(g, grundfarbe, t); g.save(); g.translate(W / 2, H / 2); k = .94 + .06 * raus(t / .3); g.scale(k, k); p = rechteck(-b / 2, -h / 2, b, h, 38); rahmen(g, p, papier); in_form(g, p, lambda: [g.drawPath(kreis(-b / 2 + 40 + i * 48, -h / 2 + 40 + j * 48, 2.4), P('#b9b2d6', .8)) for i in range(int(b / 48)) for j in range(int(h / 48))]); g.drawPath(rechteck(-b / 2 + 18, -h / 2 + 18, b - 36, h - 36, 26), P(TINTE, 1, 4)); spirale and [(g.drawPath(kreis(-b / 2 + 2, -h / 2 + 70 + i * 72, 24, 13), P(TINTE, 1, 11)), g.drawPath(kreis(-b / 2 + 2, -h / 2 + 70 + i * 72, 24, 13), P('#c9ccdf', 1, 5))) for i in range(int((h - 80) / 72))]
        titel and text(g, titel, 0, -h / 2 + 100, 58, TINTE); inhalt(g, t); g.restore()
    return f


def zettel(zeilen, farbe='orange', papier='#fffdf6', font='hand', fg='#33277a', gr=None, hand=True, aermel='#0b4be0', rot=-2.5, b=1080, h=700, schreibt=None, bild=None, unterstrichen=False):
    """Papier mit Text. schreibt = Sekunden, in denen die Schrift entsteht."""
    zeilen = [zeilen] if isinstance(zeilen, str) else zeilen
    def f(g, t):
        grund(g, farbe, t); g.save(); g.translate(W / 2, H / 2 + 700 * (1 - raus(t / .24))); g.rotate(rot + .5 * math.sin(t * 1.1)); p = rechteck(-b / 2, -h / 2, b, h, 10); rahmen(g, p, papier); n = len(zeilen); s = gr or min(h * (.74 if not bild else .36) / n, *(b * .84 / max(.2, breite(z, 1, font)) for z in zeilen), 190); ym = 0 if not bild else h * .24
        if bild: g.save(); g.translate(0, -h * .16); bild(g, t); g.restore()
        ges = sum(len(z) for z in zeilen); da = ges if not schreibt else int(ges * clamp((t - .1) / schreibt, 0, 1) + .5); k = 0; spitze = None
        for i, z in enumerate(zeilen):
            q = z[:max(0, da - k)]; k += len(z); y = ym + (i - (n - 1) / 2) * s * 1.12 + s * .34; x0 = -breite(z, s, font) / 2
            if q: text(g, q, x0, y, s, fg, font, mitte=False); spitze = (x0 + breite(q, s, font), y - s * .1)
            unterstrichen and da >= ges and strich(g, [(x0, y + s * .2), (0, y + s * .26), (-x0, y + s * .18)], 8, '#d9342a')
        if schreibt and spitze and da < ges:
            g.save(); g.translate(*spitze); g.rotate(-52); tinte(g, rechteck(26, -13, 300, 26, 5), P('#f2b82e'), 6); tinte(g, poly([(26, -13), (0, 0), (26, 13)]), P('#f3d9ae'), 6); g.restore(); hand_gross(g, spitze[0] + 186, spitze[1] + 26 + 7 * math.sin(t * 38), -140, 'prise', 560, aermel, 1)
        g.restore(); hand and not schreibt and hand_gross(g, W / 2 + b * .47, H / 2 + h * .52 + 700 * (1 - raus(t / .24)), -128, 'griff', 560, aermel, 1)
    return f


def handy_gross(nachrichten, name='Mama', farbe='blau', aermel='#0b4be0', tippt=None, kopf=None):
    """Chat auf dem Handy. nachrichten = [(t, 'er'|'ich', Text)]; jede springt zu ihrer Zeit herein."""
    def umbruch(s, q, b):
        o, z = [], ''
        for w in s.split(): (o.append(z) or (z := w)) if z and breite(z + ' ' + w, q, 'halb') > b else (z := (z + ' ' + w).strip())
        return o + [z]
    def f(g, t):
        grund(g, farbe, t); b, h = 660, 1300; g.save(); g.translate(W / 2, 80 + 800 * (1 - raus(t / .26))); g.rotate(1.2 * math.sin(t * .8)); p = rechteck(-b / 2, 0, b, h, 74); hand_gross(g, b * .52 + 120, 950, -152, 'griff', 620, aermel, 1); rahmen(g, p, '#241f45', STRICH + 2); q = rechteck(-b / 2 + 24, 26, b - 48, h, 54); g.drawPath(q, P('#eaf0fb'))
        def innen():
            y, ys = 190, []
            for i, (t0, wer, s) in enumerate(nachrichten):
                zl = umbruch(s, 40, 400); bb = max(breite(z, 40, 'halb') for z in zl) + 60; hh = len(zl) * 50 + 40; ys.append((t0, wer, zl, bb, hh, y)); y += hh + 24
            da = [e for e in ys if t >= e[0]]; hoch = max(0, (da[-1][5] + da[-1][4] - 860) if da else 0)
            for t0, wer, zl, bb, hh, yy in da:
                k = pop(t, t0, .24); x = -b / 2 + 52 if wer != 'ich' else b / 2 - 52 - bb; g.save(); g.translate(x + (0 if wer != 'ich' else bb), yy - hoch + hh); g.scale(k, k); g.translate(-(0 if wer != 'ich' else bb), -hh); tinte(g, rechteck(0, 0, bb, hh, 26), P('#ffffff' if wer != 'ich' else '#5b6bf0'), 4); [text(g, z, 30, 62 + i * 50 - 8, 40, TINTE if wer != 'ich' else '#ffffff', 'halb', mitte=False) for i, z in enumerate(zl)]; g.restore()
            g.drawPath(rechteck(-b / 2, 0, b, 165), P('#ffffff')); strich(g, [(-b / 2, 165), (b / 2, 165)], 4); g.save(); g.translate(-b / 2 + 100, 108); in_form(g, kreis(0, 0, 42), lambda: (g.drawPath(kreis(0, 0, 42), P('#ffd9a0')), g.save(), g.translate(0, 192), g.scale(78, 78), (kopf or (lambda q: PU.zeichne(q, PU.figur('frau', haar='bob', oben='pulli', obenfarbe='#d9708a', mass=1), {}, PU.mimik('cool'))))(g), g.restore())); g.drawPath(kreis(0, 0, 42), P(TINTE, 1, 5)); g.restore(); text(g, name, -b / 2 + 165, 126, 50, TINTE, mitte=False)
        in_form(g, q, innen); g.restore()
    return f


def kalender(woche=('MO', 'DI', 'MI', 'DO', 'FR', 'SA', 'SO'), eintraege=(), farbe='orange', titel=None, ringe=()):
    """Wochenplan. eintraege = [(t, Tag 0-6, Text, Farbe)], ringe = [(t, Tag)]."""
    def f(g, t):
        grund(g, farbe, t); g.save(); g.translate(W / 2, H / 2 + 20); g.rotate(-1.4); b, h = 1180, 900; p = rechteck(-b / 2, -h / 2, b, h, 14); rahmen(g, p); o = 130 if titel else 0; q = (h - o) / len(woche); titel and (g.drawPath(rechteck(-b / 2, -h / 2, b, o), P('#d9422e')), text(g, titel, 0, -h / 2 + 88, 68, '#ffffff'))
        for i, d in enumerate(woche): y = -h / 2 + o + i * q; g.drawPath(rechteck(-b / 2, y, b, q), P('#fff4e0' if i > 4 else ('#ffffff' if i % 2 else '#eef7f6'))); strich(g, [(-b / 2, y), (b / 2, y)], 3, '#9bb8b8'); text(g, d, -b / 2 + 50, y + q * .5 + 20, 58, '#d9542e' if i > 4 else TINTE, mitte=False)
        strich(g, [(-b / 2 + 270, -h / 2 + o), (-b / 2 + 270, h / 2)], 4, '#9bb8b8'); g.drawPath(p, P(TINTE, 1, STRICH))
        for t0, i, s, c in eintraege:
            if t >= t0: n = int(len(s) * clamp((t - t0) / .3, 0, 1) + .99); text(g, s[:n], -b / 2 + 320, -h / 2 + o + (i + .5) * q + 24, 72, c, 'hand', mitte=False)
        for t0, i in ringe: u = raus((t - t0) / .3); t >= t0 and g.drawArc(skia.Rect(-b / 2 + 24, -h / 2 + o + i * q + 6, -b / 2 + 256, -h / 2 + o + (i + 1) * q - 6), -100, 372 * u, False, P('#d9202a', 1, 11))
        g.restore()
    return f


def zaehler(von, bis, einheit='', t0=.1, d=1., farbe='rot', art='stoppuhr', titel='', komma=0):
    """Grosse Zahl laeuft. art: stoppuhr, anzeige, muenze."""
    fmt = lambda v: (f'{v:,.{komma}f}').replace(',', 'X').replace('.', ',').replace('X', '.')
    def f(g, t):
        grund(g, farbe, t); u = raus((t - t0) / d); v = von + (bis - von) * u; g.save(); g.translate(W / 2, H / 2 + 40); k = 1 + .05 * math.sin(clamp((t - t0 - d) / .3, 0, 1) * math.pi); g.scale(k, k)
        if art == 'stoppuhr': [rahmen(g, r, '#ffc02e') for r in (rechteck(-46, -470, 92, 110, 14),)]; g.save(); g.rotate(38); rahmen(g, rechteck(-36, -450, 72, 90, 12), '#ffc02e'); g.restore(); rahmen(g, kreis(0, 0, 390), '#2f3350'); tinte(g, kreis(0, 0, 330), P('#ffbf1e'), STRICH); tinte(g, rechteck(-275, -130, 550, 260, 30), P('#dcefd6'), STRICH); w = u * 330 - 90; b = 520
        else: rahmen(g, rechteck(-560, -230, 1120, 460, 60), '#1c1838'); g.drawPath(rechteck(-530, -200, 1060, 400, 44), P('#2b2658')); b = 980
        s = fmt(v) + (' ' + einheit if einheit else ''); q = min(210 if art != 'stoppuhr' else 170, b * .92 / breite(fmt(bis) + (' ' + einheit if einheit else ''), 1)); text(g, s, 0, q * .36, q, TINTE if art == 'stoppuhr' else '#ffd34a'); titel and text(g, titel, 0, -270 if art != 'stoppuhr' else 520, 64, '#ffffff'); g.restore()
    return f


def vergleich(links, rechts, txt_l='', txt_r='', farbe=('blau', 'orange'), t_r=.5, zeichen=None):
    """Zwei Haelften; links(g,t), rechts(g,t) malen um (0,0) in H-Einheiten, 1 H = 255 px, Boden bei y = 0."""
    def f(g, t):
        for i, (fn, tx, c, t0) in enumerate(((links, txt_l, farbe[0], 0), (rechts, txt_r, farbe[1], t_r))):
            g.save(); r = skia.Rect(0, 0, W / 2, H) if i == 0 else skia.Rect(W / 2, 0, W, H); g.clipRect(r); g.save(); g.translate((-W / 4 if i == 0 else W / 4), 0); grund(g, c, t, i + 3); g.restore(); g.drawPath(rechteck(0, 900, W, 300), P('#2a1a5a', .16)); k = pop(t, t0, .3)
            if k > 0: g.save(); g.translate(W / 4 + i * W / 2, 930); g.drawPath(kreis(0, 6, 210 * k, 30), P('#2a1a5a', .35, blur=12)); g.scale(255 * k, 255 * k); fn(g, t); g.restore(); tx and plakette(g, tx, W / 4 + i * W / 2, 110, 64, k, mitte=True)
            g.restore()
        g.drawPath(rechteck(W / 2 - 7, 0, 14, H), P('#ffffff')); g.drawPath(rechteck(W / 2 - 13, 0, 6, H), P(TINTE)); g.drawPath(rechteck(W / 2 + 7, 0, 6, H), P(TINTE)); zeichen and (tinte(g, kreis(W / 2, H / 2, 92), P('#ffffff'), STRICH), text(g, zeichen, W / 2, H / 2 + 40, 112, '#d9202a'))
    return f


def ding_gross(fn, farbe='orange', hand=None, gross=1500, y=.62, aermel='#0b4be0', drehen_=2., txt=None, t_txt=.3, boden=None):
    """Ein Ding aus requisiten.py riesig, atmet leicht. fn(g) in H-Einheiten. hand = (x, y, winkel, art)."""
    def f(g, t):
        grund(g, farbe, t); boden and (g.drawPath(rechteck(0, H * .80, W, H), P(boden)), g.drawPath(rechteck(0, H * .80, W, 8), P(dunkel(boden, .3)))); g.save(); g.translate(W / 2, H * y + 600 * (1 - raus(t / .24)) * (0 if boden else 1)); g.rotate(drehen_ * math.sin(t * 1.2)); g.scale(gross, gross); g.save(); g.translate(.02, .03); g.saveLayer(None, skia.Paint(ColorFilter=skia.ColorFilters.Blend(farbe_c('#2a1a5a', .3), skia.BlendMode.kSrcIn), ImageFilter=skia.ImageFilters.Blur(.03 * gross / gross, .03))); fn(g); g.restore(); g.restore(); fn(g); g.restore()
        if hand: hand_gross(g, hand[0], hand[1] + 500 * (1 - raus(t / .24)), hand[2], hand[3], 620, aermel, hand[4] if len(hand) > 4 else 1)
        txt and plakette(g, txt, W / 2, H * .90, 74, pop(t, t_txt), mitte=True)
    return f


def farbe_c(c, a): r, g_, b = rgb(c); return skia.Color(int(r), int(g_), int(b), int(a * 255))


def regen(g, t, n=230, wind=-.32, a=.42, farbe='#d6dcff'):
    """Regenstriche in zwei Tiefen ueber dem ganzen Bild."""
    R = random.Random(7)
    for i in range(n):
        nah = i % 4 == 0; l = 95 if nah else 48; v = 2600 if nah else 1700; x0, y0 = R.uniform(-300, 2300), R.uniform(0, 1300); y = (y0 + v * t) % 1300 - 110; x = x0 + wind * (y - 540); g.drawPath(poly([(x, y), (x + wind * l, y + l)], False), P(farbe, a * (1. if nah else .6), 3.4 if nah else 2.))


def strahl(g, x, y, winkel, laenge=2200, auf=7., farbe='#ffe9a8', a=.55):
    """Lichtkegel (Leuchtturm, Scheinwerfer) in Bildpunkten; winkel in Grad, 0 = rechts."""
    w = math.radians(winkel); o = math.radians(auf)
    for k, q in ((1., .5), (.55, .9)): p = poly([(x, y - 6), (x + math.cos(w - o * k) * laenge, y + math.sin(w - o * k) * laenge), (x + math.cos(w + o * k) * laenge, y + math.sin(w + o * k) * laenge), (x, y + 6)]); f = P(farbe, a * q * .6, blur=14); f.setShader(skia.GradientShader.MakeRadial((x, y), laenge, [farbe_c(farbe, a * q), farbe_c(farbe, 0)])); g.drawPath(p, f)


def plakette(g, txt, x=44, y=66, s=34, k=1., mitte=False, farbe='#ffffff', fg=TINTE):
    """Weisse Pille mit Tintenrand: Ort, Zeit, Zahl. Erscheint in 4 Bildern."""
    if k <= 0: return
    b = breite(txt, s) + s * 1.1; h = s * 1.55; g.save(); g.translate(x if mitte else x + b / 2, y); g.scale(k, k); p = rechteck(-b / 2, -h / 2, b, h, h / 2); g.save(); g.translate(3, 5); g.drawPath(p, P('#2a1a5a', .28, blur=6)); g.restore(); tinte(g, p, P(farbe), max(3, s * .09)); text(g, txt, 0, s * .355, s, fg); g.restore()


def kurve_diagramm(punkte, xt='', yt='', farbe='#d9342a', t0=.2, d=1.2, marken=()):
    """Linie waechst von links nach rechts. punkte 0-1. Als inhalt fuer tafel_zeichnung."""
    def f(g, t):
        X, Y, b, h = -560, 300, 1120, 600; strich(g, [(X, Y - h), (X, Y), (X + b, Y)], 9, weich=False); [tinte(g, poly(q), P(TINTE), 0) for q in ([(X - 16, Y - h + 4), (X + 16, Y - h + 4), (X, Y - h - 28)], [(X + b - 4, Y - 16), (X + b - 4, Y + 16), (X + b + 28, Y)])]; u = clamp((t - t0) / d, 0, 1) * (len(punkte) - 1); pts = [(X + b * .95 * i / (len(punkte) - 1), Y - h * .9 * p) for i, p in enumerate(punkte)]; i = int(u); q = pts[:i + 1]
        if i < len(pts) - 1: a, e = pts[i], pts[i + 1]; q.append((lerp(a[0], e[0], u - i), lerp(a[1], e[1], u - i)))
        len(q) > 1 and (g.drawPath(poly(q, False), P(TINTE, 1, 24)), g.drawPath(poly(q, False), P(farbe, 1, 12))); q and tinte(g, kreis(*q[-1], 20), P('#ffffff'), STRICH); xt and text(g, xt, X + b / 2, Y + 74, 48, TINTE, 'halb'); yt and text(g, yt, X + 10, Y - h - 52, 48, TINTE, 'halb')
        for tm, k, s in marken: t >= tm and plakette(g, s, pts[k][0], pts[k][1] - 80, 44, pop(t, tm), True)
    return f


def zeitungsseite(titel, unter='', bild=None, farbe='grau', name='Stadt-Anzeiger'):
    def f(g, t):
        grund(g, farbe, t); u = raus(t / .4); g.save(); g.translate(W / 2, H / 2 + 30); g.rotate(-4 + 26 * (1 - u)); k = .3 + .7 * u; g.scale(k, k); b, h = 1100, 1300; p = rechteck(-b / 2, -h / 2 + 90, b, h, 6); rahmen(g, p, '#f3eee0'); g.translate(0, -h / 2 + 90); text(g, name, 0, 96, 76, '#2b2540', 'fett'); [strich(g, [(-b / 2 + 40, y), (b / 2 - 40, y)], 4) for y in (126, 136)]; q = min(104, b * .9 / breite(titel, 1)); text(g, titel, 0, 160 + q, q, '#1c1838'); unter and text(g, unter, 0, 230 + q, 40, '#4a4268', 'halb'); r = rechteck(-b / 2 + 50, 270 + q, 640, 420, 4); tinte(g, r, P('#d8cfc0'), 4); bild and in_form(g, r, lambda: (g.save(), g.translate(-b / 2 + 370, 690 + q), bild(g, t), g.restore())); [strich(g, [(170, 290 + q + i * 34), (b / 2 - 50 - 60 * (i % 4 == 3), 290 + q + i * 34)], 7, '#a79fb5') for i in range(12)]; g.restore()
    return f


def karte_plan(orte, wege=(), farbe='gruen', titel=None):
    """Kleine Landkarte: orte = [(x, y, Name, t)], wege = [(i, j, t)] in Pixeln um die Mitte."""
    def f(g, t):
        for z in (0,): R = random.Random(4); g.drawPath(kurve([(-640, -90), (-300, 10), (40, -60), (330, 40), (660, -20)]), P('#8fd0ee', 1, 70)); [tinte(g, kreis(R.uniform(-660, 660), R.uniform(-330, 330), 26), P('#8fc46a'), 4) for _ in range(16)]
        for i, j, t0 in wege: u = raus((t - t0) / .6); a, e = orte[i], orte[j]; n = 16; [g.drawPath(kreis(lerp(a[0], e[0], k / n), lerp(a[1], e[1], k / n) - 60 * math.sin(math.pi * k / n), 9), P('#d9342a')) for k in range(n) if k / n <= u and t >= t0]
        for x, y, s, t0 in orte:
            k = pop(t, t0)
            if k > 0: g.save(); g.translate(x, y); g.scale(k, k); q = plus(kreis(0, -78, 42), poly([(-34, -58), (34, -58), (0, 0)])); tinte(g, q, P('#e0322e'), STRICH); g.drawPath(kreis(0, -78, 17), P('#fff')); g.restore(); plakette(g, s, x, y + 46, 40, k, True)
    return f


def figur_in(fig, mim='cool', px=300, y=0, x=0, **p):
    """Hilfe: Figur in Pixel-Zeichnungen setzen."""
    import bewegung as B
    def f(g, t=0): g.save(); g.translate(x, y); g.scale(px, px); PU.zeichne(g, fig, B.pose(p.get('pose', 'stehen'), **{a: b for a, b in p.items() if a != 'pose'}), PU.mimik(mim) if isinstance(mim, str) else mim, t); g.restore()
    return f


def bild(fn, t, w=W, h=H):
    """Fertiges Einblendungsbild als RGB float, mit Vignette wie im Film."""
    import numpy as np, komposition as K
    sf = skia.Surface.MakeRasterN32Premul(w, h); g = sf.getCanvas(); g.clear(skia.ColorWHITE); g.scale(w / W, h / H); fn(g, t); o = sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3].astype(np.float32) / 255
    return K.fertig(o, dict(vig=.22, gluehen=.03, kontrast=1.0, satt=1.0), t)

"""Haeuser, Laeden, Strasse. haus() baut jede Fassade aus Werten; vorn = Richtung Kamera (-y)."""
import math, random, skia
from welt import *
from natur import blumen, busch, hecke
import zeichnen as Z

PUTZ = ['#f0cf6a', '#e9a46c', '#eadcbc', '#9fb58c', '#e8b7a0', '#f3e6c8', '#c9d3dc', '#e7c08a']; LADEN = ['#2f7f86', '#c22e22', '#5f8a55', '#2f6fb8', '#8a4a2a', '#3c8a6a']; WEISS = '#f7f1e6'
_schildnr = [0]


def tafel(x, y, z, b, h, malen, name, tiefe=.05, rahmen='#2c2350', rot=0, leuchtet=0.):
    """Schild oder Bild mit gemalter Flaeche. x,y,z = Mitte der Vorderseite."""
    with ort(x, y, z, rot): kasten(0, tiefe / 2 + .004, -h / 2 - .02, b + .04, tiefe, h + .04, matt(rahmen, .5), .015); flaeche(0, 0, 0, b, h, bild(name, int(512 * min(3, b / h)) if b > h else 512, 512 if b > h else int(512 * min(3, h / b)), malen, .6, leuchtet))


def schriftzug(txt, bg='#1f3f8a', fg='#ffffff', font='fett'):
    def m(g, w, h):
        g.clear(Z.farbe(bg)); s = min(h * .52, w * .86 / max(.1, Z.breite(txt, 1, font))); g.drawPath(Z.rechteck(h * .06, h * .06, w - h * .12, h - h * .12, h * .08), Z.P(fg, .85, h * .025)); Z.text(g, txt, w / 2, h / 2 + s * .36, s, fg, font)
    return m


def verbot(malen=None):
    """Rundes Verbotsschild, malen(g, r) zeichnet das Verbotene um (0,0)."""
    def m(g, w, h):
        r = min(w, h) / 2; g.clear(Z.farbe('#ffffff')); g.translate(w / 2, h / 2); g.drawPath(Z.kreis(0, 0, r), Z.P('#d8232a')); g.drawPath(Z.kreis(0, 0, r * .78), Z.P('#ffffff')); malen and malen(g, r * .78); g.drawPath(Z.poly([(-r * .56, -r * .56), (r * .56, r * .56)], False), Z.P('#d8232a', 1, r * .17, cap='b'))
    return m


def fenster(x, z, b=.75, h=1.05, laden=None, kasten_=None, licht=None, bogen=False, seed=0, y=0, sprossen=(2, 3), gardine=True):
    """Fenster in der Wand y (Vorderseite). licht = Farbe der erleuchteten Scheibe."""
    w = matt(WEISS, .6, 0); kasten(x, y + .045, z - .06, b + .16, .12, h + .12, matt('#d9ceb6', .85), .012); kasten(x, y - .015, z, b, .03, h, glas('#2f3a58' if not licht else '#ffcf7a', not licht, licht), 0)
    if gardine and not licht: [kasten(x + u * b * (.40 - .055 * i), y - .034 - .004 * (i % 2), z + .03, b * .06, .008, h - .06, matt('#d9d2c6' if i % 2 else '#c4bcb2', .9, .06, 9), 0) for u in (-1, 1) for i in range(4)]
    for u in (-1, 1): kasten(x + u * (b / 2 - .025), y - .05, z, .05, .05, h, w, .008); kasten(x, y - .05, z + (h - .05 if u > 0 else 0), b, .05, .05, w, .008)
    for i in range(1, sprossen[0]): kasten(x - b / 2 + b * i / sprossen[0], y - .045, z, .035, .03, h, w, .005)
    for i in range(1, sprossen[1]): kasten(x, y - .043, z + h * i / sprossen[1] - .012, b, .025, .024, w, .004)
    kasten(x, y - .09, z - .11, b + .22, .20, .06, matt('#e6dcc6', .8), .012)
    if laden:
        lm = matt(laden, .55, .04)
        for u in (-1, 1):
            lx = x + u * (b * .78); kasten(lx, y - .04, z - .02, b * .5, .05, h + .04, lm, .01)
            for i in range(9): kasten(lx, y - .072, z + .06 + i * (h - .1) / 9, b * .4, .018, .055, matt(Z.dunkel(laden, .12), .55, 0), .006, rot=(-18, 0, 0))
    if kasten_: kasten(x, y - .22, z - .13, b * .95, .2, .16, matt('#a8482a' if kasten_ is True else kasten_, .8), .015); blumen(x, y - .22, z + .0, b * .9, seed=seed, farben=(('#d92e2a', '#ef4a44'), ('#e94f8a', '#ffffff'), ('#f2b82e', '#ef7a2a'))[seed % 3])


def haustuer(x, z=0, b=.9, h=2.05, farbe='#2f6f9a', y=0, stufen=1, offen=0, glas_=True, nummer=None):
    if stufen: [kasten(x, y - .16 - .24 * (stufen - 1 - i), z + i * .15 - .0, b + .5, .32 + .0, .15, matt('#d9cfb8', .85, .08, 3), .02) for i in range(stufen)]; z += stufen * .15
    kasten(x, y + .0, z, b + .22, .1, h + .12, matt('#e0d4ba', .85), .015); m = matt(farbe, .5, .04)
    with ort(x - b / 2, y - .05, z, -offen):
        if offen: kasten(b / 2, .06, 0, b, .02, h, matt('#241c33'), 0) if False else None
        kasten(b / 2, 0, 0, b, .06, h, m, .012); [kasten(b / 2, -.035, zz, b * .66, .02, hh, matt(Z.dunkel(farbe, .15), .5, 0), .015) for zz, hh in ((.18, h * .34), (h * .5, h * .4))]
        if glas_: kasten(b / 2, -.048, h * .54, b * .5, .012, h * .32, glas('#3a4f78'), .01)
        kugel(b * .87, -.075, h * .47, .035, metall('#d9a93a', .3), fein=2)
    if nummer: tafel(x + b / 2 + .28, y - .03, z + 1.6, .22, .17, schriftzug(str(nummer), '#1f3f8a'), ('nr', nummer), .02)


def dach(b, t, z, h=1.3, farbe='#c65a35', ueber=.28, y=0, wand=None):
    """Satteldach, First parallel zur Strasse, Ziegelreihen als echte Stufen."""
    l = math.hypot(t / 2 + ueber, h); n = max(5, int(l / .24)); w = math.degrees(math.atan2(h, t / 2 + ueber)); m = ziegel(farbe, Z.dunkel(farbe, .14), Z.dunkel(farbe, .42), .22, 9, .02, .8, 'xz', 0, .4)
    for s in (-1, 1):
        with ort(0, y + s * (t / 2 + ueber) + 0, z - ueber * h / (t / 2 + ueber) * 1.0, 0 if s < 0 else 180, rx=w):
            for i in range(n): kasten(0, l * (i + .5) / n, .02 + .0, b + 2 * ueber, l / n * 1.25, .055, m, .02, rot=(3.2, 0, 0))
    kasten(0, y, z + h - .02, b + 2 * ueber, .2, .1, matt(Z.dunkel(farbe, .1), .8), .04); prisma([(-t / 2, 0), (t / 2, 0), (0, h - .06)], b - .02, matt(wand or PUTZ[2], .9, .06, 1.2), b / 2 - .01, y, z, (0, 0, 90), 0)          # Giebel: gedreht waechst die Dicke nach -x


def markise(x, z, b, c1='#c8352a', c2='#fbf4e8', t=.85, y=0):
    n = max(4, int(b / .28))
    for i in range(n): m = stoff(c1 if i % 2 == 0 else c2); q = b / n; px = x - b / 2 + q * (i + .5); kasten(px, y - t / 2, z, q, t, .03, m, 0, rot=(20, 0, 0)); zyl(px, y - t * .985, z - .155, q / 2, .03, m, rot=(90, 0, 0), seg=16, rund=0); kasten(px, y - t * .985 - .010, z - .155, q, .03, .06, m, 0)


def laden(x, b, name, farbe='#2f7f6a', y=0, h=2.35, waren=True, markise_=True, licht=None, seed=1, tuer=True):
    """Ladenfront im Erdgeschoss mit Schaufenster voller Dinge."""
    R = random.Random(seed); m = matt(farbe, .5, .03); d = matt(Z.dunkel(farbe, .2), .5, 0); kasten(x, y - .06, 0, b, .16, h + .5, m, .015); kasten(x, y - .15, 0, b, .04, .45, d, .01); sb = b - (1.15 if tuer else .3); sx = x - (.5 if tuer else 0)
    kasten(sx, y - .13, .55, sb, .03, h - .75, matt('#2b2440' if not licht else licht, .9), 0); kasten(sx, y - .30, .5, sb, .32, .06, matt(WEISS, .6), .01)
    if licht: kasten(sx, y - .15, .6, sb - .05, .01, h - .85, leucht(licht, 1.1), 0)
    if waren:
        n = int(sb / .22)
        for r in range(2):
            kasten(sx, y - .24, .56 + r * .68, sb - .06, .2, .03, matt('#c9a06a'), .005)
            for i in range(n): c = R.choice(['#e8b23a', '#d9482e', '#3f8fc8', '#f0e4cc', '#7ab648', '#e87aa0']); px = sx - sb / 2 + sb * (i + .5) / n; a = R.random(); hh = R.uniform(.14, .34); (zyl(px, y - .24, .59 + r * .68, .065, hh, matt(c, .5, 0)) if a < .4 else kasten(px, y - .24, .59 + r * .68, .15, .12, hh, matt(c, .6, 0), .02) if a < .75 else kugel(px, y - .24, .67 + r * .68, .08, matt(c, .5, 0)))
    for u in (-1, 1): kasten(sx + u * sb / 2, y - .2, .5, .07, .1, h - .65, m, .01)
    kasten(sx, y - .2, h - .22, sb, .1, .07, m, .01)
    if tuer: haustuer(x + b / 2 - .55, 0, .85, 2.0, Z.dunkel(farbe, .1), y - .13, 0)
    tafel(x, y - .20, h + .26, b * .8, .36, schriftzug(name, Z.dunkel(farbe, .3), '#fff6e0'), ('ladenname', name, farbe), .05, Z.dunkel(farbe, .35))
    if markise_: markise(x, h - .10, b, Z.mix(farbe, '#d8342a', .0), '#fbf4e8', .8, y - .14)


def haus(x=0, y=0, rot=0, b=6., t=5., stock=2, farbe=None, laden_farbe=None, dachfarbe='#c65a35', seed=1, sockel='#b9a27e', shop=None, licht=0., tuer=True, blumen_=.6, balkon=False, dach_h=1.35, fensterzahl=None, geschoss=2.75, flach=False, z=0):
    """Ein Stadthaus. shop = (Name, Farbe). licht = Anteil erleuchteter Fenster (0-1)."""
    R = random.Random(seed); c = farbe or R.choice(PUTZ); lf = laden_farbe or R.choice(LADEN); H = stock * geschoss + .25; n = fensterzahl or max(2, int(b / 1.9)); LI = ['#ffcf7a', '#ffb95a', '#ffe0a0']
    with ort(x, y, z, rot):
        kasten(0, t / 2, 0, b, t, H, putz(c), .02); kasten(0, t / 2, 0, b + .08, t + .08, .5, bruchstein(sockel), .02); kasten(0, t / 2, geschoss - .03, b + .07, t + .07, .10, matt(Z.hell(c, .4), .85), .015); kasten(0, t / 2 , H - .12, b + .24, t + .24, .16, matt(Z.hell(c, .45), .85), .03)
        for u in (-1, 1):                                                    # Eckquader
            for i in range(int(H / .36)): kasten(u * (b / 2 - .12 + .03 * (i % 2)), .06, .5 + i * .36, .34 - .1 * (i % 2), .2, .33, matt(Z.hell(c, .45), .9, .08, 2), .02) if .5 + i * .36 + .33 < H - .12 else None
        tx = R.choice([-1, 1]) * b * .28 if n > 2 else -b * .22
        for s in range(stock):
            for i in range(n):
                fx = -b / 2 + b * (i + .5) / n; an = R.random() < licht; fz = s * geschoss + (1.05 if s == 0 else .75)
                if s == 0 and (shop or (tuer and abs(fx - tx) < .95)): continue
                fenster(fx, fz, .78, 1.15 if s else 1.0, lf, blumen_ > R.random(), R.choice(LI) if an else None, seed=R.randrange(9))
        if shop: laden(0, b - .5, shop[0], shop[1], licht='#ffd890' if licht else None, seed=seed)
        elif tuer: haustuer(tx, 0, .92, 2.05, R.choice(['#2f6f9a', '#8a3a2a', '#3f7a5a', '#a8482a']), 0, 2)
        if balkon and stock > 1:
            kasten(0, -.4, geschoss + .02, b * .5, .85, .1, matt('#d9cfb8'), .02); g = matt('#2a2540', .5); kasten(0, -.80, geschoss + .92, b * .5, .04, .04, g, .01); [zyl(-b * .25 + i * .13, -.80, geschoss + .1, .011, .84, g, seg=8, rund=0) for i in range(int(b * .5 / .13) + 1)]
        if flach: kasten(0, t / 2, H, b + .1, t + .1, .35, matt(Z.hell(c, .3)), .03)
        else: dach(b, t, H + .04, dach_h, dachfarbe, y=t / 2, wand=farbe); kasten(b * .28, t * .62, H + dach_h * .5, .55, .45, 1.15, ziegel('#b5583c', '#9a4630', '#d9c4ae', .22, .08, .012), .02); kasten(b * .28, t * .62, H + dach_h * .5 + 1.13, .65, .55, .08, matt('#d9cfb8'), .02); [zyl(b * .28 + u * .13, t * .62, H + dach_h * .5 + 1.2, .08, .2, matt('#c65a35')) for u in (-1, 1)]
        zyl(b / 2 - .28, -.06, 0, .045, H, metall('#8f8a96', .5), seg=10, rund=0)      # Regenrohr


def hochhaus(x, y, b=8., t=6., stock=7, farbe='#e6d3a8', seed=1, licht=0., z=0, rot=0):
    """Ferner Wohnblock: viele kleine Fenster, wenig Bauteile."""
    R = random.Random(seed); H = stock * 2.6
    with ort(x, y, z, rot):
        kasten(0, t / 2, 0, b, t, H, putz(farbe), .03); kasten(0, t / 2, H, b + .2, t + .2, .25, matt(Z.hell(farbe, .4)), .03); n = int(b / 1.5); alle = [(-b / 2 + b * (i + .5) / n, -.02, .9 + s * 2.6) for i in range(n) for s in range(stock)]; an = [q for q in alle if R.random() < licht]; aus = [q for q in alle if q not in an]
        for L, li in ((aus, None), (an, '#ffcf7a')): L and viele(L, lambda: (kasten(0, 0, 0, .85, .06, 1.2, matt(WEISS, .7, 0), 0), kasten(0, -.03, .06, .72, .02, 1.08, glas('#3a4f78', False, li) if not li else leucht(li, 1.4), 0)))


# ---------------------------------------------------------------- Strasse
def strasse(b=40, t=5., y=0, gehweg=2.2, pflaster=None, linie=True, z=0):
    """Fahrbahn laeuft in x-Richtung, Mitte bei y; dahinter und davor Gehweg mit Bordstein."""
    kasten(0, y, z - .3, b, t, .3, matt('#5b5862', .9, .10, .8), 0); p = pflaster or ziegel('#cbbfa8', '#b9ac94', '#8f8470', .55, .42, .022, .9, 'xy', .5, .35, .1, .12)
    for s in (-1, 1): kasten(0, y + s * (t / 2 + gehweg / 2), z - .3, b, gehweg, .42, p, .01); kasten(0, y + s * (t / 2 + .07), z - .3, b, .16, .435, matt('#d6cebc', .85, .08, 2), .03)
    if linie: [kasten(q * 2.4 - b / 2 + 1, y, z + .001, 1.2, .12, .004, matt('#f4f1ea', .8), 0) for q in range(int(b / 2.4))]


def platz(b=30, t=30, y=0, c1='#cdb994', c2='#bda781', z=0): kasten(0, y, z - .3, b, t, .3, ziegel(c1, c2, '#8f7f62', .62, .46, .03, .9, 'xy', .5, .4, .12, .14), 0)


def laterne(x, y, z=0, h=2.9, an=False, farbe='#2a2f45', watt=70):
    m = matt(farbe, .45, 0); dreh(x, y, z, [(0, 0), (.16, 0), (.16, .08), (.09, .16), (.075, .5), (.05, .55), (.04, h - .5), (.07, h - .45), (.035, h - .4), (0, h - .4)], m, 16); dreh(x, y, z + h - .42, [(0, 0), (.09, 0), (.15, .32), (0, .32)], leucht('#ffcf80', 6) if an else matt('#f6ecd0', .3), 6); dreh(x, y, z + h - .10, [(0, 0), (.19, 0), (.06, .14), (.02, .24), (0, .24)], m, 6); [rohr([(x + math.cos(a) * .09, y + math.sin(a) * .09, z + h - .42), (x + math.cos(a) * .15, y + math.sin(a) * .15, z + h - .1)], .009, m) for a in (0, 1.05, 2.09, 3.14, 4.19, 5.24)]
    if an: lampe(x, y - .02, z + h - .55, '#ffb765', watt, .12)


def bank(x, y, z=0, rot=0, b=1.5):
    with ort(x, y, z, rot):
        m, f = holz('#b5763c', 'x'), matt('#2a2f45', .5); [kasten(0, -.08 + i * .125, .32, b, .105, .04, m, .012) for i in range(3)]; [kasten(0, .25 + i * .03, .47 + i * .13, b, .035, .11, m, .012, rot=(-10, 0, 0)) for i in range(3)]
        for u in (-1, 1): kasten(u * b * .4, .05, 0, .05, .06, .32, f, .01); kasten(u * b * .4, .24, 0, .05, .06, .84, f, .01, rot=(-6, 0, 0)); kasten(u * b * .4, .06, .28, .05, .46, .045, f, .01)


def zaun(x, y, l=4., h=.8, farbe='#f7f1e6', z=0, rot=0, art='latten'):
    with ort(x, y, z, rot):
        if art == 'eisen': m = matt('#2a2f45', .45, 0); [kasten(0, 0, q, l, .035, .035, m, .008) for q in (.12, h - .1)]; [(zyl(-l / 2 + i * .13, 0, 0, .012, h, m, seg=8, rund=0), dreh(-l / 2 + i * .13, 0, h, [(0, 0), (.022, .01), (0, .07)], m, 6)) for i in range(int(l / .13) + 1)]; return
        m = holz(farbe, 'z', .05); [kasten(0, .03, q, l, .03, .07, m, .008) for q in (h * .25, h * .7)]; n = int(l / .15); viele([(-l / 2 + l * (i + .5) / n, 0, 0) for i in range(n)], lambda: prisma([(-.05, 0), (.05, 0), (.05, h - .06), (0, h), (-.05, h - .06)], .025, m))


def mauer(x, y, l=4., h=.9, z=0, rot=0, c='#c2ab84'):
    with ort(x, y, z, rot): kasten(0, 0, 0, l, .32, h, bruchstein(c), .03); kasten(0, 0, h, l + .08, .42, .08, matt('#ded3bb', .85, .08, 2), .025)


def pfosten_schild(x, y, malen, name, z=0, h=2.3, d=.75, rund=True, rot=0, form=None):
    """Schild am Mast: das Gesetz der Welt."""
    with ort(x, y, z, rot):
        zyl(0, .05, 0, .035, h, metall('#9aa0ae', .4), seg=14)
        if rund:
            import skia
            def m(g, w, k): g.clipPath(Z.kreis(w / 2, k / 2, w / 2), skia.ClipOp.kIntersect, True); malen(g, w, k)
            zyl(0, .03, h - d / 2, d / 2, .025, matt('#c9ccd6', .5), rot=(90, 0, 0), seg=48, mitte=False); flaeche(0, -.002, h - d / 2, d, d, bild(name, 512, 512, m, .5, 0, True))
        else: b2, h2 = form or (d, d); tafel(0, .0, h - h2 / 2, b2, h2, malen, name, .03, '#ffffff')


def wimpel(p0, p1, n=12, durch=.35, farben=('#d9342a', '#f2b82e', '#2f8f5a', '#2f6fb8', '#ffffff')):
    pt = lambda u: (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u, p0[2] + (p1[2] - p0[2]) * u - durch * 4 * u * (1 - u)); rohr([pt(i / 24) for i in range(25)], .008, matt('#3a3550')); w = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
    for i in range(n): a = pt((i + .5) / n); prisma([(-.12, 0), (.12, 0), (0, -.3)], .008, stoff(farben[i % len(farben)]), a[0], a[1], a[2], (0, 0, w), 0)


def brunnen(x, y, z=0, r=.75, dach_=True):
    dreh(x, y, z, [(r * .74, 0), (r, 0), (r, .62), (r * .74, .62), (r * .74, 0)], bruchstein('#c8b088', '#7d6c54', 3.4), 32); dreh(x, y, z + .62, [(r * .7, 0), (r * 1.06, 0), (r * 1.06, .1), (r * .7, .1), (r * .7, 0)], matt('#ddd0b4', .85, .1, 3), 32); zyl(x, y, z + .1, r * .74, .02, matt('#12304a', .1))
    if dach_: h = holz('#8a5530', 'z'); [kasten(x + u * r * .92, y, z + .62, .1, .1, 1.35, h, .015) for u in (-1, 1)]; zyl(x - r, y, z + 1.55, .05, 2 * r, holz('#9a6238', 'x'), rot=(0, 90, 0)); rohr([(x, y, z + 1.55), (x, y, z + .95)], .014, matt('#d9c08a')); zyl(x, y, z + .72, .11, .22, holz('#9a6238', 'z'), r2=.13)
    if dach_: [kasten(x, y + s * .3, z + 2.05, 2.3 * r, .72, .05, holz('#7a4526', 'x'), .01, rot=(-s * 32, 0, 0)) for s in (-1, 1)]


def turm(x, y, z=0, h=11, b=2.4):
    c = bruchstein('#d6bf96', '#9a8462', 1.4); kasten(x, y, z, b, b, h, c, .04); [kasten(x, y, z + q, b + .3, b + .3, .22, matt('#e6d9bd'), .04) for q in (h * .62, h - .1)]; zyl(x, y - b / 2 - .02, z + h * .5, .55, .05, matt('#fbf6ea', .5), rot=(90, 0, 0), seg=40, mitte=False); [kasten(x + math.sin(a) * .2, y - b / 2 - .09, z + h * .5 - .02 + math.cos(a) * .2, .05, .02, .42, matt('#2c2350'), .005, rot=(0, math.degrees(a), 0)) for a in (.5, 2.4)]; [kasten(x + u * .45, y - b / 2 + .05, z + h * .7, .42, .2, 1.3, matt('#2b2440'), .02) for u in (-1, 1)]; dreh(x, y, z + h + .1, [(b * .78, 0), (b * .74, .1), (0, 2.4)], matt('#b5553a', .8, .1), 4, (0, 0, 45))


def aussentreppe(x=0, y=0, z=0, hoehe=2.5, breite=.9, rot=0, farbe='#d8ccb4', gelaender='#2f6a4a', podest=1.1):
    """Treppe an der Hauswand, steigt nach +x bis zum Podest. y = Mitte der Treppe, Wand liegt dahinter. Wirft mit tiefer Sonne den grossen Schatten wie in 03 14:36."""
    with ort(x, y, z, rot):
        n = max(4, round(hoehe / .19)); s, a = hoehe / n, .25; st = matt(farbe, .85, .06, 3); m = matt(gelaender, .5, 0); L = n * a; v = -breite / 2 + .05
        for i in range(n): kasten(i * a + a / 2, 0, max(0, i * s - .26), a + .02, breite, s + min(i * s, .26), st, .012)
        kasten(L + podest / 2, 0, hoehe - .14, podest, breite, .14, st, .015); [prisma([(L + podest - .12, hoehe - .14), (L + podest - .02, hoehe - .14), (L + podest - .75, hoehe - .95), (L + podest - .82, hoehe - .92)], .07, holz('#6b4326', 'x'), 0, q, 0) for q in (v + .02, breite / 2 - .12)]
        rohr([(.1, v, .95), (L, v, hoehe + .95), (L + podest - .04, v, hoehe + .95)], .028, m); [kasten(i * a + a / 2, v, i * s + s, .028, .028, .86, m, .004) for i in range(n)]; [kasten(L + .02 + q * podest / 6, v, hoehe, .028, .028, .95, m, .004) for q in range(7)]
        kasten(L + podest - .04, 0, hoehe + .92, .05, breite - .1, .05, m, .01); [kasten(L + podest - .04, v + (breite - .1) * q / 5, hoehe, .028, .028, .95, m, .004) for q in range(6)]


def nachtstadt(y=26, breite=90, reihen=3, z=0, seed=1, wand='#54489a', ufer=True, boden_licht=True):
    """Grosse Stadt bei Nacht: Reihen von Haeusern voller leuchtender Fenster, unten helle Laeden, davor Ufermauer und Wasser (01 1:58)."""
    R = random.Random(seed); LF = ['#ffe58f', '#fff6d2', '#fff6d2', '#ffd06a', '#e6deff', '#a99af4', '#ffb3c4']; DF = ['#2b2470', '#352c84', '#5a4cb4']
    def front(nr, et, sp, w):
        r = random.Random(nr * 7 + 1)
        def malen(g, b, h):
            g.clear(Z.farbe(w)); fb, fh = b / sp, h / (et + .5)
            for i in range(et):
                g.drawRect(skia.Rect.MakeXYWH(0, fh * (i + .5) - 2, b, 3), Z.P(Z.dunkel(w, .2)))
                for k in range(sp):
                    an = r.random() < .70; c = r.choice(LF) if an else r.choice(DF); q = skia.Rect.MakeXYWH(fb * (k + .22), fh * (i + .62), fb * .56, fh * .66); g.drawRect(q, Z.P(c)); g.drawRect(skia.Rect.MakeXYWH(q.centerX() - 1.2, q.top(), 2.4, q.height()), Z.P(w)); g.drawRect(skia.Rect.MakeXYWH(q.left(), q.centerY() - 1.2, q.width(), 2.4), Z.P(w))
        return malen
    def auslage(nr, w):
        r = random.Random(nr * 13 + 5)
        def malen(g, b, h):
            g.clear(Z.farbe(w)); bunt = ('#d9342a', '#2f6fb8', '#e9b23a', '#3c8a6a', '#7a3a9a', '#ffffff', '#e88a4a')
            for i in range(3):
                y = h * (.34 + .24 * i); g.drawRect(skia.Rect.MakeXYWH(b * .04, y, b * .62, 4), Z.P('#a8713e')); q = b * .05
                while q < b * .62: d = r.uniform(.035, .07) * b; e = r.uniform(.10, .19) * h; g.drawRoundRect(skia.Rect.MakeXYWH(q, y - e, d * .8, e), 3, 3, Z.P(r.choice(bunt))); q += d
            g.drawRect(skia.Rect.MakeXYWH(b * .72, h * .10, b * .2, h * .9), Z.P('#5a3f86')); g.drawRect(skia.Rect.MakeXYWH(b * .745, h * .17, b * .15, h * .5), Z.P('#fff3cf'))
            for u in (0, .35, .68, .985): g.drawRect(skia.Rect.MakeXYWH(b * u, 0, b * .014 + 2, h), Z.P('#4a3a8a'))
        return malen
    for r in range(reihen):
        x = -breite / 2 + R.uniform(-2, 0); k = 0
        while x < breite / 2:
            b = R.choice((4.2, 5.4, 6.6)); et = R.randint(5, 7) + r; h = et * 1.32 + .7; v = R.randrange(9); w = R.choice((wand, '#6458a6', '#4c4292', '#5e5aa8')); yy = y + r * 7; zz = z + r * 2.6
            kasten(x + b / 2, yy + 2, zz, b, 4, h, matt(w, .9), .02); flaeche(x + b / 2, yy - .03, zz + h / 2, b, h, bild(f'ns{v}{et}{b}{w}', int(b * 64), int(h * 64), front(v, et, int(b / 1.05), w), .8, 1.15))
            prisma([(-.15, h), (b + .15, h), (b - .7, h + 1.1), (.7, h + 1.1)], 4.2, matt('#2c2a6c', .8), x, yy - .1, zz); kasten(x + b * R.uniform(.25, .75), yy + 1, zz + h + .5, .5, .5, 1.3, matt('#5a4aa0', .9), .02)
            if r == 0 and boden_licht: lw = R.choice(('#ffd98a', '#ffc46a', '#fff0c0', '#ffb59a')); la = R.randrange(6); flaeche(x + b / 2, yy - .10, zz + .74, b - .4, 1.32, bild(f'na{la}{lw}{b}', int(b * 90), 120, auslage(la, lw), .8, 1.3)); kasten(x + b / 2, yy - .5, zz + 1.35, b - .3, .8, .1, matt(R.choice(('#c8352a', '#2f7f86', '#7a3a9a')), .7), .02)
            x += b + .06; k += 1
    if ufer: kasten(0, y - 3.5, z - 2.2, breite, 6.6, 2.2, bruchstein('#7c70c8'), .03); kasten(0, y - 6.75, z - .05, breite, .3, .5, matt('#8478d6', .8), .04); [laterne(q, y - 6.2, z, an=True) for q in range(-int(breite / 2) + 4, int(breite / 2), 9)]

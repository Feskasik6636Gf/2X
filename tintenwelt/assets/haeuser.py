"""Haeuser, Laeden, Strasse. haus() baut jede Fassade aus Werten; vorn = Richtung Kamera (-y)."""
import math, random, skia
import numpy as np_
from welt import *
from natur import blumen, busch, hecke
import zeichnen as Z
import detail as D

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


def dach(b, t, z, h=1.3, farbe='#c65a35', ueber=.28, y=0, wand=None, gauben=0):
    """Satteldach, First parallel zur Strasse, Ziegelreihen als echte Stufen, Dachrinne, Firstziegel, Gauben."""
    l = math.hypot(t / 2 + ueber, h); n = max(5, int(l / .24)); w = math.degrees(math.atan2(h, t / 2 + ueber)); m = ziegel(farbe, Z.dunkel(farbe, .14), Z.dunkel(farbe, .42), .22, 9, .02, .8, 'xz', 0, .4, .12, .10, .30)
    for s in (-1, 1):
        with ort(0, y + s * (t / 2 + ueber) + 0, z - ueber * h / (t / 2 + ueber) * 1.0, 0 if s < 0 else 180, rx=w):
            for i in range(n): kasten(0, l * (i + .5) / n, .02 + .0, b + 2 * ueber, l / n * 1.25, .055, m, .02, rot=(3.2, 0, 0))
    [zyl(-b / 2 - ueber + (b + 2 * ueber) * (i + .5) / 14, y, z + h - .03, .10, (b + 2 * ueber) / 14 * 1.08, matt(Z.dunkel(farbe, .06 + .08 * (i % 2)), .8, .14, 2.), rot=(0, 90, 0), seg=16, mitte=True) for i in range(14)]; prisma([(-t / 2, 0), (t / 2, 0), (0, h - .06)], b - .02, putz(wand or PUTZ[2], schmutz=0.), b / 2 - .01, y, z, (0, 0, 90), 0)          # Giebel: gedreht waechst die Dicke nach -x
    yy = y - t / 2 - ueber - .02; zz = z - ueber * h / (t / 2 + ueber); zyl(-b / 2 - ueber, yy, zz + .02, .065, b + 2 * ueber, metall('#9a8f8a', .5), rot=(0, 90, 0), seg=14)
    for i in range(gauben):
        gx = -b / 2 + b * (i + .5) / gauben; u = .34; gy, gz = y - (t / 2 + ueber) * (1 - u), z + h * u * .80
        with ort(gx, gy, gz): kasten(0, .55, -.1, .95, 1.1, .95, putz(wand or PUTZ[2], schmutz=0.), .02); fenster(0, .06, .5, .62, None, None, None, seed=i); [kasten(s * .30, .45, .93, .78, 1.45, .06, m, .015, rot=(0, s * 34, 0)) for s in (-1, 1)]; kasten(0, .45, 1.13, .12, 1.45, .06, matt(Z.dunkel(farbe, .1), .8), .02)


def markise(x, z, b, c1='#c8352a', c2='#fbf4e8', t=.85, y=0):
    n = max(4, int(b / .28))
    for i in range(n): m = stoff(c1 if i % 2 == 0 else c2); q = b / n; px = x - b / 2 + q * (i + .5); kasten(px, y - t / 2, z, q, t, .03, m, 0, rot=(20, 0, 0)); zyl(px, y - t * .985, z - .155, q / 2, .03, m, rot=(90, 0, 0), seg=16, rund=0); kasten(px, y - t * .985 - .010, z - .155, q, .03, .06, m, 0)


def _innen(art, c, nr=0):
    """Gemaltes Innere hinter der Scheibe: Regale, Lampen, Theke, Tapete."""
    def m(g, w, k):
        R = random.Random(hash(art) % 97 + nr) if False else random.Random(sum(map(ord, art)) + nr); bg = {'pizza': '#8a4a30', 'brot': '#9a6a3a', 'cafe': '#6f4a3a', 'blumen': '#3f5f48', 'buch': '#4a3a5a'}.get(art, '#54496a'); g.drawPaint(Z.P('#fff', shader=Z.verlauf((0, 0), (0, k), [(0, Z.hell(bg, .16), 1), (.6, bg, 1), (1, Z.dunkel(bg, .35), 1)]))); [g.drawPath(Z.rechteck(i * w / 24, 0, w / 48, k), Z.P('#000000', .05)) for i in range(24)]
        for i in range(4): x = w * (i + .5) / 4; g.drawPath(Z.kreis(x, k * .15, k * .34), Z.P('#ffd98a', .22, blur=k * .10)); g.drawPath(Z.poly([(x, 0), (x, k * .10)], False), Z.P('#2a2238', 1, 4)); g.drawPath(Z.poly([(x - k * .06, k * .16), (x + k * .06, k * .16), (x + k * .025, k * .10), (x - k * .025, k * .10)]), Z.P(c)); g.drawPath(Z.kreis(x, k * .165, k * .022), Z.P('#fff0c0'))
        for r in range(3):
            y = k * (.42 + .20 * r); g.drawPath(Z.rechteck(0, y, w, k * .020), Z.P('#a8713e')); g.drawPath(Z.rechteck(0, y + k * .02, w, k * .05), Z.P('#1a1028', .28)); x = w * .01
            while x < w * .99:
                q = R.uniform(.012, .03) * w; hh = k * R.uniform(.07, .145); f = R.choice({'buch': ('#c8352a', '#2f6fb8', '#e9b23a', '#3c8a6a', '#7a4a9a', '#e8704a', '#f0e4cc'), 'blumen': ('#e94f8a', '#f2c23a', '#ffffff', '#d9342a', '#b98af0'), 'brot': ('#c98a45', '#d9a55a', '#b9743a'), 'pizza': ('#d9482a', '#f2d9a0', '#6a9a4a', '#a8302a')}.get(art, ('#d9342a', '#2f8f5a', '#e9b23a', '#2f6fb8', '#f0e4cc')))
                if art == 'blumen': [g.drawPath(Z.kreis(x + q / 2 + R.uniform(-.5, .5) * q * 1.6, y - hh * R.uniform(.5, 1), k * .017), Z.P('#4c8a3a')) for _ in range(6)]; [g.drawPath(Z.kreis(x + q / 2 + R.uniform(-.5, .5) * q * 1.5, y - hh * R.uniform(.65, 1.15), k * .014), Z.P(f)) for _ in range(5)]; g.drawPath(Z.rechteck(x + q * .1, y - hh * .4, q * .8, hh * .4, 3), Z.P(R.choice(('#c2643a', '#8fa8b8', '#e6d9bd')))); x += q * 1.5
                elif art in ('brot',): g.drawPath(Z.kreis(x + q, y - hh * .35, q * .95, hh * .38), Z.P(f)); g.drawPath(Z.kreis(x + q * .8, y - hh * .48, q * .5, hh * .14), Z.P('#ffe2a8', .5)); x += q * 2.1
                else: g.drawPath(Z.rechteck(x, y - hh, q * .88, hh, 2), Z.P(f)); g.drawPath(Z.rechteck(x + q * .12, y - hh * .72, q * .64, hh * .16), Z.P('#fff6da', .7)); x += q
        g.drawPath(Z.rechteck(0, k * .93, w, k * .07), Z.P(Z.dunkel(bg, .5)))
    return m


ART = (('buch', ('BUCH', 'BÜCH', 'LESE', 'PAPIER', 'ZEIT')), ('blumen', ('BLUM', 'GARTEN', 'FLOR')), ('pizza', ('PIZZ', 'RESTAURANT', 'IMBISS', 'GRILL', 'TRATT')), ('brot', ('BÄCK', 'BAECK', 'BROT', 'KONDIT')), ('cafe', ('CAF', 'EIS', 'BAR')), ('obst', ('OBST', 'GEM', 'MARKT', 'LEBENS', 'KIOSK')), ('mode', ('MODE', 'SCHUH', 'HUT', 'KLEID')))


def ladenart(name): return next((a for a, w in ART if any(q in name.upper() for q in w)), 'bunt')


def laden(x, b, name, farbe='#2f7f6a', y=0, h=2.35, waren=True, markise_=True, licht=None, seed=1, tuer=True, art=None):
    """Ladenfront mit Schaufenster: gemaltes Innere mit Lampen, davor echte Waren passend zum Namen (Buecher, Blumen, Pizza, Brot, Obst ...), Kassettenholz, Kreideschild, Kisten vor der Tuer."""
    from moebel import buecher
    R = random.Random(seed); art = art or ladenart(name); m = holz(farbe, 'z', .10); mx = holz(farbe, 'x', .10); d = matt(Z.dunkel(farbe, .2), .5, .08); hf = matt(Z.hell(farbe, .12), .5, .08); kasten(x, y - .06, 0, b, .16, h + .5, m, .015); kasten(x, y - .15, 0, b, .04, .45, d, .01); kasten(x, y - .16, 0, b + .02, .06, .10, bruchstein('#a89a86', '#7a6c5a', 4.), .01); sb = b - (1.15 if tuer else .3); sx = x - (.5 if tuer else 0); n = max(2, int(sb / .75)); [(kasten(sx - sb / 2 + sb * (i + .5) / n, y - .175, .13, sb / n - .10, .02, .27, hf, .012), kasten(sx - sb / 2 + sb * (i + .5) / n, y - .188, .17, sb / n - .20, .012, .19, d, .008)) for i in range(n)]
    flaeche(sx, y - .148, .55 + (h - .75) / 2, sb, h - .75, bild(('innen', art, farbe, round(sb, 1), seed % 3), 1100, int(1100 * (h - .75) / sb), _innen(art, farbe, seed % 3), .7, 1.0 if licht else .38)); kasten(sx, y - .32, .5, sb + .06, .36, .06, matt(WEISS, .6, .10), .012); zz = .562; yy = y - .32
    if waren:
        reg = lambda z: kasten(sx, y - .25, z, sb - .06, .17, .025, holz('#c9a06a', 'x'), .005)
        if art == 'buch': [(reg(q), buecher(sx, y - .25, q + .025, sb - .12, .25, seed + i, .13)) for i, q in enumerate((.95, 1.32))]; [kasten(sx - sb / 2 + sb * (i + .5) / 7, yy, zz, .20, .03, .27, bild(('titel', i % 5), 200, 270, _titel(i), .6), .004, rot=(-12, 0, R.uniform(-10, 10))) if False else flaeche(sx - sb / 2 + sb * (i + .5) / 7, yy, zz + .135, .20, .27, bild(('titel', i % 5), 200, 270, _titel(i % 5), .6), (78, 0, R.uniform(-9, 9))) for i in range(7)]
        elif art == 'blumen': [(dreh(q, yy, zz, [(0, 0), (.07, 0), (.095, .20), (.085, .20), (0, .17)], matt(c, .35, .10, 4), 18), D.blumenbeet(q, yy, zz + .14, .24, .18, .34, f, i + seed, 1.6)) for i, (q, c, f) in enumerate([(sx - sb / 2 + sb * (i + .5) / 8, ('#9ab4c4', '#c2643a', '#e6d9bd', '#7fa88f')[i % 4], (('#d92e2a', '#e8604a'), ('#f2c23a', '#ffffff'), ('#e94f8a', '#f7b8d0'), ('#ffffff', '#ffe08a'), ('#8a5ad0', '#c9a4f0'))[i % 5]) for i in range(8)])]; [D.ampel(sx - sb / 2 + sb * (i + .5) / 3, y - .27, h - .30, .13, i + seed, (('#e94f8a', '#ffffff'), ('#d92e2a', '#f2c23a'), ('#8a5ad0', '#ffffff'))[i % 3]) for i in range(3)]
        elif art == 'pizza': [(zyl(q, yy, zz, .035, .10, metall('#c9ccd6', .3), seg=14), D.pizza(q, yy, zz + .10, .165, i, (22, 0, 0))) for i, q in enumerate([sx - sb / 2 + sb * (i + .5) / 6 for i in range(6)])]; reg(1.18); D.flaschen(sx - sb * .25, y - .25, 1.205, sb * .42, seed); D.glaeser(sx + sb * .24, y - .25, 1.205, sb * .42, seed); [rohr([(sx - sb * .3 + i * sb * .15, y - .24, h - .24), (sx - sb * .3 + i * sb * .15, y - .24, h - .34)], .004, matt('#d9b67a')) or [kugel(sx - sb * .3 + i * sb * .15 + .018 * math.sin(k * 2.4), y - .25, h - .34 - .035 * k, .026, matt('#d9342a' if i % 2 else '#f0e6cc', .4, .1, 6), fein=2) for k in range(6)] for i in range(5)]
        elif art == 'brot': D.brote(sx, yy, zz, sb - .1, seed); reg(1.0); D.brote(sx, y - .25, 1.025, sb - .1, seed + 3); reg(1.40); D.brote(sx, y - .25, 1.425, sb - .1, seed + 5)
        elif art == 'obst': [D.obstkiste(sx - sb / 2 + sb * (i + .5) / 4, yy, zz, 0, i + seed, sb / 4 - .06, .28, .12, 18) for i in range(4)]; reg(1.18); D.glaeser(sx, y - .25, 1.205, sb - .1, seed)
        elif art == 'cafe': reg(1.18); D.glaeser(sx - sb * .24, y - .25, 1.205, sb * .42, seed); D.flaschen(sx + sb * .24, y - .25, 1.205, sb * .42, seed); [(zyl(q, yy, zz, .03, .08, metall('#c9ccd6'), seg=12), zyl(q, yy, zz + .08, .13, .012, matt('#f7f4ee', .3), seg=24), zyl(q, yy, zz + .092, .10, .075, matt(c, .6, .12, 6), seg=24, rund=.02), kugel(q, yy, zz + .185, .022, matt('#d9342a', .3), fein=2)) for q, c in [(sx - sb / 2 + sb * (i + .5) / 6, ('#f0d2dc', '#6b3f2a', '#f7e6b8')[i % 3]) for i in range(6)]]
        elif art == 'mode': [(zyl(q, yy, zz, .10, .02, matt('#3a3448'), seg=20), zyl(q, yy, zz, .012, .45, metall(), seg=8), prisma([(-.13, .30), (-.20, .62), (-.27, .80), (-.12, .88), (.12, .88), (.27, .80), (.20, .62), (.13, .30)], .10, stoff(c), q, yy - .05, zz, r=.03)) for q, c in [(sx - sb / 2 + sb * (i + .5) / 4, ('#d9342a', '#2f6fb8', '#e9b23a', '#3c8a6a')[i % 4]) for i in range(4)]]
        else: [(reg(q), D.glaeser(sx - sb * .24, y - .25, q + .025, sb * .42, seed + i), D.flaschen(sx + sb * .24, y - .25, q + .025, sb * .42, seed + i)) for i, q in enumerate((.62, 1.18))]
    if licht: lampe(sx, y - .5, 1.6, '#ffd08a', 10, .3)
    for u in (-1, 1): kasten(sx + u * sb / 2, y - .2, .5, .08, .12, h - .65, mx, .012); kasten(x + u * (b / 2 - .06), y - .17, .10, .12, .08, h + .30, m, .015); kasten(x + u * (b / 2 - .06), y - .19, h + .32, .18, .14, .14, mx, .02)
    [kasten(sx - sb / 2 + sb * i / n, y - .17, .56, .035, .05, h - .72, mx, .006) for i in range(1, n)] if n > 2 and art not in ('pizza',) else None; kasten(sx, y - .2, h - .22, sb, .1, .07, mx, .01); kasten(sx, y - .17, h - .46, sb, .05, .035, mx, .006)
    if tuer: haustuer(x + b / 2 - .55, 0, .85, 2.0, Z.dunkel(farbe, .1), y - .13, 0); tafel(x + b / 2 - .55, y - .235, 1.40, .24, .15, schriftzug('OFFEN', '#fbf4e2', '#2f8f5a'), ('offen',), .008, '#c9a06a')
    tafel(x, y - .20, h + .26, b * .8, .36, schriftzug(name, Z.dunkel(farbe, .3), '#fff6e0'), ('ladenname', name, farbe), .05, Z.dunkel(farbe, .35)); kasten(x, y - .16, h + .47, b + .10, .30, .07, mx, .02); [kasten(x - b / 2 + b * (i + .5) / 12, y - .22, h + .42, .06, .12, .06, m, .01) for i in range(12)]; [D.wandlampe(x + u * b * .445, y - .15, h + .30, bool(licht)) for u in (-1, 1)]
    if markise_: markise(x, h - .10, b, Z.mix(farbe, '#d8342a', .0), '#fbf4e8', .8, y - .14)


def _titel(i):
    def m(g, w, k): c = ('#c8352a', '#2f6fb8', '#e9b23a', '#3c8a6a', '#7a4a9a')[i]; g.clear(Z.farbe(c)); g.drawPath(Z.rechteck(w * .08, k * .06, w * .84, k * .88), Z.P('#ffffff', .6, w * .02)); Z.text(g, ('MEER', 'STURM', 'LIEBE', 'MOND', 'KATZE')[i], w / 2, k * .28, k * .13, '#ffffff', 'fett'); [g.drawPath(Z.kreis(w * .5, k * .62, w * q), Z.P(f)) for q, f in ((.26, Z.hell(c, .45)), (.16, Z.dunkel(c, .2)), (.07, '#ffe08a'))]
    return m


def haus(x=0, y=0, rot=0, b=6., t=5., stock=2, farbe=None, laden_farbe=None, dachfarbe='#c65a35', seed=1, sockel='#b9a27e', shop=None, licht=0., tuer=True, blumen_=.6, balkon=False, dach_h=1.35, fensterzahl=None, geschoss=2.75, flach=False, z=0, schmuck=1., alt=.5):
    """Ein Stadthaus. shop = (Name, Farbe). licht = Anteil erleuchteter Fenster (0-1). schmuck = wie viel an der Wand haengt (Efeu, Lampen, Waescheleine, Hausnummer, Blumen)."""
    R = random.Random(seed); c = farbe or R.choice(PUTZ); lf = laden_farbe or R.choice(LADEN); H = stock * geschoss + .25; n = fensterzahl or max(2, int(b / 1.9)); LI = ['#ffcf7a', '#ffb95a', '#ffe0a0']; hs = matt(Z.hell(c, .45), .85, .12, 1.5)
    with ort(x, y, z, rot):
        kasten(0, t / 2, 0, b, t, H, putz(c, .08, alt if schmuck else 0.), .02); kasten(0, t / 2, 0, b + .08, t + .08, .5, bruchstein(sockel), .02); kasten(0, t / 2, .49, b + .12, t + .12, .06, hs, .015); kasten(0, t / 2, geschoss - .03, b + .07, t + .07, .10, hs, .015); kasten(0, t / 2, geschoss + .07, b + .13, t + .13, .05, hs, .015); kasten(0, t / 2, H - .12, b + .24, t + .24, .16, hs, .03); viele([(-b / 2 + b * (i + .5) / int(b / .32), -.06, H - .27) for i in range(int(b / .32))], lambda: kasten(0, 0, 0, .12, .16, .15, hs, .02))      # Konsolen unter dem Dach
        for u in (-1, 1):                                                    # Eckquader
            for i in range(int(H / .36)): kasten(u * (b / 2 - .12 + .03 * (i % 2)), .06, .5 + i * .36, .34 - .1 * (i % 2), .2, .33, matt(Z.mix(Z.hell(c, .45), '#b9a88c', .10 * ((i * 7 + seed) % 4)), .9, .14, 2), .02) if .5 + i * .36 + .33 < H - .28 else None
        tx = R.choice([-1, 1]) * b * .28 if n > 2 else -b * .22; oben = []
        for s in range(stock):
            for i in range(n):
                fx = -b / 2 + b * (i + .5) / n; an = R.random() < licht; fz = s * geschoss + (1.05 if s == 0 else .75)
                if s == 0 and (shop or (tuer and abs(fx - tx) < .95)): continue
                fh = 1.15 if s else 1.0; fenster(fx, fz, .78, fh, lf, blumen_ > R.random() or (schmuck and s and (i + s) % 2 == 0), R.choice(LI) if an else None, seed=R.randrange(9)); oben.append((fx, fz)); kasten(fx, -.05, fz + fh + .06, 1.06, .16, .09, hs, .02); kasten(fx, -.05, fz + fh + .15, .20, .13, .12, hs, .02)
        if shop: laden(0, b - .5, shop[0], shop[1], licht='#ffd890' if licht else None, seed=seed)
        elif tuer: haustuer(tx, 0, .92, 2.05, R.choice(['#2f6f9a', '#8a3a2a', '#3f7a5a', '#a8482a']), 0, 2, nummer=(seed * 7) % 60 + 1 if schmuck else None)
        if balkon and stock > 1:
            kasten(0, -.4, geschoss + .02, b * .5, .85, .1, bruchstein('#d9cfb8', '#a89c86', 3.), .02); g = matt('#2a2540', .5); kasten(0, -.80, geschoss + .92, b * .5, .04, .04, g, .01); [zyl(-b * .25 + i * .13, -.80, geschoss + .1, .011, .84, g, seg=8, rund=0) for i in range(int(b * .5 / .13) + 1)]; [prisma([(0, 0), (0, -.55), (.09, -.55), (.62, 0)], .08, hs, q, 0, geschoss + .02, (0, 0, -90), .01) for q in (-b * .19, b * .19)]; [(kasten(q, -.92, geschoss + .52, b * .20, .2, .17, matt('#a8482a', .8, .14, 3), .015), D.blumenbeet(q, -.92, geschoss + .66, b * .19, .2, .26, f, seed + i, 1.6)) for i, (q, f) in enumerate(((-b * .13, ('#d92e2a', '#ffffff')), (b * .13, ('#e94f8a', '#f2c23a'))))]
        if schmuck:
            if not shop:
                D.wandlampe(tx + .85 * (1 if tx < 0 else -1), 0, 2.0, licht > 0); D.topf(tx - .72, -.42, 0, .17, .25, seed=seed, farben=('#d92e2a', '#ffffff')); D.topf(tx + .74, -.40, 0, .15, .22, '#b98a5a', 'busch', seed + 2)
                with ort((b / 2 - .75) * (-1 if tx > 0 else 1), 0, 0): D.efeu(1.5, min(H - .5, 3.4), .10, .62, seed)
            elif b > 4.6:
                with ort(-b / 2 + .55, 0, geschoss * 1.06): D.efeu(1.0, 2.0, .10, .40, seed, von='oben')
            if stock > 2: D.waescheleine((-b * .36, -.16, 2 * geschoss + .42), (b * .36, -.16, 2 * geschoss + .42), max(4, int(b * 1.1)), seed, .12)
            r = np_.random.default_rng(seed); q = 46; D._halme(np_.column_stack([np_.repeat(r.uniform(-b / 2, b / 2, q), 8) + r.normal(0, .03, q * 8), -.07 - np_.abs(r.normal(0, .025, q * 8))]), 0, .10, seed)
            if shop and seed % 2: D.kreidetafel(b / 2 - .15, -.95, 0, -14, {'pizza': ('Heute', 'Pizza 8 €', 'Pasta 7 €'), 'buch': ('Neu', '3 für 10 €', 'Lesung 19 Uhr'), 'blumen': ('Rosen', '10 Stück 5 €', 'frisch!')}.get(ladenart(shop[0]), ('Heute', 'alles frisch', '-20 %')))
            if shop and ladenart(shop[0]) in ('blumen', 'obst'): [(D.obstkiste(-b / 2 + .75 + i * .62, -.62, .30, 0, i + seed, .52, .36) or [kasten(-b / 2 + .75 + i * .62 + u * .2, -.62, 0, .05, .3, .30, holz('#8a5a34', 'z'), .006) for u in (-1, 1)]) if ladenart(shop[0]) == 'obst' else (D.topf(-b / 2 + .55 + i * .46, -.58 - .10 * (i % 2), 0, .17 - .02 * (i % 3), .25, ('#c2643a', '#8fa8b8', '#e6d9bd', '#3c8a6a')[i % 4], 'blumen' if i % 3 else 'busch', seed + i, (('#f2c23a', '#ffffff'), ('#d92e2a', '#f7b8d0'), ('#8a5ad0', '#ffffff'), ('#e94f8a', '#ffe08a'))[i % 4])) for i in range(6)]
        if flach: kasten(0, t / 2, H, b + .1, t + .1, .35, hs, .03)
        else: dach(b, t, H + .04, dach_h, dachfarbe, y=t / 2, wand=c, gauben=(2 if b > 5 else 1) if schmuck and seed % 2 else 0); kasten(b * .28, t * .62, H + dach_h * .5, .55, .45, 1.15, ziegel('#b5583c', '#9a4630', '#d9c4ae', .22, .08, .012), .02); kasten(b * .28, t * .62, H + dach_h * .5 + 1.13, .65, .55, .08, matt('#d9cfb8'), .02); [zyl(b * .28 + u * .13, t * .62, H + dach_h * .5 + 1.2, .08, .2, matt('#c65a35')) for u in (-1, 1)]; an_ = matt('#6a6478', .6, 0); schmuck and [rohr(q, .012, an_, 6) for q in ([(-b * .3, t / 2, H + dach_h - .1), (-b * .3, t / 2, H + dach_h + 1.1)],) + tuple([(-b * .3 - k, t / 2, H + dach_h + v), (-b * .3 + k, t / 2, H + dach_h + v)] for k, v in ((.38, 1.05), (.30, .90), (.22, .75)))]
        rm = metall('#8f8a96', .5); zyl(b / 2 - .28, -.06, 0, .045, H, rm, seg=10, rund=0); [kasten(b / 2 - .28, -.05, q, .13, .10, .035, rm, .006) for q in [k * 1.1 + .4 for k in range(int(H / 1.1))]]; rohr([(b / 2 - .28, -.06, .14), (b / 2 - .28, -.13, .05)], .045, rm, 10)      # Regenrohr


def hochhaus(x, y, b=8., t=6., stock=7, farbe='#e6d3a8', seed=1, licht=0., z=0, rot=0):
    """Wohnblock: Fenster mit Rahmen, Vorhaengen und Blumen, Balkone, Gesimse, Tuer, Dach mit Antennen und Wassertank."""
    R = random.Random(seed); H = stock * 2.6; hs = matt(Z.hell(farbe, .4), .85, .12, 1.); n = max(2, int(b / 1.7)); g = matt(R.choice(('#2f7f86', '#a8482a', '#4f6fa0', '#5f8a55')), .6, .12, 3)
    with ort(x, y, z, rot):
        kasten(0, t / 2, 0, b, t, H, putz(farbe, .09, .6, ziegel_c='#b5583c'), .03); kasten(0, t / 2, 0, b + .1, t + .1, .8, bruchstein('#b9a27e'), .02); kasten(0, t / 2, H, b + .3, t + .3, .22, hs, .03); kasten(0, t / 2, H + .22, b + .05, t + .05, .4, putz(Z.hell(farbe, .15), .06), .03); [kasten(0, -.02, s * 2.6 + 2.42, b + .06, .12, .09, hs, .01) for s in range(stock)]
        for i in range(n):
            for s in range(stock):
                fx, fz = -b / 2 + b * (i + .5) / n, .85 + s * 2.6; an = R.random() < licht
                if s == 0 and i == n // 2: haustuer(fx, 0, .95, 2.05, R.choice(('#2f6f9a', '#8a3a2a', '#3f7a5a')), 0); continue
                fenster(fx, fz, .92, 1.2, None, R.random() < .35, '#ffcf7a' if an else None, seed=R.randrange(9))
                if s and (i + seed) % 3 == 0: kasten(fx, -.45, fz - .28, 1.5, .9, .10, hs, .02); [zyl(fx - .72 + k * .16, -.86, fz - .18, .012, .72, g, seg=6, rund=0) for k in range(10)]; kasten(fx, -.86, fz + .52, 1.5, .05, .05, g, .01); s % 2 and D.blumenbeet(fx, -.93, fz + .36, 1.3, .18, .26, (('#d92e2a', '#ffffff'), ('#e94f8a', '#f2c23a'))[s % 4 // 2], seed + s, 1.)
        m = matt('#6a6478', .6, 0); [rohr(q, .02, m, 6) for q in ([(-b * .2, t / 2, H + .5), (-b * .2, t / 2, H + 2.2)], [(-b * .2 - .5, t / 2, H + 1.9), (-b * .2 + .5, t / 2, H + 1.9)], [(-b * .2 - .35, t / 2, H + 1.6), (-b * .2 + .35, t / 2, H + 1.6)])]; kasten(b * .24, t * .5, H + .4, 1.2, 1.2, 1.1, ziegel('#b5583c', '#9a4630', '#d9c4ae', .30, .11, .014), .02)


# ---------------------------------------------------------------- Strasse
def asphalt(c='#5b5862'):
    """Fahrbahn: Koernung, dunkle Flickstellen, Risse, helle Fahrspuren."""
    from welt import _welt, _rausch, _spanne, _mal, _misch, _rgb_, _variation, _bump, _rechne, _neu_mat
    def bau(nt, b):
        b.inputs['Roughness'].default_value = .9; w = _welt(nt); f = _variation(nt, _rgb_(nt, c), w, .13, .7); k = _rausch(nt, w, 60., 2., .8); f = _mal(nt, f, _spanne(nt, k, .35, .65, .82, 1.16)); f = _misch(nt, _spanne(nt, _rausch(nt, _welt(nt, (.25, 1.6, 1)), 1., 4.), .48, .70, 0., .35), f, '#8a8590'); f = _mal(nt, f, _spanne(nt, _rausch(nt, w, .8, 3.), .62, .635, 1., .74)); v = N(nt, 'TexVoronoi', feature='DISTANCE_TO_EDGE', inp={'Scale': .55, 'Randomness': 1.}); vm = N(nt, 'VectorMath', operation='ADD'); nt.links.new(w, vm.inputs[0]); nt.links.new(_rechne(nt, 'MULTIPLY', _rausch(nt, w, 2.4, 4.), .7), vm.inputs[1]); nt.links.new(vm.outputs[0], v.inputs['Vector']); ri = _rechne(nt, 'MAXIMUM', _spanne(nt, v.outputs['Distance'], 0., .012, .45, 1.), _spanne(nt, _rausch(nt, w, .6, 2.), .46, .54, 0., 1.)); f = _mal(nt, f, ri); nt.links.new(f, b.inputs['Base Color']); _bump(nt, b, k, .35, .01)
    return _neu_mat(('asphalt', c), bau)


def strasse(b=40, t=5., y=0, gehweg=2.2, pflaster=None, linie=True, z=0, voll=True):
    """Fahrbahn laeuft in x-Richtung, Mitte bei y; dahinter und davor Gehweg mit Bordstein, Gully, Laub, Gras in Fugen."""
    kasten(0, y, z - .3, b, t, .3, asphalt(), 0); p = pflaster or ziegel('#cbbfa8', '#b9ac94', '#8f8470', .55, .42, .022, .9, 'xy', .5, .35, .1, .12, .30); bs = ziegel('#dcd4c2', '#c9bfab', '#8f8674', .9, 9, .02, .85, 'xz', 0, .4, .1, .10, .18)
    for s in (-1, 1): kasten(0, y + s * (t / 2 + gehweg / 2), z - .3, b, gehweg, .42, p, .01); kasten(0, y + s * (t / 2 + .07), z - .3, b, .16, .435, bs, .03); kasten(0, y + s * (t / 2 - .16), z, b, .30, .004, ziegel('#8a8590', '#7a7582', '#55505e', .3, .3, .02, .9, 'xy', 0, .4, .1, .1, .2), 0)
    if linie: [kasten(q * 2.4 - b / 2 + 1, y, z + .001, 1.2, .12, .004, matt('#f4f1ea', .8, .16, 3.), 0) for q in range(int(b / 2.4))]
    if voll:
        r = max(7, b / 5); [D.gulli(q, y + t / 2 - .32, z + .003, .19) for q in (-6.2, 2.7)]; D.laubstreu(-r, r, y - t / 2, y + t / 2 + gehweg, 70, z + .004, 2, groesse=.075); D.laubstreu(-r, r, y + t / 2 + .15, y + t / 2 + gehweg, 60, z + .125, 3, groesse=.07); D.fugengras(-r, r, y + t / 2 - .02, y + t / 2 + .01, 60, z, 4, .07); D.kies(-r, r, y + t / 2 - .30, y + t / 2 - .02, 160, z, .012)


def platz(b=30, t=30, y=0, c1='#cdb994', c2='#bda781', z=0, voll=True, mitte=(0, 3)):
    """Marktplatz: Platten mit eigenem Ton, dazwischen Baender aus kleinem Pflaster, Gully, Laub, Gras in den Fugen."""
    kasten(0, y, z - .3, b, t, .3, ziegel(c1, c2, '#8f7f62', .62, .46, .03, .9, 'xy', .5, .4, .12, .14, .20), 0)
    if voll:
        kp = ziegel('#a8927a', '#8f7a66', '#6a5a48', .16, .11, .018, .9, 'xy', .5, .5, .15, .12, .35); [kasten(0, q, z - .05, b, .46, .056, kp, .004) for q in (mitte[1] - 3.9, mitte[1] + 1.35)]; [kasten(q, y, z - .05, .46, t, .0545, kp, .004) for q in (-5.6, 3.9, 9.6, -11.4)]; D.gulli(mitte[0] - 2.2, mitte[1] - 1.9, z + .004); D.laubstreu(-9, 9, mitte[1] - 6, mitte[1] + 6, 170, z + .008, 5, groesse=.075); D.fugengras(-9, 9, mitte[1] - 5, mitte[1] + 5, 60, z, 6, .045); D.kies(-9, 9, mitte[1] - 5, mitte[1] + 5, 240, z, .010)


def laterne(x, y, z=0, h=2.9, an=False, farbe='#2a2f45', watt=70):
    m = matt(farbe, .45, 0); dreh(x, y, z, [(0, 0), (.16, 0), (.16, .08), (.09, .16), (.075, .5), (.05, .55), (.04, h - .5), (.07, h - .45), (.035, h - .4), (0, h - .4)], m, 16); dreh(x, y, z + h - .42, [(0, 0), (.09, 0), (.15, .32), (0, .32)], leucht('#ffcf80', 6) if an else matt('#f6ecd0', .3), 6); dreh(x, y, z + h - .10, [(0, 0), (.19, 0), (.06, .14), (.02, .24), (0, .24)], m, 6); [rohr([(x + math.cos(a) * .09, y + math.sin(a) * .09, z + h - .42), (x + math.cos(a) * .15, y + math.sin(a) * .15, z + h - .1)], .009, m) for a in (0, 1.05, 2.09, 3.14, 4.19, 5.24)]
    if an: lampe(x, y - .02, z + h - .55, '#ffb765', watt, .12)
    if h > 2.4: rohr([(x, y, z + h * .66), (x - .30, y, z + h * .70), (x - .34, y, z + h * .68)], .012, m, 8); D.ampel(x - .34, y, z + h * .68, .15, int(abs(x * 5)) + 1)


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


def nachtstadt(y=26, breite=90, reihen=3, z=0, seed=1, wand='#2f2769', ufer=True, boden_licht=True):
    """Grosse Stadt bei Nacht: Reihen von Haeusern voller leuchtender Fenster, unten helle Laeden, davor Ufermauer und Wasser (01 1:58)."""
    R = random.Random(seed); LF = ['#ffe58f', '#fff6d2', '#fff6d2', '#ffd06a', '#e6deff', '#a99af4', '#ffb3c4']; DF = ['#1a1548', '#221c58', '#43388c']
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
            b = R.choice((4.2, 5.4, 6.6)); et = R.randint(5, 7) + r; h = et * 1.32 + .7; v = R.randrange(9); w = R.choice((wand, '#3b3278', '#2a2462', '#37357a')); yy = y + r * 7; zz = z + r * 2.6
            kasten(x + b / 2, yy + 2, zz, b, 4, h, matt(w, .9), .02); flaeche(x + b / 2, yy - .03, zz + h / 2, b, h, bild(f'ns{v}{et}{b}{w}', int(b * 64), int(h * 64), front(v, et, int(b / 1.05), w), .8, 1.15))
            prisma([(-.15, h), (b + .15, h), (b - .7, h + 1.1), (.7, h + 1.1)], 4.2, matt('#2c2a6c', .8), x, yy - .1, zz); kasten(x + b * R.uniform(.25, .75), yy + 1, zz + h + .5, .5, .5, 1.3, matt('#5a4aa0', .9), .02)
            if r == 0 and boden_licht: lw = R.choice(('#ffd98a', '#ffc46a', '#fff0c0', '#ffb59a')); la = R.randrange(6); flaeche(x + b / 2, yy - .10, zz + .74, b - .4, 1.32, bild(f'na{la}{lw}{b}', int(b * 90), 120, auslage(la, lw), .8, 1.3)); kasten(x + b / 2, yy - .5, zz + 1.35, b - .3, .8, .1, matt(R.choice(('#c8352a', '#2f7f86', '#7a3a9a')), .7), .02)
            x += b + .06; k += 1
    if ufer: kasten(0, y - 3.5, z - 2.2, breite, 6.6, 2.2, bruchstein('#5d52a6'), .03); kasten(0, y - 6.75, z - .05, breite, .3, .5, matt('#8478d6', .8), .04); [laterne(q, y - 6.2, z, an=True) for q in range(-int(breite / 2) + 4, int(breite / 2), 9)]

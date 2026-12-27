"""Bewohnt: Kleinkram fuer Waende, Boeden und Regale, damit kein Zimmer leer wirkt. y = Wandflaeche (Rueckwand 0), Vorderseite -y."""
import math, random, skia
import numpy as np
from welt import *
import zeichnen as Z
import detail as D
from detail import topf, glaeser, flaschen, kabel
from haeuser import tafel


def lichterkette(p0, p1, n=16, durch=.16, an=True, farben=('#ffd98a',)):
    pt = lambda u: (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u, p0[2] + (p1[2] - p0[2]) * u - durch * 4 * u * (1 - u)); rohr([pt(i / 30) for i in range(31)], .004, matt('#2a3a2e', .8, 0), 6)
    for i in range(n): a = pt((i + .5) / n); c = farben[i % len(farben)]; kugel(a[0], a[1] - .004, a[2] - .022, .017, leucht(c, 5.) if an else matt(c, .3), (1, 1, 1.35), 2)


def girlande(p0, p1, n=14, durch=.2, farben=('#d9342a', '#f2b82e', '#2f8f5a', '#2f6fb8', '#e87aa0')):
    """Papiergirlande aus kleinen Faehnchen."""
    pt = lambda u: (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u, p0[2] + (p1[2] - p0[2]) * u - durch * 4 * u * (1 - u)); rohr([pt(i / 24) for i in range(25)], .004, matt('#8a7a6a'), 6); [prisma([(-.06, 0), (.06, 0), (0, -.15)], .004, matt(farben[i % len(farben)], .9, .12, 6), *pt((i + .5) / n), r=0) for i in range(n)]


def wandregal(x, z, b=.8, t=.19, farbe='#8a5530', inhalt=('buch', 'glas', 'topf'), seed=1, y=0):
    """Brett mit Konsolen, darauf durcheinander Buecher, Glaeser, Pflanze, Figur, Kugel."""
    from moebel import buecher
    R = random.Random(seed); m = holz(farbe, 'x'); kasten(x, y - t / 2, z, b, t, .03, m, .008); [prisma([(0, 0), (0, -.13), (.03, -.13), (t - .03, 0)], .025, m, x + u * (b / 2 - .10) - .012, y, z, (0, 0, -90), .004) for u in (-1, 1)]; q = x - b / 2 + .04; i = 0
    while q < x + b / 2 - .10:
        a = inhalt[i % len(inhalt)]; i += 1
        if a == 'buch': w = min(R.uniform(.16, .30), x + b / 2 - q); buecher(q + w / 2, y - t / 2, z + .03, w, .22, seed * 7 + i, t * .8); q += w + .03
        elif a == 'glas': w = min(R.uniform(.20, .38), x + b / 2 - q); glaeser(q + w / 2, y - t / 2, z + .03, w, seed * 5 + i, .13); q += w + .03
        elif a == 'topf': topf(q + .08, y - t / 2, z + .03, .065, .10, R.choice(('#c2643a', '#f1ece0', '#2f7f86')), R.choice(('busch', 'blumen')), seed + i); q += .20
        elif a == 'flasche': w = min(.30, x + b / 2 - q); flaschen(q + w / 2, y - t / 2, z + .03, w, seed + i); q += w + .02
        elif a == 'boot': schiffchen(q + .14, y - t / 2, z + .03, .24); q += .32
        else: kugel(q + .06, y - t / 2, z + .085, .055, matt(R.choice(('#d9342a', '#e9b23a', '#2f6fb8', '#3c8a6a')), .4, .12, 4)); q += .15


def schiffchen(x, y, z, b=.3):
    with ort(x, y, z, 0, b / .3): prisma([(-.12, .02), (.10, .02), (.15, .07), (-.13, .065)], .05, matt('#d9342a', .5), 0, -.025, 0, r=.008); zyl(0, 0, .06, .004, .22, holz('#8a5530', 'z'), seg=8); prisma([(.008, .10), (.11, .09), (.008, .27)], .003, stoff('#fdf6e6'), r=0); prisma([(-.008, .10), (-.10, .10), (-.008, .25)], .003, stoff('#f3e6c8'), r=0); kasten(0, 0, 0, .16, .05, .02, holz('#6b4226', 'x'), .004)


def heizkoerper(x, z=.16, b=.9, h=.55, y=0): m = matt('#f4f0e6', .4, .07); n = int(b / .085); [kasten(x - b / 2 + b * (i + .5) / n, y - .085, z, b / n * .72, .09, h, m, .022) for i in range(n)]; [kasten(x, y - .085, z + q, b, .05, .05, m, .015) for q in (.04, h - .09)]; rohr([(x + b / 2, y - .08, z + .06), (x + b / 2 + .07, y - .08, z + .06), (x + b / 2 + .07, y - .08, 0)], .014, metall('#c98a5a', .4), 8); zyl(x + b / 2 + .03, y - .08, z + h - .10, .026, .07, matt('#ffffff', .5), rot=(0, 90, 0), seg=14)
def steckdose(x, z=.28, y=0): kasten(x, y - .006, z, .085, .012, .085, matt('#fbf8f0', .4), .01); zyl(x, y - .010, z + .042, .028, .006, matt('#e6e0d2', .5), rot=(90, 0, 0), seg=20); [zyl(x + u * .011, y - .016, z + .042, .004, .004, matt('#3a3448'), rot=(90, 0, 0), seg=8, rund=0) for u in (-1, 1)]
def schalter(x, z=1.08, y=0): kasten(x, y - .006, z, .085, .012, .085, matt('#fbf8f0', .4), .01); kasten(x, y - .016, z + .02, .045, .012, .045, matt('#ffffff', .35), .006)


def spiegel(x, z, b=.42, h=.6, y=0, rahmen='#b9803e'): kasten(x, y - .02, z, b + .08, .04, h + .08, holz(rahmen, 'z'), .02); kasten(x, y - .044, z + .04, b, .01, h, WE_spiegel(), .006)
def WE_spiegel(): return matt('#c9dbe6', .06, .10, 1.5, metall=.85)


def schuhe(x, y, z=0, farbe='#c8352a', rot=0):
    with ort(x, y, z, rot): [(kugel(u * .06, -.05, .035, .05, matt(farbe, .6), (.85, 1.6, .75), 3), kasten(u * .06, .045, .0, .075, .10, .085, matt(farbe, .6), .025, seg=3), kasten(u * .06, -.01, 0, .088, .245, .022, matt('#f7f4ee', .6), .01), [kasten(u * .06, -.04 + k * .03, .072, .05, .008, .006, matt('#ffffff'), 0) for k in range(3)]) for u in (-1, 1)]


def schirmstaender(x, y, z=0): dreh(x, y, z, [(0, 0), (.11, 0), (.13, .40), (.12, .40), (.10, .02), (0, .02)], matt('#2f7f86', .35, .12, 4), 24); [(rohr([(x + a * .2, y, z + .05), (x + a, y - b, z + .72)], .028, stoff(c), 10), rohr([(x + a, y - b, z + .72), (x + a * 1.1, y - b, z + .82), (x + a * 1.1 + .05, y - b, z + .85), (x + a * 1.1 + .08, y - b, z + .80)], .010, holz('#8a5530', 'z'), 8)) for a, b, c in ((-.05, .02, '#d9342a'), (.06, 0, '#2f4f8a'), (.0, -.05, '#e9b23a'))]


def korb(x, y, z=0, r=.2, h=.26, inhalt='holz'):
    m = ziegel('#c99a5a', '#b9854a', '#7a5228', .055, .028, .006, .9, 'xz', .5, .8, .3, .1, .2); dreh(x, y, z, [(0, 0), (r * .86, 0), (r, h), (r * .92, h), (r * .8, .02), (0, .02)], m, 28); rohr([(x + math.cos(a) * r, y + math.sin(a) * r, z + h) for a in [2 * math.pi * i / 28 for i in range(28)]], .016, holz('#b9854a', 'x'), 8, True)
    if inhalt == 'holz': [(zyl(x + a, y + b, z + h * .5, .055, .34, holz('#a8713e', 'z'), rot=(k, j, 0), seg=14), zyl(x + a, y + b, z + h * .5, .045, .342, matt('#e6c08a', .9, .15, 20), rot=(k, j, 0), seg=14, rund=0)) for a, b, k, j in ((-.08, 0, 6, -10), (.07, .03, -8, 12), (0, -.07, 14, 4), (.02, .08, -12, -6))]
    elif inhalt == 'waesche': [kugel(x + a, y + b, z + h * .95, .10, stoff(c), (1.2, 1, .7), 3, .12, i) for i, (a, b, c) in enumerate(((-.07, 0, '#ffffff'), (.08, .02, '#4f8fc0'), (0, -.07, '#e8604a')))]
    elif inhalt == 'zeitung': [kasten(x + a, y + b, z + .04, .22, .035, .30, matt('#efe6d0', .9, .12, 9), .012, rot=(j, k, 10 * i)) for i, (a, b, j, k) in enumerate(((-.03, 0, 8, -6), (.04, .06, -6, 10), (0, -.06, 12, 4)))]


def globus(x, y, z, r=.15):
    def m(g, w, k): g.clear(Z.farbe('#3f8fc8')); R = random.Random(4); [g.drawPath(Z.kreis(w * a + R.uniform(-1, 1) * w * .05 * s, k * b + R.uniform(-1, 1) * k * .10 * s, w * .03 * s, k * .05 * s), Z.P(c)) for a, b, s, c in ((.2, .35, 1, '#6fae4a'), (.24, .62, .9, '#7fb84f'), (.52, .32, 1.1, '#c9b35a'), (.55, .55, 1, '#8fae4a'), (.72, .3, 1.5, '#6fae4a'), (.86, .68, .7, '#d9a55a')) for _ in range(16)]
    ho = holz('#8a5530', 'z'); dreh(x, y, z, [(0, 0), (.09, 0), (.08, .02), (.015, .04), (.012, .07), (0, .07)], ho, 20); kugel(x, y, z + .08 + r, r, WE_globus(m), fein=4, rot=(0, 22, 0)); rohr([(x + math.sin(a) * (r + .014), y, z + .08 + r + math.cos(a) * (r + .014)) for a in [math.radians(200 - 200 * i / 20) for i in range(21)]], .007, metall('#d9a93a', .3), 8)


def WE_globus(m):
    import welt as W
    def bau(nt, b):
        w = W._objkoord(nt, 1.9); n = W._rausch(nt, w, 1.1, 5., .55); f = W._misch(nt, W._spanne(nt, n, .50, .52, 0., 1.), '#3f8fc8', '#7fae4a'); f = W._misch(nt, W._spanne(nt, n, .58, .66, 0., 1.), f, '#d9b86a'); nt.links.new(f, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .3
    return W._neu_mat('globus', bau)


def ranzen(x, y, z=0, farbe='#d9342a', rot=0):
    with ort(x, y, z, rot): m = matt(farbe, .7, .10, 3); kasten(0, 0, 0, .30, .16, .34, m, .05, seg=3); kasten(0, -.088, .13, .28, .03, .22, matt(Z.dunkel(farbe, .15), .7, .1), .03, seg=3); kasten(0, -.095, .02, .22, .04, .10, matt(Z.hell(farbe, .12), .7, .1), .02); [kasten(u * .07, -.108, .10, .03, .012, .07, metall('#e9b23a', .3), .004) for u in (-1, 1)]; rohr([(-.05, .02, .33), (-.045, .02, .38), (.045, .02, .38), (.05, .02, .33)], .010, matt('#2a2540'), 8); kasten(0, -.105, .24, .10, .008, .03, matt('#ffe08a', .4), .003)


# ---------------------------------------------------------------- Gemaltes an der Wand
def _seekarte(g, w, k):
    g.clear(Z.farbe('#efe0b8')); R = random.Random(6); g.drawPath(Z.rechteck(w * .03, k * .04, w * .94, k * .92), Z.P('#8a6a3a', 1, w * .008)); g.save(); g.clipRect(skia.Rect.MakeXYWH(w * .045, k * .06, w * .91, k * .88)); g.drawPaint(Z.P('#a9cfd8')); [g.drawPath(Z.poly([(0, k * i / 9), (w, k * i / 9)], False), Z.P('#6a9ab0', .5, 1.5)) for i in range(10)]; [g.drawPath(Z.poly([(w * i / 12, 0), (w * i / 12, k)], False), Z.P('#6a9ab0', .5, 1.5)) for i in range(13)]
    for cx, cy, r in ((.10, .20, .24), (.90, .85, .30), (.62, .30, .08), (.35, .72, .06)): q = [(w * cx + math.cos(a) * w * r * (1 + .25 * math.sin(a * 5 + cx * 9) + .1 * math.sin(a * 11)), k * cy + math.sin(a) * w * r * .8 * (1 + .22 * math.sin(a * 4 + cy * 7))) for a in [2 * math.pi * i / 40 for i in range(40)]]; [g.drawPath(Z.kurve(q, True), Z.P(c, a_, b_)) for c, a_, b_ in (('#7fb4c4', .8, w * .03), ('#e6cf94', 1, None), ('#8a6a3a', 1, w * .004))]; [Z.text(g, str(R.randrange(4, 60)), w * R.uniform(.1, .9), k * R.uniform(.1, .95), k * .035, '#3f6a80', 'hand') for _ in range(26)]
    g.drawPath(Z.poly([(w * .30, k * .55), (w * .48, k * .42), (w * .70, k * .60)], False), Z.P('#c8352a', .9, w * .005)); cx, cy = w * .80, k * .24; [g.drawPath(Z.poly([(cx, cy), (cx + math.cos(a) * w * .07, cy + math.sin(a) * w * .07), (cx + math.cos(a + .3) * w * .018, cy + math.sin(a + .3) * w * .018)]), Z.P(c)) for i, a in enumerate([math.pi / 4 * j for j in range(8)]) for c in ('#8a3a2a' if i % 2 == 0 else '#d9b06a',)]; g.restore()


def _weltkarte(g, w, k):
    g.clear(Z.farbe('#a9d3e6')); g.drawPath(Z.rechteck(w * .012, k * .02, w * .976, k * .96), Z.P('#ffffff', 1, w * .012)); F = ('#e9b86a', '#8fbf6a', '#e88a6a', '#c9a4d9', '#f0d56a', '#7fc0a8')
    for i, (cx, cy, a, b, s) in enumerate(((.20, .30, .13, .17, 1), (.28, .68, .07, .19, 2), (.52, .27, .07, .10, 3), (.54, .56, .09, .18, 4), (.74, .30, .17, .17, 5), (.84, .72, .07, .08, 6), (.36, .12, .05, .06, 7))): q = [(w * (cx + a * math.cos(t) * (1 + .22 * math.sin(t * 3 + s) + .12 * math.sin(t * 7 + s))), k * (cy + b * math.sin(t) * (1 + .22 * math.sin(t * 2 + s) + .12 * math.sin(t * 5 + s)))) for t in [2 * math.pi * j / 44 for j in range(44)]]; g.drawPath(Z.kurve(q, True), Z.P(F[i % 6])); g.drawPath(Z.kurve(q, True), Z.P('#6a5a7a', .6, w * .003)); [g.drawPath(Z.poly([(w * (cx + a * .6 * math.cos(t)), k * (cy + b * .6 * math.sin(t))), (w * (cx - a * .5 * math.cos(t + .7)), k * (cy - b * .5 * math.sin(t + .7)))], False), Z.P('#6a5a7a', .35, w * .002)) for t in (.5, 1.7, 2.9)]


def _kinderbild(nr):
    def m(g, w, k):
        R = random.Random(nr); g.clear(Z.farbe(('#ffffff', '#fff6d8', '#eaf6ff', '#ffeef2')[nr % 4])); c = lambda: R.choice(('#d9342a', '#2f6fb8', '#e9b23a', '#3c8a6a', '#7a4a9a', '#e8704a'))
        if nr % 4 == 0: g.drawPath(Z.kreis(w * .78, k * .2, w * .1), Z.P('#ffc83a')); [g.drawPath(Z.poly([(w * .78 + math.cos(a) * w * .13, k * .2 + math.sin(a) * w * .13), (w * .78 + math.cos(a) * w * .18, k * .2 + math.sin(a) * w * .18)], False), Z.P('#ffc83a', 1, w * .015)) for a in [i * .785 for i in range(8)]]; g.drawPath(Z.rechteck(w * .18, k * .48, w * .42, k * .32), Z.P(c())); g.drawPath(Z.poly([(w * .12, k * .48), (w * .39, k * .26), (w * .66, k * .48)]), Z.P(c())); g.drawPath(Z.rechteck(0, k * .8, w, k * .2), Z.P('#7fbf4a'))
        elif nr % 4 == 1: [g.drawPath(Z.kreis(w * (.2 + .3 * i), k * .4, w * .09), Z.P(c(), 1, w * .02)) or g.drawPath(Z.poly([(w * (.2 + .3 * i), k * .49), (w * (.2 + .3 * i), k * .72), (w * (.13 + .3 * i), k * .88), (w * (.2 + .3 * i), k * .72), (w * (.27 + .3 * i), k * .88)], False), Z.P(c(), 1, w * .02)) for i in range(3)]
        elif nr % 4 == 2: [g.drawPath(Z.kreis(w * .5, k * .95, w * q), Z.P(f, 1, w * .055)) for q, f in ((.62, '#d9342a'), (.55, '#f2a02e'), (.48, '#f2d23a'), (.41, '#3c8a6a'), (.34, '#2f6fb8'))]
        else: g.drawPath(Z.kreis(w * .45, k * .5, w * .25, k * .18), Z.P(c())); g.drawPath(Z.poly([(w * .66, k * .5), (w * .88, k * .32), (w * .88, k * .68)]), Z.P(c())); g.drawPath(Z.kreis(w * .33, k * .45, w * .03), Z.P('#1a0a50')); [g.drawPath(Z.kreis(w * (.12 + .02 * i), k * (.36 - .1 * i), w * .025), Z.P('#2f6fb8', 1, w * .01)) for i in range(3)]
    return m


def _poster(titel, bg, fg='#ffffff', bildchen=None):
    def m(g, w, k): g.clear(Z.farbe(bg)); g.drawPath(Z.rechteck(w * .05, w * .05, w * .9, k - w * .1), Z.P(fg, .7, w * .012)); bildchen(g, w, k) if bildchen else [g.drawPath(Z.kreis(w * .5, k * .5, w * q), Z.P(fg, .25, w * .03)) for q in (.12, .2, .28)]; s = min(k * .13, w * .8 / max(.1, Z.breite(titel, 1, 'fett'))); Z.text(g, titel, w / 2, k * .90, s, fg, 'fett')
    return m


def karte(x, z, b=.9, h=.6, art='see', y=0): tafel(x, y - .02, z, b, h, _seekarte if art == 'see' else _weltkarte, ('karte', art), .014, '#c9b48a'); [zyl(x - b / 2 - .03, y - .025, z + u * h / 2, .014, b + .06, holz('#6b4226', 'x'), rot=(0, 90, 0), seg=12) for u in (-1, 1)]
def poster(x, z, b=.42, h=.6, titel='KINO', bg='#2f6fb8', y=0, bildchen=None): tafel(x, y - .010, z, b, h, _poster(titel, bg, bildchen=bildchen), ('poster', titel, bg), .006, '#ffffff')
def kinderbilder(x, z, n=5, b=1.6, y=0, seed=1):
    R = random.Random(seed)
    for i in range(n): px = x - b / 2 + b * (i + .5) / n; tafel(px, y - .008, z + R.uniform(-.05, .05), .25, .19, _kinderbild(i + seed), ('kb', i + seed), .004, '#ffffff'); kugel(px, y - .02, z + .08, .011, matt(('#d9342a', '#2f6fb8', '#e9b23a')[i % 3], .4), fein=1)


def pinnwand(x, z, b=1.0, h=.65, y=0, seed=1):
    """Korkwand mit Zetteln, Fotos, Reisszwecken."""
    def m(g, w, k):
        R = random.Random(seed); g.clear(Z.farbe('#c99a62')); [g.drawPath(Z.kreis(R.random() * w, R.random() * k, R.uniform(1, 4)), Z.P(R.choice(('#a8763e', '#e0b680', '#8a5a2a')), .6)) for _ in range(1600)]
        for i in range(10):
            px, py, a, c = w * (.13 + .185 * (i % 5) + R.uniform(-.02, .02)), k * (.27 + .46 * (i // 5) + R.uniform(-.04, .04)), R.uniform(-9, 9), R.choice(('#ffffff', '#fff3b0', '#ffd3dc', '#cfe8ff', '#d8f0c8')); q, e = w * R.uniform(.12, .16), k * R.uniform(.26, .36); g.save(); g.translate(px, py); g.rotate(a); g.drawPath(Z.rechteck(-q / 2 + 3, -e / 2 + 5, q, e), Z.P('#3a2010', .35, blur=4)); g.drawPath(Z.rechteck(-q / 2, -e / 2, q, e), Z.P(c)); [g.drawPath(Z.poly([(-q * .36, -e * .22 + j * e * .15), (q * R.uniform(.05, .36), -e * .22 + j * e * .15)], False), Z.P('#5a5a86', .8, k * .010)) for j in range(4)]; g.drawPath(Z.kreis(0, -e * .40, k * .022), Z.P(R.choice(('#d9342a', '#2f6fb8', '#3c8a6a')))); g.restore()
    tafel(x, y - .03, z, b, h, m, ('pinn', seed), .03, '#a8713e')


def poesie(x, z, zeilen, b=.5, h=.36, y=0, bg='#fbf4e2', fg='#5a3a2a', rahmen='#8a5530'):
    tafel(x, y - .03, z, b, h, lambda g, w, k: (g.clear(Z.farbe(bg)), g.drawPath(Z.rechteck(w * .05, w * .05, w * .9, k - w * .1), Z.P(fg, .5, w * .008)), [Z.text(g, t, w / 2, k * (.5 + (i - (len(zeilen) - 1) / 2) * .26) + k * .07, min(k * .22, w * .8 / max(.1, Z.breite(t, 1, 'hand'))), fg, 'hand') for i, t in enumerate(zeilen)]), ('poesie', zeilen), .03, rahmen)


def sturmfenster(x, z, b=1.04, h=.8, y=0, seed=1, regen=True):
    """Leuchtendes Bild einer Sturmsee mit Wolken, Wellen, Tropfen auf der Scheibe."""
    def m(g, w, k):
        R = random.Random(seed); g.drawPaint(Z.P('#fff', shader=Z.verlauf((0, 0), (0, k), [(0, '#1b2150', 1), (.45, '#39457f', 1), (.60, '#5a68a6', 1), (.61, '#2c3a78', 1), (1, '#141b4a', 1)])))
        for i in range(26): cx, cy, r = w * R.random(), k * R.uniform(-.05, .42), k * R.uniform(.08, .20); g.drawPath(Z.kreis(cx, cy, r * 1.7, r), Z.P(R.choice(('#2a3266', '#3a4684', '#4b5894')), .55, blur=k * .03)); g.drawPath(Z.kreis(cx - r * .2, cy - r * .3, r * 1.1, r * .5), Z.P('#6a78b4', .22, blur=k * .025))
        for j in range(7): y0 = k * (.62 + .058 * j); q = [(w * i / 14, y0 + math.sin(i * .9 + j * 2.1 + seed) * k * .013 * (1 + j * .5)) for i in range(15)]; g.drawPath(Z.kurve(q + [(w, k), (0, k)], True), Z.P(('#33427f', '#2b3a76', '#25336c', '#1f2b60', '#1a2454', '#161e4a', '#121840')[j])); [g.drawPath(Z.kurve(q[i:i + 3], False), Z.P('#aab8e8', .34, k * .006)) for i in range((j * 2) % 5, 12, 5)]
        if regen: [g.drawPath(Z.poly([(px, py), (px - w * .012, py + k * R.uniform(.04, .12))], False), Z.P('#cfd8ff', R.uniform(.12, .35), k * .005)) for px, py in [(w * R.random(), k * R.random()) for _ in range(70)]]; [(g.drawPath(Z.kreis(px, py, r), Z.P('#b8c6f4', .45)), g.drawPath(Z.kreis(px - r * .3, py - r * .3, r * .35), Z.P('#ffffff', .8))) for px, py, r in [(w * R.random(), k * R.random(), k * R.uniform(.004, .012)) for _ in range(90)]]
    flaeche(x, y, z + h / 2, b, h, bild(('sturm', seed), 832, 640, m, .25, .85))

"""Moebel und Geraete. x,y = Mitte, z = Unterkante, rot = Grad; Vorderseite zeigt zur Kamera (-y)."""
import math, random
from welt import *
import zeichnen as Z
from haeuser import tafel
from natur import topfpflanze


def tisch(x, y, z=0, b=1.5, t=.85, h=.62, farbe='#c98f52', rot=0, decke=None, rund_=False):
    with ort(x, y, z, rot):
        m, mz = holz(farbe, 'x'), holz(farbe, 'z')
        if rund_: zyl(0, 0, h - .05, b / 2, .05, m, seg=40); zyl(0, 0, 0, .05, h, mz); zyl(0, 0, 0, .3, .04, mz)
        else: kasten(0, 0, h - .055, b, t, .055, m, .018); kasten(0, 0, h - .13, b - .14, t - .14, .08, m, .008); [kasten(u * (b / 2 - .07), v * (t / 2 - .07), 0, .075, .075, h - .05, mz, .012) for u in (-1, 1) for v in (-1, 1)]
        if decke:                                                           # (Name, Malfunktion) oder (c1, c2) = Karo
            def malen(g, w, k):
                c1, c2 = decke; g.clear(Z.farbe('#fffaf0')); n = 8; [g.drawPath(Z.rechteck(i * w / n, 0, w / n / 2, k), Z.P(c1, .55)) for i in range(n)]; [g.drawPath(Z.rechteck(0, i * k / n, w, k / n / 2), Z.P(c1, .55)) for i in range(n)]
            q = bild(('decke', decke), 512, 512, malen if isinstance(decke[1], str) else decke[1], .9); flaeche(0, 0, h + .006, b + .06, t + .06, q, (0, 0, 0), (round(b / .5), max(1, round(t / .5)))); flaeche(0, -t / 2 - .032, h - .10, b + .06, .21, q, (90, 0, 0), (round(b / .5), .42)); [flaeche(u * (b / 2 + .032), 0, h - .10, t + .06, .21, q, (90, 0, u * 90), (max(1, round(t / .5)), .42)) for u in (-1, 1)]


def stuhl(x, y, z=0, rot=0, farbe='#b9763a', sitz='#e9b23a', h=.31):
    with ort(x, y, z, rot):
        m, mz = holz(farbe, 'x'), holz(farbe, 'z'); kasten(0, 0, h - .04, .44, .42, .045, m, .015); sitz and kasten(0, 0, h, .39, .37, .05, stoff(sitz), .022)
        for u in (-1, 1): kasten(u * .18, -.17, 0, .045, .045, h - .02, mz, .01); kasten(u * .18, .19, 0, .045, .045, h + .52, mz, .01, rot=(-4, 0, 0))
        [kasten(0, .205 + q * .02, h + .18 + q * .15, .36, .028, .085, m, .01, rot=(-4, 0, 0)) for q in range(3)]


def sofa(x, y, z=0, b=1.9, rot=0, farbe='#3f8f9a', kissen=('#f2b82e', '#e8704a')):
    with ort(x, y, z, rot):
        s, d = stoff(farbe), stoff(Z.dunkel(farbe, .12)); kasten(0, .05, .07, b, .8, .20, d, .06, seg=3); n = max(1, round((b - .4) / .75)); q = (b - .42) / n; [kasten(-b / 2 + .21 + q * (i + .5), -.03, .22, q - .02, .70, .16, s, .065, seg=3) for i in range(n)]; [kasten(-b / 2 + .21 + q * (i + .5), .30, .34, q - .02, .24, .46, s, .09, rot=(-9, 0, 0), seg=3) for i in range(n)]
        [kasten(u * (b / 2 - .11), .0, .07, .23, .82, .45, s, .09, seg=3) for u in (-1, 1)]; [zyl(u * (b / 2 - .15), v * .3 + .05, 0, .03, .11, holz('#6b4226', 'z')) for u in (-1, 1) for v in (-1, 1)]; [kasten(u * (b / 2 - .42), .12, .39, .36, .12, .34, stoff(c), .06, rot=(-16, u * 9, 0), seg=3) for u, c in zip((-1, 1), kissen)]


def sessel(x, y, z=0, rot=0, farbe='#d9822e'): sofa(x, y, z, 1.02, rot, farbe, ())


def teppich(x, y, z=0, b=2.2, t=1.5, c1='#c8452e', c2='#f0d9b0', muster='streifen', rund_=False):
    def m(g, w, h):
        g.clear(Z.farbe(c1)); n = 9
        if muster == 'streifen': [g.drawPath(Z.rechteck(i * w / n, 0, w / n * .5, h), Z.P(c2)) for i in range(n)]
        elif muster == 'karo': [g.drawPath(Z.rechteck(i * w / 8, j * h / 5, w / 8, h / 5), Z.P(c2 if (i * 7 + j * 3) % 4 else Z.mix(c1, c2, .5), .55)) for i in range(8) for j in range(5) if (i + j) % 2]
        else: [g.drawPath(Z.rechteck(w * q, h * q, w * (1 - 2 * q), h * (1 - 2 * q), 12), Z.P(c2, 1, w * .012)) for q in (.05, .09)]; [g.drawPath(Z.poly([(w * (i + .5) / 7, h * .30), (w * (i + .5) / 7 + w * .05, h * .5), (w * (i + .5) / 7, h * .7), (w * (i + .5) / 7 - w * .05, h * .5)]), Z.P(c2)) for i in range(7)]
    kasten(x, y, z, b, t, .012, stoff(c1), .005); flaeche(x, y, z + .0135, b - .02, t - .02, bild(('teppich', c1, c2, muster), 700, 470, m, .97), (0, 0, 0)); n = int(t / .06); [viele([(x + u * (b / 2 + .03), y - t / 2 + t * (i + .5) / n, z) for i in range(n)], lambda: kasten(0, 0, .002, .07, .018, .008, stoff(c2), 0)) for u in (-1, 1)] if muster != 'karo' else None


def bild_wand(x, y, z, b=.55, h=.42, motiv='berge', rahmen='#8a5530', rot=0, seed=1):
    """Gerahmtes Bild an der Wand; motiv = Name oder Malfunktion."""
    R = random.Random(seed + 3); po = lambda g, q, c, a=1.: g.drawPath(Z.poly(q), Z.P(c, a)); ov = lambda g, *q: g.drawPath(Z.kreis(*q[:-1]), Z.P(q[-1]))
    def himmel(g, w, k, o, u, bis): g.drawPaint(Z.P('#fff', shader=Z.verlauf((0, 0), (0, k * bis), [(0, o, 1), (1, u, 1)])))
    def wolken(g, w, k, O): [[ov(g, w * (x + dx * .06), k * (y - abs(1 - abs(dx)) * .035), k * .055, '#ffffff') for dx in (-1, -.5, 0, .5, 1)] for x, y in O]
    def striche(g, w, k, n=420): [g.drawPath(Z.poly([(x, y), (x + R.uniform(8, 34), y + R.uniform(-5, 5))], False), Z.P(R.choice(('#ffffff', '#3a2a5a')), .075, R.uniform(3, 8))) for x, y in [(R.random() * w, R.random() * k) for _ in range(n)]]
    def berge(g, w, k):
        himmel(g, w, k, '#7fc0ea', '#e6f3f4', .7); [ov(g, w * .80, k * .22, k * q, c) for q, c in ((.13, '#fff0b8'), (.09, '#ffd35a'))]; wolken(g, w, k, ((.22, .20), (.55, .12)))
        for q, c, d in (([(0, .70), (.12, .42), (.22, .52), (.36, .24), (.58, .70)], '#8aa0c0', '#6d86a8'), ([(.34, .74), (.50, .44), (.57, .50), (.70, .18), (.84, .46), (.90, .42), (1.0, .60), (1, .74)], '#6f8ab4', '#4f6a96')): po(g, [(w * a, k * b) for a, b in q], c); i = min(range(len(q)), key=lambda j: q[j][1]); a, b = q[i]; po(g, [(w * a, k * b), (w * (a + .16), k * .72), (w * (a + .02), k * .72), (w * (a + .03), k * (b + .22))], d); po(g, [(w * a, k * b), (w * (a - .055), k * (b + .13)), (w * (a - .02), k * (b + .10)), (w * (a + .01), k * (b + .15)), (w * (a + .055), k * (b + .13))], '#ffffff')
        g.drawPath(Z.kurve([(0, k * .70), (w * .3, k * .62), (w * .65, k * .72), (w, k * .64), (w, k * 1.1), (0, k * 1.1)], True), Z.P('#7fbf52')); g.drawPath(Z.kurve([(0, k * .84), (w * .4, k * .76), (w, k * .86), (w, k * 1.1), (0, k * 1.1)], True), Z.P('#5fa03e')); [po(g, [(w * x, k * (y - .16)), (w * x - k * .045, k * y), (w * x + k * .045, k * y)], '#2f6b3c') or po(g, [(w * x, k * (y - .20)), (w * x - k * .032, k * (y - .08)), (w * x + k * .032, k * (y - .08))], '#3f8048') for x, y in ((.07, .80), (.14, .84), (.22, .79), (.80, .82), (.88, .87), (.95, .81))]; [ov(g, w * R.random(), k * R.uniform(.88, .99), k * .010, R.choice(('#ffffff', '#ffd35a', '#e8604a'))) for _ in range(26)]; striche(g, w, k)
    def blume(g, w, k):
        himmel(g, w, k, '#fdf3d6', '#f3d9a4', 1.); g.drawPath(Z.rechteck(0, k * .80, w, k * .3), Z.P('#c98a5a')); [g.drawPath(Z.poly([(0, k * (.84 + .05 * i)), (w, k * (.83 + .05 * i))], False), Z.P('#a86a3a', .5, k * .006)) for i in range(4)]; ov(g, w * .5, k * .91, k * .20, k * .035, '#8a5a34')
        for x, y, r, c in ((.5, .32, 1., '#e8604a'), (.27, .46, .72, '#f2b82e'), (.74, .45, .74, '#7a6ad0')):
            g.drawPath(Z.kurve([(w * .5, k * .74), (w * (x + .5) / 2, k * (y + .74) / 2 + k * .04), (w * x, k * y)], False), Z.P('#4c8a34', 1, k * .022))
            for i in range(8): a = i * .785; g.save(); g.translate(w * x, k * y); g.rotate(math.degrees(a)); ov(g, k * .10 * r, 0, k * .072 * r, k * .046 * r, Z.dunkel(c, .16 if i % 2 else 0)); g.drawPath(Z.poly([(k * .05 * r, 0), (k * .15 * r, 0)], False), Z.P(Z.dunkel(c, .35), .5, k * .006)); g.restore()
            ov(g, w * x, k * y, k * .052 * r, '#8a5224'); [ov(g, w * x + math.cos(q * 2.4) * k * .034 * r, k * y + math.sin(q * 2.4) * k * .034 * r, k * .009, '#ffd24a') for q in range(9)]
        [po(g, [(w * .5, k * .66), (w * (.5 + d * .20), k * .56), (w * (.5 + d * .12), k * .68)], '#5fa03e') for d in (-1, 1)]; g.drawPath(Z.kurve([(w * .5 - k * .10, k * .62), (w * .5 - k * .15, k * .78), (w * .5 - k * .08, k * .91), (w * .5 + k * .08, k * .91), (w * .5 + k * .15, k * .78), (w * .5 + k * .10, k * .62)], True), Z.P('#fff', shader=Z.verlauf((w * .5 - k * .15, 0), (w * .5 + k * .15, 0), [(0, '#8fd0d8', 1), (.4, '#4fa0b0', 1), (1, '#2f6f86', 1)]))); [ov(g, w * .5 + d * k * .07, k * .78, k * .018, '#ffffff') for d in (-1, 0, 1)]; striche(g, w, k)
    def portraet(g, w, k):
        import puppe as PU; c = ['#e9c08a', '#a9c7d6', '#d7a9b8'][seed % 3]; himmel(g, w, k, Z.hell(c, .25), Z.dunkel(c, .18), 1.); [g.drawPath(Z.kurve([(w * x + math.cos(a) * k * .05, k * y + math.sin(a) * k * .07) for a in [i * .785 for i in range(8)]], True), Z.P(Z.dunkel(c, .12), .35, k * .012)) for x in (.08, .28, .5, .72, .92) for y in (.12, .36, .60, .84)]; striche(g, w, k, 200); g.translate(w / 2, k * 1.55); s = k * .58; g.scale(s, s); PU.zeichne(g, PU.figur(['mann', 'frau', 'alt', 'kind'][seed % 4], haar=['kurz', 'bob', 'dutt', 'zoepfe'][seed % 4], oben='hemd', obenfarbe=['#4a6fa8', '#c45a7a', '#5a8a6a'][seed % 3], beine=.3, mass=1), {}, PU.mimik('cool'))
    def boot(g, w, k):
        himmel(g, w, k, '#6fb8e0', '#fbe6c4', .6); ov(g, w * .2, k * .46, k * .12, '#fff0b8'); ov(g, w * .2, k * .46, k * .08, '#ffd35a'); wolken(g, w, k, ((.80, .18), (.42, .10))); g.drawPath(Z.kurve([(w * .55, k * .60), (w * .72, k * .50), (w * .86, k * .55), (w * 1.05, k * .47), (w * 1.05, k * .62)], True), Z.P('#7fa08c')); g.drawPath(Z.rechteck(0, k * .58, w, k * .5), Z.P('#fff', shader=Z.verlauf((0, k * .58), (0, k), [(0, '#5fb0c8', 1), (1, '#1f6a92', 1)]))); [g.drawPath(Z.kurve([(w * x, k * y), (w * (x + .035), k * (y - .014)), (w * (x + .07), k * y)], False), Z.P(R.choice(('#ffffff', '#bfe6ee', '#174f74')), .65, k * .010)) for x, y in [(R.uniform(-.05, 1), R.uniform(.62, .98)) for _ in range(46)]]
        g.drawPath(Z.kreis(w * .51, k * .77, w * .20, k * .03), Z.P('#123f60', .45)); po(g, [(w * .30, k * .62), (w * .73, k * .60), (w * .63, k * .75), (w * .37, k * .75)], '#c8402e'); po(g, [(w * .315, k * .645), (w * .715, k * .625), (w * .70, k * .655), (w * .33, k * .672)], '#ffffff'); po(g, [(w * .345, k * .71), (w * .655, k * .71), (w * .63, k * .75), (w * .37, k * .75)], '#8a2a22'); g.drawPath(Z.poly([(w * .5, k * .08), (w * .5, k * .62)], False), Z.P('#6b4226', 1, k * .016)); po(g, [(w * .515, k * .12), (w * .515, k * .57), (w * .74, k * .56)], '#fff8ea'); po(g, [(w * .515, k * .34), (w * .515, k * .57), (w * .74, k * .56), (w * .635, k * .37)], '#f0dfc0'); po(g, [(w * .485, k * .16), (w * .485, k * .57), (w * .32, k * .57)], '#e9b23a'); [g.drawPath(Z.poly([(w * .515, k * q), (w * (.515 + (q - .12) * .48), k * q)], False), Z.P('#c9a878', .7, k * .006)) for q in (.24, .36, .46)]; po(g, [(w * .5, k * .06), (w * .57, k * .09), (w * .5, k * .12)], '#d9342a'); striche(g, w, k)
    f = dict(berge=berge, blume=blume, portraet=portraet, boot=boot).get(motiv, motiv); tafel(x, y - .042, z, b, h, f, ('bildw', getattr(motiv, '__qualname__', motiv), seed), .035, rahmen, rot)


def uhr(x, y, z, r=.17, stunde=10, minute=10, farbe='#c8352a'):
    zyl(x, y, z, r, .05, matt(farbe, .4), rot=(90, 0, 0), seg=40, mitte=False); zyl(x, y - .045, z, r * .84, .012, matt('#fbf8f0', .5), rot=(90, 0, 0), seg=40); d = matt('#2c2350'); a1, a2 = math.radians(stunde * 30 + minute / 2), math.radians(minute * 6)
    for a, l, w in ((a1, .45, .022), (a2, .66, .016)): kasten(x + math.sin(a) * r * l / 2, y - .063, z + math.cos(a) * r * l / 2 - r * l / 2, w, .006, r * l, d, .003, rot=(0, math.degrees(a), 0))
    [kasten(x + math.sin(i * math.pi / 6) * r * .70, y - .06, z + math.cos(i * math.pi / 6) * r * .70 - .012, .012, .004, .024, d, 0) for i in range(12)]


BUCH = ['#c8352a', '#2f6fb8', '#e9b23a', '#3c8a6a', '#7a4a9a', '#e8704a', '#f0e4cc', '#1f3f6a', '#d9578a']


def buecher(x, y, z, b, h=.26, seed=1, t=.17):
    R = random.Random(seed); q = x - b / 2
    while q < x + b / 2 - .05: w = R.uniform(.025, .055); k = h * R.uniform(.7, 1); kasten(q + w / 2, y, z, w * .94, t, k, matt(R.choice(BUCH), .7, 0), .005, rot=(0, R.choice([0, 0, 0, 0, 7]), 0)); q += w; q += .10 if R.random() < .06 else 0


def regal(x, y, z=0, b=1.1, h=1.8, t=.3, rot=0, farbe='#8a5530', boeden=5, inhalt='buecher', seed=1):
    R = random.Random(seed)
    with ort(x, y, z, rot):
        m, mz = holz(farbe, 'x'), holz(farbe, 'z'); [kasten(u * (b / 2 - .02), 0, 0, .04, t, h, mz, .008) for u in (-1, 1)]; kasten(0, t / 2 - .012, 0, b - .04, .02, h, holz(Z.dunkel(farbe, .2), 'z'), 0); q = (h - .1) / boeden
        for i in range(boeden + 1):
            kasten(0, 0, .04 + i * q, b - .05, t, .035, m, .006)
            if i == boeden: break
            a = R.random()
            if inhalt == 'buecher' and a < .82: buecher(0, -.03, .075 + i * q, b - .12, min(.27, q - .08), seed * 10 + i)
            elif inhalt == 'geschirr': n = int(b / .2); [zyl(-b / 2 + b * (j + .5) / n, .02, .16 + i * q, .085, .018, matt(R.choice(['#f7f4ee', '#cfe0ea', '#f0dca8']), .3, 0), rot=(82, 0, 0), seg=24) for j in range(n)]; 
            elif inhalt == 'waren': n = int(b / .13); [kasten(-b / 2 + b * (j + .5) / n, -.03, .075 + i * q, b / n * .8, .16, min(q - .1, .2) * R.uniform(.7, 1), matt(['#d9342a', '#2f8f5a', '#e9b23a', '#2f6fb8', '#f0e4cc'][(i * 2 + j // 4) % 5], .5, 0), .012) for j in range(n)]
            else: [(kugel(-b * .25 + j * b * .25, -.02, .16 + i * q, .08, matt(R.choice(BUCH), .5)) if (i + j) % 2 else kasten(-b * .25 + j * b * .25, -.02, .075 + i * q, .16, .14, .14, matt(R.choice(BUCH), .7), .02)) for j in range(3)]


def schrank(x, y, z=0, b=1.2, h=1.95, t=.5, rot=0, farbe='#a8713e', offen=False):
    with ort(x, y, z, rot): kasten(0, 0, .06, b, t, h - .06, holz(farbe, 'z'), .02); kasten(0, 0, 0, b - .08, t - .06, .08, holz(Z.dunkel(farbe, .3), 'x')); kasten(0, 0, h, b + .06, t + .05, .05, holz(farbe, 'x'), .015); [(kasten(u * b / 4, -t / 2 - .01, .12, b / 2 - .03, .03, h - .2, holz(Z.hell(farbe, .06), 'z'), .012), kasten(u * b / 4, -t / 2 - .03, .28, b / 2 - .2, .012, h - .55, holz(farbe, 'z'), .01), kugel(u * .06, -t / 2 - .05, h * .48, .022, metall('#d9a93a'), fein=2)) for u in (-1, 1)]


def kommode(x, y, z=0, b=1., h=.75, t=.42, rot=0, farbe='#d9a566', zuege=3, front=None):
    with ort(x, y, z, rot): kasten(0, 0, .05, b, t, h - .05, holz(farbe, 'x'), .018); q = (h - .14) / zuege; [(kasten(0, -t / 2 - .006, .09 + i * q, b - .08, .025, q - .03, matt(front, .5, 0) if front else holz(Z.hell(farbe, .08), 'x'), .012), kasten(0, -t / 2 - .035, .09 + i * q + q * .42, .2, .02, .022, metall('#d9a93a', .3), .008)) for i in range(zuege)]; [kasten(u * (b / 2 - .06), v * (t / 2 - .06), 0, .05, .05, .06, holz(Z.dunkel(farbe, .3), 'z')) for u in (-1, 1) for v in (-1, 1)]


def bett(x, y, z=0, b=1.05, l=1.95, rot=0, farbe='#9a5f34', decke='#2f5fb8', muster='sterne', kissen='#f4f1ea'):
    """Kopfende hinten (+y)."""
    with ort(x, y, z, rot):
        m = holz(farbe, 'x'); kasten(0, l / 2, 0, b + .1, .07, .95, m, .03); kasten(0, -l / 2, 0, b + .1, .07, .55, m, .03); [kasten(u * (b / 2 + .02), 0, .18, .05, l, .2, holz(farbe, 'y'), .012) for u in (-1, 1)]; kasten(0, 0, .22, b - .02, l - .08, .22, matt('#f4f1ea', .9), .06, seg=3)
        d = stoff(decke); kasten(0, -.26, .36, b + .06, l * .70, .16, d, .07, seg=3); kasten(0, -.26 + l * .35, .42, b + .07, .26, .12, stoff(Z.hell(decke, .35)), .05, seg=3); kasten(0, l / 2 - .28, .42, b * .72, .40, .16, stoff(kissen), .075, rot=(14, 0, 0), seg=3); R = random.Random(3)
        if muster == 'sterne': [prisma([(.055 * (1 if k % 2 == 0 else .45) * math.sin(math.pi * k / 5), .055 * (1 if k % 2 == 0 else .45) * math.cos(math.pi * k / 5)) for k in range(10)], .004, matt('#f4e9b8', .8), R.uniform(-b * .42, b * .42), R.uniform(-l * .55, l * .12), .5205, (0, 0, R.uniform(0, 70)), 0, 'xy') for _ in range(16)]


def lampe_tisch(x, y, z=0, an=True, farbe='#2f8a9a', schirm='#fbe6bd', watt=26, h=.42):
    dreh(x, y, z, [(0, 0), (.075, 0), (.07, .02), (.03, .05), (.055, h * .28), (.05, h * .42), (.015, h * .52), (.012, h * .7), (0, h * .7)], matt(farbe, .35)); dreh(x, y, z + h * .52, [(.13, 0), (.085, h * .48), (.08, h * .48), (.125, 0)], leucht('#ffd79a', 2.2) if an else matt(schirm, .9)); an and lampe(x, y, z + h * .70, '#ffb765', watt, .08)


def lampe_steh(x, y, z=0, an=True, h=1.6, watt=45):
    zyl(x, y, z, .15, .03, matt('#2a2540', .5)); zyl(x, y, z, .014, h - .15, metall('#c9a24a', .3)); dreh(x, y, z + h - .32, [(.21, 0), (.13, .28), (.125, .28), (.205, 0)], leucht('#ffd79a', 1.9) if an else matt('#fbe6bd', .9)); an and lampe(x, y - .02, z + h - .15, '#ffb765', watt, .1)


def lampe_decke(x, y, z=2.6, an=False, farbe='#d9482e', h=.55, watt=50):
    zyl(x, y, z - h, .006, h, matt('#2a2540')); dreh(x, y, z - h - .18, [(.20, 0), (.17, .08), (.05, .19), (.02, .21), (0, .21)], matt(farbe, .4)); kugel(x, y, z - h - .13, .055, leucht('#ffe2a8', 9) if an else matt('#fff6df', .3)); an and lampe(x, y, z - h - .24, '#ffc27a', watt, .07)


def fernseher(x, y, z=0, b=1.5, h=.86, malen=None, name='tv', schrank_=True, rot=0, an=True):
    def meer(g, w, k):
        g.drawPaint(Z.P('#fff', shader=Z.verlauf((0, 0), (0, k), [(0, '#5fe0f2', 1), (.6, '#17a5d8', 1), (1, '#0f6fb0', 1)]))); R = random.Random(2)
        g.drawPath(Z.kurve([(0, k), (0, k * .80), (w * .3, k * .74), (w * .62, k * .83), (w, k * .76), (w, k)], True), Z.P('#f0d49a'))
        for i in range(11):                                                 # Korallen, Seegras, Fische
            px = w * (i + .5) / 11 + R.uniform(-20, 20); c = R.choice(['#ff7fa8', '#ff9a5a', '#c98af0', '#ffd24a']); hh = k * R.uniform(.16, .34)
            if i % 3 == 0: [g.drawPath(Z.kurve([(px + u * 16, k * .9), (px + u * 16 + 14, k * .9 - hh * .5), (px + u * 16 - 8, k * .9 - hh * (1.5 - .2 * abs(u)))], False), Z.P('#2f9a6a', 1, 13)) for u in (-1, 0, 1)]
            else: g.drawPath(Z.poly([(px, k * .9), (px, k * .9 - hh)], False), Z.P(c, 1, 24)); [g.drawPath(Z.kurve([(px, k * .9 - hh * q), (px + u * 34, k * .9 - hh * (q + .08)), (px + u * 40, k * .9 - hh * (q + .42))], False), Z.P(c, 1, 20)) for u, q in ((-1, .35), (1, .5))]
        for x, y, gr, c in ((.24, .30, 44, '#ff8a2a'), (.62, .22, 34, '#ffd24a'), (.76, .47, 50, '#ff5a7a')): x, y = w * x, k * y; g.drawPath(Z.plus(Z.kreis(x, y, gr, gr * .62), Z.poly([(x - gr * .8, y), (x - gr * 1.6, y - gr * .55), (x - gr * 1.6, y + gr * .55)])), Z.P(c)); g.drawPath(Z.rechteck(x - gr * .1, y - gr * .56, gr * .26, gr * 1.12, 6), Z.P('#ffffff', .9)); g.drawPath(Z.kreis(x + gr * .55, y - gr * .12, gr * .13), Z.P('#2a1a5a'))
        [g.drawPath(Z.kreis(w * q, k * r, 7 + 9 * r), Z.P('#ffffff', .55)) for q, r in ((.44, .2), (.46, .34), (.43, .45), (.9, .25), (.91, .4))]
    with ort(x, y, z, rot):
        if schrank_: kasten(0, .1, 0, b + .25, .42, .42, holz('#d9b080', 'x'), .02); [kasten(u * (b * .33), -.115, .07, b * .36, .02, .28, matt('#6fa0d0', .5), .012) for u in (-1, 1)]; [kasten(u * (b * .33), -.135, .2, .2, .02, .025, metall('#e9b23a'), .008) for u in (-1, 1)]
        q = .42 if schrank_ else 0; kasten(0, .1, q, .5, .22, .025, matt('#1c1830', .4), .01); kasten(0, .1, q, .1, .04, .14, matt('#1c1830', .4)); kasten(0, .1, q + .1, b, .05, h, matt('#17142a', .3), .015); flaeche(0, .072, q + .1 + h / 2, b - .05, h - .05, bild(('tv', name), 960, 540, malen or meer, .3, 1.1) if an else matt('#1a1a2e', .12))


# ---------------------------------------------------------------- Kueche
def kuehlschrank(x, y, z=0, rot=0, h=1.75, farbe='#f1f0ea', zettel=True):
    with ort(x, y, z, rot):
        m = matt(farbe, .35, 0); kasten(0, 0, .04, .68, .62, h - .04, m, .045, seg=3); kasten(0, -.325, .08, .66, .04, h * .60, m, .03, seg=3); kasten(0, -.325, h * .60 + .1, .66, .04, h * .40 - .13, m, .03, seg=3); [kasten(.25, -.375, q, .028, .035, .3, metall('#aab0bd', .3), .012) for q in (h * .36, h * .66)]
        if zettel:
            def zeichnung(g, w, k): g.clear(Z.farbe('#ffffff')); g.drawPath(Z.kreis(w * .75, k * .25, w * .1), Z.P('#ffc83a')); g.drawPath(Z.rechteck(w * .2, k * .5, w * .4, k * .32), Z.P('#e8604a')); g.drawPath(Z.poly([(w * .14, k * .5), (w * .4, k * .28), (w * .66, k * .5)]), Z.P('#8a4a2a')); g.drawPath(Z.rechteck(0, k * .82, w, k * .2), Z.P('#6fae4a'))
            def liste(g, w, k): g.clear(Z.farbe('#fff3c4')); [g.drawPath(Z.poly([(w * .15, k * (.2 + i * .13)), (w * (.6 + .2 * (i % 2)), k * (.2 + i * .13))], False), Z.P('#6b5aa0', 1, k * .025)) for i in range(6)]
            flaeche(-.12, -.348, h * .78, .2, .2, bild('kinderbild', 256, 256, zeichnung)); flaeche(-.16, -.348, h * .47, .16, .22, bild('zettel_liste', 200, 280, liste), (90, 4, 0)); [kugel(a, -.352, q, .014, matt(c, .4, 0), fein=1) for a, q, c in ((-.12, h * .78 + .09, '#d9342a'), (-.16, h * .47 + .10, '#2f8f5a'), (.05, h * .5, '#e9b23a'), (.08, h * .85, '#2f6fb8'))]


def kuechenzeile(x, y, z=0, b=2.4, farbe='#7fa08a', platte='#c9965c', ober=True, spuele=True, herd=True, rot=0, seed=1, kacheln='#f3efe6'):
    """Unterschraenke, Platte, Fliesenspiegel, Oberschraenke, Kleinkram. Rueckseite liegt an der Wand (y)."""
    R = random.Random(seed)
    with ort(x, y, z, rot):
        m = matt(farbe, .5, .03); d = matt(Z.hell(farbe, .06), .5, 0); n = max(2, round(b / .6)); q = b / n; ge = metall('#e9c06a', .3); kasten(0, -.28, .08, b, .56, .72, m, .01); kasten(0, -.26, 0, b, .5, .09, matt('#3a3350')); kasten(0, -.30, .80, b + .03, .64, .05, holz(platte, 'x'), .014); kasten(0, -.012, .85, b, .024, .6, ziegel(kacheln, Z.dunkel(kacheln, .03), '#c9c0b0', .2, .1, .008, .3, 'xz', .5, .25, .05, .02), 0)
        hi = n - 2 if herd else -1; si = 0 if spuele else -1
        for i in range(n):
            px = -b / 2 + q * (i + .5)
            if i == hi: kasten(px, -.565, .10, q - .03, .03, .68, matt('#2a2838', .3), .012); kasten(px, -.585, .18, q - .14, .012, .36, glas('#3a3550'), .01); kasten(px, -.60, .60, q - .16, .025, .025, metall(), .008); [zyl(px + (j - 1.5) * .1, -.582, .70, .02, .025, matt('#f1f0ea'), rot=(90, 0, 0), seg=14) for j in range(4)]; kasten(px, -.3, .85, q - .04, .5, .012, matt('#1c1a2a', .2), .005); [zyl(px + u * .12, -.3 + v * .12, .862, .075, .01, matt('#3a3448', .5), seg=24) for u in (-1, 1) for v in (-1, 1)]
            else: kasten(px, -.565, .11, q - .03, .025, .48, d, .012); kasten(px, -.565, .61, q - .03, .025, .16, d, .012); kasten(px, -.59, .52, .13, .018, .02, ge, .007); kasten(px, -.59, .69, .13, .018, .02, ge, .007)
        if si >= 0: px = -b / 2 + q * .75; kasten(px, -.3, .835, .48, .38, .025, metall('#cfd3db', .25), .03); kasten(px, -.3, .851, .40, .30, .005, matt('#6f7888', .4), .03); rohr([(px, -.1, .85), (px, -.1, 1.08), (px, -.13, 1.13), (px, -.2, 1.13), (px, -.23, 1.08)], .015, metall('#cfd3db', .2))
        if ober: [(kasten(-b / 2 + q * (i + .5), -.16, 1.45, q - .01, .32, .62, m, .01), kasten(-b / 2 + q * (i + .5), -.325, 1.47, q - .04, .02, .58, d, .012), kasten(-b / 2 + q * (i + .5) + (q * .32 if i % 2 == 0 else -q * .32), -.345, 1.52, .018, .018, .11, ge, .007)) for i in range(n) if i != hi]
        if ober and hi >= 0: px = -b / 2 + q * (hi + .5); kasten(px, -.2, 1.42, q - .04, .4, .10, metall('#d9d5cc', .4), .02); kasten(px, -.12, 1.5, .24, .22, .6, matt('#f1ece0'), .015)
        for i in range(int(b / .3)):
            a = R.random(); px = -b / 2 + .15 + i * .3
            if (hi >= 0 and abs(px + b / 2 - q * (hi + .5)) < q * .55) or (si >= 0 and px + b / 2 < q * 1.2): continue
            if a < .3: zyl(px, -.14, .85, .05, .17, matt(R.choice(['#e9b23a', '#d9542e', '#5f9fc0', '#f1ece0']), .4)); zyl(px, -.14, 1.02, .053, .02, holz('#b9803e', 'x'))
            elif a < .55: dreh(px, -.18, .85, [(0, 0), (.045, 0), (.045, .13), (.016, .18), (.016, .23), (0, .23)], matt(R.choice(['#4c8a4a', '#8a3a2a', '#d9b04a']), .2))
            elif a < .75: kasten(px, -.05, .85, .24, .02, .32, holz('#b9803e', 'z'), .03, rot=(-8, 0, 0))
        if hi >= 0: topf(-b / 2 + q * (hi + .5) - .12, -.18, .872)


def topf(x, y, z=0, r=.10, h=.12, farbe='#d9342a'): dreh(x, y, z, [(0, 0), (r * .94, 0), (r, .02), (r, h), (0, h)], matt(farbe, .3)); dreh(x, y, z + h, [(r * 1.03, 0), (r * .9, .025), (.02, .04), (.02, .06), (0, .06)], matt(farbe, .3)); [kasten(x + u * (r + .025), y, z + h * .7, .05, .03, .018, matt('#2a2540'), .007) for u in (-1, 1)]


# ---------------------------------------------------------------- Kleine Dinge im Raum
def obstschale(x, y, z=0): dreh(x, y, z, [(0, 0), (.06, 0), (.13, .06), (.135, .07), (.11, .055), (0, .02)], matt('#f0dca8', .4)); [kugel(x + a, y + b, z + .085 + q, .045, matt(c, .4)) for a, b, q, c in ((-.05, 0, 0, '#d9342a'), (.05, .02, 0, '#7ab648'), (0, -.05, .005, '#f2a02e'), (0, .03, .045, '#d9342a'))]
def tasse(x, y, z=0, farbe='#f2f0ea', voll='#5a3420'): dreh(x, y, z, [(0, 0), (.032, 0), (.042, .015), (.042, .085), (.037, .085), (.037, .07), (0, .07)], matt(farbe, .3)); zyl(x, y, z + .069, .036, .004, matt(voll, .2), rund=0); rohr([(x + .04, y, z + .068), (x + .066, y, z + .06), (x + .066, y, z + .035), (x + .04, y, z + .025)], .007, matt(farbe, .3))
def teller(x, y, z=0, farbe='#f7f5ef'): dreh(x, y, z, [(0, 0), (.07, 0), (.12, .018), (.12, .022), (.07, .008), (0, .008)], matt(farbe, .3))
def buch(x, y, z=0, rot=0, farbe='#c8352a', b=.17, t=.24, h=.035):
    with ort(x, y, z, rot): kasten(0, 0, .004, b - .012, t - .012, h - .008, matt('#f7f1df', .9), .002); kasten(0, 0, 0, b, t, .006, matt(farbe, .6), .002); kasten(0, 0, h - .006, b, t, .006, matt(farbe, .6), .002); kasten(-b / 2 + .004, 0, 0, .008, t, h, matt(farbe, .6), .003)
def wecker(x, y, z=0, farbe='#d9342a', stunde=7, minute=0): uhr(x, y, z + .10, .09, stunde, minute, farbe); [kugel(x + u * .05, y - .02, z + .195, .035, metall('#e9b23a', .25), (1, 1, .7)) for u in (-1, 1)]; [zyl(x + u * .05, y - .02, z, .01, .03, matt('#2a2540')) for u in (-1, 1)]
def kiste(x, y, z=0, b=.5, t=.4, h=.35, rot=0, farbe='#c9965c', offen=False):
    with ort(x, y, z, rot): kasten(0, 0, 0, b, t, h, matt(farbe, .9, .08, 3), .008); kasten(0, 0, 0, .07, t + .004, h + .003, matt(Z.hell(farbe, .25), .5, 0), 0); offen and [kasten(u * (b / 2 + .07), 0, h - .06, .16, t, .008, matt(Z.hell(farbe, .08), .9), .002, rot=(0, u * 35, 0)) for u in (-1, 1)]
def koffer(x, y, z=0, rot=0, farbe='#8a4a2a', b=.62, t=.2, h=.42):
    with ort(x, y, z, rot): kasten(0, 0, 0, b, t, h, matt(farbe, .55, .06, 3), .035, seg=3); [kasten(u * b * .28, 0, 0, .05, t + .012, h + .01, matt(Z.dunkel(farbe, .3), .6), .01) for u in (-1, 1)]; rohr([(-.08, 0, h), (-.075, 0, h + .05), (.075, 0, h + .05), (.08, 0, h)], .014, matt('#2a2540')); [kasten(u * b * .28, -t / 2 - .01, h * .62, .06, .02, .05, metall('#e9b23a', .3), .006) for u in (-1, 1)]
def ball(x, y, z=0, r=.12, farbe='#e8702a', streifen=True): kugel(x, y, z + r, r, matt(farbe, .6)); streifen and [rohr([(x + math.cos(a) * r * math.cos(p) * 1.004, y + math.sin(a) * r * math.cos(p) * 1.004, z + r + math.sin(p) * r * 1.004) for a in [i * math.pi / 12 for i in range(25)]], .004, matt('#2c2350')) for p in (0,)] and rohr([(x + math.cos(a) * r * 1.004, y, z + r + math.sin(a) * r * 1.004) for a in [i * math.pi / 12 for i in range(25)]], .004, matt('#2c2350'))
def eimer(x, y, z=0, farbe='#4f8fc0', r=.14, h=.26): dreh(x, y, z, [(0, 0), (r * .75, 0), (r, h), (r * 1.06, h), (r * 1.06, h - .02), (r * .94, h - .02), (r * .7, .02), (0, .02)], matt(farbe, .4)); rohr([(x - r, y, z + h - .02), (x - r * .8, y - .02, z + h + .1), (x, y - .03, z + h + .15), (x + r * .8, y - .02, z + h + .1), (x + r, y, z + h - .02)], .007, metall())
def staffelei_tafel(x, y, z, b=2.6, h=1.1, malen=None, name='tafel'):
    def leer(g, w, k): g.clear(Z.farbe('#2f5d4e')); [Z.text(g, s, w * (.2 + .3 * i), k * (.35 + .2 * (i % 2)), k * .13, '#f2f5ee', 'hand') for i, s in enumerate(('a² + b²', '7 × 8 = 56', 'Hausaufgabe'))]
    def kreide(g, w, k):                                                      # Schrift, darunter gewischter Kreidestaub: nie eine glatte gruene Flaeche
        R = random.Random(5); (malen or leer)(g, w, k); [g.drawPath(Z.kurve([(x, y), (x + R.uniform(60, 160), y + R.uniform(-26, 26)), (x + R.uniform(180, 380), y + R.uniform(-40, 40))], False), Z.P('#dfeee0', R.uniform(.025, .060), k * R.uniform(.05, .14), blur=6)) for x, y in [(R.uniform(-.1, .9) * w, R.random() * k) for _ in range(30)]]; [g.drawPath(Z.kreis(R.random() * w, R.random() * k, R.uniform(.6, 1.8)), Z.P('#ffffff', .22)) for _ in range(500)]; [g.drawPath(Z.poly([(x, y), (x + R.uniform(-30, 30), y + R.uniform(-14, 14))], False), Z.P('#16382c', .25, 1.4)) for x, y in [(R.random() * w, R.random() * k) for _ in range(60)]]; g.drawPath(Z.rechteck(0, k * .94, w, k * .08), Z.P('#f2f5ee', .16, blur=9))
    tafel(x, y - .055, z + h / 2, b, h, kreide, ('tafel', name), .05, '#a8713e'); kasten(x, y - .06, z - .05, b, .1, .03, holz('#a8713e', 'x')); [kasten(x - .4 + i * .15, y - .07, z - .02, .07, .018, .018, matt(c, .9), .006) for i, c in enumerate(('#ffffff', '#ffe08a', '#ffffff'))]

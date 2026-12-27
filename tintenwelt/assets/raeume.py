"""Fertige Innenraeume. Rueckwand bei y = 0, Kamera steht bei y < 0. raum() ist die Huelle, darunter eingerichtete Zimmer."""
import math, random
from welt import *
import zeichnen as Z
from moebel import *
from haeuser import tafel, schriftzug, WEISS
from natur import topfpflanze, busch, baum, gras
import detail as D
import deko as DE
from detail import topf as blumentopf


def tapete(c, muster=None, c2='#e8704a'):
    """Wandmaterial. muster: None = feines Damastmuster Ton in Ton, 'glatt' = Putz, 'punkte', 'blumen', 'streifen', 'sterne', 'rauten'. Jede Tapete hat Bahnen, Papierfaser und ein zweites kleines Muster."""
    if muster == 'glatt': return putz(c, .06, schmutz=.35)
    def m(g, w, h):
        R = random.Random(5); g.clear(Z.farbe(c)); du, he = Z.dunkel(c, .07), Z.hell(c, .22)
        for i in range(8): g.drawPath(Z.rechteck(i * w / 8, 0, w / 16, h), Z.P(he, .20)); g.drawPath(Z.poly([(i * w / 8, 0), (i * w / 8, h)], False), Z.P(du, .55, w * .0022))
        def rosette(x, y, r, f, a): [g.drawPath(Z.kurve([(x, y), (x + math.cos(k - .35) * r * .7, y + math.sin(k - .35) * r * .7), (x + math.cos(k) * r, y + math.sin(k) * r), (x + math.cos(k + .35) * r * .7, y + math.sin(k + .35) * r * .7)], True), Z.P(f, a)) for k in [math.pi / 4 * j for j in range(8)]]; g.drawPath(Z.kreis(x, y, r * .22), Z.P(f, min(1, a * 1.6)))
        if muster == 'streifen': [(g.drawPath(Z.rechteck(i * w / 4, 0, w / 8, h), Z.P(c2, .38)), g.drawPath(Z.poly([(i * w / 4 + w * .1875, 0), (i * w / 4 + w * .1875, h)], False), Z.P(c2, .5, w * .004)), [rosette(i * w / 4 + w * .1875, h * (j + .5) / 4, w * .026, Z.dunkel(c2, .12), .55) for j in range(4)], [rosette(i * w / 4 + w * .0625, h * j / 4, w * .034, he, .5) for j in range(5)]) for i in range(4)]
        for i in range(-1, 5):
            for j in range(4):
                x, y = (i + .5 + .5 * (j % 2)) * w / 4, (j + .5) * h / 4
                if muster is None: rosette(x, y, w * .075, du, .42); rosette(x + w / 8, y, w * .030, du, .30)
                elif muster == 'punkte': g.drawPath(Z.kreis(x, y, w * .024), Z.P(c2, .75)); g.drawPath(Z.kreis(x - w * .006, y - w * .006, w * .010), Z.P('#ffffff', .35)); [g.drawPath(Z.kreis(x + a * w / 8, y + b * h / 8, w * .008), Z.P(c2, .45)) for a, b in ((1, 0), (.5, 1), (-.5, 1))]
                elif muster == 'blumen': [g.drawPath(Z.kurve([(x, y), (x + a * w * .03, y + w * .035), (x + a * w * .012, y + w * .075)], False), Z.P('#7a9a5a', .65, w * .005)) for a in (-1, 1)]; [g.drawPath(Z.kreis(x + a * w * .030, y + w * .045, w * .014, w * .008), Z.P('#7a9a5a', .7)) for a in (-1, 1)]; [g.drawPath(Z.kreis(x + math.cos(k * 1.257) * w * .022, y + math.sin(k * 1.257) * w * .022, w * .016), Z.P(c2, .82)) for k in range(5)]; g.drawPath(Z.kreis(x, y, w * .012), Z.P('#ffe08a')); [g.drawPath(Z.kreis(x + w / 8 + math.cos(k * 1.257) * w * .009, y + math.sin(k * 1.257) * w * .009, w * .007), Z.P(c2, .5)) for k in range(5)]
                elif muster == 'rauten': g.drawPath(Z.poly([(x, y - h * .10), (x + w * .08, y), (x, y + h * .10), (x - w * .08, y)]), Z.P(c2, .30)); g.drawPath(Z.poly([(x, y - h * .06), (x + w * .045, y), (x, y + h * .06), (x - w * .045, y)]), Z.P(c2, .5, w * .005)); g.drawPath(Z.kreis(x, y, w * .008), Z.P(c2, .7))
                elif muster == 'sterne': st = lambda x, y, r, a: g.drawPath(Z.poly([(x + r * (1 if k % 2 == 0 else .42) * math.sin(math.pi * k / 5), y - r * (1 if k % 2 == 0 else .42) * math.cos(math.pi * k / 5)) for k in range(10)]), Z.P(c2, a)); st(x, y, w * .032, .65); st(x + w * .11, y + h * .06, w * .012, .5); g.drawPath(Z.kreis(x - w * .07, y + h * .09, w * .005), Z.P(c2, .5))
        [g.drawPath(Z.poly([(x, y), (x + R.uniform(-9, 9), y + R.uniform(-9, 9))], False), Z.P(R.choice((du, he)), .28, 1.2)) for x, y in [(R.random() * w, R.random() * h) for _ in range(900)]]
    return bild(('tapete', c, muster, c2), 1024, 1024, m, .92)


def taefer(c, b=.125):
    """Holzverkleidung: senkrechte Bretter mit Nut, jedes mit eigenem Ton."""
    return ziegel(Z.hell(c, .05), Z.dunkel(c, .05), Z.dunkel(c, .42), b, 6., .010, .6, 'xz', 0, .55, .3, .06, .13)


def wand(x0, x1, z0, z1, mat, y=0, loch=None, d=.14, kachel=1.0):
    """Wandstueck in x-Richtung mit einem Loch (x0,x1,z0,z1) fuer Fenster oder Tuer. Bildmaterial braucht Flaechen mit UV."""
    def st(a, b, c, e):
        if b - a < .01 or e - c < .01: return
        if mat.name.startswith("('bild'"): kasten((a + b) / 2, y + d / 2 + .004, c, b - a, d, e - c, matt('#e9dcc4'), 0); flaeche((a + b) / 2, y, (c + e) / 2, b - a, e - c, mat, (90, 0, 0), ((b - a) / kachel, (e - c) / kachel))
        else: kasten((a + b) / 2, y + d / 2, c, b - a, d, e - c, mat, 0)
    if not loch: st(x0, x1, z0, z1); return
    a, b, c, e = loch; st(x0, max(a, x0), z0, z1); st(min(b, x1), x1, z0, z1)
    if e > z0 and c < z1: st(max(a, x0), min(b, x1), z0, max(c, z0)); st(max(a, x0), min(b, x1), min(e, z1), z1)
    else: st(max(a, x0), min(b, x1), z0, z1)


def raum(b=5., t=4.2, h=2.7, unten='#7f9c86', oben='#f0ddb4', boden=None, leiste=.95, fenster=None, fenster_links=None, fenster_rechts=None, tuer=None, muster=None, muster_farbe='#e8704a', rail='#f7f0e0', aussen=True, decke=True):
    """Huelle: zweifarbige Wand mit Leiste, Sockel, Boden. fenster = (x, z, b, h) in der Rueckwand; fenster_links/rechts = (y, z, b, h) fuer Sonnenflecken."""
    kasten(0, -t / 2 + .1, -.1, b + .4, t + 3.4, .1, boden or dielen(), 0); mu, mo = taefer(unten), tapete(oben, muster, muster_farbe); rl = matt(rail, .55, 0)
    def seite(x0, x1, loch):
        wand(x0, x1, 0, leiste, mu, 0, loch); wand(x0, x1, leiste, h, mo, 0, loch)
        for z0, hh, d in ((leiste - .03, .07, .045), (leiste + .035, .022, .062), (0, .12, .03), (.12, .025, .02), (h - .07, .07, .05), (h - .105, .03, .03)):
            if loch and loch[2] < z0 + hh and loch[3] > z0: [kasten((p + q) / 2, -d / 2, z0, q - p, d, hh, rl, .01) for p, q in ((x0, loch[0]), (loch[1], x1)) if q - p > .02]
            else: kasten((x0 + x1) / 2, -d / 2, z0, x1 - x0, d, hh, rl, .01)
    def fen(x, z, fb, fh):
        w = matt(WEISS, .5, 0); [kasten(x + u * (fb / 2 - .03), .05, z, .06, .1, fh, w, .01) for u in (-1, 1)]; [kasten(x, .05, z + q, fb, .1, .06, w, .01) for q in (0, fh - .06)]; kasten(x, .05, z, .045, .05, fh, w, .008); kasten(x, .05, z + fh * .62, fb, .05, .04, w, .008); kasten(x, -.07, z - .04, fb + .2, .24, .045, w, .012); [kasten(x + u * (fb / 2 + .04), -.02, z - .02, .09, .05, fh + .06, w, .012) for u in (-1, 1)]; kasten(x, -.02, z + fh, fb + .17, .05, .1, w, .012)
    rueck = None
    if fenster: x, z, fb, fh = fenster; rueck = (x - fb / 2, x + fb / 2, z, z + fh)
    if tuer and tuer[0] == 'offen': rueck = (tuer[1] - .48, tuer[1] + .48, 0, 2.08)
    seite(-b / 2, b / 2, rueck); fenster and fen(*fenster)
    if aussen and fenster: x, z, fb, fh = fenster; kasten(x, 9, -1, 40, .1, 1.2, gras(), 0); busch(x - .5, 3.0, 0, .55, seed=2); busch(x + .8, 3.6, 0, .6, seed=4); baum(x + 1.4, 6, 0, 3.6, seed=3)
    for u, f in ((-1, fenster_links), (1, fenster_rechts)):
        with ort(u * b / 2, 0, 0, 90 if u < 0 else -90):                     # Seitenwand laeuft nach vorn
            l = None
            if f: q = (-f[0]) if u < 0 else f[0]; q = f[0] if u < 0 else -f[0]; l = (q - f[2] / 2, q + f[2] / 2, f[1], f[1] + f[3])
            seite(-t, 0, l) if u < 0 else seite(0, t, l); f and fen(q, f[1], f[2], f[3])
    if decke: o = kasten(0, -t / 2, h, b + .3, t + .3, .08, matt('#f4ead8', .9), 0); o.visible_shadow = False; o.visible_diffuse = False
    if tuer and tuer[0] != 'offen': tuer_innen(tuer[0], tuer[1], -.045)


def tuer_innen(farbe='#f1e8d6', x=0, y=0, z=0, offen=0, b=.88, h=2.05, rot=0):
    with ort(x, y, z, rot):
        w = matt(WEISS, .5, 0); [kasten(u * (b / 2 + .05), -.02, 0, .1, .07, h + .08, w, .012) for u in (-1, 1)]; kasten(0, -.025, h, b + .24, .085, .12, w, .012)
        with ort(-b / 2, -.02, 0, -offen): kasten(b / 2, 0, 0, b, .05, h, matt(farbe, .5, .02), .01); [kasten(b / 2, -.03, q, b * .62, .015, k, matt(Z.dunkel(farbe, .08), .5, 0), .02) for q, k in ((.2, .62), (1.0, .82))]; kugel(b * .87, -.07, .98, .032, metall('#d9a93a', .3), fein=2)


def vorhang(x, z, b=.35, h=1.5, farbe='#c8452e', y=-.08): [zyl(x - b / 2 + b * (i + .5) / 6, y - .02 * (i % 2), z, b / 9, h, stoff(farbe), seg=12, rund=.02) for i in range(6)]
def gardinenstange(x, z, b, y=-.08): zyl(x - b / 2, y, z, .013, b, holz('#6b4226', 'x'), rot=(0, 90, 0), seg=12); [kugel(x + u * b / 2, y, z, .03, holz('#6b4226'), fein=2) for u in (-1, 1)]


# ---------------------------------------------------------------- eingerichtete Zimmer
def kueche(nacht=False, unten='#6f9a86', oben='#f3dfb2'):
    raum(5.4, 4.2, 2.7, unten, oben, karo('#c9603a', '#f0e2c8', .42, .3), fenster=(-.9, 1.12, 1.25, 1.05), fenster_rechts=(-1.5, .95, 1.2, 1.2)); kuechenzeile(-1.05, 0, 0, 3.0, '#5f8f7a', ober=False); kasten(-2.35, -.16, 1.45, .5, .32, .75, matt('#5f8f7a', .5), .012); gardinenstange(-.9, 2.3, 1.8); [vorhang(-.9 + u * .72, 1.55, .36, .74, '#d9542e') for u in (-1, 1)]
    kuehlschrank(1.0, -.36); regal(2.0, -.18, 1.35, .95, .85, .22, 0, '#a8713e', 2, 'geschirr'); kommode(2.0, -.24, 0, .95, .8, .42, 0, '#a8713e'); obstschale(1.85, -.24, .8); topfpflanze(2.3, -.24, .8, .42, '#f1ece0', 3); uhr(1.62, -.01, 2.3, .16); tisch(.7, -1.75, 0, 1.55, .85, .62, decke=('#d9342a', '#ffffff')); stuhl(-.15, -1.55, 0, 90); stuhl(1.55, -1.6, 0, -90); teller(.45, -1.75, .63); tasse(.95, -1.85, .63, '#5f9fc0'); lampe_decke(.7, -1.75, 2.7, nacht)


def durchblick(x=0, breite=1.9, tiefe=2.4, h=2.7, wandfarbe='#6fa39a', art='kueche', nacht=False):
    """Was man durch eine offene Tuer sieht: eigener Raum mit Fliesen, Schrank und Licht (04, 14 0:04)."""
    kasten(x, .14 + tiefe / 2, -.1, breite + 1, tiefe, .1, karo('#c9603a', '#f0e2c8', .3), 0); kasten(x, .14 + tiefe, 0, breite + 1.2, .1, h, tapete(wandfarbe, 'glatt'), 0); [kasten(x + u * breite / 2, .14 + tiefe / 2, 0, .1, tiefe, h, putz(wandfarbe), 0) for u in (-1, 1)]; kasten(x, .14 + tiefe / 2, h, breite + 1, tiefe, .08, matt('#f4ead8'), 0)
    if art == 'kueche': kuehlschrank(x - breite * .20, tiefe - .25); kasten(x + breite * .26, tiefe - .18, 0, breite * .45, .5, .85, holz('#d9b080', 'x'), .02); D.glaeser(x + breite * .26, tiefe - .28, .85, breite * .36, 3); DE.wandregal(x + breite * .24, 1.45, .6, inhalt=('glas', 'topf'), seed=4, y=tiefe + .13)
    else: DE.wandregal(x, 1.5, .8, seed=6, y=tiefe + .13); schrank(x + .2, tiefe - .2, 0, .8, 1.2, .4)
    lampe(x, .14 + tiefe * .45, 2.2, '#ffc27a' if nacht else '#fff0d6', 26 if nacht else 34, .2)


def wohnzimmer(nacht=False, unten='#d9822e', oben='#f2d9a0', malen=None, voll=True):
    raum(5.8, 4.4, 2.7, unten, oben, dielen(), fenster_rechts=(-1.7, .85, 1.5, 1.4), muster='blumen', muster_farbe='#e8704a', tuer=('offen', -1.98) if voll else None); fernseher(-.72, -.34, 0, 1.45, .86, malen); teppich(-.6, -2.0, 0, 2.6, 1.7, '#c8452e', '#f0b48a', 'karo'); tisch(-.5, -2.15, 0, 1.0, .6, .36, '#d9a566'); sofa(1.7, -.62, 0, 1.75, -8, '#2f8f8a'); topfpflanze(.45, -.42, 0, 1.25, '#c8452e', 2); bild_wand(1.7, 0, 1.75, .75, .52, 'berge', '#2f6fb8'); bild_wand(.92, 0, 1.95, .30, .38, 'portraet', '#8a5530', seed=1); lampe_steh(2.62, -.5, 0, nacht)
    if voll:
        durchblick(-1.98, nacht=nacht); w = matt(WEISS, .5); [kasten(-1.98 + u * .53, -.02, 0, .10, .07, 2.14, w, .012) for u in (-1, 1)]; kasten(-1.98, -.025, 2.08, 1.2, .085, .12, w, .012)
        bild_wand(2.36, 0, 1.92, .30, .38, 'blume', '#c8352a'); bild_wand(2.36, 0, 1.48, .30, .24, 'boot', '#e9b23a'); DE.wandregal(-.72, 1.88, 1.25, inhalt=('buch', 'topf', 'kugel', 'buch', 'boot'), seed=5); DE.lichterkette((-1.36, -.03, 2.52), (2.85, -.03, 2.52), 26, .10, nacht); DE.steckdose(.18); kabel_((.0, -.3, .30), (.18, -.02, .32))
        buch(-.78, -2.15, .36, 14, '#2f6fb8'); buch(-.77, -2.14, .395, -6, '#e9b23a', .15, .21); tasse(-.30, -2.22, .36, '#e0402f'); obstschale(-.52, -2.05, .36); DE.korb(.62, -.95, 0, .17, .22, 'zeitung'); [kasten(.45 + a, -1.55 + b, 0, .09, .09, .09, matt(c, .5, .1, 5), .012, rot=(0, 0, r)) for a, b, c, r in ((0, 0, '#d9342a', 12), (.13, -.04, '#2f6fb8', 40), (.05, .11, '#e9b23a', -15))]; kasten(2.55, -1.25, 0, .42, .42, .42, holz('#b9793e', 'x'), .02); D.topf(2.55, -1.25, .42, .10, .16, '#2f7f86', 'blumen', 7, ('#e94f8a', '#ffffff')); buecher(-1.30, -.30, .42, .001, .1) if False else None


def kabel_(p0, p1): D.kabel(p0, p1, .04, .006)


def kinderzimmer(nacht=False, unten='#5a62b8', oben='#e9c9a8'):
    raum(4.8, 4.2, 2.6, unten, oben, dielen('#b9793e', '#a0622e'), fenster=(-.2, 1.0, 1.15, 1.15), muster='sterne', muster_farbe='#ffffff' if not nacht else '#ffe08a'); bett(1.55, -1.05, 0, 1.05, 1.95, 0); regal(-1.75, -.17, 0, 1.05, 1.5, .3, 0, '#a8713e', 4, 'buecher'); kommode(.62, -.22, 0, .45, .5, .38, 0, '#a8713e', 2, '#e9b23a'); lampe_tisch(.62, -.22, .5, nacht); teppich(-.5, -1.9, 0, 1.9, 1.3, '#2f6fb8', '#f4e9b8', 'rahmen'); ball(-1.5, -1.2, 0, .13); gardinenstange(-.2, 2.28, 1.7); [vorhang(-.2 + u * .74, .95, .32, 1.34, '#2f4fa8') for u in (-1, 1)]
    def fisch(g, w, k): g.clear(Z.farbe('#1f3f7a')); g.drawPath(Z.kreis(w * .47, k * .5, w * .22, k * .2), Z.P('#cfe0f2')); g.drawPath(Z.poly([(w * .66, k * .5), (w * .85, k * .32), (w * .85, k * .68)]), Z.P('#cfe0f2')); g.drawPath(Z.kreis(w * .34, k * .45, w * .025), Z.P('#1f3f7a'))
    bild_wand(1.6, 0, 1.75, .7, .5, fisch, '#f1e8d6'); [kugel(-2.0 + .28 * i, -.17, 1.62, .09, matt(c, .5)) for i, c in enumerate(('#d9342a', '#e9b23a', '#3c8a6a'))]


def klassenzimmer(malen=None, name='tafel', voll=True):
    raum(7.4, 5.6, 2.9, '#6fa39a', '#f4e8c8', dielen('#c99a5a', '#b88646'), fenster_links=(-1.6, .9, 1.7, 1.5)); staffelei_tafel(0, -.03, 1.0, 3.0, 1.15, malen, name); uhr(2.2, -.01, 2.35, .19, 9, 40); bild_wand(2.6, 0, 1.6, .5, .65, 'boot', '#c8352a'); regal(3.1, -.2, 0, .9, 1.25, .32, 0, '#b9793e', 3); tisch(1.9, -.95, 0, 1.4, .65, .74, '#a8713e'); buch(1.6, -.95, .74, 12); obstschale(2.3, -.95, .74); topfpflanze(-3.25, -.45, 0, 1.0)
    for r in range(2):
        for i in range(3): x = -1.9 + i * 1.9; tisch(x, -2.6 - r * 1.35, 0, 1.15, .55, .62, '#d9b080'); stuhl(x, -2.6 - r * 1.35 + .02 - .55, 0, 180, '#4f7fa8', None, .40); buch(x - .3, -2.6 - r * 1.35, .62, 8, BUCH[(i + r) % 6])
    if voll:
        DE.karte(-2.42, 1.78, 1.25, .80, 'welt'); DE.kinderbilder(0, 2.42, 9, 2.9); DE.girlande((-3.6, -.05, 2.78), (3.6, -.05, 2.78), 30, .14); DE.globus(3.1, -.2, 1.25); D.topf(3.42, -.2, 1.25, .08, .12, '#f1ece0', 'busch', 3); DE.heizkoerper(-2.35, .16, 1.0); DE.schalter(1.72, 1.10); DE.steckdose(1.95); kasten(1.72, -.05, .42, .0001, .1, .0001, matt('#fff'), 0); buch(1.72, -.86, .74, -20, '#2f6fb8'); [zyl(2.02 + k * .018, -.98 + .01 * (k % 2), .74, .006, .17, matt(c, .5), seg=8) for k, c in enumerate(('#d9342a', '#2f6fb8', '#e9b23a', '#3c8a6a'))]; zyl(2.045, -.975, .74, .045, .10, matt('#4f8fc0', .4, .1), seg=20); kasten(1.95, -.80, .74, .30, .22, .03, matt('#ffffff', .9, .12, 8), .004); eimer(-1.72, -.35, 0, '#4f8fc0', .12, .24)
        for r in range(2):
            for i in range(3): x = -1.9 + i * 1.9; yy = -2.6 - r * 1.35; DE.ranzen(x + .72, yy + .05, 0, ('#d9342a', '#2f6fb8', '#3c8a6a', '#e9b23a', '#7a4a9a', '#e8704a')[i + 3 * r], 14 - 9 * i); kasten(x + .22, yy + .05, .62, .21, .28, .008, matt('#ffffff', .9, .12, 8), 0, rot=(0, 0, -7)); [kasten(x + .22 + .015 * k, yy + .02 - .05 * k, .629, .13, .007, .001, matt('#7a86b0'), 0, rot=(0, 0, -7)) for k in range(3)]; kasten(x + .02, yy + .1, .62, .19, .055, .04, matt(('#e87aa0', '#5f9fc0', '#8fbf6a')[(i + r) % 3], .6, .1), .018); zyl(x + .40, yy - .10, .627, .006, .16, matt('#f2b82e', .5), rot=(0, 90, 30), seg=8)


def flur(farbe_tuer='#c8352a', nacht=False, voll=True):
    raum(4.2, 4.4, 2.7, '#8fae96', '#f3e6c4', dielen('#a86a35', '#935a2b'), tuer=(farbe_tuer, .2)); kommode(-1.35, -.24, 0, .9, .78, .4, 0, '#a8713e'); topfpflanze(-1.6, -.24, .78, .45, '#f1ece0', 4); bild_wand(-1.3, 0, 1.75, .5, .4, 'portraet', seed=2); bild_wand(-.75, 0, 1.95, .28, .34, 'blume', '#c8352a'); teppich(.2, -.75, 0, 1.1, .7, '#8a5a34', '#d9b080', 'rahmen'); kasten(1.45, -.03, 1.6, .9, .04, .1, holz('#8a5530', 'x'), .015); [(kasten(1.12 + i * .22, -.08, 1.58, .03, .08, .03, metall('#d9a93a')), kasten(1.12 + i * .22, -.13, .82 + .1 * i, .2, .1, .76 - .1 * i, stoff(c), .04)) for i, c in enumerate(('#2f4f8a', '#d9822e', '#8a3a4a'))]; lampe_decke(.1, -1.4, 2.7, nacht, '#e9b23a', .35)
    if voll:
        t = matt(Z.dunkel(farbe_tuer, .18), .5, .08); g = metall('#d9a93a', .3); x = .2; [kasten(x + u * .20, -.082, q, .24, .012, k, t, .012) for u in (-1, 1) for q, k in ((.30, .42), (1.10, .62))]; [kasten(x + u * .20, -.092, q + .05, .15, .010, k - .10, matt(Z.hell(farbe_tuer, .08), .5, .08), .010) for u in (-1, 1) for q, k in ((.30, .42), (1.10, .62))]; kasten(x, -.088, .94, .24, .012, .055, g, .008); kasten(x, -.086, .02, .80, .010, .16, g, .004); zyl(x, -.088, 1.60, .022, .012, g, rot=(90, 0, 0), seg=16); kasten(x + .33, -.085, .90, .055, .010, .20, g, .008); [kasten(x - .43, -.06, q, .03, .05, .11, g, .004) for q in (.25, 1.0, 1.75)]
        def kranz(): D.krone([(math.cos(a) * .15, 0, math.sin(a) * .15, .055) for a in [i * .628 for i in range(10)]], .8, .035, seed=3, farben=('#4c8a34', '#3c7a30', '#6fa848')); D.bluete([(math.cos(a) * .15, -.06, math.sin(a) * .15) for a in [i * .9 for i in range(7)]], .032, 2, (('#d92e2a', '#ffd24a'), ('#ffffff', '#ffd24a')), False)
        with ort(x, -.11, 1.72): kranz()
        DE.wandregal(1.45, 1.86, .95, inhalt=('kugel', 'buch', 'topf', 'glas'), seed=9); DE.spiegel(-1.86, 1.42, .30, .46) if False else None; bild_wand(-1.80, 0, 1.92, .24, .30, 'boot', '#2f6fb8'); bild_wand(-.76, 0, 1.55, .26, .20, 'berge', '#e9b23a'); DE.poesie(x, 2.42, ('Willkommen',), .62, .20); DE.schuhe(1.10, -.30, 0, '#2f6fb8', 8); DE.schuhe(1.36, -.32, 0, '#8a4a2a', -6); DE.schuhe(1.60, -.28, 0, '#d9342a', 14); DE.schirmstaender(1.92, -.28); DE.schalter(-.50, 1.10); DE.steckdose(-.50); buch(-1.22, -.24, .78, 8, '#2f6fb8'); kasten(-1.24, -.22, .815, .13, .09, .004, matt('#ffffff', .9), 0, rot=(0, 0, 20)); dreh(-1.42, -.30, .78, [(0, 0), (.05, 0), (.075, .03), (.07, .035), (0, .012)], matt('#e9b23a', .35), 20); DE.lichterkette((-2.05, -.04, 2.48), (-.42, -.04, 2.48), 12, .08, nacht); kasten(.2, -2.15, .001, 1.0, 1.6, .008, stoff('#a8482a'), .004); flaeche(.2, -2.15, .0105, .96, 1.56, bild(('laeufer',), 512, 832, _laeufer, .97), (0, 0, 0))


def _laeufer(g, w, k):
    """Teppichlaeufer mit Orientmuster."""
    g.clear(Z.farbe('#a8382a')); [g.drawPath(Z.rechteck(w * q, w * q, w * (1 - 2 * q), k - 2 * w * q), Z.P(c, 1, w * d)) for q, c, d in ((.03, '#f0d9a0', .02), (.07, '#1f3f6a', .045), (.12, '#f0d9a0', .012))]; R = random.Random(2)
    for j in range(5):
        y = k * (j + .5) / 5
        for q, c in ((.30, '#1f3f6a'), (.24, '#e9b86a'), (.17, '#a8382a'), (.10, '#f0e2c0'), (.05, '#2f7f6a')): g.drawPath(Z.poly([(w * (.5 - q), y), (w * .5, y - k * q * .30), (w * (.5 + q), y), (w * .5, y + k * q * .30)]), Z.P(c))
        [g.drawPath(Z.kreis(w * u, y + k * .10, w * .035), Z.P(c)) for u, c in ((.2, '#e9b86a'), (.8, '#e9b86a'), (.5, '#f0e2c0'))]
    [g.drawPath(Z.poly([(0, y), (w, y)], False), Z.P('#000000', .06, 1.5)) for y in range(0, int(k), 5)]


def supermarkt():
    kasten(0, 0, -.1, 16, 16, .1, karo('#efeae0', '#dcd6ca', .6, .12), 0); wand(-8, 8, 0, 3.4, putz('#e9f0e4'), 3.2)
    for i, x in enumerate((-3.6, -1.2, 1.2, 3.6)):
        for j in range(3): regal(x, 2.2 - j * 1.1, 0, 1.08, 1.75, .5, 90 if x < 0 else -90, '#e9e6de', 4, 'waren', i * 5 + j)
        tafel(x, 2.4, 2.75, .9, .38, schriftzug(str(i + 1) + '  ' + ('Obst', 'Brot', 'Milch', 'Nudeln')[i], '#2f8f5a'), ('gang', i), .04, '#1f6f42')
    [kasten(x, 0, 3.2, .16, 5, .05, leucht('#ffffff', 2.5), 0) for x in (-2.4, 0, 2.4)]

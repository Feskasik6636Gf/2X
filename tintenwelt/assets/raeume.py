"""Fertige Innenraeume. Rueckwand bei y = 0, Kamera steht bei y < 0. raum() ist die Huelle, darunter eingerichtete Zimmer."""
import math, random
from welt import *
import zeichnen as Z
from moebel import *
from haeuser import tafel, schriftzug, WEISS
from natur import topfpflanze, busch, baum, gras


def tapete(c, muster=None, c2='#e8704a'):
    """Wandmaterial. muster: None, 'punkte', 'blumen', 'streifen', 'sterne', 'rauten'."""
    if not muster: return putz(c, .05)
    def m(g, w, h):
        g.clear(Z.farbe(c)); R = random.Random(5)
        if muster == 'streifen': [g.drawPath(Z.rechteck(i * w / 4, 0, w / 8, h), Z.P(c2, .35)) for i in range(4)]; return
        for i in range(4):
            for j in range(4):
                x, y = (i + .5 + .5 * (j % 2)) * w / 4 % w, (j + .5) * h / 4
                if muster == 'punkte': g.drawPath(Z.kreis(x, y, w * .022), Z.P(c2, .7))
                elif muster == 'blumen': [g.drawPath(Z.kreis(x + math.cos(k * 1.257) * w * .022, y + math.sin(k * 1.257) * w * .022, w * .015), Z.P(c2, .75)) for k in range(5)]; g.drawPath(Z.kreis(x, y, w * .012), Z.P('#ffe08a'))
                elif muster == 'rauten': g.drawPath(Z.poly([(x, y - h * .09), (x + w * .07, y), (x, y + h * .09), (x - w * .07, y)]), Z.P(c2, .30))
                elif muster == 'sterne': g.drawPath(Z.poly([(x + w * .03 * (1 if k % 2 == 0 else .42) * math.sin(math.pi * k / 5), y - w * .03 * (1 if k % 2 == 0 else .42) * math.cos(math.pi * k / 5)) for k in range(10)]), Z.P(c2, .6))
    return bild(('tapete', c, muster, c2), 512, 512, m, .92)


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
    kasten(0, -t / 2 + .1, -.1, b + .4, t + 3.4, .1, boden or dielen(), 0); mu, mo = putz(unten, .04), tapete(oben, muster, muster_farbe); rl = matt(rail, .55, 0)
    def seite(x0, x1, loch):
        wand(x0, x1, 0, leiste, mu, 0, loch); wand(x0, x1, leiste, h, mo, 0, loch)
        for z0, hh, d in ((leiste - .03, .07, .045), (0, .12, .03), (h - .07, .07, .05)):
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


def wohnzimmer(nacht=False, unten='#d9822e', oben='#f2d9a0', malen=None):
    raum(5.8, 4.4, 2.7, unten, oben, dielen(), fenster_rechts=(-1.7, .85, 1.5, 1.4), muster='blumen', muster_farbe='#e8704a'); fernseher(-1.0, -.34, 0, 1.6, .92, malen); teppich(-.6, -2.0, 0, 2.6, 1.7, '#c8452e', '#f0b48a', 'karo'); tisch(-.5, -2.15, 0, 1.0, .6, .36, '#d9a566'); sofa(1.7, -.62, 0, 1.75, -8, '#2f8f8a'); topfpflanze(.45, -.42, 0, 1.25, '#c8452e', 2); bild_wand(1.7, 0, 1.75, .75, .52, 'berge', '#2f6fb8'); bild_wand(.75, 0, 1.95, .34, .42, 'portraet', '#8a5530', seed=1); regal(-2.45, -.18, 0, .8, 1.9, .3, 0, '#8a5530'); lampe_steh(2.62, -.5, 0, nacht)


def kinderzimmer(nacht=False, unten='#5a62b8', oben='#e9c9a8'):
    raum(4.8, 4.2, 2.6, unten, oben, dielen('#b9793e', '#a0622e'), fenster=(-.2, 1.0, 1.15, 1.15), muster='sterne', muster_farbe='#ffffff' if not nacht else '#ffe08a'); bett(1.55, -1.05, 0, 1.05, 1.95, 0); regal(-1.75, -.17, 0, 1.05, 1.5, .3, 0, '#a8713e', 4, 'buecher'); kommode(.62, -.22, 0, .45, .5, .38, 0, '#a8713e', 2, '#e9b23a'); lampe_tisch(.62, -.22, .5, nacht); teppich(-.5, -1.9, 0, 1.9, 1.3, '#2f6fb8', '#f4e9b8', 'rahmen'); ball(-1.5, -1.2, 0, .13); gardinenstange(-.2, 2.28, 1.7); [vorhang(-.2 + u * .74, .95, .32, 1.34, '#2f4fa8') for u in (-1, 1)]
    def fisch(g, w, k): g.clear(Z.farbe('#1f3f7a')); g.drawPath(Z.kreis(w * .47, k * .5, w * .22, k * .2), Z.P('#cfe0f2')); g.drawPath(Z.poly([(w * .66, k * .5), (w * .85, k * .32), (w * .85, k * .68)]), Z.P('#cfe0f2')); g.drawPath(Z.kreis(w * .34, k * .45, w * .025), Z.P('#1f3f7a'))
    bild_wand(1.6, 0, 1.75, .7, .5, fisch, '#f1e8d6'); [kugel(-2.0 + .28 * i, -.17, 1.62, .09, matt(c, .5)) for i, c in enumerate(('#d9342a', '#e9b23a', '#3c8a6a'))]


def klassenzimmer(malen=None, name='tafel'):
    raum(7.4, 5.6, 2.9, '#6fa39a', '#f4e8c8', dielen('#c99a5a', '#b88646'), fenster_links=(-1.6, .9, 1.7, 1.5)); staffelei_tafel(0, -.03, 1.0, 3.0, 1.15, malen, name); uhr(2.2, -.01, 2.35, .19, 9, 40); bild_wand(-2.45, 0, 1.8, .9, .62, 'berge', '#8a5530'); bild_wand(2.6, 0, 1.6, .5, .65, 'boot', '#c8352a'); regal(3.1, -.2, 0, .9, 1.25, .32, 0, '#b9793e', 3); tisch(1.9, -.95, 0, 1.4, .65, .74, '#a8713e'); buch(1.6, -.95, .74, 12); obstschale(2.3, -.95, .74); topfpflanze(-3.25, -.45, 0, 1.0)
    for r in range(2):
        for i in range(3): x = -1.9 + i * 1.9; tisch(x, -2.6 - r * 1.35, 0, 1.15, .55, .62, '#d9b080'); stuhl(x, -2.6 - r * 1.35 + .02 - .55, 0, 180, '#4f7fa8', None, .40); buch(x - .3, -2.6 - r * 1.35, .62, 8, BUCH[(i + r) % 6])


def flur(farbe_tuer='#c8352a', nacht=False):
    raum(4.2, 4.4, 2.7, '#8fae96', '#f3e6c4', dielen('#a86a35', '#935a2b'), tuer=(farbe_tuer, .2)); kommode(-1.35, -.24, 0, .9, .78, .4, 0, '#a8713e'); topfpflanze(-1.6, -.24, .78, .45, '#f1ece0', 4); bild_wand(-1.3, 0, 1.75, .5, .4, 'portraet', seed=2); bild_wand(-.75, 0, 1.95, .28, .34, 'blume', '#c8352a'); teppich(.2, -.75, 0, 1.1, .7, '#8a5a34', '#d9b080', 'rahmen'); kasten(1.45, -.03, 1.6, .9, .04, .1, holz('#8a5530', 'x'), .015); [(kasten(1.12 + i * .22, -.08, 1.58, .03, .08, .03, metall('#d9a93a')), kasten(1.12 + i * .22, -.13, .82 + .1 * i, .2, .1, .76 - .1 * i, stoff(c), .04)) for i, c in enumerate(('#2f4f8a', '#d9822e', '#8a3a4a'))]; lampe_decke(.1, -1.4, 2.7, nacht, '#e9b23a', .35)


def supermarkt():
    kasten(0, 0, -.1, 16, 16, .1, karo('#efeae0', '#dcd6ca', .6, .12), 0); wand(-8, 8, 0, 3.4, putz('#e9f0e4'), 3.2)
    for i, x in enumerate((-3.6, -1.2, 1.2, 3.6)):
        for j in range(3): regal(x, 2.2 - j * 1.1, 0, 1.08, 1.75, .5, 90 if x < 0 else -90, '#e9e6de', 4, 'waren', i * 5 + j)
        tafel(x, 2.4, 2.75, .9, .38, schriftzug(str(i + 1) + '  ' + ('Obst', 'Brot', 'Milch', 'Nudeln')[i], '#2f8f5a'), ('gang', i), .04, '#1f6f42')
    [kasten(x, 0, 3.2, .16, 5, .05, leucht('#ffffff', 2.5), 0) for x in (-2.4, 0, 2.4)]

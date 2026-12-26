"""Flache Dinge mit Tintenkontur, passend zur Figur. Jede Funktion gibt fn(g) zurueck, gemalt um den Griffpunkt (0,0), aufrecht, Einheit H.
In die Hand:   sp.ding(t, 'r', tasse())     Vor beide Haende: sp.vor(t, paket())     Frei in die Welt: Akteur(ding, x, y, z)"""
import math, random, skia
from zeichnen import *

D = .016                                                                   # Konturstaerke der Dinge


def ding(fn): fn.aufrecht = True; return fn
def haelt(fn): fn.aufrecht = False; return fn                               # dreht sich mit der Hand (Stift, Hammer)
def _glanz(g, p, a=.35): in_form(g, p, lambda: (lambda b: g.drawPath(poly([(b.left() + b.width() * .12, b.top()), (b.left() + b.width() * .30, b.top()), (b.left() + b.width() * .18, b.bottom()), (b.left(), b.bottom())]), P('#fff', a)))(p.getBounds()))
def _schatten(g, p, c, d=.28): in_form(g, p, lambda: (lambda b: g.drawPath(rechteck(b.right() - b.width() * .22, b.top() - .1, b.width() * .4, b.height() + .2), P(dunkel(c, d), .75)))(p.getBounds()))
def _k(g, p, c, lw=D, glanz=.0): tinte(g, p, P(c), lw); _schatten(g, p, c); glanz and _glanz(g, p, glanz)


def handy(bild=None, farbe='#2b2747', schirm='#7fd4ff', von_hinten=False):
    @ding
    def f(g):
        p = rechteck(-.10, -.27, .20, .37, .035); tinte(g, p, P(farbe), D)
        if von_hinten: g.drawPath(rechteck(-.075, -.245, .06, .06, .015), P(hell(farbe, .25))); g.drawPath(kreis(-.045, -.215, .018), P('#11101f')); return
        q = rechteck(-.082, -.245, .164, .32, .02); g.drawPath(q, P(schirm)); bild and in_form(g, q, lambda: (g.save(), g.translate(0, -.085), g.scale(.164, .164), bild(g), g.restore())); _glanz(g, q, .25)
    return f


def papier(txt='', b=.42, h=.52, farbe='#fffdf4', fg='#3a2a7a', font='hand', linien=True, bild=None, gr=None, rot=0, kopf=None, griff=None):
    """griff='unten': die Hand haelt den unteren Rand, die Schrift bleibt frei."""
    zeilen = txt.split('\n') if txt else []
    @ding
    def f(g):
        g.save(); g.rotate(rot); griff == 'unten' and g.translate(0, -h * .38 - .02); p = rechteck(-b / 2, -h * .62, b, h, .012); tinte(g, p, P(farbe), D)
        def innen():
            if kopf: g.drawPath(rechteck(-b / 2, -h * .62, b, h * .2), P(kopf))
            if not zeilen and linien: [strich(g, [(-b * .38, -h * .5 + i * h * .115), (b * (.38 if i % 3 != 2 else .1), -h * .5 + i * h * .115)], .012, '#8d86b8', .8) for i in range(1 if not bild else 5, 8)]
            if bild: g.save(); g.translate(0, -h * .22); g.scale(b, b); bild(g); g.restore()
            n = len(zeilen)
            for i, z in enumerate(zeilen): s = gr or min(h * .7 / max(1, n), b * .82 / max(.3, breite(z, 1, font))); text(g, z, 0, -h * (.12 if griff != 'unten' else .20) + (i - (n - 1) / 2) * s * 1.05 + s * .33, s, fg, font)
        in_form(g, p, innen); g.restore()
    return f


def brief(farbe='#fff8e8', siegel='#d9342a', offen=False):
    @ding
    def f(g): p = rechteck(-.22, -.24, .44, .29, .012); _k(g, p, farbe); (tinte(g, poly([(-.22, -.24), (0, -.44), (.22, -.24)]), P(hell(farbe, .4)), D) if offen else None); strich(g, [(-.22, -.24), (0, -.07), (.22, -.24)], .013, weich=False); siegel and tinte(g, kreis(0, -.08, .035), P(siegel), .01)
    return f


def buch(farbe='#c8352a', titel='', offen=False):
    @ding
    def f(g):
        if offen: tinte(g, poly([(-.30, -.30), (0, -.25), (.30, -.30), (.30, .06), (0, .11), (-.30, .06)]), P(farbe), D); [tinte(g, poly([(0, -.24), (u * .275, -.29), (u * .275, .035), (0, .085)]), P('#fffaf0'), .010) for u in (-1, 1)]; [strich(g, [(u * .04, -.18 + i * .045), (u * .24, -.215 + i * .045)], .008, '#8d86b8', .8) for u in (-1, 1) for i in range(5)]; return
        p = rechteck(-.17, -.32, .34, .44, .02); _k(g, p, farbe); g.drawPath(rechteck(-.17, -.32, .045, .44), P(dunkel(farbe, .3))); g.drawPath(rechteck(-.10, -.27, .22, .13, .01), P('#fff2cf')); titel and text(g, titel, .01, -.185, min(.075, .20 / max(.1, breite(titel, 1))), TINTE)
    return f


def stift(farbe='#f2b82e', art='blei'):
    @haelt
    def f(g): g.save(); g.rotate(-60); tinte(g, rechteck(-.26, -.022, .36, .044, .006), P(farbe), .012); tinte(g, poly([(-.26, -.022), (-.32, 0), (-.26, .022)]), P('#f3d9ae'), .012); g.drawPath(kreis(-.313, 0, .012), P(TINTE)); tinte(g, rechteck(.10, -.022, .035, .044, .008), P('#ef7f9a'), .012); g.restore()
    return f


def tasse(farbe='#e8604a', dampf=False, muster=None):
    @ding
    def f(g):
        g.drawPath(kreis(.10, -.02, .055, .06), P(TINTE, 1, .055)); g.drawPath(kreis(.10, -.02, .055, .06), P(farbe, 1, .026)); p = rund([(-.10, -.13), (.10, -.13), (.085, .10), (-.085, .10)], .025); _k(g, p, farbe); tinte(g, kreis(0, -.13, .10, .025), P('#5a3420'), .012); muster and text(g, muster, 0, .03, .10, '#fff')
        if dampf: [strich(g, [(-.04 + u * .08, -.18), (-.06 + u * .08, -.24), (-.02 + u * .08, -.30), (-.05 + u * .08, -.36)], .014, '#ffffff', .75) for u in (0, 1)]
    return f


def glas(farbe='#7fd4ff', voll=.7, strohhalm=False):
    @ding
    def f(g):
        strohhalm and (g.drawPath(poly([(.02, .02), (.07, -.34), (.15, -.38)], False), P(TINTE, 1, .042)), g.drawPath(poly([(.02, .02), (.07, -.34), (.15, -.38)], False), P('#ff5a6e', 1, .022))); p = rund([(-.09, -.19), (.09, -.19), (.07, .11), (-.07, .11)], .012); tinte(g, p, P('#eaf6fb', .75), D); in_form(g, p, lambda: g.drawPath(rechteck(-.2, .11 - .30 * voll, .4, .4), P(farbe, .9))); _glanz(g, p, .55)
    return f


def flasche(farbe='#3f8a5a', etikett='', deckel='#d9342a', kindlich=False):
    @ding
    def f(g):
        p = rund([(-.035, -.36), (.035, -.36), (.04, -.24), (.09, -.15), (.09, .12), (-.09, .12), (-.09, -.15), (-.04, -.24)], .02); _k(g, p, farbe, glanz=.4); tinte(g, rechteck(-.042, -.39, .084, .05, .01), P(deckel), .012); q = rechteck(-.09, -.10, .18, .14); in_form(g, p, lambda: g.drawPath(q, P('#fff6df'))); etikett and text(g, etikett, 0, -.01, min(.07, .16 / max(.1, breite(etikett, 1))), TINTE)
    return f


def brot(art='toast'):
    @ding
    def f(g):
        if art == 'baguette': p = kapsel((-.10, .12), (.14, -.42), .10); _k(g, p, '#d99a45'); in_form(g, p, lambda: [strich(g, [(-.10 + i * .055, .03 - i * .12), (.01 + i * .055, .0 - i * .12)], .018, '#f3cf8e') for i in range(5)])
        elif art == 'broetchen': _k(g, kreis(0, -.06, .14, .10), '#d99a45'); strich(g, [(-.07, -.09), (0, -.12), (.07, -.09)], .02, '#f3cf8e')
        elif art == 'brezel': [g.drawPath(kurve([(-.10, .06), (-.02, -.06), (.12, -.10), (.13, -.21), (.02, -.21), (0, -.12), (-.02, -.21), (-.13, -.21), (-.12, -.10), (.02, -.06), (.10, .06)]), P(c, 1, w)) for c, w in ((TINTE, .088), ('#b5662a', .056))]; [g.drawPath(kreis(x, y, .008), P('#fff')) for x, y in ((-.12, -.17), (.12, -.17), (.0, -.09), (.08, -.10), (-.08, -.09))]
        else: p = rund([(-.13, -.22), (.13, -.22), (.13, .06), (-.13, .06)], .05); _k(g, p, '#c98a45'); g.drawPath(rund([(-.10, -.19), (.10, -.19), (.10, .03), (-.10, .03)], .04), P('#f6dba6'))
    return f


def apfel(farbe='#d9342a'):
    @ding
    def f(g): p = plus(kreis(-.045, -.06, .085, .10), kreis(.045, -.06, .085, .10)); _k(g, p, farbe); g.drawPath(kreis(-.065, -.10, .022, .035), P('#fff', .7)); strich(g, [(0, -.14), (.01, -.20)], .018); tinte(g, kapsel((.02, -.18), (.075, -.205), .035, .02), P('#6fae35'), .010)
    return f


def pizza():
    @ding
    def f(g): p = rund([(-.15, -.22), (.15, -.22), (0, .12)], .02); tinte(g, p, P('#f6c552'), D); in_form(g, p, lambda: [g.drawPath(kreis(x, y, .035), P('#d9422e')) for x, y in ((-.05, -.13), (.06, -.12), (.0, -.03))]); tinte(g, kapsel((-.15, -.23), (.15, -.23), .055), P('#d9963f'), D)
    return f


def eis(farben=('#ff8fb0', '#fff0c2')):
    @ding
    def f(g): tinte(g, poly([(-.07, -.06), (.07, -.06), (0, .16)]), P('#d99a45'), D); [tinte(g, kreis(0, -.11 - i * .10, .085 - i * .008), P(c), D) for i, c in enumerate(farben)]
    return f


def schluessel(farbe='#f2b82e'):
    @ding
    def f(g): p = plus(minus(kreis(0, -.10, .075), kreis(0, -.10, .032)), rechteck(-.018, -.04, .036, .20), rechteck(0, .08, .06, .028), rechteck(0, .125, .05, .028)); tinte(g, p, P(farbe), .013)
    return f


def lupe():
    @haelt
    def f(g): g.save(); g.rotate(-20); g.drawPath(poly([(-.06, 0), (.12, 0)], False), P(TINTE, 1, .072)); g.drawPath(poly([(-.06, 0), (.12, 0)], False), P('#8a4a2a', 1, .042)); tinte(g, kreis(.27, 0, .16), P('#e9b23a'), D); g.drawPath(kreis(.27, 0, .125), P('#d6f1fb')); g.drawPath(kreis(.23, -.05, .03, .05), P('#fff', .8)); g.restore()
    return f


def geld(wert='50', farbe='#e8a86a', n=3):
    @ding
    def f(g): [(g.save(), g.rotate(-14 + i * 13), tinte(g, rechteck(-.18, -.27, .36, .19, .012), P(mix(farbe, '#ffffff', .1 * i)), .013), g.drawPath(kreis(0, -.175, .055), P('#fff', .45)), text(g, wert, 0, -.15, .085, TINTE), g.restore()) for i in range(n)]
    return f


def muenze(wert='1', farbe='#f2b82e', r=.09):
    @ding
    def f(g): tinte(g, kreis(0, -.08, r), P(farbe), D); g.drawPath(kreis(0, -.08, r * .74), P(dunkel(farbe, .2), 1, .010)); text(g, wert, 0, -.08 + r * .38, r * 1.05, dunkel(farbe, .55))
    return f


def blume(farbe='#e8604a', n=1):
    @ding
    def f(g):
        for i in range(n):
            w = (i - (n - 1) / 2) * 17; g.save(); g.rotate(w); g.drawPath(poly([(0, .10), (0, -.28)], False), P(TINTE, 1, .042)); g.drawPath(poly([(0, .10), (0, -.28)], False), P('#5f9f36', 1, .020)); c = farbe if n == 1 else [farbe, '#f2b82e', '#ffffff', '#c98af0'][i % 4]
            q = kreis(0, -.34, .04)
            for k in range(6): q = plus(q, kreis(math.cos(k * 1.047) * .062, -.34 + math.sin(k * 1.047) * .062, .046))
            tinte(g, q, P(c), .013); tinte(g, kreis(0, -.34, .034), P('#ffd24a' if c != '#f2b82e' else '#8a4a2a'), .010); g.restore()
        if n > 2: tinte(g, poly([(-.16, -.14), (.16, -.14), (.03, .16), (-.03, .16)]), P('#f6e3c0'), D)
    return f


def hammer():
    @haelt
    def f(g): g.save(); g.rotate(-90); tinte(g, rechteck(-.12, -.025, .48, .05, .012), P('#b9763a'), .013); tinte(g, rechteck(.30, -.12, .12, .24, .025), P('#9aa3b5'), D); g.restore()
    return f


def schirm(farbe='#d9342a', zu=False):
    @ding
    def f(g):
        if zu: tinte(g, poly([(-.045, .30), (.045, .30), (.0, -.42)]), P(farbe), D); return
        g.drawPath(poly([(0, .08), (0, -.95)], False), P(TINTE, 1, .045)); g.drawPath(poly([(0, .08), (0, -.95)], False), P('#c9a06a', 1, .020)); q = skia.Path(); r = .80; q.addArc(skia.Rect(-r, -1.55, r, -.35), 180, 180); q.lineTo(r, -.95)
        for i in range(5): x = r - (i + .5) * r * .4; q.quadTo(x, -1.06, r - (i + 1) * r * .4, -.95)
        q.close(); tinte(g, q, P(farbe), D * 1.2); in_form(g, q, lambda: [strich(g, [(0, -1.55), (u * r * .45, -1.3), (u * r * .6, -.95)], .013, TINTE, .7) for u in (-1, -.33, .33, 1)] + [g.drawPath(rechteck(.3, -1.6, .6, .8), P(dunkel(farbe, .25), .5))]); tinte(g, kreis(0, -1.56, .022), P('#c9a06a'), .012)
    return f


def koffer(farbe='#8a4a2a', b=.62, h=.42):
    @ding
    def f(g): g.drawPath(rechteck(-.10, -.04, .20, .12, .03), P(TINTE, 1, .055)); g.drawPath(rechteck(-.10, -.04, .20, .12, .03), P('#4a2a3a', 1, .026)); p = rechteck(-b / 2, .05, b, h, .05); _k(g, p, farbe, .018, .12); [tinte(g, rechteck(u * b * .3 - .025, .05, .05, h), P(dunkel(farbe, .35)), .011) for u in (-1, 1)]; [tinte(g, rechteck(u * b * .3 - .03, .13, .06, .05, .008), P('#e9b23a'), .010) for u in (-1, 1)]
    return f


def tasche(farbe='#3f9a6a', inhalt=True, txt=''):
    @ding
    def f(g):
        g.drawPath(kurve([(-.09, .10), (-.05, .0), (.05, .0), (.09, .10)]), P(TINTE, 1, .042)); g.drawPath(kurve([(-.09, .10), (-.05, .0), (.05, .0), (.09, .10)]), P(hell(farbe, .2), 1, .018))
        if inhalt: tinte(g, kapsel((-.08, .16), (-.13, -.12), .07), P('#d99a45'), .012); [tinte(g, kapsel((.07, .16), (.07 + a, -.02), .05, .03), P('#6fae35'), .010) for a in (-.03, .03, .08)]; tinte(g, rechteck(-.05, .0, .09, .16, .01), P('#e8604a'), .012)
        p = rund([(-.20, .10), (.20, .10), (.23, .52), (-.23, .52)], .02); _k(g, p, farbe, .018); txt and text(g, txt, 0, .36, min(.12, .34 / breite(txt, 1)), '#ffffff')
    return f


def paket(b=.62, h=.46, farbe='#cf9a5f', txt='', geschenk=False, band='#d9342a'):
    @ding
    def f(g):
        p = rechteck(-b / 2, -h * .55, b, h, .015); _k(g, p, farbe, .018); in_form(g, p, lambda: g.drawPath(rechteck(-.045, -h, .09, 2 * h), P(band if geschenk else hell(farbe, .4), .9)))
        if geschenk: in_form(g, p, lambda: g.drawPath(rechteck(-b, -h * .12, 2 * b, .09), P(band, .9))); [tinte(g, kreis(u * .085, -h * .55 - .05, .08, .05), P(band), .013) for u in (-1, 1)]; tinte(g, kreis(0, -h * .55 - .03, .032), P(dunkel(band, .2)), .010)
        txt and text(g, txt, 0, h * .28, min(.11, b * .7 / breite(txt, 1)), TINTE)
    return f


def ballon(farbe='#e8343a', l=.9, t=0.):
    @ding
    def f(g): x = .05 * math.sin(t * 1.7); strich(g, [(0, 0), (x * .4 - .03, -l * .5), (x, -l)], .010); p = kurve([(x, -l), (x + .22, -l - .28), (x, -l - .56), (x - .22, -l - .28)], True); tinte(g, poly([(x - .03, -l + .03), (x + .03, -l + .03), (x, -l - .01)]), P(farbe), .012); _k(g, p, farbe, .018); g.drawPath(kreis(x - .09, -l - .40, .035, .07), P('#fff', .7))
    return f


def pokal():
    @ding
    def f(g): [g.drawPath(kreis(u * .15, -.22, .06, .08), P(c, 1, w)) for c, w in ((TINTE, .055), ('#e9a92e', .026)) for u in (-1, 1)]; p = kurve([(-.16, -.36), (.16, -.36), (.12, -.16), (0, -.08), (-.12, -.16)], True); _k(g, rund([(-.16, -.36), (.16, -.36), (.12, -.14), (.03, -.06), (.03, .02), (-.03, .02), (-.03, -.06), (-.12, -.14)], .03), '#f2b82e', glanz=.5); tinte(g, rechteck(-.10, .01, .20, .07, .01), P('#7a4526'), D)
    return f


def birne(an=True):
    @ding
    def f(g): an and g.drawPath(kreis(0, -.22, .26), P('#ffe27a', .35, blur=.05)); p = plus(kreis(0, -.22, .13), rund([(-.06, -.14), (.06, -.14), (.05, -.02), (-.05, -.02)], .01)); tinte(g, p, P('#ffe27a' if an else '#dfe6f2'), D); [tinte(g, rechteck(-.05, -.02 + i * .032, .10, .03, .01), P('#9aa3b5'), .010) for i in range(3)]; strich(g, [(-.03, -.05), (-.03, -.18), (0, -.15), (.03, -.18), (.03, -.05)], .011, '#e08a1e')
    return f


def mikro():
    @haelt
    def f(g): g.save(); g.rotate(-70); tinte(g, rechteck(-.16, -.03, .30, .06, .02), P('#2b2747'), D); tinte(g, kreis(.19, 0, .075), P('#9aa3b5'), D); [strich(g, [(.14, -.03 + i * .03), (.24, -.03 + i * .03)], .007) for i in range(3)]; g.restore()
    return f


def taschenlampe(an=True):
    @haelt
    def f(g): an and g.drawPath(poly([(.24, -.07), (2.5, -.72), (2.5, .72), (.24, .07)]), P('#fff', shader=verlauf((.24, 0), (2.5, 0), [(0, '#fff6cc', .75), (.35, '#fff2b8', .40), (1, '#fff2b8', 0)]), blur=.02)); tinte(g, rechteck(-.16, -.04, .32, .08, .02), P('#d9342a'), D); tinte(g, poly([(.14, -.045), (.24, -.085), (.24, .085), (.14, .045)]), P('#c9ccd6'), D)
    f.weit = 2.6 if an else 0                                             # Lichtkegel braucht mehr Malflaeche als die Figur
    return f


def besen():
    @ding
    def f(g): g.drawPath(poly([(0, -.70), (0, .55)], False), P(TINTE, 1, .052)); g.drawPath(poly([(0, -.70), (0, .55)], False), P('#c9965c', 1, .028)); p = rund([(-.08, .50), (.08, .50), (.20, .86), (-.20, .86)], .02); tinte(g, p, P('#e9b95a'), D); [strich(g, [(-.05 + i * .035, .58), (-.13 + i * .09, .84)], .009, TINTE, .6) for i in range(4)]; tinte(g, rechteck(-.085, .49, .17, .06, .01), P('#d9342a'), .012)
    return f


def loeffel(farbe='#c9ccd6'):
    @ding
    def f(g): g.drawPath(poly([(0, .14), (0, -.16)], False), P(TINTE, 1, .042)); g.drawPath(poly([(0, .14), (0, -.16)], False), P(farbe, 1, .020)); tinte(g, kreis(0, -.21, .045, .065), P(farbe), .012)
    return f


def schild(txt, farbe='#fffdf4', fg='#c8242a', b=.95, h=.55, stiel=True):
    zeilen = txt.split('\n')
    @ding
    def f(g):
        stiel and (g.drawPath(poly([(0, .25), (0, -.45)], False), P(TINTE, 1, .062)), g.drawPath(poly([(0, .25), (0, -.45)], False), P('#c9965c', 1, .036))); y = -.40 if stiel else h * .4; tinte(g, rechteck(-b / 2, y - h, b, h, .03), P(farbe), .020); n = len(zeilen); s = min(h * .74 / n, min(b * .88 / max(.2, breite(z, 1)) for z in zeilen)); [text(g, z, 0, y - h / 2 + (i - (n - 1) / 2) * s * 1.02 + s * .35, s, fg) for i, z in enumerate(zeilen)]
    return f


def fahne(farben=('#22202a', '#d9342a', '#f2b82e'), t=0.):
    @ding
    def f(g):
        g.drawPath(poly([(0, .3), (0, -.9)], False), P(TINTE, 1, .05)); g.drawPath(poly([(0, .3), (0, -.9)], False), P('#c9965c', 1, .026)); W = lambda x: .03 * math.sin(x * 9 - t * 7) * min(1, x * 3); n = len(farben); xs = [i * .07 for i in range(11)]
        ganz = poly([(x, -.9 + W(x)) for x in xs] + [(x, -.45 + W(x)) for x in xs[::-1]]); tinte(g, ganz, P(farben[0]), D); in_form(g, ganz, lambda: [g.drawPath(poly([(x, -.9 + .45 * i / n + W(x)) for x in xs] + [(x, -.9 + .45 * (i + 1) / n + W(x) + .004) for x in xs[::-1]]), P(c)) for i, c in enumerate(farben)])
    return f


def ball(art='fuss', r=.17):
    @ding
    def f(g):
        c = {'fuss': '#ffffff', 'basket': '#e8792e', 'bunt': '#3f9fe0'}[art]; p = kreis(0, -.04, r); _k(g, p, c, .018)
        if art == 'basket': strich(g, [(-r, -.04), (r, -.04)], .013); strich(g, [(0, -.04 - r), (0, -.04 + r)], .013); [strich(g, [(u * r * .75, -.04 - r * .66), (u * r * .35, -.04), (u * r * .75, -.04 + r * .66)], .013) for u in (-1, 1)]
        elif art == 'fuss': g.drawPath(poly([(r * .38 * math.sin(k * 1.257), -.04 - r * .38 * math.cos(k * 1.257)) for k in range(5)]), P(TINTE)); [strich(g, [(r * .38 * math.sin(k * 1.257), -.04 - r * .38 * math.cos(k * 1.257)), (r * .9 * math.sin(k * 1.257), -.04 - r * .9 * math.cos(k * 1.257))], .012) for k in range(5)]
        else: in_form(g, p, lambda: [g.drawPath(poly([(0, -.04), (r * 2 * math.sin(k * 2.094), -.04 - r * 2 * math.cos(k * 2.094)), (r * 2 * math.sin(k * 2.094 + 1.047), -.04 - r * 2 * math.cos(k * 2.094 + 1.047))]), P(q)) for k, q in enumerate(('#ffffff', '#f2b82e', '#e8604a'))])
    return f


def kuchen(kerzen=1, creme='#5a2e1c', an=True, t=0.):
    @ding
    def f(g):
        tinte(g, kreis(0, .03, .36, .07), P('#fffdf4'), D); p = rund([(-.27, -.20), (.27, -.20), (.27, .02), (-.27, .02)], .03); _k(g, p, '#d9a05a', .017); in_form(g, p, lambda: g.drawPath(rechteck(-.3, -.11, .6, .03), P('#fff3dc'))); q = rund([(-.28, -.24), (.28, -.24), (.28, -.15), (.20, -.10), (.12, -.15), (.04, -.09), (-.05, -.15), (-.14, -.10), (-.22, -.15), (-.28, -.12)], .03); tinte(g, q, P(creme), .015); [tinte(g, kreis(-.20 + i * .10, -.255, .03), P('#e8343a'), .010) for i in range(5)]
        for i in range(kerzen): x = (i - (kerzen - 1) / 2) * min(.09, .42 / kerzen); tinte(g, rechteck(x - .012, -.40, .024, .15, .004), P(['#7fd4ff', '#ff9ab8', '#fff0a0'][i % 3]), .009); an and (g.drawPath(kreis(x, -.44, .08), P('#ffd66a', .3, blur=.03)), tinte(g, _flamme(x, -.415, .03 + .004 * math.sin(t * 21 + i)), P('#ffb52e'), .008))
    return f


def _flamme(x, y, r): return kurve([(x, y), (x + r * .6, y - r * .7), (x, y - r * 2.2), (x - r * .6, y - r * .7)], True)


def feuer(s=1., t=0.):
    @ding
    def f(g):
        for k, (c, q) in enumerate((('#e8472a', 1.), ('#f7932a', .72), ('#ffdf6a', .42))): pts = [(math.cos(math.pi * (1 - i / 6)) * .30 * q * s, -s * q * ((.18 + .42 * (i % 2)) * (1 + .15 * math.sin(t * 13 + i * 2 + k))) if 0 < i < 6 else 0) for i in range(7)]; p = rund(pts + [(.16 * q * s, .06 * s), (-.16 * q * s, .06 * s)], .05 * s); tinte(g, p, P(c), D if k == 0 else 0)
    return f


# ---------------------------------------------------------------- Zeichen in der Luft (Akteur ohne Schatten oder in vorn())
def staub(t, t0, x=0, seed=1, b=.7):
    """Staubwolke nach Landung oder Vollbremsung, 8 Bilder."""
    def f(g):
        u = (t - t0) / .34
        if 0 <= u <= 1: R = random.Random(seed); [tinte(g, kreis(x + (i - 2.5) / 2.5 * b * (.35 + .65 * u) * 1., -.05 - .12 * u * R.random(), .11 * (1 - u) ** .6 * R.uniform(.6, 1) + .005), P('#fffaf0', 1 - u * .6), .012 * (1 - u)) for i in range(6)]
    return f


def schreck(t, t0, r=.62, n=7, farbe='#ffffff'):
    """Kurze Striche um den Kopf: 'Moment!'"""
    def f(g):
        u = (t - t0) / .32
        if 0 <= u <= 1:
            for i in range(n): w = math.radians(-160 + 140 * i / (n - 1)); a, e = r * (1 + .10 * u), r * (1.12 + .30 * raus_(u)); [strich(g, [(math.cos(w) * a, math.sin(w) * a), (math.cos(w) * e, math.sin(w) * e)], q, c) for q, c in ((.055, TINTE), (.028, farbe))]
    return f


def raus_(u): return 1 - (1 - u) ** 3


def herzchen(t, t0, n=4, seed=1):
    def f(g):
        R = random.Random(seed)
        for i in range(n):
            u = (t - t0 - i * .16) / 1.1; x = R.uniform(-.5, .5)
            if 0 < u < 1: s = .09 * min(1, u * 6) * R.uniform(.7, 1.2); g.save(); g.translate(x + .05 * math.sin(u * 9 + i), -u * .9); g.scale(s, s); q = skia.Path(); q.moveTo(0, .9); q.cubicTo(-1.5, -.2, -.8, -1.2, 0, -.4); q.cubicTo(.8, -1.2, 1.5, -.2, 0, .9); tinte(g, q, P('#ff4f7d', 1 - u ** 3), .14); g.restore()
    return f


def zzz(t, t0):
    def f(g):
        for i in range(3):
            u = ((t - t0) * .5 + i / 3) % 1; s = .10 + .16 * u; [text(g, 'Z', .35 + .4 * u, -.35 - .7 * u, s, c, umriss=w) if False else text(g, 'Z', .35 + .4 * u + d, -.35 - .7 * u + d, s, c) for c, d, w in ((TINTE, .012, 0), ('#ffffff', 0, 0))]
    return f


def blase(txt, b=None, s=.16, spitze=(-.2, .45), farbe='#ffffff', fg=TINTE, denkt=False):
    """Sprechblase, nur wenn der Text selbst der Witz ist."""
    zeilen = txt.split('\n'); b = b or max(breite(z, s) for z in zeilen) + s * 1.4; h = len(zeilen) * s * 1.15 + s * .9
    def f(g):
        p = rechteck(-b / 2, -h / 2, b, h, min(.16, h / 2))
        if denkt: [tinte(g, kreis(spitze[0] * q, h / 2 + (spitze[1] - h / 2) * q, r), P(farbe), D) for q, r in ((.45, .05), (.9, .03))]
        else: p = plus(p, poly([(spitze[0] * .3 - .07, h / 2 - .03), (spitze[0] * .3 + .07, h / 2 - .03), spitze]))
        tinte(g, p, P(farbe), .018); [text(g, z, 0, (i - (len(zeilen) - 1) / 2) * s * 1.15 + s * .36, s, fg) for i, z in enumerate(zeilen)]
    return f

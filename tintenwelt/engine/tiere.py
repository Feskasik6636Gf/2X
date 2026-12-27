"""Tiere mit Tintenkontur: Hund, Katze, Taube, Huhn, Fisch, Maus. Blick nach +x, Einheit H (= .5 m), Boden bei y = 0.
Benutzung: Akteur(lambda g: hund(g, t, geht=2.0), x, y)   spiegel=-1 dreht nach links."""
import math
from zeichnen import *
D = .018


def _auge(g, x, y, r=.05, blick=(.2, 0), zu=False, weiss=True):
    if zu: strich(g, [(x - r, y), (x, y + r * .5), (x + r, y)], .018); return
    weiss and tinte(g, kreis(x, y, r, r * 1.15), P('#ffffff'), .011); g.drawPath(kreis(x + r * blick[0], y + r * blick[1], r * (.68 if weiss else 1), r * (.8 if weiss else 1.2)), P('#23085c')); g.drawPath(kreis(x + r * blick[0] - r * .18, y + r * blick[1] - r * .3, r * .24), P('#fff'))


def _blinzelt(t, s=0): return (t + s * 1.7) % 3.7 < .12


def _pfote(g, a, b_, w, c, l=.06):
    k = ((a[0] + b_[0]) / 2 + .02, (a[1] + b_[1]) / 2); p = plus(kapsel(a, k, w * 1.15, w), kapsel(k, b_, w, w * .9), kapsel(b_, (b_[0] + l, b_[1]), w * .95)); tinte(g, p, P(c), D); return p


def vierbeiner(g, t, c='#c98a4a', bauch='#f3dfc0', geht=0., sitzt=False, spiegel=1, l=.62, h=.42, kopf=.24, ohr='haengend', schnauze=.17, schwanz='wedel', fleck=None, maul=0., halsband='#d9342a', muede=False, seed=0, blick=(.2, 0), wedel=1.):
    """Bauplan fuer Hund und Katze. geht = Schritte je Sekunde."""
    g.save(); g.scale(spiegel, 1); ph = t * geht * math.pi; at = .008 * math.sin(t * 2.4); w = .115; S = lambda k: (.10 * math.cos(ph + k), max(0, .07 * math.sin(ph + k))) if geht else (0, 0); by = -h - (.02 * abs(math.sin(ph)) if geht else 0) + at
    dk = dunkel(c, .2); hx, sx = -l / 2, l / 2
    def schw():
        q = math.sin(t * (13 if schwanz == 'wedel' else 2.2)) * (.10 if schwanz == 'wedel' else .06) * wedel; hy = by + .02 if not sitzt else -.14; x0 = hx - .02 if not sitzt else hx + .06; pts = [(x0, hy), (x0 - .16, hy - .08 + q * .4), (x0 - .20 + q, hy - .30)] if schwanz == 'wedel' else [(x0, hy), (x0 - .18, hy + .02), (x0 - .27, hy - .16 + q), (x0 - .18 + q, hy - .36)]
        g.drawPath(kurve(pts), P(TINTE, 1, .072 + 2 * D)); g.drawPath(kurve(pts), P(c, 1, .072))
    schw()
    if sitzt:
        _pfote(g, (sx - .06, -h * .9), (sx - .02, -.045), w, dk); koerper = kurve([(hx + .02, -.10), (hx + .06, -.32), (sx - .16, -h * 1.42 + at), (sx + .06, -h * 1.45 + at), (sx + .07, -.60 * h), (sx - .04, -.09), (hx + .22, -.03)], True); tinte(g, koerper, P(c), D); in_form(g, koerper, lambda: g.drawPath(kreis(sx + .10, -h * .85, .13, .28), P(bauch))); schenkel = kreis(hx + .17, -.16, .17, .155); tinte(g, schenkel, P(c), D); _pfote(g, (hx + .20, -.055), (hx + .30, -.045), .09, c); _pfote(g, (sx - .10, -h * .9), (sx - .06, -.045), w, c); kx, ky = sx + .04, -h * 1.45 - kopf * .78 + at
    else:
        for x, k in ((sx - .10, math.pi), (hx + .13, 0)): d = S(k); _pfote(g, (x, by + .06), (x + d[0], -.045 - d[1]), w, dk)
        koerper = plus(kapsel((hx + .10, by), (sx - .08, by - .02), .30, .33), kapsel((sx - .08, by - .02), (sx + .06, by - .24), .26, .20)); tinte(g, koerper, P(c), D); in_form(g, koerper, lambda: (g.drawPath(kreis(0, by + .17, l * .5, .09), P(bauch)), fleck and g.drawPath(kreis(-.08, by - .12, .15, .12), P(fleck))))
        for x, k in ((sx - .04, 0), (hx + .08, math.pi)): d = S(k); _pfote(g, (x, by + .05), (x + d[0], -.045 - d[1]), w, c)
        kx, ky = sx + .10, by - .24 - kopf * .62 + (.012 * math.sin(ph * 2) if geht else 0)
    if halsband: strich(g, [(kx - .14, ky + kopf * .78), (kx + .0, ky + kopf * .98), (kx + .12, ky + kopf * .82)], .062, TINTE); strich(g, [(kx - .14, ky + kopf * .78), (kx + .0, ky + kopf * .98), (kx + .12, ky + kopf * .82)], .034, halsband); tinte(g, kreis(kx + .02, ky + kopf * 1.12, .032), P('#f2b82e'), .010)
    g.translate(kx, ky); g.rotate(2.2 * math.sin(t * 1.3 + seed))
    if ohr == 'spitz': [tinte(g, rund([(u - .085, -kopf * .62), (u + .0 + .02 * s, -kopf * 1.52), (u + .10, -kopf * .66)], .02), P(c), D) or g.drawPath(poly([(u - .04, -kopf * .75), (u + .01, -kopf * 1.28), (u + .055, -kopf * .77)]), P('#f2a9b4')) for u, s in ((-.13, -1), (.12, 1))]
    K = plus(kreis(0, 0, kopf, kopf * .94), kreis(kopf * .72, kopf * .28, schnauze, schnauze * .72)) if schnauze > .1 else kreis(0, 0, kopf * 1.08, kopf * .92)
    if maul: tinte(g, kreis(kopf * .72, kopf * (.52 + .12 * maul), schnauze * .72, schnauze * (.35 + .3 * maul)), P('#8a1f3a'), D); g.drawPath(kreis(kopf * .80, kopf * (.70 + .14 * maul), schnauze * .42, schnauze * .26), P('#ff7f92'))
    tinte(g, K, P(c), D); in_form(g, K, lambda: (g.drawPath(kreis(kopf * .72, kopf * .42, schnauze * 1.05, schnauze * .72), P(bauch)) if schnauze > .1 else g.drawPath(kreis(.05, kopf * .55, .13, .12), P(bauch)), fleck and g.drawPath(kreis(-.02, -.08, .11, .13), P(fleck)), g.drawPath(kreis(-kopf * .9, kopf * .1, kopf * .5, kopf), P(dunkel(c, .22), .6, blur=.02))))
    zu = _blinzelt(t, seed); [_auge(g, x, -.03, .052, blick, zu) for x in (((.02, .165) if schnauze > .1 else (-.055, .125)))]
    if muede: [strich(g, [(x - .06, -.075), (x + .06, -.075)], .032) for x in ((.02, .165))]
    if schnauze > .1: tinte(g, kreis(kopf * .72 + schnauze * .82, kopf * .16, .045, .036), P('#2b1440'), 0); g.drawPath(kreis(kopf * .72 + schnauze * .74, kopf * .10, .014), P('#fff')); maul or strich(g, [(kopf * .72 + schnauze * .7, kopf * .32), (kopf * .72 + schnauze * .3, kopf * .62), (kopf * .5, kopf * .55)], .014)
    else: g.drawPath(rund([(.01, .055), (.065, .055), (.038, .085)], .008), P('#e87f92')); strich(g, [(-.01, .115), (.018, .13), (.038, .09)], .012); strich(g, [(.038, .09), (.058, .13), (.086, .115)], .012); [strich(g, [(.038 + u * .09, .085 + j * .022), (.038 + u * .30, .06 + j * .045)], .008) for u in (-1, 1) for j in (0, 1, 2)]
    if ohr == 'haengend': o = rund([(-.20, -kopf * .80), (-.04, -kopf * .86), (-.05, kopf * .15), (-.13, kopf * .55), (-.23, kopf * .25)], .06); tinte(g, o, P(dk), D)
    g.restore()


def hund(g, t=0, **k): k = {**dict(c='#c98a4a', bauch='#f6e6cc'), **k}; vierbeiner(g, t, **k)
def katze(g, t=0, **k): k = {**dict(c='#a9a3b8', bauch='#f4f0f6', ohr='spitz', schnauze=.0, schwanz='schlange', kopf=.21, l=.52, h=.34, halsband=None), **k}; vierbeiner(g, t, **k)


def taube(g, t=0, spiegel=1, geht=0., c='#9aa3bd', fliegt=False):
    g.save(); g.scale(spiegel, 1); n = .03 * math.sin(t * 9) if geht else .008 * math.sin(t * 3)
    if not fliegt: [strich(g, [(x, -.10), (x + .02, -.02), (x + .05, -.01)], .022, '#e8704a') for x in (-.02, .05)]
    p = plus(kreis(0, -.19, .15, .10), poly([(-.10, -.20), (-.30, -.14), (-.28, -.09), (-.08, -.12)])); tinte(g, p, P(c), .015); q = kapsel((.09, -.22), (.15 + n, -.33), .11, .09); tinte(g, q, P('#5f8a8f'), .015); kx = .17 + n; tinte(g, poly([(kx + .05, -.37), (kx + .13, -.35), (kx + .05, -.335)]), P('#f2a83a'), .010); tinte(g, kreis(kx, -.36, .065), P(c), .015); _auge(g, kx + .02, -.37, .024, (.1, 0), _blinzelt(t)); w = -50 * abs(math.sin(t * 16)) if fliegt else 0; g.translate(-.02, -.21); g.rotate(w); tinte(g, kapsel((.05, 0), (-.16, .04), .11, .04), P(dunkel(c, .18)), .013); g.restore()


def moewe(g, t=0, spiegel=1, fliegt=False, ruft=0., hut=None, zu=False):
    """Moewe, etwa 1 H hoch. ruft 0-1 oeffnet den Schnabel. (0,0) = Fuesse."""
    g.save(); g.scale(spiegel, 1); n = .010 * math.sin(t * 2.4); hy = -.30
    if not fliegt:
        for x in (-.05, .07): strich(g, [(x, -.22), (x + .01, -.03)], .036, '#e8832a'); tinte(g, poly([(x - .05, 0), (x + .10, 0), (x + .02, -.05)]), P('#e8832a'), .012)
    p = plus(kurve([(.20, hy - .16), (.23, hy + .02), (.06, hy + .13), (-.18, hy + .10), (-.44, hy - .02), (-.50, hy - .10), (-.26, hy - .16), (-.04, hy - .26)], True), kapsel((.12, hy - .10), (.17, -.68 + n), .27, .24)); q = kreis(.18, -.74 + n, .175); f = plus(p, q); tinte(g, f, P('#ffffff'), .020)
    in_form(g, f, lambda: (g.drawPath(kreis(-.10, hy + .14, .36, .13), P('#c9c3e2', .75, blur=.04)), g.drawPath(kreis(.02, -.62, .07, .30), P('#d9d3ec', .55, blur=.03))))
    o = .10 * ruft; tinte(g, kurve([(.30, -.735 + n + o * .4), (.42, -.70 + n + o), (.31, -.665 + n + o * .7)], True), P('#e08a1c'), .014); tinte(g, kurve([(.29, -.80 + n - o * .3), (.44, -.775 + n - o * .5), (.52, -.715 + n - o * .3), (.45, -.725 + n - o * .3), (.30, -.72 + n)], True), P('#f7b02e'), .016); g.drawPath(kreis(.455, -.735 + n - o * .3, .016), P('#d9382e'))
    if zu: strich(g, [(.17, -.76 + n), (.215, -.745 + n), (.26, -.76 + n)], .024)
    else: g.drawPath(kreis(.215, -.775 + n, .040, .046 if not _blinzelt(t, .4) else .006), P(TINTE)); g.drawPath(kreis(.228, -.79 + n, .012), P('#ffffff'))
    strich(g, [(.145, -.865 + n), (.27, -.845 + n)], .026)                                    # Braue: der Blick des Vorbilds
    if fliegt:
        w = math.sin(t * 13); [tinte(g, kurve([(.10, hy - .20), (-.10 - .05 * k, hy - .30 - .40 * w), (-.34 - .10 * k, hy - .26 - .72 * w), (-.24, hy - .10 - .30 * w), (-.12, hy - .02)], True), P('#c9ccdc' if k == 0 else '#aeb2ca'), .018) for k in (1, 0)]
    else: tinte(g, kurve([(.09, hy - .20), (.10, hy - .02), (-.10, hy + .06), (-.40, hy + .01), (-.56, hy - .10), (-.28, hy - .13), (-.06, hy - .24)], True), P('#b9bed2'), .018); strich(g, [(-.10, hy - .02), (-.30, hy - .02)], .010, TINTE, .6); tinte(g, kurve([(-.40, hy + .01), (-.56, hy - .10), (-.38, hy - .105)], True), P('#2c2350'), .012)
    hut and hut(g); g.restore()


def huhn(g, t=0, spiegel=1, geht=0., c='#ffffff'):
    g.save(); g.scale(spiegel, 1); n = .03 * math.sin(t * 8) if geht else .01 * math.sin(t * 2); [strich(g, [(x, -.18), (x + .01, -.02), (x + .07, -.01)], .026, '#f2a02e') for x in (-.04, .06)]; p = plus(kreis(0, -.32, .22, .18), rund([(-.12, -.36), (-.34, -.56), (-.30, -.26)], .04), kapsel((.12, -.38), (.17 + n, -.58), .20, .15)); tinte(g, p, P(c), D); tinte(g, kapsel((.04, -.33), (-.12, -.28), .16, .08), P(dunkel(c, .12)), .014); kx = .18 + n; [tinte(g, kreis(kx - .03 + i * .035, -.67, .03), P('#e0322e'), .011) for i in range(3)]; tinte(g, poly([(kx + .06, -.61), (kx + .15, -.585), (kx + .06, -.565)]), P('#f2a02e'), .011); tinte(g, kreis(kx + .07, -.535, .022, .035), P('#e0322e'), .010); _auge(g, kx + .02, -.61, .026, (.1, 0), _blinzelt(t)); g.restore()


def maus(g, t=0, spiegel=1, c='#b9b2c8'):
    g.save(); g.scale(spiegel, 1); q = .04 * math.sin(t * 5); strich(g, [(-.14, -.05), (-.26, -.03 + q), (-.34, -.09)], .022, '#e8a0ac'); [tinte(g, kreis(.09 + x, -.20, .055), P(c), .013) or g.drawPath(kreis(.09 + x, -.20, .030), P('#f2a9b4')) for x in (-.03, .05)]; p = kurve([(-.16, -.02), (-.13, -.13), (.04, -.18), (.20, -.07), (.14, -.01)], True); tinte(g, p, P(c), .014); g.drawPath(kreis(.205, -.07, .018), P('#e8607a')); _auge(g, .11, -.10, .022, (.1, 0), _blinzelt(t)); g.restore()


def fisch(g, t=0, spiegel=1, c='#f7932a', s=1.):
    g.save(); g.scale(spiegel * s, s); q = 14 * math.sin(t * 8); g.save(); g.translate(-.17, 0); g.rotate(q); tinte(g, rund([(.02, 0), (-.16, -.13), (-.12, 0), (-.16, .13)], .03), P(dunkel(c, .15)), .015); g.restore(); p = kreis(0, 0, .20, .14); tinte(g, p, P(c), .016); in_form(g, p, lambda: g.drawPath(rechteck(-.03, -.2, .06, .4), P('#fff', .9))); tinte(g, kapsel((-.03, .02), (-.10, .06), .05, .02), P(dunkel(c, .2)), .011); _auge(g, .11, -.03, .034, (.15, 0)); strich(g, [(.15, .05), (.175, .035)], .012); g.restore()


def krabbe(g, t=0, spiegel=1, c='#e8542f', geht=0., zwickt=0., blick=(0, 0), wuetend=False):
    """Krabbe von vorn, etwa .9 breit, Boden bei y = 0. zwickt 0-1 = Schere offen (0) bis zu (1), geht = Tempo der Beine."""
    d, he = dunkel(c, .28), hell(c, .28); hub = .012 * math.sin(t * 9) * (1 if geht else .3); g.save(); g.scale(spiegel, 1)
    for u in (-1, 1):
        for i in range(3):
            w = math.sin(t * 13 * geht + i * 2.1 + (u > 0) * 1.6) * .045 if geht else 0; a, k, e = (u * (.20 + .02 * i), -.17 + .03 * i), (u * (.40 + .035 * i), -.27 + .085 * i + w), (u * (.46 + .03 * i - .05 * i), -.005 - max(0, w) * .6); [strich(g, [a, k, e], b, q) for b, q in ((.066, TINTE), (.036, d))]
    for u in (-1, 1):                                                       # Scherenarme
        z = zwickt if u > 0 else .35 + .2 * math.sin(t * 5); ex, ey = u * .47, -.46 + hub * 2; [strich(g, [(u * .25, -.24 + hub), (u * .42, -.27), (ex, ey + .07)], b, q) for b, q in ((.095, TINTE), (.060, c))]
        g.save(); g.translate(ex, ey); g.scale(u, 1); g.rotate(-14); w = 30 * (1 - z)
        g.save(); g.rotate(-w); q = kurve([(-.05, .05), (-.11, -.08), (-.06, -.24), (.045, -.30), (.02, -.17), (.035, -.02)], True, .55); tinte(g, q, P(c), .020); in_form(g, q, lambda: g.drawPath(kreis(-.07, -.14, .035, .10), P(he, .8, blur=.012))); g.restore()
        g.save(); g.rotate(w * .55); q = kurve([(.0, .05), (.10, -.02), (.135, -.13), (.085, -.24), (.055, -.13), (.01, -.05)], True, .55); tinte(g, q, P(d), .020); g.restore(); tinte(g, kreis(.01, .03, .062), P(c), .020); g.restore()
    for u in (-1, 1): [strich(g, [(u * .09, -.30 + hub), (u * .105, -.46 + hub)], b, q) for b, q in ((.050, TINTE), (.026, c))]
    q = kurve([(-.31, -.20 + hub), (-.24, -.34 + hub), (0, -.385 + hub), (.24, -.34 + hub), (.31, -.20 + hub), (.21, -.08 + hub), (0, -.045 + hub), (-.21, -.08 + hub)], True, .62); tinte(g, q, P(c), .024)
    in_form(g, q, lambda: (g.drawPath(kreis(0, -.02 + hub, .34, .10), P(d, .75, blur=.03)), g.drawPath(kreis(-.10, -.31 + hub, .13, .035), P(he, .9, blur=.012)), [g.drawPath(kreis(x, y + hub, r), P(he, .75)) for x, y, r in ((-.20, -.22, .018), (-.15, -.17, .012), (.19, -.23, .016), (.14, -.29, .012), (.22, -.17, .010))]))
    for u in (-1, 1):
        _auge(g, u * .105, -.50 + hub, .062, blick, _blinzelt(t, 3))
        if wuetend: strich(g, [(u * .19, -.60 + hub), (u * .04, -.545 + hub)], .028)
    strich(g, [(-.06, -.165 + hub), (0, -.145 + hub if not wuetend else -.18 + hub), (.06, -.165 + hub)], .022); g.restore()

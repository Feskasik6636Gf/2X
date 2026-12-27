"""Testfilm 2: Hundert Tage allein im Leuchtturm."""
from regie import *
import random

ROT, SCHNUR = '#ff6414', '#ffffff'
FIG.update(
    ben=figur('held'),
    ben_bart=figur('held', obenfarbe='#e0591c', bart='voll', muede=.55),
    kapitaen=figur('mann', breite=1.16, bauch=.35, hut=('polizei', '#f4f6fb'), haar='kurz', haarfarbe='#e9e6f0', bart='voll', alt=.4, oben='jacke', obenfarbe='#24407a', innen='#f4efe6', untenfarbe='#232c50'))
SEETAG = dict(sonne=(40, -48), dunst=('#cfe8f4', .0035))
STURM = dict(wolkenfarbe='#39427e', sonne=(44, -46), kraft=.9, himmel=.40, oben='#14183c', unten='#414a86', himmelfarbe='#5b66c4', dunst=('#343c78', .020), sterne=False)
MOEWE = .62
SX, SY = 991, 182                      # Lampe im Bild von p12, aus der Platte abgelesen


# ---------------------------------------------------------------- Kulissen
def _k():
    import kueste as KU, haeuser, moebel, raeume, natur, welt
    return dict(KU=KU, H=haeuser, M=moebel, RA=raeume, N_=natur, WE=welt)


@kulisse
def insel():
    globals().update(_k()); KU.meer(-.95, .07, seed=1, flach=((0, 0, 8.5), (-10.2, 7.6, 3.2), (11.2, 12.4, 3.4))); KU.insel(5.2, offen=(232, 308)); KU.leuchtturm(1.9, 1.7); KU.ferne_kueste(); KU.segelboot(-21, 40, s=1.15, rot=8); KU.segelboot(9.5, 66, s=1.3, rot=-14, farbe='#2f6fb8'); KU.boje(-13.5, 30, s=1.2); M.koffer(-1.75, -1.0, 0, -14, '#8a4a2a'); KU.fass(3.35, -.3); KU.fass(3.9, .05, 0, .27, .68, '#8a5a3a'); KU.liegestuhl(-2.5, .55, 0, -8); [KU.fels(x, y, -1.0, r, seed=i) for i, (x, y, r) in enumerate(((-9.5, 7, 1.3), (-11.2, 8.5, .8), (10.5, 12, 1.6), (12.3, 13, .9)))]
    N_.blumen(-3.3, .2, 0, .5, ('#f7f1e6', '#e9b23a'), 3); [N_.busch(x, y, 0, r, '#6f9a48', s) for x, y, r, s in ((3.6, 1.5, .34, 2), (-.2, 2.6, .40, 4), (-2.6, 2.3, .32, 6))]


@kulisse
def insel_abend():
    globals().update(_k()); KU.meer(-.95, .06, '#4a6fae', '#ffc49a', seed=4, flach=((0, 0, 8.5), (-9.6, 9.4, 3.4)), seicht='#6fa8b8'); KU.ferne_kueste(licht_=True, seed=5); KU.segelboot(-15, 34, s=1.1, rot=10, segel='#ffe6d0'); KU.insel(5.2, offen=(232, 308)); KU.leuchtturm(2.7, 1.9, an=True, watt=160, c1='#b8564c'); KU.fass(-2.6, .2); M.eimer(-2.0, -.1, 0, '#2f8f9a'); KU.fels(-9, 9, -1, 1.5, seed=2); KU.fels(-10.8, 10, -1, .9, seed=4); N_.busch(3.9, .5, 0, .34, '#6f9a48', 2)


@kulisse
def insel_sturm():
    globals().update(_k()); KU.meer(-.75, .42, '#232f78', '#7f8fd8', seed=7); KU.insel(5.2, farbe='#6a668a', offen=None); KU.schaum(0, 0, -.55, 6.6, 70, 5, .24, 1, .82); KU.leuchtturm(.4, 1.2, an=True, watt=700); KU.boje(-9.5, -6, -1.0, s=1.5, an=True, watt=90); KU.treibgut(8.8, -7.5, -.72, 3); WE.lampe(1.6, -3.6, 2.6, '#ffb765', 120, .4); WE.lampe(-3.4, -3.4, 1.4, '#ffb765', 60, .4)


def _laterne(an, nacht):
    globals().update(_k()); KU.laterne_innen(an, nacht=nacht, welle=.34 if nacht else .10); M.kiste(-1.85, .55, 0, .5, .4, .36, 14); M.eimer(1.65, -.15, 0, '#2f8f9a'); KU.rettungsring(-2.18, .98, .40, .25, 57)


@kulisse
def laterne_tag(): _laterne(True, False)


@kulisse
def laterne_an(): _laterne(True, True)


@kulisse
def laterne_aus(): _laterne(False, True)


@kulisse
def stube_tisch():
    globals().update(_k()); KU.stube(); M.tisch(-.05, -1.75, 0, 1.15, .72, .58, '#b9763a'); M.stuhl(1.0, -1.72, 0, -90); M.stuhl(-1.08, -1.72, 0, 90); M.tasse(-.38, -1.72, .58, '#e0402f')


@kulisse
def stube_bett(): globals().update(_k()); KU.stube(); M.stuhl(.55, -.55, 0, 160)


@kulisse
def klippen():
    globals().update(_k()); KU.meer(-.75, .46, '#232f78', '#7f8fd8', seed=9)
    for i, (x, y, z, r) in enumerate(((5.2, 7.2, -.6, 1.9), (7.3, 8.4, -.4, 2.6), (3.6, 6.4, -.9, 1.0), (8.9, 6.2, -.9, 1.5), (6.2, 5.4, -1.0, .8), (10.8, 9.5, -.4, 2.4))): KU.fels(x, y, z, r, '#5f5a80', i, (1, 1, 1.15)); KU.schaum(x, y, -.55, r * 1.08, int(16 + r * 10), i, .17)
    KU.boje(2.5, 5.0, -.95, s=.85, an=True, watt=130); KU.treibgut(6.9, 3.6, -.72, 8)


@kulisse
def bruecke(): globals().update(_k()); KU.steuerhaus()


def dielen_(): import welt; return welt.dielen('#a8703e', '#8f5a30')
def kasten_(*a): import welt; return welt.kasten(*a)


@kulisse
def galerie(): globals().update(_k()); KU.galerie()


def _deck(auf):
    globals().update(_k()); KU.meer(-1.5, .10, '#3f7fb0', '#ffd0a4', y0=3, seed=6); KU.ferne_kueste(150, -120, -5, -1.5, 4); KU.segelboot(-14, 48, -1.5, 1.3, 8, segel='#fff0dc'); KU.deck(); KU.leuchtturm(9.5, 26, -1, an=False, tuer=False); KU.fels(8.2, 25, -1.4, 2.2, seed=1); KU.fels(11.5, 25.5, -1.4, 2.0, seed=3); truhe(.55, .75, auf)


def truhe(x, y, auf):
    import welt as W_
    with W_.ort(x, y, 0, -6):
        h, m = W_.holz('#9a5f34', 'x'), W_.metall('#e9b23a', .28); W_.kasten(0, 0, 0, 1.15, .72, .52, h, .03); [W_.kasten(q, 0, -.004, .09, .745, .535, m, .012) for q in (-.42, .42)]; W_.kasten(0, -.37, .36, .20, .05, .2, m, .02)
        if not auf: [W_.zyl(-.575 + .23 * i, 0, .52, .36, .231, h, rot=(0, 90, 0), seg=40, rund=.002) for i in range(5)]; [W_.zyl(q - .045, 0, .52, .375, .09, m, rot=(0, 90, 0), seg=40) for q in (-.42, .42)]
        else:
            [W_.kasten(0, .40 + .02 * i, .5 + i * .16, 1.15, .06, .17, h, .02, rot=(-8, 0, 0)) for i in range(4)]; [W_.kasten(q, .37, .5, .09, .05, .66, m, .01, rot=(-8, 0, 0)) for q in (-.42, .42)]; R = random.Random(4); g_ = W_.matt('#6fb07a', .8, .08); b_ = W_.matt('#f7f1e6', .8)
            for i in range(26): a, b, z, w = R.uniform(-.40, .40), R.uniform(-.20, .22), .46 + .17 * R.random(), R.uniform(-40, 40); W_.kasten(a, b, z, .27, .13, .06, g_, .008, rot=(R.uniform(-14, 14), R.uniform(-14, 14), w)); W_.kasten(a, b, z - .002, .05, .134, .066, b_, .004, rot=(0, 0, w))
            W_.lampe(0, -.2, 1.0, '#ffd98a', 7, .2)


@kulisse
def deck_zu(): _deck(False)


@kulisse
def deck_auf(): _deck(True)


# ---------------------------------------------------------------- Dinge
def scheck(g):
    p = rechteck(-.80, -.34, 1.60, .64, .03); tinte(g, p, P('#e6f4dc'), .022); g.drawPath(rechteck(-.75, -.29, 1.50, .54, .02), P('#4f9a5a', 1, .012)); text(g, '1.000.000 €', 0, .035, .20, '#1f6a3a'); text(g, '100 Tage', -.30, .175, .085, TINTE, 'hand'); strich(g, [(.12, .16), (.2, .12), (.27, .18), (.36, .12), (.46, .16)], .012)


def steuerrad(w):
    def f(g, t):
        g.save(); g.rotate(w(t)); r = .52
        for i in range(8): a = math.pi / 4 * i; strich(g, [(0, 0), (math.cos(a) * (r + .15), math.sin(a) * (r + .15))], .075, TINTE); strich(g, [(0, 0), (math.cos(a) * (r + .15), math.sin(a) * (r + .15))], .045, '#c98a4a')
        for b, c in ((.13, TINTE), (.095, '#a8652e')): g.drawPath(kreis(0, 0, r), P(c, 1, b))
        g.drawPath(kreis(-.0, 0, r + .015), P('#d99a58', .8, .02)); tinte(g, kreis(0, 0, .13), P('#e9b23a'), .02); g.restore()
    return f


def striche(n, ab, d):
    """Strichliste auf Stein: n Tage, die letzten entstehen im Bild."""
    def f(g, t):
        EB.grund(g, 'stein', t, 3)
        k = n - ab * (1 - clamp(t / d, 0, 1)); s = .94 + .05 * t; g.save(); g.translate(960, 500); g.scale(s, s)
        for q in range(int(math.ceil(k))):
            b, r = q // 5, q % 5; x, y = (b % 5) * 280 - 610, (b // 5) * 235 - (math.ceil(n / 25) - 1) * 118 + 20; e = min(1, k - q); a = ((x + r * 42, y - 78), (x + r * 42 + 6, y + 78)) if r < 4 else ((x - 38, y + 58), (x + 172, y - 58)); p = [a[0], (a[0][0] + (a[1][0] - a[0][0]) * e, a[0][1] + (a[1][1] - a[0][1]) * e)]
            L = 9; RR = random.Random(q); pp = [(p[0][0] + (p[1][0] - p[0][0]) * z / L + RR.uniform(-3, 3), p[0][1] + (p[1][1] - p[0][1]) * z / L) for z in range(L + 1)]; strich(g, [(u + 4, v + 5) for u, v in pp], 17, '#fff6e2', .60); strich(g, pp, 15, '#3f3348'); strich(g, [(u - 3, v - 2) for u, v in pp], 5, '#1f1830', .7); [g.drawPath(kreis(u + RR.uniform(-14, 14), v + RR.uniform(-9, 9), RR.uniform(1.5, 4)), P('#efe4d0', .75)) for u, v in pp for _ in range(2)]; sp = p[1]
        EB.hand_gross(g, sp[0] + 150, sp[1] + 60, -140, 'prise', 560, ROT, 1, haut='#fccbaa'); tinte(g, poly([(sp[0], sp[1]), (sp[0] + 70, sp[1] - 14), (sp[0] + 96, sp[1] + 40), (sp[0] + 44, sp[1] + 52)]), P('#6f6a7a'), 7); g.restore()
    return f


def flug(t0, t1, von, nach):
    def f(t): u = clamp((t - t0) / (t1 - t0), 0, 1); u = u * u * (3 - 2 * u); return tuple(a + (b - a) * u for a, b in zip(von, nach))
    return f


# ---------------------------------------------------------------- Plaene
@plan(ab=0., kulisse='insel', licht='tag', lichtwerte=SEETAG, kamera=((-.55, -4.6, .95), (-.10, 1.4, 1.36), 45), zoom=(1.0, 1.06), mitte=((.5, .5), (.47, .52)), unschaerfe=.14, atmo='meer', boden='stein', treff='Million',
      satz='Du bekommst eine Million Euro,', bild='Ben vor dem Leuchtturm, riesiger Scheck', person='Ben, Muetze und Hoodie orange', emotion='staunen -> begeistert', aktion='reisst den Scheck hoch', dinge='Scheck, Koffer', hintergrund='Leuchtturm, Meer', kam='halbnah von unten, Zoom', lichtwort='Mittag', ton='glitzern, Wellen')
def p01(b):
    q = b.figur('ben', -.80, -1.35, 8, 'halten', 'staunen'); hd = dict(lx=-.44, rx=.44, lh='griff', rh='griff', lr=0, rr=0, lb=1, rb=-1); q.pose(b.t0 - 1, 'halten', .01, ly=.56, ry=.56, **hd); q.vor(b.t0 - .9, scheck); t = wort('Million'); q.pose(t - .10, 'halten', .24, ly=.44, ry=.44, yaw=4, **hd); q.mimik(t - .06, 'begeistert'); q.wippen(t + .1, t + 1.1, .4, .05); b.ton(t, 'glitzern', 2); b.ton(.05, 'papier')


@plan(ab='wenn', kulisse='insel', licht='tag', lichtwerte=SEETAG, kamera=((3.5, -26.5, 2.6), (-.6, 0, 4.5), 46), zoom=(1.07, 1.0), unschaerfe=.05, atmo='meer', boden='stein', treff='allein',
      satz='wenn du hundert Tage allein im Leuchtturm bleibst.', bild='winzige Insel im Meer, das Boot faehrt weg', person='Ben, klein', emotion='cool', aktion='winkt dem Boot, laesst die Hand sinken', dinge='Boot', hintergrund='offenes Meer', kam='Totale, zieht auf', lichtwort='Mittag', ton='Wind, Plakette')
def p02(b):
    q = b.figur('ben', -.9, -2.0, -30, 'winken', 'cool'); q.wink(b.t0, wort('allein')); q.pose(wort('allein') - .05, 'schultern_tief', .35, yaw=-5); b.koerper(lambda x, y: __import__('fahrzeuge').boot(x, y, -1.08, 180, '#2f8f9a', 3.0), lambda t: (-6.6 - (t - b.t0) * 1.0, -1.6 - (t - b.t0) * .5), 'boot'); b.plakette('100 Tage', von=wort('hundert')); b.ton(wort('hundert'), 'plopp'); b.ton(b.t0, 'moewe', -6)


@plan(ab='Eine', kulisse='laterne_tag', licht='tag', lichtwerte=dict(sonne=(38, -40), kraft=3.0, schattenkraft=.45), kamera=((.25, -4.5, 1.25), (-.2, 0, 1.28), 45), zoom=(1.0, 1.04), unschaerfe=.18, atmo='wind', boden='holz', treff='Regel',
      satz='Eine Regel:', bild='die grosse Lampe leuchtet, Ben davor', person='Ben', emotion='staunen', aktion='schaut hoch zur Lampe', dinge='Linse', hintergrund='Fensterkranz, Meer', kam='halbnah', lichtwort='Tag, Lampe warm', ton='zauber')
def p03(b):
    q = b.figur('ben', -1.15, -1.05, 40, 'stehen', 'cool'); t = wort('Regel'); q.pose(t - .16, 'huefte', .26, yaw=34, kyaw=8, nick=-14); q.mimik(t - .06, 'staunen'); b.ton(b.t0 + .05, 'zauber', -2)


def regelblatt(g, t): EB.zettel(['REGEL NR. 1', 'Das Licht darf', 'NIE ausgehen!'], 'blau', font='hand', aermel='#24407a', gr=150)(g, t)


@plan(ab='Das', treff='nie', satz='Das Licht darf nie ausgehen.', bild='Zettel mit der Regel, Stempel', person='Hand', emotion='-', aktion='Stempel faellt auf „nie“', dinge='Zettel, Stempel', hintergrund='blauer Grund', kam='2D-Einblendung', lichtwort='-', ton='papier, stempel')
def p04(b):
    s = wort('nie') - b.t0
    def f(g, t):
        regelblatt(g, t)
        if t > s - .04: k = 1 + 1.4 * max(0, 1 - (t - s + .04) / .10); g.save(); g.translate(1470, 250); g.rotate(14); g.scale(k, k); g.drawPath(kreis(0, 0, 150), P('#d9242a', .92, 13)); g.drawPath(kreis(0, 0, 122), P('#d9242a', .92, 6)); text(g, 'NIE!', 0, 38, 108, '#d9242a'); g.restore()
    b.vollbild(f); b.ton(b.t0, 'papier'); b.ton(wort('nie'), 'stempel')


@plan(ab='Tag', kulisse='insel', licht='tag', lichtwerte=SEETAG, kamera=((-2.15, -3.4, 1.15), (-1.95, .6, .92), 46), zoom=(1.0, 1.05), unschaerfe=.25, atmo='meer', boden='stein', treff='eins',
      satz='Tag eins. Das ist ja', bild='Ben im Liegestuhl mit Saft', person='Ben, Sonnenbrille', emotion='cool', aktion='nippt am Strohhalm', dinge='Liegestuhl, Saft', hintergrund='Meer, Busch', kam='halbnah', lichtwort='Mittag', ton='schluerfen')
def p05(b):
    q = b.figur('ben', -2.55, .20, 26, 'sitzen', 'cool', brille=('sonne', '#1f1738')); q.sitz(-1, .34, 'sitzen', .01, yaw=30, lean=-9); q.pose(b.t0 - 1, '', .01, rx=.30, ry=-.02, rb=1, rh='griff', rding=RQ.glas('#ffb14a', .8, True), lx=-.22, ly=.42); q.pose(wort('eins') - .1, '', .28, rx=.20, ry=-.18, rb=1, nick=6); b.plakette('Tag 1', von=wort('eins')); b.ton(wort('eins'), 'plopp'); b.ton(wort('eins') + .16, 'schluerfen')
    u = wort('ist'); q.mimik(u - .1, 'froh'); q.pose(u, '', .24, rx=.46, ry=-.40, rb=1, nick=-8); b.sprich(q, wort('Das'), wort('Urlaub', ende=True))


@plan(ab='Urlaub', kulisse='insel', licht='tag', lichtwerte=SEETAG, kamera=((-1.4, -7.2, 1.5), (-.55, 0, 1.72), 44), zoom=(1.0, 1.03), unschaerfe=.08, atmo='meer', boden='stein', treff='Urlaub', satz='Urlaub!', bild='Ben springt vor Freude, Moewen', person='Ben', emotion='lachen', aktion='Freudensprung', dinge='Liegestuhl', hintergrund='Insel, Turm', kam='Totale', lichtwort='Mittag', ton='sprung, moewe')
def p06(b):
    q = b.figur('ben', -1.35, -1.6, 8, 'jubeln', 'lachen'); q.spring(b.t0 + .10, .45); b.sprich(q, wort('Urlaub'), wort('Urlaub', ende=True)); b.ton(b.t0 + .1, 'sprung', -3); [b.flach(lambda g, t, i=i: TI.moewe(g, t + i * .3, 1 if i else -1, fliegt=True), 0, 0, 0, .75, weg=flug(b.t0 - .3, b.t1 + .3, v, n)) for i, (v, n) in enumerate((((2.6, 1.0, 3.3), (1.0, 1.0, 3.5)), ((-4.6, 2.0, 3.6), (-3.2, 2.0, 3.3))))]


@plan(ab='Tag', treff='dreißig', satz='Tag dreissig.', bild='Strichliste an der Steinwand', person='Hand', emotion='-', aktion='kratzt den 30. Strich', dinge='Stein', hintergrund='Turmwand', kam='2D-Einblendung', lichtwort='-', ton='schreiben')
def p07(b): b.vollbild(striche(30, 2, wort('dreißig') - b.t0 + .18)); b.ton(b.t0 + .05, 'kreide'); b.ton(wort('dreißig') + .1, 'kreide'); b.plakette('Tag 30', von=wort('dreißig'))


@plan(ab='Dein', kulisse='insel_abend', licht='abend', lichtwerte=dict(sonne=(12, -58)), kamera=((-.15, -5.4, 1.05), (.15, 0, .74), 43), zoom=(1.0, 1.05), unschaerfe=.22, atmo='meer', boden='stein', treff='Möwe',
      satz='Dein bester Freund ist eine Möwe.', bild='Ben sitzt am Ufer, eine Moewe landet neben ihm', person='Ben', emotion='traurig -> froh', aktion='rueckt, schaut zur Moewe', dinge='Fass', hintergrund='Abendmeer, Turm', kam='halbtotal', lichtwort='Abendsonne', ton='moewe, fluegel')
def p08(b):
    q = b.figur('ben', -.75, -2.1, 12, 'boden_sitz', 'traurig'); t = wort('Möwe'); w = flug(b.t0 + .15, t, (3.4, -1.3, 2.5), (.50, -1.3, 0)); b.flach(lambda g, z: TI.moewe(g, z, -1, fliegt=z < t - .03, ruft=.9 if t + .12 < z < t + .42 else 0), 0, 0, 0, .78, weg=w); q.blick(b.t0 + .35, 26, -10); q.blick(t - .12, 24, 8); q.mimik(t - .02, 'froh'); b.ton(b.t0 + .2, 'fluegel', -3); b.ton(t + .12, 'moewe')


@plan(ab='Günther', kulisse='stube_tisch', licht='zimmer', lichtwerte=dict(sonne=(34, -56)), kamera=((-.12, -4.9, 1.15), (-.09, -.6, .93), 46), zoom=(1.0, 1.06), unschaerfe=.28, atmo='zimmer', boden='holz', treff='sag',
      satz='Günther, sag doch auch mal was!', bild='Ben und Moewe am Tisch, Karten', person='Ben, Moewe Guenther', emotion='flehend', aktion='beugt sich vor, haelt Karten; Moewe blinzelt', dinge='Karten, Tasse', hintergrund='Turmstube', kam='Zweier', lichtwort='Zimmersonne', ton='Stille, moewe')
def p09(b):
    def karten(g):
        for w, c in ((-22, '#d9242a'), (0, TINTE), (22, '#d9242a')): g.save(); g.rotate(w); tinte(g, rechteck(-.095, -.38, .19, .30, .02), P('#ffffff'), .014); g.drawPath(kreis(0, -.25, .04), P(c)); g.restore()
    karten = RQ.ding(karten)
    q = b.figur('ben', -.98, -1.70, 38, 'sitzen', 'cool'); q.sitz(-1, .33, 'sitzen', .01, yaw=42, lx=-.02, ly=.30, lh='griff', lding=karten, rx=.42, ry=.24); s = wort('sag'); q.pose(s - .10, 'sitzen', .26, yaw=46, lean=9, rx=.52, ry=.02, rh='flach', lx=-.02, ly=.34, lh='griff', lding=karten); q.mimik(s - .1, 'traurig'); b.sprich(q, wort('Günther'), wort('was', ende=True)); e = wort('was', ende=True); q.pose(e + .10, 'sitzen', .3, yaw=44, lean=-3, lx=-.02, ly=.30, lh='griff', lding=karten, rx=.3, ry=.34); q.mimik(e + .08, 'skeptisch')
    b.flach(lambda g, t: TI.moewe(g, t, -1, zu=e + .12 < t < e + .22 or s + .3 < t < s + .38), .98, -1.72, .33, MOEWE)


@plan(ab='Tag', kulisse='laterne_tag', licht='tag', lichtwerte=dict(sonne=(38, -40), kraft=3.0, schattenkraft=.45), kamera=((-.3, -4.1, 1.35), (-.25, 0, 1.30), 42), zoom=(1.0, 1.10), mitte=((.5, .5), (.44, .46)), unschaerfe=.25, atmo='wind', boden='holz', treff='Bart',
      satz='Tag siebzig. Du hast einen Bart.', bild='Ben putzt die Linse, dreht sich um: Vollbart', person='Ben mit Bart, Hoodie ausgeblichen', emotion='muede -> stolz', aktion='Umdrehen auf „Bart“', dinge='Lappen, Linse', hintergrund='Laternenraum', kam='halbnah, Zoom', lichtwort='Tag', ton='quietschen, wusch')
def p10(b):
    lappen = lambda g: tinte(g, kurve([(-.13, -.09), (.05, -.13), (.15, -.02), (.08, .12), (-.10, .10)], True), P('#f2c84a'), .014); q = b.figur('ben_bart', -.90, -1.0, 166, 'stehen', 'muede'); q.pose(b.t0 - 1, 'stehen', .01, yaw=166, rx=.66, ry=-.30, rh='flach', rding=lappen); q.tippen(b.t0, wort('einen'), 'r', .12, .26); t = wort('Bart'); q.pose(t - .24, 'huefte', .30, yaw=10, lding=None, rding=None); q.mimik(t - .1, 'stolz'); b.plakette('Tag 70', von=wort('siebzig')); b.ton(wort('siebzig'), 'plopp'); b.ton(t - .22, 'wusch'); q.nicken(t + .22, 1, 7)


@plan(ab='Und', kulisse='stube_bett', licht='zimmer', lichtwerte=dict(sonne=(34, -56)), kamera=((1.05, -4.5, 1.35), (1.1, -.4, .92), 42), zoom=(1.0, 1.05), unschaerfe=.25, atmo='zimmer', boden='holz', treff='Bett',
      satz='Und Günther hat dein Bett.', bild='Moewe unter der Decke mit Schlafmuetze, Ben daneben', person='Ben mit Bart, Moewe', emotion='skeptisch', aktion='verschraenkt die Arme, Blick in die Kamera', dinge='Bett, Muetze', hintergrund='Stube', kam='halbtotal', lichtwort='Zimmersonne', ton='schnarchen')
def p11(b):
    def m(g): tinte(g, kurve([(.02, -.84), (.17, -.96), (.36, -.86), (.30, -.99), (.10, -1.20), (-.20, -1.12), (-.28, -.98), (-.12, -1.03)], True), P('#4f7fc4'), .018); tinte(g, kreis(-.28, -.95, .055), P('#ffffff'), .016); strich(g, [(.03, -.85), (.18, -.93), (.35, -.87)], .06, '#ffffff')
    b.flach(lambda g, t: TI.moewe(g, t, -1, zu=True, hut=m), 1.72, -.42, .34, .66); q = b.figur('ben_bart', .26, -1.28, 34, 'stehen', 'skeptisch'); t = wort('Bett'); q.pose(wort('hat') - .1, 'verschraenkt', .28, yaw=30); q.blick(t - .05, -26, 0); q.mimik(t, 'cool'); b.ton(wort('hat'), 'schnarchen'); b.flach(lambda g, z: RQ.zzz(z, b.t0)(g), 1.35, -.40, 1.05, .5, schatten=0)


@plan(ab='Nacht', kulisse='insel_sturm', licht='nacht', lichtwerte=STURM, kamera=((4.5, -27, 3.2), (.2, 0, 5.0), 46), zoom=(1.0, 1.06), unschaerfe=.04, atmo='wind', boden='stein', treff='neunundneunzig',
      satz='Nacht neunundneunzig.', bild='Leuchtturm im Sturm, Lichtstrahl', person='-', emotion='-', aktion='Strahl kreist, Blitz', dinge='-', hintergrund='hohe Wellen', kam='Totale', lichtwort='Sturmnacht', ton='donner, Regen')
def p12(b):
    def s(g, t): u = (t - b.t0) / (b.t1 - b.t0); [EB.strahl(g, SX, SY - 27 * u, w0 + 40 * u, 1500, 6) for w0 in (168, -12)]
    b.ueber(s); b.regen(300); b.blitz(wort('neunundneunzig') + .55); b.plakette('Nacht 99', von=wort('neunundneunzig')); b.ton(wort('neunundneunzig'), 'plopp', -3)


@plan(ab='Sturm', kulisse='laterne_an', licht='lampe', lichtwerte=dict(oben='#14183c', unten='#3a4280', sterne=False, wolkenfarbe='#39427e'), kamera=((.15, -4.3, 1.3), (-.25, 0, 1.20), 45), zoom=(1.0, 1.03), unschaerfe=.18, atmo='regen_innen', boden='holz', treff='Sturm',
      satz='Sturm.', bild='Ben neben der Lampe, Blitz draussen', person='Ben mit Bart', emotion='angst', aktion='duckt sich beim Donner', dinge='Linse', hintergrund='dunkle Fenster', kam='halbnah', lichtwort='warme Lampe', ton='donner')
def p13(b): q = b.figur('ben_bart', -1.2, -1.05, 26, 'stehen', 'wach'); t = wort('Sturm'); q.pose(t + .08, 'ducken', .16, yaw=20); q.mimik(t + .06, 'angst'); q.zittern(t + .2, b.t1); b.blitz(t + .02, .3)


@plan(ab='Klack', kulisse='laterne_aus', licht='mond', lichtwerte=dict(kraft=1.25, himmel=.62, oben='#14183c', unten='#3a4280', sterne=False, wolkenfarbe='#39427e'), kamera=((.15, -4.3, 1.3), (-.25, 0, 1.20), 45), zoom=(1.03, 1.05), unschaerfe=.18, atmo='regen_innen', boden='holz', treff='Klack',
      satz='Klack.', bild='gleicher Ausschnitt, Lampe aus', person='Ben mit Bart', emotion='benommen', aktion='erstarrt, dreht den Kopf zur Lampe', dinge='Linse dunkel', hintergrund='dunkle Fenster', kam='halbnah, steht', lichtwort='nur Mond', ton='schalter, Stille')
def p14(b): q = b.figur('ben_bart', -1.2, -1.05, 20, 'ducken', 'angst'); t = wort('Klack'); q.pose(t + .12, 'stehen', .24, yaw=26, kyaw=18, nick=-8); q.mimik(t + .05, 'staunen'); b.ton(t, 'schalter' if False else 'tick', 6); b.ton(t + .05, 'schrumpfen', -4)


@plan(ab='Licht', kulisse='laterne_aus', licht='mond', lichtwerte=dict(kraft=1.25, himmel=.62, oben='#14183c', unten='#3a4280', sterne=False, wolkenfarbe='#39427e'), kamera=((-.55, -3.35, 1.30), (-.35, 0, 1.12), 38), zoom=(1.0, 1.10), unschaerfe=.45, atmo='regen_innen', boden='holz', treff='aus',
      satz='Das Licht ist aus.', bild='Bens Gesicht im Dunkeln', person='Ben mit Bart', emotion='bruellen/Panik', aktion='Haende an den Kopf', dinge='-', hintergrund='dunkle Linse', kam='Grossaufnahme, Zoom', lichtwort='Mond', ton='herz')
def p15(b): q = b.figur('ben_bart', -.52, -1.0, 4, 'stehen', 'staunen'); t = wort('aus'); q.pose(t - .12, 'kopf_halten', .24); q.mimik(t - .05, 'angst', mo=.8); q.zittern(t + .1, b.t1); b.ton(b.t0, 'herz'); b.blitz(t + .15)


@plan(ab='Und', kulisse='klippen', licht='nacht', lichtwerte=STURM, kamera=((1.2, -11.5, 2.4), (1.0, 8, 1.7), 48), zoom=(1.0, 1.07), mitte=((.5, .5), (.56, .5)), unschaerfe=.08, atmo='meer', boden='stein', treff='Schiff',
      satz='Und ein Schiff fährt direkt auf', bild='Schiff im Sturm, Bug zeigt auf die Felsen', person='-', emotion='-', aktion='Schiff kommt von links', dinge='Schiff', hintergrund='Wellen, Klippen', kam='Totale, Schwenk', lichtwort='Sturmnacht', ton='hupe tief, Wellen')
def p16(b): b.koerper(lambda x, y: KU_().schiff(x, y, -1.15, 0), lambda t: (-4.9 + (t - b.t0) * 2.0, 10.5), 'schiff'); b.regen(280); b.ton(wort('Schiff'), 'hupe', -4); b.blitz(b.t0 + .75)


def KU_(): import kueste; return kueste


def karte(b):
    u0 = wort('Felsen') - b.t0
    def f(g, t):
        EB.grund(g, 'violett', t); g.save(); g.translate(960, 540); g.rotate(-1.5); p = rechteck(-800, -430, 1600, 860, 14); EB.rahmen(g, p, '#efe0b8'); in_form(g, p, lambda: (g.translate(-800, -430), EB.seekarte(g, 1600, 860, False, ((.06, .16, .21), (.03, .92, .13), (.60, .10, .10), (.47, .84, .07), (.98, .98, .11))))); EB.F_struktur(g, p); [g.drawPath(poly(q, False), P(c_, a_, w_)) for x in (-267, 267) for q, c_, a_, w_ in (([(x, -430), (x, 430)], '#5a3a1c', .22, 5), ([(x + 5, -430), (x + 5, 430)], '#fff6da', .5, 4))]
        for i, (x, y, r) in enumerate(((470, 40, 120), (590, -70, 90), (560, 150, 100))): q = [(x - r, y + r * .6), (x - r * .72, y - r * .1), (x - r * .5, y - r * .5), (x - r * .2, y - r * .62), (x, y - r), (x + r * .3, y - r * .55), (x + r * .6, y - r * .3), (x + r * .75, y + r * .15), (x + r, y + r * .6)]; g.drawPath(kreis(x, y + r * .62, r * 1.35, r * .28), P('#f4fbff', .75)); o = poly(q); tinte(g, o, P('#fff', shader=verlauf((x - r, y - r), (x + r, y + r * .6), [(0, '#b9b2c0', 1), (.5, '#8d8794', 1), (1, '#5f586c', 1)])), 8); in_form(g, o, lambda: [strich(g, z, w_, c_, .6) for z, w_, c_ in (([(x, y - r), (x - r * .1, y - r * .3), (x + r * .08, y + r * .6)], 6, '#4a4458'), ([(x - r * .5, y - r * .5), (x - r * .42, y), (x - r * .55, y + r * .6)], 5, '#4a4458'), ([(x + r * .5, y - r * .3), (x + r * .44, y + r * .2), (x + r * .6, y + r * .6)], 5, '#4a4458'), ([(x - r * .8, y + r * .1), (x - r * .5, y - r * .42)], 9, '#dcd6e2'), ([(x - r * .3, y - r * .5), (x, y - r * .9)], 9, '#dcd6e2'))]); EB.F_struktur(g, o, 'teig', .7)
        k = clamp(t / (u0 + .15), 0, 1); n = int(11 * k); [strich(g, [(-560 + i * 84, 90 - i * 6), (-515 + i * 84, 87 - i * 6)], 15, '#d9242a') for i in range(n)]; x = -600 + 700 * k; g.save(); g.translate(x, 70 - 60 * k); g.rotate(4 * math.sin(t * 9)); ru = poly([(-110, 0), (120, -14), (84, 62), (-90, 62)]); tinte(g, ru, P('#2f5f9a'), 8); in_form(g, ru, lambda: (g.drawPath(rechteck(-130, 40, 280, 30), P('#c8402e')), g.drawPath(poly([(-120, 13), (130, 0)], False), P('#fbf4e4', 1, 6)), [tinte(g, kreis(z, 26, 8), P('#ffd98a'), 3) for z in (-60, -28, 4, 36)])); tinte(g, rechteck(-70, -70, 86, 70, 8), P('#fbf4e4'), 8); [tinte(g, rechteck(z, -52, 20, 24, 4), P('#6fb0dc'), 3) for z in (-60, -34, -8)]; tinte(g, rechteck(-52, -120, 30, 52, 4), P('#c8402e'), 7); g.drawPath(rechteck(-52, -102, 30, 12), P('#fbf4e4')); strich(g, [(60, -14), (60, -84)], 6); strich(g, [(60, -82), (110, -16)], 3); g.restore()
        if t > u0: z = 1 + 1.2 * max(0, 1 - (t - u0) / .12); g.save(); g.translate(520, 20); g.scale(z, z); [strich(g, q, w, c) for w, c in ((58, TINTE), (40, '#e8242a')) for q in ([(-90, -90), (90, 90)], [(-90, 90), (90, -90)])]; g.restore()
        g.restore()
    return f


@plan(ab='die', treff='Felsen', satz='die Felsen zu.', bild='Seekarte: rote Linie bis zum Kreuz auf den Felsen', person='-', emotion='-', aktion='Kreuz knallt auf „Felsen“', dinge='Seekarte', hintergrund='violetter Grund', kam='2D-Einblendung', lichtwort='-', ton='tick, bumm')
def p17(b): b.vollbild(karte(b)); b.ton(wort('Felsen'), 'bumm', -2)


@plan(ab='Du', kulisse='laterne_aus', licht='mond', lichtwerte=dict(kraft=1.25, himmel=.62, oben='#14183c', unten='#3a4280', sterne=False, wolkenfarbe='#39427e'), kamera=((.0, -3.9, 1.25), (.0, 0, 1.12), 41), zoom=(1.0, 1.06), unschaerfe=.30, atmo='regen_innen', boden='holz', treff='Taschenlampe',
      satz='Du hast nur noch deine Taschenlampe.', bild='Ben wuehlt, zieht eine kleine Taschenlampe, klick: an', person='Ben mit Bart', emotion='angst -> skeptisch', aktion='haelt sie hoch, knipst an', dinge='Taschenlampe', hintergrund='dunkle Linse', kam='halbnah', lichtwort='Mond + Lampe', ton='tick')
def p18(b):
    q = b.figur('ben_bart', -.55, -1.0, 12, 'offen', 'angst'); t = wort('Taschenlampe'); q.pose(wort('nur') - .1, 'halten_r', .30, yaw=24, rx=.52, ry=-.10, rh='griff', rr=-62, rding=RQ.taschenlampe(False)); q.ding(t + .02, 'r', RQ.taschenlampe(True)); q.blick(wort('nur'), 14, 6); q.mimik(t, 'skeptisch'); b.ton(wort('nur') - .05, 'wusch_leise'); b.ton(t, 'tick', 3)


@plan(ab='Hier', kulisse='galerie', licht='nacht', lichtwerte=STURM, kamera=((-.9, -5.6, 1.25), (-.2, 0, 1.18), 44), zoom=(1.0, 1.08), mitte=((.5, .5), (.47, .47)), unschaerfe=.15, atmo='wind', boden='stein', treff='Hier', wackel=[(24.2, .008)],
      satz='Hier! Hier drüben!', bild='Ben bruellt auf dem Umgang und schwenkt die Lampe, Moewe flattert', person='Ben mit Bart, Moewe', emotion='bruellen', aktion='schwenkt die Taschenlampe', dinge='Taschenlampe', hintergrund='Sturmsee', kam='halbtotal, Zoom', lichtwort='Sturmnacht', ton='schrei, fluegel, donner')
def p19(b):
    q = b.figur('ben_bart', -.70, -.9, -8, 'winken', 'bruellen'); L = RQ.taschenlampe(True); q.pose(b.t0 - 1, 'winken', .01, lh='griff', lding=L, lr=0, lx=-.62, ly=-.52, lb=-1, rx=.62, ry=-.30, rh='offen'); q.zusatz.append((b.t0, b.t1, lambda t: dict(lx=.10 * math.sin((t - b.t0) * 11), lr=24 * math.sin((t - b.t0) * 11), rx=.06 * math.sin((t - b.t0) * 11 + 1), rr=16 * math.sin((t - b.t0) * 11 + 1), kipp=4 * math.sin((t - b.t0) * 11), hy=.03 * abs(math.sin((t - b.t0) * 11))))); b.sprich(q, wort('Hier'), wort('Hier', ende=True)); b.sprich(q, wort('Hier', 2), wort('drüben', ende=True)); b.flach(lambda g, t: TI.moewe(g, t, -1, fliegt=True, ruft=abs(math.sin(t * 8))), 0, 0, 0, MOEWE, weg=lambda t: (.75 + .08 * math.sin(t * 5), -.6, .72 + .07 * math.sin(t * 9))); b.regen(300); b.blitz(b.t0 + .30); b.ton(b.t0 + .1, 'fluegel', -4); b.ton(wort('Hier', 2), 'moewe', -3)


@plan(ab='In', kulisse='bruecke', licht='lampe', lichtwerte=dict(sterne=False), kamera=((.0, -4.6, 1.25), (.0, -.4, 1.28), 42), zoom=(1.0, 1.07), unschaerfe=.25, atmo='regen_innen', boden='holz', treff='Sekunde',
      satz='In letzter Sekunde', bild='Kapitaen sieht das Licht und reisst das Steuerrad herum', person='Kapitaen, weisser Bart, Muetze', emotion='staunen -> bruellen', aktion='dreht das Rad', dinge='Steuerrad', hintergrund='Kommandobruecke', kam='halbnah', lichtwort='warme Lampe', ton='holzknarren, wusch')
def p20(b):
    t = wort('Sekunde'); w = lambda z: 0 if z < t - .1 else -190 * (1 - (1 - clamp((z - t + .1) / .75, 0, 1)) ** 2); q = b.figur('kapitaen', 0, -1.25, 4, 'halten', 'neutral'); q.pose(b.t0 - 1, 'halten', .01, lx=-.30, ly=.10, rx=.30, ry=.10, lh='faust', rh='faust'); q.mimik(b.t0 + .08, 'staunen'); q.pose(t - .12, 'halten', .30, yaw=-14, lean=-10, lx=-.20, ly=.40, rx=.12, ry=-.10, lh='faust', rh='faust'); q.mimik(t - .06, 'bruellen'); b.flach(steuerrad(w), 0, -1.45, .74, 1.42, von=b.t0); b.ton(t - .1, 'holzknarren', 3); b.ton(t, 'wusch')


@plan(ab='dreht', kulisse='klippen', licht='nacht', lichtwerte=STURM, kamera=((4.4, -4.0, 1.6), (3.2, 8, 1.5), 48), zoom=(1.0, 1.05), unschaerfe=.08, atmo='meer', boden='stein', treff='ab', wackel=[(26.05, .007)],
      satz='dreht es ab.', bild='Schiff zieht haarscharf an den Klippen vorbei', person='-', emotion='-', aktion='Bug dreht zur Kamera, Schiff gleitet nach links', dinge='Schiff', hintergrund='Klippen, Gischt', kam='Totale tief', lichtwort='Sturmnacht', ton='hupe, platsch')
def p21(b): b.koerper(lambda x, y: KU_().schiff(x, y, -1.15, 215), lambda t: (1.4 - (t - b.t0) * 2.2, 9.6 - (t - b.t0) * 1.4), 'schiff'); b.regen(280); b.ton(b.t0, 'wusch_gross'); b.ton(wort('ab.'), 'platsch'); b.ton(b.t0 + .3, 'hupe', -5)


MORGEN = dict(sonne=(20, -52), kraft=4.4, oben='#5f86d6', unten='#ffd9a8')
@plan(ab='Danke', kulisse='deck_zu', licht='abend', lichtwerte=MORGEN, kamera=((.25, -4.6, 1.3), (.1, 0, 1.18), 45), zoom=(1.0, 1.05), unschaerfe=.18, atmo='meer', boden='holz', treff='Danke',
      satz='Danke, Junge! Wir haben deine', bild='Kapitaen schuettelt Ben, Truhe steht da', person='Kapitaen, Ben mit Bart', emotion='froh / verlegen', aktion='Hand auf Bens Schulter, zeigt zur Truhe', dinge='Truhe', hintergrund='Deck, Morgenmeer, Turm', kam='Zweier', lichtwort='Morgensonne', ton='plumps')
def p22(b):
    k = b.figur('kapitaen', -.80, -.35, 24, 'offen', 'froh'); q = b.figur('ben_bart', 1.42, -.30, -28, 'stehen', 'muede'); t = wort('Danke'); k.pose(t - .06, 'jubeln_offen', .24, yaw=26); k.pose(wort('Wir') - .1, 'praesentieren', .28, yaw=18, rx=.52, ry=.26, rh='flach'); q.mimik(t + .3, 'verlegen'); q.blick(wort('Wir') + .15, -8, 12); q.mimik(wort('haben'), 'wach'); b.sprich(k, wort('Danke'), wort('Junge', ende=True)); b.sprich(k, wort('Wir'), wort('deine', ende=True)); b.plakette('Tag 100', von=t + .1); b.ton(t + .1, 'plopp')


@plan(ab='Million', kulisse='deck_auf', licht='abend', lichtwerte=MORGEN, kamera=((.75, -3.1, 1.45), (.62, .5, .72), 40), zoom=(1.0, 1.10), unschaerfe=.22, atmo='meer', boden='holz', treff='Million',
      satz='Million an', bild='Truhe offen, voller Geld', person='-', emotion='-', aktion='Geldscheine fliegen hoch, Glanz', dinge='Truhe, Geld', hintergrund='Deck', kam='nah, Zoom', lichtwort='Morgensonne', ton='geld, glitzern')
def p23(b):
    R = random.Random(2); b.ton(b.t0, 'geld', 2); b.ton(b.t0 + .05, 'glitzern')
    for i in range(7):
        x, v, w = R.uniform(-.45, .55), R.uniform(.9, 1.7), R.uniform(-160, 160); b.flach(lambda g, t, w=w: (g.rotate(w * (t - b.t0)), tinte(g, rechteck(-.17, -.085, .34, .17, .015), P('#8fca92'), .014), g.drawPath(kreis(0, 0, .045), P('#f4fbe8'))), 0, 0, 0, .8, schatten=0, weg=lambda t, x=x, v=v: (.55 + x * (1 + .8 * (t - b.t0)), .55, .62 + v * (t - b.t0 + .12) - 1.3 * (t - b.t0) ** 2))


@plan(ab='Bord', kulisse='deck_auf', licht='abend', lichtwerte=MORGEN, kamera=((1.0, -4.3, 1.35), (1.05, 0, 1.22), 40), zoom=(1.0, 1.06), unschaerfe=.30, atmo='meer', boden='holz', treff='Bord',
      satz='Bord!', bild='Ben jubelt, Guenther klaut ein Geldbuendel und fliegt weg', person='Ben mit Bart, Moewe', emotion='begeistert -> cool', aktion='Blick folgt der Moewe', dinge='Geldbuendel', hintergrund='Deck, Meer', kam='halbnah', lichtwort='Morgensonne', ton='moewe, fluegel')
def p24(b):
    q = b.figur('ben_bart', 1.35, -.55, -14, 'jubeln_offen', 'begeistert', muede=.1); q.pose(b.t0 + .34, 'schultern_tief', .22, yaw=16); q.mimik(b.t0 + .36, 'cool'); q.blick(b.t0 + .36, 18, -14); w = flug(b.t0 + .02, b.t1 + .25, (.35, -.2, .55), (3.6, .2, 2.3))
    def m(g, t): TI.moewe(g, t, 1, fliegt=True); g.save(); g.translate(.52, -.60); g.rotate(12); tinte(g, rechteck(-.14, -.08, .30, .17, .02), P('#7fc084'), .016); tinte(g, rechteck(-.02, -.085, .06, .18, .01), P('#fbf6ea'), .012); g.restore()
    b.flach(m, 0, 0, 0, .70, weg=w); b.ton(b.t0 + .05, 'fluegel'); b.ton(b.t0 + .30, 'moewe', 2)


MUSIK = [(0, 5.7, 'gross', -14, 0), (5.8, 7.8, 'alltag', -14, 0), (7.9, 12.3, 'schelmisch', -15, 0), (12.7, 15.7, 'albern', -15, 0), (15.8, 18.05, 'gefahr', -11, 8), (19.7, 26.7, 'jagd', -13, 0), (26.8, None, 'gross', -12, 20)]
VERGLEICH = [(1.0, '03_draussen:1,1', 'Tag am Meer'), (4.0, '04_raeume:1,1', 'Innenraum'), (9.9, '03_draussen:2,1', 'Abend'), (11.6, '04_raeume:2,1', 'Stube'), (18.4, '04_raeume:3,1', 'dunkles Zimmer'), (24.3, '03_draussen:3,1', 'Nacht')]

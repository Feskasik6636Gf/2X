"""Testfilm 1: In deiner Stadt hat jeder nur 100 Woerter am Tag."""
from regie import *

FIG.update(
    ben=figur('held'),
    lehrer=figur('mann', haar='seite', haarfarbe='#8f8798', brille=True, bart='schnauz', oben='weste', obenfarbe='#6a4f9a', innen='#f4efe6', schmuck=('krawatte',), unten='jeans', untenfarbe='#4a4458', duenn=.35, alt=.5),
    emil=figur('dick', beine=.86, rumpf=.86, mass=1.02, haar='locken', haarfarbe='#c9562a', oben='streifen', obenfarbe='#3f9a6a', untenfarbe='#3a4f8a'),
    mutter=figur('frau', haar='dutt', haarfarbe='#7a3a1e', oben='mantel', obenfarbe='#2f8f8a', muede=.75),
    polizist=figur('mann', hut=('polizei', '#2f4f9a'), bart='schnauz', haarfarbe='#4a2a1e', oben='jacke', obenfarbe='#2f4f9a', untenfarbe='#232c50'),
    dame=figur('frau', haar='lang', haarfarbe='#e2a83a', oben='kleid', obenfarbe='#c9508a'),
    eismann=figur('mann', haar='kurz', haarfarbe='#6b3410', bart='schnauz', hut='koch', oben='hemd', obenfarbe='#f4f1ea', schmuck=('schuerze',)))


# ---------------------------------------------------------------- Zaehler ueber dem Kopf: das Gesetz der Welt
def marke(*werte, y=-.80):
    """werte = (Zeit, Zahl). Die Zahl springt mit kleinem Hopser um."""
    def f(g, t):
        n, t0 = werte[0][1], -9
        for a, v in werte:
            if t >= a: n, t0 = v, a
        k = 1 + .22 * max(0, 1 - (t - t0) / .16); b = max(.42, breite(str(n), .30) + .24); g.save(); g.translate(0, y); g.scale(k, k); p = plus(rechteck(-b / 2, -.20, b, .40, .14), poly([(-.06, .17), (.06, .17), (0, .29)])); tinte(g, p, P('#ffffff' if n > 3 else '#ffe1dc'), .022); text(g, str(n), 0, .11, .30, TINTE if n > 3 else '#d9242a'); g.restore()
    return f


def schild_100(g, w, h):
    c = '#1f3f8a'; q = w; g.clear(farbe('#ffffff')); g.drawPath(kreis(w / 2, h / 2, q * .5), P('#d8232a')); g.drawPath(kreis(w / 2, h / 2, q * .39), P('#ffffff')); p = plus(rechteck(q * .22, h * .30, q * .56, h * .32, q * .08), poly([(q * .36, h * .58), (q * .50, h * .58), (q * .36, h * .74)])); g.drawPath(p, P(c)); text(g, '100', q * .5, h * .53, q * .23, '#ffffff')


# ---------------------------------------------------------------- Kulissen
def _welt():
    from natur import baum, busch, topfpflanze, wiese, blumen, boden, stein, hecke
    from haeuser import haus, laden, strasse, platz, laterne, bank, wimpel, brunnen, turm, pfosten_schild, hochhaus, zaun, tafel, schriftzug, markise, haustuer, fenster
    import welt, moebel, raeume, fahrzeuge, deko
    return locals()


@kulisse
def markt():
    globals().update(_welt()); platz(46, 46, 10); haus(-8.6, 7.5, 0, 5.4, 5, 2, '#f0cf6a', '#2f7f86', seed=3); haus(-3.0, 9.0, 0, 5.2, 5, 3, '#e9a46c', '#5f8a55', shop=('BUCHLADEN', '#2f6f8a'), seed=5); haus(2.7, 9.4, 0, 5.4, 5, 2, '#eadcbc', '#c22e22', shop=('BLUMEN', '#3f8a5a'), seed=8); haus(8.6, 7.6, 0, 5.6, 5, 3, '#9fb58c', '#2f6fb8', seed=11, balkon=True); turm(.0, 21, 0, 11.5, 2.6)
    haus(-10.5, 1.0, 62, 5, 5, 3, '#e8b7a0', '#3c8a6a', seed=12); haus(10.6, 1.0, -62, 5, 5, 2, '#f3e6c8', '#8a4a2a', seed=14)
    brunnen(2.9, 4.6, 0, .85); laterne(-3.3, 5.2); laterne(5.4, 5.6); bank(-5.2, 5.2, 0, 20); wimpel((-8, 6.8, 5.2), (0, 8.2, 5.0), 18); wimpel((0, 8.2, 5.0), (8, 6.8, 5.4), 18); pfosten_schild(-1.55, 1.6, schild_100, 's100', 0, 2.55, 1.10); baum(-6.6, 4.2, 0, 3.2, seed=2); baum(7.2, 4.4, 0, 3.4, seed=6); [busch(x, 7.0, 0, .35, seed=i) for i, x in enumerate((-5.9, 5.6))]


@kulisse
def klasse():
    globals().update(_welt())
    def m(g, w, k): g.clear(farbe('#2f5d4e')); text(g, 'Reden kostet!', w * .5, k * .34, k * .20, '#f2f5ee', 'hand'); text(g, '1 Wort = 50 €', w * .5, k * .68, k * .17, '#ffe08a', 'hand'); strich(g, [(w * .30, k * .41), (w * .5, k * .43), (w * .70, k * .40)], 5, '#f2f5ee', .9)
    raeume.klassenzimmer(m, 'reden')


@kulisse
def klasse_hinten():
    globals().update(_welt()); raeume.raum(7.4, 5.6, 2.9, '#6fa39a', '#f4e8c8', welt.dielen('#c99a5a', '#b88646'), fenster_rechts=(-1.6, .9, 1.7, 1.5), muster='punkte', muster_farbe='#e9b23a'); moebel.regal(-2.4, -.2, 0, 1.3, 1.5, .32, 0, '#b9793e', 4); moebel.bild_wand(-.5, 0, 1.85, .95, .62, 'boot', '#c8352a'); moebel.bild_wand(.9, 0, 1.8, .62, .8, 'blume', '#2f6fb8'); moebel.uhr(2.0, 0, 2.2, .18, 9, 41); deko.girlande((-3.6, -.05, 2.78), (3.6, -.05, 2.78), 30, .16); deko.heizkoerper(.35, .16, 1.3); deko.pinnwand(1.95, 1.55, .95, .62, seed=2); deko.kinderbilder(-.45, 1.26, 5, 1.70, seed=4); deko.steckdose(1.40); [deko.ranzen(x, -.28, 0, c, r) for x, c, r in ((-1.15, '#d9342a', 14), (-.75, '#e9b23a', -8), (1.45, '#3c8a6a', -12))]; moebel.kommode(2.6, -.25, 0, 1.1, .8, .42, 0, '#b9793e'); topfpflanze(2.9, -.25, .8, .6, '#f1ece0', 4); [moebel.tisch(x, -2.35, 0, 1.15, .5, .56, '#d9b080') for x in (-1.45, 0, 1.45)]; [moebel.buch(x + .3, -2.4, .56, 10, c) for x, c in ((-1.45, '#c8352a'), (0, '#2f6fb8'), (1.45, '#e9b23a'))]


@kulisse
def pizzeria():
    globals().update(_welt()); strasse(40, 4.6, 0.2, 2.3); haus(0, 4.6, 0, 6.2, 5, 3, '#f0cf6a', '#c22e22', shop=('PIZZERIA', '#c8352a'), seed=21); haus(-6.2, 4.6, 0, 5.8, 5, 2, '#9fb58c', '#8a4a2a', seed=22); haus(6.3, 4.6, 0, 5.9, 5, 2, '#e9a46c', '#2f7f86', seed=24); laterne(-3.4, 3.1, .12); topfpflanze(3.0, 3.6, .12, .9, seed=3); topfpflanze(-2.95, 3.7, .12, .8, seed=5)
    moebel.tisch(1.9, 3.0, .12, .8, .8, .62, rund_=True); moebel.stuhl(2.6, 3.0, .12, -90); fahrzeuge.roller(-1.9, 3.1, .12, 12, '#2f8f7a')


@kulisse
def park():
    globals().update(_welt()); from natur import weg, rundbeet, teich, lattenzaun, spielplatz, wald, hecke; boden(80, 80); weg(((-12, .3), (-4, .1), (4, .2), (12, .5)), 2.3); weg(((2.6, 1.2), (.6, 4.6), (-3.2, 8.5), (-9, 11.5), (-17, 12.5)), 1.5, .010, seed=4)
    def rand(a, b): import numpy as np; x = np.interp(b, (1.2, 4.6, 8.5, 11.5, 12.5), (2.6, .6, -3.2, -9, -17)); return (np.abs(b - .2) > 1.25) & ((np.abs(a - x) > 1.35) | (b < 1.2))
    import detail; detail.rasen(-9, 9, -3, 13, 66000, seed=3, nah=.6, blumen=.03, steine=90, frei=lambda a, b: ~rand(a, b))
    [baum(x, y, 0, h, seed=i, fein=f) for i, (x, y, h, f) in enumerate(((-5.4, 5.8, 3.7, 1), (-1.7, 13.5, 4.2, .7), (5.2, 7.2, 3.9, 1), (9, 12, 4.6, .7), (-11, 14.5, 4.6, .6)))]; [busch(x, y, 0, .5, seed=i, bluehend=c) for i, (x, y, c) in enumerate(((-4.4, 4.3, None), (3.5, 5.6, ('#e94f8a', '#ffd24a')), (6.6, 5.3, None), (-7.2, 5.4, ('#ffffff', '#ffd24a'))))]; bank(-2.6, 2.3); bank(4.3, 9.4, 0, -12); laterne(-4.0, 2.2); laterne(2.6, 7.4); rundbeet(-.6, 7.3, .95); rundbeet(7.6, 9.5, .8, 5); teich(3.2, 13.6, 3.0); spielplatz(-6.6, 13.2, 0, 14); lattenzaun(-24, 24, 19); wald(-26, 26, 25, 27, 3)
    [haus(x, y, 0, b, 5, s_, c, l, seed=i, schmuck=0, dachfarbe=d) for i, (x, y, b, s_, c, l, d) in enumerate(((-15, 31, 7, 2, '#e9a46c', '#5f8a55', '#b5503a'), (-6.6, 32, 6.4, 3, '#f0cf6a', '#2f7f86', '#8a4a5a'), (1.6, 33, 6.6, 2, '#eadcbc', '#c22e22', '#c65a35'), (9.4, 32, 6.2, 3, '#a9c4a0', '#2f6fb8', '#a8482f'), (17, 31, 6.6, 2, '#e8b7a0', '#3c8a6a', '#c65a35')))]; turm(-2.6, 44, 0, 15, 3)
    fahrzeuge.eiswagen(1.75, 1.35)


@kulisse
def zimmer(): globals().update(_welt()); raeume.wohnzimmer(True)


@kulisse
def diele(): globals().update(_welt()); raeume.flur('#c8352a', True); moebel.lampe_tisch(-1.05, -.26, .78, True, watt=22)


# ---------------------------------------------------------------- Plaene
@plan(ab=0, kulisse='markt', atmo='platz', boden='stein', licht='tag', lichtwerte=dict(sonne=(40, -48)), kamera=((-.6, -5.9, 1.5), (-.2, 4, 1.62), 46), zoom=(1.0, 1.07), mitte=((.5, .5), (.47, .53)), unschaerfe=.10, treff='Stadt', satz='In deiner Stadt hat jeder nur', bild='Marktplatz am Tag, Verbotsschild mit Sprechblase 100, Leute mit Zahlen ueber dem Kopf gehen vorbei', person='Ben: schwarzes Wuschelhaar, gruener Hoodie mit Fragezeichen; vier Buerger', emotion='ruhig, normaler Tag', aktion='Ben geht von links ins Bild, Buerger gehen vorbei', dinge='Gesetzesschild, Zahlenmarken', hintergrund='Haeuser, Brunnen, Turm, Wimpel', kam='weit, langsame Fahrt hinein', lichtwort='Sonne von links, 40 Grad', ton='Platz, Vogel, Musik beginnt')
def p01(b):
    ben = b.figur('ben', x=-2.9, y=1.1, yaw=60).gehe(-.6, 2.2, -.35, 1.1); ben.blick(wort('Stadt') - .02, 6, -10).mimik(wort('Stadt'), 'grinsen'); ben.dazu(0, 99, 'kopf', marke((0, 100), y=-1.02)); S = b.menge(4, -4.4, 4.4, 2.6, 4.2, 7)
    for i, (q, n, z) in enumerate(zip(S, (74, 31, 88, 12), (.8, .8, .8, -.5))): q.dazu(0, 99, 'kopf', marke((0, n))); q.gehe(-1, 3.2, q.x + z * 1.6, q.y)


@plan(ab='nur', kulisse='markt', atmo='platz', boden='stein', licht='tag', lichtwerte=dict(sonne=(40, -48)), kamera=((.3, -3.6, 1.15), (-.12, 0, 1.16), 41), zoom=(1.0, 1.05), unschaerfe=.42, treff='hundert', satz='nur hundert Woerter am Tag.', bild='Ben halbnah, zeigt auf die Zahl ueber seinem Kopf, sie faellt von 100 auf 99', person='Ben', emotion='cool, dann kurz erschrocken', aktion='zeigt nach oben, sagt Hm, Zahl springt', dinge='Zahlenmarke', hintergrund='Gesetzesschild, Haeuser unscharf', kam='halbnah, leichter Zoom hinein', lichtwort='Sonne von links', ton='Plopp auf Zahl')
def p02(b):
    ben = b.figur('ben', x=.25, y=0, yaw=12); h = wort('hundert'); ben.pose(h - .06, 'zeigen_hoch', .28).blick(h - .1, -8, -8); ben.dazu(0, 99, 'kopf', marke((0, 100), (wort('Tag'), 99), y=-1.02)); ben.mimik(wort('Tag') + .06, 'staunen'); b.ton(h, 'plopp'); b.ton(wort('Tag'), 'tick')


@plan(ab='Jedes', kulisse='markt', atmo='platz', boden='stein', licht='tag', lichtwerte=dict(sonne=(40, -48)), kamera=((1.1, -3.7, 1.25), (1.25, 1.2, 1.24), 42), zoom=(1.0, 1.04), unschaerfe=.42, treff='mehr', satz='Jedes Wort mehr kostet', bild='Dame plappert, ihre Zahl faellt auf 0, der Polizist haelt die Hand auf', person='Dame: rosa Kleid; Polizist: Schnauzbart, Muetze', emotion='froh -> ertappt; Polizist streng', aktion='Zahl 2,1,0; Polizist hebt Stopp-Hand', dinge='Zahlenmarke', hintergrund='Brunnen, Laeden', kam='halbnah zu zweit, steht fast', lichtwort='Sonne von links', ton='Geplapper, Trillerpfeife')
def p03(b):
    d = b.figur('dame', x=.55, y=0, yaw=32, mimik='froh', pose='offen'); d.sprich(b.t0, wort('mehr') + .1); m = wort('mehr'); d.dazu(0, 99, 'kopf', marke((0, 2), (b.t0 + .22, 1), (m, 0))); d.pose(m + .14, 'erschrocken', .2).mimik(m + .14, 'angst')
    q = b.figur('polizist', x=1.95, y=.15, yaw=-38, mimik='skeptisch', pose='verschraenkt'); q.pose(m - .02, 'stopp', .24, yaw=-38, lx=-.54, ly=-.12, lb=-1, lh='winken', lr=70, rx=.07, ry=.69, rh='ruhe', rb=-1, rr=0).mimik(m, 'wuetend'); b.ton(m, 'pfeife', -4)


@plan(ab='fünfzig', treff='fünfzig', satz='fünfzig Euro.', bild='Strafzettel gross in der Hand: 50 Euro', person='grosse Hand mit blauem Aermel des Polizisten', emotion='trocken', aktion='Zettel schnellt hoch, Stempel knallt auf Euro', dinge='Strafzettel, Stempel', hintergrund='oranger weicher Grund', kam='2D-Einblendung', lichtwort='weich', ton='Papier, Stempel')
def p04(b):
    s = wort('Euro') - b.t0
    def f(g, t):
        def bild(g, t): text(g, '1 Wort zu viel', 0, -40, 84, '#33277a', 'halb'); strich(g, [(-420, 10), (420, 10)], 6, '#b9b2d6')
        EB.zettel(['50 €'], 'orange', font='fett', fg='#d9242a', gr=250, aermel='#2f4f9a', bild=bild)(g, t); u = (t - s) / .16
        if u > 0: k = 1 + 1.6 * max(0, 1 - u); g.save(); g.translate(1420, 200); g.rotate(9); g.scale(k, k); g.drawPath(rechteck(-210, -62, 420, 124, 14), P('#d9242a', min(1, u) * .9, 10)); text(g, 'STRAFE', 0, 34, 92, '#d9242a', a=min(1, u) * .9); g.restore()
    b.vollbild(f); b.ton(b.t0, 'papier'); b.ton(wort('Euro'), 'stempel')


@plan(ab=lambda: 0, kulisse='klasse', atmo='klasse', boden='holz', licht='zimmer', lichtwerte=dict(sonne=(32, -62)), kamera=((.5, -6.7, 2.15), (.35, -.9, 1.22), 50), zoom=(1.0, 1.06), mitte=((.5, .5), (.54, .48)), unschaerfe=.16, treff='spart', satz='Dein Lehrer spart.', bild='Klassenzimmer, Lehrer steht stumm vor der Tafel, Kinder von hinten', person='Lehrer: Weste, Brille, Schnauzer; Ben und zwei Kinder von hinten', emotion='wichtig', aktion='Lehrer verschraenkt die Arme', dinge='Zahlenmarke 7, Tafel, Tische', hintergrund='Tafel, Uhr, Bilder', kam='weit, langsam hinein', lichtwort='Sonnenfleck von links', ton='Stille, Uhr tickt')
def p05(b):
    l = b.figur('lehrer', x=1.05, y=-.95, yaw=-18, mimik='stolz', pose='huefte'); l.pose(wort('spart') - .05, 'verschraenkt', .3); l.dazu(0, 99, 'kopf', marke((0, 7)))
    for x, y, f in ((-1.9, -3.62, figur('teen', haar='zopf', haarfarbe='#e2a83a', oben='pulli', obenfarbe='#7a6ab8')), (0., -3.62, 'ben'), (1.9, -3.62, figur('teen', haar='kurz', haarfarbe='#3a2430', oben='shirt', obenfarbe='#e9a42e'))): q = b.figur(f, x=x, y=y, yaw=172); q.sitz(-5, .34, 'sitzen', .01, yaw=172)
    b.ton(b.t0, 'uhr', -6)


@plan(ab=lambda: 0, kulisse='klasse', atmo='klasse', boden='holz', licht='zimmer', lichtwerte=dict(sonne=(32, -62)), kamera=((.75, -3.7, 1.38), (1.0, -.6, 1.53), 44), zoom=(1.0, 1.10), unschaerfe=.45, wackel=[], treff='Test', satz='Er sagt nur: Test!', bild='Lehrer nah, holt Luft, bruellt', person='Lehrer', emotion='ruhig -> bruellt', aktion='holt Luft, Finger schnellt hoch, Zahl 7 auf 6', dinge='Zahlenmarke', hintergrund='Tafel', kam='nah, Zoom hinein, Ruck beim Wort', lichtwort='Sonne von links', ton='Einatmen, Knall')
def p06(b):
    T = wort('Test'); b.plan.wackel = [(T, .010)]; l = b.figur('lehrer', x=1.05, y=-.95, yaw=-8, mimik='cool', pose='verschraenkt'); l.pose(wort('nur'), '', .45, lean=-5, ky=-.03, kyaw=6).mimik(wort('nur'), 'neutral', bl=.06, br=.06, lid=.1); l.pose(T - .06, 'zeigen_hoch', .2, yaw=-8).mimik(T - .04, 'bruellen', .1); b.sprich(l, T, wort('Test', ende=True)); l.dazu(0, 99, 'kopf', marke((0, 7), (T, 6))); b.ton(T, 'knall', -3)


@plan(ab=lambda: 0, kulisse='klasse_hinten', atmo='klasse', boden='holz', licht='zimmer', lichtwerte=dict(sonne=(32, 58)), kamera=((0, -5.9, 1.3), (0, -1.6, 1.0), 53), zoom=(1.02, 1.06), unschaerfe=.22, satz='(Pause)', bild='Drei Schueler in der Bank erschrecken nacheinander', person='Ben in der Mitte, Maedchen mit Zopf, Junge mit kurzem Haar', emotion='Schreck', aktion='Haende an den Kopf, Mund auf, versetzt um 3-6 Bilder', dinge='Buecher, Tische', hintergrund='Regal, Bilder, Uhr', kam='halbnah, steht', lichtwort='Sonne von rechts', ton='Raunen')
def p07(b):
    for i, (x, f) in enumerate(((-1.45, figur('teen', haar='zopf', haarfarbe='#e2a83a', oben='pulli', obenfarbe='#7a6ab8', wimpern=True)), (0., 'ben'), (1.45, figur('teen', haar='kurz', haarfarbe='#3a2430', oben='shirt', obenfarbe='#e9a42e')))):
        q = b.figur(f, x=x, y=-1.95, yaw=(8, 0, -8)[i], mimik='cool'); q.sitz(-5, .34, 'tisch', .01, yaw=(8, 0, -8)[i]); t = b.t0 + .06 + .11 * (1, 0, 2)[i]; q.sitz(t, .36, ('mund_zu', 'kopf_halten', 'erschrocken')[i], .2, sitz=1, yaw=(8, 0, -8)[i]).mimik(t, ('angst', 'staunen', 'angst')[i], .1); q.dazu(t, t + .4, 'kopf', RQ.schreck_h(t) if hasattr(RQ, 'schreck_h') else (lambda g, u, t=t: RQ.schreck(u, t)(g)))
    b.ton(b.t0 + .06, 'raunen', -4)


@plan(ab=lambda: 0, kulisse='pizzeria', atmo='strasse', boden='stein', licht='tag', lichtwerte=dict(sonne=(46, -40)), kamera=((.2, -3.0, 1.3), (.15, 4, 1.34), 44), zoom=(1.0, 1.05), unschaerfe=.16, treff='Emil', satz='Dein Freund Emil hat um acht Uhr schon', bild='Vor der Pizzeria redet Emil wild auf den Wirt ein, die Zahl rast nach unten', person='Emil: rund, rote Locken, gruen gestreift; Wirt: Kochmuetze', emotion='begeistert; Wirt ueberrollt', aktion='Emil fuchtelt, zaehlt Belaege auf', dinge='Zahlenmarke', hintergrund='Pizzeria mit Markise, Roller', kam='in voller Groesse, leicht hinein', lichtwort='Morgensonne von links', ton='Geplapper schnell')
def p08(b):
    e = b.figur('emil', x=-.55, y=2.75, z=.12, yaw=28, mimik='froh', pose='offen'); t = b.t0
    for i, n in enumerate(('jubeln_offen', 'zeigen', 'offen', 'finger')): e.pose(t + .1 + i * .36, n, .26, yaw=28)
    e.sprich(t - .1, b.t1); e.dazu(0, 99, 'kopf', marke(*[(t + .07 * i, 100 - int(3.2 * i)) for i in range(28)])); w = b.figur('eismann', x=.95, y=2.85, z=.12, yaw=-26, mimik='wach', pose='stehen', obenfarbe='#f4f1ea'); w.pose(wort('acht'), 'achsel', .3, yaw=-26).mimik(wort('acht'), 'skeptisch'); w.dazu(0, 99, 'kopf', marke((0, 93), y=-1.28))


@plan(ab=lambda: 0, kulisse='pizzeria', atmo='strasse', boden='stein', licht='tag', lichtwerte=dict(sonne=(46, -40)), kamera=((-.1, .2, 1.35), (-.1, 4, 1.42), 40), zoom=(1.0, 1.10), unschaerfe=.42, treff='achtundneunzig', satz='achtundneunzig verbraucht.', bild='Emil nah: Zahl bleibt bei 2 stehen, er presst die Haende auf den Mund', person='Emil', emotion='Hochgefuehl -> Schreck', aktion='erstarrt, Haende auf den Mund', dinge='Zahlenmarke 2 rot', hintergrund='Pizzeria unscharf', kam='nah, Zoom hinein', lichtwort='Morgensonne', ton='Plattenspieler stoppt')
def p09(b):
    a = wort('achtundneunzig'); e = b.figur('emil', x=0, y=2.75, z=.12, yaw=6, mimik='froh', pose='jubeln_offen'); e.sprich(b.t0, a + .12); e.dazu(0, 99, 'kopf', marke((0, 9), (b.t0 + .06, 7), (b.t0 + .12, 5), (a, 2))); e.pose(a + .16, 'mund_zu', .2, yaw=6).mimik(a + .12, 'angst'); e.blick(a + .75, 0, -9, .2); b.ton(a, 'stopp')


@plan(ab=lambda: 0, treff='Pizza', satz='Für eine Pizza.', bild='Riesige Pizza mit viel zu vielen Belaegen', person='-', emotion='absurd', aktion='Belaege regnen im Takt darauf, Schild 98 Woerter', dinge='Pizza, Salami, Pilze, Oliven', hintergrund='roter weicher Grund', kam='2D-Einblendung von oben', lichtwort='weich', ton='Plopp x5')
def p10(b):
    import random; R = random.Random(4); Q = [(i * 2.39996, 345 * ((i + .8) / 64) ** .5, R.choice('SSPOBKP'), R.uniform(0, 360)) for i in R.sample(range(64), 64)]
    def f(g, t):
        EB.grund(g, 'rot', t); g.save(); g.translate(960, 560); k = EB.pop(t, 0, .22); g.scale(k, k); g.rotate(-4 + 5 * t); tinte_ = EB.rahmen; EB.schatten(g, kreis(0, 0, 505), .5, 34); tinte(g, kreis(0, 0, 505), P('#b9783c'), 7); [g.drawPath(kreis(0, 0, 60 + 34 * i), P('#8a5224', .45, 4)) for i in range(14)]; EB.F_struktur(g, kreis(0, 0, 505)); tinte_(g, kreis(0, 0, 455), '#d9963f', art='teig'); [g.drawPath(kreis(math.cos(q) * r_, math.sin(q) * r_, w_, w_ * .8), P(c_, a_, blur=7)) for q, r_, w_, c_, a_ in [(R2.uniform(0, 6.3), R2.uniform(408, 440), R2.uniform(12, 34), R2.choice(('#8a4a1c', '#f3c27a', '#a8602a')), R2.uniform(.35, .7)) for R2 in [random.Random(2)] for _ in range(46)]]; g.drawPath(kreis(0, 0, 400), P('#c8402a')); kaese = kurve([(math.cos(q * .157) * (386 + 9 * math.sin(q * 2.3)), math.sin(q * .157) * (386 + 9 * math.sin(q * 2.3))) for q in range(40)], True); g.drawPath(kaese, P('#f6c552')); [in_form(g, kaese, lambda c_=c_, z_=z_: [g.drawPath(kreis(R3.uniform(-370, 370), R3.uniform(-370, 370), R3.uniform(18, 70), R3.uniform(14, 46)), P(c_, .55, blur=9)) for R3 in [random.Random(z_)] for _ in range(34)]) for z_, c_ in enumerate(('#fbe08e', '#e9a63a', '#fff0b4', '#d98a34'))]; EB.F_struktur(g, kaese, 'teig')
        for i, (w, r, a, d) in enumerate(Q):
            u = clamp((t - .10 - i * .012) / .14, 0, 1)
            if u <= 0: continue
            g.save(); g.translate(math.cos(w) * r, math.sin(w) * r - 260 * (1 - u) ** 2); g.rotate(d); s = 1 + .5 * (1 - u); g.scale(s, s)
            g.drawPath(kreis(5, 8, 46), P('#6a1a10', .28, blur=6))
            if a == 'S': tinte(g, kreis(0, 0, 50), P('#fff', shader=radial((-14, -16), 74, [(0, '#ea5a40', 1), (1, '#b02a20', 1)])), 6); g.drawPath(kreis(0, 0, 43), P('#8a1c18', .55, 4)); [g.drawPath(kreis(x, y, 6), P('#f3a08a')) for x, y in ((-16, -12), (14, 8), (-4, 20), (18, -18))]
            elif a == 'P': tinte(g, plus(kreis(0, -12, 34, 24), rechteck(-10, -6, 20, 38, 8)), P('#f1e2c8'), 6)
            elif a == 'O': tinte(g, minus(kreis(0, 0, 20), kreis(0, 0, 8)), P('#3a3550'), 5)
            elif a == 'B': tinte(g, kurve([(-34, 0), (0, -16), (34, 0), (0, 16)], True), P('#4f9a3a'), 5)
            else: tinte(g, rechteck(-20, -20, 40, 40, 8), P('#ffe9a0'), 5)
            g.restore()
        g.restore(); EB.plakette(g, '98 Wörter', 1500, 170, 78, EB.pop(t, wort('Pizza') - b.t0), True)
    b.vollbild(f); [b.ton(b.t0 + .1 + i * .12, 'plopp', -6) for i in range(4)]


@plan(ab=lambda: 0, kulisse='park', atmo='park', boden='gras', licht='tag', lichtwerte=dict(sonne=(44, -46)), kamera=((-.9, -3.1, 1.29), (-.75, 1, 1.21), 40), zoom=(1.0, 1.05), unschaerfe=.36, treff='schlauer', satz='Du bist schlauer.', bild='Park: Ben halbnah, tippt sich an den Kopf und zieht einen Block hervor', person='Ben', emotion='stolz, schlau', aktion='Finger an die Stirn', dinge='Zahlenmarke 86', hintergrund='Baeume, Bank, Haeuser fern', kam='halbnah, leicht hinein', lichtwort='Sonne von links', ton='Vogel, Ping')
def p11(b):
    ben = b.figur('ben', x=-.95, y=0, yaw=10); s = wort('schlauer'); ben.pose(s - .1, 'schlau', .26, yaw=10).mimik(s - .1, 'stolz'); ben.dazu(0, 99, 'kopf', marke((0, 86), y=-1.02)); b.ton(s, 'ping', -4)


@plan(ab=lambda: 0, kulisse='park', atmo='park', boden='gras', licht='tag', lichtwerte=dict(sonne=(44, -46)), kamera=((.75, -3.3, 1.35), (.85, 1, 1.16), 42), zoom=(1.0, 1.05), unschaerfe=.22, treff='Zettel', satz='Du schreibst alles auf Zettel.', bild='Am Eiswagen haelt Ben einen Zettel hoch: 2 Kugeln, bitte!', person='Ben; Eismann mit Bart, Kochmuetze', emotion='schlau; Eismann staunt und lacht', aktion='Ben reisst den Zettel hoch, Eismann beugt sich vor', dinge='Zettel, Eiswagen', hintergrund='Park', kam='halbnah zu zweit', lichtwort='Sonne von links', ton='Papier, Lachen')
def p12(b):
    z = wort('Zettel'); ben = b.figur('ben', x=.10, y=.0, yaw=24, pose='halten_r'); zettel = RQ.papier('2 Kugeln,\nbitte!', .78, .56, griff='unten', linien=False); ben.pose(-1, 'schreiben', .01, yaw=24, rx=.18, ry=.20, nick=12); ben.ding(-1, 'r', RQ.papier('', .30, .24)); ben.ding(z - .10, 'r', zettel).pose(z - .10, 'halten_hoch', .24, yaw=24, rx=.60, ry=.16, rr=0, rding=zettel).mimik(z, 'grinsen'); ben.dazu(0, 99, 'kopf', marke((0, 86), y=-1.02))
    e = b.figur('eismann', x=1.72, y=1.95, yaw=-26, mimik='neutral'); e.mimik(z + .2, 'staunen'); e.pose(z + .18, 'daumen', .26, yaw=-26); b.ton(z, 'papier')


@plan(ab=lambda: 0, kulisse='zimmer', atmo='abend', boden='holz', licht='lampe', kamera=((.35, -5.5, 1.35), (.7, -.6, .90), 45), zoom=(1.0, 1.06), mitte=((.5, .5), (.55, .52)), unschaerfe=.14, treff='Abend', satz='Und am Abend hast du noch', bild='Wohnzimmer bei Lampenlicht, Ben laesst sich aufs Sofa fallen', person='Ben', emotion='zufrieden, muede', aktion='geht zum Sofa und setzt sich', dinge='Fernseher, Teppich, Lampe', hintergrund='Blumentapete, Pflanze, Bilder', kam='weit, langsam hinein', lichtwort='Stehlampe warm, Ecken dunkel', ton='Grille, Sofa')
def p13(b):
    ben = b.figur('ben', x=.55, y=-1.25, yaw=40).gehe(b.t0 - .55, b.t0 + .36, 1.45, -1.25, yaw_ende=0); ben.sitz(b.t0 + .42, .36, 'sitzen', .34, yaw=-6).mimik(b.t0 + .72, 'froh'); ben.dazu(0, 99, 'kopf', marke((0, 4), y=-1.02)); b.ton(b.t0 + .62, 'sofa')


@plan(ab=lambda: 0, kulisse='zimmer', atmo='abend', boden='holz', licht='lampe', kamera=((1.35, -3.9, 1.18), (1.5, -.6, 1.21), 40), zoom=(1.0, 1.07), unschaerfe=.42, treff='drei', satz='genau drei Woerter übrig.', bild='Ben nah auf dem Sofa, zaehlt drei Finger ab, Zahl 3 leuchtet', person='Ben', emotion='zufrieden', aktion='hebt drei Finger, schaut zur Zahl', dinge='Zahlenmarke 3', hintergrund='Sofa, Berg-Bild', kam='halbnah, leicht hinein', lichtwort='Lampe von rechts', ton='Tick x3')
def p14(b):
    d = wort('drei'); ben = b.figur('ben', x=1.45, y=-1.25, yaw=-6, mimik='cool'); ben.sitz(-1, .36, 'sitzen', .01, yaw=-6); ben.sitz(d - .06, .36, 'sitzen', .26, yaw=-6, rx=.30, ry=-.10, rb=1, rh='drei', rr=0).mimik(d, 'grinsen').blick(wort('übrig'), 6, -10); ben.dazu(0, 99, 'kopf', marke((0, 4), (d, 3), y=-1.02)); b.ton(d, 'ping', -4)


@plan(ab=lambda: 0, kulisse='diele', atmo='zimmer', boden='holz', licht='lampe', kamera=((-.2, -5.2, 1.35), (0, -.6, 1.10), 44), zoom=(1.0, 1.05), unschaerfe=.14, treff='Hause', satz='Deine Mutter kommt nach Hause.', bild='Diele: die Mutter kommt muede herein, Tasche faellt zu Boden', person='Mutter: Dutt, tuerkiser Mantel, Augenringe', emotion='erschoepft', aktion='geht langsam, Schultern sinken', dinge='Tasche, Zahlenmarke 0', hintergrund='rote Tuer, Garderobe, Kommode', kam='in voller Groesse, leicht hinein', lichtwort='Lampe auf der Kommode', ton='Tuer, Schritte, Tasche')
def p15(b):
    m = b.figur('mutter', x=.95, y=-.75, yaw=-30, mimik='muede').gehe(b.t0 - .5, b.t0 + .95, -.05, -1.25, yaw_ende=-16); m.pose(-1, 'stehen', .01, yaw=-30, rh='griff', rding=RQ.tasche('#8a5a34', False)); T = wort('Hause') + .05; m.ding(T - .002, 'r', None); m.pose(T, 'schultern_tief', .4, yaw=-16, rding=None); m.dazu(0, 99, 'kopf', marke((0, 0), y=-.92))
    fall = lambda t: (.40, -1.22, max(0., .30 - 4.9 * max(0, t - T) ** 2)); b.flach(lambda g: (g.translate(0, -.52), RQ.tasche('#8a5a34', False)(g)), .4, -1.22, 0, 1.14, von=T, weg=fall); b.ton(b.t0, 'tuer'); b.ton(T + .24, 'plumps')


@plan(ab=lambda: 0, kulisse='diele', atmo='zimmer', boden='holz', licht='lampe', kamera=((-.35, -4.05, 1.35), (-.05, -.6, 1.48), 39), zoom=(1.0, 1.08), unschaerfe=.42, treff='einziges', satz='Sie hat kein einziges mehr.', bild='Mutter nah: will etwas sagen, ihre Zahl ist 0, sie schliesst den Mund', person='Mutter', emotion='traurig, muede', aktion='Mund auf, stockt, senkt den Blick', dinge='Zahlenmarke 0 rot', hintergrund='Tuer, Bilder unscharf', kam='nah, Zoom hinein', lichtwort='Lampe von links', ton='Musik wird leise')
def p16(b):
    e = wort('einziges'); m = b.figur('mutter', x=-.05, y=-1.25, yaw=-12, mimik='muede'); m.mimik(b.t0 + .15, 'traurig', .16, mo=.35, mk=-.1).mimik(e, 'traurig'); m.pose(e, '', .35, nick=13, ky=.04, yaw=-12); m.dazu(0, 99, 'kopf', marke((0, 0), y=-.92)); b.ton(e, 'tick', -6)


@plan(ab=lambda: 0, kulisse='diele', atmo='zimmer', boden='holz', licht='lampe', kamera=((.1, -5.1, 1.25), (.1, -.6, 1.16), 42), zoom=(1.0, 1.06), unschaerfe=.24, treff='schenkst', satz='Also schenkst du ihr deine drei.', bild='Ben geht zur Mutter, haelt ihr die offene Hand hin', person='Ben und Mutter im Profil zueinander', emotion='warm; Mutter ueberrascht', aktion='Ben geht zwei Schritte, sie hebt den Kopf', dinge='Zahlenmarken 3 und 0', hintergrund='Kommode mit Lampe, Tuer', kam='zu zweit, leicht hinein', lichtwort='Lampe warm', ton='Musik setzt weich ein')
def p17(b):
    s = wort('schenkst'); m = b.figur('mutter', x=-.62, y=-1.25, yaw=34, mimik='muede'); m.pose(-1, 'schultern_tief', .01, yaw=34); m.pose(s + .30, 'stehen', .4, yaw=40).mimik(s + .22, 'wach'); m.dazu(0, 99, 'kopf', marke((0, 0))); ben = b.figur('ben', x=1.7, y=-1.35, yaw=-60).gehe(b.t0 - .35, s + .10, .62, -1.35, yaw_ende=-44); ben.pose(s + .13, 'praesentieren', .34, yaw=-44, lx=-.44, ly=.24, lb=-1, lh='flach', lr=14, rx=.07, ry=.69, rb=-1, rh='ruhe', rr=0).mimik(s + .15, 'grinsen'); ben.dazu(0, 99, 'kopf', marke((0, 3), y=-1.02))


@plan(ab=lambda: 0, kulisse='diele', atmo='zimmer', boden='holz', licht='lampe', kamera=((.0, -3.8, 1.34), (.35, -.9, 1.39), 38), zoom=(1.0, 1.08), unschaerfe=.45, treff='Hab', satz='Hab dich lieb.', bild='Ben nah, spricht; bei jedem Wort faellt die Zahl 3, 2, 1, 0', person='Ben', emotion='warm', aktion='spricht, Zahl springt', dinge='Zahlenmarke', hintergrund='Diele unscharf, warmer Schein', kam='nah, langsamer Zoom', lichtwort='Lampe von links', ton='Tick je Wort, weiches Klavier')
def p18(b):
    ben = b.figur('ben', x=.35, y=-1.3, yaw=-26, mimik='verlegen'); b.sprich(ben, wort('Hab'), wort('lieb', ende=True)); ben.dazu(0, 99, 'kopf', marke((0, 3), (wort('Hab'), 2), (wort('dich', ab=22), 1), (wort('lieb'), 0), y=-1.02)); ben.mimik(wort('lieb', ende=True), 'grinsen').blick(b.t0 + .2, -6, -6); [b.ton(wort(q, ab=22), 'tick', -4) for q in ('Hab', 'dich', 'lieb')]


@plan(ab=lambda: 0, bis=25.6, kulisse='diele', atmo='zimmer', boden='holz', licht='lampe', kamera=((-.2, -4.5, 1.42), (.0, -.6, 1.35), 38), zoom=(1.0, 1.09), unschaerfe=.30, satz='(Schluss ohne Worte)', bild='Die Mutter hat Traenen in den Augen, breitet die Arme aus, zwei Nullen nebeneinander', person='Mutter und Ben', emotion='geruehrt, gluecklich', aktion='sie nimmt ihn in den Arm', dinge='zwei Marken mit 0, Herz', hintergrund='Diele', kam='halbnah, Zoom hinein', lichtwort='Lampe warm', ton='Musik oeffnet sich, Ende')
def p19(b):
    t = b.t0; m = b.figur('mutter', x=-.42, y=-1.2, yaw=26, mimik='staunen', traene=1.); m.mimik(t + .45, 'froh', .2, mo=.35); m.pose(t + .45, 'offen', .3, yaw=26).pose(t + .95, 'halten', .3, yaw=30, rx=.40, ry=.18, rb=1, rh='flach', lx=.42, ly=.34, lb=1, lh='flach', lean=5, kipp=7); m.dazu(0, 99, 'kopf', marke((0, 0)))
    ben = b.figur('ben', x=.62, y=-1.32, yaw=-34, mimik='grinsen').gehe(t + .55, t + 1.05, .20, -1.32, yaw_ende=-34); ben.pose(t + 1.0, 'halten', .3, yaw=-34, lx=-.34, ly=.24, lb=-1, lh='flach', rx=-.40, ry=.34, rb=-1, rh='flach', lean=-5, kipp=-6).mimik(t + 1.0, 'ruhig'); ben.dazu(0, 99, 'kopf', marke((0, 0), y=-1.02)); b.flach(lambda g, u: RQ.herzchen(u, t + 1.15, 5)(g), -.1, -1.4, 1.55, 1., 0, 0)


# Zeiten der Plaene, die an einem spaeteren Vorkommen eines Worts haengen
for n, z in dict(p05=wort('Dein', ab=4.5), p06=wort('Er', ab=5.6), p07=wort('Test', ende=True) - .02, p08=wort('Dein', ab=7.4), p09=wort('schon') , p10=wort('Für'), p11=wort('Du', ab=12), p12=wort('Du', nr=2, ab=12), p13=wort('Und', ab=14), p14=wort('genau'), p15=wort('Deine', ab=17), p16=wort('Sie', ab=18.5), p17=wort('Also'), p18=wort('Hab') - .22, p19=wort('lieb', ende=True) + .10).items():
    next(p for p in PLAENE if p.name == n).ab = z

# ---------------------------------------------------------------- Musik: (von, bis, Stimmung oder Titel, dB, Start im Stueck)
MUSIK = [(0, 6.55, 'schelmisch', -13, 0), (7.60, 9.40, 'albern', -14, 0), (12.10, 14.60, 'cool', -13, 8), (17.50, 20.30, 'traurig', -13, 0), (20.50, None, 'gefuehl', -11, 0)]
VERGLEICH = [(.8, '03:2,3', 'Platz'), (5.5, '04:1,2', 'Zimmer am Tag, Hinterkopf'), (7.5, '04:3,1', 'Figuren im Raum'), (13.3, '01:4,2', 'Park'), (18.0, '04:2,2', 'Abendlicht')]

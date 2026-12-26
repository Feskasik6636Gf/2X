"""Eichung: eigene Bilder neben Referenzbildern. Hier traegt der Held Blau, damit man 1:1 vergleichen kann."""
from regie import *
import math
H = figur('teen')
FIG.update(held=H, rot=figur('teen', haar='zopf', haarfarbe='#c9702a', oben='shirt', obenfarbe='#e8603a'))


def W():
    import haeuser, natur, moebel, raeume, fahrzeuge, welt
    for m in (haeuser, natur, moebel, raeume, fahrzeuge): globals().update({k: v for k, v in vars(m).items() if callable(v) and not k.startswith('_') and k not in ('plan', 'kulisse', 'ball', 'buch', 'tasse', 'koffer')})
    globals().update(welt=welt, MO=moebel, raeume=raeume)


@kulisse
def e_haus():
    W(); boden(80, 80); haus(0, 4.6, -14, 9.5, 6, 2, '#f7c95c', '#4f8f62', seed=3, tuer=False); aussentreppe(-4.9, 5.05, 0, 2.5, .9, -14); wiese(-9, 9, -3, 3.4, 420, 3); zaun(8.5, 3.0, 5, .8); haus(12.5, 9, -20, 6, 5, 2, '#efe6d0', '#c8352a', seed=6); baum(-8.5, 5, 0, 4, seed=3); wald(-22, 22, 24, 22, 3); baum(-7.6, -1.2, 0, 5.2, seed=5); zaun(7.6, 1.9, 4, .9)


@kulisse
def e_strasse():
    W(); strasse(50, 5.2, -1.0, 2.0); haus(0.5, 3.9, 0, 8.5, 5, 2, '#f6e9b8', '#d8301f', seed=5); haus(-8.2, 3.9, 0, 7, 5, 3, '#e9a46c', '#2f7f86', seed=8); haus(9.6, 3.9, 0, 7.5, 5, 2, '#9fb58c', '#8a4a2a', seed=9); blumen(3.9, 2.9, .12, .8); fahrrad(-2.4, -.35, 0, 8, '#c8508a'); baum(-6.4, -2.6, 0, 5.0, seed=4)


@kulisse
def e_platz():
    W(); platz(46, 46, 10); haus(-8.4, 8.6, 0, 5.6, 5, 3, '#efb8a8', '#3c8a6a', shop=('PAPIER', '#2f8a5a'), seed=3); haus(-2.8, 8.8, 0, 5.4, 5, 3, '#eadcbc', '#2f6fb8', shop=('BÜCHER', '#2c3f9a'), seed=5, balkon=True); haus(2.8, 8.8, 0, 5.4, 5, 3, '#f0cf6a', '#c22e22', shop=('BÄCKEREI', '#c8702a'), seed=8); haus(8.5, 8.6, 0, 5.6, 5, 2, '#9fb58c', '#8a4a2a', shop=('CAFÉ', '#8a3a5a'), seed=11)
    for x in (-5.6, 5.7): baum(x, 5.2, 0, 3.9, farbe='#d9862a', seed=int(x + 9))
    wimpel((-8, 6.4, 4.6), (0, 7.6, 4.3), 18); wimpel((0, 7.6, 4.3), (8, 6.4, 4.6), 18); [laterne(x, 4.6) for x in (-7.6, -3.4, 3.5, 7.6)]; bank(-5.2, 4.0, 0, 10); bank(5.0, 4.0, 0, -10); brunnen(.2, 4.2, 0, .8, False)


@kulisse
def e_wohn(): W(); raeume.wohnzimmer(False)
@kulisse
def e_kueche(): W(); raeume.kueche(False)
@kulisse
def e_kind(): W(); raeume.kinderzimmer(True)


@kulisse
def e_bus():
    W(); strasse(60, 5.6, -1.6, 2.6); [haus(x, 4.6, 0, 6.6, 5, 3 - i % 2, c, l, seed=i + 3) for i, (x, c, l) in enumerate(((-7, '#e9a46c', '#2f7f86'), (0, '#f0cf6a', '#c22e22'), (7, '#eadcbc', '#5f8a55'), (14, '#9fb58c', '#8a4a2a')))]; bus(-2.4, -.6, 0, 0); bank(3.4, 2.6, .12, 0); laterne(5.4, 1.9, .12)


@kulisse
def e_roller():
    W(); boden(120, 120); strasse(80, 4.4, 0, 0, linie=False); haus(-2.6, 8.4, 0, 6.5, 5, 2, '#d9a05c', '#c22e22', seed=4, balkon=True); haus(5.2, 9.2, 0, 5.4, 5, 1, '#cfc3ae', '#5f8a55', dachfarbe='#5a5d6a', seed=7); zaun(0, 3.6, 24, .7, '#a86a3a', art='balken'); wald(-30, 30, 22, 40, 5); [berg(x, 46, b, h, seed=i) for i, (x, b, h) in enumerate(((-24, 30, 17), (0, 34, 21), (26, 30, 16)))]; roller(.3, -.2, 0, 0, '#f2b82e'); wiese(-10, 10, -4.6, -2.4, 160, 5)


@kulisse
def e_auto():
    W(); strasse(50, 5.4, 0, 2.2); haus(-6.4, 5.2, 0, 6.6, 5, 3, '#eadcbc', '#2f5fa8', shop=('FRISEUR', '#d8508a'), seed=4); haus(.4, 5.2, 0, 6.6, 5, 3, '#dfe4ea', '#3a4a6a', shop=('KIOSK', '#2f8f8a'), seed=6); haus(7.2, 5.2, 0, 6.6, 5, 2, '#e9a46c', '#5f8a55', seed=9); auto(1.5, .3, 0, 4, '#c8242a', 'kombi'); laterne(-3.4, 2.9, .12)


@kulisse
def e_stadt(): W(); nachtstadt(24, 80, 3, 0, 4); boden(120, 26, welt.wasser('#2c2a86', 5.), 5, -1.7); welt.kasten(0, -.9, .55, 60, .5, .16, welt.matt('#7a6ccc', .85, .05, 2), .04); [welt.kasten(q * 1.1 - 12, -.9, -.1, .16, .2, .66, welt.matt('#6a5cbc', .85), .03) for q in range(22)]


@kulisse
def e_nacht():
    W(); strasse(46, 4.6, 0, 2.4); haus(-6.3, 4.8, 0, 6.2, 5, 3, '#e9a46c', '#2f7f86', shop=('KINO', '#7a3a9a'), seed=3, licht=.55); haus(0, 4.8, 0, 6.2, 5, 3, '#f0cf6a', '#c22e22', shop=('BÄCKEREI', '#c8702a'), seed=5, licht=.5); haus(6.3, 4.8, 0, 6.2, 5, 2, '#9fb58c', '#2f6fb8', seed=9, licht=.6); laterne(-2.9, 3.0, .12, an=True); laterne(3.6, 3.0, .12, an=True); bank(5.3, 3.3, .12, 0); baum(8.8, 3.0, .12, 3.2, seed=4)


T = dict(satz='-', bild='-', person='-', emotion='-', aktion='-', dinge='-', hintergrund='-', kam='-', lichtwort='-', ton='-')
def e(name, i, **k):
    def d(fn): fn.__name__ = name; PLAENE.append(Plan(fn, **{**T, 'ab': i * 2.0, 'bis': None, **k})); return fn
    return d


@e('haus', 0, kulisse='e_haus', licht='tag', lichtwerte=dict(sonne=(34, -52), belichtung=1.12), kamera=((4.6, -5.6, 1.5), (-.9, 4, 2.05), 54), unschaerfe=.06)
def _(b): q = b.figur('rot', x=.95, y=1.2, yaw=-55, mimik='wach', k=.92); q.pose(-1, 'zeigen_l', .01, yaw=-35, lx=-.6, ly=-.05)
@e('strasse', 1, kulisse='e_strasse', licht='tag', lichtwerte=dict(sonne=(34, -50), belichtung=1.15), kamera=((-.4, -7.0, 1.7), (-.2, 3, 1.55), 50), unschaerfe=.06)
def _(b): b.figur(figur('teen', haar='buerste', haarfarbe='#2a2040', oben='shirt', obenfarbe='#d8301f', unten='shorts', untenfarbe='#f4f1ea'), x=.55, y=1.35, z=.12, yaw=-14, pose='huefte')
@e('platz', 2, kulisse='e_platz', licht='tag', lichtwerte=dict(sonne=(42, -45)), kamera=((0, -7.2, 1.6), (0, 4, 1.75), 54), unschaerfe=.08)
def _(b): b.menge(7, -6.2, 6.2, 2.4, 4.0, 5); b.figur('held', x=-.9, y=.3, yaw=18, pose='jubeln_offen', mimik='froh')
@e('wohn', 3, kulisse='e_wohn', licht='zimmer', lichtwerte=dict(sonne=(30, 60), belichtung=.82), kamera=((.6, -4.9, 1.45), (-.2, -.6, 1.0), 48), unschaerfe=.10)
def _(b): q = b.figur('held', x=-.55, y=-1.35, yaw=8, pose='offen'); q.pose(-1, 'offen', .01, yaw=8, hy=.24, lx=-.66, ly=.02, rx=.66, ry=.06, lfx=-.26, rfx=.26)
@e('kueche', 4, kulisse='e_kueche', licht='zimmer', lichtwerte=dict(sonne=(34, -56), belichtung=.82), kamera=((.4, -4.6, 1.5), (0, -.6, 1.05), 50), unschaerfe=.10)
def _(b): b.figur(figur('frau', haar='locken', haarfarbe='#c9462a', oben='kleid', obenfarbe='#e8b43a', schmuck=('schuerze',)), x=-.35, y=-1.0, yaw=22, mimik='muede', pose='huefte'); b.figur('held', x=.65, y=-1.1, yaw=-30, k=.8)
@e('kind', 5, kulisse='e_kind', licht='mond', lichtwerte=dict(himmel=1.0), kamera=((.5, -4.4, 1.35), (.1, -.6, .95), 48), unschaerfe=.10)
def _(b): b.figur('held', x=.55, y=-1.35, yaw=-10, mimik='muede')
@e('bus', 6, kulisse='e_bus', licht='tag', lichtwerte=dict(sonne=(42, -40)), kamera=((1.6, -8.4, 1.8), (.6, 2, 1.45), 48), unschaerfe=.05)
def _(b): q = b.figur('held', x=3.0, y=2.25, z=.12, yaw=-12); q.sitz(-1, .36, 'sitzen', .01, yaw=-12); r = b.figur(figur('frau', haar='dutt', haarfarbe='#7a5ab8', oben='mantel', obenfarbe='#6a4a9a', hut=('kappe', '#6a4a9a')), x=3.85, y=2.25, z=.12, yaw=-16, mimik='skeptisch'); r.sitz(-1, .36, 'sitzen', .01, yaw=-16)
@e('roller', 7, kulisse='e_roller', licht='tag', lichtwerte=dict(sonne=(40, 44)), kamera=((-1.2, -6.2, 1.25), (.5, 4, 1.95), 50), unschaerfe=.03)
def _(b): q = b.figur(figur('teen', haar='kurz', haarfarbe='#7a4a22', oben='jacke', obenfarbe='#1f3a7a', hut=('kappe', '#1f3a7a')), x=.06, y=-.42, z=.26, yaw=82, mimik='cool'); q.sitz(-1, .43, 'sitzen_seite', .01, yaw=82, rx=.86, ry=.34, lx=.88, ly=.30, rh='faust', lh='faust', lean=6)
@e('auto', 8, kulisse='e_auto', licht='tag', lichtwerte=dict(sonne=(44, -42)), kamera=((.2, -5.6, 1.5), (.4, 1, 1.05), 48), unschaerfe=.08)
def _(b): b.figur(figur('mann', haar='stachel', haarfarbe='#6b3410', oben='hoodie', obenfarbe='#2f8f5a', zweit='#e9882a', brille=('rund', '#e9a42e')), x=-.75, y=-1.5, yaw=14, pose='offen', mimik='grinsen')
@e('nacht', 9, kulisse='e_stadt', licht='nacht', kamera=((-.6, -7.6, 1.9), (0, 6, 2.75), 52), unschaerfe=.0)
def _(b): b.figur('held', x=-1.3, y=-1.6, yaw=150, pose='stehen'); b.figur('rot', x=.1, y=-1.6, yaw=200, pose='stehen')


# ---------------------------------------------------------------- Bewegung: gehen, rennen, reden, greifen
SEITE = dict(kulisse='e_strasse', licht='tag', lichtwerte=dict(sonne=(40, 48)), kamera=((0, -6.2, 1.35), (0, 3, 1.25), 46), unschaerfe=.10, zoom=(1., 1.02), boden='stein')
@e('gehen', 10, **SEITE)
def _(b): b.figur('held', x=-2.0, y=.4, yaw=60).gehe(b.t0 - .4, b.t1 + .4, 1.7, .4)
@e('rennen', 11, **SEITE)
def _(b): b.figur('held', x=-4.6, y=.4, yaw=70, mimik='angst').renne(b.t0 - .3, b.t1 + .3, 5.2, .4)
@e('reden', 12, kulisse='e_strasse', licht='tag', lichtwerte=dict(sonne=(40, 48)), kamera=((0, -3.2, 1.35), (0, 3, 1.32), 40), unschaerfe=.35)
def _(b):
    q = b.figur('held', x=0, y=.2, yaw=12, mimik='cool'); t = b.t0; q.sprich(t + .1, t + 1.7, [.55 + .45 * math.sin(i * 1.9) * math.sin(i * .7 + 1) for i in range(60)]); q.pose(t + .35, 'offen', .30, yaw=16); q.pose(t + 1.15, 'zeigen_hoch', .28, yaw=4); q.mimik(t + 1.1, 'grinsen')
@e('greifen', 13, bis=28., kulisse='e_kueche', licht='zimmer', lichtwerte=dict(sonne=(34, -56)), kamera=((.1, -4.2, 1.3), (0, -.6, 1.05), 44), unschaerfe=.15)
def _(b):
    q = b.figur('held', x=-.42, y=-1.5, yaw=30, mimik='wach'); g = b.t0 + .62; q.pose(b.t0 + .25, 'stehen', .34, yaw=38, lean=10, rx=.60, ry=.22, rh='offen', nick=12); q.pose(g, '', .06, rh='griff'); q.ding(g, 'r', RQ.apfel()); q.pose(g + .12, 'halten_r', .32, yaw=22, rx=.34, ry=-.12, rh='griff', rding=RQ.apfel()); q.mimik(g + .3, 'froh'); q.pose(g + .75, 'essen', .26, yaw=16, rding=RQ.apfel(), rh='griff')
    b.flach(lambda g_: RQ.kiste_flach(g_) if hasattr(RQ, 'kiste_flach') else (tinte(g_, rechteck(-.34, -1.02, .68, 1.02, .03), P('#c9965c'), .02), strich(g_, [(-.34, -.52), (.34, -.52)], .014), g_.drawPath(rechteck(-.30, -.98, .6, .06, .02), P('#e6bd86', .8))), .42, -1.42, 0, 1.); b.flach(lambda g_: RQ.apfel()(g_),   .20, -1.52, .625, 1., bis=g + .001, schatten=0)

"""Wer passt zum Thema? Kostueme (Kleidung) und Welten (Koerper fuer ALLE im Film).
  FIG['ben'] = kostuem('praechtig')                  der Held behaelt Gesicht, Haare, Haut und zieht das Kostuem an
  FIG['er']  = kostuem('praechtig', 'mann')          die Filmfigur selbst, mit ihren eigenen Haaren
  welt_aller('dick')                                  in dieser Welt sind alle dick, auch die Statisten
Neues Kostuem = ein Eintrag in KOSTUEME: Farben, Silhouette und 2-3 Erkennungszeichen.
Bekannte Figuren aus Filmen, Serien, Comics und Spielen werden nicht nachgezeichnet: gleiche Rolle, aber eigener Name, eigene Form, eigene Farben."""
import math, random, skia
from zeichnen import *
from puppe import figur, hungern, TYPEN, GRUND, _stern


# ---------------------------------------------------------------- Zeichen auf der Brust: fn(g), Mitte (0,0), etwa .4 breit
def stern(c='#ffffff', r=.13): return lambda g: tinte(g, _stern(0, 0, r), P(c), .016)
def blitz(c='#ffd35a'): return lambda g: (tinte(g, kreis(0, 0, .15), P('#ffffff'), .016), tinte(g, poly([(.045, -.13), (-.075, .02), (-.005, .02), (-.045, .135), (.08, -.025), (.01, -.025)]), P(c), .014))
def buchstabe(t, c='#ffffff', feld='#d9242a'): return lambda g: (tinte(g, poly([(-.17, -.10), (.17, -.10), (.19, -.02), (0, .16), (-.19, -.02)]), P(feld), .018), text(g, t, 0, .055, .17, c))
def abzeichen(c='#ffcf4a'): return lambda g: (g.save(), g.translate(.17, -.06), tinte(g, _stern(0, 0, .075, 6, .62), P(c), .014), g.drawPath(kreis(0, 0, .022), P(dunkel(c, .3))), g.restore())
def kreuz(c='#d9242a'): return lambda g: (g.save(), g.translate(.18, -.04), tinte(g, plus(rechteck(-.022, -.06, .044, .12), rechteck(-.06, -.022, .12, .044)), P(c), .010), g.restore())
def wappen(feld='#a8242c', c='#fbf6ee'): return lambda g: (tinte(g, kurve([(-.15, -.14), (0, -.165), (.15, -.14), (.14, .03), (0, .17), (-.14, .03)], True, .5), P(feld), .018), g.drawPath(plus(rechteck(-.020, -.12, .040, .22), rechteck(-.095, -.065, .19, .040)), P(c)))
def sonne(c='#ffd35a'):
    def f(g):
        [strich(g, [(math.cos(a) * .105, math.sin(a) * .105), (math.cos(a) * .165, math.sin(a) * .165)], w, k) for w, k in ((.048, TINTE), (.026, c)) for a in [i * math.pi / 4 for i in range(8)]]; tinte(g, kreis(0, 0, .092), P(c), .016); [g.drawPath(kreis(u * .032, -.018, .012), P(TINTE)) for u in (-1, 1)]; strich(g, [(-.036, .022), (0, .044), (.036, .022)], .013)
    return f
def nummer(n, c='#ffffff'): return lambda g: text(g, str(n), 0, .10, .30, c)
def anzug_front(krawatte='#c8242a', hemd='#fbf8f2'):
    def f(g):
        g.drawPath(poly([(-.135, -.42), (.135, -.42), (.0, .10)]), P(hemd)); strich(g, [(-.135, -.42), (0, .10), (.135, -.42)], .013, weich=False)
        if krawatte: tinte(g, poly([(-.034, -.33), (.034, -.33), (.024, -.285), (.052, -.02), (0, .06), (-.052, -.02), (-.024, -.285)]), P(krawatte), .012)
        [tinte(g, poly([(u * .13, -.44), (u * .25, -.34), (u * .20, -.26), (u * .235, -.23), (u * .015, .12)]), P('#ffffff', .10), .012) for u in (-1, 1)]; [g.drawPath(kreis(.02, y, .016), P(TINTE)) for y in (.17, .27)]
    return f
def stethoskop(g): strich(g, [(-.15, -.36), (-.13, -.12), (0, -.04), (.13, -.12), (.15, -.36)], .042); strich(g, [(-.15, -.36), (-.13, -.12), (0, -.04), (.13, -.12), (.15, -.36)], .022, '#4a5a78'); strich(g, [(0, -.04), (.0, .08)], .040); strich(g, [(0, -.04), (.0, .08)], .020, '#4a5a78'); tinte(g, kreis(0, .12, .045), P('#dfe4ee'), .014)


# ---------------------------------------------------------------- Kostueme. 'echt' = Haare und Gesicht der Filmfigur, gilt nur, wenn nicht der Held drinsteckt
KOSTUEME = {
    'praechtig': dict(oben='suit', obenfarbe='#17806f', untenfarbe='#efe6d0', muskel=.42, hals=.04, schaerpe='#e8508a', umhang=('#5a2f8f', .62), kragen='#efe6d0', guertel=('#5a2f8f', '#ffffff'), emblem=sonne(), handschuh='#efe6d0', schaft='#5a2f8f', schuhe='stiefel', schuhfarbe='#5a2f8f', echt=dict(haar='locken', haarfarbe='#2e1c2e', bart='zwirbel', iris='#2f9f7a', mass=1.2)),      # "Herr Praechtig": eigener eitler Star-Superheld
    'superheld': dict(oben='suit', obenfarbe='#2f8f5a', untenfarbe='#2f8f5a', muskel=.42, hals=.05, umhang='#f0b52e', guertel=('#f0b52e', '#ffffff'), emblem=blitz('#2f8f5a'), handschuh='#f0b52e', schaft='#f0b52e', schuhe='stiefel', schuhfarbe='#f0b52e', maske='#1f5a4a', echt=dict(haar='kurz')),
    'schurke': dict(oben='suit', obenfarbe='#4a2f78', untenfarbe='#3a2560', umhang=('#241a3a', 1.1), guertel=('#2a2036', '#9adf4a'), kragen='#9adf4a', handschuh='#2a2036', schaft='#2a2036', schuhe='stiefel', schuhfarbe='#2a2036', maske='#241a3a', echt=dict(haar='stachel', haarfarbe='#2a2036', bart='spitz')),
    'ritter': dict(oben='suit', obenfarbe='#9aa3ba', untenfarbe='#868fa8', schultern='platte', umhang='#a8242c', guertel=('#6a4426', '#ffcf4a'), emblem=wappen(), handschuh='#aab1c6', schaft='#aab1c6', schuhe='stiefel', schuhfarbe='#aab1c6', hut=('helm', '#aab1c6'), echt=dict(haar='kurz', bart='stoppeln')),
    'koenig': dict(oben='mantel', obenfarbe='#a8242c', innen='#fbf3e2', zweit='#ffcf4a', umhang='#6f1f3a', kragen='#fbf6ee', schmuck=('kette',), untenfarbe='#4a2f5a', schuhe='stiefel', schuhfarbe='#4a2a1a', hut='krone', echt=dict(haar='lang', bart='voll', haarfarbe='#c9c4d6', alt=.5)),
    'pirat': dict(oben='mantel', obenfarbe='#7a2430', innen='#f4eddc', zweit='#ffcf4a', untenfarbe='#3a2f4a', guertel=('#4a2c1a', '#ffcf4a'), schaft='#4a2c1a', schuhe='stiefel', schuhfarbe='#4a2c1a', hut=('pirat', '#2a2440'), klappe=True, echt=dict(haar='lang', haarfarbe='#2e1c2e', bart='voll')),
    'cowboy': dict(oben='karo', obenfarbe='#b8402e', zweit='#f0d8b0', untenfarbe='#3f5a8a', guertel=('#5a3418', '#ffcf4a'), schaft='#7a4a24', schuhe='stiefel', schuhfarbe='#7a4a24', hut=('cowboy', '#a06a38'), emblem=abzeichen(), echt=dict(haar='kurz', bart='schnauz')),
    'zauberer': dict(oben='kleid', obenfarbe='#3a2f8a', zweit='#ffcf4a', untenfarbe='#2a2260', umhang='#2a2260', guertel=('#ffcf4a', None), hut=('zauber', '#3a2f8a'), echt=dict(haar='lang', haarfarbe='#e6e2ee', bart='voll', alt=.8)),
    'astronaut': dict(oben='suit', obenfarbe='#eceff6', untenfarbe='#eceff6', breite=1.12, guertel=('#8a93aa', '#d9342a'), kragen='#8a93aa', handschuh=('#d5dae6', '#e8702a'), schaft=('#d5dae6', '#e8702a'), schuhe='stiefel', schuhfarbe='#c4cad8', hut=('astro', '#ffffff'), emblem=abzeichen('#3f8fe0'), echt=dict(haar='kurz')),
    'arzt': dict(oben='kittel', obenfarbe='#fbfbff', innen='#8fc7d6', untenfarbe='#4f93a8', emblem=stethoskop, hut=None, echt=dict(haar='scheitel', brille=True)),
    'koch': dict(oben='kittel', obenfarbe='#fbf8f2', innen='#fbf8f2', schmuck=('schuerze',), untenfarbe='#4a4f66', hut='koch', echt=dict(haar='kurz', bart='zwirbel', bauch=.6)),
    'polizist': dict(oben='hemd', obenfarbe='#3a62a8', untenfarbe='#22315a', guertel=('#2a2036', '#ffcf4a'), emblem=abzeichen(), schuhfarbe='#2a2036', schuhzweit='#2a2036', hut=('polizei', '#2a4684'), echt=dict(haar='kurz', bart='schnauz')),
    'feuerwehr': dict(oben='weste', obenfarbe='#2f3350', innen='#2f3350', untenfarbe='#2f3350', guertel=('#e8c02e', '#c9ccd6'), schaft='#1f2030', schuhe='stiefel', schuhfarbe='#1f2030', hut=('helm', '#d9342a'), echt=dict(haar='kurz', bart='stoppeln')),
    'haeftling': dict(oben='streifen', obenfarbe='#f4f1ea', zweit='#3a3550', untenfarbe='#4a4560', emblem=None, hut=('muetze', '#3a3550'), echt=dict(haar='kurz', bart='stoppeln')),
    'boss': dict(oben='jacke', obenfarbe='#2a3050', innen='#2a3050', untenfarbe='#2a3050', emblem=anzug_front(), schuhfarbe='#2a2036', schuhzweit='#2a2036', hut=None, echt=dict(haar='scheitel')),
    'millionaer': dict(oben='jacke', obenfarbe='#3a2f5a', innen='#3a2f5a', untenfarbe='#2f2748', emblem=anzug_front('#ffcf4a'), schmuck=('kette',), brille=('sonne', '#1f1738'), schuhfarbe='#ffcf4a', schuhzweit='#ffffff', hut=('zylinder', '#2a2440', '#ffcf4a'), echt=dict(haar='scheitel')),
    'bodybuilder': dict(oben='top', obenfarbe='#22264a', unten='shorts', untenfarbe='#c8342a', muskel=1., hals=.10, mass=1.15, guertel=('#5a3418', '#ffcf4a'), hut=('stirnband', '#ffffff'), echt=dict(haar='buerste')),
    'fussballer': dict(oben='shirt', obenfarbe='#ffffff', unten='shorts', untenfarbe='#22264a', emblem=nummer(10, '#22264a'), schaft='#ffffff', schuhfarbe='#ffcf4a', hut=None, echt=dict(haar='kurz')),
    'bettler': dict(oben='mantel', obenfarbe='#7a6a55', innen='#a89878', zweit='#5a4a3a', untenfarbe='#5a5348', hunger=.6, hut=('muetze', '#6a5f7a'), schuhe='stiefel', schuhfarbe='#5a4632', echt=dict(haar='lang', bart='voll')),
}


def kostuem(name, typ='held', **k):
    """Figur im Kostuem. typ='held': Gesicht, Haare und Haut des Helden bleiben, Muetze weicht der Kopfbedeckung des Kostuems. Andere typ: Haare der Filmfigur. k geht immer vor."""
    d = dict(KOSTUEME[name]); echt = d.pop('echt', {}); d.setdefault('hut', None); d['oesen'] = None
    if d['emblem'] is None if 'emblem' in d else False: d.pop('emblem')
    if typ != 'held': d = {**d, **echt}
    if d.get('schuhe') == 'stiefel': d.setdefault('schuhzweit', d['schuhfarbe'])
    if TYPEN.get(typ, {}).get('muskel'): d.pop('muskel', None)
    f = figur(typ, **{**d, **k}); f['kostuem'] = name; return f


# ---------------------------------------------------------------- Welten: ein Merkmal fuer alle. fn(f, r) -> geaenderte Werte, r = eigener Zufall je Figur
def _d(f, r): return dict(bauch=r.uniform(.82, 1.12), breite=f['breite'] * r.uniform(1.08, 1.20), kopfform='breit', duenn=0., hunger=0., kopf=1.03)
def _m(f, r): return dict(muskel=max(f['muskel'], r.uniform(.72, 1.)), hals=.10, breite=max(1., f['breite']), bauch=0., arm=1.12, rumpf=max(f['rumpf'], .86), oben=r.choice(('top', 'top', 'shirt')) if f['typ'] != 'held' and not f.get('kostuem') and f['oben'] in ('pulli', 'jacke', 'hemd', 'shirt', 'streifen', 'karo') else f['oben'])
def _h(f, r): return dict(hungern({**f, 'hunger': (h := r.uniform(.75, 1.))}, ('breite',)), breite=f['breite'] * (1 - .10 * h))
def _a(f, r): return dict(alt=1., haarfarbe=r.choice(('#c9c4d6', '#e6e2ee', '#b5afc2')), **({} if f['typ'] == 'held' else dict(brille=r.choice((True, ('rund', '#4a2c1c'), f['brille'])))))
def _ki(f, r): return dict(beine=.52, rumpf=.66, breite=.86 * min(1.05, f['breite']), mass=.86, auge=1.12, arm=.74, bart=None, alt=0.)
def _mu(f, r): return dict(muede=1.)
def _kr(f, r): return dict(haut='#dfe6d2' if f['haut'] == '#ffffff' else '#e6cfa0', muede=.8, schweiss=.6)
def _r(f, r):
    if f['typ'] == 'held' or f.get('kostuem'): return {}
    n = kostuem(r.choice(('millionaer', 'boss')), 'mann'); c = r.choice(('#2a3050', '#3a2f5a', '#24504a', '#5a2438', '#4a4034')); return {**{a: n[a] for a in ('oben', 'unten', 'schmuck', 'schuhfarbe', 'schuhzweit')}, 'obenfarbe': c, 'innen': c, 'untenfarbe': dunkel(c, .18), 'emblem': anzug_front(r.choice(('#ffcf4a', '#c8242c', '#3f8fe0'))), 'hut': r.choice((('zylinder', '#2a2440', '#ffcf4a'), None, None)), 'brille': r.choice((('sonne', '#1f1738'), f['brille'], None))}
def _s(f, r):
    if f.get('kostuem') or f['typ'] == 'held': return {}
    a, b = r.choice((('#8a5a2e', '#e8d48a'), ('#1f7a5a', '#ffcf4a'), ('#5a3aa8', '#f08a2a'), ('#2f7fc0', '#d9342a'), ('#e0a02a', '#3a2f8a'), ('#d9487a', '#2f8f9a'))); return dict(oben='suit', obenfarbe=a, untenfarbe=a, umhang=b, guertel=(b, '#ffffff'), emblem=r.choice((stern('#ffffff'), blitz())), handschuh=b, schaft=b, schuhe='stiefel', schuhfarbe=b, maske=r.choice((b, None)), muskel=.4)
WELTEN = {'dick': _d, 'muskel': _m, 'hungrig': _h, 'alt': _a, 'kinder': _ki, 'muede': _mu, 'krank': _kr, 'reich': _r, 'superhelden': _s}
WELT = []


def welt_aller(*namen):
    """Gilt ab jetzt fuer jede Figur und jeden Statisten im Film. Ausnahme: figur(..., ) mit f['ausnahme'] = True oder b.figur(name, …, ausnahme=True)."""
    WELT[:] = [WELTEN[n] for n in namen]


def anpassen(f, schluessel=0):
    if f.get('ausnahme'): return f
    for i, w in enumerate(WELT): f = {**f, **w(f, random.Random(sum(map(ord, f"{schluessel}{i}{f['obenfarbe']}{f['haar']}")) * 7919))}
    return f


def strahl(g, x0, y0, x1, y1, t=0., c='#ffd35a'):
    """Superkraft: ein Strahl in Bildpunkten, am Ziel ein Funkenstern."""
    d = 1 + .18 * math.sin(t * 47); [strich(g, [(x0, y0), (x1, y1)], w * d, k, a) for w, k, a in ((46, c, .28), (24, c, .75), (10, '#fff0d8', 1.))]; r = random.Random(int(t * 25)); g.drawPath(kreis(x1, y1, 46 * d), P(c, .45, blur=14)); g.drawPath(kreis(x1, y1, 17 * d), P('#fff6e0'))
    for _ in range(9): a = r.uniform(0, 6.28); l = r.uniform(40, 105); strich(g, [(x1 + math.cos(a) * 24, y1 + math.sin(a) * 24), (x1 + math.cos(a) * l, y1 + math.sin(a) * l)], 6, r.choice(('#ffd35a', '#ff8a3a', '#ffffff')))

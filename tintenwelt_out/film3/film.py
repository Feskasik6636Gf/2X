"""Testfilm 3: Einsame Insel. Der Held wird Tag fuer Tag magerer, am Ende wieder satt."""
from regie import *
import random

ROT = '#ff6414'
FIG.update(ben=figur('held'), ben10=figur('held', hunger=.38), ben20=figur('held', hunger=.75, obenfarbe='#f2611a'), ben30=figur('held', hunger=1., obenfarbe='#e85e1c'), ben_satt=figur('held', bauch=.85, breite=1.10, kopfform='breit'),
           kapitaen=figur('mann', breite=1.16, bauch=.35, hut=('polizei', '#f4f6fb'), haar='kurz', haarfarbe='#e9e6f0', bart='voll', alt=.4, oben='jacke', obenfarbe='#24407a', innen='#f4efe6', untenfarbe='#232c50'))
TAG = dict(sonne=(44, -46), dunst=('#cfeef4', .0032))
SPAET = dict(sonne=(24, -58), kraft=4.6)
MORGEN = dict(sonne=(20, -52), kraft=4.4, oben='#5f86d6', unten='#ffd9a8')


# ---------------------------------------------------------------- Kulissen
def _k():
    import strand as ST, kueste as KU, natur, moebel, welt
    return dict(ST=ST, KU=KU, N_=natur, M=moebel, WE=welt)


def _strand(lager=0, meer_='#1f93b0'):
    globals().update(_k()); KU.meer(-.52, .055, meer_, seed=3, flach=((0, 0, 11.5), (-13, 11, 3.6)), seicht='#6fdcc8'); KU.ferne_kueste(seed=4, dorf=False, wald_=True); KU.fels(-12.6, 11.4, -.6, 1.3, seed=2); KU.fels(-14.2, 12.0, -.6, .9, seed=4); KU.fels(12.5, 17, -.6, 1.5, seed=6)
    ST.sandinsel(5.2, .8, 1, spuren=[((-3.4, -2.1), (-.9, -1.4)), ((-.2, -.9), (1.9, .6)), ((-2.6, .1), (-1.1, -.7))]); ST.palme(-2.35, 1.35, 0, 4.3, (1.05, -.25), 1); ST.palme(2.95, 1.7, 0, 3.7, (-.75, .15), 5, 2); ST.palme(-3.15, 1.9, 0, 2.7, (-.7, .1), 9, 0)
    KU.fels(3.75, .55, -.1, .55, '#8f8a98', 3); KU.fels(4.25, 1.0, -.1, .38, '#9a94a0', 5); KU.fels(-3.9, .35, -.12, .42, '#8f8a98', 1)
    ST.gras_buesche([(-2.0, 1.2), (-2.75, 1.25), (-3.4, 1.6), (2.7, 1.45), (3.3, 1.5), (.6, 2.5), (1.2, 2.3), (-.9, 2.45), (3.3, .3), (-3.5, .2)], .36, 2); N_.busch(-1.35, 2.35, 0, .42, '#5f9a44', 2); N_.busch(.15, 2.75, 0, .36, '#74a84a', 5); N_.busch(2.0, 2.3, 0, .46, '#5f9a44', 7, bluehend='#e94f8a')
    ST.muscheln([(-1.6, -2.35, .015), (-.55, -2.6, .01), (.75, -2.45, .015), (1.65, -2.0, .015), (2.6, -1.25, .015), (-2.55, -1.65, .015), (-.2, -1.9, .015), (1.15, -1.25, .015), (-1.9, -.4, .015), (.4, -2.85, 0)], 3); ST.krabbenloch([(1.4, -1.75), (-1.25, -1.95)]); ST.kokosnuss(-1.55, .55, .09); ST.kokosnuss(-1.30, .72, .09, .095, '#8a6434'); ST.treibholz(-3.0, -.75, .02, 24)
    if lager: ST.unterstand(1.75, .95, 0, -12); ST.feuerstelle(.15, .55, 0, lager > 1); M.kiste(2.95, .45, 0, .46, .38, .34, -20); ST.steine_legen('SOS', -1.75, -.95 + .75, 0, .42)


@kulisse
def strand_neu(): _strand(0); ST.floss(3.05, -.75, -.02, 28); M.kiste(1.95, .35, 0, .5, .4, .36, 14); KU.fass(2.45, .55, 0, .24, .6); KU.treibgut(5.6, -3.4, -.50, 3, 5)


@kulisse
def strand_lager(): _strand(1)


@kulisse
def strand_abend(): _strand(2, '#3a78a8')


@kulisse
def deck_zu():
    globals().update(_k()); KU.meer(-1.5, .10, '#3f7fb0', '#ffd0a4', y0=3, seed=6); KU.ferne_kueste(150, -120, -5, -1.5, 4); KU.segelboot(-14, 48, -1.5, 1.3, 8, segel='#fff0dc'); KU.deck(); KU.fels(8.2, 25, -1.4, 2.2, seed=1); KU.fels(11.5, 25.5, -1.4, 2.0, seed=3)


def KU_(): import kueste; return kueste


# ---------------------------------------------------------------- Dinge
def striche(n, ab, d):
    """Strichliste im Sand, die letzten Tage entstehen im Bild."""
    def f(g, t):
        EB.grund(g, 'sand', t, 2); k = n - ab * (1 - clamp(t / d, 0, 1)); s = 1.02 + .05 * t; g.save(); g.translate(960, 520); g.scale(s, s)
        for q in range(int(math.ceil(k))):
            b, r = q // 5, q % 5; x, y = (b % 2) * 460 - 320, (b // 2) * 300 - 150; e = min(1, k - q); a = ((x + r * 62, y - 100), (x + r * 62 + 8, y + 100)) if r < 4 else ((x - 56, y + 76), (x + 244, y - 76)); L = 11; R = random.Random(q); pp = [(a[0][0] + (a[1][0] - a[0][0]) * e * z / L + R.uniform(-3, 3), a[0][1] + (a[1][1] - a[0][1]) * e * z / L) for z in range(L + 1)]
            strich(g, [(u - 8, v - 7) for u, v in pp], 20, '#fff0cc', .75); strich(g, [(u + 9, v + 8) for u, v in pp], 14, '#fff0cc', .55); strich(g, pp, 25, '#a8763e'); strich(g, [(u - 3, v - 3) for u, v in pp], 13, '#7a5230', .85); [g.drawPath(kreis(u + R.uniform(-26, 26), v + R.uniform(-14, 14), R.uniform(2, 5)), P('#d9a867', .9)) for u, v in pp for _ in range(2)]; sp = pp[-1]
        strich(g, [(sp[0], sp[1]), (sp[0] + 150, sp[1] - 60)], 34, TINTE); strich(g, [(sp[0], sp[1]), (sp[0] + 150, sp[1] - 60)], 20, '#b98a58'); EB.hand_gross(g, sp[0] + 235, sp[1] - 20, -152, 'prise', 560, '#f2611a', 1, haut='#fccbaa'); g.restore()
    return f


def bohne(g): g.save(); g.rotate(-25); tinte(g, kurve([(-.05, 0), (-.02, -.035), (.045, -.02), (.05, .02), (.02, .015), (-.02, .03)], True), P('#8a4a22'), .012); g.restore()


# ---------------------------------------------------------------- Plaene
@plan(ab=0., kulisse='strand_neu', licht='tag', lichtwerte=TAG, kamera=((1.6, -17.5, 3.4), (.1, 0, 1.75), 41), zoom=(1.08, 1.0), unschaerfe=.05, atmo='meer', boden='gras', treff='Insel',
      satz='Du strandest auf einer einsamen Insel.', bild='kleine Sandinsel mit Palmen im tuerkisen Meer, Floss kaputt', person='Ben klein, satt', emotion='staunen', aktion='steht auf, dreht sich um', dinge='Floss, Kiste', hintergrund='Meer, ferne Berge', kam='Totale, zieht auf', lichtwort='Mittag', ton='Wellen, Moewe')
def p01(b):
    q = b.figur('ben', .25, -1.55, 24, 'ducken', 'staunen'); q.pose(wort('strandest') + .1, 'stehen', .3, yaw=10); q.pose(wort('einsamen'), 'schultern_oben' if 'schultern_oben' in POSEN else 'offen', .26, yaw=-12); b.ton(.05, 'platsch', -4); b.ton(wort('Insel'), 'moewe'); b.flach(lambda g, t: TI.moewe(g, t, -1, fliegt=True), 0, 0, 0, .8, weg=lambda t: (4.8 - 1.5 * t, 1.5, 4.4 + .1 * math.sin(t * 3)))


@plan(ab='Dein', kulisse='strand_neu', licht='tag', lichtwerte=TAG, kamera=((.35, -5.0, 1.32), (.15, 0, 1.22), 44), zoom=(1.0, 1.07), unschaerfe=.18, atmo='meer', boden='gras', treff='Dose',
      satz='Dein ganzes Essen: eine Dose Bohnen.', bild='Ben zieht eine Dose hinter dem Ruecken hervor', person='Ben, rundes Gesicht', emotion='skeptisch -> cool', aktion='haelt die Dose hoch', dinge='Dose Bohnen', hintergrund='Strand, Floss, Palmen', kam='halbnah, Zoom', lichtwort='Mittag', ton='wusch, ping')
def p02(b):
    q = b.figur('ben', -.10, -1.25, 6, 'offen', 'skeptisch'); t = wort('Dose'); q.pose(t - .16, 'huefte', .24, yaw=8, rx=.46, ry=-.16, rb=1, rh='griff', rr=-70, lx=-.02, ly=.50, lh='faust'); q.ding(t - .10, 'r', RQ.dose()); q.mimik(t, 'cool'); q.blick(t, 16, -4); b.ton(t - .16, 'wusch_leise'); b.ton(t, 'ping'); b.plakette('Tag 1', von=wort('Essen'))


@plan(ab='Easy', kulisse='strand_neu', licht='tag', lichtwerte=TAG, kamera=((-.55, -3.7, 1.35), (.05, 0, 1.30), 40), zoom=(1.0, 1.05), unschaerfe=.30, atmo='meer', boden='gras', treff='ewig',
      satz='Easy. Die reicht ewig!', bild='Ben wirft die Dose hoch und faengt sie', person='Ben satt', emotion='frech', aktion='Dose hochwerfen, fangen', dinge='Dose', hintergrund='Palmen, Meer', kam='nah', lichtwort='Mittag', ton='wusch_leise, tick')
def p03(b):
    q = b.figur('ben', -.05, -1.10, -10, 'huefte', 'frech'); t0, t1 = wort('reicht') - .05, wort('ewig') + .02; q.pose(b.t0 - 1, 'huefte', .01, yaw=-6, rx=.42, ry=.02, rb=1, rh='griff', rr=-70, lx=-.02, ly=.50, lh='faust', rding=RQ.dose()); q.ding(t0, 'r', None); q.pose(t0 - .08, 'huefte', .10, yaw=-6, rx=.42, ry=-.10, rb=1, rh='offen', rr=-80, lx=-.02, ly=.50, lh='faust'); b.flach(lambda g, t: (g.rotate(360 * clamp((t - t0) / (t1 - t0), 0, 1)), RQ.dose()(g)), 0, 0, 0, 1., schatten=0, von=t0, bis=t1, weg=lambda t: (.60, -1.12, 1.62 + 1.9 * (u := clamp((t - t0) / (t1 - t0), 0, 1)) * (1 - u)))
    q.pose(t1 - .02, 'huefte', .10, yaw=-6, rx=.42, ry=.02, rb=1, rh='griff', rr=-70, lx=-.02, ly=.50, lh='faust'); q.ding(t1, 'r', RQ.dose()); b.sprich(q, wort('Easy'), wort('Easy', ende=True)); b.sprich(q, wort('Die'), wort('ewig', ende=True)); b.ton(t0, 'wusch_leise'); b.ton(t1, 'tick', 2)


@plan(ab='Tag', kulisse='strand_lager', licht='tag', lichtwerte=TAG, kamera=((-.25, -4.7, 1.28), (.10, 0, 1.16), 43), zoom=(1.0, 1.06), unschaerfe=.20, atmo='meer', boden='gras', treff='leer',
      satz='Tag zehn. Die Dose ist leer.', bild='Ben dreht die Dose um, eine letzte Bohne faellt', person='Ben mager: Wangen fallen ein, Augenringe', emotion='muede -> traurig', aktion='schuettelt die Dose, Bohne faellt in den Sand', dinge='Dose offen, Bohne', hintergrund='Lager, SOS aus Steinen', kam='halbnah', lichtwort='Mittag', ton='metall, magen')
def p04(b):
    q = b.figur('ben10', -.05, -1.20, 14, 'stehen', 'muede'); t = wort('leer'); D_ = lambda w: (lambda g: (g.rotate(w), RQ._dose(g, 'BOHNEN', '#c8352a', True, .26, .33))); q.pose(b.t0 - 1, 'stehen', .01, yaw=16, rx=.44, ry=.06, rb=1, rh='griff', rr=-70, rding=RQ.ding(D_(168))); q.blick(b.t0, 14, 8); q.tippen(wort('zehn'), t - .05, 'r', .07, .22); q.mimik(t, 'traurig'); q.pose(t + .16, 'schultern_tief', .24, yaw=8, rx=.10, ry=.60, rding=None)
    b.flach(lambda g, z: bohne(g), 0, 0, 0, 1., schatten=0, von=t - .10, weg=lambda z: (.60, -1.35, max(.03, 1.12 - 5.2 * max(0, z - t + .10) ** 2))); b.plakette('Tag 10', von=wort('zehn')); b.ton(wort('zehn'), 'plopp'); b.ton(t + .12, 'magen')


@plan(ab='Tag', treff='zwanzig', satz='Tag zwanzig.', bild='Strichliste im Sand', person='magere Hand mit Stock', emotion='-', aktion='zieht den 20. Strich', dinge='Stock', hintergrund='Sand', kam='2D-Einblendung', lichtwort='-', ton='schreiben')
def p05(b): b.vollbild(striche(20, 2, wort('zwanzig') - b.t0 + .20)); b.ton(b.t0 + .05, 'kreide'); b.plakette('Tag 20', von=wort('zwanzig'))


@plan(ab='Deine', kulisse='strand_lager', licht='tag', lichtwerte=SPAET, kamera=((.35, -3.05, 1.42), (.02, 0, 1.40), 36), zoom=(1.0, 1.13), unschaerfe=.45, atmo='wind', boden='gras', treff='Wangen',
      satz='Deine Wangen sind weg.', bild='Bens Gesicht gross: hohle Wangen, Augenringe', person='Ben hungrig', emotion='staunen', aktion='tastet beide Wangen ab', dinge='-', hintergrund='Palmen unscharf', kam='Grossaufnahme, Zoom', lichtwort='tiefe Sonne', ton='quietschen, magen')
def p06(b):
    q = b.figur('ben20', -.02, -1.0, -4, 'stehen', 'muede'); t = wort('Wangen'); q.pose(t - .14, 'kopf_halten', .24, yaw=4, lx=-.10, ly=-.20, lh='flach', lo=1, lr=6, rx=.10, ry=-.20, rh='flach', ro=1, rr=-6); q.mimik(t, 'staunen'); q.pose(wort('weg') - .06, 'stehen', .22, yaw=10, rx=.16, ry=.10, rb=1, rh='offen', rr=-50, lx=-.16, ly=.10, lb=-1, lh='offen', lr=50); q.mimik(wort('weg') + .04, 'traurig', lid=0); b.ton(t - .1, 'wusch_leise'); b.ton(wort('weg'), 'magen', -3)


@plan(ab='Tag', kulisse='strand_abend', licht='abend', lichtwerte=dict(sonne=(13, -60)), kamera=((.15, -4.9, 1.0), (.25, 0, .80), 42), zoom=(1.0, 1.06), unschaerfe=.20, atmo='meer', boden='gras', treff='Krabbe',
      satz='Tag dreißig. Sogar die Krabbe', bild='Ben sitzt ausgehungert im Sand, eine Krabbe laeuft herein', person='Ben ausgehungert', emotion='muede -> wach', aktion='Kopf dreht sich zur Krabbe', dinge='Lagerfeuer, Unterstand', hintergrund='Abendmeer', kam='halbtotal', lichtwort='Abendsonne + Feuer', ton='schritte der Krabbe')
def p07(b):
    q = b.figur('ben30', -.80, -1.55, 14, 'boden_sitz', 'muede'); t = wort('Krabbe'); q.blick(t - .22, 30, 12); q.mimik(t - .06, 'staunen'); u0 = wort('Sogar') - .15; b.flach(lambda g, z: TI.krabbe(g, z, geht=1.4 if z < t else 0, blick=(-.4, 0)), 0, 0, 0, .62, von=b.t0, weg=lambda z: (2.9 - 1.75 * weich_((z - u0) / (t + .1 - u0)), -1.62, 0)); b.plakette('Tag 30', von=wort('dreißig')); b.ton(wort('dreißig'), 'plopp'); [b.ton(u0 + .13 * i, 'tick', -7) for i in range(5)]


def weich_(u): u = clamp(u, 0, 1); return u * u * (3 - 2 * u)


@plan(ab='sieht', kulisse='strand_abend', licht='abend', lichtwerte=dict(sonne=(13, -60)), kamera=((.75, -3.6, .72), (.85, 0, .52), 36), zoom=(1.0, 1.10), unschaerfe=.38, atmo='meer', boden='gras', treff='Burger',
      satz='sieht aus wie ein Burger.', bild='Krabbe verwandelt sich vor Bens Augen in einen Burger', person='Krabbe', emotion='-', aktion='Puff, Funken: Burger dampft', dinge='Burger', hintergrund='Abendstrand', kam='nah, Zoom', lichtwort='Abendsonne', ton='zauber')
def p08(b):
    t = wort('Burger') - .05
    def f(g, z):
        k = clamp((z - t) / .16, 0, 1)
        if z < t: g.save(); w = max(0, 1 - (t - z) / .28); g.scale(1 + .16 * w, 1 - .20 * w); TI.krabbe(g, z, blick=(-.4, -.1)); g.restore()
        else: g.save(); s = 1.18 * (1 + .30 * math.sin(math.pi * k) * (1 - k)) * (.55 + .45 * min(1, k * 1.6)); RQ.burger(g, z, s); g.restore()
        if t - .04 < z < t + .55:
            u = (z - t + .04) / .59
            for i in range(12): a = i * math.pi / 6 + .2; r = .30 + .55 * RQ.raus_(u); x, y = math.cos(a) * r, -.34 + math.sin(a) * r * .75; k2 = .075 * (1 - u); tinte(g, poly([(x, y - k2 * 1.6), (x + k2 * .4, y - k2 * .4), (x + k2 * 1.6, y), (x + k2 * .4, y + k2 * .4), (x, y + k2 * 1.6), (x - k2 * .4, y + k2 * .4), (x - k2 * 1.6, y), (x - k2 * .4, y - k2 * .4)]), P('#ffe27a' if i % 2 else '#ffffff'), .012)
    b.flach(f, .85, -1.62, 0, .80); b.ton(t - .12, 'wachsen', -2); b.ton(t, 'zauber', 3)


@plan(ab='Nur', kulisse='strand_abend', licht='abend', lichtwerte=dict(sonne=(13, -60)), kamera=((.15, -4.5, 1.16), (.20, 0, .98), 42), zoom=(1.0, 1.08), mitte=((.5, .5), (.54, .52)), unschaerfe=.28, atmo='meer', boden='gras', treff='Bissen',
      satz='Nur ein Bissen!', bild='Ben beugt sich mit Sternaugen ueber den Burger, Finger krumm', person='Ben ausgehungert', emotion='begeistert', aktion='schleicht vor, Mund auf', dinge='Burger', hintergrund='Abendstrand', kam='halbnah, Zoom', lichtwort='Abendsonne', ton='magen, schritte')
def p09(b):
    q = b.figur('ben30', -.62, -1.45, 40, 'schleichen', 'staunen', traene=0.); t = wort('Bissen'); q.pose(b.t0 - 1, 'schleichen', .01, yaw=42, hy=.34, lean=14); q.mimik(b.t0 + .10, 'begeistert'); q.pose(t - .12, 'schleichen', .34, yaw=46, hy=.44, lean=26, lx=.40, ly=.10, rx=.46, ry=.06); b.sprich(q, wort('Nur'), wort('Bissen', ende=True)); e = wort('Bissen', ende=True); q.mimik(e + .02, 'lachen', froh=0, lid=0, stern=1, mo=1.3); b.flach(lambda g, z: RQ.burger(g, z, .82), .92, -1.62, 0, .80); b.ton(b.t0 + .05, 'magen', 1)


@plan(ab='Zwack', kulisse='strand_abend', licht='abend', lichtwerte=dict(sonne=(13, -60)), kamera=((.15, -4.5, 1.16), (.20, 0, .98), 42), zoom=(1.04, 1.12), mitte=((.54, .52), (.50, .50)), unschaerfe=.28, atmo='meer', boden='gras', treff='Zwack', wackel=[(13.70, .010)],
      satz='Zwack.', bild='Die Krabbe haengt an Bens Nase', person='Ben, Krabbe', emotion='bruellen', aktion='Krabbe zwickt, Ben reisst die Arme hoch', dinge='-', hintergrund='Abendstrand', kam='halbnah', lichtwort='Abendsonne', ton='schlag, schrei')
def p10(b):
    t = wort('Zwack'); q = b.figur('ben30', -.42, -1.42, 30, 'erschrocken', 'bruellen', traene=1.); q.pose(b.t0 - 1, 'jubeln', .01, yaw=26, lean=-6, lh='offen', rh='offen'); q.zittern(b.t0, b.t1); q.mimik(b.t0, 'bruellen', lid=0, wl=18, wr=18, slant=0); b.flach(lambda g, z: (g.rotate(12 * math.sin((z - t) * 15)), g.translate(-.28, .44), TI.krabbe(g, z, spiegel=-1, zwickt=1., geht=1.6, wuetend=True)), .22, -1.60, 1.30, .60, schatten=0); b.ueber(lambda g, z: None); b.ton(t, 'schlag'); b.ton(t + .06, 'schrei', -3)


@plan(ab='Und', kulisse='strand_lager', licht='tag', lichtwerte=TAG, kamera=((-1.9, -6.6, 1.5), (.55, 4, 1.45), 45), zoom=(1.0, 1.06), mitte=((.5, .5), (.56, .5)), unschaerfe=.10, atmo='meer', boden='gras', treff='Schiff',
      satz='Und dann: ein Schiff!', bild='Hinter der Insel gleitet ein Schiff heran, Ben huepft und winkt', person='Ben ausgehungert', emotion='staunen -> lachen', aktion='Freudensprung, winkt', dinge='Schiff, SOS', hintergrund='Meer', kam='Halbtotale, Schwenk', lichtwort='Mittag', ton='hupe tief, jubel')
def p11(b):
    q = b.figur('ben30', -1.05, -1.35, 150, 'schultern_tief', 'muede'); t = wort('Schiff'); q.pose(wort('dann') + .10, 'stehen', .24, yaw=30); q.mimik(wort('dann') + .1, 'staunen'); q.pose(t - .06, 'jubeln', .2, yaw=20); q.mimik(t, 'lachen'); q.spring(t + .04, .40); b.koerper(lambda x, y: KU_().schiff(x, y, -.85, 180), lambda z: (9.6 - (z - b.t0) * 2.6, 15.5), 'schiff'); b.ton(b.t0 + .28, 'hupe', -4); b.ton(t, 'jubel', -5)


@plan(ab='Junge', kulisse='deck_zu', licht='abend', lichtwerte=MORGEN, kamera=((.25, -4.6, 1.3), (.1, 0, 1.18), 45), zoom=(1.0, 1.05), unschaerfe=.18, atmo='meer', boden='holz', treff='Pizza',
      satz='Junge, willst du eine Pizza?', bild='Kapitaen haelt Ben eine Pizza hin, Bens Augen werden Sterne', person='Kapitaen, Ben ausgehungert', emotion='froh / begeistert', aktion='Pizza vorhalten', dinge='Pizza', hintergrund='Schiffsdeck, Morgenmeer', kam='Zweier', lichtwort='Morgensonne', ton='zauber, magen')
def p12(b):
    k = b.figur('kapitaen', -.85, -.35, 24, 'offen', 'froh'); q = b.figur('ben30', 1.25, -.45, -28, 'schultern_tief', 'muede'); t = wort('Pizza'); k.pose(t - .22, 'praesentieren', .26, yaw=26, rx=.56, ry=.10, rb=1, rh='griff', rr=0); k.ding(t - .20, 'r', RQ.pizza()); q.blick(t - .1, -10, 2); q.mimik(t + .02, 'begeistert'); q.pose(t + .04, 'flehen', .24, yaw=-30); b.sprich(k, wort('Junge'), wort('Pizza', ende=True)); b.plakette('Tag 31', von=b.t0 + .1); b.ton(t, 'zauber'); b.ton(wort('du'), 'magen', -2)


@plan(ab='Zehn', kulisse='deck_zu', licht='abend', lichtwerte=MORGEN, kamera=((.25, -4.6, 1.3), (.1, 0, 1.18), 45), zoom=(1.03, 1.10), mitte=((.5, .5), (.54, .5)), unschaerfe=.18, atmo='meer', boden='holz', treff='Zehn', bis=19.2,
      satz='Zehn!', bild='Schnitt: Ben kugelrund und satt neben einem Turm Pizzakartons, Kapitaen staunt', person='Ben satt mit Bauch, Kapitaen', emotion='froh', aktion='klopft sich auf den Bauch, ruelpst fast', dinge='Pizzakartons', hintergrund='Deck', kam='Zweier, Zoom', lichtwort='Morgensonne', ton='plumps, essen')
def p13(b):
    k = b.figur('kapitaen', -1.25, -.15, 26, 'stehen', 'staunen'); b.flach(lambda g, z: RQ.pizzastapel(g, 9), -.02, -.35, 0, 1.0); q = b.figur('ben_satt', 1.20, -.60, -10, 'huefte', 'lachen'); t = wort('Zehn'); b.sprich(q, t, wort('Zehn', ende=True)); q.pose(t + .50, 'stehen', .24, yaw=-6, lx=.16, ly=.46, lb=1, lh='flach', lr=0, rx=-.10, ry=.50, rb=-1, rh='flach'); q.mimik(t + .52, 'stolz'); q.wippen(t + .8, t + 1.4, .3, .03); b.ton(b.t0, 'plumps'); b.ton(t + .55, 'schlucken')


MUSIK = [(0, 7.6, 'alltag', -15, 0), (7.7, 14.2, 'schelmisch', -15, 0), (14.4, None, 'gross', -13, 20)]
VERGLEICH = [(1.2, '03_draussen:1,1', 'Tag am Meer'), (9.0, '03_draussen:1,1', 'hungrig')]

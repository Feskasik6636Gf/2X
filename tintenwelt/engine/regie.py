"""Regie: Plaene, Woerter, Buehne. Die Filmdatei besteht aus @plan-Funktionen; jede Zeit ist Filmzeit in Sekunden.

    from regie import *
    FIG['ben'] = figur('held')
    @plan(ab=0, kulisse='strasse', licht='tag', kamera=((0,-4,1.3),(0,0,1),42), zoom=(1,1.06), satz='...', bild='...', person='...',
          emotion='...', aktion='...', dinge='...', hintergrund='...', kam='...', lichtwort='...', ton='...', treff='verboten')
    def p01(b):
        ben = b.figur('ben', x=-.4, y=-1, mimik='cool'); ben.pose(wort('verboten'), 'zeigen')
"""
import sys, os, json, math, re, hashlib
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HIER, os.path.join(HIER, '..', 'assets')) if p not in sys.path]
import numpy as np
from puppe import figur, mimik, hungern
from kostueme import kostuem, welt_aller, anpassen, KOSTUEME, WELTEN, WELT, strahl
from bewegung import Spieler, POSEN, FPS, pruefe, pose
import komposition as K, einblendung as EB, requisiten as RQ, tiere as TI
from zeichnen import *

FIG, KULISSEN, PLAENE, WOERTER = {}, {}, [], []
FELDER = [('satz', 'Fraza | Satz'), ('bild', 'Im Bild'), ('person', 'Figur und Aussehen'), ('emotion', 'Gefuehl'), ('aktion', 'Aktion'), ('dinge', 'Dinge'), ('hintergrund', 'Hintergrund'), ('kam', 'Kamera'), ('lichtwort', 'Licht'), ('ton', 'Ton')]
ORDNER = {'film': '.'}
VORLAUF = .0                                                               # so viel frueher als das Wort wird geschnitten


# ---------------------------------------------------------------- Woerter
def norm(s): return re.sub(r'[^a-zäöüß0-9]', '', s.lower())
def stimme_da(o):
    """Liegt nur mp3/m4a im Ordner, wird daraus stimme.wav (alle Schritte rechnen mit dieser Datei)."""
    z = os.path.join(o, 'stimme.wav')
    if os.path.exists(z): return
    import glob, subprocess
    q = [f for e in ('mp3', 'm4a', 'ogg', 'opus') for f in sorted(glob.glob(os.path.join(o, '*.' + e)))]
    if q: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', q[0], '-ac', '1', '-ar', '48000', z], check=True)


def lade(ordner):
    ORDNER['film'] = ordner; stimme_da(ordner); p = os.path.join(ordner, 'woerter.json'); WOERTER.clear(); os.path.exists(p) and WOERTER.extend(json.load(open(p))['woerter'])


_ab = [0.]
def wort(w, nr=None, ab=None, ende=False):
    """Beginn (oder Ende) eines Worts; ein Anfang genuegt: wort('hausauf').
    Ohne nr zaehlt im Plan das naechste Vorkommen ab Planbeginn, sonst das erste im Film. Mit nr das nr-te im ganzen Film."""
    if nr is None and ab is None and _ab[0]:
        try: return wort(w, 1, _ab[0] - .3, ende)
        except KeyError: pass
    n = 0; q = norm(w); nr, ab = nr or 1, ab or 0.
    for x in WOERTER:
        if x['t0'] >= ab - 1e-6 and norm(x['w']).startswith(q):
            n += 1
            if n == nr: return x['t1'] if ende else x['t0']
    raise KeyError(f'Wort "{w}" Nr. {nr} ab {ab:.2f}s steht nicht in woerter.json')


def dauer():
    if not os.path.exists(os.path.join(ORDNER['film'], 'stimme.wav')): return WOERTER[-1]['t1'] if WOERTER else 0.      # vor der Aufnahme: geschaetzte Zeiten
    import soundfile as sf
    i = sf.info(os.path.join(ORDNER['film'], 'stimme.wav')); return i.frames / i.samplerate


_h = {}
def huelle(t0, t1):
    """Lautstaerke der Stimme je Bild, 0-1, fuer die Lippen."""
    p = os.path.join(ORDNER['film'], 'stimme.wav')
    if not os.path.exists(p): return [.55 + .45 * math.sin(k * 1.9) for k in range(int((t1 - t0) * FPS) + 3)]
    if p not in _h: import soundfile as sf; x, sr = sf.read(p, dtype='float32'); x = x if x.ndim == 1 else x.mean(1); n = sr // FPS; q = np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1)); _h[p] = np.clip(q / (np.percentile(q, 95) + 1e-6), 0, 1)
    return list(_h[p][int(t0 * FPS):int(t1 * FPS) + 3])


# ---------------------------------------------------------------- Plan und Buehne
class Plan:
    def __init__(s, fn, **k):
        s.fn, s.name = fn, fn.__name__; d = dict(ab=0., kulisse=None, licht='tag', kamera=None, zoom=(1., 1.05), mitte=((.5, .5), (.5, .5)), unschaerfe=.30, fokus=None, samples=18, wackel=(), lichtwerte={}, treff=None, hell=1., himmel=None, bis=None, rolle=0., fahrt=None); d.update(k); s.__dict__.update(d); s.felder = {f: k.get(f, '') for f, _ in FELDER}

    def kameras(s):
        """Eine Kamera, oder zwei (Anfang, Ende) bei einer Fahrt: parallel verschoben, gleiche Blickrichtung."""
        if not s.fahrt: return [s.kamera]
        a, z, f = np.array(s.kamera[0], float), np.array(s.kamera[1], float), s.kamera[2]; v = (z - a) / np.linalg.norm(z - a); r = np.cross(v, [0, 0, 1]); r /= np.linalg.norm(r); h = np.cross(r, v); return [(tuple((a + d).round(5).tolist()), tuple((z + d).round(5).tolist()), f) for d in (q[0] * r + q[1] * h + q[2] * v for q in s.fahrt)]

    @property
    def schluessel(s): return s.schluessel_(0)
    def schluessel_(s, k): return hashlib.md5(json.dumps([s.kulisse, s.licht, s.lichtwerte, s.kameras()[k], s.samples, _quelle(s.kulisse)], default=str).encode()).hexdigest()[:12]


def _quelle(k):
    import inspect
    try: return inspect.getsource(KULISSEN[k])
    except Exception: return str(k)


def plan(**k):
    def d(fn): PLAENE.append(Plan(fn, **k)); return fn
    return d


def kulisse(fn): KULISSEN[fn.__name__] = fn; return fn


class Buehne:
    def __init__(s, p, t0, t1): s.plan, s.t0, s.t1, s.spieler, s.flache, s.schrift, s.toene, s.bild2d, s.d3, s.oben, s.blitze, s.stillen = p, t0, t1, [], [], [], [], None, [], [], [], []
    def figur(s, name, x=0., y=-1.5, yaw=0, pose='stehen', mimik='cool', **k):
        f = FIG[name] if isinstance(name, str) else name; neu = {a: k.pop(a) for a in list(k) if a in f}; f = {**f, **neu}; f = hungern(f, neu) if 'hunger' in neu else f; f = f if k.pop('ausnahme', False) else {**anpassen(f, name if isinstance(name, str) else len(s.spieler)), **neu}; q = Spieler(f, x, y, yaw, pose, mimik, name=name if isinstance(name, str) else 'x', **k); q.t0 = s.t0; s.spieler.append(q); return q
    def menge(s, n, x0, x1, y0, y1, seed=1, yaw=None, mimik=('cool', 'neutral', 'grinsen', 'skeptisch'), pose=('stehen', 'verschraenkt', 'huefte', 'stehen')):
        """Statisten: andere Frisuren, gedaempfte Farben, eigene Posen."""
        o = []
        for i, f in enumerate(statisten(n, seed)): import random; R = random.Random(seed * 77 + i); o.append(s.figur(f, x0 + (x1 - x0) * (i + R.uniform(.25, .75)) / n, R.uniform(y0, y1), (R.uniform(-45, 45) if yaw is None else yaw + R.uniform(-12, 12)), R.choice(pose), R.choice(mimik), seed=seed * 9 + i))
        return o
    def sprich(s, wer, von, bis): wer.sprich(von, bis, huelle(von, bis)); return wer
    def flach(s, fn, x, y, z=0., k=1., schatten=1., farbig=1., von=None, bis=None, weg=None, **kw):
        """Flaches Ding in der Welt. fn(g) oder fn(g,t). weg(t) -> (x, y, z) laesst es wandern."""
        s.flache.append((fn, x, y, z, k, schatten, farbig, s.t0 if von is None else von, s.t1 if bis is None else bis, weg, kw))
    def koerper(s, bau, weg, name, samples=24): s.d3.append((bau, weg, name, samples))              # bewegtes 3D-Ding: weg(t) -> (x, y)
    def vollbild(s, fn): s.bild2d = fn                                                               # 2D-Einblendung statt Kulisse
    def plakette(s, txt, x=44, y=66, gr=38, von=None): s.schrift.append((txt, x, y, gr, s.t0 + .08 if von is None else von))
    def ton(s, t, name, db=0.): s.toene.append((t, name, db))
    def stille(s, t, dauer=1.2, ort=False): s.stillen.append((t, dauer, ort))                       # Musik weg (ort=True: Geraeusch des Orts bleibt)
    def ueber(s, fn): s.oben.append(fn)                                                              # fn(g, t) malt zuletzt ueber das ganze Bild, 1920 x 1080
    def regen(s, n=230, wind=-.32, a=.42): s.ueber(lambda g, t: EB.regen(g, t, n, wind, a))
    def blitz(s, t0, k=1.): s.blitze.append((t0, k)); s.ton(t0 + .12, "donner", -2)          # k = Staerke; .3 in Raeumen mit Lampe


def statisten(n, seed=1):
    import random
    R = random.Random(seed); H = ['kurz', 'pony', 'scheitel', 'seite', 'bob', 'lang', 'afro', 'locken', 'dutt', 'zopf', 'stachel', 'zoepfe']; F = ['#6b3410', '#2e1c2e', '#c9702a', '#e2b04a', '#8a3a22', '#b9b4c6']; O = ['#a5563f', '#5f7f6a', '#7a6a9a', '#b98a4a', '#6f8aa5', '#a86a7a', '#8a8f5f', '#c0a27a']; o = []
    for i in range(n): h = H[(i * 5 + seed) % len(H)]; w = h in ('bob', 'lang', 'dutt', 'zopf', 'zoepfe'); o.append(figur(['frau', 'teen'][i % 2] if w else ['mann', 'teen', 'dick', 'mann'][i % 4], haar=h, haarfarbe=R.choice(F), oben=R.choice(['pulli', 'jacke', 'hemd', 'shirt', 'streifen']), obenfarbe=O[(i * 3 + seed) % len(O)], zweit=O[(i * 3 + seed + 5) % len(O)], unten='jeans', untenfarbe=R.choice(['#3a4260', '#4a3f4a', '#5a5348']), mass=R.uniform(.98, 1.2), brille=R.choice([None, None, None, True])))
    return o


def grenzen():
    ab = []
    for p in PLAENE: ab.append(p.ab if not isinstance(p.ab, str) else wort(p.ab, 1, ab[-1] + .02 if ab else 0.))      # Woerter der Reihe nach
    e = max(dauer() + .35, ab[-1] + .8) if WOERTER or os.path.exists(os.path.join(ORDNER['film'], 'stimme.wav')) else ab[-1] + 2
    ab = [max(0, round((a - (VORLAUF if i else 0)) * FPS) / FPS) for i, a in enumerate(ab)]; ab[0] = 0.
    if PLAENE[-1].bis: e = PLAENE[-1].bis
    return [(a, b) for a, b in zip(ab, ab[1:] + [round(e * FPS) / FPS])]


def buehne(i):
    p = PLAENE[i]; t0, t1 = grenzen()[i]; b = Buehne(p, t0, t1); _ab[0] = t0
    try: p.fn(b)
    finally: _ab[0] = 0.
    return b


_pl, _sp = {}, {}
def lade_platte(p, b, res=1920):
    k = (p.name, res)
    if k not in _pl:
        _pl.clear(); fo = p.fokus; pf = pfad_platte(p, res)
        if fo is None and b.spieler: m = json.loads(str(np.load(pf)['meta'])); Mk = np.array(m['Mk']); fo = min(-(Mk @ np.array([q.x, q.y, .7, 1]))[2] for q in b.spieler[:2])
        _pl[k] = K.Platte(pf, fo or 5., p.unschaerfe, himmel=p.himmel)
        if p.fahrt: _pl[k].ende = K.Platte(pfad_platte(p, res, 1), fo or 5., p.unschaerfe, himmel=p.himmel)
    return _pl[k]


def pfad_platte(p, res, k=0): return os.path.join(ORDNER['film'], 'bau', 'platten', f'{p.schluessel_(k)}_{res}.npz')
def pfad_sprite(p, name, res): return os.path.join(ORDNER['film'], 'bau', 'platten', f'{p.schluessel}_{name}_{res}_s.npz')


def malen(b, t, W=1920, H=1080, res=1920):
    """Ein Bild des Films zur Zeit t."""
    p = b.plan
    def schrift(o):
        for q, kr in b.blitze:
            if q <= t < q + .36: e = kr * (.85 if t < q + .08 or q + .14 <= t < q + .20 else .28 * (1 - (t - q) / .36)); gr = o.mean(2, keepdims=True); o = np.clip((o + (gr - o) * .22 * min(1, e)) * (1 + e) + .07 * e, 0, 1)
        if not b.schrift and not b.oben: return o
        import skia
        sf = skia.Surface.MakeRasterN32Premul(W, H); g = sf.getCanvas(); g.clear(0); g.scale(W / 1920, H / 1080); [fn(g, t) for fn in b.oben]; [EB.plakette(g, s, x, y, gr, EB.pop(t, t0, .24)) for s, x, y, gr, t0 in b.schrift if t >= t0]; q = sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType).astype(np.float32) / 255; return o * (1 - q[..., 3:]) + q[..., :3]
    if b.bild2d: im = EB.bild(b.bild2d, t - b.t0, W, H); return (schrift(im.astype(np.float32) / 255) * 255 + .5).astype(np.uint8) if b.schrift or b.oben else im
    u = (t - b.t0) / max(.04, b.t1 - b.t0); wk = [0, 0]
    for tw, st in p.wackel:
        if tw <= t < tw + .4: e = st * (1 - (t - tw) / .4) ** 2; wk = [e * math.sin(t * 91), e * math.cos(t * 77)]
    wk[0] += .0006 * math.sin(t * 1.7); wk[1] += .0006 * math.sin(t * 2.1 + 1)
    pl = lade_platte(p, b, res); e = u * u * (3 - 2 * u) * .35 + u * .65; z = p.zoom[0] + (p.zoom[1] - p.zoom[0]) * e; m = [p.mitte[0][j] + (p.mitte[1][j] - p.mitte[0][j]) * e for j in (0, 1)]
    if p.fahrt: pl = pl.fahren(pl.ende, *p.fahrt, e)                         # fahrt=((rechts, hoch, vor) am Anfang, am Ende) in Metern
    ak = [q.akteur(t, pl) for q in b.spieler if q.sicht[0] <= t < q.sicht[1]]
    for fn, x, y, zz, k, sch, fa, v, bi, weg, kw in b.flache:
        if v <= t < bi: x, y, zz = weg(t) if weg else (x, y, zz); nimmt = fn.__code__.co_argcount > 1; ak.append(K.Akteur((lambda g, fn=fn: fn(g, t)) if nimmt else fn, x, y, zz, k, 0, schatten=sch, farbig=fa, **kw))
    for bau, weg, name, _ in b.d3:
        q = (p.name, name)
        if q not in _sp: _sp[q] = K.Sprite(pfad_sprite(p, name, res), pl)
        x, y = weg(t); ak.append(_sp[q].akteur(x, y))
    return K.bild(pl, ak, W, H, m[0], m[1], z, p.rolle, wk, t, schrift, p.hell)

"""Bewegung: ein Spieler hat eine Zeitleiste aus Posen, Mienen, Wegen und Dingen. stand(t) liefert das Bild zu jeder Zeit.
Zeiten in Sekunden, Wege in Metern, Posen in H. Alles ist eine reine Funktion der Zeit, darum darf jeder Rechenkern ein eigenes Bild malen."""
import zlib, math, random
import puppe as PU
from zeichnen import clamp, lerp, mix

FPS = 25
b = 1 / FPS


# ---------------------------------------------------------------- Kurven
def raus(u): return 1 - (1 - clamp(u, 0, 1)) ** 3                          # schneller Start, weicher Halt
def weich(u): u = clamp(u, 0, 1); return u * u * (3 - 2 * u)
def feder(u, k=.10):                                                       # kleines Ueberschwingen
    u = clamp(u, 0, 1); return 1 - (1 - u) ** 3 * math.cos(u * math.pi * 1.55) * 1. if k else raus(u)
def beule(u): return math.sin(math.pi * clamp(u, 0, 1))


# ---------------------------------------------------------------- Posen. Angaben von der Figur aus gesehen im Bild: l = linke Bildseite.
R = PU.RUHE
def P_(**k): return k
POSEN = {
    'stehen': P_(), 'huefte': P_(lx=-.02, ly=.50, lb=1, lh='faust', lr=-30, rx=.02, ry=.50, rb=-1, rh='faust', rr=30),
    'huefte_r': P_(rx=.02, ry=.50, rb=-1, rh='faust', rr=30), 'achsel': P_(lx=-.34, ly=.12, lb=-1, lh='offen', lr=-30, rx=.34, ry=.12, rb=1, rh='offen', rr=30, ky=.03),
    'offen': P_(lx=-.50, ly=.26, lb=-1, lh='offen', lr=-10, rx=.50, ry=.26, rb=1, rh='offen', rr=10), 'praesentieren': P_(rx=.60, ry=.10, rb=1, rh='flach', rr=-14, lx=-.08, ly=.67),
    'zeigen': P_(rx=.62, ry=-.02, rb=1, rh='zeigen', rr=0), 'zeigen_hoch': P_(rx=.30, ry=-.42, rb=1, rh='zeigen', rr=0), 'zeigen_l': P_(lx=-.62, ly=-.02, lb=-1, lh='zeigen'),
    'pistole': P_(rx=-.02, ry=.27, rb=-1, rh='pistole', rr=14), 'finger': P_(rx=.24, ry=-.06, rb=1, rh='zeigen', rr=-8), 'ich': P_(rx=-.22, ry=.26, rb=-1, rh='flach', rr=0, ro=0),
    'winken': P_(rx=.42, ry=-.36, rb=1, rh='winken'), 'jubeln': P_(lx=-.40, ly=-.58, lb=-1, lh='faust', rx=.40, ry=-.58, rb=1, rh='faust', ky=.02), 'jubeln_offen': P_(lx=-.44, ly=-.54, lb=-1, lh='offen', rx=.44, ry=-.54, rb=1, rh='offen'),
    'verschraenkt': P_(lx=.42, ly=.34, lb=1, lh='ruhe', rx=-.42, ry=.29, rb=-1, rh='ruhe'), 'denken': P_(rx=-.13, ry=.05, rb=-1, rh='zeigen', rr=-10, ro=1, lx=.40, ly=.38, lb=1, lh='ruhe', kipp=4),
    'gruebeln': P_(rx=-.10, ry=-.08, rb=-1, rh='faust', ro=1, lx=.38, ly=.38, lb=1), 'kopf_halten': P_(lx=-.17, ly=-.50, lb=-1, lh='flach', lo=1, lr=6, rx=.17, ry=-.50, rb=1, rh='flach', ro=1, rr=-6, ky=.03), 'schlau': P_(rx=.36, ry=-.40, rb=1, rh='zeigen', rr=-52, ro=1, lx=-.36, ly=.42, lb=-1, lh='ruhe', kipp=4),
    'augen_zu': P_(lx=.03, ly=-.42, lb=-1, lh='flach', lo=1, lr=-8, rx=-.03, ry=-.42, rb=1, rh='flach', ro=1, rr=8), 'mund_zu': P_(lx=.12, ly=-.24, lb=-1, lh='flach', lo=1, lr=-20, rx=-.12, ry=-.24, rb=1, rh='flach', ro=1, rr=20),
    'facepalm': P_(rx=-.10, ry=-.40, rb=1, rh='flach', ro=1, nick=10, ky=.03, rr=-10), 'erschrocken': P_(lx=-.28, ly=-.10, lb=-1, lh='offen', rx=.28, ry=-.10, rb=1, rh='offen', lean=0, hy=.02),
    'halten': P_(lx=.0, ly=.36, lb=1, lh='griff', lr=-30, rx=.0, ry=.36, rb=-1, rh='griff', rr=30), 'halten_r': P_(rx=.16, ry=.26, rb=-1, rh='griff', rr=-30), 'halten_hoch': P_(rx=.34, ry=-.40, rb=1, rh='griff', rr=10),
    'zeigt_ding': P_(rx=.40, ry=.02, rb=1, rh='griff', rr=-40), 'handy': P_(rx=-.02, ry=.22, rb=-1, rh='griff', rr=20, nick=16), 'telefon': P_(rx=.10, ry=-.24, rb=1, rh='griff', rr=-25, ro=1, kipp=6),
    'lesen': P_(lx=-.02, ly=.26, lb=1, lh='griff', lr=-30, rx=.02, ry=.26, rb=-1, rh='griff', rr=30, nick=16), 'trinken': P_(rx=-.13, ry=-.14, rb=1, rh='griff', ro=1, rr=20, nick=-6), 'essen': P_(rx=-.12, ry=-.13, rb=1, rh='prise', ro=1, rr=0),
    'flehen': P_(lx=.22, ly=.14, lb=1, lh='flach', lr=-40, rx=-.22, ry=.14, rb=-1, rh='flach', rr=40, kipp=5), 'stopp': P_(rx=.54, ry=-.12, rb=1, rh='winken', rr=-70), 'daumen': P_(rx=.36, ry=.10, rb=1, rh='daumen', rr=30), 'sieg': P_(rx=.30, ry=-.22, rb=1, rh='sieg'),
    'schultern_tief': P_(lx=-.02, ly=.70, rx=.02, ry=.70, ky=.05, nick=14, lean=0), 'wut': P_(lx=-.16, ly=.56, lb=1, lh='faust', rx=.16, ry=.56, rb=-1, rh='faust', ky=.03),
    'klatschen': P_(lx=.20, ly=.16, lb=1, lh='flach', lr=-30, rx=-.20, ry=.16, rb=-1, rh='flach', rr=30), 'salut': P_(rx=.10, ry=-.43, rb=1, rh='flach', ro=1, rr=-15), 'schieben': P_(lx=.55, ly=.14, lb=1, lh='flach', rx=.55, ry=.10, rb=1, rh='flach', lean=9, lfx=-.18, rfx=.10),
    'ziehen': P_(lx=.52, ly=.20, lb=1, lh='griff', rx=.52, ry=.26, rb=1, rh='griff', lean=-13, lfx=.10, rfx=.24), 'tragen_schwer': P_(lx=-.04, ly=.50, lb=1, lh='griff', rx=.04, ry=.50, rb=-1, rh='griff', hy=.05),
    'anlehnen': P_(lean=-6, rfx=.14, rfa=0), 'hocken': P_(hy=.42, lean=0, lx=-.12, ly=.46, rx=.12, ry=.46, lfx=-.10, rfx=.10), 'ducken': P_(hy=.30, lx=.02, ly=-.42, lb=-1, lh='flach', lo=1, rx=-.02, ry=-.42, rb=1, rh='flach', ro=1, nick=14),
    'sitzen': P_(hy=.36, sitz=1, lx=.0, ly=.58, lb=1, rx=.0, ry=.58, rb=-1), 'sitzen_seite': P_(hy=.34, lfx=.42, rfx=.42, lx=.32, ly=.52, lb=-1, rx=.32, ry=.52, rb=-1),
    'tisch': P_(hy=.36, sitz=1, lx=.16, ly=.42, lb=1, lh='flach', rx=-.16, ry=.42, rb=-1, rh='flach'), 'aufstuetzen': P_(hy=.36, sitz=1, rx=-.10, ry=.0, rb=-1, rh='faust', ro=1, lx=.26, ly=.46, lb=1, kipp=9),
    'schlafen_sitz': P_(hy=.36, sitz=1, nick=24, kipp=12, ky=.06, lx=.0, ly=.58, rx=.0, ry=.58), 'boden_sitz': P_(hy=.74, lfx=.62, rfx=.70, lfa=-30, rfa=-30, lx=-.24, ly=.60, lb=1, rx=.20, ry=.55, rb=-1),
    'schleichen': P_(hy=.10, lean=12, lx=.26, ly=.08, lb=-1, lh='ruhe', rx=.34, ry=.06, rb=-1, rh='ruhe', rr=60, lr=60, nick=6), 'schreiben': P_(rx=.56, ry=-.12, rb=1, rh='prise', rr=-10), 'klopfen': P_(rx=.50, ry=-.14, rb=1, rh='faust', rr=-20)}


def pose(name, **k): p = dict(R); p.update({a: v for a, v in POSEN[name].items() if not a.endswith('_')}); p.update(k); return p


HART = {'lh', 'rh', 'lb', 'rb', 'lk', 'rk', 'lo', 'ro', 'lding', 'rding', 'vding'}


def misch(a, z, u, v=None):
    """Zwischenpose. Winkel und Orte gleiten, Handformen springen bei 45 %."""
    o = {}; v = u if v is None else v
    for k in set(a) | set(z):
        p, q = a.get(k), z.get(k)
        if k in HART or isinstance(p, str) or isinstance(q, str) or p is None or q is None or callable(p) or callable(q): o[k] = q if v >= .45 else p
        else: o[k] = p + (q - p) * u
    return o


# ---------------------------------------------------------------- Gehen und Rennen
def gang(ph, S, sx, L, art='gehen', wucht=1.):
    """ph = Phase 0-1 fuer zwei Schritte, S = Weg eines Standfusses in H, sx = Blick zur Seite (-1..1). Gibt Teile der Pose."""
    stand = .54 if art == 'gehen' else .36; o = {}; ab = 0
    for n, d in (('l', 0.), ('r', .5)):
        q = (ph + d) % 1
        if q < stand: u = q / stand; fx = S * (.5 - u); fy = 0; fa = lerp(-16, 0, clamp(u * 5, 0, 1)) if u < .2 else 0 if u < .72 else lerp(0, 34, (u - .72) / .28); fy = .10 * max(0, (u - .72) / .28) if art == 'gehen' else .14 * max(0, (u - .6) / .4)
        else: u = (q - stand) / (1 - stand); v = weich(u); fx = S * (-.5 + v); hub = (.17 if art == 'gehen' else .42) * wucht; fy = hub * math.sin(math.pi * min(1, u * 1.0)) ** .8 * (1 - .25 * u) + (.10 if art == 'gehen' else .14) * (1 - u) ** 2; fa = lerp(34 if art == 'gehen' else 62, -16, v)
        o[n + 'fx'] = fx * abs(sx) ** .8 * (1 if sx >= 0 else -1); o[n + 'fy'] = fy; o[n + 'fa'] = fa * sx
        r = L - .093; ab = max(ab, (L - .06) - math.sqrt(max(.05, r * r - min(fx * abs(sx), r * .9) ** 2)) - fy * .8 if q < stand else 0)
    o['hy'] = clamp(ab, 0, .2) * (.85 if art == 'gehen' else 1.1); s = math.cos(2 * math.pi * ph)
    if art == 'gehen': o.update(lx=-.05 * (1 - abs(sx)) - .30 * s * sx, ly=.64 - .05 * abs(s), lb=1 if sx < 0 else -1, rx=.05 * (1 - abs(sx)) + .30 * s * sx, ry=.64 - .05 * abs(s), rb=1 if sx < 0 else -1, lean=3.5 * sx, kipp=1.6 * math.sin(4 * math.pi * ph + .6), ky=.012 * math.sin(4 * math.pi * ph))
    else: d = 1 if sx >= 0 else -1; o.update(lx=(.16 - .34 * s) * d, ly=.34 - .12 * -s, lb=-d, lh='faust', rx=(.16 + .34 * s) * d, ry=.34 - .12 * s, rb=-d, rh='faust', lean=14 * sx, kipp=2 * math.sin(4 * math.pi * ph), hub=.07 * max(0, math.sin(4 * math.pi * ph + 1.9)))
    if abs(sx) < .4: w = 1 - abs(sx) / .4; o['kipp'] = o['kipp'] + 2.6 * s * w; o['hx'] = .03 * s * w; o['lv'] = o['rv'] = w; o['lb'], o['rb'] = 1, -1; o['lx'] -= .06 * w; o['rx'] += .06 * w; o['ly'] -= .14 * max(0, s) * w; o['ry'] -= .14 * max(0, -s) * w
    return o


# ---------------------------------------------------------------- Mund
MUND = [dict(), dict(mo=.38, mw=.105, mk=.5), dict(mo=.92, mw=.15, mk=.75)]  # zu, kleines D, grosses D mit Zunge


def mundfolge(huelle, fps=FPS, seed=0):
    """Huellkurve der Stimme (0-1 je Bild) -> Mundform je Bild, jede Form haelt 2-4 Bilder."""
    rr = random.Random(seed); o, i = [], 0
    while i < len(huelle):
        n = rr.choice([2, 3, 3, 4]); q = max(huelle[i:i + n]); f = 0 if q < .10 else 1 if q < .42 else 2
        if o and f == o[-1] and f and rr.random() < .7: f = 3 - f if q > .2 else 0
        o += [f] * n; i += n
    return o[:len(huelle)]


class Spieler:
    """Eine Figur in einem Plan. Reihenfolge der Aufrufe = Reihenfolge der Zeit."""
    def __init__(s, fig, x=0., y=-1.5, yaw=0, pose_='stehen', mimik='cool', z=0., seed=None, k=None, name=''):
        s.fig, s.x, s.y, s.z, s.name = dict(fig), x, y, z, name; s.basis = pose(pose_) if isinstance(pose_, str) else {**R, **pose_}; s.basis['yaw'] = yaw if 'yaw' not in (POSEN.get(pose_, {}) if isinstance(pose_, str) else pose_) else s.basis['yaw']; s.miene = PU.mimik(mimik) if isinstance(mimik, str) else mimik
        s.ep, s.em, s.wege, s.spr, s.ef, s.rede, s.zusatz, s.extra = [], [], [], [], [], [], [], []; s.seed = seed if seed is not None else (zlib.crc32(f'{name}{x:.2f}'.encode()) % 997); s.k = k or s.fig['mass']; s.mundbilder = None; s.sicht = (-1e9, 1e9)

    # -- Zeitleiste
    def pose(s, t, name='', dauer=.32, **k):
        """Neue Pose. Ohne Namen werden nur die genannten Werte geaendert."""
        s.ep.append((t, dauer, POSEN[name] if name else None, k)); return s
    def dreh(s, t, yaw, dauer=.24, **k): return s.pose(t, '', dauer, yaw=yaw, **k)
    def blick(s, t, yaw=0, nick=0, dauer=.2, auge=None): s.pose(t, '', dauer, kyaw=yaw, nick=nick); auge is not None and s.mimik(t - .04, None, .1, blick=auge); return s
    def mimik(s, t, name=None, dauer=.16, **k): s.em.append((t, dauer, name, k)); return s
    def ding(s, t, hand, fn): return s.pose(t, '', .001, **{hand + 'ding': fn})
    def vor(s, t, fn): return s.pose(t, '', .001, vding=fn)                                         # Ding vor dem Bauch zwischen beiden Haenden
    def gehe(s, t0, t1, x, y=None, art='gehen', yaw_ende=None, yaw=None): s.wege.append((t0, t1, x, y, art, yaw_ende, yaw)); return s
    def renne(s, t0, t1, x, y=None, **k): return s.gehe(t0, t1, x, y, 'rennen', **k)
    def spring(s, t, h=.7, dx=0., luft=None): s.spr.append((t, h, dx, luft or 2 * math.sqrt(2 * h * .5 * s.k / 9.81) * 1.15)); return s
    def werde(s, t, dauer=.5, **k): s.ef.append((t, dauer, k)); return s                              # Aussehen aendert sich (dicker, muede, anderes Shirt)
    def sprich(s, t0, t1, huelle=None): s.rede.append((t0, t1, huelle)); return s
    def zittern(s, t0, t1, st=.012): s.zusatz.append((t0, t1, lambda t, st=st: dict(kx=st * math.sin(t * 95), hx=st * .6 * math.sin(t * 83 + 1)))); return s
    def sitz(s, t, hoehe=.35, name='sitzen', dauer=.36, **k): s.pose(t, name, dauer, **{'hy': max(.08, s.fig['beine'] - hoehe / (.5 * s.k)), **k}); return s     # Huefte genau auf Sitzhoehe (Meter)
    def dazu(s, t0, t1, ort, fn): s.extra.append((t0, t1, ort, fn)); return s                       # fn(g) am 'kopf', 'boden', 'l' oder 'r' (Hand) mitmalen
    def nicken(s, t, n=2, st=9): s.zusatz.append((t, t + n * .28, lambda q, t=t, n=n: dict(nick=st * abs(math.sin(math.pi * (q - t) / .28))))); return s
    def schuetteln(s, t, n=2, st=16): s.zusatz.append((t, t + n * .32, lambda q, t=t: dict(kyaw=st * math.sin(2 * math.pi * (q - t) / .32)))); return s
    def wink(s, t0, t1, hand='r'): s.zusatz.append((t0, t1, lambda t: {hand + 'r': 24 * math.sin((t - t0) * 2 * math.pi / .36), hand + 'x': .04 * math.sin((t - t0) * 2 * math.pi / .36)})); return s
    def wippen(s, t0, t1, T=.5, h=.05): s.zusatz.append((t0, t1, lambda t: dict(hy=h * (1 - abs(math.sin(math.pi * (t - t0) / T)))))); return s
    def tippen(s, t0, t1, hand='r', st=.03, T=.2): s.zusatz.append((t0, t1, lambda t: {hand + 'y': st * abs(math.sin(math.pi * (t - t0) / T))})); return s
    def lachen(s, t0, t1): s.zusatz.append((t0, t1, lambda t: dict(hy=.018 * abs(math.sin((t - t0) * 15)), ky=.012 * math.sin((t - t0) * 30), kipp=2 * math.sin((t - t0) * 7)))); return s

    # -- Auswertung
    def _figur(s, t):
        f = s.fig
        for t0, d, k in s.ef:
            if t < t0: break
            u = weich((t - t0) / d) if d > 0 else 1; g = dict(f)
            for a, v in k.items(): p = f.get(a); g[a] = p + (v - p) * u if isinstance(v, (int, float)) and isinstance(p, (int, float)) and not isinstance(v, bool) else mix(p, v, u) if isinstance(v, str) and v.startswith('#') and isinstance(p, str) else (v if u >= .5 else p)
            f = g
        return f

    def _ort(s, t):
        """Ort, Phase, Tempo (H/s), Richtung und Gewicht des Gehens."""
        x, y = s.x, s.y; z = None
        for t0, t1, zx, zy, art, ye, yw in s.wege:
            zy = y if zy is None else zy
            if t < t0: break
            d = math.hypot(zx - x, zy - y); T = max(.05, t1 - t0); a = min(.22, T * .3); q = clamp(t - t0, 0, T); v = 1 / (T - a); u = v * q * q / 2 / a if q < a else v * (q - a / 2) if q < T - a else 1 - v * (T - q) ** 2 / 2 / a; h = d / (.5 * s.k)
            g = min(clamp((t - t0) / .16, 0, 1), clamp((t1 + .12 - t) / .24, 0, 1)) if t < t1 + .12 else 0; z = dict(u=u, h=h, art=art, dx=zx - x, dy=zy - y, w=g, T=T, ye=ye, t1=t1, t0=t0, yaw=yw); x, y = x + (zx - x) * u, y + (zy - y) * u
        return x, y, z

    def stand(s, t):
        f = s._figur(t); p = dict(s.basis); rr = random.Random(s.seed)
        for t0, d, name, k in s.ep:
            if t < t0: break
            z = {**{a: v for a, v in (({**R, 'yaw': p['yaw'], 'kyaw': 0, 'schwung': 0, 'lding': p.get('lding'), 'rding': p.get('rding'), 'vding': p.get('vding')} if name is not None else p)).items()}, **{a: v for a, v in (name or {}).items() if not a.endswith('_')}, **k}
            u = (t - t0) / d if d > 0 else 1; p = misch(p, z, feder(u), u)
        x, y, w = s._ort(t); hoch = 0.; schw = 0
        if w:
            if w['w'] > 0:
                ri = w['yaw'] if w['yaw'] is not None else clamp(math.degrees(math.atan2(w['dx'], -w['dy'])), -150, 150); ri = math.copysign(min(abs(ri), 82) if abs(ri) < 110 else abs(ri), ri); sx = math.sin(math.radians(ri)); L = f['beine']; D = clamp(w['h'] / w['T'] * (.68 if w['art'] == 'gehen' else .48), .75 * L, 1.55 * L if w['art'] == 'gehen' else 2.9 * L); n = max(1, round(w['h'] / D * 2)) / 2; D = w['h'] / n; ph = (w['u'] * n + .27) % 1; st = .54 if w['art'] == 'gehen' else .36
                g = gang(ph, min(D * st, 1.25 * L), sx, L, w['art']); hoch += g.pop('hub', 0) * w['w']; halb = {a: v for a, v in g.items() if not (a[0] in 'lr' and a[1:] in ('x', 'y', 'b', 'h') and (p.get(a[0] + 'ding') or p.get('vding')))}; p = {**p, **{a: (p.get(a, 0) + (v - p.get(a, 0)) * w['w'] if not isinstance(v, str) and a not in HART else (v if w['w'] > .5 else p.get(a))) for a, v in halb.items()}}; p['yaw'] = lerp(p['yaw'], ri, weich(w['w'])); schw += math.sin(ph * 4 * math.pi) * .6 * w['w']
            elif t >= w['t1'] and w['ye'] is not None and not any(e[0] >= w['t1'] and 'yaw' in e[3] and e[0] <= t for e in s.ep): p['yaw'] = w['ye']
            elif t >= w['t1'] and w['ye'] is None and not any(e[0] >= w['t0'] and ('yaw' in e[3]) and e[0] <= t for e in s.ep) and s.wege: p['yaw'] = clamp(math.degrees(math.atan2(w['dx'], -w['dy'])), -60, 60)
        if w and w['ye'] is not None and 0 < (dq := (t - w['t1'] + .12) / .34) < 1:      # beim Drehen am Ende setzt der Standfuss kurz um, statt zu gleiten
            for n in 'lr': p[n + 'fy'] = max(p.get(n + 'fy', 0), .045 * beule(dq))
        for t0, h, dx, luft in s.spr:                                       # Sprung: 4 Bilder tief, 3 strecken, Flug, 4 Bilder Landung
            q = t - t0
            if q < 0: continue
            if q < .16: u = raus(q / .16); p = misch(p, {**p, 'hy': .30, 'lean': p['lean'] + 6, 'lx': -.38, 'ly': .42, 'rx': .38, 'ry': .42}, u)
            elif q < .28 + luft:
                u = clamp((q - .16) / .12, 0, 1); p = misch({**p, 'hy': .30, 'lx': -.38, 'ly': .42, 'rx': .38, 'ry': .42}, {**p, 'hy': 0, 'lx': -.30, 'ly': -.42, 'rx': .30, 'ry': -.42, 'lb': -1, 'rb': 1}, raus(u)); v = clamp((q - .22) / (luft + .06), 0, 1); hoch += h * 4 * v * (1 - v); e = beule(v); p['lfy'] = p.get('lfy', 0) + .26 * e; p['rfy'] = p.get('rfy', 0) + .16 * e; p['lfa'] = 20 * e; x += dx * v
            else: v = q - .28 - luft; x += dx; e = math.exp(-v * 9); p = misch(p, {**p, 'hy': .26, 'lx': -.40, 'ly': .40, 'rx': .40, 'ry': .40}, e); schw += math.sin(v * 22) * e
        for t0, t1, fn in s.zusatz:
            if t0 <= t < t1: k = min(1, (t - t0) / .1, (t1 - t) / .1); [p.__setitem__(a, p.get(a, 0) + v * k) for a, v in fn(t).items()]
        o = rr.random() * 6; p['atem'] = p.get('atem', 0) + math.sin(t * 2 * math.pi / 3.1 + o); p['lean'] += .55 * math.sin(t * .9 + o * 2); p['kipp'] += .9 * math.sin(t * 1.23 + o); p['ky'] += .006 * math.sin(t * 2 * math.pi / 3.1 + o - .5)          # nie ganz still
        for n, u in (('l', 1), ('r', -1)):
            if not (w and w['w'] > .2): p[n + 'x'] += .008 * math.sin(t * 1.1 + o + u); p[n + 'y'] += .009 * math.sin(t * 2 * math.pi / 3.1 + o + .6)
        p['schwung'] = (p.get('schwung') or 0) + schw + .18 * math.sin(t * 2.2 + o)
        return f, p, s._gesicht(t, f), x, y, hoch

    def _gesicht(s, t, f):
        m = dict(s.miene)
        for t0, d, name, k in s.em:
            if t < t0: break
            z = {**(PU.mimik(name) if name else m), **k}; u = clamp((t - t0) / d, 0, 1) if d > 0 else 1; m = {a: (z[a] if a in ('stern', 'herz', 'spirale') and u > .4 else m[a] if a in ('stern', 'herz', 'spirale') else (z[a] if u > .35 else m[a]) if a in ('zu', 'froh') else m[a] + (z[a] - m[a]) * raus(u)) for a in m}
        if f['muede']: m['lid'] = max(m['lid'], .25 + .4 * f['muede']) if m['lid'] > .2 else m['lid'] + .10 * f['muede']
        for t0, t1, hu in s.rede:
            if t0 <= t < t1:
                i = int((t - t0) * FPS)
                if hu is None: hu = [.5 + .5 * math.sin(q * 1.3) * math.sin(q * .37 + s.seed) for q in range(int((t1 - t0) * FPS) + 5)]
                fo = mundfolge(hu, seed=s.seed); q = fo[min(i, len(fo) - 1)]; tr = m['mk'] < 0
                if q: m.update(MUND[q]); m['mf'] = 0; tr and m.update(mk=-.1)
                else: m['mo'] = 0
        rr = random.Random(s.seed + 5); q = rr.uniform(.6, 2.6)             # Blinzeln: 2 Bilder zu, 2 auf
        while q < t + .2:
            if q <= t < q + 4 * b and m['froh'] < .5 and m['zu'] < .5 and not (m['stern'] or m['herz'] or m['spirale']):
                i = int((t - q) * FPS + 1e-6)
                if i in (1, 2): m['zu'] = 1
                else: m['lid'] = max(m['lid'], .62)
            q += rr.uniform(3., 4.5)
        return m

    def akteur(s, t, pl, **kw):
        import komposition as K
        f, p, m, x, y, h = s.stand(t); ex = [e for e in s.extra if e[0] <= t < e[1]]; li = 1 if pl is None or pl.licht_x >= 0 else -1
        def mal(g):
            PU.zeichne(g, f, p, m, t, li)
            if ex:
                sp = -1 if p['yaw'] < 0 else 1; J = PU.knochen(f, PU.spiegeln(p) if sp < 0 else p); wo = dict(kopf=J['kopf'], boden=(0, h), l=J['larm' if sp > 0 else 'rarm'][2], r=J['rarm' if sp > 0 else 'larm'][2])
                for _, _, o, fn in ex: g.save(); g.translate(wo[o][0] * sp, wo[o][1]); fn(g, t); g.restore()
        weit = max([getattr(p.get(a), 'weit', 0) for a in ('lding', 'rding', 'vding')]); return K.Akteur(mal, x, y, s.z, s.k, h, **{**(dict(breit=2.4 + weit, oben=4.3 + weit * .5) if weit else {}), **kw})


def pruefe(sp, t0, t1):
    """Prueft Stopps: gleitet ein Standfuss? Gibt groesste Abweichung in H je Bild zurueck."""
    alt, max_ = {}, 0.
    for i in range(int((t1 - t0) * FPS)):
        t = t0 + i * b; f, p, m, x, y, h = sp.stand(t); J = PU.knochen(f, p)
        for n in 'lr':
            fx = J[n + 'bein'][3][0] + x / (.5 * sp.k); am = p[n + 'fy'] < .012 and h < .01
            if am and n in alt and abs(p['yaw'] - alt.get('yaw', 999)) < 2.5: max_ = max(max_, abs(fx - alt[n]))
            if am: alt[n] = fx
            else: alt.pop(n, None)
        alt['yaw'] = p['yaw']                                               # Drehen auf dem Ballen ist erlaubt
    return max_

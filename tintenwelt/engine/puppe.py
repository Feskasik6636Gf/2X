"""Die Figur: ein flacher Tinten-Mensch, aus Parametern gezeichnet. Masse aus STYLE_BIBLE 1.1-1.6.
zeichne(g, figur, pose, mimik, t)  ->  malt um den Punkt (0,0) = Boden zwischen den Fuessen, Einheit H."""
import math, skia
from zeichnen import *

# ---------------------------------------------------------------- Figur
HAUT_HELD, HAUT_SCHATTEN = '#ffffff', '#e6836f'         # Held: weiss wie auf dem Avatar des Kanals


def fragezeichen(g, x, y, k):
    """Zeichen des Helden auf dem Hoodie: weisses Fragezeichen mit Tintenrand, zwischen den Kordeln."""
    g.save(); g.translate(x, y); g.scale(1.22 * k, 1.22); q = [(-.062, -.085), (-.045, -.135), (.005, -.152), (.055, -.128), (.066, -.078), (.038, -.036), (.004, -.010), (.0, .028)]
    for w, c in ((.078, TINTE), (.048, '#ffffff')): strich(g, q, w, c); g.drawPath(kreis(0, .092, w * .5 + .002), P(c))
    g.restore()


def hautton(haut, weiss, a, b):
    """Schattenfarbe der Haut: weisse Haut bekommt den Lilaton der Vorlage (Anteil a), jede andere den warmen Ton des Avatars (Anteil b)."""
    return mix(haut, weiss, a) if haut == '#ffffff' else mix(haut, HAUT_SCHATTEN, b)


GRUND = dict(kopf=1., kopfform='ball', hunger=0., beine=1.0, rumpf=.91, breite=1., bauch=0., muskel=0., duenn=0., alt=0., hals=0., mass=1.,
             haut='#ffffff', haar=None, haarfarbe='#6b3410', bart=None, brille=None, hut=None, wimpern=False, muede=0., rot=0., wange=0., pflaster=False, traene=0., schweiss=0.,
             oben='hoodie', obenfarbe='#0b4be0', zweit='#19b6d8', innen='#f4efe6', unten='jeans', untenfarbe='#24376b', schuhe='sneaker', schuhfarbe='#ffffff', schuhzweit='#2b57c9',
             schmuck=(), arm=1., auge=1., braue=1., brauenfarbe=None, ohr=False, aufdruck=None, iris='#6b3fc0', augenart=None, oesen=None,
             umhang=None, guertel=None, schultern=None, kragen=None, handschuh=None, schaft=None, maske=None, emblem=None, klappe=False, schaerpe=None)      # Kostuemteile, siehe kostueme.py
TYPEN = {
    'teen': {},
    'held': dict(haut=HAUT_HELD, haar='sturm', haarfarbe='#2b2a2e', hut=None, obenfarbe='#a4f000', zweit='#ffffff', aufdruck=fragezeichen, augenart='gross', brauenfarbe='#17131f', schuhzweit='#a4f000'),      # Held des Kanals (Avatar)
    'kind': dict(beine=.52, rumpf=.66, breite=.86, mass=.86, auge=1.12, arm=.74),
    'kleinkind': dict(beine=.36, rumpf=.56, breite=.84, mass=.8, auge=1.15, arm=.62),
    'frau': dict(breite=.9, mass=1.14, wimpern=True), 'mann': dict(breite=1.08, mass=1.2, beine=1.06, rumpf=.98),
    'dick': dict(breite=1.12, bauch=1., mass=1.2, kopfform='breit'), 'muskel': dict(muskel=1., hals=.1, mass=1.3, beine=1.05, rumpf=1.),
    'alt': dict(alt=1., mass=1.08, haarfarbe='#c9c4d6'), 'hungrig': dict(hunger=1.)}


def hungern(f, k=()):
    """Leitet aus f['hunger'] (0 satt .. .35 mager .. .7 hungrig .. 1 ausgehungert) Kopf, Hals, Glieder und Augenringe ab: 02 2:29, 2:36, 10:13, 10:41. Was in k steht, geht vor."""
    if f['hunger'] <= 0:
        if f['kopfform'] == 'birne': f['hunger'] = 1.
        return f
    h = f['hunger']
    for n, w in dict(kopfform='ball' if h < .08 else 'birne', duenn=.62 * h, hals=max(f['hals'], .115 * h), breite=f['breite'] * (1 - .10 * h), muede=max(f['muede'], min(1, 1.15 * h)), bauch=0.).items():
        if n not in k: f[n] = w
    return f


def figur(typ='teen', **k):
    f = dict(GRUND); f.update(TYPEN[typ]); f.update(k); f['typ'] = typ
    if f['oben'] != 'hoodie' and 'aufdruck' not in k: f['aufdruck'] = None      # das Zeichen gehoert zum Hoodie
    f = hungern(f, k)
    if f['muskel'] and 'arm' not in k: f['arm'] = 1.12
    return f


# ---------------------------------------------------------------- Pose
RUHE = dict(yaw=0, kyaw=0, nick=0, kipp=0, lean=0, hx=0, hy=0, kx=0, ky=0, atem=0,
            lx=-.07, ly=.695, lb=1, lh='ruhe', lr=0, lo=0, rx=.07, ry=.695, rb=-1, rh='ruhe', rr=0, ro=0,
            lfx=0, lfy=0, lfa=0, lk=1, lv=0, rfx=0, rfy=0, rfa=0, rk=-1, rv=0, sitz=0, liegt=0)
NEUTRAL = dict(lid=.42, slant=0, zu=0, froh=0, auge=1., bl=0, br=0, wl=0, wr=0, kl=0, kr=1, mw=.13, mk=.5, mo=0, mf=0, mx=0, zahn=0, zunge=1, blick=0, blicky=0, stern=0, herz=0, spirale=0, gebiss=0)
# bl/br Hoehe der Braue (+ = hoch), wl/wr Winkel (+ = innen hoch, traurig), kl/kr Knick
MIMIK = {
    'cool': {}, 'neutral': dict(kr=0, mk=.05, lid=.3), 'grinsen': dict(mw=.17, mk=.8, mx=.03, lid=.45),
    'froh': dict(froh=1, bl=.03, br=.03, kl=.4, kr=.4, mw=.17, mk=.9, mo=.8, lid=0), 'lachen': dict(froh=1, bl=.05, br=.05, kl=.5, kr=.5, mw=.22, mk=1, mo=1.25, lid=0),
    'staunen': dict(lid=0, auge=1.12, bl=.10, br=.10, kl=.5, kr=.5, mw=.07, mo=.55, mf=1), 'wach': dict(lid=0, bl=.03, br=.03, kr=.3, mk=.6),
    'traurig': dict(lid=.12, wl=16, wr=16, kr=0, bl=.02, br=.02, mw=.11, mk=-.7), 'weinen': dict(lid=.0, wl=20, wr=20, kr=0, mw=.15, mk=-.9, mo=.35),
    'wuetend': dict(lid=.38, slant=15, wl=-19, wr=-19, bl=-.045, br=-.045, kr=0, mw=.15, mk=-.35), 'bruellen': dict(lid=.3, slant=15, wl=-20, wr=-20, bl=-.03, br=-.03, kr=0, mw=.2, mk=-.2, mo=1.2, zahn=1),
    'angst': dict(lid=0, auge=1.08, wl=17, wr=17, bl=.07, br=.07, kr=0, mw=.13, mk=-.5, mo=.18), 'muede': dict(lid=.68, kr=0, bl=-.01, br=-.01, mw=.1, mk=-.2),
    'skeptisch': dict(lid=.5, bl=-.03, br=.05, kr=1.2, mw=.12, mk=-.12, mx=.04), 'ruhig': dict(zu=1, kr=0, mw=.1, mk=.4), 'verliebt': dict(lid=0, herz=1, bl=.05, br=.05, mw=.17, mk=.9),
    'begeistert': dict(lid=0, stern=1, bl=.08, br=.08, mw=.2, mk=1, mo=.9), 'verlegen': dict(lid=.35, wl=9, wr=9, kr=0, mw=.1, mk=.3, mx=-.05), 'ekel': dict(lid=.55, slant=8, wl=-6, wr=8, kr=.6, mw=.14, mk=-.6, mx=.03),
    'stolz': dict(lid=.6, bl=.03, br=.03, mw=.16, mk=.8), 'frech': dict(lid=.36, bl=.02, br=.05, kr=1.1, mw=.31, mk=1, mo=.66, mx=.03, gebiss=1),
    'benommen': dict(spirale=1, lid=0, kr=0, wl=8, wr=8, mw=.12, mk=-.2, mo=.2)}


def mimik(name='cool', **k): m = dict(NEUTRAL); m.update(MIMIK[name]); m.update(k); return m


# ---------------------------------------------------------------- Haende (Handgelenk = 0,0; +x = Verlaengerung des Unterarms; -y = Daumenseite)
F3 = .076
HAND = {  # (Finger hinter dem Ding), Ballen, (Finger davor), Daumen
    'ruhe': dict(f=[((.13, .065), (.255, .075)), ((.15, .002), (.285, .012)), ((.13, -.055), (.26, -.045))], d=((.045, -.07), (.165, -.105))),
    'offen': dict(f=[((.12, .06), (.245, .15)), ((.15, .02), (.31, .055)), ((.14, -.03), (.30, -.045))], d=((.075, -.06), (.128, -.186))),
    'winken': dict(f=[((.12, .06), (.26, .13)), ((.15, .01), (.33, .02)), ((.13, -.045), (.29, -.09))], d=((.07, -.06), (.117, -.178))),
    'zeigen': dict(f=[((.12, .075), (.165, .075)), ((.145, .015), (.19, .015)), ((.12, -.045), (.36, -.045))], d=((.05, -.03), (.165, .045))),
    'faust': dict(f=[((.10, .075), (.185, .075)), ((.115, .0), (.205, .0)), ((.10, -.07), (.185, -.07))], d=((.045, -.085), (.15, -.055))),
    'griff': dict(f=[((.105, .075), (.20, .075)), ((.12, .0), (.215, .0)), ((.105, -.07), (.20, -.07))], d=((.05, -.09), (.175, -.125)), halten=1),
    'prise': dict(f=[((.12, .075), (.18, .085)), ((.14, .015), (.21, .02)), ((.12, -.05), (.255, -.075))], d=((.06, -.09), (.225, -.13)), halten=1),
    'daumen': dict(f=[((.10, .075), (.18, .075)), ((.115, .0), (.20, .0)), ((.10, -.06), (.185, -.06))], d=((.08, -.08), (.095, -.25))),
    'sieg': dict(f=[((.12, .07), (.17, .075)), ((.14, .0), (.33, .05)), ((.13, -.05), (.33, -.10))], d=((.05, -.0), (.155, .06))),
    'pistole': dict(f=[((.12, .075), (.17, .075)), ((.145, .015), (.195, .015)), ((.12, -.045), (.37, -.045))], d=((.07, -.06), (.105, -.225))),
    'drei': dict(f=[((.12, .06), (.30, .14)), ((.14, .01), (.34, .02)), ((.13, -.045), (.32, -.10))], d=((.05, -.0), (.145, .065))),
    'flach': dict(f=[((.12, .05), (.27, .05)), ((.14, .0), (.31, .0)), ((.12, -.05), (.28, -.05))], d=((.06, -.07), (.15, -.12))),
}


def hand(g, art, haut, spiegel=1, ding=None, s=1., lw=LINIE, dreh=0., bildspiegel=1, duerr=0.):
    h = HAND[art]; g.save(); g.scale(s, s * spiegel); lw = lw / s
    kern = lambda: P(haut, shader=verlauf((0, -.12), (0, .14), [(0, '#ffffff' if haut == '#ffffff' else hell(haut, .3), 1), (.55, haut, 1), (1, hautton(haut, '#e9c9e2', .75, .38), 1)] if spiegel > 0 else [(0, hautton(haut, '#e9c9e2', .75, .38), 1), (.45, haut, 1), (1, hell(haut, .3), 1)]))
    kn = mix(haut, '#3a1a7c', .50); D = duerr; ro = 1 - .25 * D
    def fin(q, w=F3):
        a, b = q; b = (b[0] + (b[0] - a[0]) * .13 * D, b[1] + (b[1] - a[1]) * .13 * D); tinte(g, kapsel(a, b, w * ro), kern(), lw)
        if D > .25 and math.dist(a, b) > .06:                               # Knoechel: zwei kurze Boegen quer, Sehne laengs (02 2:36, 10:13)
            v = ((b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b)); n = (-v[1], v[0])
            for e_ in (.50, .60): c_ = (lerp(a[0], b[0], e_), lerp(a[1], b[1], e_)); k_ = w * ro * .24; strich(g, [(c_[0] - n[0] * k_, c_[1] - n[1] * k_), (c_[0] + v[0] * .007, c_[1] + v[1] * .007), (c_[0] + n[0] * k_, c_[1] + n[1] * k_)], .0075, kn, .75 * D)
    if D > .1:                                                              # duennes Handgelenk schaut aus dem Aermel
        tinte(g, kapsel((-.07, 0), (.05, 0), .098, .088), kern(), lw); strich(g, [(-.035, -.012), (.0, -.004), (.03, .0)], .008, kn, .7 * D)
    halten = h.get('halten')
    if not halten: [fin(q) for q in h['f']]
    tinte(g, kreis(.085, 0, lerp(.095, .088, D), lerp(.1, .083, D)), kern(), lw)
    if D > .25: [strich(g, [(.045, y_ * .45), (.135, y_)], .0075, kn, .6 * D) for y_ in (-.042, -.006, .032)]
    if ding:
        g.save(); g.translate(.155 if art != 'prise' else .262, 0 if art != 'prise' else -.112); g.scale(1, spiegel); getattr(ding, 'aufrecht', False) and (g.rotate(-dreh), g.scale(bildspiegel, 1)); g.scale(1 / s, 1 / s); sicher(g, ding); g.restore()
    if halten: [fin(q) for q in h['f']]
    fin(h['d'], .083); g.restore()


# ---------------------------------------------------------------- Glieder
def glied(g, a, k, e, w0, w1, w2, c, licht=-1, falten=1., glanz=True, lw=LINIE, knie=False):
    form = plus(kapsel(a, k, w0, w1), kapsel(k, e, w1, w2)) if not knie else plus(kapsel(a, k, w0, w1), _hose(k, e, w1, w2))
    if knie:                                                              # Knie aussen eckig
        va, ve = (k[0] - a[0], k[1] - a[1]), (e[0] - k[0], e[1] - k[1]); cr = va[0] * ve[1] - va[1] * ve[0]; la, le = math.hypot(*va) or 1e-6, math.hypot(*ve) or 1e-6
        win = abs(math.asin(clamp(cr / (la * le), -1, 1)))
        if win > .35:
            s = -1 if cr > 0 else 1; na, ne = (-va[1] / la * s, va[0] / la * s), (-ve[1] / le * s, ve[0] / le * s); h = w1 / 2
            m = ((na[0] + ne[0]) / 2, (na[1] + ne[1]) / 2); ml = math.hypot(*m) or 1; q = (k[0] + m[0] / ml * h * 1.18, k[1] + m[1] / ml * h * 1.18)
            form = plus(form, rund([(k[0] + na[0] * h - va[0] / la * .12, k[1] + na[1] * h - va[1] / la * .12), q, (k[0] + ne[0] * h + ve[0] / le * .12, k[1] + ne[1] * h + ve[1] / le * .12), k], .05))
    tinte(g, form, P(c), lw)

    def innen():
        W = (w0 + w2) / 2
        n = lambda p, q: (lambda d, l: (-d[1] / l, d[0] / l))((q[0] - p[0], q[1] - p[1]), math.dist(p, q) or 1)
        n1, n2 = n(a, k), n(k, e)
        s1 = licht if n1[0] * 1. + n1[1] * -.6 > 0 else -licht; s2 = licht if n2[0] * 1. + n2[1] * -.6 > 0 else -licht
        o = lambda p, q, s, d: (p[0] + q[0] * s * d, p[1] + q[1] * s * d)
        mid = ((n1[0] * s1 + n2[0] * s2) / 2, (n1[1] * s1 + n2[1] * s2) / 2)
        L = lambda d: [o(a, n1, s1, d), (k[0] + mid[0] * d, k[1] + mid[1] * d), o(e, n2, s2, d)]
        g.drawPath(poly(L(-W * .47), False), P(dunkel(c, .34), .85, W * .34, blur=.012))
        if glanz: g.drawPath(poly(L(W * .16), False), P(hell(c, .16), .8, W * .20, blur=.012))
        win = abs(math.atan2(n1[0] * n2[1] - n1[1] * n2[0], n1[0] * n2[0] + n1[1] * n2[1]))
        if falten and win > .5:
            inn = (-(a[0] + e[0] - 2 * k[0]), -(a[1] + e[1] - 2 * k[1])); l = math.hypot(*inn) or 1; i = (-inn[0] / l, -inn[1] / l); qx = (-i[1], i[0])
            for j, u in enumerate((-.35, .1, .5)):
                p0 = (k[0] + i[0] * W * .45 + qx[0] * W * u, k[1] + i[1] * W * .45 + qx[1] * W * u); strich(g, [p0, (p0[0] - i[0] * W * (.5 - .1 * j) + qx[0] * W * u * .5, p0[1] - i[1] * W * (.5 - .1 * j) + qx[1] * W * u * .5)], .009, TINTE, .55)
    in_form(g, form, innen); return form


def _hose(k, e, w1, w2):
    """Unterschenkel: gerade Roehre, unten gerade abgeschnitten."""
    d = math.dist(k, e) or 1e-6; u = ((e[0] - k[0]) / d, (e[1] - k[1]) / d); n = (-u[1], u[0]); q = [(k[0] + n[0] * w1 / 2, k[1] + n[1] * w1 / 2), (e[0] + n[0] * w2 / 2, e[1] + n[1] * w2 / 2), (e[0] - n[0] * w2 / 2, e[1] - n[1] * w2 / 2), (k[0] - n[0] * w1 / 2, k[1] - n[1] * w1 / 2)]
    return plus(rund(q, [.001, .03, .03, .001]), kreis(*k, w1 / 2))


def manschette(g, e, w, b, c, lw=LINIE, l=.085):
    g.save(); g.translate(*e); g.rotate(math.degrees(w)); r = rechteck(-l * .72, -b / 2, l, b, .022); tinte(g, r, P(dunkel(c, .12)), lw)
    for i in range(4): y = -b * .3 + i * b * .2; strich(g, [(-l * .45, y), (l * .06, y)], .007, TINTE, .5)
    g.restore()


def muskelarm(g, S, E, W, m, haut, stoff_, licht, lw=LINIE):
    """Kraeftiger Arm: Bizeps und Unterarm sind Beulen, der Aermel ist ueber dem Ellbogen aufgerollt. stoff_ None = nackt."""
    h2 = hautton(haut, '#cfc4e6', .28, .16); q = (lerp(E[0], W[0], .34), lerp(E[1], W[1], .34)); d = math.dist(E, W) or 1e-6; n = (-(W[1] - E[1]) / d, (W[0] - E[0]) / d); u = plus(kapsel(E, W, .23 + .05 * m, .16 + .02 * m), kreis(q[0], q[1], .125 + .035 * m)); tinte(g, u, P(h2), lw)
    in_form(g, u, lambda: (g.drawPath(kreis(q[0] - .05 * licht * -1, q[1] - .03, .10, .10), P('#ffffff', .75, blur=.03)), strich(g, [(lerp(E[0], W[0], .15) + n[0] * .03, lerp(E[1], W[1], .15) + n[1] * .03), (lerp(E[0], W[0], .45) + n[0] * .055, lerp(E[1], W[1], .45) + n[1] * .055), (lerp(E[0], W[0], .75) + n[0] * .02, lerp(E[1], W[1], .75) + n[1] * .02)], .011, TINTE, .55), strich(g, [(lerp(E[0], W[0], .25) - n[0] * .05, lerp(E[1], W[1], .25) - n[1] * .05), (lerp(E[0], W[0], .55) - n[0] * .035, lerp(E[1], W[1], .55) - n[1] * .035)], .010, TINTE, .45)))
    b = (lerp(S[0], E[0], .46), lerp(S[1], E[1], .46)); c = stoff_ or h2; o = plus(kapsel(S, E, .30 + .07 * m, .25 + .05 * m), kreis(b[0], b[1], .155 + .045 * m), kreis(S[0], S[1], .165 + .05 * m)); tinte(g, o, P(c), lw); d2 = math.dist(S, E) or 1e-6; k = ((E[0] - S[0]) / d2, (E[1] - S[1]) / d2); v = (-k[1], k[0]); pu = lambda a, z: (S[0] + k[0] * a * d2 + v[0] * z, S[1] + k[1] * a * d2 + v[1] * z)
    in_form(g, o, lambda: (g.drawPath(kreis(b[0] + .09 * (1 if licht < 0 else -1), b[1] + .06, .13, .20), P(dunkel(c, .30), .55, blur=.04)), g.drawPath(kreis(b[0] - .07 * (1 if licht < 0 else -1), b[1] - .05, .07, .10), P(hell(c, .3), .8, blur=.03)), strich(g, [pu(.12, .11), pu(.30, .03), pu(.42, -.07)], .011, TINTE, .5), strich(g, [pu(.55, .13), pu(.75, .09), pu(.9, .02)], .010, TINTE, .45)))
    if stoff_: g.save(); g.translate(*pu(.95, 0)); g.rotate(math.degrees(math.atan2(k[1], k[0]))); r = rechteck(-.055, -.165 - .02 * m, .11, .33 + .04 * m, .03); tinte(g, r, P(hell(c, .12)), lw); strich(g, [(0, -.14), (.012, 0), (0, .14)], .009, TINTE, .5); g.restore()


# ---------------------------------------------------------------- Schuhe
def sicher(g, fn, *a):
    """Fremde Zeichenfunktion: vergessenes restore() verschiebt sonst den Rest der Figur."""
    n = g.getSaveCount(); fn(g, *a); g.restoreToCount(n)


def _kappe_vorn(f, yaw): return f['schuhe'] == 'sneaker' and abs(yaw) < 40


def schuhkappe(g, x, y, w, yaw, f, lw=LINIE):
    """Sneaker von vorn bis 3/4: weisse Kuppel mit kleiner Laschenspitze, die VOR dem Hosensaum liegt; ein Querstreifen, dicke dunkle Sohle (01 3:29, 06 14:39)."""
    s = abs(math.sin(math.radians(yaw))); a = .088 + .075 * min(1, s / .56); d = 1 if yaw >= 0 else -1; g.save(); g.translate(x + d * .05 * s, y); g.rotate(w); g.scale(d, 1)
    q = skia.Path(); q.moveTo(-a, -.026); q.cubicTo(-a * .98, -.085, -a * .72, -.135, -a * .30, -.176); q.cubicTo(-a * .20, -.158, -a * .10, -.150, a * .06, -.148); q.cubicTo(a * .62, -.142, a * .96, -.095, a, -.026); q.close(); tinte(g, q, P(f['schuhfarbe']), lw)
    in_form(g, q, lambda: g.drawPath(rechteck(-a - .02, -.19, a * .62, .2), P('#cfd3ee', .55, blur=.012))); strich(g, [(-a * .66, -.066), (a * .66, -.066)], .024, f['schuhzweit'])
    tinte(g, rechteck(-a - .012, -.032, 2 * a + .030, .034, .006), P(TINTE), lw * .7); g.restore()


def schuh(g, x, y, w, yaw, f, lw=LINIE):
    """x,y = Knoechel ueber der Sohlenmitte (y = Bodenhoehe), w = Winkel Grad."""
    c, z, art = f['schuhfarbe'], f['schuhzweit'], f['schuhe']; s = math.sin(math.radians(yaw)); g.save(); g.translate(x, y); g.rotate(w)
    if art == 'barfuss': c = f['haut']
    if abs(s) < .34:                                                      # von vorn oder hinten
        o = rund([(-.075, -.20), (.075, -.20), (.10, -.05), (.112, -.012), (-.112, -.012), (-.10, -.05)], [.04, .04, .03, .01, .01, .03]); tinte(g, o, P(c), lw)
        if art == 'barfuss': [strich(g, [(-.05 + i * .035, -.012), (-.05 + i * .035, -.045)], .009) for i in range(4)]
        else:
            in_form(g, o, lambda: (g.drawPath(rechteck(-.2, -.085, .4, .028), P(z)), g.drawPath(rechteck(-.2, -.2, .13, .2), P('#cfd3ee', .55))))
            tinte(g, rechteck(-.118, -.03, .236, .032, .012), P(TINTE if art != 'stiefel' else '#3a2a4a'), lw * .7)
    else:
        d = 1 if s > 0 else -1; g.scale(d, 1); l = .13 + .15 * abs(s)
        o = rund([(-.115, -.21), (.055, -.21), (.10, -.13), (l * .82, -.095), (l, -.05), (l, -.015), (-.13, -.015), (-.135, -.08)], [.03, .03, .05, .05, .04, .01, .01, .04])
        if art == 'stiefel': o = plus(o, rechteck(-.125, -.34, .19, .2, .02))
        tinte(g, o, P(c), lw)
        if art == 'sneaker': strich(g, [(l * .70, -.095), (l * .62, -.065), (l * .66, -.03)], .010, TINTE, .8); [strich(g, [(.075 + i * .035, -.150 + i * .022), (.055 + i * .035, -.118 + i * .020)], .013, z) for i in range(2)]
        if art == 'barfuss': [strich(g, [(l - .02 - i * .03, -.012), (l - .025 - i * .03, -.045)], .009) for i in range(3)]
        else:
            in_form(g, o, lambda: (g.drawPath(poly([(-.02, -.02), (.035, -.02), (.0, -.15), (-.04, -.15)]), P(z)), g.drawPath(poly([(.05, -.02), (.085, -.02), (.055, -.13), (.02, -.13)]), P(z)), g.drawPath(rechteck(-.2, -.06, .6, .06), P('#c9cdea', .5))) if art == 'sneaker' else g.drawPath(rechteck(-.2, -.07, .6, .07), P(dunkel(c, .3), .6)))
            tinte(g, rund([(-.14, -.034), (l + .012, -.034), (l + .006, .002), (-.13, .002)], .012), P('#ffffff' if art == 'sneaker' else dunkel(c, .5)), lw * .8)
    g.restore()


# ---------------------------------------------------------------- Rumpf und Kleidung
def rumpf_form(f, yaw, saum=1.):
    """Umriss im Rumpfsystem: y = 0 Huefte, -rumpf = Kragen."""
    s = abs(math.sin(math.radians(yaw))); B = f['breite']; b, m, d = f['bauch'], f['muskel'], f['duenn']; k = 1 - .24 * s ** 1.2; R = f['rumpf']; vor = 1 if yaw >= 0 else -1
    H = [(-R, .27 * (1 + .55 * m + .22 * b)), (-R * .86, .35 * (1 + .62 * m + .25 * b)), (-R * .55, .405 * (1 + .50 * m + .42 * b - .12 * d)), (-R * .24, .42 * (1 - .10 * m + .62 * b - .22 * d)), (.035, .435 * (1 - .16 * m + .40 * b - .2 * d) * saum)]
    q = [(0, 0), (0, 0), (.05, .02), (.28, -.02), (.12, 0)]                # Bauch schiebt im Profil nach vorn
    r = [(w * B * k + (b * v[0] * s if vor > 0 else -b * v[1] * s), y) for (y, w), v in zip(H, q)]
    l = [(-(w * B * k + (b * v[0] * s if vor < 0 else -b * v[1] * s)), y) for (y, w), v in zip(H, q)]
    return l, r


def _rumpf_pfad(l, r):
    p = kurve(l, False, .5); q = r[::-1]
    p.lineTo(*q[0]); n = len(q)
    for i in range(n - 1):
        a, b, c, d = q[max(0, i - 1)], q[i], q[i + 1], q[min(n - 1, i + 2)]; k = .5 / 3
        p.cubicTo(b[0] + (c[0] - a[0]) * k, b[1] + (c[1] - a[1]) * k, c[0] - (d[0] - b[0]) * k, c[1] - (d[1] - b[1]) * k, *c)
    p.close(); return p


def rumpf(g, f, yaw, t, licht, lw=LINIE):
    art, c, z = f['oben'], f['obenfarbe'], f['zweit']; l, r = rumpf_form(f, yaw); form = _rumpf_pfad(l, r); s, co = math.sin(math.radians(yaw)), math.cos(math.radians(yaw)); R = f['rumpf']
    vorn = co > -.2; mx = .30 * s * f['breite'] + .22 * f['bauch'] * s; k = max(.25, abs(co))    # Mitte der Vorderseite wandert
    x0, x1 = l[-1][0], r[-1][0]; W = x1 - x0; X = lambda u: mx + u * k     # u in Frontkoordinaten
    if art in ('mantel', 'kleid', 'kittel'):
        lang = dict(mantel=.52, kleid=.42, kittel=.4)[art] * f['beine']; au = .07 if art != 'kleid' else .16
        rock = rund([(l[-2][0], l[-2][1]), (r[-2][0], r[-2][1]), (x1 + au, lang), (x0 - au, lang)], [.02, .02, .05, .05]); form = plus(form, rock)
    saum_y = -.075 if art in ('hoodie', 'pulli') else 0
    basis = P(c)
    tinte(g, form, basis, lw)

    def licht_und_falten():
        d = licht                                                         # Schatten auf der Gegenseite, Streif auf der Lichtseite
        g.drawPath(poly([((x1 if d < 0 else x0), -R), ((x1 if d < 0 else x0), .6)], False), P(dunkel(c, .36), .8, W * .26, blur=.03))
        g.drawPath(poly([((x0 if d < 0 else x1) + (W * .16 if d < 0 else -W * .16), -R), ((x0 if d < 0 else x1) + (W * .13 if d < 0 else -W * .13), .6)], False), P(hell(c, .16), .55, W * .1, blur=.02))
        g.drawPath(rechteck(x0 - .1, -R - .05, W + .2, .2), P(dunkel(c, .4), .55, blur=.05))        # Schatten vom Kopf
    in_form(g, form, licht_und_falten)

    def vorderteil():
        if art == 'hoodie' and vorn:
            y1, y0 = -.105, -.44 if f['aufdruck'] is not fragezeichen else -.30; q = rund([(X(-.185), y0), (X(.185), y0), (X(.29), y1), (X(-.29), y1)], .02); g.drawPath(q, P(dunkel(c, .07))); g.drawPath(q, P(TINTE, .9, .012))
            for u in (-1, 1): g.drawPath(poly([(X(u * .175), y0 + .03), (X(u * .262), y1 - .02)], False), _strichel(z, .012))
        if art in ('hemd', 'mantel', 'kittel', 'jacke') and vorn:
            iw = .13 if art != 'hemd' else 0
            if iw: g.drawPath(poly([(X(-.17), -R), (X(.17), -R), (X(iw), .8), (X(-iw), .8)]), P(f['innen'])); strich(g, [(X(-.17), -R), (X(-iw), .8)], .013); strich(g, [(X(.17), -R), (X(iw), .8)], .013)
            else:
                strich(g, [(X(0), -R), (X(0), .1)], .011); [g.drawPath(kreis(X(.0), -R + .2 + i * .17, .014), P(TINTE)) for i in range(4)]
            if art == 'mantel': [tinte(g, kreis(X(iw + .06), -R + .42 + i * .2, .019), P(z), .006) for i in range(3)]
        if art == 'weste' and vorn:
            g.drawPath(poly([(X(-.15), -R), (X(.15), -R), (X(.03), -R * .45), (X(-.03), -R * .45)]), P(f['innen'])); strich(g, [(X(0), -R * .45), (X(0), .1)], .012)
        if art == 'weste':
            for y in (-R * .5, -R * .22): g.drawPath(rechteck(x0 - .1, y, W + .2, .085), P('#eef2f7')); strich(g, [(x0 - .1, y), (x1 + .1, y)], .009); strich(g, [(x0 - .1, y + .085), (x1 + .1, y + .085)], .009)
        if art == 'streifen': [g.drawPath(rechteck(x0 - .1, -R + .16 + i * .15, W + .2, .07), P(z)) for i in range(7)]
        if art == 'karo':
            [g.drawPath(rechteck(x0 - .1, -R + .05 + i * .2, W + .2, .075), P(z, .5)) for i in range(6)]; [g.drawPath(rechteck(x0 + i * W / 5 + .03, -R - .1, .07, 1.6), P(z, .5)) for i in range(6)]
        if art == 'latz':
            g.drawPath(rechteck(x0 - .1, -R * .36, W + .2, 1), P(z)); q = rund([(X(-.2), -R * .72), (X(.2), -R * .72), (X(.24), -R * .34), (X(-.24), -R * .34)], .02); g.drawPath(q, P(z)); strich(g, [(x0 - .1, -R * .36), (X(-.24), -R * .36), (X(-.2), -R * .72), (X(.2), -R * .72), (X(.24), -R * .36), (x1 + .1, -R * .36)], .013, weich=False)
            [(strich(g, [(X(u * .19), -R * .70), (X(u * .23), -R - .05)], .06, z), tinte(g, kreis(X(u * .18), -R * .66, .024), P('#ffd24a'), .008)) for u in (-1, 1)] if vorn else [strich(g, [(X(u * .1), -R * .4), (X(u * .25), -R)], .06, z) for u in (-1, 1)]
        if art == 'suit' and vorn:                                          # eng anliegend: Brust, Rippenbogen, Bauchlinien
            d_ = dunkel(c, .42); mw = .10 + .10 * f['muskel']
            for u in (-1, 1): strich(g, [(X(u * .02), -R * .52), (X(u * (mw + .06)), -R * .47), (X(u * (mw + .17)), -R * .58)], .015, d_, .85); g.drawPath(kreis(X(u * (.06 + mw * .8)), -R * .66, .10 * k, .075), P(hell(c, .22), .45, blur=.03))
            strich(g, [(X(0), -R * .80), (X(0), -R * .10)], .012, d_, .7); [strich(g, [(X(-.11), y_), (X(0), y_ + .016), (X(.11), y_)], .011, d_, .55 * (1 - f['bauch'])) for y_ in (-R * .38, -R * .25)]
            [strich(g, [(X(u * .30), -R * .42), (X(u * .22), -R * .22), (X(u * .20), -.02)], .011, d_, .5) for u in (-1, 1)]
        if art == 'kleid': strich(g, [(x0, -.12), (0, -.10), (x1, -.12)], .05, z)
        if f['aufdruck'] and vorn and f['aufdruck'] is not fragezeichen: f['aufdruck'](g, X(0), -R * .5, k)
        for i, (u, y, ln) in enumerate(((-.8, -.2, .12), (.75, -.3, .1), (-.7, -.48, .08))):       # kleine Falten
            x = x0 + W * (u + 1) / 2; strich(g, [(x, y), (x + (.05 if u < 0 else -.05), y + .02), (x + (ln if u < 0 else -ln), y + .015)], .007, TINTE, .45)
    in_form(g, form, vorderteil)
    if art in ('hoodie', 'pulli', 'jacke'):                                  # Bund steht leicht ueber, wie im Vorbild
        b = kurve([(x0 + .005, -.085), (0, -.072), (x1 - .005, -.085)]); b.lineTo(x1 + .032, .012); b.quadTo((x0 + x1) / 2, .04, x0 - .032, .012); b.close(); tinte(g, b, P(dunkel(c, .1)), lw); n = 15
        in_form(g, b, lambda: ([strich(g, [(x0 + W * (i + .5) / n, -.05), (x0 + W * (i + .5) / n + (i - 7) * .002, .012)], .007, TINTE, .42) for i in range(n)], g.drawPath(rechteck(x1 - .1 if licht < 0 else x0 - .05, -.1, .15, .2), P(dunkel(c, .4), .5, blur=.03))))
    if 'schuerze' in f['schmuck'] and vorn:
        q = rund([(X(-.2), -R * .78), (X(.2), -R * .78), (X(.3), -R * .4), (X(.36), .3), (X(-.36), .3), (X(-.3), -R * .4)], .04); tinte(g, q, P('#f6efe2'), lw * .7); strich(g, [(X(-.29), -R * .38), (X(.29), -R * .38)], .02, '#c43a4a')
        tinte(g, rechteck(X(-.14), -R * .22, .28 * k, .2, .03), P('#ffffff'), .008)
    if 'krawatte' in f['schmuck'] and vorn: tinte(g, rund([(X(-.03), -R + .03), (X(.03), -R + .03), (X(.055), -R * .3), (X(0), -R * .2), (X(-.055), -R * .3)], .008), P(z), .01)
    if 'kette' in f['schmuck'] and vorn: strich(g, [(X(-.24), -R + .02), (X(0), -R * .5), (X(.24), -R + .02)], .045); strich(g, [(X(-.24), -R + .02), (X(0), -R * .5), (X(.24), -R + .02)], .028, '#ffc83a'); tinte(g, kreis(X(0), -R * .47, .06), P('#ffd24a'), .012)
    if 'rucksack' in f['schmuck'] and vorn: [strich(g, [(X(u * .24), -R), (X(u * .27), -R * .45)], .075, TINTE) or strich(g, [(X(u * .24), -R), (X(u * .27), -R * .45)], .05, '#3a3f55') for u in (-1, 1)]
    if 'medaille' in f['schmuck'] and vorn: strich(g, [(X(-.14), -R), (X(0), -R * .55), (X(.14), -R)], .035, '#d6322e'); tinte(g, kreis(X(0), -R * .5, .07), P('#ffd24a'), .012)


def _koerperband(g, f, yaw, y0, y1, c, lw):
    """Band um den Rumpf zwischen y0 und y1, folgt dem Umriss."""
    l, r_ = rumpf_form(f, yaw); an = lambda K_, y: next((lerp(a[0], b[0], (y - a[1]) / (b[1] - a[1] or 1)) for a, b in zip(K_, K_[1:]) if a[1] <= y <= b[1]), K_[-1][0]); q = kurve([(an(l, y0) - .012, y0), (0, y0 + .022), (an(r_, y0) + .012, y0)], False, .5); q.lineTo(an(r_, y1) + .012, y1); q.quadTo(0, y1 + .044, an(l, y1) - .012, y1); q.close(); tinte(g, q, P(c), lw * .8); in_form(g, q, lambda: strich(g, [(-1, y0 + .026), (0, y0 + .040), (1, y0 + .026)], .014, hell(c, .4), .7)); return q


def guertel(g, f, yaw, lw=LINIE):
    c, sch = (f['guertel'] + (None,))[:2] if isinstance(f['guertel'], tuple) else (f['guertel'], '#ffcf4a'); _koerperband(g, f, yaw, -.115, -.015, c, lw); s, co = math.sin(math.radians(yaw)), math.cos(math.radians(yaw)); x = (.30 * s * f['breite'] + .30 * f['bauch'] * s)
    if co < -.2 or not sch: return
    tinte(g, rechteck(x - .065 * max(.4, co), -.115, .13 * max(.4, co), .105, .02), P(sch), .016); g.drawPath(rechteck(x - .03 * max(.4, co), -.085, .06 * max(.4, co), .045, .008), P(dunkel(sch, .3)))


def _tuch(g, f, q, muster, innen, x0, x1, y0, y1, t):
    """Stoff des Umhangs in der Form q: Farbe, Falten, dunkler Rand oben."""
    c = muster; tinte(g, q, P(dunkel(c, .30) if innen else c), LINIE); W = x1 - x0; H_ = y1 - y0
    def m():
        for i, u in enumerate((.12, .30, .52, .70, .88)):
            pf = [(x0 + W * .5 + (u - .5) * W * lerp(.5, 1.0, j / 5) + .04 * math.sin(j * 1.1 + t * 2.6 + i) * j / 5, y0 + H_ * j / 5) for j in range(6)]; strich(g, pf, .055, dunkel(c, .5), .28 if not innen else .40); strich(g, [(a + .035, b_) for a, b_ in pf], .016, '#ffffff', .16)
        g.drawPath(rechteck(x0 - .5, y0 - .1, W + 1, .30), P('#1a0a50', .35, blur=.06))
    in_form(g, q, m)


def umhang(g, f, yaw, t, hinten, schwung=0.):
    """Cape: von vorn haengt es hinter dem Koerper, von hinten deckt es den Ruecken. f['umhang'] = Farbe oder (Farbe, Laenge .5-1.3)."""
    u_ = f['umhang']; muster, L = u_ if isinstance(u_, tuple) else (u_, 1.); s = math.sin(math.radians(yaw)); R = f['rumpf']; w = .33 * f['breite'] * (1 + .6 * f['muskel'] + .3 * f['bauch']) * (1 - .28 * abs(s)); y0, y1 = -R + .02, .84 * f['beine'] * L; weht = .05 * math.sin(t * 2.3) + .10 * schwung; dx = -.42 * s + weht; un = w * 1.95 * (1 - .22 * abs(s)) + .06 * math.sin(t * 1.7)
    if abs(s) > .42 and not hinten: dx -= .10 * s
    li, re_ = -w * 1.02 - .05 * abs(s), w * 1.02 + .05 * abs(s); zi = [(lerp(-un, un, i / 6) + dx, y1 + .035 * math.sin(i * 2.1 + t * 2.9) + (.03 if i % 2 else -.02)) for i in range(7)]
    q = skia.Path(); q.moveTo(li, y0); q.cubicTo(li - .10, y0 + .4, zi[0][0] + .02, y1 - .55, *zi[0]); [q.quadTo((a[0] + b[0]) / 2, max(a[1], b[1]) + .045, *b) for a, b in zip(zi, zi[1:])]; q.cubicTo(zi[-1][0] - .02, y1 - .55, re_ + .10, y0 + .4, re_, y0); q.quadTo(0, y0 - .10, li, y0); q.close(); _tuch(g, f, q, muster, not hinten, min(li, zi[0][0]), max(re_, zi[-1][0]), y0, y1, t)


def schulterstueck(g, S, u, f, yaw, lw=LINIE):
    """Schulterteile: 'platte' (Ruestung), 'gold' (Epauletten)."""
    art = f['schultern']; art, c = art if isinstance(art, tuple) else (art, '#f2bd3a' if art != 'platte' else '#aab1c6'); mus = f['muskel']; k = 1 + .45 * mus + .2 * f['bauch']; g.save(); g.translate(*S); g.scale(u * k, k)
    if art == 'platte': [tinte(g, kurve([(-.17 + .02 * i, .02 + .07 * i), (-.12, -.14 + .07 * i), (.06, -.17 + .07 * i), (.20, -.05 + .07 * i), (.20, .055 + .07 * i), (.02, .03 + .07 * i)], True, .5), P(mix(c, '#ffffff', .25 - .12 * i)), lw) for i in (2, 1, 0)]; strich(g, [(-.08, -.09), (.04, -.125), (.12, -.075)], .022, '#ffffff', .85)
    else: tinte(g, kreis(.03, -.035, .165, .075), P(c), lw); [strich(g, [(-.10 + .045 * i, .015), (-.105 + .05 * i, .10)], .024, TINTE) or strich(g, [(-.10 + .045 * i, .015), (-.105 + .05 * i, .095)], .012, c) for i in range(7)]
    g.restore()


def _stulpe(g, a, b, u0, wo, wu, c, rand, lw):
    """Schaft von Handschuh oder Stiefel auf der Strecke a -> b, beginnt bei u0; oben weiter als unten."""
    p = (lerp(a[0], b[0], u0), lerp(a[1], b[1], u0)); d = math.dist(p, b) or 1e-6; v = ((b[0] - p[0]) / d, (b[1] - p[1]) / d); n = (-v[1], v[0]); Q = lambda z, w: (p[0] + v[0] * z + n[0] * w, p[1] + v[1] * z + n[1] * w); q = rund([Q(0, -wo / 2), Q(-.03, 0), Q(0, wo / 2), Q(d + .01, wu / 2), Q(d + .01, -wu / 2)], .012); tinte(g, q, P(c), lw)
    in_form(g, q, lambda: (g.drawPath(poly([Q(0, wo * .36), Q(d, wu * .36)], False), P(dunkel(c, .34), .8, wo * .3, blur=.015)), g.drawPath(poly([Q(0, -wo * .22), Q(d, -wu * .22)], False), P(hell(c, .3), .75, wo * .14, blur=.012)), rand and g.drawPath(poly([Q(.0, -wo), Q(-.012, 0), Q(.0, wo)], False), P(rand, 1, .060)), rand and strich(g, [Q(.040, -wo), Q(.030, 0), Q(.040, wo)], .012)))


def _strichel(c, w):
    p = P(c, 1, w); p.setPathEffect(skia.DashPathEffect.Make([.03, .022], 0)); return p


def kapuze_hinten(g, f, yaw, lw=LINIE):
    """Teil der Kapuze, der hinter Kopf und Hals liegt."""
    c = dunkel(f['obenfarbe'], .1); s, co = math.sin(math.radians(yaw)), math.cos(math.radians(yaw)); R = f['rumpf']; B = f['breite'] * (1 + .3 * f['muskel'])
    if co < -.35: return
    if abs(s) > .8:
        d = 1 if s > 0 else -1; q = rund([(.12 * d, -R + .02), (-.30 * d, -R - .26), (-.50 * d, -R - .2), (-.53 * d, -R + .02), (-.22 * d, -R + .34), (.04 * d, -R + .2)], [.05, .1, .1, .1, .1, .05]); tinte(g, q, P(c), lw); return
    for u in (-1, 1):
        gr = 1 + .25 * -u * s; x = (u * .375 * (.75 + .25 * co) - .10 * s) * B; q = kurve([(x - u * .2, -R + .06), (x - u * .1, -R - .2 * gr), (x + u * .09, -R - .19 * gr), (x + u * .125, -R - .02), (x + u * .03, -R + .11)], True); tinte(g, q, P(c), lw)
        strich(g, [(x + u * .02, -R - .13 * gr), (x + u * .055, -R - .03), (x + u * .01, -R + .05)], .009, TINTE, .5)


def kapuze_vorn(g, f, yaw, t, schwung=0, lw=LINIE):
    c, z = f['obenfarbe'], f['zweit']; s, co = math.sin(math.radians(yaw)), math.cos(math.radians(yaw)); R = f['rumpf']; mx = .30 * s * f['breite']; k = max(.3, abs(co)); X = lambda u: mx + u * k
    if co < -.1: return
    d = dunkel(c, .2)
    a = kurve([(X(-.27), -R + .02), (X(-.2), -R + .12), (X(.07), -R + .235), (X(.10), -R + .17), (X(-.02), -R + .02)], True); b = kurve([(X(.27), -R + .02), (X(.2), -R + .12), (X(-.06), -R + .25), (X(-.11), -R + .18), (X(.02), -R + .02)], True)
    tinte(g, a, P(d), lw * .8); tinte(g, b, P(dunkel(c, .1)), lw * .8)
    for u in (-1, 1):
        x = X(u * (.135 if f['aufdruck'] is not fragezeichen else .205)); y = -R + (.15 if f['aufdruck'] is not fragezeichen else .10); f.get('oesen') and (tinte(g, kreis(x, y - .012, .036), P(f['oesen']), .012), g.drawPath(kreis(x, y - .012, .014), P(TINTE))); w = clamp(schwung * .5, -.14, .14) + .012 * math.sin(t * 2.3 + u)
        pts = [(x, y), (x + u * .03 + w * .2, y + .09), (x - u * .012 + w * .5, y + .18), (x + u * .018 + w * .8, y + .27), (x + w, y + .33)]
        strich(g, pts, .058); strich(g, pts, .034, z); strich(g, [(px - .006, py) for px, py in pts], .009, hell(z, .5), .7)
        g.save(); g.translate(*pts[-1]); g.rotate(-w * 60); tinte(g, rechteck(-.028, -.01, .056, .115, .022), P(hell(z, .35)), .012); g.restore()


def kapuze_ruecken(g, f, yaw, lw=LINIE):
    c = f['obenfarbe']; s, co = math.sin(math.radians(yaw)), math.cos(math.radians(yaw)); R = f['rumpf']
    if co > -.35: return
    x = -.18 * s; q = kurve([(x - .33, -R - .155), (x - .375, -R - .06), (x - .31, -R + .15), (x - .16, -R + .33), (x, -R + .385), (x + .16, -R + .33), (x + .31, -R + .15), (x + .375, -R - .06), (x + .33, -R - .155), (x + .19, -R - .11), (x, -R - .09), (x - .19, -R - .11)], True)
    tinte(g, q, P(c), lw)
    in_form(g, q, lambda: (g.drawPath(kurve([(x - .40, -R + .06), (x - .2, -R + .34), (x, -R + .41), (x + .2, -R + .34), (x + .40, -R + .06)]), P(dunkel(c, .3), .55, .09, blur=.03)), strich(g, [(x - .32, -R - .045), (x, -R + .035), (x + .32, -R - .035)], .010, TINTE, .55), strich(g, [(x + .005, -R + .04), (x, -R + .36)], .009, TINTE, .55)))


# ---------------------------------------------------------------- Kopf
class Kugel:
    """Merkmale sitzen auf einer Kugel r=.5: (u,v) von vorn -> Bild bei Drehung yaw, Neigung nick."""
    def __init__(s, yaw, nick, r=.5): s.y, s.n, s.r = math.radians(yaw), math.radians(nick), r
    def p(s, u, v):
        r = s.r; lat = math.asin(clamp(v / r, -.999, .999)); lon = math.asin(clamp(u / r / max(.05, math.cos(lat)), -.999, .999)) + s.y; return s.lonlat(lon, lat)
    def lonlat(s, lon, lat):
        x, y, z = math.sin(lon) * math.cos(lat), math.sin(lat), math.cos(lon) * math.cos(lat); cn, sn = math.cos(s.n), math.sin(s.n); y, z = y * cn + z * sn, z * cn - y * sn; return x * s.r, y * s.r, z


def kopf_form(f, r=.5, yaw=0):
    a = f['kopfform']
    if a == 'ball': return kreis(0, 0, r)
    if a == 'breit': return kurve([(0, -.5), (.34, -.38), (.50, -.05), (.565, .19), (.42, .42), (0, .51), (-.42, .42), (-.565, .19), (-.50, -.05), (-.34, -.38)], True, .62)
    if a == 'birne':                                                        # Schaedel bleibt rund, ab dem Jochbein fallen die Wangen nach innen: halbe Breite .44 / .34 / .23 / .14 B auf .14 / .25 / .36 / .45 B unter der Mitte, Hoehe 1.03 B (gemessen an 02 10:13)
        h = f.get('hunger') or 1.; sh = math.sin(math.radians(yaw)); Z = [(0, -0.5), (0.19, -0.4625), (0.354, -0.354), (0.4625, -0.19), (0.5, -0.02), (0.487, 0.055), (0.437, 0.142), (0.34, 0.247), (0.226, 0.355), (0.142, 0.447), (0.068, 0.512), (0, 0.532), (-0.068, 0.512), (-0.142, 0.447), (-0.226, 0.355), (-0.34, 0.247), (-0.437, 0.142), (-0.487, 0.055), (-0.5, -0.02), (-0.4625, -0.19), (-0.354, -0.354), (-0.19, -0.4625)]; pts = []
        for x, y in Z:
            l = math.hypot(x, y); t_ = clamp(y / .5) ** 1.1; fern = x * sh > 0; z = (x + .085 * sh * t_ + (.045 * abs(sh) * t_ * (1 if x > 0 else -1) if fern else 0), y)
            pts.append((lerp(x / l * .5, z[0], h), lerp(y / l * .5, z[1], h)))
        return kurve(pts, True, .5)
    if a == 'kantig': return kurve([(0, -.5), (.35, -.36), (.49, 0), (.46, .28), (.25, .5), (0, .53), (-.25, .5), (-.46, .28), (-.49, 0), (-.35, -.36)], True, .5)


# Gesichtsfenster je Frisur: Haaransatz als (u, v)-Punkte von links nach rechts, danach Seiten; dicke = Haar ueber dem Schaedel
FRISUR = {
    'gel': dict(an=[(-.47, -.02), (-.455, -.15), (-.40, -.22), (-.27, -.285), (-.05, -.315), (.17, -.30), (.32, -.255), (.41, -.21), (.455, -.15), (.47, -.02)], hinten=.10, d=.045),
    'kurz': dict(an=[(-.46, .0), (-.40, -.13), (-.25, -.24), (-.05, -.27), (.15, -.24), (.33, -.2), (.42, -.1), (.46, .0)], hinten=.16, d=.035),
    'pony': dict(an=[(-.46, .02), (-.40, -.10), (-.27, -.17), (-.2, -.13), (-.09, -.2), (0, -.14), (.1, -.2), (.2, -.13), (.3, -.18), (.42, -.08), (.46, .02)], hinten=.2, d=.045),
    'scheitel': dict(an=[(-.47, .06), (-.38, -.08), (-.2, -.2), (-.02, -.33), (.18, -.2), (.37, -.08), (.47, .06)], hinten=.2, d=.04),
    'seite': dict(an=[(-.47, .05), (-.42, -.1), (-.22, -.3), (.05, -.2), (.28, -.1), (.42, -.04), (.47, .06)], hinten=.2, d=.05),
    'bob': dict(an=[(-.36, .46), (-.395, .15), (-.35, -.08), (-.2, -.2), (-.03, -.33), (.18, -.2), (.35, -.08), (.395, .15), (.36, .46)], hinten=.6, d=.055, seite=.40),
    'lang': dict(an=[(-.36, .46), (-.395, .15), (-.35, -.08), (-.2, -.2), (-.03, -.33), (.18, -.2), (.35, -.08), (.395, .15), (.36, .46)], hinten=.6, d=.055, seite=.95),
    'glatze': dict(an=[(-.5, -.1), (-.43, -.12), (-.42, .12), (.42, .12), (.43, -.12), (.5, -.1)], hinten=.18, d=.03, ring=True),
}
FRISUR['wuschel'] = dict(an=[(-.47, .10), (-.43, -.06), (-.30, -.25), (-.1, -.30), (.1, -.30), (.30, -.25), (.43, -.06), (.47, .10)], hinten=-.10, d=.05)
FRISUR.update({'stachel': dict(FRISUR['kurz'], d=.03), 'buerste': dict(FRISUR['kurz'], d=.03), 'afro': dict(FRISUR['kurz'], d=.06), 'locken': dict(FRISUR['pony'], d=.05), 'dutt': dict(FRISUR['scheitel']), 'zopf': dict(FRISUR['seite']), 'zoepfe': dict(FRISUR['pony']), 'iro': dict(FRISUR['kurz'], d=.012)})


# Wuschelkopf: spitze Straehnen auf der Kopfkugel. (Laenge Grad ab Gesicht, Breite rad Wurzel) -> (Spitze), Dicke, Radius der Spitze, Bogen
WUSCHEL = [(-64, -.62, -50, -.04, .21, 1.12, .06), (-40, -.72, -33, -.26, .20, 1.10, .05), (-20, -.78, -6, .02, .21, 1.10, .08), (4, -.78, 17, -.20, .19, 1.10, .06), (24, -.74, 38, -.24, .19, 1.10, .05), (46, -.70, 60, .02, .21, 1.14, .07),
           (-78, -.50, -70, .30, .22, 1.16, -.06), (72, -.50, 74, .32, .22, 1.16, .06), (-92, -.46, -93, .50, .26, 1.16, -.07), (92, -.46, 91, .50, .26, 1.16, .07),
           (-100, -.52, -101, -.20, .23, 1.52, -.09), (98, -.52, 99, -.24, .23, 1.50, .09), (-106, -.16, -104, .16, .24, 1.50, -.10), (104, -.16, 103, .12, .24, 1.52, .10), (-112, .06, -112, .56, .26, 1.40, -.08), (112, .06, 112, .54, .26, 1.38, .08),
           (-128, -.40, -134, .50, .30, 1.20, -.05), (128, -.40, 134, .52, .30, 1.20, .05), (-150, -.30, -154, .66, .30, 1.18, -.05), (150, -.30, 152, .62, .30, 1.18, .05), (-168, -.20, -166, .78, .30, 1.14, .04), (168, -.20, 172, .74, .30, 1.14, -.04), (180, -.45, 184, .60, .32, 1.16, .05)]


ZAUSIG = ('wuschel', 'sturm')
# Sturmfrisur des Helden: volles, vom Wind gelegtes Haar, dicke gebogene Locken stehen seitlich und oben ab
FRISUR['sturm'] = dict(an=[(-.475, .16), (-.45, .0), (-.36, -.16), (-.18, -.20), (.02, -.24), (.17, -.32), (.33, -.24), (.44, -.04), (.475, .14)], hinten=-.02, d=.10)
STURM = [(-66, -.70, -60, .14, .36, 1.18, .12), (-34, -.92, -44, -.06, .36, 1.18, .12), (-8, -1.0, -20, -.12, .34, 1.18, .12), (14, -1.05, 4, -.30, .30, 1.18, .10), (34, -.98, 60, -.04, .36, 1.22, -.14),
         (-84, -.70, -90, .26, .38, 1.34, .12), (78, -.66, 88, .28, .38, 1.32, -.12),
         (-10, -1.25, -84, -.80, .46, 1.74, -.24), (20, -1.35, -40, -1.16, .42, 1.62, -.20), (40, -1.2, 84, -1.04, .42, 1.74, .22), (60, -1.0, 92, -.58, .40, 1.86, .20),
         (-98, -.60, -100, -.26, .42, 1.86, -.20), (96, -.40, 98, -.10, .40, 1.80, .18), (-102, -.10, -102, .22, .38, 1.68, -.16), (102, .0, 102, .40, .36, 1.54, .14), (-110, .16, -108, .60, .34, 1.40, -.10), (110, .16, 110, .64, .34, 1.32, .10),
         (-128, -.62, -138, -.24, .42, 1.58, -.14), (128, -.62, 138, -.20, .42, 1.58, .14), (-134, -.10, -140, .42, .42, 1.42, -.10), (134, -.10, 140, .46, .42, 1.42, .10), (-152, .0, -156, .78, .40, 1.26, -.05), (152, .0, 156, .74, .40, 1.26, .05), (176, -.70, 172, -.16, .46, 1.40, .10), (180, -.10, 182, .80, .42, 1.24, .05)]


def _straehnen(K, t, vorne, st='wuschel'):
    o = []
    for i, (l0, b0, l1, b1, w, rr, bg) in enumerate(STURM if st == 'sturm' else WUSCHEL):
        x, y, z = K.lonlat(K.y + math.radians(l0), b0); vz = clamp(z * 1.15); X, Y, Z = K.lonlat(K.y + math.radians(l1), b1 + (.34 * vz if rr > 1.3 else 0)); rr = lerp(rr, min(rr, 1.12), vz ** 1.4); bg *= 1 - .8 * vz * (rr > 1.3)
        if (z > .02) != vorne: continue
        k = 1.06 if st != 'sturm' else 1.10; x, y = x * k, y * k; X, Y = X * rr + .008 * math.sin(t * 1.9 + i * 1.7), Y * rr + .005 * math.sin(t * 1.5 + i); dx, dy = X - x, Y - y; l = math.hypot(dx, dy) or 1e-6; nx, ny = -dy / l, dx / l; b = bg * (1 if vorne else 1.2); mx, my = x + dx * .55 + nx * b, y + dy * .55 + ny * b
        q = skia.Path(); q.moveTo(x - nx * w * .5, y - ny * w * .5); q.quadTo(mx - nx * w * .46, my - ny * w * .46, X, Y); q.quadTo(mx + nx * w * .34, my + ny * w * .34, x + nx * w * .5, y + ny * w * .5); q.quadTo(x - dx / l * w * .5, y - dy / l * w * .5, x - nx * w * .5, y - ny * w * .5); q.close()
        o.append((z, q, (x, y), (mx, my), (X, Y), (nx, ny), w))
    return sorted(o, key=lambda e: e[0])


def haar_hinten(g, f, K, yaw, t, lw=LINIE):
    st, c = f['haar'], f['haarfarbe']
    if not st: return
    co, s = math.cos(K.y), math.sin(K.y); F = FRISUR[st]
    if 'seite' in F:
        L = F['seite']; w = .53; zz = [(-w + .02 * math.sin(i), 0) for i in range(2)]; sch = .03 * math.sin(t * 1.7)
        q = kurve([(-w, -.1), (-w - .03, L * .5), (-w + .05 + sch, L), (-.2 + sch, L + .04), (.2 + sch, L + .04), (w - .05 + sch, L), (w + .03, L * .5), (w, -.1)], True, .4) if L > .6 else rund([(-w, -.1), (w, -.1), (w + .035, .28), (w - .03, L + .03), (-w + .03, L + .03), (-w - .035, .28)], [.1, .1, .12, .08, .08, .12])
        tinte(g, q, P(dunkel(c, .28)), lw)
    if st in ZAUSIG:
        S = _straehnen(K, t, False, st); q = plus(kreis(-.05 * s, -.04, .535, .50) if st == 'wuschel' else kreis(-.05 * s, -.08, .60, .56), *[e[1] for e in S]) if S else kreis(0, -.04, .535, .5); tinte(g, q, P(dunkel(c, .26)), lw)
        in_form(g, q, lambda: [strich(g, [e[2], e[3], e[4]], .010, TINTE, .5) for e in S])
    if st == 'dutt':
        x, y, z = K.lonlat(K.y, -1.15); q = kreis(x * .5 - .08 * s, -.60, .15, .13); tinte(g, q, P(c), lw); in_form(g, q, lambda: [strich(g, [(x * .5 - .08 * s - .14 + i * .07, -.66 + abs(i - 2) * .02), (x * .5 - .08 * s, -.52), (x * .5 - .08 * s + .1, -.5)], .009, TINTE, .5) for i in range(4)])
    if st in ('zopf',):
        x = -.40 * s - (.0 if abs(s) > .2 else -.0); y = -.42; w = .06 * math.sin(t * 2.1); d = -1 if s > 0 else 1
        if abs(s) < .25 and co > 0: q = kurve([(.05, -.5), (.13, -.74), (.33, -.72 + w), (.46, -.46 + w), (.36, -.5), (.22, -.48)], True)
        else: q = kurve([(x, y - .1), (x + d * .22, y - .2), (x + d * .43, y + .05 + w), (x + d * .36, y + .5 + w), (x + d * .25, y + .3), (x + d * .1, y + .12)], True)
        tinte(g, q, P(c), lw)
    if st == 'zoepfe':
        for u in (-1, 1):
            x, y, z = K.p(u * .47, -.18); w = .04 * math.sin(t * 2.3 + u); x = x * 1.02 if co > 0 else -x; q = kurve([(x, y - .06), (x + u * .15, y - .17), (x + u * .30, y + .0 + w), (x + u * .27, y + .32 + w), (x + u * .17, y + .42 + w), (x + u * .1, y + .2), (x, y + .07)], True); tinte(g, q, P(c), lw)
            in_form(g, q, lambda: [strich(g, [(x + u * .02, y), (x + u * (.13 + .05 * i), y + .02), (x + u * (.14 + .04 * i), y + .4)], .008, TINTE, .45) for i in range(3)])
            tinte(g, kreis(x + u * .02, y, .045), P(f['zweit']), .012)
    if st == 'afro':
        q = _wolke(0, -.17, .60, .52, 13); tinte(g, q, P(c), lw)
        in_form(g, q, lambda: _locken(g, c, 0, -.17, .60, .52))


def _wolke(cx, cy, rx, ry, n, tief=.13):
    p = skia.Path()
    for i in range(n): a = 2 * math.pi * i / n; o = kreis(cx + math.cos(a) * rx * .84, cy + math.sin(a) * ry * .84, tief * 1.12 + .03 * math.sin(i * 2.4)); p = plus(p, o) if i else o
    return plus(p, kreis(cx, cy, rx * .86, ry * .86))


def _locken(g, c, cx, cy, rx, ry, a=.6):
    g.drawPath(kreis(cx + rx * .3, cy + ry * .5, rx * .9, ry * .7), P(dunkel(c, .35), .5, blur=.08))
    for j, (rr, n) in enumerate(((.95, 13), (.66, 10), (.36, 6))):
        for i in range(n):
            w = 2 * math.pi * (i + .5 * j) / n; x, y = cx + math.cos(w) * rx * rr, cy + math.sin(w) * ry * rr; r = .085
            strich(g, [(x + r * math.cos(q), y + r * math.sin(q)) for q in (w + 2.2, w + 3.2, w + 4.2, w + 5.1)], .012, TINTE, a); strich(g, [(x + r * .55 * math.cos(q), y + r * .55 * math.sin(q)) for q in (-2.6, -1.9, -1.2)], .016, hell(c, .28), .75)


def haar_vorn(g, f, K, yaw, t, form, lw=LINIE):
    st, c = f['haar'], f['haarfarbe']
    if not st: return
    F = FRISUR[st]; d = F['d']; r = .5 + d; pts = []
    for u, v in F['an']:
        x, y, z = K.p(u, v)
        if z < 0: l = math.hypot(x, y) or 1e-6; x, y = x / l * .62, y / l * .62
        pts.append((x, y))
    an = F['an']; vis = K.lonlat(K.y, 0)[2]
    kappe = plus(kreis(0, 0, r), form) if d < .04 and f['kopfform'] == 'ball' else kreis(0, -.012 if st != 'sturm' else -.05, r, r * 1.0)
    # Gesicht = Flaeche unter dem Haaransatz, auf der sichtbaren Seite
    pl, pr = pts[0], pts[-1]; co = math.cos(K.y)
    if co < -.25: hi = .30 if st in ZAUSIG else F['hinten']; haar = schnitt(kappe, poly([(-1, -1), (1, -1), (1, hi), (.3, hi + .06), (0, hi + .03), (-.3, hi + .06), (-1, hi)]))
    else:
        ges = kurve(pts, False, .35); ges.lineTo(pr[0] * 1.02, 1); ges.lineTo(pl[0] * 1.02, 1); ges.close(); haar = minus(kappe, ges)
        if 'seite' not in F: haar = schnitt(haar, poly([(-1, -1), (1, -1), (1, F['hinten'] + .02), (-1, F['hinten'] + .02)]))
    if F.get('ring'):
        haar = skia.Path()
        for u in (-1, 1):
            x, y, z = K.p(u * .485, .02)
            if z > -.75: q = _wolke(x * 1.0, y, .075 + .05 * abs(math.sin(K.y)), .15, 7, .035); haar = plus(haar, q)
        if co < 0: haar = schnitt(kreis(0, 0, .53), poly([(-1, -.12), (1, -.12), (1, .2), (-1, .2)]))
    if st == 'stachel':
        for i in range(9):
            w = -math.pi * (.10 + .8 * i / 8); a, b = w - .17, w + .17; l = .66 + .05 * math.sin(i * 2.7) + .02 * math.sin(t * 3 + i); lean = .06 * math.cos(w); haar = plus(haar, poly([(math.cos(a) * .47, math.sin(a) * .47), (math.cos(w) * l + lean, math.sin(w) * l), (math.cos(b) * .47, math.sin(b) * .47)]))
    if st == 'buerste': haar = plus(haar, rund([(-.43, -.2), (-.45, -.66), (-.3, -.70), (0, -.72), (.3, -.70), (.45, -.66), (.43, -.2)], [.02, .05, .04, .04, .04, .05, .02]) if co > -.25 else rund([(-.45, -.1), (-.45, -.66), (.45, -.66), (.45, -.1)], .05)); haar = minus(haar, ges) if co > -.25 else haar
    if st in ZAUSIG: SV = _straehnen(K, t, True, st); haar = plus(haar, *[e[1] for e in SV])
    if st == 'iro': haar = plus(skia.Path(), kurve([(-.09, -.2), (-.12, -.5), (-.05, -.8), (.06, -.8), (.13, -.5), (.09, -.2)], True)) if abs(math.sin(K.y)) < .5 else kurve([(-.5, -.1), (-.62, -.42), (-.3, -.76), (.12, -.78), (.4, -.5), (.3, -.36), (-.1, -.47), (-.42, -.2)], True)
    if st == 'locken':
        si = math.sin(K.y); lo = [i for i in range(8) if not (si > .55 and i == 0 or si < -.55 and i == 7)]      # im Profil keine Locke vor dem Gesicht
        for i in lo: w = -math.pi * (.02 + .96 * i / 7); haar = plus(haar, kreis(math.cos(w) * .5, math.sin(w) * .5, .13))
        if co > -.25: haar = minus(haar, ges)
    tinte(g, haar, P(c), lw)

    def drin():
        li = -f.get('_licht', -1)
        g.drawPath(kreis(li * .22, .05, .62, .66), P(dunkel(c, .32), .0)); g.drawPath(kurve([(li * .3, -.6), (li * .54, -.2), (li * .5, .5)]), P(dunkel(c, .4), .7, .2, blur=.04))
        strich(g, [(-li * .36, -.24), (-li * .22, -.40), (-li * .02, -.465)], .06, hell(c, .26), .55)
        if st in ('afro', 'locken'): _locken(g, c, 0, -.12, .56, .5, .5); return
        if st in ZAUSIG:
            for i, (z, q, a, b, e, n, w) in enumerate(SV):                  # jede Straehne einzeln: Kante, dunkle Seite, Glanz
                g.drawPath(q, P(mix(c, dunkel(c, .35), .16 * (i % 3)))); g.save(); g.clipPath(q, skia.ClipOp.kIntersect, True); g.drawPath(kurve([(a[0] + n[0] * w * .5, a[1] + n[1] * w * .5), (b[0] + n[0] * w * .34, b[1] + n[1] * w * .34), e]), P(dunkel(c, .42), .6, .055)); g.restore(); g.drawPath(q, P(TINTE, .62, .013))
                if st == 'sturm': g.save(); g.clipPath(q, skia.ClipOp.kIntersect, True); g.drawPath(kurve([(lerp(a[0], b[0], .2) - n[0] * w * .34, lerp(a[1], b[1], .2) - n[1] * w * .34), (b[0] - n[0] * w * .30, b[1] - n[1] * w * .30), e]), P('#57525c', .85, .060)); g.restore(); continue
                strich(g, [(lerp(a[0], b[0], .45) - n[0] * w * .24, lerp(a[1], b[1], .45) - n[1] * w * .24), (b[0] - n[0] * w * .20, b[1] - n[1] * w * .20), (lerp(b[0], e[0], .5) - n[0] * w * .08, lerp(b[1], e[1], .5) - n[1] * w * .08)], .020, hell(c, .30), .75)
            return
        sch = K.lonlat(K.y, -1.42)
        for i in range(11):                                                 # Straehnen laufen vom Wirbel zum Ansatz
            lon = K.y + math.radians(-150 + i * 30 + 7 * math.sin(i * 3.1)); q = []
            for lat in (-1.35, -1.0, -.6, -.2, .15): x, y, z = K.lonlat(lon + .12 * lat, lat); q.append((x * 1.05, y * 1.05, z))
            if q[2][2] > -.15: strich(g, [(a, b) for a, b, _ in q], .008, TINTE, .42)
    in_form(g, haar, drin)
    if 'seite' in F:                                                      # Straehnen vor den Wangen
        for u in (-1, 1):
            x, y, z = K.p(u * .41, .05)
            if z > .05 and co > 0: strich(g, [(x, y), (x + u * .02, y + .2), (x - u * .01, y + .36)], .009, TINTE, .5)


def auge(g, x, y, sx, m, f, seite, lw=LINIE):
    """Ein Auge um (x,y). sx = Verkuerzung durch Drehung. seite -1 links, +1 rechts."""
    A = f['auge'] * m['auge']; lid = clamp(m['lid'] + .0); I = '#23085c'; g.save(); g.translate(x, y); g.scale(max(.3, sx), 1)
    if m['froh'] > .5: strich(g, [(-.10, .035), (-.06, -.045), (0, -.075), (.06, -.045), (.10, .035)], .042, I)
    elif m['zu'] > .5 or lid > .93: strich(g, [(-.115, -.012), (-.06, .032), (0, .044), (.06, .032), (.115, -.012)], .040, I)
    elif m['herz'] > .5: g.save(); g.scale(1.2, 1.2); q = skia.Path(); q.moveTo(0, .10); q.cubicTo(-.17, -.02, -.09, -.14, 0, -.05); q.cubicTo(.09, -.14, .17, -.02, 0, .10); tinte(g, q, P('#ff2f57'), .012); g.drawPath(kreis(-.04, -.045, .018), P('#fff', .9)); g.restore()
    elif m['spirale'] > .5: tinte(g, kreis(0, 0, .11), P('#ffffff'), .016); strich(g, [(.012 * i * math.cos(i * .75) * .8, .012 * i * math.sin(i * .75) * .8) for i in range(12)], .014, I)
    else:
        w, h = lerp(.0875, .105, clamp(lid * 2)) * A, .135 * A; top = -h + 2 * h * lid; o = kreis(0, 0, w, h) if lid < .02 else kreis(0, lerp(0, -.012, clamp(lid * 2)), w, h * lerp(1, .92, clamp(lid * 2))); dy = -top * .55 * clamp(lid * 2)
        g.translate(0, dy); bar = (.115 + .035 * clamp(lid * 2.2)) * A; sl = math.tan(math.radians(m['slant'])) * (1 if seite < 0 else -1)
        gr = f.get('augenart') == 'gross'
        if gr: w, h = .128 * A, .145 * A; top = -h + 2 * h * lid; o = kreis(0, 0, w, h); bar = .150 * A
        g.save()
        if lid > .02: g.clipPath(poly([(-.3, top - .3 * sl), (.3, top + .3 * sl), (.3, .5), (-.3, .5)]), skia.ClipOp.kIntersect, True)
        g.drawPath(o, P(I)); g.drawPath(o, P('#8a5bd0', .0))
        if gr and m['stern'] <= .5:                                         # grosses weisses Auge, schwarze ovale Pupille (Avatar)
            g.drawPath(o, P('#ffffff')); pw, ph = .056 * A, .082 * A; px, py = m['blick'] * .058, clamp(m['blicky'] * .055 + (top + ph * .9 if lid > .25 else 0), -h, h * .45)
            g.save(); g.clipPath(o, skia.ClipOp.kIntersect, True); g.drawPath(kreis(0, -h * .95, w * 1.1, h * .42), P('#cbbfdc', .8, blur=.012)); g.drawPath(kreis(px, py, pw, ph), P('#0c0912')); g.drawPath(kreis(px - .012 * A, py - ph * .42, .020 * A, .024 * A), P('#ffffff')); g.restore(); g.drawPath(o, P(I, 1, .020))
        elif m['stern'] > .5: tinte(g, kreis(0, 0, .115, .125), P('#ffb52e'), .014); g.drawPath(_stern(0, .005, .075), P(I)); g.drawPath(kreis(-.045, -.055, .02), P('#fff'))
        else:
            bx, by = m['blick'] * .022, m['blicky'] * .03
            g.save(); g.clipPath(o, skia.ClipOp.kIntersect, True); g.drawPath(kreis(bx, h * .72, w * .8, h * .42), P(f.get('iris') or '#6b3fc0', .5 if f.get('iris') in (None, '#6b3fc0') else .85, blur=.02))
            if lid < .3: g.drawPath(kreis(-.030 * A + bx, -.055 * A + by, .030 * A, .036 * A), P('#ffffff')); g.drawPath(kreis(.024 * A + bx, .045 * A + by, .014 * A), P('#ffffff', .95))
            else: g.drawPath(kreis(.012 + bx, top + (h - top) * .45 + by, .021 * A, .024 * A), P('#b9a3e6', .95))
            g.restore()
        g.restore()
        if lid > .06: g.drawPath(poly([(-bar, top - bar * sl), (bar, top + bar * sl)], False), P(I, 1, .046))
        if f['wimpern'] and lid < .9:
            yy = top if lid > .06 else -h * .72
            for i in range(3): q = seite * (bar * (.72 + .17 * i) if lid > .06 else w * (.75 + .14 * i)); strich(g, [(q, yy + i * .02), (q + seite * .045, yy - .032 + i * .024)], .019, I)
        if f['muede'] > .05:                                                # zwei Boegen unter dem Auge (02 10:13): oben breit und kraeftig, darunter ein kurzer
            mu = f['muede']; rc = mix(f['haut'], '#4a2390', .58 if f['haut'] == '#ffffff' else .46); yb = (h * .98 if lid < .3 else h * .92)
            g.drawPath(kurve([(-.122, yb - .042), (-.066, yb + .008), (0, yb + .024), (.066, yb + .008), (.122, yb - .042)]), P(rc, .95 * mu, .026)); g.drawPath(kurve([(-.062, yb + .042), (0, yb + .068), (.062, yb + .042)]), P(rc, .72 * mu, .015))
        if f['rot'] > .05: strich(g, [(-.085, h * .55), (0, h * .92), (.085, h * .55)], .016, '#d9486e', .8 * f['rot'])
    g.restore()


def _stern(x, y, r, n=5, i=.45): return poly([(x + r * (1 if k % 2 == 0 else i) * math.sin(math.pi * k / n), y - r * (1 if k % 2 == 0 else i) * math.cos(math.pi * k / n)) for k in range(2 * n)])


def mund(g, x, y, sx, m):
    I = '#23085c'; g.save(); g.translate(x, y); g.scale(max(.35, sx), 1); w, k, o = m['mw'], m['mk'], m['mo']
    if m['mf'] > .5 and o > .05: q = kreis(0, 0, w * .55 + .012, .02 + .075 * o); g.drawPath(q, P(I)); in_form(g, q, lambda: g.drawPath(kreis(0, .075 * o, w * .5, .035 * o), P('#e2567c')))
    elif o < .07: strich(g, [(-w / 2, -k * .035), (-w * .27, k * .012), (0, k * .028), (w * .27, k * .012), (w / 2, -k * .035)] if abs(k) > .08 else [(-w / 2, 0), (0, k * .02), (w / 2, 0)], .04, I)
    else:
        h = .05 + .12 * o; s = 1 if k >= 0 else -1; q = skia.Path(); q.moveTo(-w / 2, -.02 * s); q.quadTo(0, .015 * s, w / 2, -.02 * s)
        if s > 0: q.cubicTo(w * .55, h * .55, w * .22, h, 0, h); q.cubicTo(-w * .22, h, -w * .55, h * .55, -w / 2, -.02)
        else: q = skia.Path(); q.moveTo(-w / 2, h * .55); q.cubicTo(-w * .45, -h * .55, w * .45, -h * .55, w / 2, h * .55); q.quadTo(0, h * .38, -w / 2, h * .55)
        q.close(); g.drawPath(q, P(I, 1, .03)); g.drawPath(q, P(I))
        def drin():
            if m['zunge']: g.drawPath(kreis(0, h * (1.02 if s > 0 else .62), w * .33, h * .42), P('#e2567c'))
            if m.get('gebiss', 0) > .5: g.drawPath(rechteck(-w, -.2, 2 * w, .2 + h * .97), P('#ffffff')); strich(g, [(-w * .5, h * .34), (0, h * .47), (w * .5, h * .34)], .010, I, .55); return
            if m['zahn']: g.drawPath(rechteck(-w * .42, -.03 if s > 0 else -h * .5, w * .84, .035, .012), P('#ffffff'))
        in_form(g, q, drin)
    g.restore()


def braue(g, K, f, m, u, sx):
    h, w, kn = (m['bl'], m['wl'], m['kl']) if u < 0 else (m['br'], m['wr'], m['kr']); bx, by, bz = K.p(u * .185, -.112 - .04 * (m['lid'] < .2 and m['froh'] < .5)); by -= h; g.save(); g.translate(bx, by); g.scale(max(.35, sx), 1); g.rotate(w * (-1 if u > 0 else 1) * -1); b = .1425
    bf = f['brauenfarbe'] or '#23085c'; bw = .05 * f['braue']; pts = [(-b, .028), (-b * .35 * u if kn < .3 else (.03 if u > 0 else -.03), -.012 - .05 * kn), (b, .012 + .02 * kn)] if u > 0 else [(-b, .012 + .02 * kn), (-.03 if kn > .3 else 0, -.012 - .05 * kn), (b, .028)]
    pts = pts if abs(kn) > .02 else [(-b, .012), (0, -.012), (b, .012)]
    if f['braue'] > 1.5: [strich(g, [(-b + i * b / 6, .02), (-b + i * b / 6 + .02, -.035)], .03, bf) for i in range(13)]
    g.drawPath(rund(pts, .06, False) if abs(kn) > .3 else kurve(pts), P(bf, 1, bw)); g.restore()


def _hohl(g, f, K, yaw):
    """Eingefallene Wangen wie 02 10:13 / 10:41: scharfe Kante unter dem Jochbein, darunter ein lila Verlauf, der zum Kinn ausblendet; helle Linie auf dem Knochen."""
    h = f['hunger']; sh = math.sin(math.radians(yaw)); weiss = f['haut'] == '#ffffff'; tief = mix(f['haut'], '#4f2494', .66 if weiss else .60); kante = mix(f['haut'], '#3a1a7c', .74)
    for u in (-1, 1):
        w = u * sh                                                          # < 0: diese Wange zeigt zur Kamera und liegt weit offen, > 0: sie verschwindet hinter der Rundung
        if w > .62: continue
        inn = lerp(.255, .06, clamp(-w * 1.25)) if w < 0 else lerp(.255, .46, clamp(w * 1.6)); a = h * clamp(1.25 - 2 * w)
        L = [(u * .53, .030), (u * lerp(.53, inn, .30), .060), (u * lerp(.53, inn, .62), .125), (u * lerp(.53, inn, .87), .220), (u * inn, .345)]
        q = kurve(L, False, .5); fl = skia.Path(q); fl.lineTo(u * inn, .62); fl.lineTo(u * .64, .62); fl.lineTo(u * .64, .02); fl.close(); m_ = L[2]; n = (.33, .94)
        g.save(); g.clipPath(fl, skia.ClipOp.kIntersect, True); g.saveLayer(None, None)
        g.drawPaint(P(tief, shader=verlauf((m_[0], m_[1]), (m_[0] + u * .30 * n[0], m_[1] + .30 * n[1]), [(0, tief, .95 * a), (.34, tief, .62 * a), (.7, tief, .20 * a), (1, tief, 0)])))
        aus = skia.Paint(BlendMode=skia.BlendMode.kDstIn, Shader=verlauf((u * inn, 0), (u * (inn + .15), 0), [(0, '#000000', .10), (1, '#000000', 1)])); g.drawPaint(aus); g.restore(); g.restore()
        g.drawPath(kurve(L[1:], False, .5), P(kante, .85 * a, .013)); g.drawPath(kurve([(u * .50, -.002), (u * lerp(.53, inn, .33), .030), (u * lerp(.53, inn, .60), .088)], False, .5), P('#ffffff' if weiss else hell(f['haut'], .6), .85 * a, .011))


def kopf(g, f, p, m, t, licht, lw=LINIE):
    """Kopf um (0,0), Radius .5."""
    f['_licht'] = licht; f = {**f, 'haar': 'wuschel'} if f['haar'] == 'sturm' and f['hut'] else f      # unter einem Hut liegt das Haar an
    yaw = p['yaw'] * .72 + p['kyaw'] if abs(p['yaw']) <= 90 else p['yaw'] + p['kyaw']; yaw = clamp(yaw, -180, 180); K = Kugel(yaw, p['nick']); co = math.cos(K.y); haut = f['haut']
    (f.get('_hh') and co > -.1) or haar_hinten(g, f, K, yaw, t, lw); form = kopf_form(f, yaw=yaw)
    if f['ohr']:
        for u in (-1, 1):
            x, y, z = K.p(u * .498, .03)
            if z > -.6: tinte(g, kreis(x * 1.03, y, .075, .10), P(haut), lw); strich(g, [(x * 1.03 - .02 * u, y - .04), (x * 1.03 + .02 * u, y), (x * 1.03 - .02 * u, y + .045)], .012, TINTE, .7)
    tinte(g, form, P(haut), lw)

    def schale():
        sch = hautton(haut, '#efbfe0', .62, .40); d = licht
        ring = minus(rechteck(-1, -1, 2, 2), kreis(d * .085, -.035, .505, .52)); g.drawPath(ring, P(sch, 1, blur=.012))
        g.drawPath(kreis(-d * .28, .42, .5, .22), P(hautton(haut, '#f7c9d8', .7, .30), .45, blur=.08)); g.drawPath(kreis(d * .20, -.27, .16, .10), P('#ffffff' if haut == '#ffffff' else hell(haut, .55), .8, blur=.05))
        if f['kopfform'] == 'birne' and co > -.5: _hohl(g, f, K, yaw)
    in_form(g, form, schale)

    def gesicht():
        if co < -.35: return
        if f['maske']:                                                      # Augenmaske folgt der Kugel
            o_ = [K.p(u, v)[:2] for u, v in ((-.46, -.02), (-.36, -.15), (-.18, -.165), (0, -.085), (.18, -.165), (.36, -.15), (.46, -.02))]; u_ = [K.p(u, v)[:2] for u, v in ((.36, .16), (.17, .215), (0, .115), (-.17, .215), (-.36, .16))]; tinte(g, kurve(o_ + u_, True, .5), P(f['maske']), .018)
            for u in (-1, 1): x, y, z = K.p(u * .1875, .04); z > .34 and g.drawPath(kreis(x, y, .125 * clamp(z / .93, 0, 1.03), .155), P('#ffffff'))
        for u in (-1, 1):                                                   # Augen, Brauen
            x, y, z = K.p(u * .1875, .04); sx = clamp(z / .93, 0, 1.03)
            if z > .34:
                if f['hunger'] > .05: g.drawPath(kreis(x, y + .01, .145 * sx, .175), P(mix(f['haut'], '#5a2f9a', .5), .42 * f['hunger'], blur=.035))      # Augenhoehle
                auge(g, x, y, sx, m, f, u, lw)
                braue(g, K, f, m, u, sx)
            if f['alt'] > .3 and z > .1: ex = .335 * u; q = K.p(ex, .1); strich(g, [(q[0], q[1]), (q[0] + u * .05, q[1] - .02)], .009, '#7a5aa8', .8); strich(g, [(q[0], q[1] + .03), (q[0] + u * .05, q[1] + .035)], .009, '#7a5aa8', .8); q = K.p(u * .15, .28); strich(g, [(q[0] - u * .02, q[1] - .05), (q[0] + u * .015, q[1]), (q[0], q[1] + .05)], .009, '#7a5aa8', .7)
            if f['wange'] > .05:
                q = K.p(u * .33, .17)
                if q[2] > .2: g.drawPath(kreis(q[0], q[1], .07 * q[2], .045), P('#ff7fa6', .45 * f['wange'], blur=.02)); [strich(g, [(q[0] - .03 + i * .03 + .012, q[1] - .02), (q[0] - .03 + i * .03 - .008, q[1] + .022)], .011, '#e8507e', .8 * f['wange']) for i in range(3)]
        if f['klappe']:                                                     # Augenklappe
            x, y, z = K.p(.1875, .04); z > .2 and (strich(g, [K.p(-.44, -.17)[:2], K.p(0, -.14)[:2], (x, y - .04), K.p(.47, .10)[:2]], .032), tinte(g, kurve([(x - .13 * z, y - .10), (x + .13 * z, y - .10), (x + .115 * z, y + .06), (x, y + .145), (x - .115 * z, y + .06)], True, .5), P('#2a2036'), .02))
        if f['alt'] > .3: [strich(g, [K.p(-.12, -.30 - i * .045)[:2], K.p(0, -.315 - i * .045)[:2], K.p(.12, -.30 - i * .045)[:2]], .008, '#7a5aa8', .6) for i in range(2) if not f['haar'] or f['haar'] in ('glatze',)]
        x, y, z = K.p(m['mx'], .245 if not f['kopfform'] == 'birne' else .27)
        baerte = f['bart'] if isinstance(f['bart'], (tuple, list)) else (f['bart'],)      # ('schnauz', 'stoppeln') geht auch
        if 'stoppeln' in baerte: _stoppeln(g, K, f)
        for q in ('voll', 'spitz'): q in baerte and _bart(g, K, {**f, 'bart': q}, lw)
        if z > .05: mund(g, x, y, clamp(z, 0, 1), m)
        if 'zwirbel' in baerte:                                             # breiter Schnurrbart mit hochgedrehten Enden
            x, y, z = K.p(m['mx'], .225)
            if z > .1:
                g.save(); g.translate(x, y); g.scale(clamp(z, .4, 1), 1); q = plus(*[kurve([(0, -.035), (u * .10, -.045), (u * .20, .015), (u * .275, .01), (u * .29, -.06), (u * .255, -.085), (u * .33, -.10), (u * .365, -.02), (u * .30, .075), (u * .17, .085), (u * .07, .045), (0, .02)], True) for u in (-1, 1)]); tinte(g, q, P(f['haarfarbe']), .012)
                for u in (-1, 1): strich(g, [(u * .05, -.01), (u * .16, .035), (u * .26, .045)], .008, TINTE, .5); strich(g, [(u * .07, -.025), (u * .15, -.005), (u * .22, .03)], .014, hell(f['haarfarbe'], .25), .7)
                g.restore()
        if 'schnauz' in baerte or 'voll' in baerte:
            x, y, z = K.p(m['mx'], .185)
            if z > .1: g.save(); g.translate(x, y); g.scale(clamp(z, .4, 1), 1); q = kurve([(-.19, .045), (-.12, -.035), (0, -.02), (.12, -.035), (.19, .045), (.09, .05), (0, .025), (-.09, .05)], True); tinte(g, q, P(f['haarfarbe']), .012); [strich(g, [(-.12 + i * .06, -.015), (-.13 + i * .065, .035)], .007, TINTE, .5) for i in range(5)]; g.restore()
        if f['pflaster']: x, y, z = K.p(.28, -.2); g.save(); g.translate(x, y); g.rotate(-28); tinte(g, rechteck(-.075, -.03, .15, .06, .03), P('#f0b98a'), .01); g.drawPath(rechteck(-.028, -.026, .056, .052), P('#f8d9b8')); g.restore()
        if f['schweiss'] > .05: x, y, z = K.p(.34, -.22); _tropfen(g, x, y + .05 * math.sin(t * 2) * .3, .055, '#8fd3ff')
        if f['traene'] > .05:
            for u in (-1, 1): x, y, z = K.p(u * .21, .17); (z > .2) and _tropfen(g, x, y + .10 * ((t * .8 + .3 * u) % 1), .04, '#9fdcff')
    in_form(g, form, gesicht); haar_vorn(g, f, K, yaw, t, form, lw)
    if f['haar'] in ZAUSIG and co > -.35:                                # Brauen bleiben ueber dem Pony lesbar
        for u in (-1, 1): z = K.p(u * .1875, .04)[2]; z > .34 and in_form(g, form, lambda: braue(g, K, f, m, u, clamp(z / .93, 0, 1.03)))
    if f['brille'] and co > -.2: _brille(g, f, K, lw)
    if f['hut']: hut(g, f, K, yaw, lw)


def _tropfen(g, x, y, r, c): q = skia.Path(); q.moveTo(x, y - r * 1.7); q.cubicTo(x + r * .4, y - r * .8, x + r, y - r * .3, x + r, y + r * .2); q.arcTo(r, r, 0, skia.Path.ArcSize.kLarge_ArcSize, skia.PathDirection.kCW, x - r, y + r * .2); q.cubicTo(x - r, y - r * .3, x - r * .4, y - r * .8, x, y - r * 1.7); q.close(); tinte(g, q, P(c), .011); g.drawPath(kreis(x - r * .35, y + r * .1, r * .22), P('#fff', .95))


def _stoppeln(g, K, f):
    import random
    R = random.Random(4)
    for _ in range(150):
        u, v = R.uniform(-.42, .42), R.uniform(.12, .46)
        if u * u + v * v < .235 and (abs(u) > .12 or v > .3): x, y, z = K.p(u, v); z > .1 and g.drawPath(kreis(x, y, .0062), P('#5a3a4a', .75))


def _bart(g, K, f, lw):
    pt = [K.p(u, v)[:2] for u, v in ([(-.47, -.0), (-.40, .13), (-.2, .16), (0, .155), (.2, .16), (.40, .13), (.47, .0)] if f['bart'] == 'voll' else [(-.17, .3), (0, .27), (.17, .3)])]
    q = kurve(pt, False, .4); q.lineTo(.8, .9) if f['bart'] == 'voll' else q.lineTo(pt[-1][0] + .03, .9); q.lineTo(-.8, .9) if f['bart'] == 'voll' else q.lineTo(pt[0][0] - .03, .9); q.close(); q = schnitt(q, kreis(0, .03, .52, .53)); tinte(g, q, P(f['haarfarbe']), .014)


def _sonnenbrille(g, K, c):
    """Dunkle Glaeser mit zwei schraegen Glanzstreifen; brille=('sonne', Farbe)."""
    pts = []
    for u in (-1, 1):
        x, y, z = K.p(u * .195, .035)
        if z > .12: g.save(); g.translate(x, y); g.scale(max(.4, z), 1); o = rund([(-.155, -.095), (.155, -.095), (.135, .06), (.06, .115), (-.06, .115), (-.135, .06)], .045); tinte(g, o, P(c), .03); in_form(g, o, lambda: (strich(g, [(-.10, .10), (-.01, -.10)], .035, '#ffffff', .30), strich(g, [(-.03, .11), (.05, -.10)], .016, '#ffffff', .30))); g.restore(); pts.append((x, y, z, u))
    if len(pts) == 2: strich(g, [(pts[0][0] + .14 * pts[0][2], pts[0][1] - .05), (pts[1][0] - .14 * pts[1][2], pts[1][1] - .05)], .04)
    for x, y, z, u in pts: e = K.p(u * .49, -.02); strich(g, [(x + u * .15 * z, y - .06), (e[0], e[1])], .034) if (abs(e[0]) > abs(x) and e[2] > -.4) else None


def _brille(g, f, K, lw):
    if isinstance(f['brille'], (tuple, list)) and f['brille'][0] == 'sonne': return _sonnenbrille(g, K, f['brille'][1])
    b_ = f['brille']; duenn_ = isinstance(b_, (tuple, list)); c = b_[1] if duenn_ else b_ if isinstance(b_, str) else '#2a2036'; pts = []; w0, w1 = (.030, .017) if duenn_ else (.052, .026)      # ('rund', Farbe) = duenner Rahmen
    for u in (-1, 1):
        x, y, z = K.p(u * .195, .045)
        if z > .12: g.save(); g.translate(x, y); g.scale(max(.4, z), 1); o = kreis(0, 0, .145, .14); g.drawPath(o, P('#d9ecff', .10 if duenn_ else .22)); g.drawPath(o, P(TINTE, 1, w0)); g.drawPath(o, P(c, 1, w1)); strich(g, [(-.07, -.06), (-.03, -.09)], .016, '#ffffff', .8); g.restore(); pts.append((x, y, z, u))
    if len(pts) == 2: strich(g, [(pts[0][0] + .145 * pts[0][2], .03), ((pts[0][0] + pts[1][0]) / 2, .005), (pts[1][0] - .145 * pts[1][2], .03)], w0 * .8 if duenn_ else .036)
    for x, y, z, u in pts: e = K.p(u * .49, .0); strich(g, [(x + u * .145 * z, y - .02), (e[0], e[1])], w0 * .75 if duenn_ else .032) if (abs(e[0]) > abs(x) and e[2] > -.4) else None


def hut(g, f, K, yaw, lw=LINIE):
    h = f['hut']; art, c = (h[0], h[1]) if isinstance(h, (tuple, list)) else (h, '#d6322e'); z2 = h[2] if isinstance(h, (tuple, list)) and len(h) > 2 else '#ffffff'; s, co = math.sin(K.y), math.cos(K.y)
    halb = lambda y, r=.55: schnitt(kreis(0, -.02, r), poly([(-1, -1), (1, -1), (1, y), (-1, y)]))
    if art in ('kappe', 'schirm'):
        q = halb(-.17); sch = kurve([(-.30 + .5 * s, -.20), (.0 + .62 * s, -.115), (.30 + .5 * s, -.20), (.36 + .42 * s, -.12), (.0 + .75 * s, .01 if co > 0 else -.1), (-.36 + .42 * s, -.12)], True)
        if co < -.2: tinte(g, q, P(c), lw); return
        tinte(g, q, P(c), lw); in_form(g, q, lambda: (g.drawPath(kreis(.35, .1, .5), P(dunkel(c, .35), .45, blur=.05)), strich(g, [(0, -.6), (.14 * s, -.35), (.2 * s, -.1)], .009, TINTE, .6))); tinte(g, sch, P(dunkel(c, .12)), lw); g.drawPath(kreis(0, -.575, .03), P(TINTE)); f.get('hutzeichen') and text(g, f['hutzeichen'], .2 * s, -.27, .14, z2)
    elif art == 'muetze': q = halb(-.13, .56); tinte(g, q, P(c), lw); b = rund([(-.57, -.26), (.57, -.26), (.57, -.10), (-.57, -.10)], .06); tinte(g, b, P(dunkel(c, .12)), lw); [strich(g, [(-.5 + i * .1, -.23), (-.5 + i * .1, -.13)], .009, TINTE, .5) for i in range(11)]; tinte(g, _wolke(0, -.62, .1, .1, 8, .03), P(z2), .014)
    elif art == 'strick':                                                   # Strickmuetze mit breitem Umschlag, dreht sich mit dem Kopf
        W = [math.radians(-90 + 10 * i) for i in range(19)]; kante = lambda a: -.66 + .19 * (1 - math.cos(a)); g.save(); g.rotate(4 * co); R = 1.20; B = .215; gipfel = -.90; sl = -.13 * s
        def pt(a, oben=0): x, y, z = K.lonlat(K.y + a, kante(a)); return x * R * (1 + .02 * oben), y * R - B * oben
        un = [pt(w - K.y) for w in W]; ob = [pt(w - K.y, 1) for w in W]; L, Q = ob[0], ob[-1]
        krone = kurve([(L[0] * .97, L[1] + .05), (L[0] * .99 + sl * .3, L[1] - .13), (L[0] * .66 + sl, gipfel + .075), (sl, gipfel), (Q[0] * .66 + sl, gipfel + .075), (Q[0] * .99 + sl * .3, Q[1] - .13), (Q[0] * .97, Q[1] + .05)], False, .5); krone.close(); band = rund([un[0], *un[1:-1], un[-1], ob[-1], *ob[-2:0:-1], ob[0]], [.05] + [.0] * 17 + [.05, .06] + [.0] * 17 + [.06])
        rippen = [math.radians(-180 + 15 * i) for i in range(24)]; sichtbar = [a for a in rippen if math.cos(K.y + a) > .06]; d2 = dunkel(c, .38); tinte(g, plus(krone, poly(ob), poly(ob + un[::-1])), P(dunkel(c, .06)), lw)
        def k_():
            g.drawPath(kreis(.30 * -f.get('_licht', -1), -.45, .30, .55), P(dunkel(c, .36), .45, blur=.06))
            for a in sichtbar: x, y = pt(a, 1); strich(g, [(x, y), (lerp(x, sl, .10) * 1.0, y - .16), (lerp(x, sl, .55), gipfel + .10), (lerp(x, sl, .88), gipfel + .02)], .015, d2, .85)
            strich(g, [(q[0], q[1] - .012) for q in ob], .045, dunkel(c, .45), .5); li = f.get('_licht', -1); strich(g, [(.36 * li + sl, gipfel + .20), (.24 * li + sl, gipfel + .11), (.10 * li + sl, gipfel + .075)], .034, hell(c, .45), .7)
        in_form(g, plus(krone, poly(ob), poly(ob + un[::-1])), k_); tinte(g, band, P(c), lw)
        def b_():
            g.drawPath(kreis(.42 * -f.get('_licht', -1), -.36, .22, .4), P(dunkel(c, .34), .45, blur=.05)); strich(g, [(q[0], q[1] + .006) for q in un], .05, dunkel(c, .3), .5)
            for a in sichtbar: u_, o_ = pt(a), pt(a, 1); strich(g, [u_, ((u_[0] + o_[0]) / 2 * 1.015, (u_[1] + o_[1]) / 2), o_], .016, d2, .85)
            strich(g, [(q[0] * .985, q[1] + .034) for q in ob[2:-2]], .020, hell(c, .42), .75)
        in_form(g, band, b_); g.restore()
    elif art == 'helm': q = halb(-.13, .585); tinte(g, q, P(c), lw); in_form(g, q, lambda: (g.drawPath(kreis(.35, .05, .5), P(dunkel(c, .35), .45, blur=.05)), strich(g, [(-.3, -.35), (-.15, -.47)], .05, '#ffffff', .75))); tinte(g, rechteck(-.61, -.17, 1.22, .065, .03), P(dunkel(c, .08)), lw)
    elif art == 'koch': q = plus(_wolke(0, -.70, .46, .24, 9, .13), rechteck(-.36, -.72, .72, .42, .03)); tinte(g, q, P('#ffffff'), lw); tinte(g, rechteck(-.40, -.40, .80, .17, .04), P('#f1ecf7'), lw); [strich(g, [(-.2 + i * .2, -.62), (-.18 + i * .18, -.45)], .009, TINTE, .4) for i in range(3)]
    elif art == 'polizei': tinte(g, rund([(-.50, -.24), (-.62, -.52), (-.3, -.66), (.3, -.66), (.62, -.52), (.50, -.24)], [.02, .08, .08, .08, .08, .02]), P(c), lw); tinte(g, rechteck(-.5, -.34, 1., .12, .02), P(dunkel(c, .35)), lw); tinte(g, kurve([(-.40 + .3 * s, -.23), (.4 * s, -.17), (.40 + .3 * s, -.23), (.3 + .4 * s, -.09), (-.3 + .4 * s, -.09)], True), P('#1b1440'), lw); tinte(g, _stern(.3 * s, -.44, .085), P('#ffd24a'), .012)
    elif art == 'stroh': tinte(g, kreis(0, -.27, .78, .155), P(c), lw); q = rund([(-.40, -.27), (-.33, -.66), (.33, -.66), (.40, -.27)], [.02, .1, .1, .02]); tinte(g, q, P(c), lw); in_form(g, q, lambda: g.drawPath(rechteck(-.6, -.40, 1.2, .1), P(z2))); [strich(g, [(-.6 + i * .2, -.23), (-.5 + i * .2, -.19)], .01, dunkel(c, .4), .7) for i in range(7)]
    elif art == 'pirat':
        q = kurve([(-.80, -.30), (-.62, -.44), (-.44, -.74), (-.10, -.92), (.10, -.92), (.44, -.74), (.62, -.44), (.80, -.30), (.42, -.205), (0, -.175), (-.42, -.205)], True, .5); tinte(g, q, P(c), lw); in_form(g, q, lambda: g.drawPath(kreis(.42, -.45, .4, .35), P(dunkel(c, .4), .5, blur=.05))); strich(g, [(-.76, -.305), (-.42, -.245), (0, -.215), (.42, -.245), (.76, -.305)], .030, '#f2bd3a')
        if co > -.1: x = .30 * s; tinte(g, plus(kreis(x, -.56, .105, .095), rechteck(x - .055, -.52, .11, .10, .02)), P('#fbf6ee'), .014); [g.drawPath(kreis(x + u * .040, -.55, .026, .030), P(TINTE)) for u in (-1, 1)]; [strich(g, [(x - .13 * u, -.37), (x + .13 * u, -.30)], b, k_) for u in (-1, 1) for b, k_ in ((.040, TINTE), (.022, '#fbf6ee'))]
    elif art == 'cowboy':
        q = kurve([(-.84, -.36), (-.60, -.235), (0, -.165), (.60, -.235), (.84, -.36), (.66, -.385), (.36, -.315), (-.36, -.315), (-.66, -.385)], True, .5); k_ = kurve([(-.40, -.27), (-.36, -.66), (-.20, -.80), (0, -.715), (.20, -.80), (.36, -.66), (.40, -.27), (0, -.225)], True, .5); tinte(g, k_, P(c), lw); in_form(g, k_, lambda: (g.drawPath(kreis(.32, -.5, .2, .4), P(dunkel(c, .36), .55, blur=.05)), g.drawPath(rechteck(-.5, -.385, 1, .075), P(dunkel(c, .5))), strich(g, [(0, -.70), (.02, -.55)], .014, TINTE, .6))); tinte(g, q, P(hell(c, .06)), lw)
    elif art == 'zauber':
        q = kurve([(-.44, -.27), (-.27, -.72), (-.02 - .10 * s, -1.22), (.16 - .30 * s, -1.36), (.10 - .1 * s, -1.12), (.27, -.72), (.44, -.27), (0, -.20)], True, .45); tinte(g, q, P(c), lw); in_form(g, q, lambda: (g.drawPath(kreis(.30, -.6, .2, .6), P(dunkel(c, .4), .55, blur=.05)), [g.drawPath(_stern(x, y, r_), P('#ffd35a')) for x, y, r_ in ((-.12, -.52, .075), (.13, -.70, .055), (-.02, -.93, .045), (.22, -.42, .045))])); tinte(g, kurve([(-.80, -.28), (-.4, -.36), (0, -.325), (.4, -.36), (.80, -.28), (.42, -.185), (0, -.155), (-.42, -.185)], True, .5), P(hell(c, .08)), lw)
    elif art == 'astro':                                                    # Glaskugel um den ganzen Kopf
        o_ = kreis(0, -.02, .735); g.drawPath(o_, P('#bfe6ff', .16)); g.drawPath(o_, P(TINTE, 1, lw)); in_form(g, o_, lambda: (g.drawPath(minus(rechteck(-1, -1, 2, 2), kreis(.05, .0, .70)), P('#ffffff', .55, blur=.02)),)); strich(g, [(-.52, -.32), (-.38, -.50), (-.18, -.61)], .055, '#ffffff', .85); strich(g, [(-.585, -.17), (-.60, -.10)], .05, '#ffffff', .8)
    elif art == 'stirnband':
        o_ = [K.p(u, -.235)[:2] for u in (-.42, -.25, 0, .25, .42)]; [strich(g, [(a * 1.03, b) for a, b in o_], w_, k_) for w_, k_ in ((.125, TINTE), (.090, c))]
    elif art == 'krone': tinte(g, poly([(-.36, -.38), (-.42, -.74), (-.2, -.55), (0, -.82), (.2, -.55), (.42, -.74), (.36, -.38)]), P('#ffc83a'), lw); [g.drawPath(kreis(x, -.46, .032), P(k)) for x, k in ((-.2, '#e2304a'), (0, '#2f7fe0'), (.2, '#e2304a'))]
    elif art == 'zylinder': tinte(g, kreis(0, -.36, .55, .09), P(c), lw); q = rund([(-.34, -.36), (-.36, -.95), (.36, -.95), (.34, -.36)], .03); tinte(g, q, P(c), lw); in_form(g, q, lambda: (g.drawPath(rechteck(-.5, -.50, 1, .1), P(z2)), strich(g, [(-.22, -.85), (-.21, -.55)], .05, '#ffffff', .25)))


# ---------------------------------------------------------------- Ganze Figur
AERMEL = {'hoodie': 'lang', 'pulli': 'lang', 'jacke': 'lang', 'hemd': 'lang', 'mantel': 'lang', 'kittel': 'lang', 'karo': 'lang', 'streifen': 'lang', 'shirt': 'kurz', 'weste': 'lang', 'latz': 'lang', 'kleid': 'kurz', 'top': 'ohne', 'suit': 'lang'}
_SW = {'lx': 'rx', 'ly': 'ry', 'lb': 'rb', 'lh': 'rh', 'lr': 'rr', 'lo': 'ro', 'lfx': 'rfx', 'lfy': 'rfy', 'lfa': 'rfa', 'lk': 'rk', 'lv': 'rv', 'lding': 'rding'}


def spiegeln(p):
    q = dict(p)
    for a, b in _SW.items(): q[a], q[b] = p.get(b), p.get(a)
    for k in ('yaw', 'kyaw', 'kipp', 'lean', 'hx', 'kx', 'lx', 'rx', 'lb', 'rb', 'lfx', 'rfx', 'lfa', 'rfa', 'lk', 'rk', 'lr', 'rr', 'schwung'): q[k] = -(q.get(k) or 0)
    return q


def zeichne(g, f, pose, mim, t=0, licht=-1, lw=LINIE):
    p = dict(RUHE); p.update(pose); f = dict(f)
    if p['yaw'] < 0:
        m = dict(mim); m['mx'] = -m['mx']; m['blick'] = -m['blick']
        f['_sp'] = -1; g.save(); g.scale(-1, 1); _zeichne(g, f, spiegeln(p), m, t, -licht, lw); g.restore(); return
    _zeichne(g, f, p, mim, t, licht, lw)


def knochen(f, p):
    """Alle Gelenke in Bildkoordinaten (H). Wird auch von Animation und Pruefung benutzt."""
    yaw = p['yaw']; s, co = math.sin(math.radians(yaw)), math.cos(math.radians(yaw)); L = f['beine']; hy = -L + p['hy']; hip = (p['hx'], hy); le = math.radians(p['lean']); R = f['rumpf'] * (1 + .012 * p['atem'])
    T = lambda x, y: (hip[0] + x * math.cos(le) - y * math.sin(le), hip[1] + x * math.sin(le) + y * math.cos(le))
    sb = .315 * f['breite'] * (1 + .62 * f['muskel'] + .24 * f['bauch'] - .15 * f['duenn']); sy = -R + .115; J = {'hip': hip, 'lean': le, 'R': R, 'T': T}
    a = f['arm']; o1, o2 = .37 * a, .345 * a; q = abs(co)            # 'l' ist immer die Seite links im Bild, auch von hinten: sonst kreuzen sich die Arme
    for n, u in (('l', -1), ('r', 1)):
        S = T(u * sb * q + .03 * s * (1 if u > 0 else 0), sy + .012 * p['atem'] * -1); Z = (S[0] + p[n + 'x'] * a, S[1] + p[n + 'y'] * a); E, W = ik(S, Z, o1, o2, p[n + 'b'] or 1); J[n + 'arm'] = (S, E, W)
        hb = .172 * f['breite'] * (1 + .12 * f['bauch'] + .15 * f['muskel']); H = T(u * hb * q * .98, -.02); fu = (u * (hb * q + .012) + p[n + 'fx'], -p[n + 'fy']); l2 = (L - .093) * .5; l1 = l2 * (1 - .82 * p['sitz'] * abs(co))
        l0 = math.dist(H, (fu[0], fu[1] - .075)) / 2 * 1.001; v = (p.get(n + 'v') or 0) * abs(co); l1, l2 = lerp(l1, min(l1, l0), v), lerp(l2, min(l2, l0), v)
        kn, an = ik(H, (fu[0], fu[1] - .075), l1, l2, -1 if abs(s) > .42 else (p[n + 'k'] or 1) * (-1 if co < -.1 else 1)); J[n + 'bein'] = (H, kn, an, fu)
    J['kopf'] = T(p['kx'] + .05 * s, -R - f['hals'] - .478 * f['kopf'] + p['ky'] - .015 * p['atem']); return J


def _zeichne(g, f, p, m, t, licht, lw):
    yaw = p['yaw']; s, co = math.sin(math.radians(yaw)), math.cos(math.radians(yaw)); J = knochen(f, p); f['rumpf'] = J['R']; A = AERMEL.get(f['oben'], 'lang'); c = f['obenfarbe']; mus, du = f['muskel'], f['duenn']
    fern, nah = ('r', 'l'); ist_seite = s > .42; dreh0 = 0

    def bein(n):
        H, K, E, F = J[n + 'bein']; bw = f['breite'] * (1 + .12 * f['bauch'] + .16 * mus - .3 * du); un = f['unten']; w = .325 * bw; fw = p[n + 'fa']
        kappe = _kappe_vorn(f, yaw); kappe or schuh(g, F[0], F[1], fw, yaw if co > -.35 or s > .42 else 0, f, lw)
        if un in ('rock', 'shorts', 'barbein'):
            glied(g, H, K, E, .17 * bw, .15 * bw, .135 * bw, f['haut'], licht, 0, True, lw)
            if un == 'shorts': q = (lerp(H[0], K[0], .75), lerp(H[1], K[1], .75)); glied(g, H, (lerp(H[0], q[0], .5), lerp(H[1], q[1], .5)), q, w, w, w * 1.05, f['untenfarbe'], licht, 0, True, lw, knie=True)
        else: glied(g, H, K, E, w * .98, w * .96, w * 1.05, f['untenfarbe'], licht, 1, True, lw, knie=True)
        if f['schaft']: c_, ra = f['schaft'] if isinstance(f['schaft'], tuple) else (f['schaft'], None); w_ = .19 * bw if un in ('rock', 'shorts', 'barbein') else w * 1.10; _stulpe(g, K, E, .30, w_ * 1.08, w_ * .96, c_, ra, lw)
        kappe and schuhkappe(g, F[0], F[1], fw, yaw, f, lw)

    def arm(n):
        S, E, W = J[n + 'arm']; aw = .232 * (1 + .42 * mus + .22 * f['bauch'] - .32 * du) * (.93 if f['typ'] in ('kind', 'kleinkind') else 1); w = math.atan2(W[1] - E[1], W[0] - E[0]); sp = 1 if n == 'l' else -1
        if mus > .45: muskelarm(g, S, E, W, mus, f['haut'], None if A == 'ohne' else c if f['oben'] not in ('weste', 'latz') else f['innen'], licht, lw)
        elif A == 'lang': glied(g, S, E, W, aw * 1.03, aw, aw * .92, c if f['oben'] not in ('weste', 'latz') else f['innen'], licht, 1, True, lw); manschette(g, W, w, aw * .98, c if f['oben'] not in ('weste', 'latz') else f['innen'], lw) if f['oben'] in ('hoodie', 'pulli', 'jacke', 'weste', 'latz', 'streifen') else None
        else:
            hw = .15 * (1 + 1.0 * mus + .3 * f['bauch'] - .25 * du); glied(g, S, E, W, hw * 1.15, hw * (1.05 if mus < .3 else .92), hw * .86, f['haut'], licht, 0, False, lw)
            if A == 'kurz': q = (lerp(S[0], E[0], .72), lerp(S[1], E[1], .72)); glied(g, S, (lerp(S[0], q[0], .5), lerp(S[1], q[1], .5)), q, aw * 1.06, aw * 1.08, aw * 1.12, c, licht, 0, True, lw, knie=True)
        if f['handschuh']: c_, ra = f['handschuh'] if isinstance(f['handschuh'], tuple) else (f['handschuh'], None); aw_ = aw if mus <= .45 else .25 + .06 * mus; _stulpe(g, E, W, .34, aw_ * 1.22, aw_ * .92, c_, ra, lw)
        g.save(); g.translate(*W); g.rotate(math.degrees(w) + (p[n + 'r'] or 0)); g.translate(-.012 + .055 * f['hunger'], 0); hand(g, p[n + 'h'] or 'ruhe', f.get('handfarbe') or (f['handschuh'][0] if isinstance(f['handschuh'], tuple) else f['handschuh']) or f['haut'], sp * (-1 if p[n + 'h'] == 'daumen' else 1), p.get(n + 'ding'), (1 + .25 * mus) * (.9 if f['typ'] in ('kind', 'kleinkind') else 1), lw, math.degrees(w) + (p[n + 'r'] or 0) + dreh0, f.get('_sp', 1), f['hunger']); g.restore()

    def vor():                                                              # Ding vor dem Bauch, zwischen beiden Haenden
        if not p.get('vding'): return
        a, b_ = J['larm'][2], J['rarm'][2]; g.save(); g.translate((a[0] + b_[0]) / 2 + (.10 * s), (a[1] + b_[1]) / 2 - .02); g.scale(f.get('_sp', 1), 1); p['vding'](g); g.restore()

    def oberkoerper():
        g.save(); g.translate(*J['hip']); g.rotate(math.degrees(J['lean'])); f['oben'] == 'hoodie' and kapuze_hinten(g, f, yaw, lw)
        if 'rucksack' in f['schmuck'] and s > .2: tinte(g, rund([(-.30, -f['rumpf'] + .05), (-.62, -f['rumpf'] + .12), (-.64, -.12), (-.30, -.08)], .1), P('#3a3f55'), lw)
        if f['hals'] > .03:
            hu = f['hunger']; hb = (.11 + .1 * mus) * (1 - .26 * hu); hu_ = (.14 + .14 * mus) * (1 - .30 * hu); hy = -f['rumpf'] - f['hals'] - .12; tinte(g, rund([(-hb, hy), (hb, hy), (hu_, -f['rumpf'] + .06), (-hu_, -f['rumpf'] + .06)], .02), P(hautton(f['haut'], '#d9b6dd', .5, .34)), lw)
            if hu > .3: [strich(g, [(u_ * .052, -f['rumpf'] - f['hals'] - .02), (u_ * .022, -f['rumpf'] + .05)], .010, mix(f['haut'], '#3a1a7c', .55), .7 * hu) for u_ in (-1, 1)]      # Halssehnen (02 10:13)
        rumpf(g, f, yaw, t, licht, lw)
        if f['schaerpe']:                                                   # breite Schaerpe von der Schulter zur Huefte
            l_, r_ = rumpf_form(f, yaw); u = 1 if co > 0 else -1; fo = _rumpf_pfad(l_, r_); R_ = f['rumpf']; ba = poly([(-.34 * u, -R_ - .05), (-.13 * u, -R_ - .05), (.50 * u, -.13), (.50 * u, .06)]); in_form(g, fo, lambda: (g.drawPath(ba, P(f['schaerpe'])), strich(g, [(-.34 * u, -R_ - .05), (.50 * u, .06)], .014), strich(g, [(-.13 * u, -R_ - .05), (.50 * u, -.13)], .014), strich(g, [(-.20 * u, -R_), (.48 * u, -.06)], .020, hell(f['schaerpe'], .4), .7)))
        if f['emblem'] and co > -.2: g.save(); g.translate(.30 * s * f['breite'] + .22 * f['bauch'] * s, -f['rumpf'] * .60); g.scale(max(.3, co), 1); f['emblem'](g); g.restore()
        if f['guertel']: guertel(g, f, yaw, lw)
        if f['kragen']: _koerperband(g, f, yaw, -f['rumpf'] - .005, -f['rumpf'] + .075, f['kragen'], lw)
        if f['unten'] == 'rock': pass
        if f['oben'] == 'hoodie': kapuze_vorn(g, f, yaw, t, p.get('schwung', 0) or 0, lw)
        if f['oben'] == 'hoodie' and f['aufdruck'] is fragezeichen and math.cos(math.radians(yaw)) > .1: s_ = math.sin(math.radians(yaw)); fragezeichen(g, .30 * s_ * f['breite'] + .22 * f['bauch'] * s_, -f['rumpf'] * .51, max(.25, math.cos(math.radians(yaw))))
        if f['oben'] == 'hoodie': pass
        elif co > -.1 and f['oben'] in ('shirt', 'pulli', 'streifen', 'karo', 'hemd', 'latz', 'kleid') and f['oben'] not in ('hemd', 'karo'): R = f['rumpf']; mx = .22 * s; strich(g, [(mx - .2 * max(.4, co), -R + .03), (mx, -R + .10), (mx + .2 * max(.4, co), -R + .03)], .05, dunkel(c, .3)); strich(g, [(mx - .2 * max(.4, co), -R + .06), (mx, -R + .13), (mx + .2 * max(.4, co), -R + .06)], .011)
        elif co > -.1 and f['oben'] in ('hemd', 'karo', 'mantel', 'kittel', 'jacke'): R = f['rumpf']; mx = .24 * s; k = max(.4, co); [tinte(g, rund([(mx + u * .03 * k, -R + .02), (mx + u * .27 * k, -R - .03), (mx + u * .25 * k, -R + .13), (mx + u * .1 * k, -R + .17)], .015), P(hell(c, .1)), lw * .7) for u in (-1, 1)]
        g.restore()

    def rock():
        if f['unten'] != 'rock' or f['oben'] == 'kleid': return
        g.save(); g.translate(*J['hip']); g.rotate(math.degrees(J['lean'])); b = .43 * f['breite']; q = rund([(-b * .86, -.06), (b * .86, -.06), (b * 1.22, .40 * f['beine']), (-b * 1.22, .40 * f['beine'])], .04); tinte(g, q, P(f['untenfarbe']), lw); in_form(g, q, lambda: [strich(g, [(-b + i * b * .4, 0), (-b * 1.2 + i * b * .48, .5)], .009, TINTE, .5) for i in range(6)]); g.restore()

    def schenkel():                                                         # sitzt von vorn: Oberschenkel zeigen zur Kamera, Knie decken den Saum
        z = p['sitz'] * clamp((co - .45) / .3, 0, 1)
        if z < .05: return
        w = .335 * f['breite'] * (1 + .12 * f['bauch'] + .16 * mus - .3 * du); c2 = c if f['oben'] in ('kleid', 'mantel', 'kittel') else f['untenfarbe'] if f['unten'] != 'barbein' else f['haut']
        for n, u in ((fern, -1 if fern == 'l' else 1), (nah, -1 if nah == 'l' else 1)):
            H = J[n + 'bein'][0]; a = (H[0] - u * .01, H[1] + .02); k = (H[0] + u * .075 * z + .10 * s * z, H[1] + (.02 + .19 * z)); q = plus(kreis(a[0], a[1], w * .47), kapsel(a, k, w * .94, w * 1.08)); tinte(g, q, P(c2), lw)
            in_form(g, q, lambda: (g.drawPath(kreis(k[0] - u * .02, k[1] + .10, w * .55, w * .30), P(dunkel(c2, .34), .8, blur=.03)), g.drawPath(kreis(k[0] - .03 * licht * -1, k[1] - .03, w * .26, w * .20), P(hell(c2, .14), .5, blur=.03)), strich(g, [(a[0] - u * .11, a[1] + .05), (a[0] - u * .02, a[1] + .085)], .011, TINTE, .6)))

    vor_kopf = []; f['_hh'] = 'seite' in FRISUR.get(f['haar'] or '', {})
    if f['_hh']:                                                            # lange Haare fallen hinter Schultern und Armen
        ky = clamp(yaw * .72 + p['kyaw'] if abs(yaw) <= 90 else yaw + p['kyaw'], -180, 180); KK = Kugel(ky, p['nick'])
        if math.cos(KK.y) > -.1: g.save(); g.translate(*J['kopf']); g.scale(f['kopf'], f['kopf']); g.rotate(math.degrees(J['lean']) * .55 + p['kipp']); haar_hinten(g, f, KK, ky, t, lw); g.restore()
    voll = f['haar'] in ('wuschel', 'sturm', 'afro')                                 # abstehendes Haar: Haende neben dem Kopf liegen davor, sonst verschwinden sie
    oben_ = {n: p[n + 'o'] or (voll and co > .1 and J[n + 'arm'][2][1] < J['kopf'][1] + .52 and abs(J[n + 'arm'][2][0] - J['kopf'][0]) < .92 and math.dist(J[n + 'arm'][1], J['kopf']) > .52) for n in 'lr'}      # liegt der Ellbogen im Gesicht, bleibt der Arm hinten
    ruecken = [n for n in (fern, nah) if co < -.35 and not p[n + 'o'] and abs(J[n + 'arm'][2][0] - J['hip'][0]) < .40 * f['breite']]      # von hinten: Haende vor dem Bauch verdeckt der Ruecken
    for n in ruecken: arm(n)
    if f['umhang'] and co >= -.35: g.save(); g.translate(*J['hip']); g.rotate(math.degrees(J['lean'])); umhang(g, f, yaw, t, False, p.get('schwung', 0) or 0); g.restore()
    if ist_seite and fern not in ruecken: (arm(fern) if not oben_[fern] else vor_kopf.append(fern))
    bein(fern); bein(nah); rock(); oberkoerper(); schenkel()
    vor()
    if not ist_seite and fern not in ruecken: (arm(fern) if not oben_[fern] else vor_kopf.append(fern))
    if nah not in ruecken: (arm(nah) if not oben_[nah] else vor_kopf.append(nah))
    if f['umhang'] and co < -.35: g.save(); g.translate(*J['hip']); g.rotate(math.degrees(J['lean'])); umhang(g, f, yaw, t, True, p.get('schwung', 0) or 0); g.restore()
    if f['schultern']: [schulterstueck(g, J[n + 'arm'][0], u, f, yaw, lw) for n, u in ((fern, -1 if fern == 'l' else 1), (nah, -1 if nah == 'l' else 1)) if not (ist_seite and n == fern)]
    g.save(); g.translate(*J['kopf']); g.scale(f['kopf'], f['kopf']); g.rotate(math.degrees(J['lean']) * .55 + p['kipp']); kopf(g, f, p, m, t, licht, lw); g.restore()
    if f['oben'] == 'hoodie' and co < -.35: g.save(); g.translate(*J['hip']); g.rotate(math.degrees(J['lean'])); kapuze_ruecken(g, f, yaw, lw); g.restore()
    for n in vor_kopf: arm(n)


def bild(w, h, fn, bg='#d9d4e6', s=100, cx=None, by=None):
    """Kleines Pruefbild: fn(g) malt in H-Einheiten."""
    import numpy as np
    S = skia.Surface.MakeRasterN32Premul(w, h); g = S.getCanvas(); g.clear(farbe(bg)); g.translate(w / 2 if cx is None else cx, h - 30 if by is None else by); g.scale(s, s); fn(g); return S.makeImageSnapshot()

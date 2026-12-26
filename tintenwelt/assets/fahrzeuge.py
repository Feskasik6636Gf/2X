"""Fahrzeuge, Fahrtrichtung = +x. Alles aus runden Koerpern, dunkle Scheiben mit Streifen, dicke Reifen."""
import math
from welt import *
import zeichnen as Z
from haeuser import schriftzug, tafel

GUMMI = '#2a2836'


def rad(x, y, z=0, r=.30, b=.2, felge='#d9dbe2', kappe=None, seite=None):
    s = seite or (-1 if y <= 0 else 1); zyl(x, y - b / 2, z + r, r, b, matt(GUMMI, .85), rot=(-90, 0, 0), seg=36, rund=.045); zyl(x, y + s * (b / 2 + .001) - (.03 if s > 0 else 0), z + r, r * .62, .03, metall(felge, .35), rot=(-90, 0, 0), seg=30); zyl(x, y + s * (b / 2 + .012) - (.03 if s > 0 else 0), z + r, r * .20, .03, matt(kappe or '#8a8f9c', .4), rot=(-90, 0, 0), seg=20); [zyl(x + math.cos(a) * r * .40, y + s * (b / 2 + .01) - (.02 if s > 0 else 0), z + r + math.sin(a) * r * .40, r * .075, .02, matt('#3a3848'), rot=(-90, 0, 0), seg=10, rund=0) for a in [i * 1.257 for i in range(5)]]


def sitze(xs, y, z, k=1.):
    """Sitzlehnen hinter der Scheibe: flache Schatten knapp vor dem Glas."""
    for x in xs: kasten(x, y, z, .27 * k, .008, .25 * k, matt('#566084', .7), .003); kasten(x, y, z + .27 * k, .16 * k, .008, .10 * k, matt('#566084', .7), .003)


def auto(x=0, y=0, z=0, rot=0, farbe='#c8352a', art='klein', licht=False):
    """art 'klein' (rund), 'kombi', 'lieferwagen'."""
    with ort(x, y, z, rot):
        L, B = (3.3, 1.5) if art == 'klein' else (3.9, 1.6) if art == 'kombi' else (4.4, 1.8); m = matt(farbe, .3, 0, glanz=.5); d = matt(Z.dunkel(farbe, .25), .4, 0); gl = glas('#33456e'); w = L / 2
        unten = [(-w, .32), (-w + .02, .62), (-w + .12, .78), (w - .55, .80), (w - .10, .70), (w, .55), (w, .30), (w - .1, .24), (-w + .08, .24)]
        def koerper(u, b, mat, r=.06): prisma(u, b, mat, 0, -b / 2, 0, r=r)
        koerper(unten, B, m, .07)
        if art == 'lieferwagen': kab = [(-w + .02, .7), (-w + .04, 1.95), (w - 1.25, 2.0), (w - .72, 1.35), (w - .5, .74)]; fe = [(w - 1.75, 1.10), (w - 1.75, 1.78), (w - 1.28, 1.78), (w - .86, 1.10)]; fs = [fe]
        elif art == 'kombi': kab = [(-w + .06, .72), (-w + .20, 1.32), (.45, 1.38), (w - 1.0, .76)]; fs = [[(-w + .30, .84), (-w + .36, 1.24), (-.62, 1.28), (-.62, .84)], [(-.54, .84), (-.54, 1.28), (.38, 1.29), (w - 1.28, .84)]]
        else: kab = [(-w + .25, .72), (-w + .48, 1.30), (-.35, 1.42), (.32, 1.36), (.92, .76)]; fs = [[(-w + .52, .84), (-w + .66, 1.22), (-.28, 1.31), (-.28, .84)], [(-.20, .84), (-.20, 1.31), (.24, 1.28), (.68, .84)]]
        koerper(kab, B - .22, m, .09); [koerper(f, B - .19, gl, .02) for f in fs]; [sitze([sum(q[0] for q in f) / 4 - .05], u * ((B - .19) / 2 + .003), .845 if art != 'lieferwagen' else 1.11, .82) for f in fs for u in (-1, 1)]
        fx = max(p[0] for p in kab); px = max(p[0] for p in kab if p[1] > 1.25)       # Frontscheibe
        for a, b2 in ((kab[-2], kab[-1]),): mx, mz = (a[0] + b2[0]) / 2, (a[1] + b2[1]) / 2; w2 = math.degrees(math.atan2(a[1] - b2[1], b2[0] - a[0])); kasten(mx + .02 * math.sin(math.radians(w2)), 0, mz - .012 + .02, math.dist(a, b2) * .78, B - .40, .025, gl, .01, rot=(0, w2, 0))
        [kasten(u * (w - .01), 0, .30, .14, B + .02, .16, matt('#cfd3db' if art != 'lieferwagen' else '#3a3848', .4), .05) for u in (-1, 1)]
        for s in (-1, 1):
            kugel(w - .04, s * (B / 2 - .24), .60, .13, leucht('#fff3c8', 5) if licht else matt('#fdf6de', .15), (.45, 1, 1)); kasten(-w + .01, s * (B / 2 - .16), .56, .05, .16, .2, leucht('#ff3a2a', 1.6) if licht else matt('#d9202a', .2), .02); [rad(u * (w - .68), s * (B / 2 - .08), 0, .31, .2) for u in (-1, 1)]
            [prisma([(u * (w - .68) + math.cos(a) * .39, .31 + math.sin(a) * .39) for a in [i * math.pi / 14 for i in range(15)]], .05, matt(GUMMI, .8), 0, s * (B / 2 - .015) - .025, 0, r=.01) for u in (-1, 1)]; kasten(-.20 if art != 'lieferwagen' else w - 1.80, s * (B / 2 + .003), .66, .16, .03, .03, metall('#e9ebf0', .2), .01); kasten(-.24, s * (B / 2 + .001), .34, .012, .012, .46, d, 0); kasten(.72 if art != 'lieferwagen' else w - .82, s * (B / 2 - .02), .92, .10, .16, .11, m, .03)
        kasten(0, 0, .20, L - .5, B - .1, .12, matt('#1f1d2a'), .02); tafel(w + .075, 0, .40, .42, .12, schriftzug('T 2508', '#ffffff', '#1b1440'), 'kz', .01, '#1b1440', 90)


def bus(x=0, y=0, z=0, rot=0, farbe='#f2ead6', streifen='#2f8f7a', text='SCHULBUS', L=7.6, offen=False):
    with ort(x, y, z, rot):
        B, H, w = 2.1, 2.55, L / 2; m = matt(farbe, .35, 0, glanz=.45); gl = glas('#33456e'); kasten(0, 0, .32, L, B, H - .32, m, .14, seg=3); kasten(0, 0, .72, L + .015, B + .015, .34, matt(streifen, .4, 0), .13, seg=3); kasten(0, 0, .28, L - .2, B - .06, .14, matt('#2a2836'), .03); kasten(0, 0, H, L - .5, B - .3, .1, m, .05)
        n = 5
        for s in (-1, 1): [kasten(-w + .75 + i * 1.18, s * (B / 2 - .005), 1.22, 1.06, .04, .88, gl, .05) for i in range(n)]; sitze([-w + .75 + i * 1.18 + o for i in range(n) for o in (-.24, .26)], s * (B / 2 + .018), 1.25, 1.) ; [rad(q, s * (B / 2 - .12), 0, .40, .26, '#e9ebf0', '#e9b23a') for q in (-w + 1.5, w - 1.35)]; [prisma([(q + math.cos(a) * .50, .40 + math.sin(a) * .50) for a in [i * math.pi / 16 for i in range(17)]], .05, matt(GUMMI), 0, s * (B / 2 + .0) - .02, 0, r=.01) for q in (-w + 1.5, w - 1.35)]
        kasten(w - .02, 0, 1.12, .06, B - .3, 1.05, gl, .06); kasten(-w + .02, 0, 1.25, .06, B - .5, .85, gl, .06); [kugel(w, s * .75, .62, .13, matt('#fdf6de', .1), (.4, 1, 1)) for s in (-1, 1)]; [kasten(-w, s * .85, .62, .05, .14, .3, matt('#d9202a', .2), .02) for s in (-1, 1)]; [kasten(u * w, 0, .32, .16, B + .03, .2, matt('#3a3848', .6), .06) for u in (-1, 1)]
        tafel(w + .005, 0, 2.32, 1.5, .24, schriftzug(text, '#1b1830', '#ffb52e'), ('busz', text), .02, '#1b1830', 90, .6); tafel(0, -B / 2 - .012, 2.33, 2.0, .24, schriftzug(text, '#1b1830', '#ffb52e'), ('busz', text), .02, '#1b1830', 0, .6)
        kasten(w - .82, -B / 2 - .004, .42, .85, .05, 1.78, gl if not offen else matt('#1b1830'), .04); kasten(w - .82, -B / 2 - .03, .42, .03, .02, 1.78, matt('#2a2836'), 0); [rohr([(w - .1, s * (B / 2), 1.95), (w + .22, s * (B / 2 + .14), 1.95), (w + .22, s * (B / 2 + .14), 1.75)], .018, matt('#2a2836')) or kasten(w + .22, s * (B / 2 + .14), 1.38, .06, .16, .38, matt('#2a2836'), .03) for s in (-1, 1)]


def fahrrad(x=0, y=0, z=0, rot=0, farbe='#2f8f7a', korb=True):
    with ort(x, y, z, rot):
        m = matt(farbe, .3, 0); r = .31; a, b = (-.52, r), (.52, r)
        for q in (a, b): rohr([(q[0] + math.cos(i * math.pi / 18) * r, 0, q[1] + math.sin(i * math.pi / 18) * r) for i in range(36)], .024, matt(GUMMI, .8), 8, True); rohr([(q[0] + math.cos(i * math.pi / 18) * (r - .035), 0, q[1] + math.sin(i * math.pi / 18) * (r - .035)) for i in range(36)], .011, metall('#cfd3db', .3), 8, True); [rohr([(q[0], 0, q[1]), (q[0] + math.cos(i * math.pi / 5) * r * .9, 0, q[1] + math.sin(i * math.pi / 5) * r * .9)], .0035, metall('#cfd3db')) for i in range(10)]; zyl(q[0], -.04, q[1], .035, .08, metall(), rot=(-90, 0, 0), seg=14)
        t, s, l = (-.05, .28), (-.22, .74), (.36, .78); P_ = lambda p: (p[0], 0, p[1]); [rohr([P_(p), P_(q)], .022, m) for p, q in ((t, s), (t, (.38, .66)), (s, (.36, .72)), (l, b), (a, t), (a, (-.19, .66)))]; rohr([P_(l), (.33, 0, .92)], .018, metall()); rohr([(.25, -.24, .94), (.36, -.2, .95), (.34, 0, .92), (.36, .2, .95), (.25, .24, .94)], .016, metall()); [rohr([(.17, u * .245, .935), (.27, u * .235, .945)], .024, matt('#3a2a4a')) for u in (-1, 1)]; kasten(-.25, 0, .78, .26, .15, .06, matt('#5a3420', .6), .03); zyl(-.05, -.02, .28, .09, .04, metall(), rot=(-90, 0, 0), seg=20); [rohr([(-.05, u * .06, .28), (-.05 + .13 * u, u * .08, .28 - .10 * u), (-.05 + .13 * u, u * .16, .28 - .10 * u)], .012, metall()) for u in (-1, 1)]
        if korb: kasten(.55, 0, .74, .26, .30, .20, holz('#c9965c', 'x', .25, .8, 3), .03)
        for q in (a, b): rohr([(q[0] + math.cos(i * math.pi / 12) * (r + .045), 0, q[1] + math.sin(i * math.pi / 12) * (r + .045)) for i in range(2, 11)], .016, m)


def roller(x=0, y=0, z=0, rot=0, farbe='#f2b82e'):
    with ort(x, y, z, rot):
        m = matt(farbe, .3, 0, glanz=.5); [rad(q, 0, 0, .22, .13) for q in (-.52, .55)]; prisma([(-.78, .40), (-.62, .62), (-.12, .60), (.0, .30), (.32, .22), (.46, .40), (.34, .92), (.40, .94), (.60, .46), (.58, .34), (.40, .14), (-.05, .14), (-.25, .28), (-.72, .30)], .30, m, 0, -.15, 0, r=.05); kasten(-.40, 0, .62, .52, .27, .1, matt('#3a2a30', .6), .045); rohr([(.36, 0, .9), (.33, 0, 1.02)], .025, m); rohr([(.26, -.27, 1.04), (.34, -.2, 1.04), (.34, .2, 1.04), (.26, .27, 1.04)], .018, metall()); kugel(.44, 0, .92, .08, matt('#fdf6de', .1), (.7, 1, 1)); kasten(-.80, 0, .675, .3, .32, .28, matt('#2f4f8a', .5), .03); kasten(-.74, 0, .64, .34, .2, .035, matt('#3a3848', .5), .01); rohr([(-.62, 0, .56), (-.72, 0, .65)], .016, metall())


def boot(x=0, y=0, z=0, rot=0, farbe='#c8402e', L=2.6):
    with ort(x, y, z, rot):
        w = L / 2; prisma([(-w * .9, 0), (-w, .42), (w * 1.05, .52), (w * .7, .02)], .95, matt(farbe, .4), 0, -.475, 0, r=.12); kasten(0, 0, .44, L * .94, .99, .06, matt('#fbf4e4', .5), .02); kasten(-.1, 0, .50, L * .7, .7, .012, holz('#a8713e', 'x'), 0); [kasten(q, 0, .52, .22, .85, .05, holz('#c9965c', 'y'), .012) for q in (-w * .5, w * .15)]


def eiswagen(x=0, y=0, z=0, rot=0, name='EIS', farbe='#e8604a', streif='#ef8fae', sorten=('#ff9ab8', '#fff0c2', '#8a4a2a', '#a8dba0')):
    """Verkaufswagen mit Markise, Theke .98 hoch. Mit anderem Namen auch Wurst-, Brezel- oder Blumenstand."""
    from haeuser import markise, tafel, schriftzug
    with ort(x, y, z, rot):
        kasten(0, 0, .22, 1.35, .7, .72, lack('#f7f1e6'), .05); kasten(0, 0, .94, 1.5, .85, .05, lack(farbe), .02); [kasten(-.54 + i * .18, -.356, .26, .09, .02, .64, lack(streif), .008) for i in range(7)]; [rad(u * .42, -.36, 0, .24, .08, '#f2b82e', farbe, -1) for u in (-1, 1)]
        [zyl(u * .62, .1, .98, .02, 1.15, metall('#e9ebf0', .3)) for u in (-1, 1)]; markise(0, 2.12, 1.6, farbe, '#fbf4e8', .9, .45)
        for i, c in enumerate(sorten): dreh(-.4 + i * .27, -.1, .99, [(0, 0), (.085, 0), (.10, .10), (0, .10)], metall('#d9dbe2', .3)); kugel(-.4 + i * .27, -.1, 1.09, .085, matt(c, .7))
        tafel(0, -.37, .60, .62, .26, schriftzug(name, '#2f8f8a'), 'eis' + name, .03, '#ffffff')

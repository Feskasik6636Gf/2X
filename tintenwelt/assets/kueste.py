"""Kueste und See: Meer, Felseninsel, Leuchtturm, Laternenraum, Turmstube, Schiff, Steg. Alles aus den Koerpern in welt.py."""
import math, random, bpy, bmesh
from mathutils import noise, Vector
from welt import *
import welt as WE
import zeichnen as Z


def meer(z=-.9, welle=.10, farbe='#2f7fb0', kamm='#8fd0e4', y0=-14, y1=170, b=130, seed=1, tempo=0.):
    """Wasserflaeche mit rundlichen Wellen; hohe Stellen sind heller. welle .06 = ruhig, .45 = Sturm."""
    nx, ny = 210, 190; me = bpy.data.meshes.new('meer'); bm = bmesh.new(); co = bm.loops.layers.color.new('h'); V = []
    for j in range(ny):
        u = j / (ny - 1); y = y0 + (y1 - y0) * u ** 2.0; r = []; br = 20 + (b - 20) * u
        for i in range(nx):
            x = (i / (nx - 1) - .5) * 2 * br; d = min(1, 26 / (y - y0 + 8)); h = .55 * math.sin(x * .55 + y * .9 + seed) + .45 * math.sin(-x * .38 + y * 1.35 + 1.7 * seed) + .8 * noise.noise(Vector((x * .42, y * .75, seed * 3.1))) + .35 * noise.noise(Vector((x * 1.3, y * 2.1, seed)))
            r.append((bm.verts.new((x, y, z + welle * h * (.5 + .5 * d))), h))
        V.append(r)
    for j in range(ny - 1):
        for i in range(nx - 1):
            q = (V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]); f = bm.faces.new([a[0] for a in q]); f.smooth = True
            for l, a in zip(f.loops, q): k = max(0., min(1., .42 + .42 * a[1])); l[co] = (k, k, k, 1)
    bm.to_mesh(me); bm.free()
    def bau(nt, bs):
        a = N(nt, 'Attribute') if False else nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'h'; r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp; e.elements[0].position, e.elements[1].position = .18, 1.0; e.elements[0].color = (*lin(Z.dunkel(farbe, .22)), 1); e.elements[1].color = (*lin(kamm), 1); q = e.elements.new(.62); q.color = (*lin(farbe), 1)
        nt.links.new(a.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .22; bs.inputs['Specular IOR Level'].default_value = .45
    o = bpy.data.objects.new('meer', me); me.materials.append(WE._neu_mat(('meer', farbe, kamm), bau)); bpy.context.scene.collection.objects.link(o); o.matrix_world = STAPEL[-1]; return o


def schaum(x, y, z, r, n=30, seed=1, dicke=.09, sx=1., sy=1.):
    """Schaumkante um einen Felsen: Kette weisser Knubbel."""
    R = random.Random(seed); m = matt('#f2fbff', .8, 0)
    for i in range(n): a = 2 * math.pi * (i + R.uniform(-.3, .3)) / n; q = r * R.uniform(.96, 1.10); kugel(x + math.cos(a) * q * sx, y + math.sin(a) * q * sy, z, dicke * R.uniform(.7, 1.7), m, (1.7, 1.3, .55), 2, .12, i % 5)


def fels(x, y, z=0, r=1., farbe='#8d8794', seed=1, s=(1.15, 1, .8)): kugel(x, y, z, r, matt(farbe, .92, .14, 1.2), s, 4, .20, seed)


def insel(r=5.2, z=-.9, farbe='#8d8794', gruen=True, schaum_=True, seed=2, sy=.8, offen=None):
    """Felsplateau: Oberseite z = 0. offen = (Winkel von, bis) ohne Randfelsen, z. B. wo die Kamera steht (270 = vorn)."""
    R = random.Random(seed); m = matt(farbe, .92, .16, .9); n = 40; pr = [(math.cos(2 * math.pi * i / n) * r * (1 + .07 * math.sin(i * 1.9 + seed) + .05 * math.sin(i * .8)), math.sin(2 * math.pi * i / n) * r * sy * (1 + .07 * math.sin(i * 1.9 + seed) + .05 * math.sin(i * .8))) for i in range(n)]
    prisma(pr, 1.6, m, 0, 0, -1.6, r=.09, ebene='xy')
    if gruen: prisma([(a * .74, b * .74 + .3) for a, b in pr], .05, gras('#7fae4a', '#5f8f38', .35), 0, 0, -.012, r=.02, ebene='xy')
    for i in range(24):
        a = 360 * i / 24 + R.uniform(-5, 5)
        if offen and offen[0] < a % 360 < offen[1]: continue
        w = math.radians(a); q = r * R.uniform(.95, 1.10); fels(math.cos(w) * q, math.sin(w) * q * sy, R.uniform(-.85, -.35), R.uniform(.42, .85), Z.mix(farbe, '#6f6a86', R.uniform(0, .5)), i % 6)
    if schaum_: schaum(0, 0, z + .05, r * 1.17, 60, seed, .13, 1, sy)


def leuchtturm(x, y, z=0, h=8.2, r=1.45, c1='#d9382e', c2='#f7f1e6', an=False, tuer=True, watt=900):
    """Rot-weisser Turm mit Umgang und Laterne."""
    n = 5; q = lambda k: r * (1 - .30 * k); zyl(x, y, z, r * 1.22, .34, bruchstein('#b9ae9c', '#857a6c', 2.2), rund=.05, seg=40)
    for i in range(n): a, b_ = i / n, (i + 1) / n; zyl(x, y, z + .3 + h * a, q(a), h / n + .004, putz(c1 if i % 2 == 0 else c2, .05), r2=q(b_), seg=48, rund=.004)
    o = z + .3 + h; rt = q(1); w = matt('#2f2a4a', .5); zyl(x, y, o, rt * 1.42, .16, matt('#efe6d4', .7), seg=40, rund=.04); [zyl(x + math.cos(t) * rt * 1.34, y + math.sin(t) * rt * 1.34, o + .16, .022, .55, w, seg=8) for t in [2 * math.pi * i / 18 for i in range(18)]]; [rohr([(x + math.cos(t) * rt * 1.34, y + math.sin(t) * rt * 1.34, o + k) for t in [2 * math.pi * i / 36 for i in range(36)]], .022, w, zu=True) for k in (.44, .71)]
    zyl(x, y, o + .16, rt * .84, .36, putz(c1), seg=40); zyl(x, y, o + .5, rt * .70, 1.0, leucht('#ffe08a', 7.) if an else matt('#bfe3ee', .12, 0), seg=32); [kasten(x + math.cos(t) * rt * .74, y + math.sin(t) * rt * .74, o + .5, .05, .05, 1.0, w, .008, rot=(0, 0, math.degrees(t))) for t in [2 * math.pi * i / 10 for i in range(10)]]; dreh(x, y, o + 1.5, [(rt * .98, 0), (rt * .96, .09), (rt * .62, .50), (rt * .16, .78), (rt * .10, .95), (0, .97)], matt(c1, .4), 40); kugel(x, y, o + 2.52, .10, metall('#e9b23a', .3))
    for k, a in ((.30, -14), (.56, 10), (.80, -6)):
        t = math.radians(a - 90); rr = q(k) + .0; ort_ = (x + math.cos(t) * rr, y + math.sin(t) * rr, z + .3 + h * k)
        with ort(*ort_, a): kasten(0, .02, -.34, .46, .16, .74, matt('#efe6d4', .6), .03); kasten(0, -.045, -.26, .32, .08, .56, leucht('#ffcf6a', 2.4) if an else glas('#3a4f78'), .02); kasten(0, -.09, -.26, .03, .02, .56, matt('#efe6d4'), .004); kasten(0, -.09, -.02, .32, .02, .03, matt('#efe6d4'), .004)
    if tuer:
        with ort(x, y - r * 1.02, z, 0): kasten(0, .06, 0, 1.02, .28, 2.05, matt('#efe6d4', .6), .05); kasten(0, -.06, 0, .78, .12, 1.88, holz('#2f6f8a', 'z'), .03); [kasten(0, -.13, k, .62, .02, .06, matt('#254f66'), .005) for k in (.35, 1.45)]; kugel(.27, -.15, .95, .04, metall('#d9a93a')); kasten(0, -.34, 0, 1.2, .5, .14, matt('#b9ae9c', .9), .03)
    if an: lampe(x, y - rt * 1.9, o + 1.0, '#ffd98a', watt, .4)


def linse(x, y, z=0, an=True, h=1.5, watt=170):
    """Grosse Fresnel-Linse auf Sockel."""
    messing = metall('#d9a540', .28); dreh(x, y, z, [(.52, 0), (.50, .10), (.30, .22), (.26, .52), (.44, .62), (.46, .72), (0, .72)], matt('#2f6f6a', .45), 32); zyl(x, y, z + .70, .52, .06, messing, seg=36)
    rr = lambda k: .28 + .30 * max(0, 1 - (k * 2 - 1) ** 2) ** .7; n = 9                 # Tonnenform, Korb und Glas nutzen dieselbe Kurve
    for i in range(n):
        q = [((rr(k) - .022 - (.028 if e else 0)) , h * k) for k, e in (((i + 0) / n, 1), ((i + .22) / n, 0), ((i + .5) / n, 0), ((i + .78) / n, 0), ((i + 1) / n, 1))]; mitte = 1 - abs((i + .5) / n * 2 - 1)
        dreh(x, y, z + .76, q, leucht(('#ffe7a4', '#ffd070')[i % 2], 1.15 + 1.5 * mitte) if an else matt(('#a9cfd8', '#8fbccb')[i % 2], .12, 0), 48)
    [zyl(x, y, z + .76 + h * k - .013, rr(k) + .012, .026, messing, seg=48) for k in (.01, .335, .667, .99)]
    [rohr([(x + math.cos(a) * (rr(k) + .012), y + math.sin(a) * (rr(k) + .012), z + .76 + h * k) for k in [j / 20 for j in range(21)]], .018, messing) for a in [math.radians(20 + 60 * i) for i in range(6)]]; dreh(x, y, z + .76 + h, [(.30, 0), (.32, .05), (.10, .20), (0, .22)], messing, 28)
    if an: lampe(x, y - .85, z + 1.5, '#ffd27a', watt, .3); lampe(x, y + .9, z + 1.5, '#ffd27a', watt * .5, .3)


def laterne_innen(an=True, r=2.6, h=2.9, nacht=False, see=True, welle=.10):
    """Raum oben im Turm: Linse in der Mitte (0, 0), rundum Fenster, Meer tief unten. Kamera bei y < 0."""
    kasten(0, -1.0, -.12, 9, 9, .12, dielen('#9a6a42', '#7f5433'), 0); br = 24; pf = matt('#f1e9da', .55, 0); un = putz('#c9402f', .05); see_f = ('#1f2f78', '#5a6fc0') if nacht else ('#2f7fb0', '#8fd0e4')
    for i in range(br):
        a = math.radians(-20 + 220 * (i + .5) / br); bb = 2 * r * math.sin(math.radians(110 / br)) + .02
        with ort(math.cos(a) * r, math.sin(a) * r, 0, math.degrees(a) - 90): kasten(0, 0, 0, bb, .12, .78, un, 0); kasten(0, -.02, .76, bb + .02, .22, .06, pf, .012); kasten(0, 0, h - .34, bb, .12, .34, un, 0); kasten(0, -.02, h - .38, bb + .02, .18, .05, pf, .01); (i % 2 == 0) and kasten(-bb / 2, 0, .78, .06, .09, h - 1.1, pf, .01)
    kasten(0, 0, h, 9, 9, .1, matt('#8a2f2a', .8), 0).visible_shadow = False
    if see: meer(-9.5, welle * 1.6, *see_f, y0=6, y1=260, b=220, seed=3)
    linse(0, .35, 0, an)


def rettungsring(x, y, z, r=.27, rot=0):
    with ort(x, y, z, rot):
        for i in range(8): a0 = math.pi / 4 * i; rohr([(math.sin(a0 + k * math.pi / 28) * r, 0, math.cos(a0 + k * math.pi / 28) * r) for k in range(8)], .068, matt('#e0402f' if i % 2 else '#fbf6ea', .6), 14)


def fass(x, y, z=0, r=.27, h=.68, farbe='#a8693a'): dreh(x, y, z, [(r * .82, 0), (r, h * .5), (r * .82, h), (0, h)], holz(farbe, 'z'), 28); [zyl(x, y, z + h * k - .02, r * f + .006, .045, metall('#5a5f70', .4), seg=30) for k, f in ((.14, .90), (.86, .90), (.38, .985), (.62, .985))]


def konserven(x, y, z=0, n=3, seed=1):
    R = random.Random(seed); F = ('#d9382e', '#2f7f9a', '#e9b23a', '#4f9a5a')
    for s in range(n):
        for i in range(n - s): q = x + (i - (n - s - 1) / 2) * .135; zyl(q, y, z + s * .15, .060, .148, metall('#c3c8d4', .35), seg=20, rund=.006); zyl(q, y, z + s * .15 + .022, .0615, .10, matt(F[(i + s * 2 + seed) % 4], .5), seg=20, rund=.002)


def ofen(x, y, z=0, an=True):
    m = matt('#3a3850', .5); zyl(x, y, z + .12, .30, .62, m, seg=30, rund=.05); [kasten(x + a * .2, y + b * .2, z, .06, .06, .14, m) for a in (-1, 1) for b in (-1, 1)]; zyl(x, y, z + .74, .34, .05, m, seg=30, rund=.02); rohr([(x, y, z + .76), (x, y, z + 2.05), (x, y + .5, z + 2.3)], .065, m, 14); kasten(x, y - .30, z + .24, .28, .06, .26, matt('#2a2840'), .02); kasten(x, y - .335, z + .29, .19, .02, .15, leucht('#ff8a3a', 4.) if an else matt('#1a1830'), .01); an and lampe(x, y - .55, z + .4, '#ff8a3a', 9, .1)


def stube(nacht=False, bett_=True):
    """Kleines Zimmer im Turm: Bett, Ofen, rundes Fenster, Tisch. Rueckwand y = 0."""
    import raeume as RA, moebel as M
    RA.raum(5.0, 4.0, 2.75, '#3f7f8a', '#efe2c4', dielen('#b07a48', '#96623a'), fenster_links=(-1.4, 1.0, .9, 1.0), muster='streifen', muster_farbe='#d9c398')
    m = metall('#c9963a', .3); rohr([(.15 + math.cos(a) * .46, -.05, 1.72 + math.sin(a) * .46) for a in [2 * math.pi * i / 40 for i in range(40)]], .065, m, 14, True); zyl(.15, -.012, 1.72, .44, .02, leucht('#9fd8f2', 1.3) if not nacht else leucht('#26307a', .8), rot=(90, 0, 0), seg=40, mitte=True); kugel(.02, -.03, 1.60, .20, matt('#ffffff' if not nacht else '#5a64b0', .9), (1.4, .1, .6), 2); [kasten(.15, -.05, 1.30, .03, .03, .86, m), kasten(.15, -.05, 1.705, .86, .03, .03, m)]
    bett_ and M.bett(1.72, -1.02, 0, 1.05, 1.9, 0, '#8a5530', '#c8402e', 'keine'); ofen(-1.0, -.45); rettungsring(1.75, -.10, 1.80); M.regal(-2.05, -.18, 1.15, .8, .85, .26, 0, '#8a5530', 2); konserven(-1.95, -.28, 0, 4, 2); fass(-2.1, -1.15); M.lampe_decke(.1, -1.5, 2.75, nacht, '#2f6f8a'); M.teppich(-.1, -1.75, 0, 2.0, 1.2, '#2f6f8a', '#f0e2c0')


def schiff(x=0, y=0, z=0, rot=0, farbe='#2f5f9a', L=9., licht_=True, deck=True):
    """Kleiner Frachter, Bug zeigt nach +x."""
    with ort(x, y, z, rot):
        w = L / 2; B = 2.5; rumpf_ = [(-w, .15), (-w * 1.02, 1.75), (w * .74, 1.75), (w * 1.05, 2.25), (w * .80, .15)]; prisma(rumpf_, B, matt(farbe, .45), 0, -B / 2, 0, r=.22); prisma([(-w * .985, 0), (-w * 1.0, .42), (w * .87, .42), (w * .79, 0)], B * 1.004, matt('#c8402e', .5), 0, -B / 2 * 1.004, 0, r=.05); kasten(-.12, 0, 1.70, L * .93, B * 1.02, .10, matt('#fbf4e4', .5), .03); deck and kasten(-.15, 0, 1.79, L * .86, B * .86, .02, holz('#b9793e', 'x'), 0)
        hc = matt('#fbf4e4', .5); kasten(-w * .52, 0, 1.78, 2.5, 1.9, 1.35, hc, .08); kasten(-w * .50, 0, 3.10, 1.9, 1.7, .95, hc, .07); kasten(-w * .50, 0, 4.03, 2.2, 1.95, .12, matt('#c8402e', .5), .04); fl = leucht('#ffd98a', 3.4) if licht_ else glas('#3a4f78'); [kasten(-w * .50 + k * .56, .86 * u, 3.36, .42, .06, .46, fl, .03) for k in (-1, 0, 1) for u in (-1, 1)]; [zyl(-w * .52 + k * .6, .94 * u, 2.42, .17, .06, fl, rot=(90, 0, 0), seg=24, mitte=True) for k in (-1, 0, 1) for u in (-1, 1)]
        zyl(-w * .82, 0, 1.8, .34, 2.1, matt('#c8402e', .5), seg=26); zyl(-w * .82, 0, 3.35, .352, .38, matt('#fbf4e4', .5), seg=26); [kasten(k, 0, 1.78, 1.05, 1.5, .62, matt(c, .6), .03) for k, c in ((w * .02, '#e08a3a'), (w * .30, '#3f8f7a'))]; zyl(w * .62, 0, 1.8, .06, 2.5, holz('#8a5530', 'z')); kugel(w * .62, 0, 4.32, .13, leucht('#ff7a5a', 6.) if licht_ else matt('#c8402e')); rohr([(w * .62, 0, 4.2), (w * 1.0, 0, 2.3)], .02, matt('#3a3448')); rohr([(w * .62, 0, 4.2), (-w * .25, 0, 4.1)], .02, matt('#3a3448'))


def deck(nacht=False, farbe='#2f5f9a'):
    """An Deck: Reling vorn und hinten, Steuerhaus links, offene See. Boden z = 0."""
    kasten(0, .4, -.12, 13, 4.8, .12, dielen('#b9834e', '#a26f3f', quer=True), 0); w = matt('#fbf4e4', .5); zaun_y = 2.7; [zyl(x, zaun_y, 0, .035, 1.0, w, seg=12) for x in [-6 + .85 * i for i in range(15)]]; [rohr([(-6.3, zaun_y, k), (6.3, zaun_y, k)], .032, w) for k in (.38, .70, 1.0)]; kasten(0, zaun_y + .05, -.05, 13, .1, .22, matt(farbe, .5), .03)
    hc = matt('#fbf4e4', .5); kasten(-4.0, 1.5, 0, 2.6, 2.0, 2.75, hc, .06); kasten(-4.0, 1.4, 2.72, 3.0, 2.5, .14, matt('#c8402e', .5), .05); [zyl(-4.4 + k * .9, .48, 1.62, .25, .08, metall('#c9963a', .3), rot=(90, 0, 0), seg=30, mitte=True) or zyl(-4.4 + k * .9, .44, 1.62, .19, .06, leucht('#ffd98a', 1.6) if nacht else glas('#3a4f78'), rot=(90, 0, 0), seg=30, mitte=True) for k in (0, 1)]
    rettungsring(2.7, 2.62, .66); fass(3.75, 2.0); fass(4.35, 1.75, 0, .27, .68, '#8a5a3a'); [rohr([(2.0 + math.cos(a) * r_, 1.95 + math.sin(a) * r_, .05 + .05 * i) for a in [2 * math.pi * k / 26 for k in range(26)]], .035, matt('#d9b67a', .9, .1), 10, True) for i, r_ in enumerate((.30, .29, .27))]


def liegestuhl(x, y, z=0, rot=0, c1='#e0402f', c2='#fbf4e4'):
    with ort(x, y, z, rot):
        h = holz('#c9965c', 'x'); st = [(.62, .30), (.20, .22), (-.18, .30), (-.62, .92)]; [rohr([(a, u * .27, b) for a, b in ((.72, .36), (-.72, 1.02))], .024, h) or rohr([(a, u * .27, b) for a, b in ((-.42, 0), (.40, .34))], .022, h) or rohr([(.55, u * .27, 0), (-.36, u * .27, .68)], .022, h) for u in (-1, 1)]
        for i in range(5):
            y0 = -.23 + i * .092
            for (a, b), (c, d) in zip(st, st[1:]): prisma([(a, b), (c, d), (c, d + .018), (a, b + .018)], .092, stoff(c1 if i % 2 == 0 else c2), 0, y0, 0, r=.002)

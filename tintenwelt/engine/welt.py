"""Die 3D-Welt (Blender als Python-Modul). Meter; x rechts, y in die Tiefe, z hoch. Die Kamera schaut nach +y.
Bausteine mit runden Kanten, Materialien, Licht nach Stimmung, Ausgabe einer Platte (A = mit Hauptlicht, B = ohne, Tiefe, Schattenkarte)."""
import bpy, bmesh, math, os, random, sys, json, hashlib, contextlib, tempfile
import numpy as np
from mathutils import Matrix, Vector

TMP = os.environ.get('TINTE_TMP') or os.path.join(tempfile.gettempdir(), 'tintenwelt'); os.makedirs(TMP, exist_ok=True)
S = {}                                                                      # Zustand der Szene
_mat, _mesh, _img = {}, {}, {}
STAPEL = [Matrix.Identity(4)]


def neu():
    bpy.ops.wm.read_factory_settings(use_empty=True); _mat.clear(); _mesh.clear(); _img.clear(); STAPEL[:] = [Matrix.Identity(4)]; S.clear(); S.update(lampen=[], himmel=True)
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 3; c.transparent_max_bounces = 6; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; c.use_adaptive_sampling = True; c.adaptive_threshold = .05; c.adaptive_min_samples = 10; s.render.threads_mode = 'AUTO'
    s.render.use_persistent_data = True; s.view_settings.view_transform = 'Raw'; return s


@contextlib.contextmanager
def ort(x=0, y=0, z=0, rot=0, s=1, rx=0, ry=0):
    """Alles darin steht relativ zu diesem Punkt. rot = Grad um die Hochachse."""
    m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Rotation(math.radians(rx), 4, 'X') @ Matrix.Rotation(math.radians(ry), 4, 'Y') @ (Matrix.Diagonal((s, s, s, 1)) if not isinstance(s, (tuple, list)) else Matrix.Diagonal((*s, 1)))
    STAPEL.append(STAPEL[-1] @ m)
    try: yield
    finally: STAPEL.pop()


def welt_punkt(x, y, z): return tuple(STAPEL[-1] @ Vector((x, y, z)))


# ---------------------------------------------------------------- Farben und Materialien
def lin(c, f=1.):
    if isinstance(c, str):
        h = c.lstrip('#'); h = ''.join(q * 2 for q in h) if len(h) == 3 else h; c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) * f for x in c[:3])


def _neu_mat(key, bau):
    if key in _mat: return _mat[key]
    m = bpy.data.materials.new(str(key)[:60]); m.use_nodes = True; nt = m.node_tree; b = nt.nodes.get('Principled BSDF') or nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Specular IOR Level'].default_value = .3; bau(nt, b); _mat[key] = m; return m


def N(nt, art, **k):
    n = nt.nodes.new('ShaderNode' + art); inp = k.pop('inp', {})
    for a, v in k.items(): setattr(n, a, v)
    for a, v in inp.items(): n.inputs[a].default_value = v
    return n


def _objkoord(nt, s=1., v=None):
    t = N(nt, 'TexCoord'); m = N(nt, 'Mapping'); m.inputs['Scale'].default_value = v or (s, s, s); nt.links.new(t.outputs['Object'], m.inputs['Vector']); return m.outputs['Vector']


def _variation(nt, farbe_out, v, amt, scale):
    """Leise Helligkeitswolken: grosse Flaechen sind nie ganz tot, aber auch nie koernig."""
    n = N(nt, 'TexNoise', inp={'Scale': scale, 'Detail': 2.}); nt.links.new(v, n.inputs['Vector']); r = N(nt, 'MapRange', inp={'From Min': .3, 'From Max': .7, 'To Min': 1 - amt, 'To Max': 1 + amt * .6}); nt.links.new(n.outputs['Fac' if 'Fac' in n.outputs else 0], r.inputs['Value'])
    m = N(nt, 'Mix', data_type='RGBA', blend_type='MULTIPLY'); m.inputs[0].default_value = 1.; nt.links.new(farbe_out, m.inputs[6]); nt.links.new(r.outputs[0], m.inputs[7]); return m.outputs[2]


def _bump(nt, b, wert, staerke, abstand=.02):
    q = N(nt, 'Bump', inp={'Strength': staerke, 'Distance': abstand}); nt.links.new(wert, q.inputs['Height']); nt.links.new(q.outputs[0], b.inputs['Normal'])


def matt(c, r=.8, var=.05, scale=1.3, metall=0., glanz=.3):
    """Lack, Kunststoff, Putz glatt."""
    def bau(nt, b):
        b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = metall; b.inputs['Specular IOR Level'].default_value = glanz; f = N(nt, 'RGB'); f.outputs[0].default_value = (*lin(c), 1)
        nt.links.new(_variation(nt, f.outputs[0], _objkoord(nt), var, scale) if var else f.outputs[0], b.inputs['Base Color'])
    return _neu_mat(('matt', c, r, var, scale, metall, glanz), bau)


def lack(c, r=.28): return matt(c, r, 0, glanz=.55)
def metall(c='#8a8f9c', r=.35): return matt(c, r, 0, metall=.75)


def putz(c, var=.07):
    def bau(nt, b):
        b.inputs['Roughness'].default_value = .92; v = _objkoord(nt); f = N(nt, 'RGB'); f.outputs[0].default_value = (*lin(c), 1); nt.links.new(_variation(nt, _variation(nt, f.outputs[0], v, var, .7), v, .025, 9), b.inputs['Base Color'])
        n = N(nt, 'TexNoise', inp={'Scale': 38., 'Detail': 2.}); nt.links.new(v, n.inputs['Vector']); _bump(nt, b, n.outputs[0], .10, .02)
    return _neu_mat(('putz', c, var), bau)


def holz(c='#a8693a', lang='x', kontrast=.16, r=.6, scale=1.):
    """Bretter: lange weiche Maserung in Richtung lang."""
    def bau(nt, b):
        b.inputs['Roughness'].default_value = r; k = {'x': (.55, 6, 6), 'y': (6, .55, 6), 'z': (6, 6, .55)}[lang]; v = _objkoord(nt, v=tuple(q * scale for q in k)); n = N(nt, 'TexNoise', inp={'Scale': 2.2, 'Detail': 3., 'Distortion': .7}); nt.links.new(v, n.inputs['Vector'])
        rr = N(nt, 'ValToRGB'); e = rr.color_ramp.elements; l = lin(c); e[0].position, e[1].position = .32, .68; e[0].color = (*[q * (1 - kontrast * 1.4) for q in l], 1); e[1].color = (*[min(1, q * (1 + kontrast)) for q in l], 1); nt.links.new(n.outputs[0], rr.inputs[0])
        oi = N(nt, 'ObjectInfo'); mr = N(nt, 'MapRange', inp={'To Min': .86, 'To Max': 1.1}); nt.links.new(oi.outputs['Random'], mr.inputs['Value']); m = N(nt, 'Mix', data_type='RGBA', blend_type='MULTIPLY'); m.inputs[0].default_value = 1; nt.links.new(rr.outputs[0], m.inputs[6]); nt.links.new(mr.outputs[0], m.inputs[7]); nt.links.new(m.outputs[2], b.inputs['Base Color']); _bump(nt, b, n.outputs[0], .06, .01)
    return _neu_mat(('holz', c, lang, kontrast, r, scale), bau)


def ziegel(c1, c2, fuge='#cfc6b4', w=.5, h=.25, dicke=.03, r=.85, ebene='xz', versatz=.5, bump=.5, glatt=.12, var=.05):
    """Mauer, Dielen, Pflaster, Fliesen: Rechteckmuster in Metern."""
    def bau(nt, b):
        b.inputs['Roughness'].default_value = r; t = N(nt, 'TexCoord'); sp = N(nt, 'SeparateXYZ'); co = N(nt, 'CombineXYZ'); nt.links.new(t.outputs['Object'], sp.inputs[0]); a, e = {'xz': ('X', 'Z'), 'xy': ('X', 'Y'), 'yx': ('Y', 'X'), 'yz': ('Y', 'Z')}[ebene]
        if ebene in ('xz',): su = N(nt, 'Math', operation='ADD'); nt.links.new(sp.outputs['X'], su.inputs[0]); nt.links.new(sp.outputs['Y'], su.inputs[1]); nt.links.new(su.outputs[0], co.inputs[0])   # laeuft um die Ecke
        else: nt.links.new(sp.outputs[a], co.inputs[0])
        nt.links.new(sp.outputs[e], co.inputs[1]); q = N(nt, 'TexBrick', inp={'Scale': 1., 'Mortar Size': dicke / 2, 'Mortar Smooth': glatt, 'Bias': 0., 'Brick Width': w, 'Row Height': h}); q.offset = versatz; q.inputs['Color1'].default_value = (*lin(c1), 1); q.inputs['Color2'].default_value = (*lin(c2), 1); q.inputs['Mortar'].default_value = (*lin(fuge), 1); nt.links.new(co.outputs[0], q.inputs['Vector'])
        nt.links.new(_variation(nt, q.outputs['Color'], t.outputs['Object'], var, 2.2), b.inputs['Base Color']); inv = N(nt, 'Math', operation='SUBTRACT'); inv.inputs[0].default_value = 1; nt.links.new(q.outputs[1], inv.inputs[1]); _bump(nt, b, inv.outputs[0], bump, .02)
    return _neu_mat(('ziegel', c1, c2, fuge, w, h, dicke, r, ebene, versatz, bump, var), bau)


def dielen(c1='#a86a35', c2='#8f5528', fuge='#4a2a14', l=1.3, b=.16, r=.42, quer=True): return ziegel(c1, c2, fuge, l, b, .010, r, 'xy' if quer else 'yx', .37, .15, .05, .10)


def karo(c1, c2, s=.4, r=.35, fuge=True):
    def bau(nt, b):
        b.inputs['Roughness'].default_value = r; v = _objkoord(nt, 1 / s); q = N(nt, 'TexChecker', inp={'Scale': 1.}); q.inputs['Color1'].default_value = (*lin(c1), 1); q.inputs['Color2'].default_value = (*lin(c2), 1); mv = N(nt, 'Mapping'); mv.inputs['Location'].default_value = (.001, .001, .5); nt.links.new(v, mv.inputs[0]); nt.links.new(mv.outputs[0], q.inputs['Vector']); f = _variation(nt, q.outputs[0], v, .06, .5)
        if fuge:
            k = N(nt, 'TexBrick', inp={'Scale': 1., 'Mortar Size': .012, 'Mortar Smooth': .1, 'Brick Width': 1., 'Row Height': 1.}); k.offset = 0; k.inputs['Color1'].default_value = k.inputs['Color2'].default_value = (1, 1, 1, 1); k.inputs['Mortar'].default_value = (.45, .42, .42, 1); nt.links.new(v, k.inputs['Vector']); m = N(nt, 'Mix', data_type='RGBA', blend_type='MULTIPLY'); m.inputs[0].default_value = 1; nt.links.new(f, m.inputs[6]); nt.links.new(k.outputs[0], m.inputs[7]); f = m.outputs[2]
        nt.links.new(f, b.inputs['Base Color'])
    return _neu_mat(('karo', c1, c2, s, r, fuge), bau)


def bruchstein(c='#b9a27e', fuge='#8d7a60', s=2.6, ebene='xz', bump=.8, var=.2):
    """Unregelmaessige Steine mit dunkler Fuge: Sockel, Brunnen, Gartenweg."""
    def bau(nt, b):
        b.inputs['Roughness'].default_value = .9; v = _objkoord(nt, v={'xz': (s, s, s * 1.5), 'xy': (s, s, .01)}[ebene]); e = N(nt, 'TexVoronoi', feature='DISTANCE_TO_EDGE', inp={'Randomness': .75}); z = N(nt, 'TexVoronoi', inp={'Randomness': .75}); nt.links.new(v, e.inputs['Vector']); nt.links.new(v, z.inputs['Vector'])
        r = N(nt, 'ValToRGB'); r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .03, .085; nt.links.new(e.outputs['Distance'], r.inputs[0]); h = N(nt, 'SeparateColor'); nt.links.new(z.outputs['Color'], h.inputs[0]); mr = N(nt, 'MapRange', inp={'To Min': 1 - var, 'To Max': 1 + var * .7}); nt.links.new(h.outputs[0], mr.inputs['Value'])
        st = N(nt, 'Mix', data_type='RGBA', blend_type='MULTIPLY'); st.inputs[0].default_value = 1; st.inputs[6].default_value = (*lin(c), 1); nt.links.new(mr.outputs[0], st.inputs[7]); m = N(nt, 'Mix', data_type='RGBA'); m.inputs[6].default_value = (*lin(fuge), 1); nt.links.new(r.outputs[0], m.inputs[0]); nt.links.new(st.outputs[2], m.inputs[7]); nt.links.new(m.outputs[2], b.inputs['Base Color']); _bump(nt, b, r.outputs[0], bump, .03)
    return _neu_mat(('bruch', c, fuge, s, ebene, bump, var), bau)


def gras(c='#6fae35', c2='#4f8f28', scale=.55):
    def bau(nt, b):
        b.inputs['Roughness'].default_value = .95; v = _objkoord(nt); n = N(nt, 'TexNoise', inp={'Scale': scale * 2, 'Detail': 4.}); f = N(nt, 'TexNoise', inp={'Scale': 26., 'Detail': 3.}); nt.links.new(v, n.inputs['Vector']); nt.links.new(v, f.inputs['Vector']); a = N(nt, 'Math', operation='MULTIPLY_ADD'); a.inputs[1].default_value = .35; nt.links.new(f.outputs[0], a.inputs[0]); q = N(nt, 'Math', operation='MULTIPLY'); q.inputs[1].default_value = .65; nt.links.new(n.outputs[0], q.inputs[0]); nt.links.new(q.outputs[0], a.inputs[2])
        r = N(nt, 'ValToRGB'); e = r.color_ramp.elements; e[0].position, e[1].position = .38, .62; e[0].color = (*lin(c2), 1); e[1].color = (*lin(c), 1); nt.links.new(a.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Base Color']); _bump(nt, b, f.outputs[0], .35, .04)
    return _neu_mat(('gras', c, c2, scale), bau)


def laub(c='#5c9a34'):
    def bau(nt, b):
        b.inputs['Roughness'].default_value = .8; v = _objkoord(nt, 9.); z = N(nt, 'TexVoronoi', inp={'Randomness': 1.}); nt.links.new(v, z.inputs['Vector']); h = N(nt, 'SeparateColor'); nt.links.new(z.outputs['Color'], h.inputs[0]); r = N(nt, 'ValToRGB'); e = r.color_ramp.elements; l = lin(c); e[0].color = (*[q * .62 for q in l], 1); e[1].color = (*[min(1, q * 1.38) for q in l], 1); nt.links.new(h.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Base Color']); _bump(nt, b, z.outputs['Distance'], .8, .06)
    return _neu_mat(('laub', c), bau)


def stoff(c, r=.95):
    def bau(nt, b):
        b.inputs['Roughness'].default_value = r; v = _objkoord(nt); f = N(nt, 'RGB'); f.outputs[0].default_value = (*lin(c), 1); nt.links.new(_variation(nt, f.outputs[0], v, .08, 3.), b.inputs['Base Color']); b.inputs['Sheen Weight'].default_value = .25
    return _neu_mat(('stoff', c, r), bau)


def leucht(c, staerke=3.):
    def bau(nt, b):
        b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Emission Color'].default_value = (*lin(c), 1); b.inputs['Emission Strength'].default_value = staerke
    return _neu_mat(('leucht', c, staerke), bau)


def glas(c='#3a4f78', streifen=True, licht=None):
    """Fensterscheibe wie im Vorbild: dunkle Flaeche mit hellen schraegen Streifen. licht = Farbe, wenn drinnen Licht brennt."""
    def bau(nt, b):
        b.inputs['Roughness'].default_value = .12; b.inputs['Specular IOR Level'].default_value = .5; t = N(nt, 'TexCoord'); w = N(nt, 'TexWave', wave_type='BANDS', bands_direction='DIAGONAL', inp={'Scale': .85, 'Distortion': 0.}); nt.links.new(t.outputs['Object'], w.inputs['Vector']); r = N(nt, 'ValToRGB'); e = r.color_ramp.elements; e[0].position, e[1].position = .72, .76; l = lin(c); e[0].color = (*l, 1); e[1].color = (*[q * .75 + .10 for q in l], 1) if streifen else (*l, 1); nt.links.new(w.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Base Color'])
        if licht: b.inputs['Emission Color'].default_value = (*lin(licht), 1); b.inputs['Emission Strength'].default_value = 1.5
    return _neu_mat(('glas', c, streifen, licht), bau)


def klarglas():
    def bau(nt, b): b.inputs['Base Color'].default_value = (.9, .96, 1, 1); b.inputs['Alpha'].default_value = .16; b.inputs['Roughness'].default_value = .05
    return _neu_mat('klarglas', bau)


def wasser(c='#2f8fb0', wellen=6.):
    def bau(nt, b):
        b.inputs['Base Color'].default_value = (*lin(c), 1); b.inputs['Roughness'].default_value = .08; b.inputs['Specular IOR Level'].default_value = .7; v = _objkoord(nt, v=(1, 2.2, 1)); n = N(nt, 'TexNoise', inp={'Scale': wellen, 'Detail': 2.}); nt.links.new(v, n.inputs['Vector']); _bump(nt, b, n.outputs[0], .35, .08)
    return _neu_mat(('wasser', c, wellen), bau)


def bild(name, b_px, h_px, malen, r=.8, leuchtet=0., alpha=False):
    """Material aus einer mit skia gemalten Flaeche: Plakat, Schild, Tapete, Teppich, Bildschirm. malen(g, b_px, h_px)."""
    import skia
    key = ('bild', name)
    if key in _mat: return _mat[key]
    sf = skia.Surface.MakeRasterN32Premul(b_px, h_px); g = sf.getCanvas(); alpha or g.clear(skia.ColorWHITE); malen(g, b_px, h_px); p = os.path.join(TMP, 'tex_%s_%d.png' % (hashlib.md5(str(name).encode()).hexdigest()[:12], os.getpid())); sf.makeImageSnapshot().save(p, skia.kPNG)
    def bau(nt, b):
        b.inputs['Roughness'].default_value = r; im = bpy.data.images.load(p); t = N(nt, 'TexImage', image=im, extension='REPEAT'); uv = N(nt, 'UVMap'); nt.links.new(uv.outputs[0], t.inputs['Vector']); nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
        if leuchtet: nt.links.new(t.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = leuchtet
        if alpha: nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
    return _neu_mat(key, bau)


# ---------------------------------------------------------------- Formen
def _setze(me, mat, x=0, y=0, z=0, rot=(0, 0, 0), s=(1, 1, 1), name='o'):
    o = bpy.data.objects.new(name, me); R = Matrix.Rotation(math.radians(rot[2]), 4, 'Z') @ Matrix.Rotation(math.radians(rot[1]), 4, 'Y') @ Matrix.Rotation(math.radians(rot[0]), 4, 'X')
    o.matrix_world = STAPEL[-1] @ Matrix.Translation((x, y, z)) @ R @ Matrix.Diagonal((*s, 1)); bpy.context.scene.collection.objects.link(o)
    if mat is not None:
        if len(me.materials) == 0: me.materials.append(None)
        o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = mat
    return o


def _glatt(me, winkel=35):
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    try: me.set_sharp_from_angle(angle=math.radians(winkel))
    except Exception: pass
    return me


def _aus_bm(bm, name, winkel=35): me = bpy.data.meshes.new(name); bm.normal_update(); bm.to_mesh(me); bm.free(); return _glatt(me, winkel)


def kasten(x, y, z, b, t, h, mat, r=.02, rot=(0, 0, 0), seg=2, name='kasten'):
    """Quader. x,y = Mitte, z = Unterkante. b Breite, t Tiefe, h Hoehe, r = Rundung der Kanten."""
    r = min(r, min(b, t, h) * .45); k = ('k', round(b, 4), round(t, 4), round(h, 4), round(r, 4), seg)
    if k not in _mesh:
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); [setattr(v, 'co', Vector((v.co.x * b, v.co.y * t, v.co.z * h))) for v in bm.verts]
        if r > .0005: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=r, segments=seg, profile=.5, affect='EDGES')
        _mesh[k] = _aus_bm(bm, 'k')
    return _setze(_mesh[k], mat, x, y, z + h / 2, rot, name=name)


def flaeche(x, y, z, b, h, mat, rot=(90, 0, 0), wh=(1, 1)):
    """Bildflaeche mit UV. rot (90,0,0) = steht und schaut zur Kamera, (0,0,0) = liegt. x,y,z = Mitte. wh = Wiederholungen des Bildes."""
    k = ('f', round(b, 4), round(h, 4), wh)
    if k not in _mesh:
        bm = bmesh.new(); vs = [bm.verts.new(p) for p in ((-b / 2, -h / 2, 0), (b / 2, -h / 2, 0), (b / 2, h / 2, 0), (-b / 2, h / 2, 0))]; f = bm.faces.new(vs); uv = bm.loops.layers.uv.new('UVMap')
        for l, q in zip(f.loops, ((0, 0), (wh[0], 0), (wh[0], wh[1]), (0, wh[1]))): l[uv].uv = q
        _mesh[k] = _aus_bm(bm, 'f')
    return _setze(_mesh[k], mat, x, y, z, rot)


def zyl(x, y, z, r, h, mat, r2=None, seg=28, rund=.012, rot=(0, 0, 0), mitte=False):
    """Zylinder oder Kegelstumpf, z = Unterkante."""
    r2 = r if r2 is None else r2; profil = [(0, 0)]; q = min(rund, h * .4, r * .5 if r else 1, r2 * .5 if r2 else 1)
    if q > .001: profil += [(max(r - q, 0), 0), (r, q), (r2, h - q), (max(r2 - q, 0), h)]
    else: profil += [(r, 0), (r2, h)]
    return dreh(x, y, z - (h / 2 if mitte else 0), profil + [(0, h)], mat, seg, rot)


def dreh(x, y, z, profil, mat, seg=28, rot=(0, 0, 0)):
    """Drehkoerper aus (Radius, Hoehe)-Punkten: Vase, Lampe, Topf, Glocke."""
    k = ('d', tuple((round(a, 4), round(b, 4)) for a, b in profil), seg)
    if k not in _mesh:
        bm = bmesh.new(); ringe = []
        for r, h in profil: ringe.append([bm.verts.new((0, 0, h))] if r < 1e-5 else [bm.verts.new((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), h)) for i in range(seg)])
        for a, b in zip(ringe, ringe[1:]):
            for i in range(seg):
                j = (i + 1) % seg; v = [a[i % len(a)], a[j % len(a)], b[j % len(b)], b[i % len(b)]]; v = list(dict.fromkeys(v))
                if len(v) > 2:
                    try: bm.faces.new(v)
                    except ValueError: pass
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); _mesh[k] = _aus_bm(bm, 'd', 40)
    return _setze(_mesh[k], mat, x, y, z, rot)


def kugel(x, y, z, r, mat, s=(1, 1, 1), fein=3, beule=0., seed=0, rot=(0, 0, 0)):
    """Kugel, z = Mitte. beule > 0 = buschige Oberflaeche."""
    k = ('u', fein, round(beule, 3), seed)
    if k not in _mesh:
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=fein, radius=1)
        if beule:
            from mathutils import noise
            for v in bm.verts: n = noise.noise(v.co * 4.5 + Vector((seed, 0, 0))) + .6 * noise.noise(v.co * 11 + Vector((0, seed, 0))); v.co *= 1 + beule * n
        _mesh[k] = _aus_bm(bm, 'u', 60)
    return _setze(_mesh[k], mat, x, y, z, rot, (r * s[0], r * s[1], r * s[2]))


def rohr(pts, r, mat, seg=10, zu=False):
    """Rohr oder Kabel durch 3D-Punkte."""
    cu = bpy.data.curves.new('r', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = max(1, seg // 4); cu.use_fill_caps = True; sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1); sp.use_cyclic_u = zu
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    o = bpy.data.objects.new('rohr', cu); o.matrix_world = STAPEL[-1]; bpy.context.scene.collection.objects.link(o); cu.materials.append(mat); sp.use_smooth = True; return o


def prisma(umriss, dicke, mat, x=0, y=0, z=0, rot=(0, 0, 0), r=.01, ebene='xz'):
    """Umriss (Punkte) mit Dicke. ebene 'xz' = stehende Scheibe, Dicke geht nach hinten; 'xy' = liegend, Dicke nach oben."""
    k = ('p', tuple((round(a, 4), round(b, 4)) for a, b in umriss), round(dicke, 4), round(r, 4), ebene)
    if k not in _mesh:
        bm = bmesh.new(); V = lambda a, b, d: (a, d, b) if ebene == 'xz' else (a, b, d); u = [bm.verts.new(V(a, b, 0)) for a, b in umriss]; o = [bm.verts.new(V(a, b, dicke)) for a, b in umriss]; bm.faces.new(u); bm.faces.new(o[::-1]); n = len(u)
        for i in range(n): bm.faces.new((u[i], o[i], o[(i + 1) % n], u[(i + 1) % n]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if r > .0005: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=r, segments=2, profile=.5, affect='EDGES', clamp_overlap=True)
        _mesh[k] = _aus_bm(bm, 'p')
    return _setze(_mesh[k], mat, x, y, z, rot)


def viele(orte, fn):
    """fn zeichnet ein Ding einmal um den Nullpunkt; danach stehen Kopien (gemeinsame Gitter) an allen Orten (x, y, z, rot, s)."""
    vor = set(bpy.data.objects); STAPEL.append(Matrix.Identity(4)); fn(); STAPEL.pop(); teile = [o for o in bpy.data.objects if o not in vor]; col = bpy.context.scene.collection
    for q in orte:
        x, y, z, rot, s = (list(q) + [0, 0, 0, 0, 1][len(q):])[:5]; M = STAPEL[-1] @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Diagonal((s, s, s, 1))
        for o in teile: c = o.copy(); c.matrix_world = M @ o.matrix_world; col.objects.link(c)
    for o in teile: bpy.data.objects.remove(o)


# ---------------------------------------------------------------- Licht
def lampe(x, y, z, farbe='#ffb765', watt=60, r=.12, zeigen=None):
    """Punktlicht. Kommt auch in die Liste fuer das Licht auf den Figuren."""
    l = bpy.data.lights.new('l', 'POINT'); l.energy = watt; l.color = lin(farbe); l.shadow_soft_size = r; o = bpy.data.objects.new('l', l); o.matrix_world = STAPEL[-1] @ Matrix.Translation((x, y, z)); bpy.context.scene.collection.objects.link(o)
    S['lampen'].append(dict(p=list(o.matrix_world.translation), farbe=farbe, watt=watt)); return o


def feld(x, y, z, b, h, watt, farbe='#ffffff', rot=(0, 0, 0)):
    """Grosse weiche Lichtflaeche. rot (0,0,0) leuchtet nach unten."""
    l = bpy.data.lights.new('f', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = b, h; l.energy = watt; l.color = lin(farbe); o = bpy.data.objects.new('f', l); R = Matrix.Rotation(math.radians(rot[2]), 4, 'Z') @ Matrix.Rotation(math.radians(rot[0]), 4, 'X') @ Matrix.Rotation(math.radians(rot[1]), 4, 'Y'); o.matrix_world = STAPEL[-1] @ Matrix.Translation((x, y, z)) @ R; o.visible_camera = False; bpy.context.scene.collection.objects.link(o); return o


# Stimmungen: Sonne (Hoehe, Seite in Grad: 0 = von hinten der Kamera, + = von rechts), Farben; fig_* = Farbe, die weisse Haut im Licht / im Schatten annimmt
STIMMUNG = {
    'tag':      dict(sonne=(42, -52), kraft=3.7, sonnenfarbe='#fff0d6', himmel=.62, himmelfarbe='#bcd3f5', oben='#3f8fe6', unten='#cfe7f7', fig='#ffffff', fig_s='#c3b2dc', vig=.24, dunst=('#d6e8f5', .010), kontrast=1.06, satt=1.08),
    'zimmer':   dict(sonne=(34, -48), kraft=5.2, sonnenfarbe='#ffe2b0', himmel=.95, himmelfarbe='#f1e4da', oben='#7fbdf0', unten='#e8f4fb', fig='#fffdfb', fig_s='#e6d8e8', vig=.32, dunst=None, kontrast=1.06, satt=1.08),
    'abend':    dict(sonne=(13, -62), kraft=4.6, sonnenfarbe='#ff9a4a', himmel=.42, himmelfarbe='#a58ad6', oben='#6a5bb8', unten='#ffb877', fig='#ffe9dc', fig_s='#b48fc4', vig=.30, dunst=('#f0a988', .014), kontrast=1.05, satt=1.10),
    'nacht':    dict(sonne=(48, 40), kraft=.75, sonnenfarbe='#8fa6ff', himmel=.36, himmelfarbe='#5660cc', oben='#0d1040', unten='#343a8c', fig='#bdaedf', fig_s='#7f78c4', vig=.36, dunst=('#2b2f78', .012), kontrast=1.05, satt=1.12, sterne=True),
    'lampe':    dict(sonne=(40, 30), kraft=.0, sonnenfarbe='#8fa6ff', himmel=.42, himmelfarbe='#a07fae', oben='#0d1040', unten='#2a2f78', fig='#ffe3c4', fig_s='#a584b8', vig=.38, dunst=None, kontrast=1.05, satt=1.08, sterne=True),
    'mond':     dict(sonne=(36, -50), kraft=1.6, sonnenfarbe='#90a8ff', himmel=.62, himmelfarbe='#5a5fce', oben='#0a0d38', unten='#2a3180', fig='#aaa6ea', fig_s='#716fc6', vig=.36, dunst=None, kontrast=1.04, satt=1.04, sterne=True),
    'regen':    dict(sonne=(60, 10), kraft=.45, sonnenfarbe='#dfe6f5', himmel=.62, himmelfarbe='#a9b2c9', oben='#6f7b93', unten='#a9b3c4', fig='#dcd6ec', fig_s='#aaa3cb', vig=.32, dunst=('#a3aabd', .024), kontrast=1.0, satt=.92),
    'wasser':   dict(sonne=(70, -20), kraft=2.0, sonnenfarbe='#bff6ff', himmel=.75, himmelfarbe='#3fb7c8', oben='#7fe9f0', unten='#1f7fa8', fig='#c4f0f7', fig_s='#7fb4d8', vig=.34, dunst=('#2c93b4', .07), kontrast=1.0, satt=1.05),
}


def licht(stimmung='tag', **k):
    m = dict(STIMMUNG[stimmung]); m.update(k); m['name'] = stimmung; S['stimmung'] = m; h, a = (math.radians(q) for q in m['sonne'])
    d = Vector((math.sin(a) * math.cos(h), -math.cos(a) * math.cos(h), math.sin(h)))          # Richtung ZUR Sonne
    S['zur_sonne'] = list(d); l = bpy.data.lights.new('sonne', 'SUN'); l.energy = m['kraft'] or 1e-6; l.color = lin(m['sonnenfarbe']); l.angle = math.radians(m.get('weich', 1.1)); o = bpy.data.objects.new('sonne', l); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); bpy.context.scene.collection.objects.link(o); S['sonne_obj'] = o
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (*lin(m['himmelfarbe']), 1); bg.inputs[1].default_value = m['himmel']; return m


# ---------------------------------------------------------------- Kamera und Platte
def kamera(pos, ziel, brennweite=None, fov=40, rolle=0):
    """fov = waagerechter Bildwinkel in Grad (Vorbild 35-45)."""
    c = bpy.data.cameras.new('c'); c.sensor_width = 36; c.clip_end = 3000; c.angle = math.radians(fov); o = bpy.data.objects.new('c', c); d = Vector(ziel) - Vector(pos); o.matrix_world = Matrix.Translation(pos) @ d.to_track_quat('-Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(math.radians(rolle), 4, 'Z'); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera = o; S['kam'] = dict(pos=list(pos), ziel=list(ziel), fov=fov, rolle=rolle); return o


def _exr(pfad, w, h, samples, tiefe=True, denoise=True):
    s = bpy.context.scene; r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100; s.cycles.samples = samples; s.cycles.use_denoising = denoise; vl = s.view_layers[0]; vl.use_pass_position = tiefe; vl.use_pass_diffuse_color = True; r.film_transparent = True
    i = r.image_settings; i.media_type = 'MULTI_LAYER_IMAGE'; i.file_format = 'OPEN_EXR_MULTILAYER'; i.color_depth = '32' if tiefe else '16'; i.exr_codec = 'NONE' if tiefe else 'ZIP'; r.filepath = pfad; bpy.ops.render.render(write_still=True); return lies_exr(pfad)


def lies_exr(p):
    import OpenEXR
    with OpenEXR.File(p, separate_channels=True) as f: return {k: np.array(v.pixels, dtype=np.float32) for t in f.parts for k, v in t.channels.items() if 'Noisy' not in k}


def _rgb(c, layer='ViewLayer.Combined'):
    k = [q for q in c if 'Combined' in q]; g = lambda e: next(c[q] for q in k if q.endswith(e)); return np.dstack([g('.R'), g('.G'), g('.B')]), g('.A')


def platte(pfad, w=1920, h=1080, samples=40, samples_b=None, schattenkarte=1024, reichweite=14., mitte=None):
    """Rendert die Kulisse zweimal (mit und ohne Hauptlicht) und speichert alles fuer die Komposition."""
    import time
    t = time.time(); tmp = os.path.join(TMP, 'p_%d' % os.getpid()); s = bpy.context.scene; kam = s.camera; so = S['sonne_obj']; kr = S['stimmung']['kraft']
    A = _exr(tmp + '_a.exr', w, h, samples); a, al = _rgb(A); pk = lambda e: next(A[q] for q in A if 'Position' in q and q.endswith(e)); pos = np.dstack([pk('.X'), pk('.Y'), pk('.Z')]); t1 = time.time()
    dc = lambda q: np.dstack([next(q[k] for k in q if 'Diffuse Color' in k and k.endswith(e)) for e in ('.R', '.G', '.B')])
    if kr > .01 and samples_b != 0:                                           # B: halbe Groesse reicht, die Zeichnung der Flaechen kommt aus der Farbe von A
        import cv2
        so.hide_render = True; Q = _exr(tmp + '_b.exr', w // 2, h // 2, samples_b or max(16, samples * 2 // 3), False); so.hide_render = False; bk, _ = _rgb(Q); b = cv2.resize(bk / (dc(Q) + .02), (w, h), interpolation=cv2.INTER_LINEAR) * (dc(A) + .02)
    else: b = a
    t2 = time.time(); sk = None
    if kr > .01 and schattenkarte:                                            # Blick von der Sonne: was wirft Schatten auf die Figuren?
        d = Vector(S['zur_sonne']); m = Vector(mitte or S['kam']['ziel']); c = bpy.data.cameras.new('sk'); c.type = 'ORTHO'; c.ortho_scale = 2 * reichweite; c.clip_end = 400; o = bpy.data.objects.new('sk', c); M = Matrix.Translation(m + d * 120) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); o.matrix_world = M; s.collection.objects.link(o); s.camera = o
        c2 = _exr(tmp + '_s.exr', schattenkarte, schattenkarte, 1, denoise=False); g = lambda e: next(c2[q] for q in c2 if 'Position' in q and q.endswith(e)); q = np.dstack([g('.X'), g('.Y'), g('.Z')]); _, ka = _rgb(c2); tief = (q * np.array(d)).sum(2); tief[ka < .5] = -1e6; sk = tief.astype(np.float32); s.camera = kam
        S['sk'] = dict(M=[list(r) for r in M.inverted()], scale=c.ortho_scale)
    meta = dict(kam=S['kam'], Mk=[list(r) for r in kam.matrix_world.inverted()], stimmung=S['stimmung'], zur_sonne=S['zur_sonne'], lampen=S['lampen'], sk=S.get('sk'), w=w, h=h, zeit=round(time.time() - t, 1))
    np.savez(pfad, a=a.astype(np.float16), b=b.astype(np.float16), alpha=al.astype(np.float16), pos=pos.astype(np.float32), sk=sk if sk is not None else np.zeros((1, 1), np.float32), meta=json.dumps(meta))
    print('Platte %s %dx%d: A %.1fs B %.1fs Schatten %.1fs' % (os.path.basename(pfad), w, h, t1 - t, t2 - t1, time.time() - t2), flush=True); return meta


def aussehen(nah=None): pass


def sprite(pfad, x, y, w=1920, h=1080, samples=24):
    """Nur das Ding, das gerade in der Szene steht (bei x, y), mit durchsichtigem Grund; auf seinen Rand beschnitten."""
    import json
    so = S['sonne_obj']; tmp = os.path.join(TMP, 's_%d' % os.getpid()); A = _exr(tmp + '.exr', w, h, samples); a, al = _rgb(A); j, i = np.where(al > .01); y0, y1, x0, x1 = max(0, j.min() - 4), min(h, j.max() + 5), max(0, i.min() - 4), min(w, i.max() + 5)
    np.savez(pfad, a=a[y0:y1, x0:x1].astype(np.float16), alpha=al[y0:y1, x0:x1].astype(np.float16), meta=json.dumps(dict(x=float(x), y=float(y), x0=int(x0), y0=int(y0)))); os.remove(tmp + '.exr')

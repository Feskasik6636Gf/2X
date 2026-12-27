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


def _welt(nt, k=(1, 1, 1)):
    """Ort in Weltmetern: gleiche Koerner auf jedem Ding, egal wie es gedreht oder gestreckt ist; Kopien sehen verschieden aus."""
    g = N(nt, 'NewGeometry').outputs['Position']
    if k == (1, 1, 1): return g
    m = N(nt, 'Mapping'); m.inputs['Scale'].default_value = k; nt.links.new(g, m.inputs['Vector']); return m.outputs[0]


def _rausch(nt, v, scale, detail=3., rauh=.55, dreh_=0.):
    n = N(nt, 'TexNoise', inp={'Scale': scale, 'Detail': detail, 'Roughness': rauh, 'Distortion': dreh_}); nt.links.new(v, n.inputs['Vector']); return n.outputs[0]


def _spanne(nt, w, a, b, c, d): r = N(nt, 'MapRange', inp={'From Min': a, 'From Max': b, 'To Min': c, 'To Max': d}); nt.links.new(w, r.inputs['Value']); return r.outputs[0]


def _mal(nt, f, w):
    """Farbe mal Helligkeit."""
    m = N(nt, 'Mix', data_type='RGBA', blend_type='MULTIPLY'); m.inputs[0].default_value = 1.; nt.links.new(f, m.inputs[6]); nt.links.new(w, m.inputs[7]); return m.outputs[2]


def _misch(nt, w, a, b):
    """Farbe a -> b nach w (0-1). a, b = Ausgang oder HEX."""
    m = N(nt, 'Mix', data_type='RGBA'); nt.links.new(w, m.inputs[0])
    for i, q in ((6, a), (7, b)):
        if isinstance(q, str): m.inputs[i].default_value = (*lin(q), 1)
        else: nt.links.new(q, m.inputs[i])
    return m.outputs[2]


def _rechne(nt, op, a, b=None):
    m = N(nt, 'Math', operation=op)
    for i, q in enumerate((a, b)):
        if q is None: continue
        if isinstance(q, (int, float)): m.inputs[i].default_value = q
        else: nt.links.new(q, m.inputs[i])
    return m.outputs[0]


def _ton(nt, f, h=None, sa=None, v=None):
    """Farbton (.5 = gleich), Saettigung, Helligkeit nach Werten."""
    q = N(nt, 'HueSaturation')
    for n_, w in (('Hue', h), ('Saturation', sa), ('Value', v)): w is None or nt.links.new(w, q.inputs[n_])
    nt.links.new(f, q.inputs['Color']); return q.outputs[0]


def _variation(nt, f, v, amt, scale):
    """Keine Flaeche ist einfarbig: grosse Farbwolken (Ton + Helligkeit), mittlere Flecken, feines Korn."""
    g = _rausch(nt, v, scale, 4., .6); m = _rausch(nt, v, scale * 6.5, 3., .6, .4); f = _mal(nt, f, _spanne(nt, g, .3, .7, 1 - amt * 1.35, 1 + amt * .9)); f = _mal(nt, f, _spanne(nt, m, .3, .7, 1 - amt * .6, 1 + amt * .45))
    return _ton(nt, f, _spanne(nt, m, .3, .7, .5 - amt * .10, .5 + amt * .10), _spanne(nt, g, .3, .7, 1 + amt * 1.3, 1 - amt * 1.0))


def _bump(nt, b, wert, staerke, abstand=.02, vor=None):
    q = N(nt, 'Bump', inp={'Strength': staerke, 'Distance': abstand}); nt.links.new(wert, q.inputs['Height']); vor is None or nt.links.new(vor, q.inputs['Normal']); nt.links.new(q.outputs[0], b.inputs['Normal']); return q.outputs[0]


def _rgb_(nt, c): f = N(nt, 'RGB'); f.outputs[0].default_value = (*lin(c), 1); return f.outputs[0]


def matt(c, r=.8, var=.09, scale=1.3, metall=0., glanz=.3):
    """Lack, Kunststoff, Stein glatt."""
    def bau(nt, b):
        b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = metall; b.inputs['Specular IOR Level'].default_value = glanz; f = _rgb_(nt, c)
        if var: v = _welt(nt); f = _variation(nt, f, v, max(var, .07), max(scale, .8)); _bump(nt, b, _rausch(nt, v, 22., 3.), .05 + var * .25, .012)
        nt.links.new(f, b.inputs['Base Color'])
    return _neu_mat(('matt', c, r, var, scale, metall, glanz), bau)


def lack(c, r=.28): return matt(c, r, .05, glanz=.55)
def metall(c='#8a8f9c', r=.35): return matt(c, r, .07, 2.5, metall=.75)


def putz(c, var=.07, alt=0., schmutz=.55, ziegel_c='#b9694a', boden=0.):
    """Hauswand: Farbwolken, Kellenstriche, Regenspuren, dunkler Fuss, Korn. alt 0-1 = Stellen, an denen der Putz ab ist und Ziegel zu sehen sind."""
    def bau(nt, b):
        b.inputs['Roughness'].default_value = .92; v = _welt(nt); f = _rgb_(nt, c); f = _variation(nt, f, v, max(var, .06) * 1.5, .55)
        f = _mal(nt, f, _spanne(nt, _rausch(nt, _welt(nt, (2.2, 2.2, 7.)), 1.6, 4., .65, .8), .28, .72, .94, 1.045))                        # Kelle
        st = _rausch(nt, _welt(nt, (7., 7., .32)), 1., 3., .6); f = _misch(nt, _spanne(nt, st, .56, .76, 0., .30), f, _mal(nt, f, _spanne(nt, st, .5, .8, .92, .62)))      # Regenspuren
        z = N(nt, 'SeparateXYZ'); nt.links.new(v, z.inputs[0]); fuss = _rechne(nt, 'ADD', _spanne(nt, z.outputs['Z'], boden, boden + 1.15, 1., 0.), _spanne(nt, _rausch(nt, v, 2.4, 4.), .3, .7, -.42, .22)); f = _misch(nt, _rechne(nt, 'MULTIPLY', _spanne(nt, fuss, .0, 1., 0., 1.), schmutz), f, _mal(nt, _ton(nt, f, None, None, None), _spanne(nt, st, 0., 1., .52, .74)))
        korn = _rausch(nt, v, 46., 3.); h = _rechne(nt, 'ADD', _rechne(nt, 'MULTIPLY', korn, .5), _rausch(nt, v, 5., 4., .6, .6))
        if alt:
            q = _rausch(nt, v, .95, 5., .62, .3); w = _spanne(nt, q, .70 - .12 * alt, .712 - .12 * alt, 0., 1.); co = N(nt, 'CombineXYZ'); nt.links.new(_rechne(nt, 'ADD', z.outputs['X'], z.outputs['Y']), co.inputs[0]); nt.links.new(z.outputs['Z'], co.inputs[1]); br = N(nt, 'TexBrick', inp={'Scale': 1., 'Mortar Size': .010, 'Mortar Smooth': .1, 'Brick Width': .24, 'Row Height': .09}); br.inputs['Color1'].default_value = (*lin(ziegel_c), 1); br.inputs['Color2'].default_value = (*[k * .7 for k in lin(ziegel_c)], 1); br.inputs['Mortar'].default_value = (*lin('#d6c6ac'), 1); nt.links.new(co.outputs[0], br.inputs['Vector']); f = _misch(nt, w, f, _variation(nt, br.outputs[0], v, .12, 4.)); f = _mal(nt, f, _spanne(nt, _rechne(nt, 'ABSOLUTE', _rechne(nt, 'SUBTRACT', q, .703 - .12 * alt)), 0., .012, .70, 1.)); h = _rechne(nt, 'SUBTRACT', h, _rechne(nt, 'MULTIPLY', w, 1.4))
        nt.links.new(f, b.inputs['Base Color']); _bump(nt, b, h, .22, .02)
    return _neu_mat(('putz', c, var, alt, schmutz, ziegel_c, boden), bau)


def holz(c='#a8693a', lang='x', kontrast=.2, r=.6, scale=1.):
    """Bretter: lange Maserung in Richtung lang, dazu feine Fasern und dunkle Streifen."""
    def bau(nt, b):
        b.inputs['Roughness'].default_value = r; k = {'x': (.55, 6, 6), 'y': (6, .55, 6), 'z': (6, 6, .55)}[lang]; oi = N(nt, 'ObjectInfo'); v0 = _objkoord(nt, v=tuple(q * scale for q in k)); vm = N(nt, 'VectorMath', operation='ADD'); nt.links.new(v0, vm.inputs[0]); nt.links.new(_rechne(nt, 'MULTIPLY', oi.outputs['Random'], 40.), vm.inputs[1]); v = vm.outputs[0]
        n = _rausch(nt, v, 2.2, 4., .58, .9); fein = _rausch(nt, v, 9., 3., .6, .3); rr = N(nt, 'ValToRGB'); e = rr.color_ramp.elements; l = lin(c); e[0].position, e[1].position = .32, .68; e[0].color = (*[q * (1 - kontrast * 1.5) for q in l], 1); e[1].color = (*[min(1, q * (1 + kontrast)) for q in l], 1); nt.links.new(n, rr.inputs[0]); f = _mal(nt, rr.outputs[0], _spanne(nt, fein, .3, .7, .86, 1.08))
        f = _mal(nt, f, _spanne(nt, oi.outputs['Random'], 0., 1., .86, 1.1)); f = _variation(nt, f, _welt(nt), .06, 1.1); nt.links.new(f, b.inputs['Base Color']); _bump(nt, b, _rechne(nt, 'ADD', n, _rechne(nt, 'MULTIPLY', fein, .5)), .12, .01)
    return _neu_mat(('holz', c, lang, kontrast, r, scale), bau)


def ziegel(c1, c2, fuge='#cfc6b4', w=.5, h=.25, dicke=.03, r=.85, ebene='xz', versatz=.5, bump=.5, glatt=.12, var=.05, ton=.16):
    """Mauer, Dielen, Pflaster, Fliesen: Rechteckmuster in Metern. ton = wie verschieden die einzelnen Steine sind."""
    def bau(nt, b):
        b.inputs['Roughness'].default_value = r; t = N(nt, 'TexCoord'); sp = N(nt, 'SeparateXYZ'); co = N(nt, 'CombineXYZ'); nt.links.new(t.outputs['Object'], sp.inputs[0]); a, e = {'xz': ('X', 'Z'), 'xy': ('X', 'Y'), 'yx': ('Y', 'X'), 'yz': ('Y', 'Z')}[ebene]
        X = _rechne(nt, 'ADD', sp.outputs['X'], sp.outputs['Y']) if ebene == 'xz' else sp.outputs[a]; Y = _rechne(nt, 'ADD', sp.outputs[e], h / 2) if h > 3 else sp.outputs[e]; nt.links.new(X, co.inputs[0]); nt.links.new(Y, co.inputs[1])            # xz laeuft um die Ecke
        q = N(nt, 'TexBrick', inp={'Scale': 1., 'Mortar Size': dicke / 2, 'Mortar Smooth': glatt, 'Bias': 0., 'Brick Width': w, 'Row Height': h}); q.offset = versatz; q.inputs['Color1'].default_value = (*lin(c1), 1); q.inputs['Color2'].default_value = (*lin(c2), 1); q.inputs['Mortar'].default_value = (*lin(fuge), 1); nt.links.new(co.outputs[0], q.inputs['Vector']); f = q.outputs['Color']; mo = q.outputs[1]
        if ton:                                                             # Nummer des Steins wie im Brick-Knoten -> eigener Ton, eigene Farbe, eigene Maserung
            rz = _rechne(nt, 'FLOOR', _rechne(nt, 'DIVIDE', Y, h)); un = _rechne(nt, 'SUBTRACT', 1., _rechne(nt, 'ABSOLUTE', _rechne(nt, 'MODULO', rz, 2.))); sx = _rechne(nt, 'FLOOR', _rechne(nt, 'ADD', _rechne(nt, 'DIVIDE', X, w), _rechne(nt, 'MULTIPLY', un, versatz))); nr = N(nt, 'CombineXYZ'); nt.links.new(sx, nr.inputs[0]); nt.links.new(rz, nr.inputs[1]); wn = N(nt, 'TexWhiteNoise', noise_dimensions='3D'); nt.links.new(nr.outputs[0], wn.inputs['Vector']); s3 = N(nt, 'SeparateColor'); nt.links.new(wn.outputs['Color'], s3.inputs[0]); st = _ton(nt, _mal(nt, f, _spanne(nt, s3.outputs[0], 0., 1., 1 - ton * 1.15, 1 + ton * .8)), _spanne(nt, s3.outputs[1], 0., 1., .5 - ton * .075, .5 + ton * .075), _spanne(nt, s3.outputs[2], 0., 1., 1 - ton, 1 + ton)); f = _misch(nt, mo, st, f)
        lang = {'xy': (3., 26., 3.), 'yx': (26., 3., 3.)}.get(ebene, (9., 9., 9.)) if w > h * 3 else (7., 7., 7.); mv = N(nt, 'Mapping'); mv.inputs['Scale'].default_value = lang; nt.links.new(t.outputs['Object'], mv.inputs['Vector']); fas = _rausch(nt, mv.outputs[0], 1., 4., .6, .5)
        f = _mal(nt, _variation(nt, f, _welt(nt), max(var, .05) * 1.3, 1.1), _spanne(nt, fas, .28, .72, .90, 1.07)); nt.links.new(f, b.inputs['Base Color']); _bump(nt, b, _rechne(nt, 'ADD', _rechne(nt, 'SUBTRACT', 1., mo), _rechne(nt, 'MULTIPLY', fas, .22)), bump, .02)
    return _neu_mat(('ziegel', c1, c2, fuge, w, h, dicke, r, ebene, versatz, bump, var, ton), bau)


def dielen(c1='#a86a35', c2='#8f5528', fuge='#4a2a14', l=1.3, b=.16, r=.42, quer=True): return ziegel(c1, c2, fuge, l, b, .010, r, 'xy' if quer else 'yx', .37, .15, .05, .10, .22)


def karo(c1, c2, s=.4, r=.35, fuge=True):
    def bau(nt, b):
        b.inputs['Roughness'].default_value = r; v = _objkoord(nt, 1 / s); q = N(nt, 'TexChecker', inp={'Scale': 1.}); q.inputs['Color1'].default_value = (*lin(c1), 1); q.inputs['Color2'].default_value = (*lin(c2), 1); mv = N(nt, 'Mapping'); mv.inputs['Location'].default_value = (.001, .001, .5); nt.links.new(v, mv.inputs[0]); nt.links.new(mv.outputs[0], q.inputs['Vector']); f = q.outputs[0]
        fl = N(nt, 'VectorMath', operation='FLOOR'); nt.links.new(mv.outputs[0], fl.inputs[0]); wn = N(nt, 'TexWhiteNoise', noise_dimensions='3D'); nt.links.new(fl.outputs[0], wn.inputs['Vector']); f = _mal(nt, f, _spanne(nt, wn.outputs[0], 0., 1., .87, 1.07)); f = _mal(nt, _variation(nt, f, _welt(nt), .07, 1.), _spanne(nt, _rausch(nt, _welt(nt), 7., 5., .6, 1.2), .3, .7, .93, 1.05))
        if fuge: k = N(nt, 'TexBrick', inp={'Scale': 1., 'Mortar Size': .012, 'Mortar Smooth': .1, 'Brick Width': 1., 'Row Height': 1.}); k.offset = 0; k.inputs['Color1'].default_value = k.inputs['Color2'].default_value = (1, 1, 1, 1); k.inputs['Mortar'].default_value = (.45, .42, .42, 1); nt.links.new(v, k.inputs['Vector']); f = _mal(nt, f, k.outputs[0]); _bump(nt, b, _rechne(nt, 'SUBTRACT', 1., k.outputs[1]), .25, .01)
        nt.links.new(f, b.inputs['Base Color'])
    return _neu_mat(('karo', c1, c2, s, r, fuge), bau)


def bruchstein(c='#b9a27e', fuge='#8d7a60', s=2.6, ebene='xz', bump=.8, var=.24):
    """Unregelmaessige Steine mit dunkler Fuge: Sockel, Brunnen, Gartenweg, Platz. Jeder Stein hat eigenen Ton, Farbe und Korn."""
    def bau(nt, b):
        b.inputs['Roughness'].default_value = .9; v = _objkoord(nt, v={'xz': (s, s, s * 1.5), 'xy': (s, s, .01)}[ebene]); e = N(nt, 'TexVoronoi', feature='DISTANCE_TO_EDGE', inp={'Randomness': .75}); z = N(nt, 'TexVoronoi', inp={'Randomness': .75}); nt.links.new(v, e.inputs['Vector']); nt.links.new(v, z.inputs['Vector'])
        r = N(nt, 'ValToRGB'); r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .03, .085; nt.links.new(e.outputs['Distance'], r.inputs[0]); h = N(nt, 'SeparateColor'); nt.links.new(z.outputs['Color'], h.inputs[0]); w = _welt(nt)
        st = _ton(nt, _mal(nt, _rgb_(nt, c), _spanne(nt, h.outputs[0], 0., 1., 1 - var * 1.1, 1 + var * .75)), _spanne(nt, h.outputs[1], 0., 1., .478, .515), _spanne(nt, h.outputs[2], 0., 1., .6, 1.3)); korn = _rausch(nt, w, 9., 5., .65); st = _mal(nt, st, _spanne(nt, korn, .28, .72, .84, 1.10)); st = _mal(nt, st, _spanne(nt, e.outputs['Distance'], .03, .30, .88, 1.05))
        nt.links.new(_misch(nt, r.outputs[0], _mal(nt, _rgb_(nt, fuge), _spanne(nt, korn, .3, .7, .8, 1.15)), st), b.inputs['Base Color']); _bump(nt, b, _rechne(nt, 'ADD', r.outputs[0], _rechne(nt, 'MULTIPLY', korn, .35)), bump, .03)
    return _neu_mat(('bruch', c, fuge, s, ebene, bump, var), bau)


def gras(c='#6fae35', c2='#4f8f28', scale=.55):
    """Rasen: dunkle und gelbliche Inseln, Bueschel, feines Halmkorn. Fuer die Naehe dazu detail.rasen()."""
    def bau(nt, b):
        b.inputs['Roughness'].default_value = .95; v = _welt(nt); g = _rausch(nt, v, scale * 1.5, 5., .6, .4); m = _rausch(nt, v, 5.5, 4., .62, .5); f = _rausch(nt, v, 34., 3., .7); a = _rechne(nt, 'ADD', _rechne(nt, 'ADD', _rechne(nt, 'MULTIPLY', g, .50), _rechne(nt, 'MULTIPLY', m, .28)), _rechne(nt, 'MULTIPLY', f, .22))
        r = N(nt, 'ValToRGB'); e = r.color_ramp; e.elements[0].position, e.elements[1].position = .36, .66; e.elements[0].color = (*[q * .72 for q in lin(c2)], 1); l = lin(c); e.elements[1].color = (min(1, l[0] * 1.45 + .02), min(1, l[1] * 1.16), l[2] * .95, 1); q = e.elements.new(.46); q.color = (*lin(c2), 1); q = e.elements.new(.56); q.color = (*l, 1); nt.links.new(a, r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Base Color']); _bump(nt, b, _rechne(nt, 'ADD', f, m), .5, .05)
    return _neu_mat(('gras', c, c2, scale), bau)


def laub(c='#5c9a34'):
    def bau(nt, b):
        b.inputs['Roughness'].default_value = .8; w = _welt(nt); vm = N(nt, 'VectorMath', operation='SCALE'); nt.links.new(w, vm.inputs[0]); vm.inputs['Scale'].default_value = 11.; z = N(nt, 'TexVoronoi', inp={'Randomness': 1.}); nt.links.new(vm.outputs[0], z.inputs['Vector']); h = N(nt, 'SeparateColor'); nt.links.new(z.outputs['Color'], h.inputs[0]); r = N(nt, 'ValToRGB'); e = r.color_ramp.elements; l = lin(c); e[0].color = (*[q * .55 for q in l], 1); e[1].color = (min(1, l[0] * 1.6), min(1, l[1] * 1.4), l[2] * 1.2, 1); nt.links.new(h.outputs[0], r.inputs[0]); nt.links.new(_mal(nt, r.outputs[0], _spanne(nt, _rausch(nt, w, 1.6, 3.), .3, .7, .78, 1.15)), b.inputs['Base Color']); _bump(nt, b, z.outputs['Distance'], .8, .06)
    return _neu_mat(('laub', c), bau)


def stoff(c, r=.95):
    def bau(nt, b):
        b.inputs['Roughness'].default_value = r; w = _welt(nt); f = _variation(nt, _rgb_(nt, c), w, .10, 2.2); f = _mal(nt, f, _spanne(nt, _rausch(nt, w, 70., 2., .7), .3, .7, .92, 1.06)); nt.links.new(f, b.inputs['Base Color']); b.inputs['Sheen Weight'].default_value = .25; _bump(nt, b, _rausch(nt, w, 6., 3.), .12, .02)
    return _neu_mat(('stoff', c, r), bau)


def vfarbe(r=.8, durch=0., bump=0.):
    """Farbe kommt aus dem Gitter (Attribut f, linear): Blaetter, Halme, Kiesel. durch = Licht scheint hindurch."""
    def bau(nt, b):
        a = N(nt, 'VertexColor'); a.layer_name = 'f'; b.inputs['Roughness'].default_value = r; nt.links.new(a.outputs[0], b.inputs['Base Color'])
        if durch:
            t = N(nt, 'BsdfTranslucent'); nt.links.new(a.outputs[0], t.inputs[0]); m = N(nt, 'MixShader'); m.inputs[0].default_value = durch; aus = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); nt.links.new(b.outputs[0], m.inputs[1]); nt.links.new(t.outputs[0], m.inputs[2]); nt.links.new(m.outputs[0], aus.inputs[0])
    return _neu_mat(('vfarbe', r, durch, bump), bau)


def leucht(c, staerke=3.):
    def bau(nt, b):
        b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Emission Color'].default_value = (*lin(c), 1); b.inputs['Emission Strength'].default_value = staerke
    return _neu_mat(('leucht', c, staerke), bau)


def glas(c='#3a4f78', streifen=True, licht=None):
    """Fensterscheibe wie im Vorbild: dunkle Flaeche mit hellen schraegen Streifen. licht = Farbe, wenn drinnen Licht brennt."""
    def bau(nt, b):
        b.inputs['Roughness'].default_value = .12; b.inputs['Specular IOR Level'].default_value = .5; t = N(nt, 'TexCoord'); w = N(nt, 'TexWave', wave_type='BANDS', bands_direction='DIAGONAL', inp={'Scale': .85, 'Distortion': 0.}); nt.links.new(t.outputs['Object'], w.inputs['Vector']); r = N(nt, 'ValToRGB'); e = r.color_ramp.elements; e[0].position, e[1].position = .72, .76; l = lin(c); e[0].color = (*l, 1); e[1].color = (*[q * .75 + .10 for q in l], 1) if streifen else (*l, 1); nt.links.new(w.outputs[0], r.inputs[0]); q = N(nt, 'SeparateXYZ'); nt.links.new(t.outputs['Object'], q.inputs[0]); f = _misch(nt, _rechne(nt, 'MULTIPLY', _spanne(nt, _rechne(nt, 'ADD', q.outputs['Z'], _rechne(nt, 'MULTIPLY', _rausch(nt, _welt(nt), 1.4, 3.), .8)), .1, .95, 0., .55), 1.), r.outputs[0], '#8fb2cf' if streifen else c); nt.links.new(f, b.inputs['Base Color'])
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
        b.inputs['Roughness'].default_value = r; im = bpy.data.images.load(p); t = N(nt, 'TexImage', image=im, extension='REPEAT'); uv = N(nt, 'UVMap'); nt.links.new(uv.outputs[0], t.inputs['Vector']); nt.links.new(t.outputs['Color'] if leuchtet else _variation(nt, t.outputs['Color'], _welt(nt), .045, 1.), b.inputs['Base Color'])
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
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (*lin(m['himmelfarbe']), 1); bg.inputs[1].default_value = m['himmel']; nt = w.node_tree; lp = N(nt, 'LightPath'); t = N(nt, 'TexCoord'); z = N(nt, 'SeparateXYZ'); nt.links.new(t.outputs['Generated'], z.inputs[0]); mv = N(nt, 'Mapping'); mv.inputs['Scale'].default_value = (1, 1, 3.5); nt.links.new(t.outputs['Generated'], mv.inputs['Vector']); f = _misch(nt, _spanne(nt, z.outputs['Z'], 0., .75, 0., 1.), m['unten'], m['oben']); f = _misch(nt, _spanne(nt, _rausch(nt, mv.outputs[0], 2.6, 4., .55), .50, .62, 0., .75), f, m.get('wolkenfarbe', '#ffffff' if not m.get('sterne') else m['unten'])); g2 = N(nt, 'Background'); g2.inputs[1].default_value = max(.35, m['himmel']) * 1.15; nt.links.new(f, g2.inputs[0]); mx = N(nt, 'MixShader'); nt.links.new(lp.outputs['Is Glossy Ray'], mx.inputs[0]); nt.links.new(bg.outputs[0], mx.inputs[1]); nt.links.new(g2.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], next(n for n in nt.nodes if n.type == 'OUTPUT_WORLD').inputs[0]); return m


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

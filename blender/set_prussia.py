# Prussia 1750s set library for the potato film. Exec'd after core.py.
# Builders: sky/lights (day, dusk, night, day->night), fields of potato plants, fences, huts, village, palace,
# interiors (hall, hut kitchen, study, vault), sacks, carts, lanterns, a dog, the grave terrace.
import random
rng = random.Random(17)
sc.eevee.use_raytracing = False      # PITFALLS 81: raytraced GI picks up the emissive cards
FAST = os.environ.get("RC_FAST") == "1"
if FAST:
    sc.eevee.taa_render_samples = 6; sc.eevee.volumetric_samples = 32
else:
    sc.eevee.taa_render_samples = int(os.environ.get("RC_SAMPLES", "16"))
RES = float(os.environ.get("RC_RES", "1.0"))
sc.render.resolution_percentage = int(100 * RES)
sc.frame_step = int(os.environ.get("RC_STEP", "1"))
FONT = None
try: FONT = bpy.data.fonts.load(os.path.join(ROOT, "public", "fonts", "Montserrat.ttf"))
except Exception: pass

CLIP = (0.1, 500.0)   # distant hills/palace were clipped at 100 (grey void, floating palace)
def text3d(txt, loc, size, color, rot=(math.radians(90), 0, math.pi), depth=0.02, emit=0.0, name="txt"):
    bpy.ops.object.text_add(location=loc, rotation=rot); o = bpy.context.object; o.name = name
    o.data.body = txt; o.data.size = size; o.data.extrude = depth; o.data.align_x = "CENTER"; o.data.align_y = "CENTER"
    if FONT: o.data.font = FONT
    try: o.data.font.weight = "BOLD"
    except Exception: pass
    o.data.bevel_depth = depth * 0.2; o.data.bevel_resolution = 1
    o.data.materials.append(flat(color, 0.5, emit)); return o

# ---------------- materials ----------------
def noise_mat(name, c0, c1, scale=0.5, rough=0.9, coord="Object", detail=2.0):
    def b(nt, bsdf):
        tc = nt.nodes.new("ShaderNodeTexCoord"); ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = scale; ns.inputs["Detail"].default_value = detail
        nt.links.new(tc.outputs[coord], ns.inputs[0]); rp = nt.nodes.new("ShaderNodeValToRGB")
        rp.color_ramp.elements[0].color = hexc(c0); rp.color_ramp.elements[1].color = hexc(c1)
        nt.links.new(ns.outputs["Fac"], rp.inputs[0]); nt.links.new(rp.outputs[0], bsdf.inputs["Base Color"]); bsdf.inputs["Roughness"].default_value = rough
    return mat(name, b)

def stripe_mat(name, c0, c1, scale=4.0, axis="X", rough=0.9, distort=2.0):
    """Painted stripes (furrows, thatch, planks): wave texture along an axis."""
    def b(nt, bsdf):
        tc = nt.nodes.new("ShaderNodeTexCoord"); wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = axis
        wv.inputs["Scale"].default_value = scale; wv.inputs["Distortion"].default_value = distort; wv.inputs["Detail"].default_value = 2
        nt.links.new(tc.outputs["Object"], wv.inputs[0]); rp = nt.nodes.new("ShaderNodeValToRGB")
        rp.color_ramp.elements[0].color = hexc(c0); rp.color_ramp.elements[1].color = hexc(c1)
        nt.links.new(wv.outputs["Fac"], rp.inputs[0]); nt.links.new(rp.outputs[0], bsdf.inputs["Base Color"]); bsdf.inputs["Roughness"].default_value = rough
    return mat(name, b)

def brick_mat(name, c1, c2, mortar, scale=2.0):
    def b(nt, bsdf):
        tc = nt.nodes.new("ShaderNodeTexCoord"); br = nt.nodes.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = scale
        br.inputs["Color1"].default_value = hexc(c1); br.inputs["Color2"].default_value = hexc(c2); br.inputs["Mortar"].default_value = hexc(mortar); br.inputs["Mortar Size"].default_value = 0.015
        nt.links.new(tc.outputs["Object"], br.inputs[0]); nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"]); bsdf.inputs["Roughness"].default_value = 0.9
    return mat(name, b)

GRASS = noise_mat("grass", "#6f9a44", "#9cbc5a", 0.25)
GRASS_DRY = noise_mat("grassdry", "#8a8a52", "#b0a46a", 0.25)
DIRT = stripe_mat("dirt", "#6e4a2e", "#9a6c44", 1.6, "X", 0.95, 1.0)
DIRT_FLAT = noise_mat("dirtflat", "#7a5436", "#9a7048", 0.8)
PATH = noise_mat("path", "#b49a6e", "#cdb88c", 0.6)
THATCH = stripe_mat("thatch", "#b8903e", "#e2bf6a", 14.0, "Z", 0.95, 4.0)
PLASTER = noise_mat("plaster", "#efe6d2", "#fbf5e6", 1.5, 0.9)
BEAM = flat("#4a2e1c", 0.8)
WOODM = stripe_mat("wood", "#7a4a2a", "#9a6234", 9.0, "X", 0.7, 6.0)
PLANK = stripe_mat("plank", "#8a5a34", "#a87444", 3.0, "Y", 0.8, 3.0)
STONE = noise_mat("stone", "#a89a8e", "#c4b8aa", 1.2, 0.9)
LEAF_D = flat("#4a7a34", 0.8); LEAF_L = flat("#6aa444", 0.8); LEAF_P = flat("#3e6a3a", 0.8)
FLOWER_W = flat("#f6f2ff", 0.5); FLOWER_L = flat("#c9a6e6", 0.5)
POTATO = noise_mat("potato", "#b07a40", "#d09a58", 6.0, 0.8)
SACK = stripe_mat("sack", "#b8945a", "#d8b47a", 30.0, "Z", 0.95, 1.0)
GOLD = flat("#e8b43c", 0.25); IRONM = flat("#2b2a33", 0.4)

# ---------------- sky and light ----------------
DAY_SKY = [(0.0, "#eef0f6"), (0.1, "#b7e0fc"), (0.3, "#97cefe"), (0.6, "#5985c8")]
DUSK_SKY = [(0.0, "#feb958"), (0.08, "#e4ab77"), (0.25, "#9298b5"), (0.6, "#4465b1")]
NIGHT_SKY = [(0.0, "#3a4a8a"), (0.12, "#25327a"), (0.35, "#172268"), (0.7, "#0c1440")]
GREY_SKY = [(0.0, "#d8d6d0"), (0.15, "#b8bcc4"), (0.5, "#8e97a8")]

def _ramp(wn, stops):
    tc = wn.nodes.new("ShaderNodeTexCoord"); sp = wn.nodes.new("ShaderNodeSeparateXYZ"); wn.links.new(tc.outputs["Generated"], sp.inputs[0])
    rp = wn.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].position = stops[0][0]; rp.color_ramp.elements[0].color = hexc(stops[0][1])
    rp.color_ramp.elements[1].position = stops[-1][0]; rp.color_ramp.elements[1].color = hexc(stops[-1][1])
    for pos, col in stops[1:-1]: e = rp.color_ramp.elements.new(pos); e.color = hexc(col)
    wn.links.new(sp.outputs["Z"], rp.inputs[0]); return rp

SKY_MIX = None; SUN = None; MOON = None; FILL = None
def sky(mode="day", strength=None):
    """mode: day | dusk | night | grey | daynight (keyable via day_to_night)."""
    global SKY_MIX, SUN, MOON, FILL
    world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True; wn = world.node_tree; bg = wn.nodes["Background"]
    a = {"day": DAY_SKY, "dusk": DUSK_SKY, "night": NIGHT_SKY, "grey": GREY_SKY, "daynight": DAY_SKY}[mode]
    ra = _ramp(wn, a)
    if mode == "daynight":
        rb = _ramp(wn, NIGHT_SKY); mx = wn.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs["Factor"].default_value = 0.0
        wn.links.new(ra.outputs[0], mx.inputs[6]); wn.links.new(rb.outputs[0], mx.inputs[7]); wn.links.new(mx.outputs[2], bg.inputs[0]); SKY_MIX = mx
    else: wn.links.new(ra.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = strength if strength is not None else {"day": 0.6, "dusk": 0.5, "night": 0.35, "grey": 0.55, "daynight": 0.6}[mode]
    if mode in ("day", "daynight"):
        SUN = light("SUN", (0, 0, 30), 3.4, (1.0, 0.88, 0.7), rot=(math.radians(62), 0, math.radians(-35)))
    elif mode == "dusk":
        SUN = light("SUN", (0, 0, 30), 3.6, (1.0, 0.7, 0.45), rot=(math.radians(76), 0, math.radians(-30)))
    elif mode == "grey":
        SUN = light("SUN", (0, 0, 30), 1.3, (0.86, 0.88, 0.95), rot=(math.radians(50), 0, math.radians(-20)))
    if SUN: SUN.data.angle = math.radians(3.0)
    if mode in ("night", "daynight"):
        MOON = light("SUN", (0, 0, 30), 0.9 if mode == "night" else 0.0, (0.55, 0.65, 1.0), rot=(math.radians(55), 0, math.radians(40))); MOON.data.angle = math.radians(1.0)
    FILL = light("AREA", (0, 30, 20), 2500 if mode != "night" else 1500, (0.75, 0.78, 1.0) if mode != "dusk" else (0.8, 0.7, 1.0), 40, target=(0, 0, 0))
    return world

def day_to_night(f0, f1):
    """Relight the same shot from day to night between frames f0..f1 (STYLE: time changes by light, no cut)."""
    keyed_socket(SKY_MIX.inputs["Factor"], [(f0, 0.0), (f1, 1.0)])
    keyed(SUN, "data.energy", [(f0, SUN.data.energy), (f1, 0.0)])
    keyed(MOON, "data.energy", [(f0, 0.0), (f1, 0.9)])
    bgs = sc.world.node_tree.nodes["Background"].inputs[1]; keyed_socket(bgs, [(f0, 0.6), (f1, 0.35)])
    keyed(FILL, "data.energy", [(f0, FILL.data.energy), (f1, 1500)])

def keyed_socket(sock, fv):
    for f, v in fv: sock.default_value = v; sock.keyframe_insert("default_value", frame=f)

def moon_disc(loc, r=3.0):
    bpy.ops.mesh.primitive_circle_add(radius=r, fill_type="NGON", location=loc, rotation=(math.radians(90), 0, 0)); o = bpy.context.object
    o.data.materials.append(flat("#fff6d8", 0.5, emit=4.0)); o.visible_shadow = False; return to_cards(o)

def stars(center, n=120, R=180, seed=3):
    r = random.Random(seed); m = flat("#ffffff", 0.5, emit=6.0)
    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.35, subdivisions=1, location=(0, 0, -500)); base = bpy.context.object; base.data.materials.append(m); base.visible_shadow = False
    for i in range(n):
        a = r.uniform(-1.4, 1.4); e = r.uniform(0.15, 0.9)
        o = base.copy(); sc.collection.objects.link(o); to_cards(o)
        o.location = (center[0] + math.sin(a) * R, center[1] - math.cos(a) * R, center[2] + math.sin(e) * R * 0.6); s = r.uniform(0.6, 1.6) * R / 180; o.scale = (s, s, s)

# ---------------- ground and landscape ----------------
def ground(m=None, size=600):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, 0)); g = bpy.context.object; g.data.materials.append(m or GRASS); return g

def hills(center=(0, 0), dist=60, n=7, seed=5, cols=("#86ad5c", "#9cbc78", "#a9c7a8", "#b0bfe0"), spread=1.0):
    """3-4 layers of rolling hills fading into haze blue behind the set (PITFALLS 29)."""
    r = random.Random(seed)
    for li, col in enumerate(cols):
        m = flat(col, 0.95); d = dist * (1 + li * 0.7)
        for i in range(n):
            ang = (i / (n - 1) - 0.5) * 2.4 * spread; x = center[0] + math.sin(ang) * d; y = center[1] - math.cos(ang) * d
            rr = r.uniform(14, 26) * (1 + li * 0.5)
            bpy.ops.mesh.primitive_uv_sphere_add(radius=rr, location=(x, y, -rr * r.uniform(0.62, 0.78)), segments=24, ring_count=12)
            h = bpy.context.object; h.scale = (1.8, 1.0, 1.0); h.data.materials.append(m); bpy.ops.object.shade_smooth()
            if li >= 2: to_cards(h)   # far layers: no ink (lines fade into the haze)

def tree(x, y, s=1.0, kind=None, autumn=False):
    kind = kind or rng.choice(["round", "round", "pine"])
    cylo(0.14 * s, 2.2 * s, (x, y, 1.1 * s), flat("#5e3c22", 0.8), verts=8)
    if kind == "pine":
        for j in range(3):
            bpy.ops.mesh.primitive_cone_add(radius1=(1.5 - j * 0.38) * s, radius2=0, depth=1.9 * s, location=(x, y, (2.0 + j * 1.0) * s), vertices=10)
            bpy.context.object.data.materials.append(flat("#4a7a4a", 0.8))
    else:
        cl = [LEAF_D, LEAF_L] if not autumn else [flat("#c48a3a", 0.8), flat("#a8632e", 0.8)]
        for i, (dx, dy, dz, rr) in enumerate([(0, 0, 3.0, 1.25), (0.6, 0.3, 2.6, 0.9), (-0.6, -0.2, 2.65, 0.95), (0.1, -0.4, 3.5, 0.8)]):
            bpy.ops.mesh.primitive_ico_sphere_add(radius=rr * s, subdivisions=2, location=(x + dx * s, y + dy * s, dz * s))
            o = bpy.context.object; o.data.materials.append(cl[i % 2]); bpy.ops.object.shade_smooth()

def dead_tree(x, y, s=1.0):
    m = flat("#5a4a3e", 0.9); cylo(0.16 * s, 3.0 * s, (x, y, 1.5 * s), m, verts=8)
    for a, z, l in [(0.7, 2.2, 1.3), (-0.9, 2.6, 1.1), (0.2, 3.0, 0.9), (2.4, 2.0, 1.0)]:
        cylo(0.06 * s, l * s, (x + math.cos(a) * 0.4 * s, y + math.sin(a) * 0.4 * s, (z + 0.3) * s), m, rot=(0, 0.9, a), verts=6)

def forest_line(x0, x1, y, depth=8, seed=9, density=0.35):
    r = random.Random(seed); x = x0
    while x < x1:
        tree(x + r.uniform(-1, 1), y - r.uniform(0, depth), r.uniform(0.9, 1.5), r.choice(["round", "pine", "pine"])); x += 1.0 / density * r.uniform(0.6, 1.3)

# ---------------- potato plants and fields ----------------
_PLANT = {}
def _plant_proto(kind):
    """A potato bush: 4-5 leafy blobs + white/lilac flowers. Built once, then linked-duplicated (shared mesh)."""
    if kind in _PLANT: return _PLANT[kind]
    parts = []
    for i, (dx, dy, dz, rr) in enumerate([(0, 0, 0.32, 0.3), (0.22, 0.1, 0.24, 0.22), (-0.2, -0.08, 0.25, 0.23), (0.05, -0.2, 0.22, 0.2), (-0.06, 0.2, 0.26, 0.2)]):
        bpy.ops.mesh.primitive_ico_sphere_add(radius=rr, subdivisions=1, location=(dx, dy, dz)); o = bpy.context.object; o.scale = (1, 1, 0.8)
        o.data.materials.append([LEAF_D, LEAF_L, LEAF_P][i % 3]); parts.append(o)
    if kind == "flower":
        for j in range(5):
            a = j * 1.3; bpy.ops.mesh.primitive_ico_sphere_add(radius=0.035, subdivisions=2, location=(math.cos(a) * 0.2, math.sin(a) * 0.2, 0.52 + 0.04 * (j % 2)))
            bpy.context.object.data.materials.append(FLOWER_W if j % 2 else FLOWER_L); bpy.ops.object.shade_smooth(); parts.append(bpy.context.object)
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts: p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = "plant_" + kind
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.location = (0, 0, -100); _PLANT[kind] = o; return o

def plant(x, y, s=1.0, kind="flower"):
    p = _plant_proto(kind).copy(); sc.collection.objects.link(p); p.location = (x, y, 0.02); p.scale = (s, s, s); p.rotation_euler = (0, 0, rng.uniform(0, 6.28)); return p

def potato_field(x0, x1, y0, y1, row=0.9, step=0.75, s=1.0, ridges=True, jitter=0.12, grow=None):
    """Rows of potato plants on dirt ridges. grow=(f0, f1, axis): plants scale up from 0 in a wave along x (time-lapse)."""
    plants = []
    boxo((x1 - x0 + 0.6, y1 - y0 + 0.6, 0.04), ((x0 + x1) / 2, (y0 + y1) / 2, 0.01), DIRT_FLAT)
    y = y0
    while y <= y1 + 1e-6:
        if ridges:
            r_ = cylo(0.24, x1 - x0, ((x0 + x1) / 2, y, 0.0), DIRT, rot=(0, math.radians(90), 0), verts=12); r_.scale = (0.5, 1, 1)
        x = x0
        while x <= x1 + 1e-6:
            p = plant(x + rng.uniform(-jitter, jitter), y + rng.uniform(-jitter, jitter), s * rng.uniform(0.85, 1.15), "flower" if rng.random() < 0.55 else "leaf")
            plants.append(p)
            if grow:
                f0, f1 = grow; k = (x - x0) / max(0.1, x1 - x0); fa = int(f0 + (f1 - f0) * k * 0.7); sc_ = p.scale[0]
                keyed(p, "scale", [(1, (0.001, 0.001, 0.001)), (fa, (0.001, 0.001, 0.001)), (fa + 8, (sc_ * 1.15, sc_ * 1.15, sc_ * 1.15)), (fa + 12, (sc_, sc_, sc_))])
            x += step
        y += row
    return plants

def bare_field(x0, x1, y0, y1, row=0.9, dry=True):
    """Famine field: ridges of cracked dirt with a few wilted stalks."""
    boxo((x1 - x0 + 0.6, y1 - y0 + 0.6, 0.04), ((x0 + x1) / 2, (y0 + y1) / 2, 0.01), flat("#8a6a48", 0.95))
    y = y0; m = flat("#9a8a5a", 0.9)
    while y <= y1:
        r_ = cylo(0.22, x1 - x0, ((x0 + x1) / 2, y, 0.0), flat("#a07a52", 0.95), rot=(0, math.radians(90), 0), verts=10); r_.scale = (0.45, 1, 1)
        for i in range(int((x1 - x0) / 2.2)):
            x = x0 + i * 2.2 + rng.uniform(0, 1.5); cylo(0.015, 0.35, (x, y, 0.15), m, rot=(rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6), 0), verts=5)
        y += row

def tuber(loc, s=1.0, m=None):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.06 * s, subdivisions=3, location=loc); o = bpy.context.object
    o.scale = (1.3 * rng.uniform(0.9, 1.1), 1.0, 0.85); o.rotation_euler = (rng.uniform(0, 3), rng.uniform(0, 3), rng.uniform(0, 3))
    o.data.materials.append(m or POTATO); bpy.ops.object.shade_smooth(); return o

# ---------------- fences, posts, boxes ----------------
def fence_line(p0, p1, h=1.1, gap=1.6, m=None, broken=None):
    m = m or WOODM; dx, dy = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(dx, dy); n = max(1, int(L / gap)); ang = math.atan2(dy, dx)
    for i in range(n + 1):
        x, y = p0[0] + dx * i / n, p0[1] + dy * i / n
        boxo((0.1, 0.1, h + 0.15), (x, y, (h + 0.15) / 2), m, rot=(0, 0, ang + rng.uniform(-0.05, 0.05)), bevel=0.01)
    for z in (h * 0.45, h * 0.88):
        if broken and z < 0.6: continue
        boxo((L, 0.05, 0.09), ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, z), m, rot=(0, 0, ang))

def fence_rect(x0, x1, y0, y1, h=1.1, gate=None):
    for a, b in [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]: fence_line(a, b, h)

def sentry_box(x, y, rotz=0.0):
    par = bpy.data.objects.new("sentry", None); sc.collection.objects.link(par)
    W_ = flat("#2f4a8a", 0.7); Wh = flat("#f2ede0", 0.7); parts = []
    for i in range(5): parts.append(boxo((0.24, 0.9, 2.2), (-0.5 + i * 0.25, 0, 1.1), [W_, Wh][i % 2]))
    parts.append(boxo((0.1, 0.9, 2.2), (-0.62, 0, 1.1), W_)); parts.append(boxo((1.4, 1.1, 0.14), (0, 0, 2.27), flat("#c0392b", 0.6), bevel=0.02))
    bpy.ops.mesh.primitive_cone_add(radius1=0.9, radius2=0.02, depth=0.6, location=(0, 0, 2.62), vertices=4); r_ = bpy.context.object; r_.rotation_euler[2] = math.radians(45); r_.data.materials.append(flat("#c0392b", 0.6)); parts.append(r_)
    for p in parts: p.parent = par
    par.location = (x, y, 0); par.rotation_euler[2] = rotz; return par

def lantern_post(x, y, on=True, h=2.0):
    cylo(0.04, h, (x, y, h / 2), IRONM, verts=8); boxo((0.22, 0.22, 0.3), (x, y, h + 0.15), flat("#ffd98a", 0.3, emit=5.0 if on else 0.0), bevel=0.01)
    if on: light("POINT", (x, y, h + 0.15), 60, (1.0, 0.72, 0.4), 0.1)

def flag(loc, colors=("#1e1c24", "#f4f0e6"), size=(1.2, 0.8), pole=4.0):
    cylo(0.035, pole, (loc[0], loc[1], pole / 2), flat("#5a3a22", 0.5), verts=8)
    for i, c in enumerate(colors):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(loc[0] + size[0] / 2 + 0.04, loc[1], pole - 0.1 - size[1] / len(colors) * (i + 0.5)), rotation=(math.radians(90), 0, 0))
        p = bpy.context.object; p.scale = (size[0], size[1] / len(colors), 1); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        p.data.materials.append(flat(c, 0.7)); sb = p.modifiers.new("s", "SUBSURF"); sb.levels = 3; sb.subdivision_type = "SIMPLE"
        wv = p.modifiers.new("w", "WAVE"); wv.height = 0.06; wv.width = 0.5; wv.speed = 0.04; wv.use_normal = True

# ---------------- buildings ----------------
def hut(x, y, rotz=0.0, w=4.0, d=3.2, h=2.2, lit=False, smoke=False, door_open=False, var=0):
    """Timber-framed peasant hut: white plaster, dark beams, thick thatch roof, chimney, door and two windows facing +Y (local)."""
    par = bpy.data.objects.new("hut", None); sc.collection.objects.link(par); P = []
    P.append(boxo((w, d, h), (0, 0, h / 2), PLASTER))
    for sx in (-1, 1):
        P.append(boxo((0.16, d + 0.04, h), (sx * (w / 2 - 0.02), 0, h / 2), BEAM))
    for yy in (-1, 1):
        P.append(boxo((w + 0.04, 0.12, 0.16), (0, yy * (d / 2 + 0.01), h - 0.05), BEAM)); P.append(boxo((w + 0.04, 0.12, 0.16), (0, yy * (d / 2 + 0.01), 0.1), BEAM))
        P.append(boxo((0.12, 0.1, h * 1.05), (0, yy * (d / 2 + 0.02), h / 2), BEAM, rot=(0, 0.55 if var % 2 else -0.55, 0)))
    P.append(boxo((0.9, 0.1, 1.6), (-w * 0.28, d / 2 + 0.04, 0.8), flat("#6a4224", 0.7)))   # door
    P.append(boxo((0.08, 0.12, 0.1), (-w * 0.28 + 0.3, d / 2 + 0.1, 0.85), GOLD))
    winm = flat("#ffd98a", 0.3, emit=4.0) if lit else flat("#2a3550", 0.3)
    for wx in (w * 0.18, w * 0.38):
        P.append(boxo((0.6, 0.06, 0.55), (wx, d / 2 + 0.03, 1.3), winm)); P.append(boxo((0.75, 0.12, 0.08), (wx, d / 2 + 0.06, 1.0), BEAM))
        P.append(boxo((0.06, 0.1, 0.55), (wx, d / 2 + 0.06, 1.3), BEAM))
    # thatch roof: two thick slanted slabs + ridge
    rh = h * 0.9; sl = math.hypot(d / 2 + 0.45, rh)
    for sy in (-1, 1):
        ang = math.atan2(rh, d / 2 + 0.45)
        P.append(boxo((w + 0.7, sl, 0.32), (0, sy * (d / 4 + 0.2), h + rh / 2 - 0.05), THATCH, rot=(-sy * ang, 0, 0), bevel=0.12))
    P.append(cylo(0.22, w + 0.8, (0, 0, h + rh - 0.05), THATCH, rot=(0, math.radians(90), 0), verts=12))
    for sx in (-1, 1):   # gable triangles (flat prism in the YZ plane, under the thatch)
        gx = sx * (w / 2); hw = d / 2 + 0.05; th = 0.08
        vs = [(gx - th, -hw, h - 0.02), (gx - th, hw, h - 0.02), (gx - th, 0, h + rh - 0.25), (gx + th, -hw, h - 0.02), (gx + th, hw, h - 0.02), (gx + th, 0, h + rh - 0.25)]
        me = bpy.data.meshes.new("gable"); me.from_pydata(vs, [], [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]); me.update()
        t = bpy.data.objects.new("gable", me); sc.collection.objects.link(t); t.data.materials.append(PLASTER); P.append(t)
    P.append(boxo((0.5, 0.5, 1.4), (w * 0.3, -d * 0.1, h + rh * 0.6), brick_mat("chim", "#a8553a", "#b8664a", "#6a4a3a", 4.0)))
    for p in P: p.parent = par
    par.location = (x, y, 0); par.rotation_euler[2] = rotz
    if lit: light("POINT", (x + math.sin(-rotz) * (d / 2 + 0.8), y + math.cos(rotz) * (d / 2 + 0.8), 1.3), 80, (1.0, 0.7, 0.4), 0.3)
    if smoke: smoke_puffs((x + math.cos(rotz) * w * 0.3, y + math.sin(rotz) * w * 0.3, h + rh + 0.5))
    return par

def soft_mat(name="steam", col="#ffffff", alpha=0.38):
    """Translucent puff for steam/smoke: opaque white balls read as beige blobs."""
    def b(nt, bsdf):
        bsdf.inputs["Base Color"].default_value = hexc(col); bsdf.inputs["Alpha"].default_value = alpha
        bsdf.inputs["Emission Color"].default_value = hexc(col); bsdf.inputs["Emission Strength"].default_value = 0.35; bsdf.inputs["Roughness"].default_value = 1.0
    m = mat(name, b); m.surface_render_method = "BLENDED"; return m

SMOKE_N = [200]
def smoke_puffs(loc, n=6, col="#eeeaf0"):
    m = soft_mat("smoke", col, 0.45)
    for j in range(n):
        bpy.ops.mesh.primitive_ico_sphere_add(radius=0.18 + j * 0.06, subdivisions=3, location=(loc[0], loc[1], loc[2] + j * 0.5)); s_ = bpy.context.object
        s_.data.materials.append(m); bpy.ops.object.shade_smooth(); s_.visible_shadow = False
        keyed(s_, "location", [(1, (loc[0] + j * 0.12, loc[1], loc[2] + j * 0.45)), (SMOKE_N[0], (loc[0] + j * 0.12 + 0.8, loc[1], loc[2] + j * 0.45 + 1.4))], interp="LINEAR")

def well(x, y):
    cylo(0.7, 0.8, (x, y, 0.4), STONE, verts=20); cylo(0.55, 0.1, (x, y, 0.81), flat("#1e2a3a", 0.2), verts=20)
    for sx in (-1, 1): boxo((0.1, 0.1, 1.8), (x + sx * 0.65, y, 1.3), WOODM)
    boxo((1.5, 0.12, 0.1), (x, y, 2.2), WOODM); cylo(0.12, 0.25, (x + 0.1, y, 1.6), flat("#7a4a2a", 0.8), verts=12)
    bpy.ops.mesh.primitive_cone_add(radius1=1.1, radius2=0.02, depth=0.8, location=(x, y, 2.55), vertices=4); bpy.context.object.data.materials.append(THATCH)

def garden(x, y, w=4.0, d=3.0, state="green", rotz=0.0):
    """Small fenced vegetable plot behind a hut: state green (potatoes) / bare / planting."""
    if state == "green": potato_field(x - w / 2 + 0.4, x + w / 2 - 0.4, y - d / 2 + 0.4, y + d / 2 - 0.4, row=0.75, step=0.6, s=0.75)
    elif state == "bare": bare_field(x - w / 2 + 0.3, x + w / 2 - 0.3, y - d / 2 + 0.3, y + d / 2 - 0.3, row=0.75)
    else:
        boxo((w - 0.4, d - 0.4, 0.04), (x, y, 0.01), DIRT_FLAT)
        for i in range(4): r_ = cylo(0.18, w - 0.8, (x, y - d / 2 + 0.6 + i * 0.6, 0.0), DIRT, rot=(0, math.radians(90), 0), verts=10); r_.scale = (0.45, 1, 1)
    fence_rect(x - w / 2, x + w / 2, y - d / 2, y + d / 2, h=0.8)

def palace(x, y, s=1.0, rotz=0.0):
    """Sanssouci-like summer palace: long yellow single storey, central green dome, white columns, on terraces."""
    par = bpy.data.objects.new("palace", None); sc.collection.objects.link(par); P = []
    Y = flat("#f0c45a", 0.7); WH = flat("#f6f1e6", 0.6); GR = flat("#5a9a8a", 0.5); WIN = flat("#7aa0c8", 0.3)
    for i in range(4):   # vineyard terraces
        P.append(boxo((40 - i * 4, 4, 1.4), (0, 8 - i * 4, 0.7 + i * 1.4), flat("#6a9a44", 0.9))); P.append(boxo((40 - i * 4, 0.3, 1.4), (0, 10 - i * 4, 0.7 + i * 1.4), WH))
    z0 = 5.6
    P.append(boxo((34, 6, 4.5), (0, -6, z0 + 2.25), Y, bevel=0.1)); P.append(boxo((35, 6.6, 0.4), (0, -6, z0 + 4.6), WH))
    for i in range(16):
        xx = -15 + i * 2.0
        P.append(boxo((1.0, 0.1, 2.4), (xx, -2.95, z0 + 1.8), WIN)); P.append(boxo((0.3, 0.3, 4.2), (xx + 1.0, -2.8, z0 + 2.1), WH))
    P.append(cylo(4.0, 2.5, (0, -6, z0 + 5.6), Y, verts=32))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=4.2, location=(0, -6, z0 + 6.8), segments=32, ring_count=16); d_ = bpy.context.object; d_.scale = (1, 1, 0.75); d_.data.materials.append(GR); bpy.ops.object.shade_smooth(); P.append(d_)
    P.append(cylo(0.5, 1.2, (0, -6, z0 + 10.2), GOLD, verts=12))
    P.append(text3d("SANS SOUCI", (0, -2.85, z0 + 4.25), 0.9, "#2a3a52", depth=0.03))
    for p in P: p.parent = par
    par.location = (x, y, 0); par.rotation_euler[2] = rotz; par.scale = (s, s, s); return par

# ---------------- props ----------------
def sack(loc, s=1.0, rotz=0.0, eagle=False, open_=True):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.32 * s, location=(loc[0], loc[1], loc[2] + 0.32 * s), segments=16, ring_count=10); o = bpy.context.object
    o.scale = (0.9, 0.75, 1.15); o.rotation_euler[2] = rotz; o.data.materials.append(SACK); bpy.ops.object.shade_smooth()
    cylo(0.1 * s, 0.14 * s, (loc[0], loc[1], loc[2] + 0.72 * s), SACK, verts=10)
    if open_:
        for i in range(3): tuber((loc[0] + (i - 1) * 0.08 * s, loc[1], loc[2] + 0.66 * s), s)
    if eagle:   # Prussian eagle stamp: black blob with a crown on the side
        e = text3d("FR", (loc[0], loc[1] + 0.25 * s, loc[2] + 0.32 * s), 0.16 * s, "#1e1c24", rot=(math.radians(90), 0, rotz + math.pi), depth=0.005)
    return o

def cart(x, y, rotz=0.0, load=0):
    par = bpy.data.objects.new("cart", None); sc.collection.objects.link(par)
    P = [boxo((2.2, 1.2, 0.12), (0, 0, 0.75), WOODM, bevel=0.02), boxo((2.2, 0.06, 0.45), (0, 0.6, 1.0), WOODM), boxo((2.2, 0.06, 0.45), (0, -0.6, 1.0), WOODM),
         boxo((0.06, 1.2, 0.45), (-1.1, 0, 1.0), WOODM), boxo((1.8, 0.06, 0.06), (1.9, 0.32, 0.65), WOODM, rot=(0, -0.2, 0)), boxo((1.8, 0.06, 0.06), (1.9, -0.32, 0.65), WOODM, rot=(0, -0.2, 0))]
    for sy in (-0.66, 0.66):
        w = cylo(0.48, 0.08, (-0.3, sy, 0.48), flat("#6a4224", 0.8), rot=(math.radians(90), 0, 0), verts=16); P.append(w)
        P.append(cylo(0.08, 0.12, (-0.3, sy, 0.48), IRONM, rot=(math.radians(90), 0, 0), verts=8))
    for p in P: p.parent = par
    par.location = (x, y, 0); par.rotation_euler = (0, 0, rotz)
    for i in range(load):
        sk = sack((-0.6 + (i % 3) * 0.55, -0.25 + (i // 3 % 2) * 0.5, 0.8 + (i // 6) * 0.45), 0.85, open_=False); sk.parent = par; sk.location = (-0.6 + (i % 3) * 0.55, -0.25 + (i // 3 % 2) * 0.5, 0.82 + (i // 6) * 0.5)
    return par

def horse(x, y, rotz=0.0, col="#8a5a3a"):
    """Toon horse from primitives (body capsule, neck, head, four legs, mane)."""
    par = bpy.data.objects.new("horse", None); sc.collection.objects.link(par); m = flat(col, 0.7); dk = flat("#3a2a22", 0.8); P = []
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, location=(0, 0, 1.25)); b = bpy.context.object; b.scale = (1.6, 0.8, 0.85); b.data.materials.append(m); bpy.ops.object.shade_smooth(); P.append(b)
    P.append(cylo(0.22, 0.9, (0.75, 0, 1.75), m, rot=(0, 0.6, 0), verts=12))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.22, location=(1.05, 0, 2.15)); h = bpy.context.object; h.scale = (1.7, 0.8, 0.9); h.rotation_euler[1] = 0.5; h.data.materials.append(m); bpy.ops.object.shade_smooth(); P.append(h)
    P.append(boxo((0.5, 0.08, 0.5), (0.6, 0, 2.0), dk, rot=(0, 0.6, 0)))
    for lx in (-0.55, 0.55):
        for ly in (-0.22, 0.22): P.append(cylo(0.08, 1.0, (lx, ly, 0.5), m, verts=8))
    P.append(cylo(0.05, 0.7, (-0.85, 0, 1.15), dk, rot=(0, -0.5, 0), verts=6))
    for p in P: p.parent = par
    par.location = (x, y, 0); par.rotation_euler[2] = rotz; return par

def dog(loc, rotz=0.0, col="#c48a4a"):
    """Small toon dog: round body, head with floppy ears, snout, tail. Returns parent (animate rotation/location)."""
    par = bpy.data.objects.new("dog", None); sc.collection.objects.link(par); m = flat(col, 0.7); dk = flat("#5a3a2a", 0.7); P = []
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.22, location=(0, 0, 0.34)); b = bpy.context.object; b.scale = (1.5, 0.85, 0.85); b.data.materials.append(m); bpy.ops.object.shade_smooth(); P.append(b)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.15, location=(0.36, 0, 0.5)); h = bpy.context.object; h.data.materials.append(m); bpy.ops.object.shade_smooth(); P.append(h)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, location=(0.5, 0, 0.47)); sn = bpy.context.object; sn.scale = (1.3, 1, 0.9); sn.data.materials.append(flat("#e8c08a", 0.7)); bpy.ops.object.shade_smooth(); P.append(sn)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.03, location=(0.58, 0, 0.5)); P.append(bpy.context.object); bpy.context.object.data.materials.append(flat("#1e1c24", 0.3))
    for sy in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, location=(0.32, sy * 0.13, 0.48)); e_ = bpy.context.object; e_.scale = (0.7, 0.4, 1.5); e_.data.materials.append(dk); bpy.ops.object.shade_smooth(); P.append(e_)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.025, location=(0.47, sy * 0.06, 0.56)); P.append(bpy.context.object); bpy.context.object.data.materials.append(flat("#1e1c24", 0.3))
    for lx in (-0.2, 0.2):
        for ly in (-0.1, 0.1): P.append(cylo(0.04, 0.24, (lx, ly, 0.12), m, verts=8))
    P.append(cylo(0.03, 0.28, (-0.38, 0, 0.5), m, rot=(0, -0.7, 0), verts=6))
    for p in P: p.parent = par
    par.location = loc; par.rotation_euler[2] = rotz; return par

def table(x, y, w=1.8, d=0.9, h=0.78, m=None, rotz=0.0):
    m = m or WOODM; par = bpy.data.objects.new("table", None); sc.collection.objects.link(par)
    P = [boxo((w, d, 0.08), (0, 0, h), m, bevel=0.02)] + [boxo((0.08, 0.08, h), (sx * (w / 2 - 0.1), sy * (d / 2 - 0.1), h / 2), m) for sx in (-1, 1) for sy in (-1, 1)]
    for p in P: p.parent = par
    par.location = (x, y, 0); par.rotation_euler[2] = rotz; return par

def bowl(loc, full=False, steam=False):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.12, location=(loc[0], loc[1], loc[2] + 0.06), segments=16, ring_count=8); b = bpy.context.object
    b.scale = (1, 1, 0.5); b.data.materials.append(flat("#d8c8a8", 0.6)); bpy.ops.object.shade_smooth()
    if full:
        for i in range(3): tuber((loc[0] + (i - 1) * 0.06, loc[1], loc[2] + 0.1), 0.8, flat("#f3e2a4", 0.6))
    return b

def pot(loc, steam=True, full=True):
    cylo(0.28, 0.32, (loc[0], loc[1], loc[2] + 0.16), IRONM, verts=24)
    if full:
        for i in range(7): tuber((loc[0] + rng.uniform(-0.16, 0.16), loc[1] + rng.uniform(-0.16, 0.16), loc[2] + 0.33), 1.1, flat("#f3e2a4", 0.6))
    if steam:
        m = soft_mat("steam", "#ffffff", 0.3)
        for j in range(4):
            bpy.ops.mesh.primitive_ico_sphere_add(radius=0.07 + j * 0.035, subdivisions=3, location=(loc[0], loc[1], loc[2] + 0.5 + j * 0.25)); s_ = bpy.context.object
            s_.data.materials.append(m); bpy.ops.object.shade_smooth(); s_.visible_shadow = False; to_cards(s_)
            keyed(s_, "location", [(1, (loc[0], loc[1], loc[2] + 0.5 + j * 0.25)), (SMOKE_N[0], (loc[0] + 0.15, loc[1], loc[2] + 0.9 + j * 0.3))], interp="LINEAR")

def candle(x, y, z, k=1.0):
    cylo(0.035, 0.22, (x, y, z + 0.11), flat("#f6efe0", 0.5), verts=12)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.025, location=(x, y, z + 0.25)); fl = bpy.context.object; fl.scale = (1, 1, 1.8); fl.data.materials.append(flat("#ffd27a", 0.5, emit=8)); bpy.ops.object.shade_smooth()
    return light("POINT", (x, y, z + 0.32), 25 * k, (1.0, 0.7, 0.38), 0.05)

def scroll3d(loc, rot=(0, 0, 0), s=1.0):
    o = cylo(0.05 * s, 0.4 * s, loc, flat("#f0e2be", 0.7), rot=(0, math.radians(90), 0), verts=12); o.rotation_euler = (rot[0], math.radians(90) + rot[1], rot[2])
    cylo(0.052 * s, 0.03 * s, loc, flat("#b8322f", 0.6), rot=(0, math.radians(90), rot[2]), verts=12)
    return o

def room(w, d, h, wall, floor, cx=0.0, cy=0.0, back=True, left=True, right=True, ceiling=False):
    """Three-walled interior open towards +Y (the camera side)."""
    boxo((w, d, 0.1), (cx, cy, -0.05), floor)
    if back: boxo((w, 0.2, h), (cx, cy - d / 2, h / 2), wall)
    if left: boxo((0.2, d, h), (cx + w / 2, cy, h / 2), wall)
    if right: boxo((0.2, d, h), (cx - w / 2, cy, h / 2), wall)
    if ceiling: boxo((w, d, 0.1), (cx, cy, h + 0.05), wall)

def window_opening(x, z, wall_y, w=1.2, h=1.6, night=False):
    """Bright window panel in a back wall (with frame + cross)."""
    em = flat("#c8e4ff" if not night else "#24306a", 0.3, emit=2.5 if not night else 0.6)
    boxo((w, 0.05, h), (x, wall_y + 0.12, z), em)
    for dx, dz, sx, sz in [(0, h / 2, w + 0.16, 0.12), (0, -h / 2, w + 0.2, 0.16), (w / 2, 0, 0.1, h), (-w / 2, 0, 0.1, h), (0, 0, 0.06, h), (0, 0, w, 0.06)]:
        boxo((sx, 0.14, sz), (x + dx, wall_y + 0.16, z + dz), WOODM)

def crowd_positions(n, x0, x1, y0, y1, seed=1, mind=0.9, avoid=()):
    r = random.Random(seed); pts = []
    tries = 0
    while len(pts) < n and tries < 5000:
        tries += 1; p = (r.uniform(x0, x1), r.uniform(y0, y1))
        if all(math.hypot(p[0] - q[0], p[1] - q[1]) > mind for q in pts) and all(not (a <= p[0] <= b and c <= p[1] <= d) for a, b, c, d in avoid): pts.append(p)
    return pts

def ortho_card(png_track, loc, h, N, contact=True):
    return seqcard(png_track, loc, h, N)

# ---------------- shared layouts ----------------
def hook_field(night=False):
    """The royal potato field of the hook (k01, k26): rows, fence, sentry box, palace on the hill, forest, hills."""
    ground(GRASS)
    potato_field(-9, 9, -14, -3.2, row=0.95, step=0.8)
    fence_line((-9.6, -2.3), (9.6, -2.3)); fence_line((-9.6, -2.3), (-9.6, -14.8)); fence_line((9.6, -2.3), (9.6, -14.8)); fence_line((-9.6, -14.8), (9.6, -14.8))
    boxo((40, 2.2, 0.03), (0, 0.4, 0.015), PATH)
    sentry_box(-8.4, -0.6, 0.0); flag((-10.6, -1.2), ("#1e1c24", "#f4f0e6"))
    palace(-26, -88, 1.2, 0.15)
    forest_line(-40, -14, -22, 8, 9, 0.3); forest_line(14, 40, -22, 8, 10, 0.3)
    for x, y in [(-14, -6), (13, -9), (-16, 2), (15, 1)]: tree(x, y, 1.2)
    hills((0, -10), 70, 7, 5)
    for i in range(3): hut(26 + i * 5.5, -34 - (i % 2) * 3, -0.2 + i * 0.1, lit=night, smoke=not night)

VIL_HUTS = [(-6.5, -7.0, 0.35), (0.5, -9.5, 0.0), (7.2, -7.2, -0.4), (-10.5, -0.5, 1.2), (10.8, -1.0, -1.25), (-3.0, -15, 0.1), (5.0, -16, -0.1)]
def village(state="famine"):
    """Village square shared by k03 (famine, grey) and k21 (years later, thriving)."""
    ground(GRASS_DRY if state == "famine" else GRASS); boxo((14, 9, 0.03), (0, -3.0, 0.015), PATH)
    for (x, y, r) in VIL_HUTS: hut(x, y, r, lit=False, smoke=(state != "famine"), var=int(x))
    for (x, y) in [(-6.5, -12.2), (2.0, -13.5), (8.5, -11.8)]: garden(x, y, 4.2, 3.0, "bare" if state == "famine" else "green")
    well(-3.2, -4.0)
    if state == "famine": dead_tree(4.2, -4.2, 1.0); dead_tree(-9, -8, 0.9)
    else:
        tree(4.2, -4.2, 1.0, "round")
        for i in range(14): bpy.ops.mesh.primitive_ico_sphere_add(radius=0.07, subdivisions=1, location=(rng.uniform(-6, 6), rng.uniform(-5.5, -1.5), 0.08)); bpy.context.object.data.materials.append(flat(["#e84a5f", "#ffd84a", "#f6f2ff", "#c9a6e6"][i % 4], 0.6))
    forest_line(-30, 30, -24, 6, 4, 0.3); hills((0, -10), 60, 7, 8, ("#9aa86a", "#a6b080", "#b4c0b0", "#b8c2dc") if state == "famine" else ("#86ad5c", "#9cbc78", "#a9c7a8", "#b0bfe0"))
    table(0.2, -1.4, 2.6, 0.8)
    for i, x in enumerate((-0.8, -0.1, 0.6, 1.2)): bowl((x, -1.35, 0.82), full=(state != "famine"))
    if state != "famine": pot((0.2, -1.5, 0.82), steam=True)
    # year board: wooden post with a plank; the years swap by scale keys
    boxo((0.1, 0.1, 2.2), (2.6, -0.3, 1.1), WOODM); boxo((1.15, 0.08, 0.95), (2.6, -0.24, 1.75), flat("#d8b880", 0.8), bevel=0.02)
    text3d("ГОЛОД" if state == "famine" else "УРОЖАЙ", (2.6, -0.19, 2.02), 0.2, "#7a2b32" if state == "famine" else "#2f6a3a", depth=0.01)

def year_flip(loc, years, frames, size=0.3, color="#2a2430"):
    """Swap year labels at the given frames (CONSTANT keys), like a tear-off calendar."""
    objs = []
    for i, yv in enumerate(years):
        o = text3d(str(yv), loc, size, color, depth=0.012); objs.append(o)
        f_on = 1 if i == 0 else frames[i - 1]; f_off = frames[i] if i < len(frames) else 100000
        ks = [(1, (0, 0, 0))] if f_on > 1 else []
        ks += [(f_on, (1, 1, 1))]
        if f_off < 100000: ks += [(f_off, (0, 0, 0))]
        keyed(o, "scale", ks, interp="CONSTANT")
    return objs

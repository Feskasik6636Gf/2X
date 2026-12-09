# 42.85-45.70 "Если ценное, значит, его прячут от нас."
SHOT = "k15_feast"
import os; B_ = os.environ.get("RC_BLENDER") or os.path.join(os.getcwd(), "blender"); exec(open(os.path.join(B_, "shots_k", "_k.py"), encoding="utf-8").read())
set_world("#3a1a20", 0.3); CARD_TINT = (1.02, 0.92, 0.84)
room(9, 6, 4.2, flat("#9a2f34", 0.8), tex_mat("parq", wood_floor), cy=-2.2)
for x in (-3, -1, 1, 3): boxo((0.25, 0.2, 4.0), (x, -5.1, 2.0), GOLD)
table(0, -1.7, 5.4, 1.2, 0.8, flat("#f4efe2", 0.7))
for x in (-2.2, -1.1, 0, 1.1, 2.2):
    cylo(0.28, 0.06, (x, -1.6, 0.86), flat("#cfd3dd", 0.3), verts=24)
    for j in range(9): tuber((x + rng.uniform(-0.17, 0.17), -1.6 + rng.uniform(-0.15, 0.15), 0.92 + (j // 4) * 0.07), 1.15, flat("#f3e2a4", 0.6))
for x in (-1.65, 1.65):
    cylo(0.03, 0.4, (x, -1.75, 1.04), GOLD, verts=8)
    for dx in (-0.12, 0, 0.12): candle(x + dx, -1.75, 1.22, 0.8)
ch("k15_n0", (-2.2, -2.5, 0.03), 1.7); ch("k15_n1", (-1.1, -2.5, 0.03), 1.7); ch("k15_king", (0, -2.55, 0.03), 1.74); ch("k15_n2", (1.1, -2.5, 0.03), 1.7); ch("k15_n3", (2.2, -2.5, 0.03), 1.7)
light("AREA", (0, 2, 3), 500, (1.0, 0.85, 0.7), 4, target=(0, -2, 1))
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 3.0, 1.6), rotation=(math.radians(90), 0, 0)); dr = bpy.context.object; dr.scale = (4, 4, 1); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
sol = dr.modifiers.new("t", "SOLIDIFY"); sol.thickness = 0.05
bpy.ops.mesh.primitive_cylinder_add(radius=0.075, depth=1, location=(0, 3.0, 1.62), rotation=(math.radians(90), 0, 0)); kh1 = bpy.context.object
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 3.0, 1.5)); kh2 = bpy.context.object; kh2.scale = (0.07, 1, 0.22)
for c in (kh1, kh2): bo = dr.modifiers.new("b", "BOOLEAN"); bo.operation = "DIFFERENCE"; bo.object = c; c.hide_render = True; c.hide_viewport = True
dr.data.materials.append(stripe_mat("door", "#3a2416", "#4a2e1c", 3, "Z", 0.7, 2)); to_cards(dr)
camera([(1, (0, 3.32, 1.58), (0, -2, 1.45), 40), (W(43.6), (0, 3.2, 1.56), (0, -2, 1.42), 38), (W(44.4), (0, 1.6, 1.5), (0, -2.3, 1.35), 30), (N, (0, 1.2, 1.5), (0, -2.3, 1.4), 32)], fstop=4.0)
ink_and_comp(fade=(3, 14, 0.6), bloom_threshold=1.5); render(N)

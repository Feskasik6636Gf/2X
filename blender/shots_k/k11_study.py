# 30.40-33.45 "Приказы не работали. Тогда он придумал другое."
SHOT = "k11_study"
import os; B_ = os.environ.get("RC_BLENDER") or os.path.join(os.getcwd(), "blender"); exec(open(os.path.join(B_, "shots_k", "_k.py"), encoding="utf-8").read())
set_world("#1a2040", 0.25); CARD_TINT = (1.0, 0.9, 0.82)
room(6.5, 5, 3.6, stripe_mat("panel", "#6a3e24", "#7e4c2c", 3.0, "X", 0.7, 0.5), tex_mat("parq", wood_floor), cy=-1.2)
window_opening(1.8, 1.9, -3.7, 1.0, 1.6, night=True); moon_disc((1.9, -3.5, 2.3), 0.15)
for j in range(4):
    boxo((2.0, 0.4, 0.05), (-2.0, -3.4, 0.5 + j * 0.7), WOODM)
    x = -2.9
    while x < -1.1:
        w_ = rng.uniform(0.06, 0.12); h_ = rng.uniform(0.4, 0.58); boxo((w_, 0.3, h_), (x + w_ / 2, -3.35, 0.53 + j * 0.7 + h_ / 2), flat(rng.choice(["#7a2b32", "#2c3e6e", "#3a6a3a", "#c48a3a", "#5a3e5a"]), 0.7)); x += w_ + 0.01
cylo(0.03, 1.0, (2.5, -2.6, 0.5), WOODM, verts=8); bpy.ops.mesh.primitive_uv_sphere_add(radius=0.35, location=(2.5, -2.6, 1.25)); bpy.context.object.data.materials.append(stripe_mat("globe", "#5a8ab8", "#c8b070", 3, "Z", 0.6, 8)); bpy.ops.object.shade_smooth()
table(0, -1.0, 2.2, 1.0, 0.8, WOODM)
for i in range(28):
    lv = i // 7; scroll3d((0.55 + (i % 7) * 0.08 - lv * 0.04, -1.0 + rng.uniform(-0.25, 0.25), 0.88 + lv * 0.1), rot=(0, 0, rng.uniform(-0.3, 0.3)))
for i in range(6): scroll3d((rng.uniform(-1.5, 1.5), rng.uniform(-0.2, 0.6), 0.05), rot=(0, 0, rng.uniform(0, 3)))
cl = candle(-0.6, -0.8, 0.84, 1.0); keyed(cl, "data.energy", [(1, 18), (W(32.3), 18), (W(32.5), 70), (N, 55)])
light("AREA", (0.5, 1.8, 2.6), 60, (0.6, 0.7, 1.0), 3, target=(0, -1.5, 1))
ch("k11_king", (0, -1.95, 0.03), 1.74)
camera([(1, (0.9, 0.9, 2.6), (0.75, -1.0, 1.3), 32), (W(31.9), (0.2, 2.4, 1.6), (0, -1.8, 1.35), 32), (W(32.5), (0.05, 1.4, 1.62), (0, -1.9, 1.55), 40), (N, (0.0, 1.15, 1.65), (0, -1.9, 1.6), 42)], fstop=3.2)
ink_and_comp(fade=(3, 12, 0.6), bloom_threshold=1.4); render(N)

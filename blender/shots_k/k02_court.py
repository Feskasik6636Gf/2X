# 4.40-8.50 "Придворные хохотали. Охранять еду, которую никто не ест?"
SHOT = "k02_court"
import os; B_ = os.environ.get("RC_BLENDER") or os.path.join(os.getcwd(), "blender"); exec(open(os.path.join(B_, "shots_k", "_k.py"), encoding="utf-8").read())
set_world("#f2e2cc", 0.22)
WALL = flat("#9fc29a", 0.85); room(15, 9, 5.5, WALL, tex_mat("parq", wood_floor), cy=-1.5)
for x in (-6, -3, 0, 3, 6): boxo((0.4, 0.25, 5.4), (x, -5.85, 2.7), GOLD, bevel=0.03)
for x in (-4.5, 4.5): window_opening(x, 2.6, -6.0, 1.6, 2.6)
for x in (-1.5, 1.5): boxo((1.4, 0.06, 2.2), (x, -5.86, 2.6), flat("#c8d8f0", 0.1, emit=0.15)); boxo((1.6, 0.08, 2.4), (x, -5.9, 2.6), GOLD)
boxo((15, 0.3, 0.3), (0, -5.8, 5.2), GOLD)
cylo(0.7, 0.12, (0, -2, 4.4), GOLD, verts=24)
for i in range(8):
    a = i / 8 * math.tau; bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, location=(math.cos(a) * 0.7, -2 + math.sin(a) * 0.7, 4.55)); bpy.context.object.data.materials.append(flat("#ffe8a0", 0.3, emit=8))
light("POINT", (0, -2, 4.2), 250, (1.0, 0.85, 0.6), 0.6)
light("AREA", (0, -5.5, 3), 400, (0.85, 0.9, 1.0), 6, rot=(math.radians(-90), 0, 0))
light("AREA", (2, 5, 4), 380, (1.0, 0.9, 0.8), 5, target=(0, -2, 1))
boxo((6, 1.4, 0.04), (0, -2.0, 0.02), tex_mat("rug", rug))
for i, x in enumerate((3.0, 1.6, 0.2, -1.2, -2.6, -4.0)): ch("k02_c%d" % i, (x, -2.0, 0.03), 1.72)
camera([(1, (4.2, 2.6, 1.7), (3.0, -2, 1.45), 32), (W(6.3), (1.0, 2.4, 1.55), (0.6, -2, 1.35), 32), (W(7.2), (0.1, 0.5, 1.4), (0.0, -2, 1.25), 42), (N, (-0.5, 0.9, 1.5), (-0.3, -2, 1.4), 36)], fstop=4.0)
ink_and_comp(fade=(4, 20, 0.6), bloom_threshold=3.0, bloom_strength=0.25); render(N)

# 50.05-52.00 "Они выкапывали клубни и несли домой."
SHOT = "k18_dig"
import os; B_ = os.environ.get("RC_BLENDER") or os.path.join(os.getcwd(), "blender"); exec(open(os.path.join(B_, "shots_k", "_k.py"), encoding="utf-8").read())
sky("night"); ground(GRASS); CARD_TINT = (0.75, 0.8, 1.0)
potato_field(-6, 6, -3.5, 2.0, row=0.9, step=0.8)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, location=(-0.3, -0.45, -0.3)); md = bpy.context.object; md.scale = (1.4, 1, 0.8); md.data.materials.append(DIRT_FLAT)
t = W(50.94)
for i in range(6):
    x = -0.6 + i * 0.12; tb = tuber((x, -0.45, -0.1), 1.2)
    move(tb, [(1, (x, -0.45, -0.1)), (t + i, (x, -0.45, -0.1)), (t + i + 5, (x + (i - 2.5) * 0.08, -0.35, 0.45)), (t + i + 11, (x + (i - 2.5) * 0.16, -0.25, 0.09))])
sack((-1.1, -0.6, 0), 1.0)
boxo((40, 1.4, 0.03), (0, -5.6, 0.02), PATH)
stars((0, -10, 0), 120, 160); moon_disc((20, -140, 40), 6.0)
for i in range(4): hut(-14 - i * 5, -10 - (i % 2) * 2, 0.4, lit=True)
hills((0, -15), 55, 7, 25, ("#2a3a5a", "#26345a", "#222e54", "#1e2a50"))
ch("k18_digger", (0.35, -1.0, 0.03), 1.74)
for i in range(4):
    o = ch("k18_c%d" % i, (4 - i * 1.8, -5.6, 0.03), 1.7); move(o, [(1, (4 - i * 1.8, -5.6, 0.03)), (N, (-1.5 - i * 1.8, -5.6, 0.03))])
lt = light("POINT", (-0.9, -0.2, 0.6), 50, (1.0, 0.7, 0.35), 0.2)
camera([(1, (-0.2, 0.95, 0.38), (-0.25, -0.5, 0.18), 30), (t + 6, (-0.25, 1.05, 0.45), (-0.25, -0.5, 0.25), 30), (W(51.5), (1.5, 4.0, 2.2), (-1.0, -3.5, 1.0), 28), (N, (1.6, 4.3, 2.4), (-1.6, -3.8, 1.0), 28)], fstop=4.0)
ink_and_comp(fade=(4, 40, 0.6), ink_color=(0.02, 0.03, 0.08)); render(N)

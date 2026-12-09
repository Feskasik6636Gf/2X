# 37.60-39.85 "Крестьяне смотрели на это и думали одно."
SHOT = "k13_peek"
import os; B_ = os.environ.get("RC_BLENDER") or os.path.join(os.getcwd(), "blender"); exec(open(os.path.join(B_, "shots_k", "_k.py"), encoding="utf-8").read())
sky("day"); ground(GRASS)
for i in range(16):
    x = -4 + i * 0.55; bpy.ops.mesh.primitive_ico_sphere_add(radius=0.55 + rng.uniform(0, 0.15), subdivisions=2, location=(x, 0.0, 0.62)); o = bpy.context.object; o.scale = (1, 0.7, 1.05); o.data.materials.append([LEAF_D, LEAF_L][i % 2]); bpy.ops.object.shade_smooth()
for (x, y, r) in [(-4, -6, 0.2), (2.5, -7, -0.1), (8, -5, -0.4)]: hut(x, y, r, smoke=True, var=int(x))
tree(-6.5, -3, 1.2); hills((0, -10), 55, 7, 13)
for i, x in enumerate((-1.5, -0.5, 0.5, 1.5)): ch("k13_p%d" % i, (x, -0.55, 0.03), 1.7)
ch("k13_s0", (1.75, 3.1, 0.03), 1.8); ch("k13_s1", (-2.1, 3.5, 0.03), 1.8)
potato_field(-3, 3, 4.4, 6.0, row=0.8, step=0.8)
camera([(1, (0.2, 5.4, 1.6), (0, -0.6, 1.45), 34), (N, (0.0, 3.6, 1.5), (0, -0.6, 1.5), 40)], fstop=2.8)
ink_and_comp(fade=(4, 40, 0.6)); render(N)

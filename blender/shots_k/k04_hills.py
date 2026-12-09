# 12.10-13.90 "а картошка росла почти везде"
SHOT = "k04_hills"
import os; B_ = os.environ.get("RC_BLENDER") or os.path.join(os.getcwd(), "blender"); exec(open(os.path.join(B_, "shots_k", "_k.py"), encoding="utf-8").read())
sky("day"); ground(GRASS)
for (x0, x1, y0, y1, f) in [(-8, -2, -11, -6, 2), (1, 8, -15, -9, 10), (-14, -6, -22, -16, 16), (4, 12, -28, -21, 22), (-4, 3, -6, -2, 1)]:
    potato_field(x0, x1, y0, y1, row=0.95, step=0.85, grow=(f, f + 30))
SAND = noise_mat("sand", "#d8c08a", "#e8d4a0", 0.8); boxo((6, 5, 0.04), (9, -4, 0.01), SAND)
for i in range(10): bpy.ops.mesh.primitive_ico_sphere_add(radius=rng.uniform(0.2, 0.5), subdivisions=1, location=(rng.uniform(6, 12), rng.uniform(-6, -2), 0.1)); bpy.context.object.data.materials.append(STONE)
potato_field(7.5, 10.5, -5.5, -2.8, row=0.9, step=0.8, grow=(26, 50))
hills((0, -12), 50, 7, 6); hut(-12, -30, 0.3, smoke=True); hut(14, -34, -0.3, smoke=True)
forest_line(-30, 30, -36, 6, 2, 0.25)
camera([(1, (0.0, 5.0, 1.0), (-3.0, -8, 0.3), 24), (N, (1.5, 2.0, 5.5), (2.5, -18, 0), 26)], fstop=0)
ink_and_comp(fade=(8, 70, 0.6)); render(N)

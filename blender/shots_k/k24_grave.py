# 65.30-68.15 "Историки до сих пор спорят, было ли всё так на самом деле."
SHOT = "k24_grave"
import os; B_ = os.environ.get("RC_BLENDER") or os.path.join(os.getcwd(), "blender"); exec(open(os.path.join(B_, "shots_k", "_k.py"), encoding="utf-8").read())
sky("day"); ground(GRASS)
palace(0, -18, 0.7, 0.0)
boxo((1.3, 2.3, 0.16), (0, -1.1, 0.08), STONE, bevel=0.03)
text3d("FRIEDRICH", (0, -0.75, 0.165), 0.17, "#4a4250", rot=(0, 0, math.pi), depth=0.006)
text3d("DER GROSSE", (0, -1.05, 0.165), 0.13, "#4a4250", rot=(0, 0, math.pi), depth=0.006)
for i in range(11): tuber((rng.uniform(-0.45, 0.45), -1.55 + rng.uniform(-0.25, 0.3), 0.22), 1.5)
for x in (-0.9, 0.9):
    for j in range(5): bpy.ops.mesh.primitive_ico_sphere_add(radius=0.28, subdivisions=2, location=(x, -0.1 - j * 0.5, 0.25)); bpy.context.object.data.materials.append(LEAF_D); bpy.ops.object.shade_smooth()
for i in range(10): bpy.ops.mesh.primitive_ico_sphere_add(radius=0.06, subdivisions=3, location=(rng.uniform(-0.9, 0.9), rng.uniform(-2.8, -2.4), 0.1)); bpy.context.object.data.materials.append(flat(["#e84a5f", "#ffd84a", "#f6f2ff"][i % 3], 0.6)); bpy.ops.object.shade_smooth()
ch("k24_h0", (-1.4, -2.2, 0.03), 1.74); ch("k24_h1", (1.4, -2.2, 0.03), 1.74)
camera([(1, (0.15, 0.75, 2.4), (0, -1.15, 0.12), 34), (W(66.2), (0.2, 3.4, 2.0), (0, -1.8, 1.0), 28), (N, (-0.3, 3.9, 2.1), (0, -1.8, 1.15), 28)], fstop=5.6)
ink_and_comp(fade=(5, 40, 0.6)); render(N)

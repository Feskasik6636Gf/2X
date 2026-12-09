# 64.30-65.30 "Король не спорил."
SHOT = "k23_terrace"
import os; B_ = os.environ.get("RC_BLENDER") or os.path.join(os.getcwd(), "blender"); exec(open(os.path.join(B_, "shots_k", "_k.py"), encoding="utf-8").read())
sky("dusk"); ground(GRASS); CARD_TINT = (1.05, 0.92, 0.82)
palace(0, -16, 0.8, 0.0)
boxo((8, 0.3, 0.15), (0, 0.8, 0.95), STONE)
for i in range(17): cylo(0.07, 0.85, (-4 + i * 0.5, 0.8, 0.43), STONE, verts=10)
boxo((10, 6, 0.04), (0, -1, 0.015), PATH)
for x in (-3.2, 3.2):
    for j in range(3): bpy.ops.mesh.primitive_ico_sphere_add(radius=0.12, subdivisions=1, location=(x + j * 0.2, -0.8, 0.95)); bpy.context.object.data.materials.append(flat(["#e84a5f", "#ffd84a", "#f6f2ff"][j], 0.6))
    cylo(0.3, 0.7, (x + 0.2, -0.8, 0.35), flat("#c46a3a", 0.8), verts=16)
ch("k23_king", (0, -0.2, 0.03), 1.74)
camera([(1, (0.3, 3.0, 1.55), (0, -0.2, 1.55), 36), (N, (0.1, 2.1, 1.6), (0, -0.2, 1.6), 42)], fstop=4.0)
ink_and_comp(fade=(5, 50, 0.6)); render(N)

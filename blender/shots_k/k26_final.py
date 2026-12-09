# 69.90-73.15 "Он не заставил их сажать. Он заставил их украсть."
SHOT = "k26_final"
import os; B_ = os.environ.get("RC_BLENDER") or os.path.join(os.getcwd(), "blender"); exec(open(os.path.join(B_, "shots_k", "_k.py"), encoding="utf-8").read())
sky("day"); hook_field()
for i, x in enumerate((-4.6, -1.8, 4.0)): ch("k26_s%d" % i, (x, -1.4, 0.02), 1.78)
o = ch("k26_sneak", (-8.0, -3.1, 0.03), 1.7); move(o, [(1, (-8.0, -3.1, 0.03)), (W(71.5), (3.0, -3.1, 0.03)), (N, (3.2, -3.1, 0.03))])
ch("k26_king", (1.6, 1.0, 0.02), 1.72)
camera([(1, (0, 8.5, 2.4), (-0.5, -2, 1.2), 26), (W(71.3), (1.0, 5.0, 1.9), (0.8, -0.5, 1.45), 30), (W(72.1), (1.5, 3.2, 1.66), (1.6, 1.0, 1.6), 45), (N, (1.5, 3.0, 1.66), (1.6, 1.0, 1.62), 47)], fstop=5.6)
ink_and_comp(fade=(6, 60, 0.6)); render(N)

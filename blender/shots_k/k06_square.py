# 15.70-18.95 "Была одна проблема. Крестьяне её ненавидели."
SHOT = "k06_square"
import os; B_ = os.environ.get("RC_BLENDER") or os.path.join(os.getcwd(), "blender"); exec(open(os.path.join(B_, "shots_k", "_k.py"), encoding="utf-8").read())
sky("day"); ground(GRASS); boxo((16, 12, 0.03), (0, -2, 0.015), PATH)
for (x, y, r) in [(-7, -8, 0.3), (0, -10, 0), (7, -8, -0.3), (-10, -1, 1.2), (10, -1.5, -1.2)]: hut(x, y, r, smoke=True, var=int(x))
well(-4.5, -5.0); tree(5, -5, 1.0); cart(4.0, 1.5, 0.5)
cylo(0.38, 0.62, (0, 0, 0.31), flat("#8a5a34", 0.8), verts=16); cylo(0.36, 0.02, (0, 0, 0.63), flat("#d8b080", 0.8), verts=16)
tuber((0, 0, 0.74), 2.2)
for i in range(8):
    a = math.radians(196 + i * 21); ch("k06_p%d" % i, (2.6 * math.cos(a), -0.4 + 2.6 * math.sin(a), 0.03), 1.72)
camera([(1, (0, 1.15, 0.95), (0, 0, 0.76), 55), (W(17.1), (0, 1.6, 1.0), (0, 0, 0.78), 50), (W(17.7), (0, 4.6, 2.6), (0, -1.2, 1.1), 26), (N, (-0.8, 5.2, 3.0), (0, -1.3, 1.0), 26)], fstop=5.6)
ink_and_comp(fade=(6, 50, 0.6)); render(N)

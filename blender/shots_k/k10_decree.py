# 27.30-30.40 "Он грозил наказанием. Они всё равно не сажали."
SHOT = "k10_decree"
import os; B_ = os.environ.get("RC_BLENDER") or os.path.join(os.getcwd(), "blender"); exec(open(os.path.join(B_, "shots_k", "_k.py"), encoding="utf-8").read())
sky("day"); ground(GRASS); boxo((16, 10, 0.03), (0, -2, 0.015), PATH)
for (x, y, r) in [(-7, -8, 0.3), (1, -10, 0), (7.5, -8, -0.3), (-10, -2, 1.2)]: hut(x, y, r, smoke=True, var=int(x) + 3)
boxo((3.0, 1.6, 0.6), (1.6, -3.2, 0.3), PLANK, bevel=0.02); boxo((0.6, 0.6, 0.3), (1.6, -2.1, 0.15), PLANK)
flag((3.2, -3.6), ("#1e1c24", "#f4f0e6"))
for dx in (-0.55, 0.55): boxo((0.14, 0.14, 1.8), (-2.6 + dx, -2.3, 0.9), WOODM)
boxo((1.4, 0.16, 0.3), (-2.6, -2.3, 1.45), WOODM)
for dx in (-0.4, 0, 0.4): cylo(0.07 if dx else 0.1, 0.2, (-2.6 + dx, -2.21, 1.45), flat("#2a2025", 0.9), rot=(math.radians(90), 0, 0), verts=12)
ch("k10_herald", (1.6, -3.2, 0.62), 1.8)
for i, (x, y) in enumerate([(-2.4, -0.6), (-1.5, -1.2), (-0.6, -0.5), (0.3, -1.1), (-3.3, -1.1)]): ch("k10_p%d" % i, (x, y, 0.03), 1.72)
camera([(1, (1.3, -0.6, 2.5), (1.55, -3.2, 2.35), 45), (W(28.0), (1.0, 1.6, 2.2), (-1.8, -2.3, 1.3), 30), (W(28.9), (-0.6, 4.5, 1.9), (-1.2, -1.2, 1.3), 30), (N, (-0.4, 4.0, 1.8), (-1.1, -1.2, 1.35), 32)], fstop=5.6)
ink_and_comp(fade=(5, 40, 0.6)); render(N)

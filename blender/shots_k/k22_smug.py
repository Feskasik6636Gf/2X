# 61.85-64.30 "Крестьяне были уверены, что обманули короля."
SHOT = "k22_smug"
import os; B_ = os.environ.get("RC_BLENDER") or os.path.join(os.getcwd(), "blender"); exec(open(os.path.join(B_, "shots_k", "_k.py"), encoding="utf-8").read())
sky("dusk"); ground(GRASS); boxo((12, 8, 0.03), (0, -2, 0.015), PATH); CARD_TINT = (1.05, 0.9, 0.8)
for (x, y, r) in [(-6, -6, 0.3), (6.5, -6.5, -0.3)]: hut(x, y, r, smoke=True, var=int(x))
palace(-14, -60, 1.0, 0.2); hills((0, -30), 50, 7, 31, ("#a07a5a", "#9a7a7a", "#9a8aa0", "#8a8ab8"))
for x in (-2.6, 2.7): sack((x, -1.3, 0), 0.9)
for i, x in enumerate((-1.5, -0.5, 0.5, 1.5)): ch("k22_p%d" % i, (x, -1.0, 0.03), 1.72)
camera([(1, (0.4, 3.4, 0.9), (0.2, -1, 1.5), 30), (W(63.2), (0, 2.8, 1.3), (0, -1, 1.5), 34), (W(63.75), (-0.2, 2.9, 1.4), (-0.6, -1.2, 1.55), 34), (N, (-1.0, 3.2, 1.7), (-9.0, -55, 7), 40)], fstop=5.6)
ink_and_comp(fade=(5, 50, 0.6)); render(N)

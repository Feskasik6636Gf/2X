# 8.50-12.10 "Понимаешь, в его стране голод случался каждые несколько лет,"
SHOT = "k03_famine"
import os; B_ = os.environ.get("RC_BLENDER") or os.path.join(os.getcwd(), "blender"); exec(open(os.path.join(B_, "shots_k", "_k.py"), encoding="utf-8").read())
sky("grey"); CARD_TINT = (0.9, 0.92, 0.98); village("famine")
year_flip((2.6, -0.19, 1.62), [1740, 1745, 1751, 1757], [W(10.86), W(11.4), W(11.62)])
for i, x in enumerate((-0.9, -0.1, 0.7)): ch("k03_p%d" % i, (x, -2.1, 0.03), 1.72)
ch("k03_p3", (1.35, -1.9, 0.03), 1.25)
camera([(1, (3.0, 12.0, 9.0), (0, -3, 0), 28), (W(10.0), (1.6, 5.0, 2.8), (0.4, -1.6, 1.2), 30), (W(10.8), (2.0, 2.7, 1.75), (2.2, -0.5, 1.6), 38), (N, (1.8, 2.3, 1.7), (2.4, -0.4, 1.65), 42)], fstop=6.0)
ink_and_comp(fade=(6, 60, 0.6), saturation=1.05); render(N)

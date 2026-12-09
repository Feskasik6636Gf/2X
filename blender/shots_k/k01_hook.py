# 0.00-4.40 "Он поставил солдат охранять картофельное поле и велел им смотреть в другую сторону."
SHOT = "k01_hook"
import os; B_ = os.environ.get("RC_BLENDER") or os.path.join(os.getcwd(), "blender"); exec(open(os.path.join(B_, "shots_k", "_k.py"), encoding="utf-8").read())
sky("day"); hook_field()
for i, x in enumerate((-6.4, -3.5, 3.6, 6.5)): ch("k01_s%d" % i, (x, -1.4, 0.02), 1.78)
ch("k01_s4", (10.4, -8.0, 0.02), 1.78)
ch("k01_king", (1.15, 1.4, 0.02), 1.72)
camera([(1, (1.0, 3.7, 1.62), (1.15, 1.4, 1.56), 50), (W(1.5), (1.6, 9.0, 2.2), (0.6, -1.0, 1.2), 24), (W(3.3), (2.0, 12.0, 9.5), (0, -6, 0.2), 24), (N, (1.2, 11.2, 10.2), (0, -6.6, 0), 25)], fstop=8.0)
ink_and_comp(fade=(6, 60, 0.6)); render(N)

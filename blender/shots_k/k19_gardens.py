# 52.00-54.80 "И сажали на своих огородах, тайком от соседей."
SHOT = "k19_gardens"
import os; B_ = os.environ.get("RC_BLENDER") or os.path.join(os.getcwd(), "blender"); exec(open(os.path.join(B_, "shots_k", "_k.py"), encoding="utf-8").read())
sky("night"); ground(GRASS); CARD_TINT = (0.78, 0.8, 1.0)
stars((0, -10, 0), 140, 160); moon_disc((-20, -120, 40), 6.0)
for i in range(4):
    gx = 4.8 - i * 3.2
    garden(gx, -1.5, 3.1, 2.6, "planting")
    hut(gx, -6.0, 0.0, lit=True, var=i)
    ch("k19_p%d" % i, (gx + 0.3, -1.35, 0.03), 1.7)
hills((0, -12), 50, 7, 27, ("#2a3a5a", "#26345a", "#222e54", "#1e2a50"))
camera([(1, (6.0, 3.0, 1.7), (5.0, -1.4, 1.0), 30), (W(53.6), (1.0, 3.3, 1.8), (0.6, -1.4, 1.0), 30), (N, (-4.6, 3.4, 1.9), (-4.4, -1.4, 1.0), 30)], fstop=5.6)
ink_and_comp(fade=(4, 40, 0.6), ink_color=(0.02, 0.03, 0.08)); render(N)

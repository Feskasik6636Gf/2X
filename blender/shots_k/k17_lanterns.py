# 47.90-50.05 "Второй ночью — десятки людей."
SHOT = "k17_lanterns"
import os; B_ = os.environ.get("RC_BLENDER") or os.path.join(os.getcwd(), "blender"); exec(open(os.path.join(B_, "shots_k", "_k.py"), encoding="utf-8").read())
sky("night"); ground(GRASS); CARD_TINT = (0.75, 0.8, 1.0)
potato_field(-11, 11, -16, -0.5, row=1.0, step=0.9); fence_rect(-11.8, 11.8, -16.8, 0.3)
stars((0, -20, 0), 160, 170); moon_disc((-30, -150, 50), 7.0)
for i in range(4): hut(-16 + i * 9, -26, 0.1 * i, lit=True)
hills((0, -20), 60, 7, 23, ("#2a3a5a", "#26345a", "#222e54", "#1e2a50"))
P = crowd_positions(22, -9.5, 9.5, -14.5, -1.2, seed=4, mind=1.6, avoid=[(-1.6, 0.4, -2.2, -0.6)])
P = [(-0.6, -1.4)] + P
for i, (x, y) in enumerate(P):
    o = ch("k17_p%d" % (i % 6), (x, y, 0.03), 1.7 + 0.05 * (i % 3))
    dx = (0.4 + 0.2 * (i % 3)) * (1 if i % 2 else -1); move(o, [(1, (x, y, 0.03)), (N, (x + dx, y - 0.3, 0.03))])
    lt = light("POINT", (0, 0, 0), 40, (1.0, 0.7, 0.35), 0.1); lt.parent = o; lt.location = (-0.42, -0.1, 0.95)
camera([(1, (-0.2, 1.9, 1.25), (-0.8, -1.4, 1.0), 32), (W(48.6), (0.2, 3.5, 2.2), (-0.5, -3, 1.0), 30), (W(49.7), (2.0, 9.0, 10.0), (0, -7, 0), 26), (N, (2.2, 9.5, 10.8), (0, -7.2, 0), 26)], fstop=0)
ink_and_comp(fade=(6, 60, 0.6), ink_color=(0.02, 0.03, 0.08)); render(N)

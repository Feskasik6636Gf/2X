# 45.70-47.90 "Первой ночью кто-то перелез через ограду."
SHOT = "k16_climb"
import os; B_ = os.environ.get("RC_BLENDER") or os.path.join(os.getcwd(), "blender"); exec(open(os.path.join(B_, "shots_k", "_k.py"), encoding="utf-8").read())
sky("night"); ground(GRASS); CARD_TINT = (0.72, 0.78, 1.0)
potato_field(-6, 6, -7, -1.2, row=0.9, step=0.8)
fence_line((-8, 0), (8, 0), 1.1)
moon_disc((10, 90, 30), 5.0); stars((0, 0, 0), 140, 160)
for i in range(3): hut(-10 + i * 6, 14 + (i % 2) * 2, math.pi + 0.1 * i, lit=True)
hills((0, 10), 50, 7, 21, ("#2a3a5a", "#26345a", "#222e54", "#1e2a50"), 1.0)
c = W(46.8)
o = ch("k16_p", (0.0, 0.9, 0.03), 1.72)
move(o, [(1, (0.4, 0.9, 0.03)), (c - 6, (0.1, 0.7, 0.03)), (c, (0.0, 0.25, 0.55)), (c + 12, (-0.1, -0.35, 0.6)), (c + 20, (-0.2, -0.9, 0.03)), (N, (-0.4, -1.2, 0.03))], "BEZIER")
camera([(1, (0.7, -3.6, 0.75), (0.1, 0.5, 1.0), 30), (N, (0.3, -2.6, 0.9), (-0.1, -0.4, 1.05), 30)], fstop=4.0)
ink_and_comp(fade=(4, 40, 0.6), ink_color=(0.02, 0.03, 0.08)); render(N)

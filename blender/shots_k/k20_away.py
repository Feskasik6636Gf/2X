# 54.80-57.25 "Солдаты честно смотрели в другую сторону."
SHOT = "k20_away"
import os; B_ = os.environ.get("RC_BLENDER") or os.path.join(os.getcwd(), "blender"); exec(open(os.path.join(B_, "shots_k", "_k.py"), encoding="utf-8").read())
sky("night"); ground(GRASS); CARD_TINT = (0.8, 0.82, 1.0)
potato_field(-8, 8, -8, -2.4, row=0.9, step=0.85); fence_line((-9, -1.6), (-1.4, -1.6)); fence_line((1.4, -1.6), (9, -1.6))
sentry_box(-2.4, -0.9, 0.0); lantern_post(2.2, -1.0, True)
stars((0, -10, 0), 140, 160); moon_disc((14, -130, 40), 6.0)
hills((0, -12), 50, 7, 29, ("#2a3a5a", "#26345a", "#222e54", "#1e2a50"))
ch("k20_s0", (-0.75, -0.4, 0.03), 1.78); ch("k20_s1", (0.8, -0.4, 0.03), 1.78)
for i in range(3):
    o = ch("k20_p%d" % i, (5.5 + i * 1.6, -3.2, 0.03), 1.7); move(o, [(1, (5.5 + i * 1.6, -3.2, 0.03)), (N, (-5.0 + i * 1.6, -3.4, 0.03))])
camera([(1, (0, 3.4, 1.55), (0, -0.8, 1.4), 32), (N, (0, 2.5, 1.55), (0, -0.8, 1.45), 36)], fstop=5.6)
ink_and_comp(fade=(4, 40, 0.6), ink_color=(0.02, 0.03, 0.08)); render(N)

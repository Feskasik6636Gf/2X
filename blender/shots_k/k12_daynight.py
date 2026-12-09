# 33.45-37.60 "Днём королевское поле окружала стража, а ночью стражу убирали."
SHOT = "k12_daynight"
import os; B_ = os.environ.get("RC_BLENDER") or os.path.join(os.getcwd(), "blender"); exec(open(os.path.join(B_, "shots_k", "_k.py"), encoding="utf-8").read())
sky("daynight"); ground(GRASS)
potato_field(-8, 8, -10, -2.2, row=0.95, step=0.85); fence_rect(-8.8, 8.8, -11, -1.4)
boxo((50, 1.8, 0.03), (0, 0.4, 0.015), PATH)
sentry_box(-9.8, -0.2, 0.0); sentry_box(9.8, -0.2, 0.0)
hills((0, -12), 60, 7, 11); forest_line(-35, 35, -20, 6, 12, 0.3); palace(30, -80, 1.0, -0.3)
for i in range(3): hut(-24 - i * 6, -20, 0.3, lit=True)
mn = moon_disc((-25, -120, 45), 6.0); keyed(mn, "scale", [(1, (0, 0, 0)), (W(36.0), (0, 0, 0)), (W(36.3), (1, 1, 1))], interp="CONSTANT")
for (x, y) in [(-9.8, -1.2), (9.8, -1.2)]:
    lp = light("POINT", (x, y + 0.6, 1.8), 0, (1.0, 0.72, 0.4), 0.2); keyed(lp, "data.energy", [(W(36.0), 0), (W(36.3), 120)])
day_to_night(W(36.0), W(36.28))
POS = [(-9.6, -3.5), (-9.6, -8.0), (9.6, -3.5), (9.6, -8.0), (-3.2, -11.8), (3.2, -11.8)]
for i, (x, y) in enumerate(POS):
    o = ch("k12_s%d" % i, (x, y, 0.03), 1.78); t0 = W(36.9) + i * 2
    move(o, [(1, (x, y, 0.03)), (t0, (x, y, 0.03)), (N, (x - 9.0, 0.5 + i * 0.3, 0.03))])
camera([(1, (10, 10, 9), (0, -6, 0), 26), (W(35.6), (2, 13, 11), (0, -6, 0), 26), (N, (-7, 11, 10), (-2, -5, 0), 26)], fstop=0)
ink_and_comp(fade=(10, 70, 0.6)); render(N)

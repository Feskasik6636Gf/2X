# 25.25-27.30 "Крестьяне выбрасывали их в канаву."
SHOT = "k09_ditch"
import os; B_ = os.environ.get("RC_BLENDER") or os.path.join(os.getcwd(), "blender"); exec(open(os.path.join(B_, "shots_k", "_k.py"), encoding="utf-8").read())
sky("day"); ground(GRASS)
boxo((30, 2.4, 0.8), (0, -1.8, 0.4), GRASS); boxo((30, 2.0, 0.25), (0, 2.6, 0.12), GRASS)   # low near bank: camera sits in the ditch
boxo((30, 1.4, 0.04), (0, 0, 0.1), mat("water", lambda nt, b: (b.inputs["Base Color"].__setattr__("default_value", hexc("#5c7ca9")), b.inputs["Roughness"].__setattr__("default_value", 0.08))))
for i in range(30): cylo(0.012, rng.uniform(0.4, 0.9), (rng.uniform(-6, 6), rng.choice([-0.62, 0.62]) + rng.uniform(-0.05, 0.05), 0.4), LEAF_L, rot=(rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), 0), verts=5)
for i in range(6): tuber((rng.uniform(-2, 2), rng.uniform(-0.4, 0.4), 0.14), 1.1)
hills((0, -10), 50, 7, 7); tree(-4, -5, 1.2); tree(5, -6, 1.0); hut(1, -9, 0.0, smoke=True)
for i, x in enumerate((-1.4, 0.0, 1.4)):
    ch("k09_p%d" % i, (x, -1.9, 0.8), 1.74)
    t = [W(25.9), W(26.3), W(26.85)][i]
    s_ = sack((0, 0, 0), 0.8, open_=False); keyed(s_, "scale", [(1, (0, 0, 0)), (t + 1, (0, 0, 0)), (t + 2, (0.9, 0.75, 1.15))], interp="CONSTANT")
    move(s_, [(t + 2, (x - 0.3, -1.7, 2.1)), (t + 8, (x - 0.15, -0.9, 1.4)), (t + 14, (x, -0.1, 0.1))])
    keyed(s_, "rotation_euler", [(t + 2, (0, 0, 0)), (t + 14, (1.6, 0.4, 0))])
camera([(1, (0.3, 1.0, 0.42), (0, -1.6, 1.9), 24), (W(26.5), (0.0, 1.1, 0.45), (0, -1.2, 1.4), 24), (N, (-0.4, 1.3, 0.55), (0, -0.3, 0.4), 24)], fstop=5.6)
ink_and_comp(fade=(4, 40, 0.6)); render(N)

# 68.15-69.90 "Но картошка в стране выросла."
SHOT = "k25_country"
import os; B_ = os.environ.get("RC_BLENDER") or os.path.join(os.getcwd(), "blender"); exec(open(os.path.join(B_, "shots_k", "_k.py"), encoding="utf-8").read())
sky("day"); ground(GRASS)
GREEN = [stripe_mat("g1", "#4a7a34", "#6aa444", 9, "X", 0.9, 0.5), stripe_mat("g2", "#3e6a3a", "#5a9a44", 9, "Y", 0.9, 0.5)]
for i in range(-7, 8):
    for j in range(-12, 2):
        if i == 0 or j == -5: continue
        boxo((9.4, 8.4, 0.05), (i * 10, j * 9, 0.03), GREEN[(i + j) % 2])
boxo((200, 1.8, 0.06), (0, -45, 0.04), PATH); boxo((1.8, 200, 0.06), (0, -40, 0.04), PATH)
boxo((200, 5, 0.04), (0, -78, 0.05), mat("river", lambda nt, b: b.inputs["Base Color"].__setattr__("default_value", hexc("#799dc1"))))
potato_field(-5, 5, -6, 0, row=0.95, step=0.85)
for (cx, cy) in [(-30, -30), (25, -20), (-15, -70), (40, -60), (5, -100)]:
    for k_ in range(5): hut(cx + (k_ % 3) * 5.5, cy - (k_ // 3) * 5, rng.uniform(-0.4, 0.4), smoke=True, var=k_)
palace(-40, -130, 1.3, 0.2); hills((0, -80), 120, 7, 33)
camera([(1, (0, 9, 6), (0, -6, 0), 30), (N, (0, 45, 48), (0, -32, 0), 40)], fstop=0)
ink_and_comp(fade=(20, 150, 0.5)); render(N)

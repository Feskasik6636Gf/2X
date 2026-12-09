# 22.95-25.25 "Он рассылал мешки с клубнями по деревням."
SHOT = "k08_roads"
import os; B_ = os.environ.get("RC_BLENDER") or os.path.join(os.getcwd(), "blender"); exec(open(os.path.join(B_, "shots_k", "_k.py"), encoding="utf-8").read())
sky("day"); ground(GRASS)
PATCH = [stripe_mat("p1", "#c7b070", "#e4cd68", 6, "X", 0.9, 1), stripe_mat("p2", "#7a5436", "#9a6c44", 6, "X", 0.9, 1), stripe_mat("p3", "#7ab158", "#89bf6f", 6, "Y", 0.9, 1)]
for i in range(-4, 5):
    for j in range(-6, 2):
        if j in (0,) or i == 0: continue
        boxo((7.6, 6.6, 0.03), (i * 8.2, j * 7.2 - 2, 0.02), PATCH[(i * 3 + j * 7) % 3])
boxo((90, 1.6, 0.04), (0, -2, 0.03), PATH); boxo((1.6, 70, 0.04), (0, -30, 0.03), PATH)
for (cx, cy) in [(-22, -16), (20, -20), (-8, -40), (24, 6)]:
    for k_ in range(4): hut(cx + (k_ % 2) * 5.5, cy - (k_ // 2) * 5, rng.uniform(-0.4, 0.4), smoke=True, var=k_)
    sack((cx + 2.5, cy + 3, 0), 1.0, eagle=True); sack((cx + 3.2, cy + 3.3, 0), 1.0, eagle=True)
for x in range(-40, 41, 5): tree(x + rng.uniform(-1, 1), 2.5 + rng.uniform(0, 2), 1.0)
hills((0, -40), 80, 7, 3)
for (x0, x1, y, d) in [(-26, 10, -2.5, 0), (20, -6, -1.5, 1)]:
    par = bpy.data.objects.new("convoy", None); sc.collection.objects.link(par)
    c = cart(0, 0, 0 if d == 0 else math.pi, load=6); h_ = horse(2.9 if d == 0 else -2.9, 0, 0 if d == 0 else math.pi); c.parent = par; h_.parent = par
    move(par, [(1, (x0, y, 0)), (N, (x1, y, 0))])
camera([(1, (-14, 20, 24), (-10, -6, 0), 45), (N, (6, 18, 22), (4, -6, 0), 45)], fstop=0)
ink_and_comp(fade=(20, 90, 0.5)); render(N)

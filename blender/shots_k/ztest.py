import os, time; B = os.environ.get("RC_BLENDER") or os.path.join(os.getcwd(), "blender")
CITY_MODE = "street"
exec(open(os.path.join(B, "core.py"), encoding="utf-8").read())
exec(open(os.path.join(B, "set_city.py"), encoding="utf-8").read())
N = 30
row(-27, -13.6, 1, 0, 10, 0.0)
for x in (-20, -8, 4, 16): lamp(x, -7.6)
SUN.data.energy = 2.2
camera([(1, (-8.0, 1.2, 1.6), (-8.0, -5, 1.15), 22), (30, (-2.6, 1.2, 1.65), (-2.6, -5, 1.15), 22)], fstop=8.0)
ink_and_comp(fade=(6, 60, 0.6))
t=time.time()
render(N)
open("/tmp/claude-0/s/511618686531/scratchpad/time.txt","w").write(str(time.time()-t))

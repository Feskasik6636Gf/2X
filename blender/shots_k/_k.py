# Shared header for the potato film shots: exec core + Prussia set, shot length from plan.json, word-time helper.
import os, json, math
B = os.environ.get("RC_BLENDER") or os.path.join(os.getcwd(), "blender")
exec(open(os.path.join(B, "core.py"), encoding="utf-8").read())
exec(open(os.path.join(B, "set_prussia.py"), encoding="utf-8").read())
_PL = {s["id"]: s for s in json.load(open(os.path.join(ROOT, "plan.json")))["shots"]}
SH = _PL[SHOT]; N = SH["frames"]; SMOKE_N[0] = N
def W(t): return max(1, round((t - SH["t0"]) * 30) + 1)   # Blender frames start at 1
def ch(track, loc, h=1.75):
    return seqcard(track, loc, h, N)
def move(o, keys, interp="LINEAR"):
    keyed(o, "location", keys, interp)

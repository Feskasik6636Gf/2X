# Build the GitHub Actions matrix from plan.json + render/request.json. Prints matrix=<json> and mode=<mode> for $GITHUB_OUTPUT.
import json, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
plan = {s["id"]: s for s in json.load(open(os.path.join(R, "plan.json")))["shots"]}
req = json.load(open(os.path.join(R, "render", "request.json")))
mode = req.get("mode", "test"); shots = req.get("shots") or list(plan)
inc = []
for sid in shots:
    n = plan[sid]["frames"]
    if mode == "test":
        k = req.get("stills", 4); step = max(1, (n - 1) // (k - 1))
        inc.append(dict(name=sid, shot=sid, f0=1, f1=n, step=step, res=req.get("res", 0.5), fast=1, samples=6))
    else:
        c = req.get("chunk", 40); f, n = req.get("ranges", {}).get(sid, [1, n])   # ranges: re-render only part of a shot
        while f <= n:
            inc.append(dict(name="%s_%04d" % (sid, f), shot=sid, f0=f, f1=min(n, f + c - 1), step=1, res=req.get("res", 1.0), fast=0, samples=req.get("samples", 16))); f += c
print("matrix=" + json.dumps(inc)); print("mode=" + mode); print("tag=" + str(req.get("tag", "run"))); print("reuse=" + str(req.get("reuse_run", "")))

# Picture edit: shots back to back on the voice timeline, every join an 8-frame dissolve made from the outgoing
# shot's handle (PITFALLS 77), one hard cut at the time jump into the first night (k16). Writes public/shots/edit_k.mp4
import json, os, subprocess
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = json.load(open(os.path.join(R, "plan.json"))); S = P["shots"]; H = P["handle"]
HARD = {"k16_climb"}
inp = []; flt = []
for i, s in enumerate(S):
    inp += ["-i", os.path.join(R, "public", "shots", s["id"] + ".mp4")]
    flt.append(f"[{i}:v]fps=30,settb=1/30,format=yuv420p,setpts=PTS-STARTPTS[v{i}]")
prev = "v0"
for i in range(1, len(S)):
    off = S[i]["f0"] / 30.0; d = (1 if S[i]["id"] in HARD else H) / 30.0
    flt.append(f"[{prev}][v{i}]xfade=transition=fade:duration={d:.4f}:offset={off:.4f}[x{i}]"); prev = f"x{i}"
total = sum(s["len"] for s in S)
flt.append(f"[{prev}]trim=end_frame={total},setpts=PTS-STARTPTS[out]")
cmd = ["ffmpeg", "-loglevel", "error", "-y"] + inp + ["-filter_complex", ";".join(flt), "-map", "[out]", "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-pix_fmt", "yuv420p", os.path.join(R, "public", "shots", "edit_k.mp4")]
subprocess.run(cmd, check=True); print("edit frames", total)

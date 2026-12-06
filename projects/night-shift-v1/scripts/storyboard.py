"""Storyboard: first / middle / last frame of every segment in cuts.json, tiled 3 across, 6 segments per sheet."""
import json, subprocess, sys, os, tempfile
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
clips = dict(l.rstrip("\n").split("\t") for l in open(os.path.join(root, "transcript/sheets/index.tsv")))
cuts = json.load(open(os.path.join(root, "transcript/cuts.json")))["segments"]
out = os.path.join(root, "transcript/storyboard"); os.makedirs(out, exist_ok=True)
tmp = tempfile.mkdtemp()
for i, s in enumerate(cuts):
    d = s["end"] - s["start"]
    for j, t in enumerate((s["start"] + 0.05, s["start"] + d / 2, s["end"] - 0.08)):
        lab = f"#{i+1} {s['clip']} {t:.2f} {s['note']}".replace(":", "\\:").replace("'", "")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", os.path.join(root, clips[s["clip"]]),
            "-frames:v", "1", "-vf", f"scale=320:-2,pad=320:180:0:0,drawtext=text='{lab}':x=4:y=4:fontsize=13:fontcolor=yellow:box=1:boxcolor=black@0.6",
            os.path.join(tmp, f"{i:03d}_{j}.png")], check=True)
n = len(cuts); per = 6
for k in range(0, n, per):
    files = [os.path.join(tmp, f"{i:03d}_{j}.png") for i in range(k, min(k + per, n)) for j in range(3)]
    lst = os.path.join(tmp, f"list{k}.txt")
    open(lst, "w").write("".join(f"file '{f}'\n" for f in files))
    rows = (len(files) + 2) // 3
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
        "-vf", f"tile=3x{rows}:padding=3:color=black", "-frames:v", "1", os.path.join(out, f"sb_{k//per+1:02d}.jpg")], check=True)
tot = sum(s["end"] - s["start"] for s in cuts)
print(f"{n} segments, {tot:.1f} s total")

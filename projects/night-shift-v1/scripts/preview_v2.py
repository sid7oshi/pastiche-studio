"""Render what the v2 timeline actually shows/plays, straight from raw media (no Premiere):
picture = V2 where a V2 clip exists, else V1; sound = A1 (the V1 items with audio), silence elsewhere.
Outputs transcript/preview_v2.mp4 (H.264/AAC, frame-exact) and transcript/preview_v2_sheet_*.jpg (2 fps contact sheets).
Usage: python3 scripts/preview_v2.py
"""
import json, os, subprocess
from fractions import Fraction

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = Fraction(24000, 1001)
clips = dict(l.rstrip("\n").split("\t") for l in open(os.path.join(root, "transcript/sheets/index.tsv")))
clips["s11"] = "raw/derived/c11_axe_pov_slow50.mp4"
E = json.load(open(os.path.join(root, "transcript/edit_v2.json")))
END = E["end_frame"]
items = E["items"]

# visible picture per frame range
def topmost(f):
    for tr in ("V2", "V1"):
        for it in items:
            if it["track"] == tr and it["at"] <= f < it["at"] + it["out"] - it["in"]:
                return it
    return None
segs, f = [], 0
while f < END:
    it = topmost(f)
    g = f + 1
    while g < END and topmost(g) is it:
        g += 1
    segs.append((f, g, it))
    f = g

inputs, filt, vlab = [], [], []
def inp(path):
    if path not in inputs:
        inputs.append(path)
    return inputs.index(path)
sec = lambda fr: float(Fraction(fr) / FPS)
for k, (a, b, it) in enumerate(segs):
    n = b - a
    if it is None:
        filt.append(f"color=black:s=1280x674:r=24000/1001,trim=end_frame={n},setsar=1[v{k}]")
    else:
        src = it["in"] + (a - it["at"])
        i = inp(clips[it["clip"]])
        filt.append(f"[{i}:v]trim=start_frame={src}:end_frame={src + n},setpts=PTS-STARTPTS,"
                    f"scale=1280:674:force_original_aspect_ratio=increase,crop=1280:674,setsar=1[v{k}]")
    vlab.append(f"[v{k}]")
filt.append("".join(vlab) + f"concat=n={len(segs)}:v=1:a=0,fade=t=out:st={sec(END) - 1.25}:d=1.25[vout]")  # matches the Dip to Black in Premiere

# audio: A1 items placed at their timeline positions over silence
alab = []
for k, it in enumerate([x for x in items if x["track"] == "V1" and x.get("audio", True)]):
    i = inp(clips[it["clip"]])
    d = int(sec(it["at"]) * 1000)
    filt.append(f"[{i}:a]atrim=start={sec(it['in'])}:end={sec(it['out'])},asetpts=PTS-STARTPTS,"
                f"aresample=48000,afade=t=in:d=0.01,afade=t=out:st={sec(it['out'] - it['in']) - 0.01}:d=0.01,adelay={d}|{d}[a{k}]")
    alab.append(f"[a{k}]")
filt.append(f"anullsrc=r=48000:cl=stereo,atrim=end={sec(END)}[sil]")
filt.append("[sil]" + "".join(alab) + f"amix=inputs={len(alab) + 1}:normalize=0:duration=first[aout]")

out = os.path.join(root, "transcript/preview_v2.mp4")
cmd = ["ffmpeg", "-v", "error", "-y"]
for p in inputs:
    cmd += ["-i", os.path.join(root, p)]
cmd += ["-filter_complex", ";".join(filt), "-map", "[vout]", "-map", "[aout]", "-c:v", "libx264", "-crf", "18",
        "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-fps_mode", "passthrough", out]
subprocess.run(cmd, check=True)
nb = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                     "stream=nb_read_frames", "-of", "csv=p=0", out], capture_output=True, text=True).stdout.strip()
print(f"preview: {out}  frames {nb} (planned {END})")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-vf",
                "fps=2,scale=240:126,drawtext=text='%{pts\\:hms}':x=3:y=3:fontsize=12:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=8x6:padding=2",
                os.path.join(root, "transcript/preview_v2_sheet_%02d.jpg")], check=True)

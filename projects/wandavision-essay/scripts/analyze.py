"""Per-clip facts for the edit, without anyone watching the video.
For each media/wandavision/src/*.mp4: duration, coded size, active-picture aspect (cropdetect),
colour vs B&W (mean saturation), shot cuts (scene score), and a word-timed whisper transcript.
usage: tools/.venv/bin/python -I projects/wandavision-essay/scripts/analyze.py [tag ...]
out:   media/wandavision/meta/<tag>.json  + one summary line per clip on stdout
"""
import json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC, META = ROOT / 'media/wandavision/src', ROOT / 'media/wandavision/meta'
META.mkdir(parents=True, exist_ok=True)


def ff(args):
    return subprocess.run(['ffmpeg', '-hide_banner', '-nostats', *args], capture_output=True, text=True).stderr


def probe(p):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'quiet', '-print_format', 'json', '-show_streams', '-show_format', str(p)],
                                  capture_output=True, text=True).stdout)
    v = next(s for s in j['streams'] if s['codec_type'] == 'video')
    return float(j['format']['duration']), int(v['width']), int(v['height'])


def crop_and_sat(p, dur):
    # sample 1 frame/2 s at 480 wide: cropdetect + signalstats saturation
    err = ff(['-i', str(p), '-vf', 'fps=0.5,scale=480:-2,cropdetect=limit=30:round=2:reset=1,signalstats,metadata=print', '-f', 'null', '-'])
    crops = re.findall(r'crop=(\d+):(\d+):(\d+):(\d+)', err)
    sats = [float(x) for x in re.findall(r'lavfi\.signalstats\.SATAVG=([\d.]+)', err)]
    w, h = 480, None
    if crops:
        # most common crop
        from collections import Counter
        c = Counter((int(a), int(b), int(x), int(y)) for a, b, x, y in crops).most_common(1)[0][0]
        aspect = round(c[0] / c[1], 2)
    else:
        aspect, c = None, None
    bw_frac = round(sum(s < 6 for s in sats) / max(len(sats), 1), 2)
    return aspect, round(sum(sats) / max(len(sats), 1), 1), bw_frac, c


def cuts(p):
    err = ff(['-i', str(p), '-vf', "scale=320:-2,select='gt(scene,0.32)',showinfo", '-an', '-f', 'null', '-'])
    return [round(float(t), 2) for t in re.findall(r'pts_time:([\d.]+)', err)]


def transcribe(p):
    import mlx_whisper
    r = mlx_whisper.transcribe(str(p), path_or_hf_repo='mlx-community/whisper-large-v3-turbo', word_timestamps=True,
                               language='en', verbose=None)
    return [{'s': round(s['start'], 2), 'e': round(s['end'], 2), 't': s['text'].strip()} for s in r['segments']]


tags = sys.argv[1:] or sorted(x.stem for x in SRC.glob('*.mp4'))
for tag in tags:
    out = META / f'{tag}.json'
    if out.exists():
        m = json.loads(out.read_text())
    else:
        p = SRC / f'{tag}.mp4'
        if not p.exists():
            print('missing', tag); continue
        dur, W, H = probe(p)
        aspect, sat, bw, c480 = crop_and_sat(p, dur)
        k = W / 480
        crop = [round(v * k) for v in (c480[2], c480[3], c480[0], c480[1])] if c480 else [0, 0, W, H]  # x y w h (source px)
        lufs = float((re.findall(r'I:\s+(-?[\d.]+) LUFS', ff(['-i', str(p), '-vn', '-af', 'ebur128', '-f', 'null', '-'])) or ['-70'])[-1])
        c = cuts(p)
        info = SRC / f'{tag}.info.json'
        title = json.loads(info.read_text()).get('title', '') if info.exists() else ''
        url = json.loads(info.read_text()).get('webpage_url', '') if info.exists() else ''
        m = dict(tag=tag, title=title, url=url, dur=round(dur, 2), size=[W, H], crop=crop, lufs=lufs, active_aspect=aspect, sat=sat, bw_frac=bw,
                 cuts=c, asl=round(dur / (len(c) + 1), 2), transcript=transcribe(p))
        out.write_text(json.dumps(m, indent=1))
    print(f"{m['tag']:<18} {m['dur']:>7.1f}s {m['size'][0]}x{m['size'][1]} aspect={m['active_aspect']} crop={m.get('crop')} L={m.get('lufs')} sat={m['sat']} "
          f"bw={m['bw_frac']} cuts={len(m['cuts'])} asl={m['asl']} | {m['title'][:60]}")

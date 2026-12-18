"""Timeline builder for the STAY TUNED essay. A plan (plan_p1.py / plan_p2.py) is a list of segments:
  ('vo', a, b)                         VO file seconds [a,b) placed at the playhead
  ('sync', tag, a, b, {ov:[(rel,d,dict)], vol:dB, shot:{...}})   clip with its own sound, full frame
  ('gap', d, {ov:[(rel,d,dict)], shot:{...}, sfx:[(rel,file,dB)]})
plus SHOTS [(v, tag, in, {opts})] and OVS [(v0, v1, dict)] in VO time, and SFX [(v, file, dB)] in VO time.
Writes Knock On/src/wv/pN.json (the Remotion TL) and prints the timeline + loudness plan.
Mix law (BIBLE): VO −16 LUFS; sync evidence −18; bed 20 LU under VO when VO plays, 12 under in gaps, out under sync.
"""
import json, re, subprocess
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
META = ROOT / 'media/wandavision/meta'
PUB = ROOT / 'Knock On/public'
VO_L, SYNC_L, BED_UNDER, BED_GAP = -16.0, -18.0, -36.0, -28.0

LABELS = {
    'ref_lucy': ('I Love Lucy', 'CBS · 1951'), 'ref_lucy_open': ('I Love Lucy, original opening', 'CBS · 1951 · Philip Morris'),
    'ref_bewitched': ('Bewitched', 'ABC · 1964'), 'ref_jeannie': ('I Dream of Jeannie', 'NBC · 1965'),
    'ref_addams': ('The Addams Family', 'ABC · 1964'), 'ref_brady': ('The Brady Bunch', 'ABC · 1969'),
    'ref_aitf': ('All in the Family', 'CBS · 1971'), 'ref_dvd': ('The Dick Van Dyke Show', 'CBS · 1961'),
    'ref_tv1950s': ('Family watching television', 'Archive film · 1950s'), 'ref_ads1950s': ('Television commercials', 'Archive · 1950s'),
    'ref_laughbox': ('The "laff box"', "Charley Douglass's laugh machine"), 'ref_familyties': ('Family Ties', 'NBC · 1982'),
    'ref_fullhouse': ('Full House', 'ABC · 1987'), 'ref_growingpains': ('Growing Pains', 'ABC · 1985'),
    'ref_malcolm': ('Malcolm in the Middle', 'Fox · 2000'), 'ref_freshprince': ('The Fresh Prince of Bel-Air', 'NBC · 1990'),
    'ref_friends': ('Friends', 'NBC · 1994'), 'ref_modern': ('Modern Family', 'ABC · 2009'), 'ref_office': ('The Office', 'NBC · 2005'),
}


@lru_cache(None)
def meta(tag):
    p = META / f'{tag}.json'
    return json.loads(p.read_text()) if p.exists() else None


def ff_lufs(path, a=None, d=None):
    args = ['ffmpeg', '-hide_banner', '-nostats']
    if a is not None: args += ['-ss', str(a), '-t', str(d)]
    args += ['-i', str(path), '-vn', '-af', 'ebur128', '-f', 'null', '-']
    err = subprocess.run(args, capture_output=True, text=True).stderr
    i = re.findall(r'I:\s+(-?[\d.]+) LUFS', err)
    return float(i[-1]) if i else -70.0


def ff_peak(path):
    err = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(path), '-af', 'volumedetect', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = re.findall(r'max_volume:\s*(-?[\d.]+) dB', err)
    return float(m[-1]) if m else 0.0


def shot_dict(tag, t, d, inn, o):
    if tag is None:
        return None
    m = meta(tag) or {}
    src = o.get('src', f'wv/{tag}.mp4')
    size = o.get('size', m.get('size', [1920, 1080]))
    crop = o.get('crop', m.get('crop', [0, 0, size[0], size[1]]))
    lab = o.get('label'); met = o.get('meta')
    if lab is None:
        if tag.startswith('wv_') or tag.startswith('gato'):
            lab, met = 'WandaVision', (f"Ep. {o['ep']} · " if 'ep' in o else '') + 'Disney+ · 2021'
        elif tag in LABELS:
            lab, met = LABELS[tag]
    s = dict(t=round(t, 3), d=round(d, 3), src=src, size=size, crop=crop, **{'in': round(inn, 3)})
    for k in ('slot', 'push', 'focus', 'fx', 'rate'):
        if k in o: s[k] = o[k]
    if lab and not o.get('notag'): s['label'], s['meta'] = lab, met
    return s


def build(plan, SHOTS, OVS, SFX, vo_file, out_name, beds, tail=0.0):
    fps = 24
    SFX = list(SFX)
    T = 0.0
    blocks = []      # (vo_a, vo_b, T0)
    shots, ovs, aud = [], [], []
    sync_spans = []  # (T0, T1) where bed ducks out
    vo_path = ROOT / 'media/wandavision/audio' / vo_file
    vo_gain = min(20.0, VO_L - ff_lufs(vo_path))
    for seg in plan:
        kind = seg[0]
        if kind == 'vo':
            a, b = seg[1], seg[2]
            blocks.append((a, b, T))
            aud.append(dict(t=round(T, 3), d=round(b - a, 3), src=f'wv_audio/{vo_file}', **{'in': a}, stem='vo',
                            pts=[[0, vo_gain], [b - a, vo_gain]]))
            T += b - a
        elif kind == 'sync':
            tag, a, b, o = seg[1], seg[2], seg[3], (seg[4] if len(seg) > 4 else {})
            d = b - a
            sh = shot_dict(tag, T, d, a, o.get('shot', {}))
            shots.append(sh)
            g = SYNC_L - ff_lufs(ROOT / f'media/wandavision/src/{tag}.mp4', a, d) + o.get('vol', 0)
            g = min(g, 14)
            aud.append(dict(t=round(T, 3), d=round(d, 3), src=f'wv/{tag}.mp4', **{'in': a}, stem='sync',
                            pts=[[0, -60], [0.06, g], [d - 0.12, g], [d, -60]]))
            for rel, dd, ov in o.get('ov', []):
                ovs.append(dict(t=round(T + rel, 3), d=dd, **ov))
            sync_spans.append((T, T + d))
            T += d
        elif kind == 'gap':
            d, o = seg[1], (seg[2] if len(seg) > 2 else {})
            if 'shot' in o:
                so = o['shot']
                shots.append(shot_dict(so['tag'], T, d, so['in'], so))
            for rel, dd, ov in o.get('ov', []):
                ovs.append(dict(t=round(T + rel, 3), d=dd, **ov))
            for rel, f, db in o.get('sfx', []):
                SFX.append(('T', T + rel, f, db))
            T += d
    total = T + tail

    def v2T(v):
        for a, b, T0 in blocks:
            if a - 1e-6 <= v <= b + 1e-6:
                return T0 + (v - a)
        raise ValueError(f'VO time {v} not in any VO block')

    # shots in VO time: each lasts until the next shot in the same block, or the block end
    by_block, rights = {}, []
    for v, tag, inn, o in SHOTS:
        if o.get('slot') == 'right':
            rights.append((v, tag, inn, o)); continue
        bi = next(i for i, (a, b, _) in enumerate(blocks) if a - 1e-6 <= v < b)
        by_block.setdefault(bi, []).append((v, tag, inn, o))
    for bi, lst in by_block.items():
        lst.sort(key=lambda x: x[0])
        a, b, T0 = blocks[bi]
        for j, (v, tag, inn, o) in enumerate(lst):
            v1 = lst[j + 1][0] if j + 1 < len(lst) else b
            sh = shot_dict(tag, T0 + v - a, v1 - v, inn, o)
            if sh: shots.append(sh)
    for v, tag, inn, o in rights:  # diptych partner: same span as the left panel that starts at ~v
        left = next(x for x in shots if x and x.get('slot') == 'left' and abs(x['t'] - v2T(v)) < 0.01)
        shots.append(shot_dict(tag, left['t'], left['d'], inn, o))
    for v0, v1, ov in OVS:
        t0 = v2T(v0); t1 = v2T(v1) if v1 is not None else t0 + ov.pop('dur')
        ovs.append(dict(t=round(t0, 3), d=round(t1 - t0, 3), **ov))
    # sfx
    for item in SFX:
        if item[0] == 'T':
            _, t, f, db = item
        else:
            v, f, db = item; t = v2T(v)
        p = PUB / 'audio' / f
        g = min(12.0, (-12 + db) - ff_peak(p))   # SFX peaks at -12 dBFS (+db trim), well under the VO
        dur = float(subprocess.run(['ffprobe', '-v', 'quiet', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)], capture_output=True, text=True).stdout)
        aud.append(dict(t=round(t, 3), d=round(dur, 3), src=f'audio/{f}', **{'in': 0}, stem='sfx', pts=[[0, g], [dur, g]]))
    # beds: (T0, T1, file, in) ; gain points follow VO / sync / gaps
    for T0, T1, f, inn in beds:
        T1 = min(T1, total)
        bl = ff_lufs(ROOT / 'media/wandavision/audio' / f)
        bl = bl if bl > -60 else -20.0
        def level(t):
            if any(s0 - 0.15 <= t <= s1 + 0.15 for s0, s1 in sync_spans): return -70
            if any(B0 - 0.25 <= t <= B0 + (b - a) + 0.25 for a, b, B0 in blocks): return BED_UNDER - bl
            return BED_GAP - bl
        pts, t = [], T0
        while t <= T1 + 1e-6:
            pts.append([round(t - T0, 3), round(level(t), 2)]); t += 0.1
        # fades in/out
        pts[0][1] = -70
        if len(pts) > 15: pts[-1][1] = -70; pts[-8][1] = min(pts[-8][1], pts[-15][1])
        aud.append(dict(t=round(T0, 3), d=round(T1 - T0, 3), src=f'wv_audio/{f}', **{'in': inn}, stem='bed', pts=pts))
    tl = dict(fps=fps, dur=round(total, 3), shots=sorted(shots, key=lambda s: s['t']), overlays=ovs, audio=aud)
    (ROOT / 'Knock On/src/wv' / out_name).write_text(json.dumps(tl))
    print(f'{out_name}: {total:.1f}s = {int(total // 60)}:{total % 60:04.1f}  shots {len(shots)}  overlays {len(ovs)}  audio {len(aud)}')
    gaps = []
    ss = sorted(shots, key=lambda s: s['t'])
    for i in range(len(ss) - 1):
        e = ss[i]['t'] + ss[i]['d']
        if ss[i + 1]['t'] - e > 0.05: gaps.append((round(e, 2), round(ss[i + 1]['t'], 2)))
    print('  picture gaps (black unless an overlay covers them):', gaps)
    return tl, v2T

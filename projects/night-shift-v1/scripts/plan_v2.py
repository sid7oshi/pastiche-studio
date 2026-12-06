"""NIGHT SHIFT v2 — edit plan. Writes transcript/edit_v2.json for scripts/build_v2.mjs.

Story: cold open on the axe-man hunting her (loading dock) -> smash cut to the kitchen, morning after ->
she tells her roommate "I just had the weirdest dream ever" -> her voice (A1) carries the flashback, laid
over it on V2 with no scratch audio (every action clip has crew talk on it) -> "about to swing his axe"
plays as a half-speed POV -> "I woke up" hard-cuts to her gasping awake in bed -> back in the kitchen,
the tea, she looks over her shoulder -> the mask. Fade to black.

All times below are SOURCE seconds; the timeline is computed from the A-roll pieces (the 'spine').
Word times come from transcript/words_c07.json (WhisperX).
"""
import json, os
from fractions import Fraction

FPS = Fraction(24000, 1001)
F = lambda s: int(round(Fraction(s).limit_denominator(100000) * FPS)) if not isinstance(s, int) else s

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------------------------------------------------------------------------------------------
# 1) SPINE: pieces that carry sound, in order, on V1+A1. (clip, src_in, src_out, note)
#    Gaps between pieces = held silence (the location sound is gated to about -84 dB between lines anyway).
# ---------------------------------------------------------------------------------------------
spine = [
    ("c05", 60.40, 66.50, "COLD OPEN: she sprints out of the dark, he is right behind her with the axe, he charges the lens", 0.0),
    # kitchen, her close-up take (236.6-270.9): "Hey." "Hey." "I just had the weirdest dream ever. I... was in this warehouse and..."
    ("c07", 235.00, 243.95, "K: 'Hey' / 'Hey' / 'I just had the weirdest dream ever. I was in this warehouse and...'", 0.0),
    # held silence: she hides (gap 9.5 s)
    ("c07", 244.40, 250.40, "VO: 'there was this maniac in a yellow suit, and he was chasing me... I just couldn't get away.'", 10.5),
    ("c07", 250.40, 256.00, "VO: 'And he was chasing me just all through the warehouse, and we went up these stairs,'", 0.0),
    # held silence: the stairs (gap 2.4 s), then a line from the wide take
    ("c07", 123.70, 125.88, "VO (wide take): 'Like, every time I turned around, he was just right there.'", 2.4),
    # held silence: the window room (gap 6.0 s)
    ("c07", 256.00, 261.20, "VO: 'and he... got on top of me and was about to swing his axe'", 7.0),
    # held silence: the slow-motion swing (gap 3.4 s)
    ("c07", 261.20, 276.30, "VO/K: 'and do me in, and then all of a sudden it was like I woke up. But it was so crazy.' 'That's terrible.' "
                            "'Yeah, it seems so real.' 'You need this more than I do.' 'Thanks.' + silence", 3.4),
]

items, t = [], 0  # t in frames
anchor = {}       # (clip, src seconds) -> timeline frame, for the spine
spans = []
for clip, a, b, note, gap in spine:
    t += F(gap)
    items.append(dict(track="V1", clip=clip, **{"in": F(a), "out": F(b)}, at=t, audio=True, note=note))
    spans.append((clip, F(a), F(b), t))
    t += F(b) - F(a)
END_SPINE = t

def T(clip, src):
    """Timeline frame where spine source time `src` of `clip` plays."""
    f = F(src)
    for c, a, b, at in spans:
        if c == clip and a <= f <= b:
            return at + f - a
    raise ValueError(f"{clip} {src} not on the spine")

# ---------------------------------------------------------------------------------------------
# 2) PICTURE over the spine on V2 (silent). Each shot: (start_on_timeline, clip, src_in, note); a shot runs
#    until the next shot starts. None in the clip slot = reveal V1 (her close-up, in sync).
# ---------------------------------------------------------------------------------------------
K = lambda s: T("c07", s)          # kitchen close-up take word time -> timeline
cuts = [
    (K(235.00), "c07", 279.2, "kettle on the stove, morning quiet ('Hey.' 'Hey.' off screen)"),
    (K(238.00), None, None,   "HER CU: 'I just had the weirdest dream ever.'"),
    (K(240.15), "c07", 330.35, "roommate CU, listening (her pause)"),
    (K(241.80), "c03", 114.0,  "FLASHBACK: empty aisle, light through the fog  ('...was in this warehouse')"),
    (K(243.95) + 0,              "c08", 19.4,  "she slips in behind the cabinet, glancing back"),
    (K(243.95) + F(3.2),         "c06", 48.4,  "CU: she listens, eyes up"),
    (K(243.95) + F(5.9),         "c03", 20.6,  "wide: a masked figure searching the aisles in the fog"),
    (K(243.95) + F(8.3),         "c06", 42.0,  "CU: hand over her mouth, holding her breath"),
    (K(244.40),        "c01", 66.4,  "he emerges from the fog with the hatchet, turns to the lens ('there was this maniac in a yellow suit')"),
    (K(247.55),        "c03", 147.0, "she looks over her shoulder, he's coming down the aisle, she bolts — one unbroken take ('...chasing me... couldn't get away')"),
    (K(251.90),        "c03", 153.4, "he rushes past the lens, axe up ('...chasing me just all through the warehouse')"),
    (K(254.10),        "c09", 150.2, "warehouse: she runs at the lens, him behind her in the dark"),
    (K(255.40),        "c10", 38.0,  "the stairs: she races up, he follows with the axe ('...we went up these stairs')"),
    (T("c07", 123.70) - F(0.4),  "c10", 64.2,  "she scrambles up and looks back ('every time I turned around...')"),
    (T("c07", 125.00),           "c10", 67.2,  "...he was right there"),
    (T("c07", 125.88) + F(0.6),  "c11", 24.3,  "window room: she bursts in, he's in the doorway behind her"),
    (T("c07", 125.88) + F(3.4),  "c11", 190.8, "he strides in, axe raised"),
    (K(256.10) - F(1.7),         "c11", 108.6, "struggle, he takes her down ('and he...')"),
    (K(257.90),        "c11", 372.2, "overhead: pinned under the axe handle ('got on top of me')"),
    (K(259.15),        "c11", 384.2, "she looks up at him, terrified ('and was about to')"),
    (K(260.20),        "s11", 1.80,  "HER POV, half speed: the mask stares down, the axe goes up and comes down ('swing his axe ... and do me in')"),
    (K(262.00),        "c02", 111.85, "BED: she gasps awake ('and then all of a sudden it was like I woke up')"),
    (K(264.90),        None, None,    "HER CU: 'But it was so crazy.'"),
    (K(266.40),        "c07", 399.17, "roommate CU: 'That's terrible.' (same line, her close-up take, word-aligned)"),
    (K(267.55),        None, None,    "HER CU: 'Yeah, it seems so real.'"),
    (K(269.45),        "c07", 400.94, "roommate CU: 'You need this more than I do.' (word-aligned)"),
    (K(270.60),        None, None,    "HER CU: 'Thanks.' — she looks down into the mug"),
    (K(272.30),        "c07", 284.4,  "the kettle: steam starting to rise"),
    (K(274.20),        "c07", 216.6,  "she turns and looks over her shoulder"),
    (END_SPINE,        "c01", 340.30, "THE MASK. (fade to black)"),
]
END = END_SPINE + F(2.6)

for k, (start, clip, src, note) in enumerate(cuts):
    stop = cuts[k + 1][0] if k + 1 < len(cuts) else END
    if stop <= start:
        raise ValueError(f"non-positive shot: {note}")
    if clip is None:
        continue
    items.append(dict(track="V2", clip=clip, **{"in": F(src), "out": F(src) + (stop - start)}, at=start, audio=False, note=note))

json.dump({"name": "NIGHT SHIFT v2", "fps": "24000/1001", "end_frame": END, "items": items},
          open(os.path.join(root, "transcript/edit_v2.json"), "w"), indent=1)

fmt = lambda f: f"{int(f / FPS // 60)}:{float(f / FPS % 60):05.2f}"
print(f"{len(items)} items, runtime {fmt(END)}")
for it in sorted(items, key=lambda i: (i["at"], i["track"])):
    print(f"{fmt(it['at'])}  {it['track']}  {it['clip']:3s} {float(it['in']/FPS):7.2f}-{float(it['out']/FPS):7.2f}  {float((it['out']-it['in'])/FPS):4.1f}s  {it['note']}")

# ElevenLabs alignment -> words json (drops audio tags and dashes; spoken numbers become digits for captions)
# usage: python3 vo/el_words.py <alignment.json> [out.json=vo/words.json]
import json, re, sys
src = json.load(open(sys.argv[1]))
dst = sys.argv[2] if len(sys.argv) > 2 else 'vo/words.json'
out = []
for w in src:
    t = w['text']
    if t.startswith('[') or t.endswith(']') or t in ('—', '-'):
        continue
    out.append({'w': t, 's': round(w['start'], 3), 'e': round(w['end'], 3)})
# spoken phrase -> caption token (longest first). The last word's punctuation is kept.
PHRASES = [
    ('three point seven nine billion dollars', '$3.79 billion'),
    ('one and a half million', '1.5 million'),
    ('three point nine million', '3.9 million'),
    ('eighty-three dollars', '$83'),
    ('fifty percent', '50%'), ('sixteen percent', '16%'),
    ('one billion', '1 billion'),
    ('eight hours', '8 hours'),
    # EP03
    ('forty-two percent', '42%'), ('twenty twenty-three', '2023'), ('two hundred', '200'),
    ('fifty-two lakh', '52 lakh'),
]
PHRASES = [(p.split(), r) for p, r in sorted(PHRASES, key=lambda x: -len(x[0].split()))]
bare = lambda s: re.sub(r'[.,?!:…]+$', '', s.lower())
merged, i = [], 0
while i < len(out):
    for words, rep in PHRASES:
        seg = out[i:i + len(words)]
        if len(seg) == len(words) and [bare(x['w']) for x in seg] == words:
            tail = re.search(r'[.,?!:…]+$', seg[-1]['w'])
            merged.append({'w': rep + (tail.group(0) if tail else ''), 's': seg[0]['s'], 'e': seg[-1]['e']})
            i += len(words); break
    else:
        w = out[i]
        if w['w'].lower().startswith('thirty-two'):
            w = {**w, 'w': '32' + w['w'][len('thirty-two'):]}
        merged.append(w); i += 1
json.dump(merged, open(dst, 'w'), indent=0)
print(len(merged), 'words ->', dst, '· last end', merged[-1]['e'])

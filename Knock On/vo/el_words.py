# ElevenLabs alignment -> vo/words.json (drops audio tags and dashes; numbers become digits for captions)
import json, re, sys
src = json.load(open(sys.argv[1]))
out = []
for w in src:
    t = w['text']
    if t.startswith('[') or t.endswith(']') or t in ('—', '-'):
        continue
    out.append({'w': t, 's': round(w['start'], 3), 'e': round(w['end'], 3)})
NUM = {'fifty': '50', 'sixteen': '16'}
merged = []
i = 0
while i < len(out):
    w = out[i]
    k = w['w'].lower()
    if k in NUM and i + 1 < len(out) and out[i + 1]['w'].lower().startswith('percent'):
        tail = re.sub(r'(?i)percent', '', out[i + 1]['w'])
        merged.append({'w': NUM[k] + '%' + tail, 's': w['s'], 'e': out[i + 1]['e']}); i += 2; continue
    if k.startswith('thirty-two'):
        w = {**w, 'w': '32' + w['w'][len('thirty-two'):]}
    merged.append(w); i += 1
json.dump(merged, open('vo/words.json', 'w'), indent=0)
print(len(merged), 'words, last end', merged[-1]['e'])

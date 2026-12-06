# Flags every T anchor in src/timing.ts that does not resolve in src/words.json (it would silently use its fallback).
import json, re
words = json.load(open('src/words.json'))
norm = lambda s: re.sub(r'[^a-z0-9₹%]', '', s.lower())
src = open('src/timing.ts').read()
bad = 0
for name, w, n, fb in re.findall(r"(\w+): W\(['\"](.+?)['\"], (\d+), ([\d.]+)\)", src):
    hits = [x for x in words if norm(x['w']) == norm(w)]
    ok = len(hits) >= int(n)
    t = hits[int(n) - 1]['s'] if ok else None
    if not ok: bad += 1
    print(f"{'OK ' if ok else 'MISS'} {name:10s} {w!r:12s} #{n} -> {t}  (fallback {fb})")
print('misses:', bad)

"""Transcribe a VO take with word timestamps and score it against the script.
usage: tools/.venv/bin/python -I vo_words.py <take.mp3> <script.txt> <out_words.json>
prints: duration, WPM, word error rate, spoken tag words, longest pauses."""
import json, re, sys, difflib
import mlx_whisper
take, script, out = sys.argv[1:4]
r = mlx_whisper.transcribe(take, path_or_hf_repo='mlx-community/whisper-large-v3-turbo', word_timestamps=True, language='en',
                           condition_on_previous_text=False, initial_prompt='WandaVision, Spigel, Bewitched, Strucker, Westview, Geraldine, Ultron, Lotz, Mittell, Hutcheon, Boym.')
words = [{'w': w['word'].strip(), 's': round(w['start'], 3), 'e': round(w['end'], 3)} for s in r['segments'] for w in s.get('words', [])]
json.dump(words, open(out, 'w'), indent=0)
norm = lambda t: re.sub(r"[^a-z0-9' ]", ' ', t.lower()).split()
ref = norm(re.sub(r'\[[^\]]*\]', ' ', open(script).read()))
hyp = norm(' '.join(w['w'] for w in words))
sm = difflib.SequenceMatcher(a=ref, b=hyp, autojunk=False)
errs = [(op, ' '.join(ref[i1:i2]), ' '.join(hyp[j1:j2])) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != 'equal']
wer = sum(max(i2 - i1, j2 - j1) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != 'equal') / len(ref)
tags = set(norm(' '.join(re.findall(r'\[([^\]]*)\]', open(script).read()))))
dur = words[-1]['e']
gaps = sorted(((words[i + 1]['s'] - words[i]['e'], words[i]['w'], words[i]['s']) for i in range(len(words) - 1)), reverse=True)[:6]
print(f'{take}: {dur:.1f}s  {len(hyp) / dur * 60:.0f} wpm  WER {wer:.3f}')
print('  diffs:', errs[:14])
print('  longest gaps:', [(round(g, 2), w, t) for g, w, t in gaps])

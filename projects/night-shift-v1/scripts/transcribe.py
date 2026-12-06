"""Transcribe one raw clip with WhisperX large-v3 (CPU int8) + word alignment.
Usage: <whisperx venv python> scripts/transcribe.py <clip id>   -> transcript/words_<id>.json
Skips clips already transcribed."""
import json, os, subprocess, sys
try:
    import certifi; os.environ.setdefault("SSL_CERT_FILE", certifi.where())  # python.org builds ship without root certs
except ImportError:
    pass
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cid = sys.argv[1]
out = os.path.join(root, "transcript", f"words_{cid}.json")
if os.path.exists(out):
    print("already transcribed:", out); sys.exit(0)
clips = dict(l.rstrip("\n").split("\t") for l in open(os.path.join(root, "transcript/sheets/index.tsv")))
wav = os.path.join(root, "transcript", f"audio_{cid}.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(root, clips[cid]), "-vn", "-ac", "1", "-ar", "16000", wav], check=True)
import whisperx
audio = whisperx.load_audio(wav)
model = whisperx.load_model("large-v3", "cpu", compute_type="int8", language="en")
res = model.transcribe(audio, batch_size=8, language="en")
json.dump({"clip": cid, "segments": res["segments"]}, open(out.replace("words_", "raw_"), "w"), indent=1)
align, meta = whisperx.load_align_model(language_code="en", device="cpu")
res = whisperx.align(res["segments"], align, meta, audio, "cpu", return_char_alignments=False)
json.dump({"clip": cid, "segments": res["segments"]}, open(out, "w"), indent=1)
for s in res["segments"]:
    print(f"{s['start']:7.2f}-{s['end']:7.2f}  {s['text'].strip()}")

# VO loudness per video frame -> envelope json (drives the host's mouth); copies the words json next to it.
# usage: python vo/envelope.py [audio=public/audio/vo.wav] [words=vo/words.json] [outdir=src]
import json, subprocess, numpy as np, sys
a = sys.argv[1:] + [None] * 3
audio, words_in, outdir = a[0] or 'public/audio/vo.wav', a[1] or 'vo/words.json', a[2] or 'src'
FPS=30
raw=subprocess.run(['ffmpeg','-v','error','-i',audio,'-ac','1','-ar','24000','-f','f32le','-'],capture_output=True).stdout
x=np.frombuffer(raw,np.float32); hop=24000//FPS
n=len(x)//hop; rms=np.array([np.sqrt(np.mean(x[i*hop:(i+1)*hop]**2)) for i in range(n)])
db=20*np.log10(rms+1e-6); lo,hi=np.percentile(db[db>-60],[20,97]) if (db>-60).any() else (-50,-10)
env=np.clip((db-lo)/(hi-lo),0,1); env[db<-45]=0
json.dump([round(float(v),2) for v in env],open(f'{outdir}/envelope.json','w'))
words=json.load(open(words_in)); json.dump(words,open(f'{outdir}/words.json','w'))
print(n,'frames', round(n/FPS,2),'s ->', outdir)

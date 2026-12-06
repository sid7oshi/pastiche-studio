# VO loudness per video frame -> src/envelope.json (drives the host's mouth). Re-run after replacing public/audio/vo.wav.
import json, subprocess, numpy as np, sys
FPS=30
raw=subprocess.run(['ffmpeg','-v','error','-i','public/audio/vo.wav','-ac','1','-ar','24000','-f','f32le','-'],capture_output=True).stdout
x=np.frombuffer(raw,np.float32); hop=24000//FPS
n=len(x)//hop; rms=np.array([np.sqrt(np.mean(x[i*hop:(i+1)*hop]**2)) for i in range(n)])
db=20*np.log10(rms+1e-6); lo,hi=np.percentile(db[db>-60],[20,97]) if (db>-60).any() else (-50,-10)
env=np.clip((db-lo)/(hi-lo),0,1); env[db<-45]=0
json.dump([round(float(v),2) for v in env],open('src/envelope.json','w'))
words=json.load(open('vo/words.json')); json.dump(words,open('src/words.json','w'))
print(n,'frames', round(n/FPS,2),'s')

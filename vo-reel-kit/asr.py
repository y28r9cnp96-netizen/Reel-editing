from faster_whisper import WhisperModel
import json,sys
m=WhisperModel(sys.argv[1],device='cpu',compute_type='int8',cpu_threads=4)
import numpy as np
aud=np.fromfile(sys.argv[2],dtype=np.float32)
segs,info=m.transcribe(aud,language='ar',word_timestamps=True,vad_filter=False,beam_size=5,
  initial_prompt=open(sys.argv[4]).read())
out=[]
for s in segs:
    for w in s.words: out.append({'w':w.word.strip(),'s':round(w.start,3),'e':round(w.end,3),'p':round(w.probability,3)})
json.dump(out,open(sys.argv[3],'w'),ensure_ascii=False)
print(' '.join(f"{o['s']:.2f}:{o['w']}" for o in out))

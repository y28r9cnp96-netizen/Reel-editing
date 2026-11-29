"""Remove non-essential pauses from a mono 48 kHz f32 voice-over (approved settings, 2026-11-29).
usage: python3 -I tighten.py in48.f32 out48.f32 map.json
Gaps quieter than -27 dB lasting >= 0.12 s are cut, keeping 45 ms on each side; 10 ms crossfades.
Always re-transcribe the result to prove no word was lost."""
import numpy as np, json, sys
SR=48000; inp,outp,mapp=sys.argv[1:4]
a=np.fromfile(inp,dtype=np.float32); h=480; n=len(a)//h
db=20*np.log10(np.sqrt((a[:n*h].reshape(n,h)**2).mean(1))+1e-9); db=np.convolve(db,np.ones(3)/3,'same')
sil=db<-27; runs=[]; i=0
while i<n:
    if sil[i]:
        j=i
        while j<n and sil[j]: j+=1
        runs.append((i,j)); i=j
    else: i+=1
K=0.045; cuts=[]
for s,e in runs:
    ds,de=s/100,e/100
    if s==0: cuts.append((0,max(0,de-0.08))); continue
    if e>=n: cuts.append((ds+0.25,len(a)/SR)); continue
    if de-ds>=0.12: cuts.append((ds+K,de-K))
X=int(0.01*SR); pos=0; segs=[]
for cs,ce in cuts: segs.append((pos,int(cs*SR))); pos=int(ce*SR)
segs.append((pos,len(a)))
res=np.zeros(0,np.float32); mp=[]
for s,e in segs:
    if e-s<=2*X: continue
    x=a[s:e].copy()
    if len(res)>X:
        f=np.linspace(0,1,X,dtype=np.float32); res[-X:]=res[-X:]*(1-f)+x[:X]*f
        mp.append((s/SR,(len(res)-X)/SR,(e-s)/SR)); res=np.concatenate([res,x[X:]])
    else:
        mp.append((s/SR,len(res)/SR,(e-s)/SR)); res=np.concatenate([res,x])
res.tofile(outp); json.dump(mp,open(mapp,'w'))
print('orig %.2fs -> new %.2fs, %d cuts'%(len(a)/SR,len(res)/SR,len(cuts)))

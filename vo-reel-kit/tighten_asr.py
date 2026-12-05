"""Pause removal guided by word onsets: silence runs (< -31 dB or 10 dB under the local level, >= 120 ms) are cut
only between the end of a word and 60 ms before the next word's onset (from an ASR pass on the ORIGINAL audio),
so consonant closures inside words are never touched. usage: tighten_asr.py in48.f32 asr.json out48.f32"""
import numpy as np, sys, json
SR=48000; x=np.fromfile(sys.argv[1],dtype=np.float32)
PROTECT=[tuple(map(float,p.split(':'))) for p in sys.argv[4].split(',')] if len(sys.argv)>4 and sys.argv[4] else []; W=json.load(open(sys.argv[2])); h=480; n=len(x)//h
starts=sorted(w['s'] for w in W)
db=20*np.log10(np.sqrt((x[:n*h].reshape(n,h)**2).mean(1))+1e-9); db=np.convolve(db,np.ones(3)/3,'same')
loc=np.array([np.percentile(db[max(0,k-100):k+100],80) for k in range(n)])
sil=(db<-31)|(db<loc-10)
sp=np.where(~sil)[0]; first,last=sp[0]/100,(sp[-1]+1)/100
cuts=[];i=0
while i<n:
    if sil[i]:
        j=i
        while j<n and sil[j]: j+=1
        a,b=i/100,j/100
        if a>first and b<last and b-a>=0.12:
            nxt=[s for s in starts if s>=a-0.02]
            # only a real pause: the silent run must end right where the next word begins (closures inside words do not)
            deep = (b-a)>=0.20 and db[i:j].mean() < loc[i:j].mean()-20     # long, deep silence = always a pause
            near = bool(nxt) and -0.15 <= nxt[0]-b <= 0.35                    # silence that ends where the next word starts
            if deep or near:
                lim=b-0.06
                inside=[t for t in starts if a<=t<=b]              # a word onset inside the run = soft onset (e.g. «اف», «اك»)
                if inside: lim=min(lim, inside[0]-0.08)
                a2=a+0.05
                for pa,pb in PROTECT:                              # word-internal holds verified by ear/ASR: only shorten them
                    if a<pb and b>pa: a2=max(a2,pa+0.15); lim=min(lim,pb-0.12)
                if lim-a2>=0.06: cuts.append((a2,lim))
        i=j
    else: i+=1
keep=[]; pos=max(0,first-0.03)
for a,b in cuts: keep.append((pos,a)); pos=b
keep.append((pos,min(len(x)/SR,last+0.05)))
X=int(0.008*SR); res=np.zeros(0,np.float32); mp=[]
for a,b in keep:
    s=x[int(a*SR):int(b*SR)].copy(); mp.append((a,len(res)/SR))
    if len(res)>X: f=np.linspace(0,1,X,dtype=np.float32); res[-X:]=res[-X:]*(1-f)+s[:X]*f; res=np.concatenate([res,s[X:]])
    else: res=np.concatenate([res,s])
f=int(0.006*SR); res[:f]*=np.linspace(0,1,f,dtype=np.float32); res[-f:]*=np.linspace(1,0,f,dtype=np.float32)
res.tofile(sys.argv[3]); print('%.2f -> %.2f s, %d cuts'%(len(x)/SR,len(res)/SR,len(cuts)))

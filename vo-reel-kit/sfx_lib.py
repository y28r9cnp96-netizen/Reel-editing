"""Synthetic, license-free SFX bed generator. usage: python3 -I sfx_lib.py [duration] (reads words.json, writes sfx.wav)"""
import numpy as np, json, wave
import sys
W=json.load(open('words.json')); ws=lambda i:W[i]['s']; we=lambda i:W[i]['e']
SR=48000; DUR=float(sys.argv[1]) if len(sys.argv)>1 else we(len(W)-1)+2.65; N=int(DUR*SR)+SR; out=np.zeros(N)
rng=np.random.default_rng(7)
def add(t,x,g):
    i=int(t*SR); x=x[:N-i]; out[i:i+len(x)]+=x*g
def tick():
    n=int(.05*SR); tt=np.arange(n)/SR
    return np.sin(2*np.pi*2400*tt)*np.exp(-tt*120)+0.5*np.sin(2*np.pi*3600*tt)*np.exp(-tt*160)
def thud():
    n=int(.35*SR); tt=np.arange(n)/SR; f=110*np.exp(-tt*6)+45
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*11)
def whoosh(d=.45):
    n=int(d*SR); x=rng.standard_normal(n); tt=np.arange(n)/SR
    # moving one-pole lowpass sweep
    y=np.zeros(n); a0=0
    for i in range(n):
        c=0.02+0.25*np.sin(np.pi*i/n); a0=a0+c*(x[i]-a0); y[i]=a0
    return y*np.sin(np.pi*tt/d)**2*3
def pop():
    n=int(.12*SR); tt=np.arange(n)/SR; f=900*np.exp(-tt*25)+300
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*30)
# ---- per-reel events (edit for each reel) ----
# add(time, sound(), gain): tick() for counters/checks, thud() for crosses/impacts,
# whoosh() for scene changes, pop() for pop-ins.  Mix the result at volume=0.35 (approved level).
g_t,g_th,g_w,g_p=0.05,0.22,0.12,0.12
EVENTS=[]   # e.g. [(ws(11)-0.25,'whoosh'),(ws(8),'thud')]
for t,k in EVENTS: add(max(0,t),{'tick':tick,'thud':thud,'whoosh':whoosh,'pop':pop}[k](),{'tick':g_t,'thud':g_th,'whoosh':g_w,'pop':g_p}[k])
out=out[:int(DUR*SR)]
print('peak dBFS',20*np.log10(np.abs(out).max()))
pcm=(np.clip(out,-1,1)*32767).astype(np.int16)
with wave.open('sfx.wav','w') as f: f.setnchannels(1);f.setsampwidth(2);f.setframerate(SR);f.writeframes(pcm.tobytes())
print('dur',DUR)

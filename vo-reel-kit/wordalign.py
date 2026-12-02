import json,re,difflib,numpy as np
mine=open('transcript.txt').read().split()
A=[x for x in json.load(open('asr_tight.json'))]
B=json.load(open('asr_tight_n.json'))
def norm(w):
    w=re.sub(r'[ً-ْ،.؟!,:]','',w); w=re.sub('[أإآ]','ا',w).replace('ة','ه').replace('ى','ي')
    w={'follow':'فولو','part':'بارت'}.get(w.lower(),w)
    return w
def align(mine,asr):
    n,m=len(mine),len(asr); S=np.zeros((n+1,m+1)); Bk=np.zeros((n+1,m+1),int)
    S[:,0]=-0.4*np.arange(n+1); S[0,:]=-0.4*np.arange(m+1)
    for i in range(1,n+1):
        for j in range(1,m+1):
            r=difflib.SequenceMatcher(None,norm(mine[i-1]),norm(asr[j-1]['w'])).ratio()
            c=[S[i-1,j-1]+r-0.45,S[i-1,j]-0.4,S[i,j-1]-0.4]; k=int(np.argmax(c)); S[i,j]=c[k]; Bk[i,j]=k
    i,j=n,m; mp={}
    while i>0 and j>0:
        k=Bk[i,j]
        if k==0: mp[i-1]=(j-1,difflib.SequenceMatcher(None,norm(mine[i-1]),norm(asr[j-1]['w'])).ratio()); i-=1;j-=1
        elif k==1: i-=1
        else: j-=1
    return mp
ma=align(mine,A); mb=align(mine,B)
out=[]
for i,w in enumerate(mine):
    cands=[]
    if i in ma: cands.append((ma[i][1],A[ma[i][0]]))
    if i in mb: cands.append((mb[i][1],B[mb[i][0]]))
    cands.sort(key=lambda x:-x[0])
    if cands and cands[0][0]>=0.5: out.append({'w':w,'s':cands[0][1]['s'],'e':cands[0][1]['e'],'src':cands[0][1]['w'],'r':round(cands[0][0],2)})
    else: out.append({'w':w,'s':None,'e':None,'src':None,'r':0})
# interpolate missing
for i,o in enumerate(out):
    if o['s'] is None:
        prev=[k for k in range(i) if out[k]['s'] is not None]; nxt=[k for k in range(i+1,len(out)) if out[k]['s'] is not None]
        pe=out[prev[-1]]['e'] if prev else 0.0; p=prev[-1] if prev else -1
        if nxt: q=nxt[0]; qs=out[q]['s']
        else: q=len(out); qs=pe+0.35*(q-p)
        o['s']=round(pe+(qs-pe)*(i-p)/(q-p),2); o['e']=round(qs,2)
# fix first word start (whisper puts 0): find onset
a=np.fromfile('vo_tight16.f32',dtype=np.float32); h=160; n=len(a)//h
db=20*np.log10(np.sqrt((a[:n*h].reshape(n,h)**2).mean(1))+1e-9); db=np.convolve(db,np.ones(3)/3,'same')
for o in out:
    k=int(o['s']*100); j=k
    while j<n and db[j]<-27 and j-k<12: j+=1
    if j-k<12: o['s']=j/100
for i in range(len(out)-1):
    if out[i+1]['s']<=out[i]['s']: out[i+1]['s']=round(out[i]['s']+0.08,2)
    out[i]['e']=round(min(out[i]['e'],out[i+1]['s']),2)
json.dump(out,open('words.json','w'),ensure_ascii=False)
for i,o in enumerate(out): print(i,o['w'],o['s'],o['src'],o['r'],sep='|',end='  ')

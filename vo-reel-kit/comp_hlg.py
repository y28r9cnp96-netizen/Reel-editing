"""Composite RGBA graphics (front + behind-the-subject) into an HLG 10-bit overlay stream.
usage: python3 -I comp_hlg.py <workdir> <nframes>  -> raw yuva444p10le frames on stdout"""
import sys, os, json, numpy as np
from PIL import Image, ImageFilter
wd=sys.argv[1]; N=int(sys.argv[2]); os.chdir(wd)
Z=json.load(open('zoom.json'))
M=np.array([[0.6274,0.3293,0.0433],[0.0691,0.9195,0.0114],[0.0164,0.0880,0.8956]],np.float32)
a_,b_,c_=0.17883277,0.28466892,0.55991073; REFW=0.2637   # SDR white -> HLG ~75 % (BT.2408)
def srgb2lin(x): return np.where(x<=0.04045,x/12.92,((x+0.055)/1.055)**2.4)
def hlg(E):
    E=np.clip(E,0,1); return np.where(E<=1/12,np.sqrt(3*E),a_*np.log(np.maximum(12*E-b_,1e-6))+c_)
def to_yuva(rgba):
    rgb=rgba[...,:3].astype(np.float32)/255; al=rgba[...,3].astype(np.float32)/255
    lin=srgb2lin(rgb)@M.T*REFW; p=hlg(lin)
    Y=0.2627*p[...,0]+0.6780*p[...,1]+0.0593*p[...,2]; Cb=(p[...,2]-Y)/1.8814; Cr=(p[...,0]-Y)/1.4746
    planes=[np.round(64+876*Y),np.round(512+896*Cb),np.round(512+896*Cr),np.round(1023*al)]
    return np.stack([np.clip(x,0,1023) for x in planes]).astype('<u2')
def load(p):
    return np.array(Image.open(p).convert('RGBA')) if os.path.exists(p) else None
def matte(seg,n):
    c=Z[seg]; zz=c['z0']+(c['z1']-c['z0'])*n/(c['n']-1)
    W=int(1080*zz/2)*2; H=int(1920*zz/2)*2; x=int(W*c['cx']-540); y=int(H*c['cy']-960)
    acc=None
    for d,wgt in ((-1,0.25),(0,0.5),(1,0.25)):           # light temporal smoothing against flicker
        k=min(max(c['start']+n+d,0),c['start']+c['n']-1)
        m=np.array(Image.open(f"matte/{seg}/{k+1:04d}.png").convert('L'),np.float32)*wgt
        acc=m if acc is None else acc+m
    im=Image.fromarray(np.clip(acc,0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.2))
    im=im.resize((W,H),Image.BILINEAR).crop((x,y,x+1080,y+1920))
    return np.array(im,np.float32)/255
zero=np.zeros((1920,1080,4),np.uint8); out=sys.stdout.buffer
for f in range(N):
    fr=load(f'fr_front/{f:05d}.png'); fr=zero if fr is None else fr
    bh=load(f'fr_behind/{f:05d}.png')
    if bh is not None:
        seg='intro' if f<Z['outro']['at'] else 'outro'; n=f-Z[seg]['at']
        m=matte(seg,n); ba=bh[...,3].astype(np.float32)/255*(1-m)
        fa=fr[...,3].astype(np.float32)/255
        oa=fa+ba*(1-fa); safe=np.maximum(oa,1e-6)
        rgb=(fr[...,:3]*fa[...,None]+bh[...,:3]*(ba*(1-fa))[...,None])/safe[...,None]
        fr=np.dstack([np.clip(rgb,0,255),oa*255]).astype(np.uint8)
    out.write(to_yuva(fr).tobytes())

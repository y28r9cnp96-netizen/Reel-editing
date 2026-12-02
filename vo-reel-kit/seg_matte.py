import sys,os,glob,numpy as np
from PIL import Image
from rembg import new_session, remove
src,dst,model=sys.argv[1],sys.argv[2],sys.argv[3]
s=new_session(model)
for f in sorted(glob.glob(src+'/*.png')):
    im=Image.open(f).convert('RGB'); small=im.resize((720,1280),Image.LANCZOS)
    m=remove(small,session=s,only_mask=True,post_process_mask=False)
    m.resize(im.size,Image.BILINEAR).save(os.path.join(dst,os.path.basename(f)))
print('done',dst)

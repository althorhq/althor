# Converts the renders to the sizes the page uses and writes them to site/assets/img/*.webp
import os
from PIL import Image
here=os.path.dirname(os.path.abspath(__file__)); out=os.path.join(here,'..','..','site','assets','img'); os.makedirs(out,exist_ok=True)
SIZE={'hero':(900,900),'svc-weekend':(1200,900),'svc-recall':(1200,900),'svc-freeze':(1200,900),'svc-lien':(1200,900),
      'case-nvda':(1000,563),'case-tsla':(1000,563),'case-amzn':(1000,563),'about':(1000,563)}
for k,(w,h) in SIZE.items():
    f=os.path.join(here,k+'.png')
    if not os.path.exists(f): print('missing',k); continue
    im=Image.open(f).convert('RGB'); sw,sh=im.size; r=max(w/sw,h/sh); im=im.resize((round(sw*r),round(sh*r)),Image.LANCZOS)
    l=(im.size[0]-w)//2; t=(im.size[1]-h)//2; im=im.crop((l,t,l+w,t+h))
    im.save(os.path.join(out,k+'.webp'),'WEBP',quality=84,method=6); print('ok',k)

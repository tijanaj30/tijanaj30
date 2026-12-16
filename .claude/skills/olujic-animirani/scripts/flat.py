import sys,numpy as np
from PIL import Image, ImageFilter
for f in sys.argv[1:]:
    im=Image.open(f).convert('RGB'); W,H=im.size; a=np.asarray(im).astype(np.float32)
    small=im.convert('L').resize((W//8,H//8)).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(6)).resize((W,H),Image.BILINEAR)
    bg=np.asarray(small).astype(np.float32)[...,None]+1
    o=np.clip(a/bg*255*1.03,0,255); lum=o.mean(2,keepdims=True); o=np.where(lum>236,255,o)
    Image.fromarray(o.astype(np.uint8)).save(f.replace('.png','_w.jpg'),quality=95); print(f)

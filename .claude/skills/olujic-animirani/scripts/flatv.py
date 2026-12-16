import sys,glob,numpy as np
from PIL import Image, ImageFilter
IV=np.array([245,242,236],np.float32)
for d in sys.argv[1:]:
    fs=sorted(glob.glob(d+'/*.jpg'))
    # paper estimate from the first frame, reused (stable, no flicker)
    im=Image.open(fs[len(fs)//2]).convert('L'); W,H=im.size
    bg=np.asarray(im.resize((W//10,H//10)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(5)).resize((W,H),Image.BILINEAR)).astype(np.float32)[...,None]+1
    for f in fs:
        a=np.asarray(Image.open(f).convert('RGB')).astype(np.float32)
        o=np.clip(a/bg*255*1.04,0,255); lum=o.mean(2,keepdims=True); o=np.where(lum>232,255,o)
        r,g,b=o[...,0],o[...,1],o[...,2]; red=np.clip((r-(g+b)/2-25)/60,0,1); l=(0.3*r+0.59*g+0.11*b)/255
        tgt=np.stack([120+(l-.35)*160,59+(l-.35)*150,59+(l-.35)*140],-1).clip(0,255); o=o*(1-red[...,None])+tgt*red[...,None]
        o=o*IV/255
        Image.fromarray(o.astype(np.uint8)).save(f,quality=90)
    print(d,len(fs))

import sys,numpy as np
from PIL import Image
for f in sys.argv[1:]:
    a=np.asarray(Image.open(f).convert('RGB')).astype(np.float32)
    r,g,b=a[...,0],a[...,1],a[...,2]
    red=np.clip((r-(g+b)/2-25)/60,0,1)            # how "red" a pixel is
    lum=(0.3*r+0.59*g+0.11*b)/255
    target=np.stack([120+ (lum-.35)*160, 59+(lum-.35)*150, 59+(lum-.35)*140],-1).clip(0,255)
    o=a*(1-red[...,None])+target*red[...,None]
    Image.fromarray(o.clip(0,255).astype(np.uint8)).save(f,quality=95)

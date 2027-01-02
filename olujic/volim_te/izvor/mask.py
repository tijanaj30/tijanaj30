import cv2,numpy as np,mediapipe as mp,sys,glob,os,subprocess
from mediapipe.tasks import python as P
from mediapipe.tasks.python import vision as V
k=int(sys.argv[1]);K=int(sys.argv[2]);model=sys.argv[3];N=2234
s=V.ImageSegmenter.create_from_options(V.ImageSegmenterOptions(base_options=P.BaseOptions(model_asset_path=model),output_confidence_masks=True))
c=cv2.VideoCapture('src.mp4');a,b=N*k//K,N*(k+1)//K;c.set(1,a);os.makedirs('mk',exist_ok=True)
for f in range(a,b):
    z=c.read()[1];r=s.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(z,4)))
    m=r.confidence_masks;u=(1-m[0].numpy_view()) if len(m)>1 else m[0].numpy_view();u=np.squeeze(u).astype(np.float32)
    u=cv2.resize(u,(720,1280));g=cv2.cvtColor(z,6).astype(np.float32)/255
    # vodjeni filter po ivici (kosa)
    bx=lambda q:cv2.boxFilter(q,-1,(17,17));mg,mu=bx(g),bx(u);A=(bx(g*u)-mg*mu)/(bx(g*g)-mg*mg+1e-3);B=mu-A*mg;u=bx(A)*g+bx(B)
    cv2.imwrite(f'mk/{f:05d}.png',(u.clip(0,1)*255).astype(np.uint8))

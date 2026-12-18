import sys,subprocess,numpy as np,cv2,mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
src,dst=sys.argv[1],sys.argv[2]; lim=int(sys.argv[3]) if len(sys.argv)>3 else 0
W,H=1080,1920
seg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path='selfie_multiclass.tflite'),output_confidence_masks=True,running_mode=vision.RunningMode.IMAGE))
rd=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p',dst],stdin=subprocess.PIPE)
prev=None;n=0
while True:
    b=rd.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    f=np.frombuffer(b,np.uint8).reshape(H,W,3)
    r=seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(f)))
    m=1-r.confidence_masks[0].numpy_view().astype(np.float32)   # 0 = background
    m=cv2.resize(m,(W,H)); m=np.clip((m-.35)/.4,0,1)
    hsv=cv2.cvtColor(f,cv2.COLOR_RGB2HSV); chair=((hsv[...,0]>95)&(hsv[...,0]<130)&(hsv[...,1]>90)&(hsv[...,2]>60)).astype(np.uint8)
    chair=cv2.morphologyEx(chair,cv2.MORPH_CLOSE,np.ones((25,25),np.uint8)); chair=cv2.morphologyEx(chair,cv2.MORPH_OPEN,np.ones((9,9),np.uint8))
    nlab,lab,st,_=cv2.connectedComponentsWithStats(chair)
    keep=np.zeros_like(chair,dtype=np.float32)
    for i in range(1,nlab):
        if st[i,cv2.CC_STAT_AREA]>20000: keep[lab==i]=1
    m=np.maximum(m,keep)
    m=cv2.dilate(m,np.ones((9,9),np.uint8)); m=cv2.GaussianBlur(m,(0,0),5)
    if prev is not None: m=np.maximum(m*.6+prev*.4, m*.85)
    prev=m
    bl=cv2.GaussianBlur(f,(0,0),16)
    o=(f*m[...,None]+bl*(1-m[...,None])).astype(np.uint8)
    wr.stdin.write(o.tobytes()); n+=1
    if lim and n>=lim: break
wr.stdin.close(); wr.wait(); print('frames',n)

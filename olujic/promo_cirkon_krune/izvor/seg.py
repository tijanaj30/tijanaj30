import subprocess,numpy as np,cv2,mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
W,H=1080,1920;T0,T1=4.2,11.0
seg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path='/home/user/work/testim/selfie_multiclass.tflite'),output_confidence_masks=True))
rd=subprocess.Popen(['ffmpeg','-v','error','-ss',str(T0),'-to',str(T1),'-i','base.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
n=0;prev=None
while True:
    b=rd.stdout.read(W*H*3)
    if len(b)<W*H*3:break
    f=np.frombuffer(b,np.uint8).reshape(H,W,3)
    m=1-seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(f))).confidence_masks[0].numpy_view().astype(np.float32)
    m=cv2.resize(m,(W,H));m=np.clip((m-.4)/.3,0,1);m=cv2.GaussianBlur(m,(0,0),1.5)
    if prev is not None:m=m*.7+prev*.3
    prev=m
    cv2.imwrite(f'opt/bg/{n:04d}.png',cv2.cvtColor(f,cv2.COLOR_RGB2BGR));cv2.imwrite(f'opt/mask/{n:04d}.png',(m*255).astype(np.uint8));n+=1
print('frames',n)

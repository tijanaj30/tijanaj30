import json,subprocess,numpy as np,cv2,mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
TM="zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0:peak=4,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=saturation=0.93"
segs=json.load(open('v3/segs3.json'));SP=1.06;W,H=1080,1920;XF=4
# punch-ins only on key points: (start_key, hold_until) in output seconds
ZK=json.load(open('v3/zoomkeys3.json'));ZMAX=1.18;RIN=.55;ROUT=.6
ee=lambda x:x*x*(3-2*x)
def zoom(t):
    z=1.0
    for a,b in ZK:
        if a-RIN<=t<=b+ROUT: z=max(z,1+(ZMAX-1)*(ee(min(1,(t-(a-RIN))/RIN)) if t<a else (1 if t<=b else ee(max(0,1-(t-b)/ROUT)))))
    return z
seg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path='selfie_multiclass.tflite'),output_confidence_masks=True))
wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','tpad=stop_mode=clone:stop_duration=4','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p','v3/base3.mp4'],stdin=subprocess.PIPE)
def view(f,z):
    cw,ch=W/z,H/z;x0=(W-cw)/2;y0=(H-ch)*0.32
    return cv2.warpAffine(f,np.float32([[z,0,-x0*z],[0,z,-y0*z]]),(W,H),flags=cv2.INTER_CUBIC)
prev=None;last=None;n=0;cum=0
for i,(a,b) in enumerate(segs):
    s0=round(cum/SP*30);cum+=b-a;need=round(cum/SP*30)-s0
    rd=subprocess.Popen(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a+.2),'-i','src/video.bin','-vf',f'{TM},scale={W}:{H},setsar=1,setpts=PTS/{SP},fps=30','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    k=0
    while k<need:
        bb=rd.stdout.read(W*H*3)
        if len(bb)==W*H*3: f=np.frombuffer(bb,np.uint8).reshape(H,W,3)
        r=seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(f)))
        m=1-r.confidence_masks[0].numpy_view().astype(np.float32);m=cv2.resize(m,(W,H));m=np.clip((m-.35)/.4,0,1)
        hsv=cv2.cvtColor(f,cv2.COLOR_RGB2HSV);chair=((hsv[...,0]>95)&(hsv[...,0]<130)&(hsv[...,1]>90)&(hsv[...,2]>60)).astype(np.uint8)
        chair=cv2.morphologyEx(chair,cv2.MORPH_CLOSE,np.ones((25,25),np.uint8));chair=cv2.morphologyEx(chair,cv2.MORPH_OPEN,np.ones((9,9),np.uint8))
        nl,lab,st,_=cv2.connectedComponentsWithStats(chair);keep=np.zeros(chair.shape,np.float32)
        for j in range(1,nl):
            if st[j,cv2.CC_STAT_AREA]>20000:keep[lab==j]=1
        m=np.maximum(m,keep);m=cv2.dilate(m,np.ones((9,9),np.uint8));m=cv2.GaussianBlur(m,(0,0),5)
        if prev is not None and k>0:m=np.maximum(m*.6+prev*.4,m*.85)
        prev=m;bl=cv2.GaussianBlur(f,(0,0),7);g=(f*m[...,None]+bl*(1-m[...,None])).astype(np.uint8)
        o=view(g,zoom(n/30))
        if last is not None and k<XF and i!=1:a_=(k+1)/(XF+1);o=(o*a_+last*(1-a_)).astype(np.uint8)
        wr.stdin.write(o.tobytes());n+=1;k+=1;cur=o
    rd.kill();last=cur
wr.stdin.close();wr.wait();print('frames',n)

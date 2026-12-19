import json,subprocess,numpy as np,cv2,mediapipe as mp,sys
from mediapipe.tasks.python import vision, BaseOptions
TM="zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0:peak=4,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=saturation=0.93"
segs=json.load(open('v3/segs.json'));Z=[1.0,1.16,1.0,1.28];SP=1.06;W,H=1080,1920;RAMP=.45;XF=4
seg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path='selfie_multiclass.tflite'),output_confidence_masks=True))
wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','tpad=stop_mode=clone:stop_duration=4','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p','v3/base.mp4'],stdin=subprocess.PIPE)
ee=lambda x:x*x*(3-2*x)
def view(f,z):
    cw,ch=W/z,H/z;x0=(W-cw)/2;y0=(H-ch)*0.32
    M=np.float32([[z,0,-x0*z],[0,z,-y0*z]]);return cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC)
prev=None;last=None;n=0;bounds=[]
for i,(a,b) in enumerate(segs):
    rd=subprocess.Popen(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i','src/video.bin','-vf',f'{TM},scale={W}:{H},setsar=1,setpts=PTS/{SP},fps=30','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    zc=Z[i%4];zp=Z[(i-1)%4] if i else zc;k=0;bounds.append(n/30)
    while True:
        bb=rd.stdout.read(W*H*3)
        if len(bb)<W*H*3:break
        f=np.frombuffer(bb,np.uint8).reshape(H,W,3)
        # blur bg (same as blurbg.py), on the unzoomed frame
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
        t=k/30;z=zp+(zc-zp)*ee(min(1,t/RAMP))
        o=view(g,z)
        if last is not None and k<XF:a_=(k+1)/(XF+1);o=(o*a_+last*(1-a_)).astype(np.uint8)
        wr.stdin.write(o.tobytes());n+=1;k+=1;cur=o
    last=cur
wr.stdin.close();wr.wait();json.dump(bounds,open('v3/bounds.json','w'));print('frames',n,bounds)

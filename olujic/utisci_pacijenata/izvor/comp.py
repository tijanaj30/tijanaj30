import cv2,numpy as np,json,subprocess,sys
cv2.setNumThreads(1);P=json.load(open('plan.json'));S=P['S'];N=round(P['D']*30);W,H=1080,1920
k,K=int(sys.argv[1]),int(sys.argv[2]);SRC=sys.argv[3] if len(sys.argv)>3 else 'u.mp4'
f0,f1=N*k//K,N*(k+1)//K;GR=round(P['GRID']*30);T0=round(P['T0']*30);VE=round(P['VEIL']*30)
exec(open('grid.py').read())
ramp=np.clip((np.arange(1160,H)-1180)/200,0,1).astype(np.float32)[:,None,None]*.85
SHD=95   # Danijela: kadar malo nize da oznaka ne ide preko kose
seg=lambda f:next((s for s in S if round(s['s']*30)<=f<round(s['e']*30)),None)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','14','-preset','veryfast','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv',f'p_{k}.mp4'],stdin=subprocess.PIPE)
dec=None
if f0<GR:
    n=min(f1,GR)-f0;dec=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{max(0,f0/30-.005):.4f}','-i',SRC,'-frames:v',str(n),'-vf',f'scale={W}:{H}:flags=lanczos:in_color_matrix=bt709','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
last=None
for f in range(f0,f1):
    if f<GR:
        b=dec.stdout.read(W*H*3)
        v=np.frombuffer(b,np.uint8).reshape(H,W,3).copy() if len(b)==W*H*3 else last.copy();last=v
        if f>=T0:
            s=seg(f)
            if s and s['who']=='Da':v=cv2.copyMakeBorder(v[8:],SHD,0,0,0,cv2.BORDER_REFLECT)[:H]
            lo=v[1160:].astype(np.float32);bl=cv2.GaussianBlur(v[1100:],(0,0),7)[60:].astype(np.float32);v[1160:]=(lo*(1-ramp)+bl*ramp).astype(np.uint8)
    else:
        v=grid(f-GR);q=min(1,max(0,(f-VE)/18))
        if q>0:v=cv2.GaussianBlur(v,(0,0),.1+9*q)
    if f>=T0:
        o=cv2.imread(f'ov/{f:05d}.png',-1)
        if o.shape[2]==4 and o[...,3].any():
            a=o[...,3:].astype(np.float32)/255;v=(v*(1-a)+o[...,:3]*a).clip(0,255).astype(np.uint8)
        elif o.shape[2]==3:v=o
    enc.stdin.write(np.ascontiguousarray(v).tobytes())
enc.stdin.close();enc.wait();print('GOTOVO',k,f0,f1,flush=True)

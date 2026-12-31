import cv2,numpy as np,json,subprocess,sys
cv2.setNumThreads(1)
P=json.load(open('plan.json'));S=P['S'];D=P['D'];N=round(D*30);W,H=1080,1920
k,K=int(sys.argv[1]),int(sys.argv[2])
cut=[0]+[i for i in range(1,len(S))]+[len(S)]
fc=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml')
HDR='zscale=t=linear:npl=520,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.5:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=saturation=0.78'
def rad(im,z,amt):
    a=im.astype(np.float32)
    for q in range(1,6):a+=cv2.warpAffine(im,cv2.getRotationMatrix2D((540,700),0,1+amt*q/5),(W,H),borderMode=cv2.BORDER_REFLECT)
    return (a/6).astype(np.uint8)
def read(a,n,src='in.mov'):
    p=subprocess.run(['ffmpeg','-v','error','-ss',f'{a:.3f}','-i',src,'-frames:v',str(n)]+(['-vf',HDR] if src!='in.mov' else [])+['-r','30','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    return np.frombuffer(p,np.uint8).reshape(-1,H,W,3)
eo=lambda x:1-(1-min(max(x,0),1))**3
ramp=np.clip((np.arange(H)-1180)/200,0,1).astype(np.float32)[:,None,None]
fr0=lambda t:int(round(t*30))
order=sorted(range(len(S)),key=lambda i:-(S[i]['e']-S[i]['s']));load=[0]*K;mine=[[] for _ in range(K)]
for i in order:j=load.index(min(load));mine[j].append(i) if len(sys.argv)<4 or str(i) in sys.argv[3].split(',') else None;load[j]+=S[i]['e']-S[i]['s']
TARGET={'B':0}
for i in sorted(mine[k]):
    s=S[i];f0,f1=fr0(s['s']),fr0(s['e']);n=f1-f0;pts=[]
    parts=s['parts'];fr=[];used=0
    for q,(a,b) in enumerate(parts):
        m=round((b-a)*30) if q<len(parts)-1 else n-used
        x=read(a,m,s['src']);fr.append((used,x));used+=m
    allf=[(o+j,x[j]) for o,x in fr for j in range(len(x))]
    fs=[]
    for o,im in allf[::12]:
        g=cv2.cvtColor(cv2.resize(im,(540,960)),6);d=[r for r in fc.detectMultiScale(g,1.08,6,minSize=(45,45)) if 120<r[1]+r[3]/2<620 and not(s['id'][-1]=='N' or s['id'][0]=='N' or s['id']=='DR1') or (s['id'] in('N1a','N2','N3b','sN','DR1') and r[0]<300 and 120<r[1]<620)]
        if d:x,y,w,h=max(d,key=lambda r:r[2]);fs.append((2*x+w,2*y+h,2*w))
    fx,fy,fw=np.median(fs,axis=0) if fs else (560,640,290)
    SH={'DA2':170,'B1':200}.get(s['id'],0)
    if SH:allf=[(o,cv2.copyMakeBorder(im[8:],SH,0,0,0,cv2.BORDER_REFLECT)[:H]) for o,im in allf]
    z0=float(np.clip(275/fw,1.0,1.9));print(s['id'],len(fs),'face',int(fx),int(fy),int(fw),'zoom',round(z0,2),flush=True)
    keys=[g for g in s['G'] if any(w[2] for w in g)];kt=[next(w[1] for w in g if w[2])-s['s'] for g in keys]
    ends=[next((h[0][1] for h in s['G'] if h[0][1]>g[-1][1]),s['e'])-s['s'] for g in keys]
    bounds=[o/30 for o,_ in fr][1:]
    out=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','12','-preset','veryfast','-threads','2','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv',f'seg_{i:02d}.mp4'],stdin=subprocess.PIPE)
    for j in range(n):
        im=allf[min(j,len(allf)-1)][1];t=j/30
        z=z0*(1+.035*t/max(n/30,1))
        for a,b in zip(kt[::1],ends): z*=1+.075*(eo((t-a+.03)/.18)-eo((t-b)/.12))
        for q,b in enumerate(bounds):
            if t>=b:z*=1.09
        q0=1-eo((j+1)/6) if s['tin'] else 0;q1=((j-(n-7))/6)**3 if s['tout'] and j>n-7 else 0
        z*=1+.5*q0+1.3*q1 if (s['tin'] or q1) else (1+.16*(1-eo(t/.27)) if i else 1)
        tx,ty=540,700
        cw,ch=W/z,H/z;x0=np.clip(fx-tx/z,0,W-cw);y0=0 if SH else np.clip(fy-ty/z,0,H-ch)
        M=np.float32([[z,0,-x0*z],[0,z,-y0*z]]);v=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        if z>1.15:v=cv2.addWeighted(v,1.45,cv2.GaussianBlur(v,(0,0),1.6),-.45,0)
        if q0>.03 or q1>.03:v=rad(v,1,.28*max(q0,q1))
        elif i and j<4 and not s['tin']:
            r=(38,24,12,6)[j];v=cv2.blur(v,(r*2+1,1))
        lo=v[1160:].astype(np.float32);bl=cv2.GaussianBlur(v[1100:],(0,0),7)[60:].astype(np.float32);rr=ramp[1160:]*.85
        v=v.astype(np.float32);v[1160:]=lo*(1-rr)+bl*rr
        if i and j<3 and not s['tin']:v+=(255-v)*(.28,.16,.06)[j]
        o=cv2.imread(f'ov/{f0+j:05d}.png',-1).astype(np.float32);al=o[...,3:]/255
        out.stdin.write((v*(1-al)+o[...,:3]*al).clip(0,255).astype(np.uint8).tobytes())
    out.stdin.close();out.wait()
if k==0:
    f0=fr0(P['GRID']);exec(open('grid.py').read())
    out=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','12','-preset','veryfast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv',f'seg_{len(S):02d}.mp4'],stdin=subprocess.PIPE)
    for f in range(f0,N):
        o=cv2.imread(f'ov/{f:05d}.png',-1).astype(np.float32);o=o if o.shape[2]==4 else np.dstack([o,np.full((H,W,1),255,np.float32)]);a=o[...,3:]/255;out.stdin.write((grid(f-f0).astype(np.float32)*(1-a)+o[...,:3]*a).clip(0,255).astype(np.uint8).tobytes())
    out.stdin.close();out.wait()
print('GOTOVO',k,flush=True)

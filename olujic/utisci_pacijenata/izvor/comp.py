import cv2,numpy as np,json,subprocess,sys,math,os
cv2.setNumThreads(1);V,k,K=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);P=json.load(open(V+'/plan.json'));S=P['S'];N=round(P['D']*30);W,H=1080,1920
only=[int(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else None
R=lambda t:int(round(t*30));GR=R(P['GRID']);VE=R(P['VEIL']);T0=R(P['T0'])
J=[('uvod',0,T0)] if T0 else [];J+=[(i,R(s['s']),R(s['e'])) for i,s in enumerate(S)]+[('kraj',GR,N)]
ld=[0]*K;mine=[]
for j in sorted(range(len(J)),key=lambda j:-(J[j][2]-J[j][1])*(.3 if J[j][0]=='uvod' else 1)):
    q=ld.index(min(ld));ld[q]+=(J[j][2]-J[j][1])*(.3 if J[j][0]=='uvod' else 1)
    if q==k:mine.append(j)
if only is not None:mine=only[k::K]
exec(open('grid.py').read())
fc=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml')
ramp=np.clip((np.arange(H)-1180)/200,0,1).astype(np.float32)[1160:,None,None]*.85;eo=lambda x:1-(1-min(max(x,0),1))**3
FC={2:(262,805),24:(256,808),41:(272,830)}   # siroki kadrovi: priblizi Dragani
def read(a,n):
    p=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{max(0,a-.005):.4f}','-i','full.mov','-frames:v',str(n),'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    last=None
    for _ in range(n):
        b=p.stdout.read(W*H*3)
        if len(b)==W*H*3:last=np.frombuffer(b,np.uint8).reshape(H,W,3)
        yield last
def enc(j):return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','13','-preset','veryfast','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv',f'{V}/p_{j:02d}.mp4'],stdin=subprocess.PIPE)
def ov(v,f):
    o=cv2.imread(f'{V}/ov/{f:05d}.png',-1)
    if o.shape[2]==4:a=o[...,3:].astype(np.float32)/255;return (v*(1-a)+o[...,:3]*a).clip(0,255).astype(np.uint8)
    return o
for j in mine:
    id,f0,f1=J[j];e=enc(j);n=f1-f0
    if id=='uvod':
        for v in read(0,n):e.stdin.write(v.tobytes())
    elif id=='kraj':
        for f in range(f0,f1):
            v=grid(f-GR);q=min(1,max(0,(f-VE)/18));v=cv2.GaussianBlur(v,(0,0),.1+9*q) if q>0 else v;e.stdin.write(np.ascontiguousarray(ov(v,f)).tobytes())
    else:
        s=S[id];src=s['id'];sh=95 if s['who']=='Da' else 0;fx=540;fs=[]
        keys=[g for g in s['G'] if any(w[2] for w in g)];kt=[next(w[1] for w in g if w[2])-s['s'] for g in keys];en=[next((h[0][1] for h in s['G'] if h[0][1]>g[-1][1]),s['e'])-s['s'] for g in keys]
        sg=1 if id%2 else -1
        for q,im in enumerate(read(s['a'],n)):
            if q==0:
                d=[r for r in fc.detectMultiScale(cv2.cvtColor(cv2.resize(im,(540,960)),6),1.08,6,minSize=(45,45)) if 120<r[1]+r[3]/2<560]
                fx=2*max(d,key=lambda r:r[2])[0]+max(d,key=lambda r:r[2])[2] if d else 560
                if src in FC:fx=FC[src][0]
            t=q/30;p=q/max(n-1,1)
            if sh:im=cv2.copyMakeBorder(im[8:],sh,0,0,0,cv2.BORDER_REFLECT)[:H]
            z=(1.7 if src in FC else 1.035)*(1+.05*p)          # lagani prilaz
            for a,b in zip(kt,en):z*=1+.05*(eo((t-a+.03)/.2)-eo((t-b)/.15))   # naglasak na kljucnoj reci
            q0=1-eo((q+1)/7) if s['tin'] else 0;q1=((q-(n-6))/6)**3 if s['tout'] and q>n-6 else 0
            z*=1+.35*q0+.8*q1 if (s['tin'] or q1) else (1+.09*(1-eo(t/.3)) if f0 else 1)
            rot=sg*(.7-1.4*p)+(2.5*sg*q0);ax,ay=fx,430
            M=cv2.getRotationMatrix2D((float(ax),float(ay)),rot,z);M[0,2]+=sg*(p-.5)*14+(540-fx)*min(.5,(z-1)*1.2)
            if src in FC:M=cv2.getRotationMatrix2D((float(fx),float(FC[src][1])),rot,z);M[0,2]+=450-fx+sg*(p-.5)*10;M[1,2]+=700-FC[src][1]
            v=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
            if q0>.04 or q1>.04:
                a=v.astype(np.float32);am=.22*max(q0,q1)
                for r in range(1,6):a+=cv2.warpAffine(v,cv2.getRotationMatrix2D((540,700),0,1+am*r/5),(W,H),borderMode=cv2.BORDER_REFLECT)
                v=(a/6).astype(np.uint8)
            elif f0 and q<3 and not s['tin']:v=cv2.blur(v,((22,12,6)[q]*2+1,1))
            if src in FC:v=cv2.addWeighted(v,1.4,cv2.GaussianBlur(v,(0,0),1.5),-.4,0)
            lo=v[1160:].astype(np.float32);bl=cv2.GaussianBlur(v[1100:],(0,0),7)[60:].astype(np.float32);v[1160:]=(lo*(1-ramp)+bl*ramp).astype(np.uint8)
            e.stdin.write(np.ascontiguousarray(ov(v,f0+q)).tobytes())
    e.stdin.close();e.wait()
print('GOTOVO',V,k,len(J),flush=True)

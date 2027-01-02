import cv2,numpy as np,subprocess,sys,os
cv2.setNumThreads(1);W,H=1080,1920;N=2346;L=2233
CUT=[0,146,195,489,540,1229,1541,1734,1949,2234]
S=lambda x:(lambda y:y*y*(3-2*y))(min(1,max(0,x)))
PUNCH=[(3.38,0,.0),(5.2,5.95,.05),(16.42,17.9,.06),(28.3,30.3,.05),(39.2,40.9,.05),(55.3,57.3,.04),(66.0,67.4,.04),(72.9,80,.05)]
FX=[590,600,690,590,560,410,600,390,550];FY=[830,720,850,760,840,770,760,830,700]
ramp=np.clip((np.arange(H)-1120)/260,0,1).astype(np.float32)[1080:,None,None]
yy,xx=np.mgrid[0:H:4,0:W:4].astype(np.float32)
lut=[]
for g,o in((.965,0),(1.0,0),(1.022,1)):   # blago toplije (B,G,R) + malo kontrasta
    v=np.arange(256)/255.;v=v*g;v=v+.035*np.sin((v-.5)*2*np.pi)*-1*-1*0+.03*(v-.5)*(1-abs(2*v-1));lut.append((v.clip(0,1)*255).astype(np.uint8))
lut=np.dstack(lut)
def frame(f,z,mk,d='ov'):
    i=max(j for j in range(len(CUT)-1) if CUT[j]<=min(f,L));p=(min(f,L)-CUT[i])/(CUT[i+1]-CUT[i]);t=f/30
    s=1+.035*p+sum(a*(S((t-u)/.45)-S((t-v)/.5)) for u,v,a in PUNCH if a)
    z=cv2.LUT(cv2.resize(z,(W,H),interpolation=cv2.INTER_LANCZOS4),lut);M=cv2.getRotationMatrix2D((FX[i],FY[i]),0,s)
    z=cv2.warpAffine(z,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT);z=cv2.addWeighted(z,1.3,cv2.GaussianBlur(z,(0,0),1.6),-.3,0)
    b=f'{d}/b{f:05d}.png'
    if os.path.exists(b):
        o=cv2.imread(b,-1);m=cv2.warpAffine(cv2.resize(mk,(W,H),interpolation=cv2.INTER_CUBIC),M,(W,H)).astype(np.float32)/255;m=np.clip((m-.12)/.6,0,1)
        a=(o[...,3].astype(np.float32)/255*(1-m))[...,None];z=(z*(1-a)+o[...,:3]*a).astype(np.uint8)
    for c in(18.0,40.967,57.8):   # topli svetlosni prelaz na postojecim rezovima
        q=(t-c)/.42
        if -1<q<1:
            g=np.exp(-((xx-(540+q*900)+(yy-960)*.35)/420)**2)*(1-abs(q))**.8;g=cv2.resize(g,(W,H))[...,None]*.75;z=(255-(255-z.astype(np.float32))*(1-g*np.array([.62,.84,1.],np.float32))).clip(0,255).astype(np.uint8)
    lo=z[1080:].astype(np.float32);bl=cv2.GaussianBlur(z[1020:],(0,0),7)[60:].astype(np.float32);z[1080:]=(lo*(1-ramp*.85)+bl*ramp*.85).astype(np.uint8)
    if t>73.9:z=cv2.GaussianBlur(z,(0,0),.1+14*S((t-73.9)/.7))
    o=cv2.imread(f'{d}/f{f:05d}.png',-1)
    if o.shape[2]==4:a=o[...,3:].astype(np.float32)/255;z=(z*(1-a)+o[...,:3]*a).clip(0,255).astype(np.uint8)
    return z
def src(f,c):c.set(1,min(f,L));return c.read()[1],cv2.imread(f'mk/{min(f,L):05d}.png',0)
if __name__=='__main__':
    if sys.argv[1]=='t':
        c=cv2.VideoCapture('src.mp4');F=[round(float(x)*30) for x in sys.argv[2].split(',')];o=[cv2.resize(frame(f,*src(f,c),'ot'),(360,640),interpolation=cv2.INTER_AREA) for f in F]
        while len(o)%7:o.append(o[0]*0)
        cv2.imwrite('t.png',np.vstack([np.hstack(o[i:i+7]) for i in range(0,len(o),7)]));sys.exit()
    k,K=int(sys.argv[1]),int(sys.argv[2]);a,b=N*k//K,N*(k+1)//K;c=cv2.VideoCapture('src.mp4');c.set(1,min(a,L));z=None
    e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','12','-preset','veryfast','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv',f'p{k}.mp4'],stdin=subprocess.PIPE)
    for f in range(a,b):
        if f<=L:
            ok,q=c.read();z=q if ok else z
        elif z is None:z=src(L,c)[0]
        e.stdin.write(frame(f,z,cv2.imread(f'mk/{min(f,L):05d}.png',0)).tobytes())
    e.stdin.close();e.wait();print('GOTOVO',k)

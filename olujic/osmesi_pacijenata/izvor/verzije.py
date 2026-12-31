import cv2,numpy as np,subprocess,sys
cv2.setNumThreads(1);W,H=1080,1920;BT=60/112*30;N=round(8*BT);V=sys.argv[1]
ID=dict(zip('A IV M D I G L N B'.split(),range(9)));B={}
def load(n):
    r=subprocess.run(['ffmpeg','-v','error','-i',f's_{ID[n]}.mp4','-vf',"select='gte(n,9)'",'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    B[n]=np.frombuffer(r,np.uint8).reshape(-1,H,W,3)[:23]
def fr(n,k):  # ping-pong playback
    L=len(B[n]);k=int(k)%(2*L-2);return B[n][k if k<L else 2*L-2-k]
eo=lambda x:1-(1-min(max(x,0),1))**3
io=lambda x:(lambda x:4*x**3 if x<.5 else 1-(-2*x+2)**3/2)(min(max(x,0),1))
def zoom(im,z,dx=0,dy=0,rot=0,border=cv2.BORDER_REFLECT):
    M=cv2.getRotationMatrix2D((540,800),rot,z);M[:,2]+=(dx,dy);return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=border)
S4='A IV M D I G L N B'.split()
BP=1 if V=='kombinacija' else 2
cut=[0]+[round(BP*BT*i) for i in range(1,9)];N=round(BT*{'mozaik':13,'kombinacija':16}.get(V,19))
def seq(f):return max(j for j in range(9) if f>=cut[j])
def whip(f):
    T=6
    for i in range(1,9):
        d=f-cut[i]
        if -T<=d<T:
            p=io((d+T)/(2*T));vert=i==2;L=H if vert else W;s=-1 if i%2 else 1
            a,b=fr(S4[i-1],f-cut[i-1]),fr(S4[i],f-cut[i]+40);o=int(p*L)
            c=np.concatenate([a,b] if s<0 else [b,a],0 if vert else 1);st=o if s<0 else L-o
            v=c[st:st+H] if vert else c[:,st:st+W]
            sp=int(abs(io((d+T+1)/(2*T))-io((d+T-1)/(2*T)))*L/2*.55)|1
            return cv2.blur(v,(1,sp) if vert else (sp,1)) if sp>2 else v
    i=seq(f);return zoom(fr(S4[i],f-cut[i]+(40 if i else 0)),1+.0008*(f-cut[i]))
def rad(im,amt):
    a=im.astype(np.float32);
    for k in range(1,6):a+=zoom(im,1+amt*k/5)
    return (a/6).astype(np.uint8)
def through(f):
    T=7
    for i in range(1,9):
        d=f-cut[i]
        if -T<=d<0:p=((d+T+1)/T)**3;return rad(zoom(fr(S4[i-1],f-cut[i-1]),1+1.6*p,rot=-6*p),.35*p)
        if 0<=d<T:p=1-eo((d+1)/T);return rad(zoom(fr(S4[i],f-cut[i]),1+.0+.55*p,rot=5*p),.3*p)
    i=seq(f);return zoom(fr(S4[i],f-cut[i]),1)
BG=np.zeros((H,W,3),np.uint8);BG[:]=(0xEC,0xF2,0xF5)
def card(cv,im,cx,cy,w,rot,sc,al):
    iw=int(w*.88);ih=int(iw*1.12);src=im[330:330+int(1000*1.12)+0,40:1040];pic=cv2.resize(src,(iw,ih),interpolation=cv2.INTER_AREA)
    pad=(w-iw)//2;h=ih+pad+int(w*.17);c=np.full((h,w,3),255,np.uint8);c[pad:pad+ih,pad:pad+iw]=pic
    M=cv2.getRotationMatrix2D((w/2,h/2),rot,sc);M[:,2]+=(cx-w/2,cy-h/2)
    m=cv2.warpAffine(np.full((h,w),255,np.uint8),M,(W,H),flags=cv2.INTER_LINEAR);L=cv2.warpAffine(c,M,(W,H),flags=cv2.INTER_LINEAR)
    sm=cv2.resize(m,(W//4,H//4));lift=1+max(0,sc-1)*3;sh=cv2.resize(cv2.GaussianBlur(sm,(0,0),7*lift),(W,H)).astype(np.float32)/255*.34*al
    sh=np.roll(sh,int(18*lift),0)[...,None];a=(m.astype(np.float32)/255*al)[...,None]
    x=cv.astype(np.float32);x=x*(1-sh)+np.array([28,22,22],np.float32)*sh;return (x*(1-a)+L*a).astype(np.uint8)
CARDS=[(n,(540,560,520,550)[q%4],(900,960,930,950)[q%4],820,(-4,5,-3,4)[q%4]) for q,n in enumerate(S4)]
st={'cv':BG.copy(),'n':-1}
def cards(f):
    i=seq(f)
    out=BG.copy()
    for j in range(max(0,i-2),i+1):
        n,x,y,w,r=CARDS[j];d=f-cut[j];p=eo((d+1)/8)
        k=.0 if j==i else eo((f-cut[j+1]+1)/8)
        out=card(out,fr(n,d),x+(1 if j%2 else -1)*k*26,y-(i-j)*k*26,w,r+(1-p)*(14 if j%2 else -14),1+.55*(1-p)-.03*k,min(1,(d+1)/4))
    return out
G9='A IV M D I G L N B'.split();ORD=[4,0,8,2,6,1,7,3,5]
def grid(f,st=1.0):
    out=BG.copy();g=14;top=0;tw=(W-2*g)//3;th=(H-2*g)//3
    for q,t in enumerate(ORD):
        d=f-round(q*BT*st)
        if d<0:continue
        r,c=divmod(t,3);x,y=c*(tw+g),r*(th+g);im=fr(G9[t],f);cw=640;ch=int(cw*th/tw);y0=max(0,790-int(ch*.46));cr=cv2.resize(im[y0:y0+ch,540-cw//2:540+cw//2],(tw,th),interpolation=cv2.INTER_AREA)
        u=min(1,(d+1)/8);s=1+2.2*(u-1)**3+1.2*(u-1)**2;w2,h2=int(tw*max(s,.05)),int(th*max(s,.05));p=cv2.resize(cr,(w2,h2))
        cx,cy=x+tw//2,y+th//2;X0,Y0=cx-w2//2,cy-h2//2;a0,b0=max(0,X0),max(0,Y0);a1,b1=min(W,X0+w2),min(H,Y0+h2);out[b0:b1,a0:a1]=p[b0-Y0:b1-Y0,a0-X0:a1-X0]
    return out
def kombo(f):
    e=round(9*BT);d=f-e
    if d>=0:return grid(d,1/3)
    if d>=-6:p=((d+7)/6)**3;return rad(zoom(fr('B',f-cut[8]),1+1.6*p),.35*p)
    return through(f)
F={'kombinacija':kombo,'whip':whip,'zoom':through,'kartice':cards,'mozaik':grid}[V]
for n in G9:load(n)
o=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-i','music.mp3','-map','0:v','-map','1:a','-t',str(N/30),'-vf','scale=out_color_matrix=bt709:out_range=tv','-af',f'afade=t=out:st={N/30-.35}:d=0.35','-c:v','libx264','-crf','17','-preset','fast','-threads','2','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart',f'verzije/{V}.mp4'],stdin=subprocess.PIPE)
for f in range(N):o.stdin.write(np.ascontiguousarray(F(f)).tobytes())
o.stdin.close();o.wait();print(V,N)

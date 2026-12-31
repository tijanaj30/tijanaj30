# M: mozaik na pocetku (safe zone 4:5) + klikovi; ostatak = D segmenti
import cv2,numpy as np,subprocess,os,soundfile as sf
from scipy.signal import butter,sosfilt
W,H=1080,1920;N0=128;g=14;X0,Y0,X1,Y1=60,310,1020,1610;tw=(X1-X0-2*g)//3;th=(Y1-Y0-2*g)//3
cw=620;ch=int(cw*th/tw);y0=790-int(ch*.47);x0=540-cw//2;G=[]
for q in range(9):
    r=subprocess.run(['ffmpeg','-v','error','-i',f'osm/s_{q}.mp4','-vf',"select='gte(n,9)'",'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    G.append([cv2.resize(z[y0:y0+ch,x0+(75 if q==8 else 0):x0+(75 if q==8 else 0)+cw],(tw,th),interpolation=cv2.INTER_AREA) for z in np.frombuffer(r,np.uint8).reshape(-1,H,W,3)[:23]])
ORD=[4,0,8,2,6,1,7,3,5];ST=[round(q*60/112*15) for q in range(9)]
def fr(f,full=None):
    out=np.zeros((H,W,3),np.uint8);out[:]=(0xEC,0xF2,0xF5)
    for q,t in enumerate(ORD):
        d=f-ST[q]
        if d<0:continue
        r,c=divmod(t,3);x,y=X0+c*(tw+g),Y0+r*(th+g);L=len(G[t]);k=f%(2*L-2);p=G[t][full if full is not None else (k if k<L else 2*L-2-k)]
        u=min(1,(d+1)/8);s=max(.05,1+2.2*(u-1)**3+1.2*(u-1)**2);w2,h2=int(tw*s),int(th*s);p=cv2.resize(p,(w2,h2));a,b=x+tw//2-w2//2,y+th//2-h2//2;out[b:b+h2,a:a+w2]=p
    return out
if __name__=='__main__':
    e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','13','-preset','veryfast','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','M/p_00.mp4'],stdin=subprocess.PIPE)
    for f in range(N0):e.stdin.write(fr(f).tobytes())
    e.stdin.close();e.wait()
    for i in range(1,48):
        if not os.path.lexists(f'M/p_{i:02d}.mp4'):os.symlink(f'../D/p_{i:02d}.mp4',f'M/p_{i:02d}.mp4')
    np.savez('M/g.npz',np.array([[z for z in G[t][::4]] for t in range(9)]))
    cv2.imwrite('M/izbor.png',np.vstack([np.hstack(G[t][::4]) for t in range(9)]))
    sr=48000;k,_=sf.read('klik_src.wav');K=[k[int(a*sr):int(b*sr)].copy() for a,b in((.24,.48),(1.13,1.345),(2.045,2.32))];pre=[.28-.24,1.168-1.13,2.085-2.045]
    cut=int(10+0);T0=int(round(320/30*sr));L0=int(N0/30*sr)
    mu,_=sf.read('m2.wav');Vx,_=sf.read('D/mix_bez.wav');A,_=sf.read('D/mix.wav')
    hp=butter(4,3000,'high',fs=sr,output='sos');rm=lambda x:20*np.log10(np.sqrt((sosfilt(hp,x.mean(1))**2).reshape(-1,480).mean(1))+1e-9)
    mm=mu[47:47+L0//480*480]*.985;ref=np.percentile(rm(mm),75);cl=np.zeros((L0,2))
    for j,c in enumerate(K):
        c=c[:len(c)//480*480];lv=rm(c).max();gain=10**((ref+4-(2 if j==1 else 0)-lv)/20);K[j]=c*gain;print('klik',j+1,'nivo',round(lv,1),'muzika VF',round(ref,1),'pojacanje dB',round(20*np.log10(gain),1),'pik',round(np.abs(K[j]).max(),3))
    for q,s in enumerate(ST):
        j=q%3;i=max(0,int((s/30+.045-pre[j])*sr));c=K[j];cl[i:i+len(c)]+=c[:L0-i]
    t=(np.arange(L0+int(.2*sr))-L0)/sr;env=np.clip((.185-t)/.65,0,1);m=mu[47:47+len(t)]*.985*env[:,None]
    def mk(R,mus):
        body=R[T0:].copy();o=np.concatenate([np.zeros((L0,2)),body]);o[:L0]+=cl
        if mus:o[:len(t)]+=m
        return o
    body=Vx.copy();mx=A.copy();n=int(.3*sr);mx[T0:T0+n]=Vx[T0:T0+n]   # rep stare uvodne muzike zamenjen novim
    sf.write('M/mix.wav',mk(mx,1),sr,subtype='PCM_24');sf.write('M/mix_bez.wav',mk(body,0),sr,subtype='PCM_24')
    print('trajanje',len(mk(body,0))/sr,'pik uvoda',np.abs(mk(mx,1)[:L0]).max())

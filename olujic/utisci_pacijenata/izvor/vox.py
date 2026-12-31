import soundfile as sf,numpy as np
from scipy.signal import butter,sosfiltfilt
from seg import cuts
from lv import K,lev,WHO
x,sr=sf.read('u48.wav');mu,_=sf.read('m2.wav');D=47;TG=-13.6
# muzika u uvodu ostaje netaknuta: do 10.9 s izdvajam glas = snimak - muzika
g=[];tt=np.arange(9.9,11,.05)
for t in tt:
    a=slice(int((t-.05)*sr),int((t+.05)*sr));X=x[a];M=mu[a.start+D:a.stop+D];g.append((X*M).sum()/(M*M).sum())
g=np.array(g);g=np.minimum.accumulate(np.clip(g,0,.985));g[tt<10.2]=.985;g[tt>10.85]=0
gt=np.interp(np.arange(len(x))/sr,tt,g,left=.985,right=0);n=min(len(x),len(mu)-D);mus=np.zeros_like(x);mus[:n]=mu[D:D+n]*gt[:n,None]
z=int(10.2*sr);mus[:z]=x[:z];v=x-mus;v[:int(10.25*sr)]=0;r=int(.04*sr);i0=int(10.25*sr);v[i0:i0+r]*=np.linspace(0,1,r)[:,None]
v=sosfiltfilt(butter(1,85,'high',fs=sr,output='sos'),v,axis=0)
def bst(a,b,ref=None,mx=14):
    i,j=int(a*sr),int(b*sr);L=lev(K(v[i:j].mean(1)));g=min(mx,(ref or -17)-L);w=np.interp(np.arange(len(v))/sr,[a-.04,a,b,b+.04],[0,1,1,0]);v[:]=v*(10**(g*w/20))[:,None];print('dizem',a,b,round(L,1),'za',round(g,1))
bst(102.17,102.84);bst(127.42,128.12)
i,j=int(102.88*sr),int(103.7*sr);v[i:j]*=.6
gain=np.zeros(len(x));out=np.zeros_like(v);rep={}
c=[10.25]+cuts[1:-1]+[len(x)/sr]
for i in range(len(c)-1):
    a,b=int(c[i]*sr),int(c[i+1]*sr);y=v[a:b].copy()
    for _ in range(2):   # 2x: poravnaj nivo pa blago sabij, da i tihe reci budu cujne
        L=lev(K(y.mean(1)));y*=10**((TG-L)/20)
        e=np.sqrt(np.maximum(sosfiltfilt(butter(1,9,'low',fs=sr,output='sos'),(y**2).mean(1)),1e-9));th=10**(-19/20);y*=np.minimum(1,(th/e)**.35)[:,None]
    L2=lev(K(y.mean(1)));y*=10**((TG-L2)/20);k=int(.006*sr);y[:k]*=np.linspace(0,1,k)[:,None];y[-k:]*=np.linspace(1,0,k)[:,None]
    out[a:b]=y;rep.setdefault(WHO[i],[]).append((round(lev(K(v[a:b].mean(1))),1),round(lev(K(y.mean(1))),1)))
for w,q in rep.items():print(w,'pre',[a for a,_ in q],'posle',sorted({b for _,b in q}))
lim=lambda z:np.tanh(z/.89)*.89 if 0 else np.where(abs(z)>.7,np.sign(z)*(.7+.19*np.tanh((abs(z)-.7)/.19)),z)
sf.write('v_glas.wav',lim(out),sr,subtype='PCM_24');sf.write('v_mus.wav',mus,sr,subtype='PCM_24')
print('uvod: razlika od originala',20*np.log10((mus[:int(10.2*sr)]-x[:int(10.2*sr)]).std()/x[:int(10.2*sr)].std()))
q=out[int(12*sr):];print('najtise mesto (sum) dB',round(20*np.log10(np.quantile(q[:len(q)//4800*4800].reshape(-1,4800,2).std(axis=(1,2)),.05)),1))

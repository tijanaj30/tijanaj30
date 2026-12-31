import json,numpy as np,subprocess,soundfile as sf
from scipy.signal import butter,sosfilt,sosfiltfilt
P=json.load(open('plan.json'));S=P['S'];SR=48000;D=P['D'];N=int(D*SR);BEAT=60/112
def ff(a,d,src):
    r=subprocess.run(['ffmpeg','-v','error','-ss',f'{a:.3f}','-t',f'{d:.3f}','-i',src,'-map','0:a:0','-vn','-ac','1','-ar','48000','-af','highpass=f=85,afftdn=nr=10:nf=-45','-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(r,np.float32).copy()
V=np.zeros(N)
for s in S:
    if not s['L']:continue
    t=s['s']
    seg=[]
    for a,b in s['parts']:
        x=ff(a,b-a,s['src']);n1,n2=int(.012*SR),int(.03*SR);x[:n1]*=np.linspace(0,1,n1);x[-n2:]*=np.linspace(1,0,n2);seg.append(x)
    x=np.concatenate(seg)
    F=x[:len(x)//960*960].reshape(-1,960);r=F.std(1);act=np.sqrt((r[r>r.max()*.12]**2).mean());g=10**(-18/20)/act;x=x*g
    # soft compression evens the voices out
    env=np.sqrt(np.maximum(sosfilt(butter(1,12,'low',fs=SR,output='sos'),x**2),1e-9));gr=np.minimum(1,(10**(-17/20)/env)**.45);x=np.tanh(x*gr*1.15*1.05)/1.05
    i=int(t*SR);V[i:i+len(x)]+=x[:N-i];print(s['id'],'gain dB',round(20*np.log10(g),1))
m,_=sf.read('mus48.wav',always_2d=True);m=m[int(.02*SR):]
# splice whole bars out of the steady middle so the composed ending lands on the end card
L=len(m)/SR;cutb=int((L-D)//(BEAT*4))*BEAT*4;a=0+BEAT*4*12;xf=int(.03*SR);i1=int(a*SR);i2=int((a+cutb)*SR)
M=np.concatenate([m[:i1],m[i1:i1+xf]*np.linspace(1,0,xf)[:,None]+m[i2:i2+xf]*np.linspace(0,1,xf)[:,None],m[i2+xf:]]);print('muzika',L,'iseceno',cutb,'->',len(M)/SR,'video',D)
M=M[:N] if len(M)>=N else np.pad(M,((0,N-len(M)),(0,0)));M[-int(1.4*SR):]*=np.linspace(1,0,int(1.4*SR))[:,None]
M=M/M.std()*10**(-18/20)
env=np.zeros(N)
for s in S:
    if s['L']:env[int(max(0,s['s']-.05)*SR):int((s['s']+s['L']+.05)*SR)]=1
env=sosfiltfilt(butter(1,2.2,'low',fs=SR,output='sos'),env).clip(0,1);duck=10**((-3-env*11)/20)
rng=np.random.default_rng(4);X=np.zeros(N)
def add(x,t,g):
    i=max(0,int(t*SR));x=x[:N-i];X[i:i+len(x)]+=x*g
def wh(d):
    t=np.arange(int(d*SR))/SR;return sosfilt(butter(2,[500,3800],'bandpass',fs=SR,output='sos'),rng.standard_normal(len(t)))*np.sin(np.pi*t/d)**2
def pop():
    t=np.arange(int(.08*SR))/SR;return np.sin(2*np.pi*np.cumsum(480+650*np.exp(-t*45))/SR)*np.exp(-t*42)
th=None
for s in S[1:]:add(wh(.3),s['s']-.17,.10)
for s in S:
    if s['theme'] and s['theme']!=th:add(pop(),s['s']+.08,.09);th=s['theme']
add(wh(.7),P['END']-.45,.14)
for q in range(9):add(pop(),P['GRID']+q*BEAT/2,.07)
for n,mus in(('',1),('_bez_muzike',0)):
    o=V[:,None]+X[:,None]+(M*duck[:,None] if mus else 0);o=np.repeat(o,2,1) if o.shape[1]==1 else o;sf.write(f'mix{n}.wav',np.tanh(o*.95)/.98*.93,SR,subtype='PCM_24')
    q=lambda y:round(20*np.log10(y.std()+1e-9),1)
print('govor',round(20*np.log10(V[V!=0].std()),1),'muzika pod govorom',round(20*np.log10((M*duck[:,None])[int(5*SR):int(50*SR)].std()),1))

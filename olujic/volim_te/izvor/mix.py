import soundfile as sf,numpy as np,subprocess
from scipy.signal import butter,sosfiltfilt,sosfilt
sr=48000;D=78.2;N=int(D*sr);t=np.arange(N)/sr
v=sf.read('a48.wav')[0][:,0];v=sosfilt(butter(2,75,'high',fs=sr,output='sos'),v);v=np.pad(v,(0,max(0,N-len(v))))[:N];v*=1-np.clip((t-73.85)/.3,0,1)
def lufs(x):
    sf.write('/tmp/claude-0/l.wav',x,sr);o=subprocess.run('ffmpeg -i /tmp/claude-0/l.wav -af ebur128 -f null -'.split(),capture_output=True,text=True).stderr;return float(o[o.rindex('I:')+2:o.rindex('LUFS\n    Threshold')].split()[0]) if 'I:' in o else None
V=np.stack([v,v],1);V*=10**((-15-lufs(V))/20)
# montaza muzike: uvod 0-15.4 | tisina na "Nevena, volim te" | poleti na 17.0, zavrsni akord na 74.0
K=60/57.
m,_=sf.read('mu.wav');i=lambda s:int(s*sr);xf=i(.03)
def join(a,b):w=np.linspace(0,1,xf)[:,None];return np.concatenate([a[:-xf],a[-xf:]*(1-w)+b[:xf]*w,b[xf:]])
B=join(m[i(36):i(60)+xf//1],m[i(36):])
for n,x in(('A',m[:i(18)]),('B',B)):
    sf.write(f'x{n}.wav',x,sr);subprocess.run(['ffmpeg','-v','error','-y','-i',f'x{n}.wav','-af',f'rubberband=tempo={K}:pitchq=quality' if subprocess.run('ffmpeg -hide_banner -filters',shell=True,capture_output=True,text=True).stdout.find('rubberband')>0 else f'atempo={K}',f'y{n}.wav'])
A,_=sf.read('yA.wav');B,_=sf.read('yB.wav');M=np.zeros((N,2));n=min(len(A),i(16.6));ta=np.arange(n)/sr;M[:n]=A[:n]*np.clip((16.5-ta)/1.1,0,1)[:,None]**1.5*1.5
j=i(17.0);n=min(len(B),N-j);M[j:j+n]+=B[:n]*np.minimum(1,np.arange(n)/(.01*sr))[:,None]
rv=B[:i(1.1)][::-1]*(np.linspace(0,1,i(1.1))**2.5)[:,None]*.35;M[j-len(rv):j]+=rv   # tihi zamah ka poletu
sp=lambda x:sosfiltfilt(butter(1,2.2,'low',fs=sr,output='sos'),x)
e=np.sqrt(np.maximum(sosfiltfilt(butter(2,6,'low',fs=sr,output='sos'),V[:,0]**2),0));act=sp((e>10**(-38/20)).astype(float)).clip(0,1)
L=lufs(M);M*=10**((-16.5-L)/20);g=10**(-(8.5*act)/20);M*=g[:,None]
M*=(1-np.clip((t-76.6)/1.55,0,1))[:,None]
def fin(x,p):
    sf.write('/tmp/claude-0/q.wav',x,sr);g=-14-lufs(x);subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/claude-0/q.wav','-af',f'volume={g}dB,alimiter=limit=0.87:level=false:attack=3:release=60',p])
fin(V+M,'mix.wav');fin(V,'mix_bez.wav')
z=lambda x,a,b:round(20*np.log10(x[i(a):i(b)].std()+1e-9),1)
for a,b in((0.5,5.5),(15.5,16.9),(17.0,17.9),(18,29),(41,50),(57.5,72),(74,76)):print(a,b,'glas',z(V,a,b),'muzika',z(M,a,b))

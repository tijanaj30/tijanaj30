import soundfile as sf,numpy as np,json
from scipy.signal import butter,sosfiltfilt
sr=48000;v,_=sf.read('v_glas.wav');m,_=sf.read('v_mus.wav');mu,_=sf.read('m2.wav')
P=json.load(open('D/plan.json'));N=int(P['D']*sr);o=np.zeros((N,2));n=min(N,len(v));V=o.copy();V[:n]=v[:n];o[:n]=v[:n]+m[:n];g=int(P['GRID']*sr);s=int((107.16+4*60/112)*sr);q=mu[s:s+N-g]*.985;q[:480]*=np.linspace(0,1,480)[:,None];o[g:g+len(q)]+=q
sf.write('D/mix.wav',o,sr,subtype='PCM_24');sf.write('D/mix_bez.wav',V,sr,subtype='PCM_24')
P=json.load(open('K/plan.json'));N=int(P['D']*sr);V=np.zeros((N,2));f=int(.01*sr)
for s in P['S']:
    y=v[int(s['a']*sr):int(s['b']*sr)].copy();y[:f]*=np.linspace(0,1,f)[:,None];y[-f:]*=np.linspace(1,0,f)[:,None];i=int(s['s']*sr);V[i:i+len(y)]+=y
b=mu[int(70.72*sr):][:N]*.985;b=np.pad(b,((0,N-len(b)),(0,0)));t=np.arange(N)/sr;env=np.where(t<P['GRID']-.05,1.,0.);env=sosfiltfilt(butter(1,2.5,'low',fs=sr,output='sos'),env).clip(0,1);b*=(10**(-14*env/20))[:,None];b[:int(.05*sr)]*=np.linspace(0,1,int(.05*sr))[:,None]
sf.write('K/mix.wav',np.tanh((V+b)*.95)/.95,sr,subtype='PCM_24');sf.write('K/mix_bez.wav',V,sr,subtype='PCM_24');print('GRID u udarcima',P['GRID']/(60/112))

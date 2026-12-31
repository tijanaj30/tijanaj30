import soundfile as sf,numpy as np
from scipy.signal import lfilter
from seg import cuts
WHO='I Da Dr A Du Du Me Da I Me Da Ir Ir Da Dr Du Ma Ma L L A Dr Du Da Dr A A Da Ma A Da I A Da Du A I A Dr Da I Dr Ma Du A I'.split()
def K(x):
    x=lfilter([1.53512485958697,-2.69169618940638,1.19839281085285],[1,-1.69065929318241,.73248077421585],x);return lfilter([1,-2,1],[1,-1.99004745483398,.99007225036621],x)
def lev(k,sr=48000):  # glasnoca govora: aktivni prozori 100ms, K
    h=sr//10;r=k[:len(k)//(h//2)*(h//2)];p=np.array([np.mean(r[i:i+h]**2) for i in range(0,len(r)-h+1,h//2)]);d=-.691+10*np.log10(p+1e-12);a=p[d>d.max()-14];return -.691+10*np.log10(a.mean())
if __name__=='__main__':
    x,sr=sf.read('u48.wav');k=K(x.mean(1));R={}
    for i,(a,b) in enumerate(zip(cuts,cuts[1:])):
        v=lev(k[int((a+.05)*sr):int((b-.03)*sr)]);R.setdefault(WHO[i],[]).append(round(v,1));print(i,WHO[i],round(a,1),round(v,1),end=' | ')
    print();[print(w,v,'sr',round(np.mean(v),1)) for w,v in R.items()]

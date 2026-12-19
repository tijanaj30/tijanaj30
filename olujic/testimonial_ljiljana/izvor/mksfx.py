import numpy as np,json,sys
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
data,out,D,hook,endt,pops=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]),sys.argv[6]=='1'
SR=48000;N=int(D*SR);L=np.zeros(N);rng=np.random.default_rng(6)
flt=lambda x,f,k:sosfilt(butter(2,f,k,fs=SR,output='sos'),x)
tt=lambda d:np.arange(int(d*SR))/SR
def add(x,t0,g):i=int(t0*SR);x=x[:N-i];L[i:i+len(x)]+=x*g
def whoosh(d=.5):t=tt(d);return flt(rng.standard_normal(len(t)),[400,3000],'bandpass')*np.sin(np.pi*t/d)**2
def pop():t=tt(.08);return np.sin(2*np.pi*np.cumsum(520+700*np.exp(-t*45))/SR)*np.exp(-t*40)
def shimmer():t=tt(2.2);return sum(np.sin(2*np.pi*f*t)*np.exp(-t*r)*a for f,a,r in [(1568,1,2.2),(2093,.6,2.8),(2637,.4,3.2)])*np.minimum(1,t/.02)
add(whoosh(.55),hook-.35,.12); add(whoosh(.7),endt-.3,.11); add(shimmer(),endt+.15,.04)
if pops:
    Dd=json.loads(open(data).read()[len('const D='):-1])
    for p in Dd['phrases']:
        if p['key']: add(pop(),p['key'][1]-.02,.04)
wavfile.write(out,SR,(np.stack([L,L],1)*32767).clip(-32767,32767).astype(np.int16))

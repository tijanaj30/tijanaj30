import numpy as np, sys
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
SR=48000; D=64; N=D*SR; L=np.zeros(N); rng=np.random.default_rng(3)
def flt(x,f,k): return sosfilt(butter(2,f,k,fs=SR,output='sos'),x)
def tt(d): return np.arange(int(d*SR))/SR
def add(x,t0,g):
    i=int(t0*SR); x=x[:N-i]; L[i:i+len(x)]+=x*g
def shutter():
    t=tt(.12); a=flt(rng.standard_normal(len(t)),[1500,9000],'bandpass')*np.exp(-t*80)
    b=np.zeros_like(t); k=int(.045*SR); b[k:]=flt(rng.standard_normal(len(t)-k),[2000,8000],'bandpass')*np.exp(-t[:len(t)-k]*120)
    return a+.8*b
def whoosh(d=.5):
    t=tt(d); n=rng.standard_normal(len(t)); f=np.sin(np.pi*t/d)**2
    lo=flt(n,[300,2500],'bandpass'); return lo*f
def pop():
    t=tt(.09); return np.sin(2*np.pi*np.cumsum(500+900*np.exp(-t*40))/SR)*np.exp(-t*35)
def scribble(d):
    t=tt(d); n=flt(rng.standard_normal(len(t)),[2500,7000],'bandpass'); m=(np.abs(np.sin(2*np.pi*7*t))**.5)*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.08); return n*m
def flurry(d):
    t=tt(d); o=np.zeros_like(t)
    for k in range(int(d*14)):
        i=int(rng.random()*len(t)); s=flt(rng.standard_normal(int(.08*SR)),[1200,6000],'bandpass')*np.exp(-np.arange(int(.08*SR))/SR*40)
        s=s[:len(t)-i]; o[i:i+len(s)]+=s*rng.uniform(.4,1)
    return o
def rewind(d):
    t=tt(d); f=900-600*t/d; ph=np.cumsum(f)/SR; return (np.sign(np.sin(2*np.pi*ph))*.3+flt(rng.standard_normal(len(t)),[800,4000],'bandpass')*.6)*np.sin(np.pi*t/d)
def ding():
    t=tt(2); return sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*r) for f,a,r in [(1318,1,2.5),(2637,.4,4),(1976,.3,3)])
for t0 in [11.92,14.02,16.28,18.30]: add(shutter(),t0-.02,.5)
for t0 in [1.6,7.35,11.75,26.25,28.9,32.15,39.2,46.95,49.5,54.4,60.25]: add(whoosh(.55),t0-.2,.22)
for t0 in [34.75,35.7,37.62]: add(pop(),t0,.35)
for t0,d in [(5.8,.8),(44.6,.8)]: add(scribble(d),t0,.12)
for i in range(4): add(scribble(.5),22.6+i*.55,.025)
add(flurry(1.7),39.6,.18); add(rewind(1.6),42.3,.18); add(ding(),62.0,.12)
def sand(d):
    t=tt(d); return flt(rng.standard_normal(len(t)),[3000,9000],'bandpass')*(0.5+0.5*np.sin(2*np.pi*.7*t))*np.minimum(1,t/.3)*np.minimum(1,(d-t)/.4)
add(sand(2.6),47.05,.10)
for t0 in [42.35,42.75,43.1,43.4,43.65]: add(whoosh(.3),t0,.14)
x=np.stack([L,L],1); x=np.clip(x,-1,1); wavfile.write(sys.argv[1],SR,(x*32767).astype(np.int16))

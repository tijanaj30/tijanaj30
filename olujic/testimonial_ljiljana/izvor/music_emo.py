#!/usr/bin/env python3
"""Quiet emotional bed: slow piano arpeggios + soft string pad, ~66 BPM, Am-F-C-G; lifts at the turn (t_lift)."""
import sys, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve
SR=48000; TOTAL=float(sys.argv[1]); OUT=sys.argv[2]; LIFT=float(sys.argv[3])
N=int((TOTAL+3)*SR); L=np.zeros(N); R=np.zeros(N); rng=np.random.default_rng(4)
mtof=lambda m:440*2**((m-69)/12)
def flt(x,f,k): return sosfilt(butter(2,f,k,fs=SR,output='sos'),x)
def tt(d): return np.arange(int(d*SR))/SR
def add(x,t0,g,pan=.5):
    i=int(t0*SR)
    if i>=N: return
    x=x[:N-i]; L[i:i+len(x)]+=x*g*np.sqrt(2*(1-pan)); R[i:i+len(x)]+=x*g*np.sqrt(2*pan)
def piano(m,d=4,v=1):
    t=tt(d);f=mtof(m);x=sum(a*np.sin(2*np.pi*f*h*t)*np.exp(-t*(.9+.7*h)) for h,a in [(1,1),(2,.4),(3,.15),(4,.06)])
    return flt(x*np.minimum(1,t/.01)*v,2600,'lowpass')
def pad(ms,d):
    t=tt(d);x=np.zeros_like(t)
    for m in ms:
        for det in (-.07,.07):
            f=mtof(m)*2**(det/12);ph=rng.random()*6.28
            x+=sum(np.sin(2*np.pi*f*h*t+ph)/h**1.6 for h in (1,2,3,4))
    e=np.minimum(1,t/2.0)*np.minimum(1,(d-t)/1.8)
    return flt(x*e,1500,'lowpass')
BPM=66;BEAT=60/BPM;BAR=4*BEAT
CH=[[57,60,64],[53,57,60],[48,52,55],[55,59,62]]  # Am F C G
CH2=[[53,57,60],[48,52,55],[55,59,62],[57,60,64]] # F C G Am  (after lift)
t=0.6;b=0
while t<TOTAL:
    ch=(CH if t<LIFT else CH2)[b%4]
    add(pad([c-12 for c in ch]+[ch[0]-24],BAR+2.2),t,.06 if t<LIFT else .075)
    arp=[ch[0],ch[1],ch[2],ch[1]+12] if t<LIFT else [ch[0],ch[2],ch[1]+12,ch[2]+12]
    for k,m in enumerate(arp+arp[::-1][:2]):
        tk=t+k*BEAT*2/3
        if tk<TOTAL-1: add(piano(m+12,3.5,.55 if t<LIFT else .65),tk,.10,.35+.3*(k%2))
    t+=BAR;b+=1
ir=rng.standard_normal(int(2.4*SR))*np.exp(-np.arange(int(2.4*SR))/SR*2.2);ir=flt(ir,4000,'lowpass')
wl=fftconvolve(L,ir)[:N];wr=fftconvolve(R,ir[::-1])[:N]
L=L*.7+wl*.012;R=R*.7+wr*.012
fade=np.ones(N);fo=int(TOTAL*SR)-int(3*SR);fade[fo:]=np.linspace(1,0,N-fo).clip(0,1);fade[:int(.8*SR)]=np.linspace(0,1,int(.8*SR))
x=np.stack([L*fade,R*fade],1);x/=np.abs(x).max()+1e-9;x*=.8
wavfile.write(OUT,SR,(x*32767).astype(np.int16))

#!/usr/bin/env python3
"""Cinematic emotional build for the viral cut: soft piano intro, clock ticks in the 'years' section,
riser into the turn, warm full chords + low boom on the turn, bright finale."""
import sys, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve
SR=48000; TOTAL=float(sys.argv[1]); OUT=sys.argv[2]
T_TICK0,T_TICK1,T_RISE,T_TURN,T_FIN=[float(a) for a in sys.argv[3:8]]
N=int((TOTAL+3)*SR); L=np.zeros(N); R=np.zeros(N); rng=np.random.default_rng(7)
mtof=lambda m:440*2**((m-69)/12)
def flt(x,f,k): return sosfilt(butter(2,f,k,fs=SR,output='sos'),x)
def tt(d): return np.arange(int(d*SR))/SR
def add(x,t0,g,pan=.5):
    i=int(t0*SR)
    if i>=N or t0<0: return
    x=x[:N-i]; L[i:i+len(x)]+=x*g*np.sqrt(2*(1-pan)); R[i:i+len(x)]+=x*g*np.sqrt(2*pan)
def piano(m,d=4,v=1):
    t=tt(d);f=mtof(m);x=sum(a*np.sin(2*np.pi*f*h*t)*np.exp(-t*(.9+.7*h)) for h,a in [(1,1),(2,.4),(3,.15),(4,.06)])
    return flt(x*np.minimum(1,t/.01)*v,2800,'lowpass')
def pad(ms,d,lp=1600):
    t=tt(d);x=np.zeros_like(t)
    for m in ms:
        for det in (-.08,.08):
            f=mtof(m)*2**(det/12);ph=rng.random()*6.28
            x+=sum(np.sin(2*np.pi*f*h*t+ph)/h**1.5 for h in (1,2,3,4,5))
    e=np.minimum(1,t/1.5)*np.minimum(1,(d-t)/1.5)
    return flt(x*e,lp,'lowpass')
def tick(hi):
    t=tt(.05);return flt(rng.standard_normal(len(t)),[2500 if hi else 1500,7000],'bandpass')*np.exp(-t*90)
def boom():
    t=tt(2.5);return np.sin(2*np.pi*np.cumsum(38+40*np.exp(-t*6))/SR)*np.exp(-t*1.6)
def riser(d):
    t=tt(d);n=flt(rng.standard_normal(len(t)),900,'highpass');return n*(t/d)**2.5
BPM=70;BEAT=60/BPM;BAR=4*BEAT
A=[[57,60,64],[53,57,60],[48,52,55],[55,59,62]]
t=.3;b=0
while t<TOTAL-1:
    ch=A[b%4]; after=t>=T_TURN
    g=.07 if not after else .11
    add(pad([c-12 for c in ch]+[ch[0]-24],BAR+2,1400 if not after else 2600),t,g)
    arp=[ch[0],ch[1],ch[2],ch[1]+12,ch[2],ch[1]]
    for k,m in enumerate(arp):
        add(piano(m+12,3.5,.6 if not after else .75),t+k*BEAT*2/3,.11,.35+.3*(k%2))
    if after: add(piano(ch[0]+24,4,.5),t,.08,.6)
    t+=BAR;b+=1
t=T_TICK0;k=0
while t<T_TICK1: add(tick(k%2==0),t,.25,.5+.2*((k%2)*2-1));t+=.5;k+=1
add(riser(T_TURN-T_RISE),T_RISE,.06)
add(boom(),T_TURN,.5)
add(boom(),T_FIN,.35)
ir=rng.standard_normal(int(2.6*SR))*np.exp(-np.arange(int(2.6*SR))/SR*2.0);ir=flt(ir,4500,'lowpass')
L=L*.75+fftconvolve(L,ir)[:N]*.012;R=R*.75+fftconvolve(R,ir[::-1])[:N]*.012
fade=np.ones(N);fo=int((TOTAL-2.5)*SR);fade[fo:]=np.linspace(1,0,N-fo).clip(0,1);fade[:int(.5*SR)]=np.linspace(0,1,int(.5*SR))
x=np.stack([L*fade,R*fade],1);x/=np.abs(x).max()+1e-9;x*=.85
wavfile.write(OUT,SR,(x*32767).astype(np.int16))

#!/usr/bin/env python3
"""Uplifting, energetic inspirational bed (~112 BPM, major): bright piano chord stabs, pluck arpeggio,
warm bass, soft four-on-the-floor, claps, shaker; intro build, full groove, lift at LIFT, outro."""
import sys,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;TOTAL=float(sys.argv[1]);OUT=sys.argv[2];LIFT=float(sys.argv[3])
N=int((TOTAL+3)*SR);L=np.zeros(N);R=np.zeros(N);rng=np.random.default_rng(11)
mtof=lambda m:440*2**((m-69)/12)
flt=lambda x,f,k:sosfilt(butter(2,f,k,fs=SR,output='sos'),x)
tt=lambda d:np.arange(int(d*SR))/SR
def add(x,t0,g,pan=.5):
    i=int(t0*SR)
    if i>=N or t0<0:return
    x=x[:N-i];L[i:i+len(x)]+=x*g*np.sqrt(2*(1-pan));R[i:i+len(x)]+=x*g*np.sqrt(2*pan)
def piano(m,d=1.2,v=1):
    t=tt(d);f=mtof(m);x=sum(a*np.sin(2*np.pi*f*h*t)*np.exp(-t*(2+1.2*h)) for h,a in [(1,1),(2,.5),(3,.22),(4,.1)])
    return flt(x*np.minimum(1,t/.004)*v,4200,'lowpass')
def pluck(m,d=.35):
    t=tt(d);f=mtof(m);x=sum(np.sin(2*np.pi*f*h*t)/h for h in (1,2,3,4,5))*np.exp(-t*12);return flt(x,5000,'lowpass')
def bass(m,d):
    t=tt(d);f=mtof(m);x=np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t);return x*np.minimum(1,t/.01)*np.exp(-t*2.2)
def pad(ms,d):
    t=tt(d);x=np.zeros_like(t)
    for m in ms:
        for det in(-.07,.07):x+=sum(np.sin(2*np.pi*mtof(m)*2**(det/12)*h*t)/h**1.6 for h in(1,2,3))
    return flt(x*np.minimum(1,t/.6)*np.minimum(1,(d-t)/.6),1800,'lowpass')
def kick():t=tt(.28);return np.sin(2*np.pi*np.cumsum(48+90*np.exp(-t*32))/SR)*np.exp(-t*11)
def clap():t=tt(.18);return flt(rng.standard_normal(len(t)),[900,5000],'bandpass')*np.exp(-t*24)
def shaker():t=tt(.06);return flt(rng.standard_normal(len(t)),7000,'highpass')*np.exp(-t*80)
def riser(d):t=tt(d);return flt(rng.standard_normal(len(t)),1500,'highpass')*(t/d)**2.5
BPM=112;B=60/BPM;BAR=4*B
CH=[[60,64,67],[55,59,62],[57,60,64],[53,57,60]]  # C G Am F
BS=[36,43,45,41]
t=0;b=0
while t<TOTAL:
    ch=CH[b%4];full=t>=BAR*1.0;lift=t>=LIFT
    add(pad([c for c in ch],BAR+.6),t,.05 if not lift else .07)
    for k in range(4):
        tb=t+k*B
        if tb>=TOTAL-.5:break
        if full: add(kick(),tb,.55)
        if full and k in(1,3): add(clap(),tb,.22)
        for s in range(2): add(shaker(),tb+s*B/2+B/4*0,.07 if full else .04,.65)
        # offbeat piano stabs
        add(sum(piano(c+12,.5,.8) for c in ch),tb+B/2,.10 if full else .07,.4)
        if full: add(bass(BS[b%4],B*.9),tb,.30)
    # pluck arpeggio 8ths
    arp=[ch[0]+24,ch[1]+24,ch[2]+24,ch[1]+24]
    for k in range(8):
        tb=t+k*B/2
        if tb<TOTAL-.5 and (full): add(pluck(arp[k%4]),tb,.08 if not lift else .11,.3+.4*(k%2))
    t+=BAR;b+=1
add(riser(2.0),LIFT-2.0,.05)
ir=rng.standard_normal(int(1.8*SR))*np.exp(-np.arange(int(1.8*SR))/SR*3.0);ir=flt(ir,5000,'lowpass')
L=L*.8+fftconvolve(L,ir)[:N]*.01;R=R*.8+fftconvolve(R,ir[::-1])[:N]*.01
fade=np.ones(N);fo=int((TOTAL-2.2)*SR);fade[fo:]=np.linspace(1,0,N-fo).clip(0,1);fade[:int(.3*SR)]=np.linspace(0,1,int(.3*SR))
x=np.stack([L*fade,R*fade],1);x/=np.abs(x).max()+1e-9;x*=.85
wavfile.write(OUT,SR,(x*32767).astype(np.int16))

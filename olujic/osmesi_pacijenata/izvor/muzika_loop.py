import soundfile as sf,numpy as np
x,sr=sf.read('a.wav');B=60/112*sr;m=x.mean(1)
def lag(e,s):  # fino poravnanje spoja: kraj e se nastavlja na pocetak s
    w=int(.35*sr);b=int(e*B);a=int(s*B);R=int(.012*sr);ref=m[a+R:a+R+w];best=max(range(-R,R+1),key=lambda d:float(np.dot(ref,m[b+R+d:b+R+d+w])/np.linalg.norm(m[b+R+d:b+R+d+w])))
    c=float(np.dot(ref,m[b+R+best:b+R+best+w])/np.linalg.norm(ref)/np.linalg.norm(m[b+R+best:b+R+best+w]));return best,c
for e,s in((16,0),(8,0),(16,8)):print('spoj',e,s,'pomak ms',round(lag(e,s)[0]/sr*1000,2),'poklapanje',round(lag(e,s)[1],2))
half=(0,8) if lag(8,0)[1]>=lag(16,8)[1] else (8,16)
segs=[(0,16)]*6+([(0,8)] if half==(0,8) else [])+([(0,16),(8,16)] if half!=(0,8) else [(0,16)])+[(0,16)]*5+[(0,None)]
xf=int(.02*sr);out=np.zeros((int(125*sr),2));pos=0;J=[]
for i,(s,e) in enumerate(segs):
    a=int(s*B);b=len(x) if e is None else int(e*B)+(lag(e,segs[i+1][0])[0])
    pre=xf if a>=xf else 0
    y=x[a-pre:b].copy()
    # prelaz tik pre udarca kad postoji materijal ispred, inace tik posle
    if i:
        if pre:y[:xf]*=np.linspace(0,1,xf)[:,None]
        else:y[:xf//8]*=np.linspace(0,1,xf//8)[:,None]
    if e is not None:
        if segs[i+1][0]*B>=xf:y[-xf:]*=np.linspace(1,0,xf)[:,None]
        else:
            t=x[b:b+xf//8]*np.linspace(1,0,xf//8)[:,None];y=np.concatenate([y,t])
    out[pos-pre:pos-pre+len(y)]+=y
    if i:J.append(pos/sr)
    pos+=b-a
print('kraj muzike',pos/sr);out=out[:120*sr];out[-int(.05*sr):]*=np.linspace(1,0,int(.05*sr))[:,None]
sf.write('muzika_osmesi_2min.wav',out,sr,subtype='PCM_24')
o=out.mean(1);d=np.abs(np.diff(o));base=np.quantile(d,.9999)
print('spojevi',[round(j,2) for j in J]);print('najveci skok na spojevima / prag',[round(d[int((j-.025)*sr):int((j+.025)*sr)].max()/base,2) for j in J])
print('takt dB oko spoja',[ (round(20*np.log10(o[int((j-.5)*sr):int(j*sr)].std())),round(20*np.log10(o[int(j*sr):int((j+.5)*sr)].std()))) for j in J])
print('peak',np.abs(out).max(),'poslednje s',[round(20*np.log10(o[int(t*sr):int((t+1)*sr)].std()+1e-9)) for t in range(114,120)])

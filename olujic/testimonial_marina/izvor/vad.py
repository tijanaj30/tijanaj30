import soundfile as sf,numpy as np,json
from scipy.ndimage import uniform_filter1d
x,sr=sf.read('src/a48.wav');fr=int(sr*.01)
e=np.array([np.sqrt((x[i*fr:(i+1)*fr]**2).mean()+1e-12) for i in range(len(x)//fr)]);db=20*np.log10(e)
db=uniform_filter1d(db,5)
print('pctl',np.percentile(db,[10,30,50,70,90]).round(1))
KEEP=[[0.0,0.62],[0.85,1.56],[5.86,6.66],[7.28,19.62],[20.42,20.98],[21.42,37.62],[39.56,46.5],[46.54,46.9],[47.44,48.7],[50.2,54.35]]
TH=float(__import__('sys').argv[1])
segs=[]
for a,b in KEEP:
    i0,i1=int(a*100),int(b*100);sp=db[i0:i1]>TH
    # runs
    runs=[];st=None
    for i,v in enumerate(sp):
        if v and st is None:st=i
        if not v and st is not None:runs.append([st,i]);st=None
    if st is not None:runs.append([st,len(sp)])
    # merge gaps <0.3s
    m=[]
    for r in runs:
        if m and r[0]-m[-1][1]<30:m[-1][1]=r[1]
        else:m.append(r)
    m=[r for r in m if r[1]-r[0]>=6]
    for s,e_ in m:
        segs.append([round(max(a,a+s/100-0.08),3),round(min(b,a+e_/100+0.12),3)])
# merge overlaps
out=[]
for s in segs:
    if out and s[0]<=out[-1][1]+0.02:out[-1][1]=max(out[-1][1],s[1])
    else:out.append(s)
json.dump(out,open('segs.json','w'));print(len(out),round(sum(b-a for a,b in out),2));print(out)
r=json.load(open('src/tr.json'));W=[(w['start'],w['end']) for s in r['segments'] for w in s['words']]
fin=[]
for s in out:
    if fin:
        g0,g1=fin[-1][1],s[0]
        inword=any(ws<g0+0.05 and we>g1-0.05 for ws,we in W)
        kept_both=any(abs(g0-b)<1e-6 for a,b in KEEP) or any(abs(g1-a)<1e-6 for a,b in KEEP)
        if (g1-g0<0.35 or inword) and not kept_both: fin[-1][1]=s[1];continue
    fin.append(s)
json.dump(fin,open('segs.json','w'));print(len(fin),round(sum(b-a for a,b in fin),2));print(fin)

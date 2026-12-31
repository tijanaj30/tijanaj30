import json,re,soundfile as sf,numpy as np
from T import T
from seg import cuts
from lv import WHO
A={int(k):v for k,v in json.load(open('al3.json')).items()};x,sr=sf.read('u.wav')
NM=dict(I='Ivica',Da='Danijela',Dr='Dragana',A='Anja',Du='Dušan',Me='Mel',Ir='Irena',Ma='Marina',L='Ljiljana')
TH=[(0,'KAKO SU DOŠLI','bolt'),(3,'KOMUNIKACIJA','chat'),(6,'POVERENJE','hand'),(11,'ZUBNI TEHNIČAR','check'),(13,'DRUGAČIJI PRISTUP','check'),(15,'KOMUNIKACIJA','chat'),(24,'BEZ STRAHA','heart'),(27,'POVERENJE','hand'),(29,'NOVI OSMEH','heart'),(42,'HVALA','heart')]
A[30]=[['U',94.5,0,1],['roku',94.75,0,1],['Sve',95.68,0,1],['je',95.86,0,1],['bilo',95.95,0,1]];T[30]="*U roku.*|Sve je bilo"
FIX=json.load(open('fix.json'))
norm=lambda w:re.sub(r'[^\w]','',w.lower());S=[];seen=set()
def onset(a,b):
    d=np.array([x[int(t*sr):int((t+.03)*sr)].std() for t in np.arange(a+.01,b-.05,.01)]);return a+.01+.01*int(np.argmax(d>max(d.max()*.16,1e-3)))
for i,(a,b) in enumerate(zip(cuts,cuts[1:])):
    a=max(a,10.667) if i==0 else a;G=[]
    if i in T:
        W=[list(w) for w in A[i]];k=0;o=onset(a,b);W[0][1]=max(W[0][1],o)
        for q in range(1,len(W)):W[q][1]=max(W[q][1],W[q-1][1]+.06)
        for g in T[i].split('|'):
            key=False;gw=[]
            for tok in g.split():
                st=tok.startswith('*');en=tok.endswith('*');key=key or st;w=tok.strip('*');assert norm(w)==norm(W[k][0]),(i,w,W[k])
                t=FIX.get(f'{i}:{k}',W[k][1]);gw.append([w,round(t,3),key]);k+=1;key=key and not en
            G.append(gw)
    th=[t for t in TH if t[0]<=i][-1];n=NM[WHO[i]]
    S.append(dict(id=i,who=WHO[i],s=a,e=b,L=b-a,G=G,name=None if n in seen else n,role='pacijent' if WHO[i] in('I','Du','Me') else 'pacijentkinja',theme=th[1],icon=th[2]));seen.add(n)

B=60/112
KR=[(33,99.5,102.03),(26,84.53,87.62),(24,79.83,82.40),(11,42.2,45.067),(12,45.067,47.20),(15,56.8,59.45),(16,60.1,61.333),(17,61.333,63.05),(18,63.233,64.867),(19,64.867,66.45),(9,35.033,40.0),(7,28.233,30.42),(36,106.2,108.78),(41,120.80,122.1),(35,103.7,105.6),(40,115.7,118.55),(42,122.1,123.6),(43,124.733,125.6),(44,125.6,126.667)]
THK={33:('NOVI OSMEH','heart'),26:('BEZ STRAHA','heart'),24:('BEZ STRAHA','heart'),9:('LJUBAZNOST','heart'),42:('VI STE NAŠ RAZLOG','heart'),43:('VI STE NAŠ RAZLOG','heart'),44:('VI STE NAŠ RAZLOG','heart')}
def make(V):
    if V=='D':Q=[dict(s,a=s['s'],b=s['e']) for s in S];GR=3847/30;vb=8;D=GR+9.9;T0=10.667;Q[-1]['b']=Q[-1]['e']=GR
    else:
        Q=[];t=0;seen=set();vb=6;T0=0
        for id,a,b in KR:
            a=round(a*30)/30;n=round((b-a)*30);b=a+n/30;s=S[id];G=[[[w,round(max(x-a,.0)+t,3),k] for w,x,k in g if a-.12<=x<b-.04] for g in s['G']];G=[g for g in G if g]
            nm=NM[s['who']];th=THK.get(id,(s['theme'],s['icon']))
            Q.append(dict(s,a=a,b=b,s=t,e=t+n/30,L=n/30,G=G,name=None if nm in seen else nm,theme=th[0],icon=th[1]));seen.add(nm);t+=n/30
        Q[0]['name']='Danijela';GR=t;D=GR+7.6
    for i,q in enumerate(Q):q['tin']=i>0 and Q[i-1]['theme']!=q['theme'];q['tout']=i<len(Q)-1 and Q[i+1]['theme']!=q['theme']
    return dict(S=Q,T0=T0,GRID=GR,VEIL=GR+vb*B,END=999,D=round(D,3))
if __name__=='__main__':
    import os
    for V in'DK':
        os.makedirs(V,exist_ok=True);P=make(V);json.dump(P,open(V+'/plan.json','w'),ensure_ascii=False);open(V+'/plan.js','w').write('const P='+json.dumps(P,ensure_ascii=False)+';')
        for f in[f'f{i}.woff2' for i in range(11)]+['fonts.css','logo_orig.png','rend.js','ov.html']:
            if not os.path.lexists(V+'/'+f):os.system(f'cp -L {f} {V}/{f}')
        os.system(f'cp ov.html rend.js {V}/');print(V,P['GRID'],P['D'])
    for s in make('K')['S']:print(s['id'],s['who'],f"{s['s']:.2f}-{s['e']:.2f}",s['theme'],' / '.join(' '.join(f"{w}@{t-s['s']:.2f}" for w,t,k in g) for g in s['G']))

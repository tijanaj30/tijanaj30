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
    S.append(dict(id=i,who=WHO[i],s=a,e=b,L=b-a,G=G,name=None if n in seen or i==29 else n,role='pacijent' if WHO[i] in('I','Du','Me') else 'pacijentkinja',theme=th[1],icon=th[2]));seen.add(n)
GR=S[-1]['e']=3847/30;B=60/112
P=dict(S=S,T0=10.667,GRID=GR,VEIL=GR+8*B,END=999,D=round(GR+9.9,3));json.dump(P,open('plan.json','w'),ensure_ascii=False);open('plan.js','w').write('const P='+json.dumps(P,ensure_ascii=False)+';')
if __name__=='__main__':
    for s in S:print(s['id'],s['who'],f"{s['s']:.2f}-{s['e']:.2f}",' / '.join(' '.join(f"{w}@{t-s['s']:.2f}" for w,t,k in g) for g in s['G']))

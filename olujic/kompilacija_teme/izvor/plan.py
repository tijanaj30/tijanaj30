import json,re
al={**json.load(open('al.json')),**json.load(open('al2.json'))};BEAT=60/112;HB=BEAT/2;PH=0
al['A1b']=al['A2'];al['M1a']=al['M1b']=al['M1'];al['G1b']=al['G1'];al['N1a']=al['N1'];al['N3b']=al['N3'];al['A2a']=al['A2'];al['IV4b']=al['IV4'];al['DU3b']=al['DU3']
SR={'IV1':'iv/i4638.mov','IV2':'iv/i4638.mov','IV3':'iv/i4638.mov','IV4b':'iv/i4638.mov','IR1':'iv/i5270.mov','AN1':'iv/i4897.mov','MA1':'iv/i6106.mov'}
exec(open('clips.py').read())
SM=[('A','in.mov',137.75),('IV','iv/i4638.mov',65.3),('M','in.mov',200.1),('D','in.mov',258.0),('I','iv/i5270.mov',28.5),('G','in.mov',119.97),('L','in.mov',184.45),('N','in.mov',111.02),('B','in.mov',2.2)]
norm=lambda w:re.sub(r'[^\w]','',w.lower());extra={'nijedne':'jedne','imate':'ima'}
T=0;S=[];seen=set()
for id,src,a in SM:S.append(dict(id='s'+id,src=src,s=T,e=T+BEAT,parts=[(a,a+BEAT)],L=0,G=[],name=None,theme='',icon='',tin=len(S)>0,tout=True));T+=BEAT
TI=T;prev=None
for id,nm,role,th,ic,parts,txt in C:
    W=[w for w in al[id] if any(a-.35<=w[1]<b-.02 or a<w[2]<=b+.4 for a,b in parts)]
    def tl(t):
        acc=0
        for a,b in parts:
            if t<b:return acc+max(0,t-a)
            acc+=b-a
        return acc
    L=sum(b-a for a,b in parts);G=[];k=0
    for g in txt.split('|'):
        gw=[];key=False
        for tok in g.split():
            st=tok.startswith('*');en=tok.endswith('*');key=key or st;w=tok.strip('*');n=norm(w);j=k
            while j<len(W) and norm(W[j][0])!=n and norm(W[j][0])!=extra.get(n):j+=1
            assert j<len(W) and j-k<=4,(id,w,W[k:k+5]);k=j+1;gw.append([w,round(T+tl(W[j][1]),3),key]);key=key and not en
        G.append(gw)
    kk=-(-(T+L-.02)//HB);E=kk*HB
    if S and prev!=th:S[-1]['tout']=True
    S.append(dict(id=id,src=SR.get(id,'in.mov'),s=T,e=E,parts=parts,L=L,G=G,name=None if nm in seen else nm,role=role,theme=th,icon=ic,tin=prev!=th,tout=False));seen.add(nm);prev=th;T=E
S[-1]['tout']=True;GR=T;T+=8*BEAT
d=dict(S=S,GRID=GR,END=T,D=round(T+3.3,3));json.dump(d,open('plan.json','w'),ensure_ascii=False);open('plan.js','w').write('const P='+json.dumps(d,ensure_ascii=False)+';')
print('GRID',round(GR,2),'END',round(T,2),'D',d['D'])
for s in S[9:]:print(f"{s['s']:.2f}-{s['e']:.2f}",s['theme'],s['id'],s['name'],' / '.join(' '.join(f"{w}{'*' if k else ''}@{t-s['s']:.2f}" for w,t,k in g) for g in s['G']))

import json,re,sys,unicodedata,difflib,numpy as np,soundfile as sf,subprocess
from scipy.signal import butter,sosfilt
html,trj,video=sys.argv[1],sys.argv[2],sys.argv[3]
subprocess.run(['ffmpeg','-v','error','-y','-i',video,'-ac','1','-ar','16000','/tmp/claude-0/al.wav'],check=True)
x,sr=sf.read('/tmp/claude-0/al.wav');x=sosfilt(butter(4,[300,3400],'bandpass',fs=sr,output='sos'),x)
fr=int(sr*.01);E=20*np.log10(np.array([np.sqrt((x[i*fr:(i+1)*fr]**2).mean())+1e-9 for i in range(len(x)//fr)]))
def onset(ws,we):
    a,b=int(ws*100),max(int(ws*100)+3,int(we*100));seg=E[a:b]
    if len(seg)==0:return ws
    th=seg.max()-10
    idx=np.argmax(seg>th);return (a+idx)/100
nz=lambda w:unicodedata.normalize('NFKD',re.sub(r'[^\w]','',w.lower())).encode('ascii','ignore').decode()
r=json.load(open(trj));WW=[(nz(w['word']),w['start'],w['end']) for s in r['segments'] for w in s['words']]
WW=[(a,onset(b,c),c) for a,b,c in WW if a]
s=open(html).read()
m=re.search(r'const PH=(\[\[.*?\]\]);',s,re.S);PH=json.loads(m.group(1).replace('null','null'))
# token list of my captions with phrase/word index
toks=[]
for pi,p in enumerate(PH):
    if p[2]=='T':
        parts=(p[3].replace('|',' ')).split()
        for j,w in enumerate(parts):toks.append((pi,'T',j,w))
    else:
        for j,w in enumerate(p[2].split() if p[2] else []):toks.append((pi,'N',j,w))
        if p[3]:
            for j,w in enumerate(p[3].split()):toks.append((pi,'K',j,w))
A=[nz(t[3]) for t in toks];B=[w[0] for w in WW]
sm=difflib.SequenceMatcher(None,A,B,autojunk=False);T=[None]*len(A)
for blk in sm.get_matching_blocks():
    for k in range(blk.size):T[blk.a+k]=WW[blk.b+k][1]
# fuzzy fill for unmatched using close matches in window
for op,a1,a2,b1,b2 in sm.get_opcodes():
    if op=='replace':
        for k in range(a1,a2):
            best=None
            for q in range(b1,b2):
                rt=difflib.SequenceMatcher(None,A[k],B[q]).ratio()
                if rt>.6 and (best is None or rt>best[0]):best=(rt,q)
            if best:T[k]=WW[best[1]][1]
# interpolate rest, monotonic
idx=[i for i,t in enumerate(T) if t is not None]
for i in range(len(T)):
    if T[i] is None:
        p=max([j for j in idx if j<i],default=None);n=min([j for j in idx if j>i],default=None)
        if p is not None and n is not None:T[i]=T[p]+(T[n]-T[p])*(i-p)/(n-p)
        elif p is not None:T[i]=T[p]+.3*(i-p)
        else:T[i]=T[n]
for i in range(1,len(T)):T[i]=max(T[i],T[i-1]+.05)
# write back: per phrase word times (index 5), start (0), key time (4)
wt={}
for (pi,kind,j,w),t in zip(toks,T):wt.setdefault(pi,[]).append((kind,j,w,round(t,3)))
miss=[toks[i][3] for i in range(len(toks)) if i not in idx]
for pi,p in enumerate(PH):
    L=wt.get(pi,[])
    if not L:continue
    p[0]=L[0][3]
    if p[2]=='T':
        na=len(p[3].split('|')[0].split());p[4]=L[na][3] if na<len(L) else L[-1][3]
    else:
        n=[x for x in L if x[0]=='N'];k=[x for x in L if x[0]=='K']
        if k:p[4]=k[0][3]
        if n:p[1]=n[-1][3]
        p.append([[x[2],x[3]] for x in n])
s=s[:m.start(1)]+json.dumps(PH,ensure_ascii=False)+s[m.end(1):]
# use explicit word times + no early lead
old="const ws=p[2]?p[2].split(' '):[];const n=ws.length;let g=[];\n ws.forEach((w,j)=>{const tw=p[0]+(p[1]-p[0])*j/Math.max(n,1);"
assert old in s
s=s.replace(old,"const ws=p[2]?p[2].split(' '):[];const n=ws.length;let g=[];\n ws.forEach((w,j)=>{const tw=p[5]?p[5][j][1]:p[0]+(p[1]-p[0])*j/Math.max(n,1);")
s=s.replace("if(p[3])G.push({t:p[4]-.05,","if(p[3])G.push({t:p[4]-.02,")
s=s.replace("const cur=G.filter(g=>t>=g.t-.1).pop();","const cur=G.filter(g=>t>=g.t-.03).pop();")
s=s.replace("const k=eo(P(t,tw-.1,tw+.25));","const k=eo(P(t,tw-.04,tw+.26));")
s=s.replace("const a=eo(P(t,cur.t-.05,cur.t+.4)),b=P(t,cur.kt-.05,cur.kt+.4);","const a=eo(P(t,cur.t-.03,cur.t+.4)),b=P(t,cur.kt-.02,cur.kt+.4);")
open(html,'w').write(s)
print('unmatched/interp:',miss)
for p in PH:print(p[0],p[2][:40] if p[2]!='T' else 'T:'+p[3],p[4] if p[3] else '')

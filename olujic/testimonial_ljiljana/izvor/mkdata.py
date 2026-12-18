import json,sys
W=json.load(open(sys.argv[1])); mode=sys.argv[2]; dur=float(sys.argv[3]); out=sys.argv[4]
FIX={'kraj?':'kraju?','međusobnog':'međusobni','kontakta,':'kontakt,','razgovara':'razgovaraš','istina':'istinita,','dolađaš.':'dolaziš.'}
def disp(i):
    w=W[i][0]
    if w=='radili' and i+1<len(W) and W[i+1][0]=='mi.': return 'mi'
    if w=='mi.' and i>0 and W[i-1][0]=='radili': return 'radili.'
    return FIX.get(w,w)
SPEC=[(0,2,3),(4,4,5),(6,10,None),(11,14,None),(15,18,19),(20,25,None),(26,32,None),(33,34,None),(35,37,None),(38,38,39),(40,43,None),(None,None,44),
 (45,49,None),(50,53,None),(54,55,56),(57,59,None),(60,66,None),(67,71,None),(72,79,None),(80,82,(83,85)),(86,86,87),(88,93,None),(94,95,96)]
idx={w[0]+str(round(w[1],2)):i for i,w in enumerate(W)}
P=[]
for a,b,k in SPEC:
    if a is not None and a>=len(W): continue
    words=[[disp(i),W[i][1]] for i in range(a,b+1)] if a is not None else []
    key=None
    if k is not None:
        if isinstance(k,tuple): key=[' '.join(disp(i) for i in range(k[0],k[1]+1)),W[k[0]][1]]
        else: key=[disp(k),W[k][1]]
    s=words[0][1] if words else key[1]
    P.append({'s':s,'words':words,'key':key})
for i,p in enumerate(P):
    nxt=P[i+1]['s'] if i+1<len(P) else dur
    p['e']=max(nxt-0.03, (p['key'][1]+0.9) if p['key'] else 0) if i+1<len(P) else dur
    if i+1<len(P) and p['e']>P[i+1]['s']: P[i+1]['s']=p['e']+0.01
D={'mode':mode,'dur':dur,'phrases':P,
   'hook':{'t1':float(sys.argv[5]),'html':sys.argv[6]},
   'end':{'t0':float(sys.argv[7]),'html':sys.argv[8],'cta':sys.argv[9] if len(sys.argv)>9 else ''}}
open(out,'w').write('const D='+json.dumps(D,ensure_ascii=False)+';')
print(len(P),'phrases')

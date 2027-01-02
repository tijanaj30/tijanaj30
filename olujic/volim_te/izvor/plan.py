import json,re
W=json.load(open('w.json'))
T="""@O@ pacijentkinja
koja me je|*drugi put*|videla u životu,
rekla mi je|*da me voli.*
To je moja|pacijentkinja|*Nataša,*
znam da će ona|sad ovo gledati.
Bila je proba|*privremenih kruna,*
išla je|ka vratima,
okrenula se|i rekla mi je
Nevena,|*volim te.*
Ja u tom momentu|nisam znala
kako da|*reagujem,*
bila sam|*zbunjena*
jer s jedne strane|želim da zadržim
tu|*profesionalnost,*
a s druge strane|to me je
*jako dirnulo.*
I navelo me|da mislim o tome
koliko neki|*postupci*
koji mi radimo
i ne obraćamo|pažnju na njih,
nekim ljudima|*zaista znače.*
Ono što je za nas|možda neki
sasvim običan|*svakodnevni*|*postupak,*
nekim ljudima|ne možemo ni
da zamislimo|*koliko znači.*
Znaju da su|*iskreno saslušani*
i da su|*bitni,*
da ih|*čujemo.*
Zato verujem|da ukoliko želimo
*više dobrote*|oko sebe
i da prenesemo|drugima,
treba da je|*negujemo u sebi.*
A da bi se|to desilo,
znamo odakle|treba da|*krenemo.*
Počnimo|*od sebe.*""".replace('@O@','Ona')
G=[];i=0
for g in T.split('\n'):
    L=[]
    for l in g.split('|'):
        k=l.startswith('*');ws=l.strip('*').split();L.append(dict(k=k,w=[[w,W[i+j][1]] for j,w in enumerate(ws)]));i+=len(ws)
    G.append(dict(L=L,t=L[0]['w'][0][1],last=W[i-1][2]))
assert i==len(W),(i,len(W))
for a,b in zip(G,G[1:]):a['e']=min(b['t']-.05,a['last']+.75)
G[-1]['e']=74.0
json.dump(dict(G=G,D=78.2,V=73.95),open('plan.json','w'),ensure_ascii=False);open('plan.js','w').write('const P='+json.dumps(dict(G=G,D=78.2,V=73.95),ensure_ascii=False))
for g in G:print(g['t'],g['e'],' / '.join(' '.join(w for w,_ in l['w']) for l in g['L']))

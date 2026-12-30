import json,re
al=json.load(open('al.json'));BEAT=60/112;HB=BEAT/2;PH=.26
# id, person, role, theme, parts[(in,out)], key, groups: words verbatim; *key*
C=[('A1','Anja','pacijentkinja','BEZ STRAHA','heart',[(125.42,128.86)],"Nisam nijedne sekunde|imala osećaj|da sam *kod zubara.*"),
('N1','Ljiljana','pacijentkinja','BEZ STRAHA','heart',[(111.70,116.62)],"*Bez ikakvog straha,*|*bez treme,*|znači, potpuno|sam bila *opuštena.*"),
('B1','Danijela','pacijentkinja','POVERENJE','hand',[(43.47,47.62)],"Meni ste ulili|*veliko poverenje*|na *prvi pogled.*"),
('M1','Marina','pacijentkinja','KOMUNIKACIJA','chat',[(188.74,193.92)],"Kada god|sam vas pitala,|dobila sam *automatski odgovor*|i to mi je ulivalo|*dodatno poverenje.*"),
('B2','Danijela','pacijentkinja','KOMUNIKACIJA','chat',[(77.45,82.36)],"Meni ste vi svi|kontaktirali|*kako se osećam,*|meni je to|*strašno značilo.*"),
('A2','Anja','pacijentkinja','KOMUNIKACIJA','chat',[(120.27,123.0),(123.56,125.3)],"Vi ste *jako prijatni*|preko telefona,|sve je bilo *predivno.*|Kao da sam došla|*u svoju porodicu.*"),
('L1','','pacijentkinja','KOMUNIKACIJA','chat',[(180.2,181.68),(183.06,184.9)],"Ta *komunikacija*|koja je potrebna|imaš *kada dođeš.*"),
('N2','Ljiljana','pacijentkinja','DOGOVOR','check',[(104.77,108.78)],"Tu mogu da kažem|*šta mi smeta,*|*šta je potrebno*|uraditi."),
('I1','Irena','pacijentkinja','DOGOVOR','check',[(156.87,161.82)],"Samo *zubni tehničar*|može da shvati ono|šta su bile *moje želje.*"),
('D1','Dušan','pacijent','BRZO I LAKO','bolt',[(207.93,210.95)],"zato što smo sve|završavali *ovde*|*na licu mesta.*"),
('D2','Dušan','pacijent','BRZO I LAKO','bolt',[(217.42,222.55)],"Sve je bilo|od prvog dana|i *profesionalno*|i *brzo dogovoreno.*"),
('G1','','pacijent','LJUDSKOST','heart',[(165.33,170.85)],"Imate *pristup*|prema pacijentima|i tu neku *ljubaznost*|koju imate *u sebi.*")]
norm=lambda w:re.sub(r'[^\w]','',w.lower())
extra={'nijedne':'jedne','imate':'ima'}
T=0;S=[];seen=set();names={'G1':'Dušan','L1':'Ljiljana'}
for id,nm,role,th,ic,parts,txt in C:
    nm=nm or names[id];W=[w for w in al[id] if any(a-.35<=w[1]<b-.02 or a<w[2]<=b+.4 for a,b in parts)]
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
            st=tok.startswith('*');en=tok.endswith('*');key=key or st;w=tok.strip('*');n=norm(w)
            j=k
            while j<len(W) and norm(W[j][0])!=n and norm(W[j][0])!=extra.get(n):j+=1
            assert j<len(W) and j-k<=4,(id,w,W[k:k+4]);k=j+1
            gw.append([w,round(T+tl(W[j][1]),3),key]);key=key and not en
        G.append(gw)
    e=T+L;kk=-(-(e-PH)//HB);E=PH+kk*HB   # snap cut up to next half-beat
    p=(id,nm,role);first=(nm,id) if nm in('Dušan','Ljiljana') and id in('G1','L1') else nm
    S.append(dict(id=id,s=T,e=E,parts=parts,L=L,G=G,name=None if first in seen else nm,role=role,theme=th,icon=ic));seen.add(first);T=E
for id,a in(('sA',138.05),('sL',184.42),('sM',202.15),('sD',261.0),('sN',103.32)):
    S.append(dict(id=id,s=T,e=T+BEAT,parts=[(a,a+BEAT)],L=0,G=[],name=None,theme='',icon=''));T+=BEAT
W=al['B3'];S.append(dict(id='B3',s=T,e=T+BEAT*4.5,parts=[(88.56,88.56+BEAT*4.5)],L=1.87,G=[[['Moj',T+.02,False],['osmeh',T+W[1][1]-88.56,False]],[['govori',T+W[2][1]-88.56,True],['sve.',T+W[3][1]-88.56,True]]],name=None,theme='',icon=''));T+=BEAT*4.5
json.dump(dict(S=S,END=T,D=round(T+3.3,3)),open('plan.json','w'),ensure_ascii=False)
open('plan.js','w').write('const P='+json.dumps(dict(S=S,END=T,D=round(T+3.3,3)),ensure_ascii=False)+';')
print('END',T,'D',T+3.3)
for s in S:print(s['id'],round(s['s'],2),round(s['e'],2),s['name'],' / '.join(' '.join(f"{w}{'*' if k else ''}@{t-s['s']:.2f}" for w,t,k in g) for g in s['G']))

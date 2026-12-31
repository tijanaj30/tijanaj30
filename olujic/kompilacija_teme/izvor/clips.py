al['A2a']=[[w,round(a-83.745,3),round(b-83.745,3),p] for w,a,b,p in al['A2']];al['A2a'][0][1]=36.50
SR['A2a']='iv/i4897.mov'
def fix(k,w,t,n=0):
    x=[q for q in al[k] if norm(q[0])==w][n];x[1]=t;x[2]=max(x[2],t+.05)
norm=lambda w:re.sub(r'[^\w]','',w.lower())
for k in list(al):al[k]=[list(q) for q in al[k]]
fix('IV1','pa',20.13);fix('N3b','evo',103.49);fix('DA1','obilazila',8.38);fix('MA1','hvala',53.38);fix('IV2','kada',28.18,1);fix('AN1','hvala',132.24);fix('DU3b','hvala',264.60,1)
fix('DU1','mi',241.47);fix('DU1','objasnite',241.62);fix('DA2','potpuno',29.36)
C=[('IV1','Ivica','pacijent','KAKO SU DOŠLI','bolt',[(20.09,23.16)],"Pa video sam|*vašu reklamu*|na *Instagramu.*"),
('DA1','Danijela','pacijentkinja','KAKO SU DOŠLI','bolt',[(8.33,13.52)],"Obilazila sam|*više ordinacija,*|ali me je baš privukla|*tvoja obrnuta metoda.*"),
('DU1','Dušan','pacijent','KOMUNIKACIJA','chat',[(238.52,241.06),(241.44,243.06)],"*Mnogo je značilo*|što ste vi bili tu|da lepo mi *objasnite sve.*"),
('A2a','Anja','pacijentkinja','KOMUNIKACIJA','chat',[(36.42,39.30)],"Vi ste *jako prijatni*|preko telefona,|sve je bilo *predivno.*"),
('N2','Dragana','pacijentkinja','KOMUNIKACIJA','chat',[(104.77,108.72)],"Tu mogu da kažem|*šta mi smeta,*|*šta je potrebno*|uraditi."),
('M1a','Marina','pacijentkinja','KOMUNIKACIJA','chat',[(188.74,191.50)],"Kada god|sam vas pitala,|dobila sam *automatski odgovor.*"),
('L1','Ljiljana','pacijentkinja','KOMUNIKACIJA','chat',[(180.2,181.68),(183.06,184.9)],"Ta *komunikacija*|koja je potrebna|imaš *kada dođeš.*"),
('DA2','Danijela','pacijentkinja','DRUGAČIJI PRISTUP','check',[(29.32,31.93)],"Potpuno|*obrnutu metodu*|koja do sada|*nije viđena.*"),
('DR1','Dragana','pacijentkinja','DRUGAČIJI PRISTUP','check',[(91.72,93.08),(93.78,96.60)],"Potpuno *logična,*|baš onakva|*kakva treba da bude.*"),
('I1','Irena','pacijentkinja','ZUBNI TEHNIČAR','check',[(156.87,161.82)],"Samo *zubni tehničar*|može da shvati ono|šta su bile *moje želje.*"),
('IV2','Ivica','pacijent','POVERENJE','hand',[(26.33,27.70),(28.14,32.18)],"Bio sam malo|*nepoverljiv.*|Kada sam došao,|video sam da je pristup radu|*ozbiljan, profesionalan.*"),
('B1','Danijela','pacijentkinja','POVERENJE','hand',[(43.47,47.62)],"Meni ste ulili|*veliko poverenje*|na *prvi pogled.*"),
('G1','Mel','pacijent','LJUBAZNOST','heart',[(165.33,170.85)],"Imate *pristup*|prema pacijentima|i tu neku *ljubaznost*|koju imate *u sebi.*"),
('A1b','Anja','pacijentkinja','LJUBAZNOST','heart',[(123.60,125.33)],"Kao da sam došla|*u svoju porodicu.*"),
('N3b','Dragana','pacijentkinja','NOVI OSMEH','heart',[(103.46,104.72)],"Evo ga|*moj novi osmeh!*"),
('IV3','Ivica','pacijent','NOVI OSMEH','heart',[(45.17,49.12)],"Odlazim kući|*nasmejan i srećan*|zbog *novih zuba.*"),
('B3','Danijela','pacijentkinja','NOVI OSMEH','heart',[(88.62,90.55)],"Moj osmeh|*govori sve.*"),
('MA1','Marina','pacijentkinja','HVALA','heart',[(53.34,54.52)],"*Hvala vama puno.*"),
('IV4b','Ivica','pacijent','HVALA','heart',[(63.68,64.24)],"*Hvala i vama.*"),
('DU3b','Dušan','pacijent','HVALA','heart',[(264.55,265.18)],"*Hvala vama.*"),
('AN1','Anja','pacijentkinja','HVALA','heart',[(132.2,132.95)],"*Hvala vam puno.*")]

import whisper,numpy as np,soundfile as sf,json,torch
from whisper.timing import find_alignment
from T import T
from seg import cuts
torch.set_num_threads(4);m=whisper.load_model('turbo');tok=whisper.tokenizer.get_tokenizer(True,language='sr',task='transcribe',num_languages=m.num_languages);x,_=sf.read('u.wav')
M=lambda au:whisper.log_mel_spectrogram(whisper.pad_or_trim(au.astype(np.float32)),n_mels=128)
y,_=sf.read('../komp/t/in.wav')
for a,b in((58.5,65.3),(61.5,64.6),(62.2,64.4)):
    q=y[int(a*16000):int(b*16000)];print('DA',a,b,m.decode(M(q/abs(q).max()*.7),whisper.DecodingOptions(language='sr',fp16=False,without_timestamps=True)).text,flush=True)
O={}
for i,t in T.items():
    a,b=cuts[i],cuts[i+1];au=x[int(a*16000):int(b*16000)];au=np.pad(au/(abs(au).max()+1e-6)*.7,(4800,4800));t=t.replace('*','').replace('|',' ');W=[]
    for w in find_alignment(m,tok,tok.encode(' '+t),M(au),int((b-a+.6)*100)):
        s=w.word.strip()
        if not s:continue
        if W and s in ',.!?':continue
        W.append([s,round(float(a-.3+w.start),2),round(float(a-.3+w.end),2),round(float(w.probability),2)])
    O[i]=W;print(i,round(a,2),round(b,2),' '.join(f"{w}@{s}({p})" for w,s,e,p in W),flush=True);json.dump(O,open('al3.json','w'),ensure_ascii=False)
print('KRAJ')

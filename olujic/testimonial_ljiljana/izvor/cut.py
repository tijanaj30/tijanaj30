import json,subprocess,sys
segs=json.load(open(sys.argv[1])); outdir=sys.argv[2]; zooms=json.loads(sys.argv[3])
TM="zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0:peak=4,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=saturation=0.93"
import os; os.makedirs(outdir,exist_ok=True); L=[]
for i,(a,b) in enumerate(segs):
    z=zooms[i%len(zooms)]; d=b-a
    vf=f"{TM},scale={int(1080*z)}:{int(1920*z)},crop=1080:1920:(iw-1080)/2:(ih-1920)*0.32,setsar=1,fps=30"
    out=f'{outdir}/p{i:02d}.mov'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a),'-t',str(d),'-i','src/video.bin','-map','0:v:0','-map','0:a:0','-vf',vf,'-af',f"aformat=channel_layouts=mono,afade=t=in:d=0.015,afade=t=out:st={d-0.015:.3f}:d=0.015",'-c:v','libx264','-crf','16','-preset','fast','-pix_fmt','yuv420p','-c:a','pcm_s16le','-ar','48000',out],check=True);L.append(os.path.basename(out))
open(f'{outdir}/list.txt','w').write(''.join(f"file '{p}'\n" for p in L))
r=json.load(open('src/tr_l.json'));W=[(w['word'].strip(),w['start'],w['end']) for s in r['segments'] for w in s['words']]
out=[];t=0
for a,b in segs:
    for w in W:
        if a-0.05<=w[1]<b: out.append([w[0],round(t+max(w[1],a)-a,3),round(t+min(w[2],b)-a,3)])
    t+=b-a
json.dump(out,open(sys.argv[4],'w'),ensure_ascii=False);print('dur',round(t,2),len(out))

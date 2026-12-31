import cv2,numpy as np,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(1);W,H=1080,1920;B=60/112
HDR="zscale=t=linear:npl=520,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.5:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=saturation=0.78,"
C=[('A','in.mov',137.6,.8,2),('IV','iv/i4638.mov',65.2,.8,2),('M','in.mov',199.85,.85,2),('D','in.mov',257.85,.75,2),('I','iv/i5270.mov',28.3,.9,2),('G','in.mov',119.95,.58,2),('L','in.mov',184.3,.85,2),('N','in.mov',110.82,.8,2),('B','in.mov',1.1,1.8,4)]
FACE={'N':(395,665,155),'B':(600,640,290),'IV':(605,775,190)}
fc=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml');eo=lambda x:1-(1-min(max(x,0),1))**3
b=0;J=[]
for i,(n,s,a,d,k) in enumerate(C):n!='I' or J.append((i,n,s,a,d,round(b*B*30),round((b+k)*B*30)));b+=k
def go(j):
    i,n,s,a,d,f0,f1=j;N=f1-f0;k=(N/30)/d
    vf=(HDR if n in('IV','I') else '')+f"setpts=(PTS-STARTPTS)*{k:.4f},minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none"
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(d+.035),'-i',s,'-an','-vf',vf,'-frames:v',str(N),'-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True);F=np.frombuffer(r.stdout,np.uint8).reshape(-1,H,W,3)
    fs=[]
    for im in F[::6]:
        D=fc.detectMultiScale(cv2.cvtColor(cv2.resize(im,(540,960)),6),1.08,6,minSize=(45,45));D=[x for x in D if 120<x[1]+x[3]/2<620]
        if D:x,y,w,h=max(D,key=lambda q:q[2]);fs.append((2*x+w,2*y+h,2*w))
    fx,fy,fw=np.median(fs,axis=0) if fs and n not in('N','B') else FACE[n]
    z0=float(np.clip(340/fw,1.08,2.05));cv2.imwrite(f'osm/raw_{n}.png',F[len(F)//2])
    o=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','12','-preset','veryfast','-threads','1','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'osm/s_{i}.mp4'],stdin=subprocess.PIPE)
    for q in range(N):
        t=q/30;im=F[min(q,len(F)-1)];z=z0*(1+.06*t/(N/30))*(1+(.16 if i else .08)*(1-eo(t/.27)))
        x0=np.clip(fx-540/z,0,W-W/z);y0=np.clip(fy-800/z,0,H-H/z)
        v=cv2.warpAffine(im,np.float32([[z,0,-x0*z],[0,z,-y0*z]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        if z>1.15:v=cv2.addWeighted(v,1.45,cv2.GaussianBlur(v,(0,0),1.6),-.45,0)
        if i and q<4:v=cv2.blur(v,((38,24,12,6)[q]*2+1,1))
        if i and q<3:v=(v+(255.-v)*(.28,.16,.06)[q]).astype(np.uint8)
        o.stdin.write(v.tobytes())
    o.stdin.close();o.wait();return n,len(F),N,round(fx),round(fy),round(fw),round(z0,2),r.stderr[-150:]
with ThreadPoolExecutor(3) as e:
    for r in e.map(go,[j for j in J if len(sys.argv)<2 or j[1] in sys.argv[1:]]):print(r,flush=True)
open('osm/l.txt','w').write(''.join(f"file 's_{j[0]}.mp4'\n" for j in J));print('kadrova',J[-1][-1])

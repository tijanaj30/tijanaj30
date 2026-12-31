GB={}
for q,n_ in enumerate('A IV M D I G L N B'.split()):
    r_=subprocess.run(['ffmpeg','-v','error','-i',f'osm/s_{q}.mp4','-vf',"select='gte(n,9)'",'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    X_=np.frombuffer(r_,np.uint8).reshape(-1,H,W,3)[:23];g_=14;tw=(W-2*g_)//3;th_=(H-2*g_)//3;cw=640;ch=int(cw*th_/tw);y0_=max(0,790-int(ch*.46))
    GB[q]=[cv2.resize(z_[y0_:y0_+ch,220:860],(tw,th_),interpolation=cv2.INTER_AREA) for z_ in X_]
def grid(f):
    out=np.zeros((H,W,3),np.uint8);out[:]=(0xEC,0xF2,0xF5)
    for q,t in enumerate([4,0,8,2,6,1,7,3,5]):
        d=f-round(q*60/112*15)
        if d<0:continue
        r,c=divmod(t,3);x,y=c*(tw+g_),r*(th_+g_);L=len(GB[t]);k=f%(2*L-2);cr=GB[t][k if k<L else 2*L-2-k]
        u=min(1,(d+1)/8);s=max(.05,1+2.2*(u-1)**3+1.2*(u-1)**2);w2,h2=int(tw*s),int(th_*s);p=cv2.resize(cr,(w2,h2));X0,Y0=x+tw//2-w2//2,y+th_//2-h2//2;a0,b0=max(0,X0),max(0,Y0);a1,b1=min(W,X0+w2),min(H,Y0+h2);out[b0:b1,a0:a1]=p[b0-Y0:b1-Y0,a0-X0:a1-X0]
    return out

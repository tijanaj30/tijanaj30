import sys,cv2,numpy as np
from uvodm import *
best=[8,12,int(sys.argv[1]) if len(sys.argv)>1 else 0,4,12,16,16,4,16];S=2
out=np.zeros((H*S,W*S,3),np.uint8);out[:]=(0xEC,0xF2,0xF5)
for t in range(9):
    c=cv2.VideoCapture(f'osm/s_{t}.mp4')
    for _ in range(9+best[t]+1):z=c.read()[1]
    p=cv2.resize(z[y0:y0+ch,x0+(75 if t==8 else 0):x0+(75 if t==8 else 0)+cw],(tw*S,th*S),interpolation=cv2.INTER_LANCZOS4)
    if t==7:p=np.clip(255*(p/255.)**.85,0,255).astype(np.uint8)
    p=cv2.addWeighted(p,1.35,cv2.GaussianBlur(p,(0,0),2),-.35,0);r,k=divmod(t,3);x,y=(X0+k*(tw+g))*S,(Y0+r*(th+g))*S;out[y:y+th*S,x:x+tw*S]=p
o=cv2.resize(out,(W,H),interpolation=cv2.INTER_AREA);cv2.imwrite('olujic_thumbnail_mozaik.png',o);cv2.imwrite('olujic_thumbnail_mozaik.jpg',o,[1,95])
a=cv2.resize(o,(540,960));b=cv2.resize(o[285:1635],(540,675));d=cv2.resize(o[240:1680],(540,720));P=np.full((960,1700,3),90,np.uint8);P[:,:540]=a;P[100:775,580:1120]=b;P[100:820,1160:1700]=d;cv2.imwrite('M/tz.png',P)

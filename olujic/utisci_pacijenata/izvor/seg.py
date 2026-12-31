import cv2,numpy as np,soundfile as sf
cuts=[10.6,12.667,18.233,19.97,22.433,23.8,26.133,28.233,32.233,35.033,40.067,42.2,45.067,49.8,54.8,56.8,59.967,61.333,63.233,64.867,66.633,68.367,73.067,74.967,79.833,82.467,84.533,87.667,88.833,91.433,94.167,96.167,97.7,99.5,102.033,103.7,105.833,110.3,112.333,113.767,115.7,118.733,122.1,124.733,125.6,126.667,128.2]
if __name__=='__main__':
    c=cv2.VideoCapture('u.mp4');o=[];fr={}
    for i,(a,b) in enumerate(zip(cuts,cuts[1:])):fr[int((a+b)/2*30)]=(i,a)
    k=0
    while 1:
        r=c.grab()
        if not r:break
        if k in fr:
            im=cv2.resize(c.retrieve()[1],(180,320))[30:230];cv2.putText(im,f'{fr[k][0]}: {fr[k][1]:.1f}',(3,16),0,.5,(0,255,255),1);o.append(im)
        k+=1
    while len(o)%12:o.append(o[0]*0)
    cv2.imwrite('s2.png',np.vstack([np.hstack(o[i:i+12]) for i in range(0,len(o),12)]))

import numpy as np,cv2,sys,os,subprocess
o=sys.argv[1];out=f'C_{o}';os.makedirs(out,exist_ok=True)
def rgba(p): im=cv2.imread(p,cv2.IMREAD_UNCHANGED);return im[...,:3].astype(np.float32),im[...,3:4].astype(np.float32)/255
for i in range(165):
    f=f'{i:04d}.png';bg=cv2.imread('bg/'+f).astype(np.float32);m=cv2.imread('mask/'+f,0).astype(np.float32)[...,None]/255
    c,a=rgba(f'L_{o}_back/'+f);img=bg*(1-a)+c*a
    img=img*(1-m)+bg*m
    for L in [f'L_{o}_front/',f'OV/']:
        c,a=rgba(L+f);img=img*(1-a)+c*a
    cv2.imwrite(f'{out}/'+f,img.clip(0,255).astype(np.uint8))
subprocess.run(['ffmpeg','-v','error','-y','-framerate','30','-i',f'{out}/%04d.png','-ss','5.5','-t','5.5','-i','../out/olujic_promo_viralna.mp4','-map','0:v','-map','1:a','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-shortest',f'opcija_{o}.mp4'],check=True)

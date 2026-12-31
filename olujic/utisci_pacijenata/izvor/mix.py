import soundfile as sf,numpy as np,json
P=json.load(open('plan.json'));sr=48000;N=int(P['D']*sr);v,_=sf.read('v_glas.wav');m,_=sf.read('v_mus.wav');mu,_=sf.read('m2.wav')
o=np.zeros((N,2));n=min(N,len(v));o[:n]+=v[:n]+m[:n]
s=int((107.16+4*60/112)*sr);e=np.zeros((N,2));g=int(P['GRID']*sr);q=mu[s:s+N-g]*.985;q[:480]*=np.linspace(0,1,480)[:,None];e[g:g+len(q)]=q
V=np.zeros((N,2));V[:n]=v[:n];sf.write('mix.wav',o+e,sr,subtype='PCM_24');sf.write('mix_bez.wav',V,sr,subtype='PCM_24');print('peak',abs(o+e).max(),abs(V).max())

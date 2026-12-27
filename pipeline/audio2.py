import numpy as np, soundfile as sf, json, librosa
SR=44100
J=json.load(open('segs.json')); segs=J['segs']; QT=J['qt']; TOTAL=J['total']
mus,_=sf.read('music.wav'); mus=mus.mean(1) if mus.ndim>1 else mus
n=int((TOTAL+1)*SR)
fxb=np.zeros(n); vox=np.zeros(n)
fx={k:sf.read(k+'.wav')[0] for k in ['tick','tickhi','ding','whoosh','pop','fanfare']}
def at(buf,x,t,g=1.0):
    s=int(t*SR); e=min(n,s+len(x)); buf[s:e]+=x[:e-s]*g
def nar(name,t):
    y,_=librosa.load(f'nar/{name}.wav',sr=SR); y=y/np.abs(y).max()*0.9; at(vox,y,t)
for kind,st,du,arg in segs:
    if kind=='intro': at(fxb,fx['whoosh'],0.2); at(fxb,fx['fanfare'],0.3,0.6); nar('intro',0.5)
    if kind=='level': at(fxb,fx['whoosh'],st); at(fxb,fx['fanfare'],st+0.2,0.6); nar(f'lvl{arg}',st+0.3)
    if kind=='q':
        q=QT[arg]; at(fxb,fx['whoosh'],st); nar(f'q{arg}',st+0.4)
        for j in range(4): at(fxb,fx['pop'],st+0.5+j*0.2,0.5)
        for s in range(7): at(fxb,fx['tickhi' if s>=4 else 'tick'],st+q['tin']+s,0.9)
        at(fxb,fx['ding'],st+q['trev']); nar(f'a{arg}',st+q['trev']+0.15)
        at(fxb,fx['pop'],st+q['tfact'],0.4); nar(f'f{arg}',st+q['tfact'])
    if kind=='end': at(fxb,fx['whoosh'],st); at(fxb,fx['fanfare'],st+0.2,0.7); nar('end',st+1.0)
# música con "ducking" bajo la voz
m=np.zeros(n); L=min(n,len(mus)); m[:L]=mus[:L]
env=np.abs(vox); k=int(0.25*SR); env=np.convolve(env,np.ones(k)/k,'same')
duck=1-0.6*np.clip(env/0.05,0,1)
mix=m*0.20*duck+fxb*0.8+vox*1.0
e=int(TOTAL*SR); f=int(1.5*SR); mix[e-f:e]*=np.linspace(1,0,f); mix[e:]=0
sf.write('audio2.wav',mix/np.abs(mix).max()*0.95,SR); print('ok',TOTAL)

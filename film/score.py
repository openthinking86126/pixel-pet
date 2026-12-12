"""Original music-box motif, USB sweep and small confirmation tones."""
import numpy as np,wave
from pathlib import Path
Path('build').mkdir(exist_ok=True)
sr=48000
a=np.zeros((sr*16,2))
rng=np.random.default_rng(17)
def bell(t,n,dur,vol,pan=.5,soft=False):
    i=int(t*sr);x=np.arange(min(len(a)-i,round(dur*sr)))/sr
    p=2*np.pi*440*2**((n-69)/12)*x
    y=np.sin(p)+np.sin(2.008*p)*.13+np.sin(3.001*p)*.05
    env=np.sin(np.pi*x/dur)**1.7 if soft else np.exp(-x*5/dur)*(1-np.exp(-410*x))
    a[i:i+len(x)]+=np.outer(y*env*vol,np.sqrt([1-pan,pan]))
for j,chord in enumerate([(38,57,62,65),(34,53,57,62),(41,53,60,64),(36,55,60,64)]*2):
    for k,n in enumerate(chord):bell(j*2+k*.02,n,2.95,.069 if k==0 else .029,.2+.18*k,True)
    for k in [0,3,5,7]:
        if j==6:continue
        bell(j*2+k*.25,chord[1+(j+k)%3]+12,1.28,.052,.24+.55*rng.random())
for f,n in [(5,81),(17,77),(32,74),(64,72),(79,77),(90,81),(104,84),(161,62),(205,74),(214,77),(220,81),(242,84),(251,86),(263,89),(282,72),(296,69),(311,77),(328,74),(333,81),(339,86)]:
    bell((f-1)/24,n,1.65,.114);bell((f+4)/24,n,1.3,.027,.8)
for f in [64,110,158,204,242,282,327]:
    i=(f-1)*2000;x=np.arange(5000)/sr
    a[i:i+len(x)]+=np.outer((.12*rng.normal(size=len(x))+.2*np.sin(1234*x))*np.exp(-x*95),[.7,.7])
x=np.arange(4*sr)/sr
a[108*2000:108*2000+len(x)]+=np.stack([.042*np.sin(6.283*(100*x+60*x*x))*np.sin(np.pi*x/4)**2*pan for pan in [1-x/4,x/4]],1)
a[-44000:]*=np.linspace(1,0,44000)[:,None]
with wave.open('build/score.wav','wb') as w:
    w.setparams((2,2,sr,0,'NONE',''));w.writeframes((a*26300/np.abs(a).max()).astype('<i2').tobytes())

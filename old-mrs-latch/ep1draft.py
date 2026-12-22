"""Listening draft of episode 1: her voice, the sounds, no pictures yet."""
import sys;sys.path.insert(0,'voice')
import numpy as np,sound as sd
from take import read,f0
from scipy.signal import resample_poly,butter,sosfilt,fftconvolve
SR=48000
F='voice/%s.wav'
# line: options (file,start,end); the option nearest the approved pitch is used
L=[('These three men never existed.',[('ferry2',0,3.2)]),
('They were three sisters,',[('ferry2',3.99,5.98)]),
("hiding behind men's names.",[('ferry2',6.47,9.02)]),
('Currer was Charlotte.',[('ep1b1',3.43,5.07)]),
('Ellis was Emily.',[('ep1b1',5.77,7.29)]),
('Acton was Anne.',[('ep1b1',8.05,9.72)]),
('One day the postman came looking for Currer Bell.',[('ep1b1',10.79,14.65)]),
('Their own father told him there was no such person.',[('ep1b1',15.56,18.91)]),
('He only learned the truth when Charlotte handed him the book.',[('ep1b2',3.63,7.80)]),
('She walked into her London publisher and told two men there.',[('ep1b2',8.86,13.38)]),
('Even a friend in New Zealand knew.',[('ep1b2',14.09,16.32)]),
('That makes seven.',[('ep1b2',17.20,18.23)]),
('Their brother lived in the same house.',[('ferry2',10.37,13.01)]),
('Nobody told him.',[('ep1b3c',4.74,6.19)]),
("He had been the family's great hope.",[('ep1b3',6.06,8.99)]),
('Charlotte wrote that their books would only have reminded him of his wasted talent.',[('ep1b3c',11.15,16.63)]),
('He died in eighteen forty-eight, at thirty-one.',[('ep1b3c',17.93,22.05)]),
('He never knew.',[('ferry2',13.92,15.0)]),
('Now you do.',[('ferry2',16.86,17.76)])]

# silence after each line, and what happens in it: S lamp swing, K a key drops, C cut to a new scene, V the viewer's shadow, N knocks at the door
GAP=[(.95,'S'),(.45,''),(.65,''),(.80,'K'),(.80,'K'),(1.35,'K C N'),(.55,''),(.75,''),(1.10,'K C'),(1.30,'K K C'),(.95,'K'),(1.50,'C'),(1.15,''),(.95,''),(.80,''),(1.05,''),(1.15,''),(1.75,'V K'),(1.4,'')]
def knock():
    n=int(.22*SR);t=np.arange(n)/SR;r=np.random.RandomState(4);x=sum(a*np.sin(2*np.pi*f*t)*np.exp(-t/d) for f,d,a in((118,.050,1.),(196,.034,.7),(342,.020,.45),(610,.010,.25)));x+=.35*r.randn(n)*np.exp(-t/.004);x[:24]*=np.linspace(0,1,24);return x*.55
def clip(f,a,b,trim=None):
    x,sr=read(F%f);x=resample_poly(x,SR//sr,1);i=max(0,int((a-.04)*SR));y=x[i:int((b+.13)*SR)].copy();e=int(.012*SR) if a>0 else 48
    if f=='ferry2' and a==0:                                      # the long breath inside the first line, shortened as in the approved film
        p,q,k=1.18,1.80,.34;m=int((p+k/2)*SR);n=int((q-k/2)*SR);c=int(.02*SR);l,r=y[:m+c].copy(),y[n-c:].copy();l[-2*c:]*=np.linspace(1,0,2*c);r[:2*c]*=np.linspace(0,1,2*c);y=np.concatenate([l[:-2*c],l[-2*c:]+r[:2*c],r[2*c:]])
    y[:e]*=np.linspace(0,1,e);e=int(.09*SR);y[-e:]*=np.linspace(1,0,e)**1.5;return y,(0 if a==0 else min(a,.04))
def rms(x):return np.sqrt(np.mean(x**2)+1e-12)
def build():
    t=.15;V=[];it=[];cue=[];keys=0
    for (txt,o),(gap,ev) in zip(L,GAP):
        y,lead=clip(*o[0]);d=len(y)/SR-.17;V.append((t-lead,y));cue.append((round(t,2),round(t+d,2),txt));e=t+d;u=e+.22
        for k in ev.split():
            if k=='S':it.append((e+.02,sd.swing(1.05),1.0))
            if k=='K':
                last=txt.startswith('He never');z=u+(.75 if last else 0);it+=[(z-.085,sd.latch(1.2 if last else 1.),.62),(z+.07,sd.clink(1,1+.025*(keys%4-1)),.55)];keys+=1;cue.append((round(z,2),None,'key %d'%keys));u=z+.42
            if k=='V':it.append((e+.10,sd.whoosh(.85),.8))
            if k=='N':it+=[(u+.52,knock(),.75),(u+.74,knock(),.62)]
        t=e+gap+(.62 if 'V' in ev else 0)
    end=t;N=int(end*SR);v=np.zeros(N+SR)
    ref=np.median([rms(y) for _,y in V])
    for a,y in V:i=max(0,int(a*SR));v[i:i+len(y)]+=y*np.clip(ref/rms(y),.6,1.7)
    v=v[:N];v=sosfilt(butter(2,75,'high',fs=SR,output='sos'),v);env=np.sqrt(sosfilt(butter(1,9,fs=SR,output='sos'),v**2).clip(0)+1e-9);th=ref*.9;g=np.where(env>th,(th/env)**.42,1.);g=sosfilt(butter(1,14,fs=SR,output='sos'),g-1)+1;v*=g
    v/=rms(v[np.abs(v)>1e-3]);v*=.115;l=.42;v=np.where(np.abs(v)>l*.6,np.sign(v)*(l*.6+l*.4*np.tanh((np.abs(v)-l*.6)/(l*.4))),v)
    B=sd.mix(end,it,sd.room(end))[:N];a=np.sqrt(sosfilt(butter(1,5,fs=SR,output='sos'),v**2).clip(0));duck=1-.38*np.clip(a/.05,0,1)
    ir=np.random.RandomState(3).randn(2,int(.32*SR));q=np.arange(ir.shape[1])/SR;ir=ir*np.exp(-6.9*q/.26)*(q>.004);ir=np.stack([sosfilt(butter(2,3800,fs=SR,output='sos'),r) for r in ir]);wet=np.stack([fftconvolve(v,r)[:N] for r in ir],1);wet*=rms(v)/rms(wet)*.10
    y=B*duck[:,None]*.80+v[:,None]*1.30+wet;p=np.abs(y).max();return (y/p*.92 if p>.92 else y),cue,end
if __name__=='__main__':
    y,cue,end=build();sd.save('voice/ep1_draft.wav',y)
    for c in sorted(cue,key=lambda c:c[0]):print(c)
    print('length',round(end,1))

import sys;sys.path.insert(0,'voice')
import numpy as np,sound as sd
from take import read
from scipy.signal import resample_poly,butter,sosfilt,fftconvolve
from film3 import CUE as C
SR=48000;N=int(C['end']*SR)
CUT={'ferry':('ferry2',[(0,3.2),(3.99,5.98),(6.47,9.02),(10.37,13.01),(13.92,15.0),(16.86,17.76)],(1.18,1.80,.34)),
     'friend':('friend2',[(0,2.47),(3.2,4.6),(4.91,6.56),(7.38,9.52),(9.97,10.79),(12.38,13.18)],None),
     'oldman':('oldman1',[(0,2.79),(3.9,5.48),(6.11,7.88),(9.11,10.76),(11.31,12.43),(13.97,14.64)],None)}
def rms(x):return np.sqrt(np.mean(x**2)+1e-12)
def voice(k):
    fn,seg,trim=CUT[k];x,sr=read(f'voice/{fn}.wav');x=resample_poly(x,SR//sr,1);out=np.zeros(N);T=[]
    act=np.concatenate([x[int(a*SR):int(b*SR)] for a,b in seg]);ref=rms(act)
    for (a,b),cue in zip(seg,(C['l1'],C['l2'],C['l3'],C['l4'],C['l5'],C['l6'])):
        i=max(0,int((a-.05)*SR));y=x[i:int((b+.16)*SR)].copy();lead=int(a*SR)-i
        if trim and a==0:                                    # shorten one over-long pause inside the first line
            p,q,keep=trim;m=int(p*SR)+int(keep*SR/2);n=int(q*SR)-int(keep*SR/2);f=int(.02*SR);l,r=y[:m+f].copy(),y[n-f:].copy();l[-2*f:]*=np.linspace(1,0,2*f);r[:2*f]*=np.linspace(0,1,2*f);y=np.concatenate([l[:-2*f],l[-2*f:]+r[:2*f],r[2*f:]])
        e=int(.012*SR) if a>0 else 48;y[:e]*=np.linspace(0,1,e);e=int(.10*SR);y[-e:]*=np.linspace(1,0,e)**1.5
        y*=np.clip(ref/rms(y),.75,1.35);j=int(cue*SR)-lead;j=max(j,0);out[j:j+len(y)]+=y[:N-j];T.append((round(cue,2),round(cue+(len(y)/SR)-.21,2)))
    out=sosfilt(butter(2,75,'high',fs=SR,output='sos'),out)
    # even out the level gently, like a hand on the fader
    env=np.sqrt(sosfilt(butter(1,9,fs=SR,output='sos'),out**2).clip(0)+1e-9);th=ref*.9;g=np.where(env>th,(th/env)**.42,1.);g=sosfilt(butter(1,14,fs=SR,output='sos'),g-1)+1;out*=g
    out/=rms(out[np.abs(out)>1e-3]);print(k,T);out*=.115;L=.42;return np.where(np.abs(out)>L*.6,np.sign(out)*(L*.6+L*.4*np.tanh((np.abs(out)-L*.6)/(L*.4))),out)
def fx():
    k=C['keys'];it=[(C['swing']-.02,sd.swing(1.05),1.0)]
    for i,a in enumerate(k):it+=[(a-.085,sd.latch(),.62),(a+.07,sd.clink(1,1+.03*(i-1)),.55)]
    it+=[(C['shadow'],sd.whoosh(.85),.9),(C['key']-.085,sd.latch(1.2),.95),(C['key']+.07,sd.clink(1,.94),.75)]
    return sd.mix(C['end'],it,sd.room(C['end']))
if __name__=='__main__':
    F=fx();sd.save('voice/none.wav',F)
    for k in CUT:
        v=voice(k);a=np.sqrt(sosfilt(butter(1,5,fs=SR,output='sos'),v**2).clip(0));duck=1-.38*np.clip(a/.05,0,1)
        ir=np.random.RandomState(3).randn(2,int(.32*SR));t=np.arange(ir.shape[1])/SR;ir=ir*np.exp(-6.9*t/.26)*(t>.004);ir=np.stack([sosfilt(butter(2,3800,fs=SR,output='sos'),r) for r in ir]);wet=np.stack([fftconvolve(v,r)[:N] for r in ir],1);wet*=rms(v)/rms(wet)*.10
        y=F*duck[:,None]*.80+v[:,None]*1.30+wet;p=np.abs(y).max();y=y/p*.92 if p>.92 else y;sd.save(f'voice/mix_{k}.wav',y);print(k,'peak',round(float(p),2))

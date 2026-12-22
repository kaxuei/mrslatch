import sys;sys.path.insert(0,'voice')
import numpy as np
from take import read
from scipy.signal import resample_poly,butter,sosfilt,fftconvolve
import sound as sd,wave
SR=48000;END=9.7;N=int(END*SR)
SEG=[(0,.71,.10),(1.21,2.51,.10+1.05),(3.77,4.65,5.20),(5.15,7.50,6.36)]
rms=lambda x:np.sqrt(np.mean(x**2)+1e-12)
x,sr=read('voice/troll2.wav');x=resample_poly(x,SR//sr,1);out=np.zeros(N)
ref=rms(np.concatenate([x[int(a*SR):int(b*SR)] for a,b,_ in SEG]))
for a,b,c in SEG:
    i=max(0,int((a-.05)*SR));y=x[i:int((b+.12)*SR)].copy();lead=int(a*SR)-i;e=int(.012*SR) if a else 48;y[:e]*=np.linspace(0,1,e);e=int(.08*SR);y[-e:]*=np.linspace(1,0,e)**1.5
    y*=np.clip(ref/rms(y),.75,1.35);j=max(0,int(c*SR)-lead);out[j:j+len(y)]+=y[:N-j]
out=sosfilt(butter(2,75,'high',fs=SR,output='sos'),out)
env=np.sqrt(sosfilt(butter(1,9,fs=SR,output='sos'),out**2).clip(0)+1e-9);th=ref*.9;g=np.where(env>th,(th/env)**.42,1.);g=sosfilt(butter(1,14,fs=SR,output='sos'),g-1)+1;out*=g
out/=rms(out[np.abs(out)>1e-3]);out*=.115;L=.42;v=np.where(np.abs(out)>L*.6,np.sign(out)*(L*.6+L*.4*np.tanh((np.abs(out)-L*.6)/(L*.4))),out)
w=wave.open('out/film2v.wav');F=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,w.getnchannels()).astype(float)/32768;F=F[:N];F=np.pad(F,((0,N-len(F)),(0,0)))
a=np.sqrt(sosfilt(butter(1,5,fs=SR,output='sos'),v**2).clip(0));duck=1-.70*np.clip(a/.05,0,1)
ir=np.random.RandomState(3).randn(2,int(.32*SR));t=np.arange(ir.shape[1])/SR;ir=ir*np.exp(-6.9*t/.26)*(t>.004);ir=np.stack([sosfilt(butter(2,3800,fs=SR,output='sos'),r) for r in ir]);wet=np.stack([fftconvolve(v,r)[:N] for r in ir],1);wet*=.10*rms(v)/rms(wet)*1.3
y=F*duck[:,None]*.80+v[:,None]*1.30+wet;p=np.abs(y).max();y=y/p*.92 if p>.92 else y;sd.save('voice/mix_troll.wav',y);print('peak',round(float(p),2))
from mux import mux,lufs
mux('out/film2v.mp4','voice/mix_troll.wav','out/troll_voice.mp4',-16.);print(lufs('out/troll_voice.mp4'))
# voice against the background in the moments she speaks
for a,b,c in SEG:
    s=slice(int(c*SR),int((c+b-a)*SR));print(round(c,2),'voice over background dB',round(20*np.log10(rms(v[s]*1.3)/rms(F[s]*duck[s,None]*.8)),1))
sp=butter(3,[300,4000],'band',fs=SR,output='sos');V=sosfilt(sp,v*1.3);B=sosfilt(sp,(F*duck[:,None]*.8).mean(1))
for a,b,c in SEG:
    s=slice(int(c*SR),int((c+b-a)*SR));print(round(c,2),'speech range only dB',round(20*np.log10(rms(V[s])/rms(B[s])),1))

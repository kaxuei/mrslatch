"""Voice, effects and beds for one episode. Times are the same ones the picture uses."""
import sys;sys.path.insert(0,'voice')
import numpy as np,sound as sd
from scipy.signal import butter,sosfilt,fftconvolve
from ep1draft import clip,rms,SR
def layout(L):
    """L: (text, file, start, end, silence before). returns start and end of every line"""
    V=[];E=[];t=0.
    for txt,f,a,b,g in L:t+=g;V.append(round(t,3));t+=b-a;E.append(round(t,3))
    return V,E
def dips(f,a,b,n=6):
    from take import read
    x,sr=read('voice/%s.wav'%f);y=x[int(a*sr):int(b*sr)];w=int(.03*sr);e=np.convolve(y**2,np.ones(w)/w,'same')[::int(.01*sr)];o=[]
    for i in np.argsort(e):
        if 12<i<len(e)-12 and all(abs(i-j)>18 for j in o):o.append(i)
        if len(o)==n:break
    return sorted((round(i*.01,2),round(10*np.log10(e[i]/e.max()+1e-9))) for i in o)
def build(L,V,items,beds,end,duck=.45):
    N=int(end*SR);v=np.zeros(N+3*SR);Y=[clip(f,a,b) for _,f,a,b,_ in L];ref=np.median([rms(y) for y,_ in Y])
    for (y,lead),a in zip(Y,V):i=max(0,int((a-lead)*SR));v[i:i+len(y)]+=y*np.clip(ref/rms(y),.5,2.4)
    v=v[:N];v=sosfilt(butter(2,75,'high',fs=SR,output='sos'),v);env=np.sqrt(sosfilt(butter(1,9,fs=SR,output='sos'),v**2).clip(0)+1e-9);th=ref*.8;g=np.where(env>th,(th/env)**.45,1.);g=sosfilt(butter(1,14,fs=SR,output='sos'),g-1)+1;v*=g
    v/=rms(v[np.abs(v)>1e-3]);v*=.115;l=.42;v=np.where(np.abs(v)>l*.6,np.sign(v)*(l*.6+l*.4*np.tanh((np.abs(v)-l*.6)/(l*.4))),v)
    B=sd.mix(end,items,beds)[:N];B=np.pad(B,((0,max(0,N-len(B))),(0,0)));a=np.sqrt(sosfilt(butter(1,5,fs=SR,output='sos'),v**2).clip(0));d=1-duck*np.clip(a/.05,0,1)
    ir=np.random.RandomState(3).randn(2,int(.32*SR));q=np.arange(ir.shape[1])/SR;ir=ir*np.exp(-6.9*q/.26)*(q>.004);ir=np.stack([sosfilt(butter(2,3800,fs=SR,output='sos'),r) for r in ir]);wet=np.stack([fftconvolve(v,r)[:N] for r in ir],1);wet*=rms(v)/rms(wet)*.10
    bg=B*d[:,None]*.85;fg=v[:,None]*1.30+wet;y=bg+fg;p=np.abs(y).max();sp=lambda x:sosfilt(butter(2,[300,4000],'band',fs=SR,output='sos'),x.mean(1));b,f=sp(bg),sp(fg)
    rep=[round(20*np.log10(rms(f[int(a*SR):int((a+e-s)*SR)])/rms(b[int(a*SR):int((a+e-s)*SR)])),1) for (_,_,s,e,_),a in zip(L,V)]
    return (y/p*.92 if p>.92 else y),rep
def bed(end,parts):
    """room tone everywhere, plus beds that belong to one scene: (sound, start)"""
    n=int(end*SR);b=sd.room(end)[:n]
    for s,a in parts:i=int(a*SR);m=min(len(s),n-i);b[i:i+m]+=s[:m]
    return b
if __name__=='__main__':
    for f,a,b in(('v2b',8.88,13.07),('v2b',18.14,21.45),('vx',4.80,7.93),('v3a',4.28,7.86),('v3a',11.82,16.16),('v3a',17.61,21.80),('v3a',23.43,27.36),('v3b',10.31,13.22),('v3b',15.95,19.97),('v3b',22.49,24.91),('v3c',3.99,6.87),('v3c',7.67,11.94),('v3c',20.93,25.03),('v4a2',19.50,22.66),('v4b',10.14,13.45),('v4b',7.11,9.31),('v4b',21.57,23.51),('v4c',4.30,9.11),('v4a2',28.20,30.39),('v5a',4.65,9.03),('v5b',5.19,9.96),('v5b',15.55,18.68),('v5b',22.89,27.05),('vx',19.43,22.74),('vx',24.59,28.10),('v5c',5.59,10.24),('v5c',16.41,19.67)):print(f,a,b,dips(f,a,b,4))

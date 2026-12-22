"""Final sound for episode 1. Every time comes from cues.py, the same clock the picture uses."""
import sys;sys.path.insert(0,'voice')
import numpy as np,sound as sd,cues as c
from scipy.signal import butter,sosfilt,fftconvolve
from ep1draft import L,clip,knock,rms,SR
def bp(x,lo,hi,o=2):return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def flip(seed=1):
    """a paper cut-out turning over"""
    n=int(.34*SR);t=np.arange(n)/SR;r=np.random.RandomState(seed);e=np.exp(-((t-.10)/.045)**2)+.8*np.exp(-((t-.20)/.035)**2);return bp(r.randn(n),900,5200)*e*.34+bp(r.randn(n),160,520)*e*.30
def foot(v=1.,seed=2):
    """a shoe on a wooden floor"""
    n=int(.26*SR);t=np.arange(n)/SR;r=np.random.RandomState(seed);x=sum(a*np.sin(2*np.pi*f*t)*np.exp(-t/d) for f,d,a in((92,.045,1.),(171,.028,.55),(405,.012,.25)));x+=bp(r.randn(n),500,3200)*np.exp(-t/.010)*.45;j=int(.07*SR);x[j:]+=.35*bp(r.randn(n-j),700,3600)*np.exp(-np.arange(n-j)/SR/.008);x[:20]*=np.linspace(0,1,20);return x*.5*v
def tick(p=1.):
    n=int(.22*SR);t=np.arange(n)/SR;return sum(a*np.sin(2*np.pi*f*p*t)*np.exp(-t/d) for f,d,a in((3480,.055,1.),(5210,.035,.6),(6870,.022,.35)))*.16*np.minimum(t/.0006,1)
def door(open_=True):
    n=int(.60*SR);x=np.zeros(n);t=np.arange(n)/SR;r=np.random.RandomState(9)
    if open_:
        k=sd.latch(.7);x[:len(k)][:n]+=k[:n]*.55;q=sd.creak(.42,140,.55);i=int(.10*SR);x[i:i+len(q)]+=q[:n-i]*.8;return x
    x+=sum(a*np.sin(2*np.pi*f*t)*np.exp(-t/d) for f,d,a in((74,.13,1.2),(128,.08,.8),(236,.04,.4)));x+=bp(r.randn(n),300,2600)*np.exp(-t/.018)*.9;x[:20]*=np.linspace(0,1,20);return x*.62
def rustle(seed=4,s=.30):
    n=int(s*SR);t=np.arange(n)/n;r=np.random.RandomState(seed);return bp(r.randn(n),1400,7000)*np.sin(np.pi*t)**2*(.5+.5*np.abs(np.interp(t,np.linspace(0,1,14),r.randn(14))))*.22
def thump():
    n=int(.5*SR);t=np.arange(n)/SR;return (np.sin(2*np.pi*(58*t+1.2*(1-np.exp(-t/.03))))*np.exp(-t/.11)+.25*bp(np.random.RandomState(6).randn(n),200,1500)*np.exp(-t/.02))*.8
def items():
    I=[]
    for a in(c.SW1,c.SW2,c.SW3,c.SW4):I.append((a[0]-.02,sd.swing(a[1]-a[0]+.05),.95))
    I+=[((c.SW2[0]+c.SW2[1])/2-.12,flip(1),.75),((c.SW3[0]+c.SW3[1])/2-.12,flip(2),.75),((c.SW4[0]+c.SW4[1])/2-.12,flip(3),.75)]
    for i,k in enumerate(c.KEY):
        last=i==len(c.KEY)-1;I+=[(k-.085,sd.latch(1.2 if last else 1.),.92 if last else .62),(k+.07,sd.clink(1,.94 if last else 1+.022*(i%4-1)),.70 if last else .52)]
    I+=[(c.KNOCK[0],knock(),.80),(c.KNOCK[1],knock(),.66),(c.SW2[0]-.9,rustle(3,.26),.35),(c.BOOK+.02,rustle(5,.36),.55)]
    I+=[(k+.10,foot(1.,i),.62-.05*i) for i,k in enumerate(c.STEPS)]+[(34.02,rustle(6,.30),.50)]
    I+=[(k,tick(1+.035*i),.50) for i,k in enumerate(c.TICK)]
    I+=[(c.DOOR_IN-.09,door(True),.62),(c.DOOR_OUT,door(False),.95),(c.BRUSH+.30,rustle(8,.20),.30)]
    I+=[(k+.14,foot(1.,3+i),.62*(.80**i)) for i,k in enumerate(c.WALK)]+[(c.SHADOW,sd.whoosh(.85),.85)]
    return I
def beds(end):
    n=int(end*SR);t=np.arange(n)/SR;b=sd.room(end)[:n]
    s=sd.sea(6.6,.115);m=len(s);q=np.arange(m)/SR;s=s*np.clip(q/.35,0,1)*np.clip((6.6-q)/.45,0,1);i=int((c.CUT[3]-.25)*SR);b[i:i+m]+=s[:n-i]        # the sea, under the ship only
    r=np.random.RandomState(12)                                                                                                                       # her sisters' pens, while the door is open
    j=int(c.DOOR_IN*SR)+int(.2*SR);e=int(c.DOOR_OUT*SR);z=np.zeros(e-j);k=0
    while k<len(z)-int(.2*SR):
        d=int(r.uniform(.05,.13)*SR);z[k:k+d]+=bp(r.randn(d),2600,7800)*np.hanning(d)*r.uniform(.4,1);k+=d+int(r.uniform(.02,.14)*SR)
    b[j:e]+=z*.024;return b
def build():
    end=c.END;N=int(end*SR);v=np.zeros(N+2*SR);Y=[clip(*o[0]) for _,o in L];assert len(Y)==len(c.V);ref=np.median([rms(y) for y,_ in Y]);prev=0
    for (y,lead),a,(txt,_) in zip(Y,c.V,L):
        d=len(y)/SR-.17;print(f'{a:6.2f} to {a+d:6.2f}  gap before {a-prev:5.2f}  {txt}');assert a>=prev-.001,txt;prev=a+d
        i=int((a-lead)*SR);v[i:i+len(y)]+=y*np.clip(ref/rms(y),.6,1.7)
    v=v[:N];v=sosfilt(butter(2,75,'high',fs=SR,output='sos'),v);env=np.sqrt(sosfilt(butter(1,9,fs=SR,output='sos'),v**2).clip(0)+1e-9);th=ref*.9;g=np.where(env>th,(th/env)**.42,1.);g=sosfilt(butter(1,14,fs=SR,output='sos'),g-1)+1;v*=g
    v/=rms(v[np.abs(v)>1e-3]);v*=.115;l=.42;v=np.where(np.abs(v)>l*.6,np.sign(v)*(l*.6+l*.4*np.tanh((np.abs(v)-l*.6)/(l*.4))),v)
    B=sd.mix(end,items(),beds(end))[:N];B=np.pad(B,((0,max(0,N-len(B))),(0,0)));a=np.sqrt(sosfilt(butter(1,5,fs=SR,output='sos'),v**2).clip(0));duck=1-.45*np.clip(a/.05,0,1)
    ir=np.random.RandomState(3).randn(2,int(.32*SR));q=np.arange(ir.shape[1])/SR;ir=ir*np.exp(-6.9*q/.26)*(q>.004);ir=np.stack([sosfilt(butter(2,3800,fs=SR,output='sos'),r) for r in ir]);wet=np.stack([fftconvolve(v,r)[:N] for r in ir],1);wet*=rms(v)/rms(wet)*.10
    bg=B*duck[:,None]*.80;fg=v[:,None]*1.30+wet;y=bg+fg;p=np.abs(y).max();return (y/p*.92 if p>.92 else y),bg,fg
if __name__=='__main__':
    y,bg,fg=build();sd.save('out/ep1.wav',y)
    sp=lambda x:sosfilt(butter(2,[300,4000],'band',fs=SR,output='sos'),x.mean(1))
    b,f=sp(bg),sp(fg);print('voice over background in each line, dB:')
    Y=[len(clip(*o[0])[0])/SR-.17 for _,o in L]
    print([round(20*np.log10(rms(f[int(a*SR):int((a+d)*SR)])/rms(b[int(a*SR):int((a+d)*SR)])),1) for a,d in zip(c.V,Y)])

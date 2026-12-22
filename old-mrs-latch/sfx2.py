"""New sounds for episodes 2 to 5, all made from scratch."""
import numpy as np
from scipy.signal import butter,sosfilt
import sound as sd
from sound import SR
from ep1mix import bp,flip,foot,tick,door,rustle,thump
from ep1draft import knock
def rs(k):return np.random.RandomState(k)
def T(s):return np.arange(int(s*SR))/SR
def lp(x,f,o=2):return sosfilt(butter(o,f,fs=SR,output='sos'),x)
def moo(s=1.1,p=1.,v=1.):
    t=T(s);f=(105+38*np.sin(np.pi*np.clip(t/s,0,1))**.8)*p*(1+.012*np.sin(2*np.pi*5.2*t));ph=np.cumsum(f)/SR;x=2*(ph%1)-1;o=np.clip(t/(.28*s),0,1);y=bp(x,260,520)*1.4+bp(x,650,1100)*.8*o+bp(x,1900,2600)*.16*o+lp(x,240)*.6;return y*np.minimum(t/.07,1)*np.clip((s-t)/(.32*s),0,1)**.8*.42*v
def clonk(v=1.,p=1.):
    """a cowbell hit once"""
    t=T(.8);x=sum(a*np.sin(2*np.pi*f*p*t+k)*np.exp(-t/d) for k,(f,d,a) in enumerate(((562,.11,1.),(845,.09,.8),(1390,.05,.4),(2210,.03,.25),(3120,.02,.16))));x[:480]+=bp(rs(3).randn(480),800,6000)*np.exp(-np.arange(480)/90.)*.7;return x*.36*v
def thud(v=1.):
    t=T(.7);return (np.sin(2*np.pi*(44*t+1.8*(1-np.exp(-t/.05))))*np.exp(-t/.17)*1.3+lp(rs(8).randn(len(t)),420)*np.exp(-t/.07)*1.5+bp(rs(9).randn(len(t)),700,3800)*np.exp(-t/.05)*.16)*.8*v
def crunch(k=1,v=1.):
    """a boot in snow"""
    t=T(.26);r=rs(k);g=(r.rand(len(t))<.035)*r.randn(len(t))*3;return (bp(g,900,6500)*.9+bp(r.randn(len(t)),1400,5200)*.16)*np.sin(np.pi*np.clip(t/.26,0,1))**.7*.42*v
def slurp(k=1):
    t=T(.34);r=rs(k);f=700+900*t/.34;x=bp(r.randn(len(t)),500,2600)*(.5+.5*np.sin(2*np.pi*np.cumsum(28+30*t)/SR))+.25*np.sin(2*np.pi*np.cumsum(f)/SR)*(r.randn(len(t))*.3+1);return x*np.sin(np.pi*t/.34)**1.5*.13
def gulp():
    t=T(.24);f=170+260*np.clip((t-.06)/.12,0,1)**2;return np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/.24)**2*.26
def tock(k=1,v=1.,p=1.):
    """wood on wood"""
    t=T(.14);r=rs(k);j=1+.05*r.randn();x=sum(a*np.sin(2*np.pi*f*j*p*t)*np.exp(-t/d) for f,d,a in((640,.018,1.),(1180,.012,.6),(2050,.007,.4)));x[:200]+=bp(r.randn(200),1200,7000)*np.exp(-np.arange(200)/40.)*.8;return x*.40*v
def spoon():
    x=np.zeros(int(.6*SR))
    for a,g,k in((0,1,1),(.11,.55,2),(.19,.35,3),(.245,.2,4)):y=tock(k,g,1.25);i=int(a*SR);x[i:i+len(y)]+=y
    return x
def clatter(n=26,s=1.5,k=5):
    r=rs(k);x=np.zeros(int((s+.3)*SR))
    for i in range(n):y=tock(100+i,.25+.75*r.rand(),.7+.8*r.rand());a=int(s*r.rand()**1.5*SR);x[a:a+len(y)]+=y
    return x*.9
def cough(k=1,v=1.):
    x=np.zeros(int(.62*SR));r=rs(k)
    for a,g,d in((0,1.,.13),(.24,.8,.11)):
        n=int(.22*SR);t=np.arange(n)/SR;e=np.minimum(t/.006,1)*np.exp(-t/(d*.6));y=(bp(r.randn(n),500,1500)*1.6+bp(r.randn(n),1500,4200)*.7+bp(2*((np.cumsum(150-150*t)/SR)%1)-1,300,900)*.5)*e;i=int(a*SR);x[i:i+n]+=y*g
    return x*.34*v
def gears(s=2.5,rate=9.,v=1.,grow=False):
    n=int(s*SR);x=np.zeros(n+SR);k=0;a=0.
    while a<s:
        y=tock(200+k%7,.55+.35*((k%4)==0),1.5 if k%2 else 1.1);z=sd.modes(.09,[1850,3300],[.012,.008],[.12,.08]);y=y.copy();y[:min(len(y),len(z))]+=z[:min(len(y),len(z))];i=int(a*SR);x[i:i+len(y)]+=y*(min(1,.25+a/s*1.1) if grow else 1);a+=1/rate;k+=1
    x=x[:n]+sd.creak(s,38,.30)[:n]*.5;x[-2000:]*=np.linspace(1,0,2000);return x*.55*v
def clap(s=2.5,n=22,v=1.,k=3):
    """a small theatre clapping"""
    r=rs(k);N=int(s*SR);x=np.zeros(N+SR)
    for i in range(n):
        p=r.uniform(.20,.30);a=r.rand()*p;f=r.uniform(900,2200)
        while a<s-.1:m=int(.05*SR);t=np.arange(m)/SR;y=bp(r.randn(m),f*.6,f*2.2)*np.exp(-t/.008);j=int((a+.012*r.randn()+.02)*SR);x[j:j+m]+=y*r.uniform(.4,1);a+=p
    t=np.arange(N)/SR;return x[:N]*np.minimum(t/.35,1)*np.clip((s-t)/.5,0,1)*.075*v
def jingle(s=1.6,v=1.):
    x=np.zeros(int((s+.4)*SR));r=rs(5)
    for b in np.arange(0,s,.21):
        for q in range(5):y=sd.modes(.20,np.array([4200,5900,7400,8900])*r.uniform(.94,1.06),[.05,.045,.03,.02],[.6,1,.6,.4]);i=int((b+r.rand()*.03)*SR);x[i:i+len(y)]+=y*r.uniform(.4,1)*np.clip(1-b/s,.15,1)
    return x*.05*v
def steam(s=1.3,v=1.):
    t=T(s);r=rs(6);f=900+900*(t/s)**2;return (bp(r.randn(len(t)),2500,9000)*.5+np.sin(2*np.pi*np.cumsum(f)/SR)*.10*(t/s)**2)*np.clip(t/s,0,1)**1.6*np.clip((s-t)/.06,0,1)*.17*v
def grumble(s=.8,v=1.):
    t=T(s);f=78+16*np.sin(2*np.pi*3.4*t);ph=np.cumsum(f)/SR;x=2*(ph%1)-1;return (bp(x,180,420)+.5*bp(x,600,900))*np.sin(np.pi*t/s)*(.6+.4*np.sin(2*np.pi*8*t)**2)*.34*v
def wind(s,v=.05):
    n=int(s*SR);t=np.arange(n)/SR;r=rs(14);a=bp(r.randn(n),260,900);b=bp(r.randn(n),900,2200);w=.5+.5*np.sin(2*np.pi*t/3.7+.8);return (a*(.5+.5*w)+b*.5*w**2)*v*np.clip(t/.5,0,1)*np.clip((s-t)/.5,0,1)
def gullcry(v=1.):
    x=np.zeros(int(.9*SR))
    for a,p,d in((0,1.,.26),(.30,1.08,.20),(.54,.96,.22)):t=T(d);f=(1500-520*(t/d)**.7)*p;y=(np.sin(2*np.pi*np.cumsum(f)/SR)+.4*np.sin(4*np.pi*np.cumsum(f)/SR))*np.sin(np.pi*t/d)**.7*(1+.4*np.sin(2*np.pi*46*t));i=int(a*SR);x[i:i+len(y)]+=y
    return x*.085*v
def scratch(s=.5,k=1,v=1.):
    r=rs(k);x=np.zeros(int(s*SR)+4800);a=0.
    while a<s:d=r.uniform(.04,.10);n=int(d*SR);i=int(a*SR);x[i:i+n]+=bp(r.randn(n),2200,7000)*np.hanning(n)*r.uniform(.5,1);a+=d+r.uniform(.01,.05)
    return x*.085*v
def pip(k=0,v=1.):
    """a letter dropping into its square"""
    t=T(.10);f=880*2**(k/12.);return (np.sin(2*np.pi*f*t)*np.exp(-t/.022)+.4*np.sin(4*np.pi*f*t)*np.exp(-t/.012)+bp(rs(k+40).randn(len(t)),1500,6000)*np.exp(-t/.004)*.5)*.15*v*np.minimum(t/.0008,1)
def fire(s=2.,v=1.):
    n=int(s*SR);r=rs(17);x=lp(r.randn(n),500)*.35+bp(r.randn(n),900,3500)*.05
    for i in range(int(s*16)):a=r.randint(0,n-900);m=r.randint(200,900);x[a:a+m]+=bp(r.randn(m),900,7000)*np.exp(-np.arange(m)/(m*.18))*r.uniform(.3,1.2)
    t=np.arange(n)/SR;return x*np.clip(t/.25,0,1)*np.clip((s-t)/.35,0,1)*.20*v
def handbell(v=1.):
    x=np.zeros(int(1.2*SR))
    for a in(0,.16,.32):y=sd.modes(.7,np.array([1180,2370,3560,5010]),[.20,.14,.08,.05],[1,.6,.4,.2]);i=int(a*SR);x[i:i+len(y)]+=y*(1-a)
    return x*.10*v
def clock(v=1.,p=1.):
    x=np.zeros(int(.12*SR));t=T(.06);y=np.sin(2*np.pi*2100*p*t)*np.exp(-t/.006)+np.sin(2*np.pi*900*p*t)*np.exp(-t/.010);x[:len(y)]+=y;return x*.22*v
def pop_(v=1.):
    t=T(.12);f=240+700*np.exp(-t/.018);return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.030)*.30*v
def murmur(s=2.,k=2,v=1.,p=1.):
    """men talking too far away to catch the words"""
    n=int(s*SR);t=np.arange(n)/SR;r=rs(k);x=np.zeros(n)
    for f0 in(112*p,136*p):
        f=f0*(1+.10*np.interp(t,np.arange(0,s+.2,.16),r.randn(len(np.arange(0,s+.2,.16)))));ph=np.cumsum(f)/SR;g=2*(ph%1)-1;am=np.clip(np.interp(t,np.arange(0,s+.2,.11),r.rand(len(np.arange(0,s+.2,.11)))*1.5-.35),0,1);x+=(bp(g,300,650)+.5*bp(g,900,1500))*am
    return lp(x,1500)*np.clip(t/.2,0,1)*np.clip((s-t)/.3,0,1)*.16*v

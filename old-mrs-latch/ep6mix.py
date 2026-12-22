"""Final sound for episode 6. Every time comes from ep6.py, the same clock the picture uses. python3 ep6mix.py"""
import sys;sys.path.insert(0,'voice')
import numpy as np,sound as sd,sfx2 as fx,ep6 as c
from mixlib import build,bed
from ep1mix import bp,flip,rustle,tick,SR
def card(k=0,v=1.,p=1.):
    """stiff card slapping flat on wood"""
    n=int(.22*SR);t=np.arange(n)/SR;r=np.random.RandomState(40+k);x=bp(r.randn(n),700*p,5200*p)*np.exp(-t/.011)*.9+bp(r.randn(n),180,700)*np.exp(-t/.028)*.9+np.sin(2*np.pi*158*p*t)*np.exp(-t/.030)*.35;x*=np.minimum(t/.0008,1);return x*.42*v
def shutter(k=0,v=1.):
    """an old spring shutter: click, a breath of brass, click"""
    n=int(.20*SR);t=np.arange(n)/SR;r=np.random.RandomState(60+k);x=np.zeros(n)
    for a,g in((0,1.),(.052+.004*(k%3),.72)):
        i=int(a*SR);q=t[:n-i];x[i:]+=g*(bp(r.randn(n-i),1800,7600)*np.exp(-q/.0045)*.9+sum(b*np.sin(2*np.pi*f*q)*np.exp(-q/d) for f,d,b in((2310,.012,.30),(3650,.008,.22),(640,.010,.30)))*np.minimum(q/.0005,1))
    return x*.34*v
def pencil(s,k=0):
    """graphite on paper, one stroke"""
    n=int(s*SR);t=np.arange(n)/n;r=np.random.RandomState(80+k);g=np.interp(t,np.linspace(0,1,22),r.rand(22))*.6+.4;return bp(r.randn(n),2200,7200)*g*np.sin(np.pi*t)**.7*.13
def book(k=0,v=1.):
    """a book set down on a shelf"""
    n=int(.34*SR);t=np.arange(n)/SR;r=np.random.RandomState(90+k);p=1+.10*((k*3)%4-1.5);return (np.sin(2*np.pi*104*p*t)*np.exp(-t/.045)*.9+bp(r.randn(n),240,1500)*np.exp(-t/.018)*.8)*np.minimum(t/.001,1)*.44*v
def tock(k,v=1.):
    """a mantel clock"""
    n=int(.16*SR);t=np.arange(n)/SR;p=1.18 if k%2 else 1.;return sum(a*np.sin(2*np.pi*f*p*t)*np.exp(-t/d) for f,d,a in((1240,.014,.5),(2580,.008,.3),(410,.022,.6)))*np.minimum(t/.0006,1)*.24*v
def items():
    I=[(a-.10,sd.swing(.92),.95) for a in c.SW]+[(a+.06,flip(i+1),.70) for i,a in enumerate(c.SW)]
    I+=[(c.SW[0]+.62,tick(.82),.40)]                                                                                    # she stops edge on, the pin rings
    I+=[(c.CUT[1]+.08,rustle(3,.40),.55),(c.CUT[1]+.06,sd.whoosh(.5),.45)]
    for i,k in enumerate(c.KK):I+=[(k-.085,sd.latch(1.),.62),(k+.07,sd.clink(1,1+.03*i),.55)]
    for i,k in enumerate(c.LAND):I+=[(k-.10,shutter(i),.62),(k,card(i,1.,1+.05*(i%3)),.60)]
    I+=[(c.CUT[2]+.08,rustle(5,.40),.50),(c.CUT[2]+.06,sd.whoosh(.5),.40),(c.TURN-.02,flip(7),.60),(c.V[5]+1.62,rustle(8,.30),.30)]
    I+=[(c.LIFT-.02,rustle(9,.42),.50),(c.V[6]+1.32,tick(1.05),.42),(c.V[6]+1.34,rustle(21,.22),.34),(c.LIFT+.44,tick(.62),.30),(c.NEAR-.02,sd.whoosh(.60),.70),(c.NEAR+.46,tick(.55),.26)]
    I+=[(c.V[7]+.02+.156*j,pencil(.13+.02*(j%3),j),.62) for j in range(13)]+[(c.V[7]+2.72,rustle(12,.50),.26)]
    I+=[(c.CUT[3]+.10+.075*i,book(i),.60) for i in range(6)]+[(c.V[8]+1.72,sd.whoosh(2.3),.34),(c.SINK+.10,book(8,.9),.60),(c.SINK+.24,book(9,.8),.55),(c.SINK-.02,sd.whoosh(.5),.45)]
    I+=[(c.OPEN-.02,sd.creak(.34,150,.40),.40),(c.OPEN+.06,rustle(14,.42),.70)]+[(c.OPEN+a,tick(1.+.13*i),.32) for i,a in enumerate((.32,.54,.72))]
    I+=[(c.SW[2]+.14,rustle(15,.36),.75)]
    I+=[(c.CUT[4]+.06,rustle(17,.42),.50),(c.CUT[4]+.05,sd.whoosh(.5),.42),(c.LOOKS,flip(10),.42),(c.BOW,sd.creak(.55,88,.35),.30),(c.GONE-.02,sd.whoosh(.70),.44),(c.GONE+.56,book(7,.8),.34)]           # he turns, he bows, he is gone
    I+=[(c.SW[3]+.62+.5*k,tock(k),.62*(1-.08*k)) for k in range(8)]                                                     # fifty years
    I+=[(k+.33,card(10+i,1.15,.92-.03*i),.85) for i,k in enumerate(c.FALL)]+[(c.ROCK+a,card(20,.5*g,1.1),.45) for a,g in((.30,1),(.59,.6),(.89,.35))]
    I+=[(c.MEET,flip(11),.42),(c.MEET+.14,flip(12),.36),(c.AWAY,flip(9),.55),(c.KEYV-1.12,sd.whoosh(.85),.80),(c.KEYV-.085,sd.latch(1.2),.92),(c.KEYV+.07,sd.clink(1,.94),.70)];return I
def sound():
    g=lambda s,v,a=.4,b=.5:(lambda y,q:y*np.clip(q/a,0,1)*np.clip((s-q)/b,0,1))(fx.wind(s,v)[:int(s*SR)],np.arange(len(fx.wind(s,v)[:int(s*SR)]))/SR)
    return build(c.LN,c.V,items(),bed(c.END,[(g(c.SW[0]+.3,.018,.05,.4),0.),(g(3.4,.012),c.END-3.4)]),c.END)
if __name__=='__main__':
    y,rep=sound();sd.save('out/ep6.wav',y);print('voice above the rest, dB:',rep,'lowest',min(rep),'seconds',round(len(y)/SR,2))

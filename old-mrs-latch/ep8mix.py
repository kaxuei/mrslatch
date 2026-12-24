"""Sound for episode 8, The house. Every sound follows ep8.py's clock. python3 ep8mix.py"""
import sys;sys.path.insert(0,'voice')
import numpy as np,sound as sd,sfx2 as fx,ep8 as c
from mixlib import build
from ep1mix import bp,flip,rustle,SR
from ep7mix import n_,fade
def put(y,x,t,g=1.):
    i=int(t*SR);m=min(len(x),len(y)-i)
    if m>0:y[i:i+m]+=x[:m]*g
    return y
def rap(k=0,v=1.,p=1.):
    """knuckles on a door with a wall behind it: a short dead knock, no room answers"""
    t=np.arange(int(.22*SR))/SR;return (np.sin(2*np.pi*(196*p*t+.5*(1-np.exp(-t/.006))))*np.exp(-t/.022)*.9+np.sin(2*np.pi*415*p*t)*np.exp(-t/.012)*.5+bp(n_(.22,60+k),700,3600)*np.exp(-t/.006)*.7)*.42*v
def wings(s=.5,v=1.,k=1):
    """a pigeon takes off or lands"""
    t=np.arange(int(s*SR))/SR;f=10.5+3*t/s;w=np.clip(np.sin(2*np.pi*np.cumsum(f)/SR),0,1)**2.2;return (bp(n_(s,70+k),500,2600)*.8+bp(n_(s,71+k),2600,6500)*.3)*w*np.minimum(t/.02,1)*np.clip((s-t)/.08,0,1)*.34*v
def coo(v=1.,p=1.):
    """a pigeon, not impressed"""
    y=np.zeros(int(1.0*SR))
    for a,d,f0,f1,g in((.0,.18,400,440,.6),(.24,.50,430,360,1.)):
        t=np.arange(int(d*SR))/SR;f=np.interp(t/d,[0,.3,1],[f0,f1+30,f1])*p*(1+.03*np.sin(2*np.pi*24*t));ph=2*np.pi*np.cumsum(f)/SR;put(y,(np.sin(ph)+.22*np.sin(2*ph))*(.72+.28*np.sin(2*np.pi*24*t))*np.sin(np.pi*np.clip(t/d,0,1))**.7,a,g)
    return y*.17*v
def brush(s=.3,v=1.,k=1):
    t=np.arange(int(s*SR))/s/SR;return bp(n_(s,80+k),900,4200)*np.sin(np.pi*t)**.8*(.7+.3*np.sin(2*np.pi*38*t))*.10*v
def chuff(v=1.,k=1):
    """one breath of a steam engine in a tunnel"""
    t=np.arange(int(.5*SR))/SR;return (bp(n_(.5,90+k),120,900)*np.exp(-t/.10)*1.1+bp(n_(.5,91+k),1200,5200)*np.exp(-t/.06)*.45)*np.minimum(t/.012,1)*.62*v
def slam(v=1.,k=1):
    """a sledgehammer meets a house"""
    return fx.thud(1.1)*v+np.pad(fx.crunch(k,1.),(0,max(0,len(fx.thud(1.))-len(fx.crunch(k,1.)))))[:len(fx.thud(1.))]*.8*v
def fall(s=1.1,v=1.,k=1):
    """bricks coming down"""
    y=np.zeros(int((s+.6)*SR));R=np.random.RandomState(k);t=np.arange(len(y))/SR;y+=sd.lp(n_(s+.6,100+k),240)*np.exp(-t/(.45*s))*1.6
    for i in range(20):put(y,fx.tock(i+k*7,.4+.6*R.rand(),.55+.5*R.rand()),s*R.rand()**.8,.55)
    return y*v
def box(v=1.,k=1):
    """a cardboard box lands on another one"""
    t=np.arange(int(.35*SR))/SR;return (np.sin(2*np.pi*(92*t+.7*(1-np.exp(-t/.02))))*np.exp(-t/.045)+bp(n_(.35,110+k),260,1700)*np.exp(-t/.030)*.9)*.62*v
def tube(s,v=1.):
    """an electric train goes by: rails, joints and a motor that changes its mind"""
    n=int(s*SR);t=np.arange(n)/SR;e=np.sin(np.pi*np.clip(t/s,0,1))**.7;f=np.interp(t/s,[0,.35,.6,1],[180,410,410,240]);ph=2*np.pi*np.cumsum(f)/SR
    y=(sd.lp(n_(s,120),340)*1.5+bp(n_(s,121),500,1800)*.16+(np.sin(ph)+.5*np.sin(2*ph)+.25*np.sin(3*ph))*.035)*e
    for a in np.arange(.15,s-.2,.46):
        for d in(0,.11):put(y,fx.tock(int(a*100),.6,.7),a+d,.35*float(e[int(a*SR)]))
    return y*.55*v
def purse(k=1,v=1.):return sd.clink(.5*v,1.25+.12*(k%4))
def items():
    V,E,SW,CUT=c.V,c.E,c.SW,c.CUT;I=[(a-.10,sd.swing(.92),.95) for a in SW]+[(a+.06,flip(i+1),.46) for i,a in enumerate(SW)]
    I+=[(.30,rap(0,1.,1.),.95),(.62,rap(1,.9,.98),.85),(2.30,rap(2,.8,.94),.70),(1.50,wings(.55,1.,1),.50),(E[0]+.02,coo(.8),.55)]
    I+=[(V[1]+.30+.42*i,fx.tock(50+i,.45,.75+.05*(i%2)),.24) for i in range(4)]+[(V[2]+.05+.09*i,fx.tock(60+i,.30,1.5+.05*i),.30) for i in range(8)]+[(V[2]+1.45,fx.gulp(),.20),(V[3]+.12+.16*i,fx.tock(70+i,.45,1.0+.08*i),.34) if False else (V[3]+.12,fx.tock(70,.5,.9),.34),(V[3]+.42,fx.tock(71,.5,1.05),.34)]
    I+=[(SW[1]+.24+.17*i,brush(.20,1.,i),.70) for i in range(4)]+[(c.RUN-.06,fx.pop_(.7),.40),(c.RUN+.10,sd.whoosh(.9),.26),(V[4]+.88,wings(.55,1.,2),.50),(V[4]+1.40,rap(4,1.,1.35),.80),(V[4]+1.46,fx.scratch(.45,41,.8),.34),(E[4]+.10,coo(.7,.8),.50)]
    I+=[(CUT[1]+.02,sd.whoosh(.45),.36),(V[5]-.05,rustle(22,.30),.50),(V[5]+.86,rap(5,.8,1.25),.62),(V[5]+1.26,rap(6,.9,1.25),.66),(E[5]+.10,rustle(23,.32),.42),(V[6]-.04,fx.pop_(.5),.22),(c.TURN+.02,sd.creak(.55,88,1.),.60),(c.TURN+.50,fx.tock(80,.9,.7),.52),(E[6]+.12,fx.grumble(.35,.7),.24)]
    I+=[(SW[2]+.32,fx.thud(1.),.60),(SW[2]+.36,fx.clatter(5,.35,18),.24)]+[(V[8]-.06+.20*i,fx.tock(82+i,.6,1.25+.05*i),.50) for i in range(5)]+[(E[8]+.10,rap(7,.8,.8),.40)]
    I+=[(SW[3]+.30,sd.whoosh(1.0),.50)]+[(V[9]+1.30+.62*(1-(1-i/9.)**1.6)*1.9,chuff(.35+.65*i/8.,i),.66) for i in range(9)]+[(E[9]+.16,fx.steam(.75,1.),.60),(V[10]+.02,fx.thud(1.),.62),(V[10]+.50,chuff(.9,12),.40),(V[10]+1.0,chuff(.7,13),.34),(E[10]+.06,fx.steam(.5,.8),.40)]
    I+=[(CUT[2]+.05,fx.fire(5.4,1.),.40)]+[x for j in range(3) for x in((CUT[2]+.35+.30+1.55*j,fx.scratch(.32,43+j,1.),.46),(CUT[2]+.35+.62+1.55*j,fx.crunch(50+j,1.),.52),(CUT[2]+.35+.66+1.55*j,fx.clatter(4,.28,19+j),.26)) if x[0]<SW[4]-.1]+[(V[12]+.95,fx.steam(.6,.8),.30)]
    I+=[(SW[4]+.14,chuff(1.,21),.80),(SW[4]+.62,chuff(.9,22),.66),(SW[4]+1.10,chuff(.8,23),.48),(V[13]+1.36,fx.cough(1,1.),.44),(V[13]+1.86,fx.cough(2,1.),.44),(E[13]+.10,fx.cough(3,.8),.34)]
    k1=V[14]+.62;I+=[(CUT[3]+.02,sd.whoosh(.40),.34),(k1-.24,sd.whoosh(.28),.40),(k1,slam(1.,31),.80),(k1+.06,fall(.7,.8,1),.42),(c.HIT-.24,sd.whoosh(.28),.44),(c.HIT,slam(1.1,32),.95),(c.HIT+.06,fall(1.0,1.,2),.70),(c.HIT+.62,fx.clatter(7,.5,24),.36)]
    I+=[(SW[5]+.10,sd.creak(.55,110,1.),.42),(c.UP+.62,fx.thud(1.),.66),(c.UP+.66,fx.clatter(4,.3,25),.26),(V[15]+1.10,fx.pop_(.7),.30),(V[15]+1.35,brush(.16,1.,8),.36),(V[15]+1.68,brush(.16,1.,9),.36),(V[15]+1.76,wings(.35,.9,3),.34),(E[15]+.12,coo(.7,1.05),.48)]
    I+=[(CUT[4]+.05,fx.murmur(1.2,3,.8),.20),(V[16]+2.55,fx.pip(2),.24)]+[(c.FAN+.085*i,flip(30+i),.30) for i in range(9)]+[(E[16]+.10,rustle(24,.24),.34)]
    I+=[(SW[6]+.28+.13*i,purse(i,.8+.2*(i%2)),.40) for i in range(9)]+[(E[17]+.04+.11*i,purse(i+3,.7),.34) for i in range(4)]+[(V[17]+.90,fx.thud(.6),.30)]
    I+=[(SW[7]+.15,fx.murmur(1.6,5,1.,1.1),.24),(SW[7]+.40,rustle(25,.34),.32)]+[(V[19]+a,rap(8+i,1.05,1.05),1.) for i,a in enumerate((.42,.72,1.02))]+[(SW[8]+.05,fx.gears(.62,26.,1.),.40)]+[(V[20]+a,rap(12+i,1.1,.98),1.) for i,a in enumerate((.40,.72))]
    I+=[(c.JOLT+.02,rap(15,1.3,.80),1.10),(c.JOLT+.10,sd.whoosh(.5),.40),(c.JOLT+.30,fx.thud(.7),.40),(c.JOLT+.34,fx.crunch(61,.8),.36)]
    I+=[(CUT[5]-.12,tube(2.6,1.),.80),(SW[9]-.32,tube(.9,1.),.60),(SW[9]+.62,fx.thud(.7),.44)]+[(L_+.0,box(1.-.08*i,i),.90) for i,L_ in enumerate(c.LAND)]+[(c.LAND[2]+.16,box(.4,7),.40),(c.LAND[2]+.03,wings(.40,.9,4),.30),(V[23]+1.22,wings(.35,.8,5),.26),(c.COME-.02,sd.whoosh(.85),.60)]
    I+=[(c.KNOCK,rap(16,1.25,1.),1.15),(c.KNOCK+.34,rap(17,1.15,.97),1.05),(c.KNOCK+1.10,coo(.9,.92),.55)];return I
def beds():
    """a London street, a tunnel, snow. Nothing at all behind the last knock"""
    V,E=c.V,c.E;S=c.SW[8]+.1;return [(fade(fx.murmur(c.CUT[1]+.2,7,.6,.9),.4,.4),.02),(fade(sd.sea(c.CUT[2]-c.SW[3],.018),.4,.3),c.SW[3]),(fade(fx.wind(c.CUT[5]-S,.045),.3,.25),S),(fade(fx.wind(c.END-c.SW[9]-.3,.012),.6,.6),c.SW[9]+.3)]
def sound(want=16.5):
    """her voice always wins: whatever plays under a line is turned down until that line has room"""
    from mixlib import bed
    I=[(a,s,v) for a,s,v in items() if a+len(s)/SR<c.END+1.5];G=np.ones(len(I));B=bed(c.END,beds())
    for k in range(9):
        y,rep=build(c.LN,c.V,[(a,s,v*q) for (a,s,v),q in zip(I,G)],B,c.END);low=[i for i,r in enumerate(rep) if r<want-1]
        if not low:break
        for i in low:
            for j,(a,s,v) in enumerate(I):
                if a<c.E[i]-.06 and a+min(len(s)/SR,.9 if len(s)<3*SR else 9.)>c.V[i]:G[j]*=10**(-min(6,want-rep[i])/20)
    return y,rep
if __name__=='__main__':
    y,rep=sound();sd.save('out/b8.wav',y);print('voice above the rest, dB:',[round(float(r),1) for r in rep],'lowest',float(min(rep)),'seconds',round(len(y)/SR,2),'end',round(c.END,2))

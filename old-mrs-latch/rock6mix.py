"""Sound for the repaired episode 4. Her recordings are the old ones; every other sound follows rock6.py's clock. python3 rock6mix.py"""
import sys;sys.path.insert(0,'voice')
import numpy as np,sound as sd,sfx2 as fx,rock6 as c
from mixlib import build,bed
from ep1mix import bp,flip,rustle,SR
def n_(s,k):return np.random.RandomState(k).randn(int(s*SR))
def splash(s=.7,v=1.,k=61):
    """something heavy moves in the water"""
    t=np.arange(int(s*SR))/SR;return (bp(n_(s,k),380,2600)*np.minimum(t/.03,1)*np.exp(-t/(.22*s/.7))*.8+bp(n_(s,k+1),110,420)*np.minimum(t/.05,1)*np.exp(-t/(.30*s/.7))*.9)*.42*v
def stone(s=1.3,v=1.,k=71):
    """cold rock closing over something: many small cracks, then a low grind"""
    t=np.arange(int(s*SR))/SR;y=bp(n_(s,k),70,360)*np.sin(np.pi*np.clip(t/s,0,1))**.7*.55;R=np.random.RandomState(k)
    for q in np.sort(R.uniform(.02,s*.85,int(17*s))):
        i=int(q*SR);m=min(len(y)-i,int(.05*SR));u=np.arange(m)/SR;y[i:i+m]+=bp(R.randn(m+64),700,5200)[:m]*np.exp(-u/.007)*R.uniform(.35,1.)
    return y*.40*v
def fade(y,a=.4,b=.4):
    t=np.arange(len(y))/SR;return y*np.clip(t/a,0,1)*np.clip((len(y)/SR-t)/b,0,1)
def items():
    V,E,SW,CUT,HV=c.V,c.E,c.SW,c.CUT,c.HV;I=[(a-.10,sd.swing(.92),.95) for a in SW]+[(a+.06,flip(i+1),.50) for i,a in enumerate(SW)]
    I+=[(.62,fx.flap(.8) if hasattr(fx,'flap') else flip(8),.30),(3.98,fx.grumble(.45,.8),.50),(V[2]+.34,fx.grumble(.40,.7),.34),(V[2]+1.05,fx.grumble(.30,1.1),.28),(V[3]-.12,sd.whoosh(.5),.30)]
    I+=[(c.FLASH-.10,sd.whoosh(.45),.55),(c.FLASH+.02,stone(.75),.95),(c.FLASH+.30,fx.grumble(.45,1.2),.55),(c.FLASH+1.66,sd.whoosh(.5),.40)]
    I+=[(CUT[1]+.02,sd.whoosh(.45),.42),(CUT[1]+.20,splash(.6,.6),.45),(SW[1]+.55,sd.creak(.70,70,.5),.50),(V[6]+1.3,sd.creak(.5,84,.5),.30),(V[7]-.24,splash(.6,.8,63),.50),(V[7]+.58,sd.creak(.40,95,.7),.42),(V[7]+1.33,sd.creak(.35,104,.6),.32),(V[8]-.26,splash(.6,.8,65),.50),(E[8]+.06,fx.grumble(.35,.8),.40)]
    I+=[(SW[2]+.50,splash(.8,1.,67),.60),(c.PULL-.02,sd.creak(.80,80,1.),.60),(c.PULL+.03,fx.grumble(.50,1.),.45),(c.PULL+.10,splash(.6,.9,69),.55)]
    I+=[(CUT[2]+.02,sd.whoosh(.40),.35)]
    for i,h in enumerate(HV):I+=[(h-.02,fx.grumble(.40,.9+.1*(i%2)),.42),(h+.05,sd.creak(.60,84+5*i,.9),.52),(h+.08,splash(.65,.9,80+2*i),.58)]
    I+=[(V[11]-.30,sd.whoosh(1.2),.34),(c.LET,splash(.4,.6,92),.45),(SW[3]+.42,sd.creak(.42,118,.7),.42),(c.BACK-.02,splash(.7,.9,94),.62),(c.BACK+.62,rustle(12,.20),.42)]
    I+=[(c.SUN-.12,sd.whoosh(1.3),.70),(c.SUN+.04,stone(1.35,1.,75),1.15),(c.SUN+.45,sd.crack(),.70),(c.SUN+1.02,sd.crack(),.95),(c.SUN+1.12,fx.thud(1.),.75)]
    I+=[(c.SUN+2.15,fx.gullcry(.9),.60),(V[16]+1.45,fx.gullcry(.7),.42),(SW[4]+.55,rustle(14,.16),.30),(V[18]-.80,fx.gullcry(.8),.45)]
    I+=[(c.BOAT-.02,rustle(15,.40),.62),(c.BOAT+.95,splash(.35,.35,96),.40),(c.WAKE-.01,fx.pop_(.8),.50),(c.WAKE+.54,fx.pop_(1.),.42),(E[19]+.02,fx.grumble(.30,.8),.36),(c.COME-.02,sd.whoosh(.85),.75),(E[19]+1.25,fx.gullcry(1.),.60)];return I
def beds():
    """the sea is there all night, louder while they pull, and very quiet before the last line"""
    V,E=c.V,c.E;q=E[18]+.02;B=[(fade(sd.sea(c.CUT[2]-.1,.050),.5,.8),.05),(fade(sd.sea(c.LET-c.CUT[2]+.9,.095),.5,.9),c.CUT[2]-.4),(fade(sd.sea(c.SUN-c.LET+.3,.050),.5,.3),c.LET),(fade(sd.sea(q-c.SUN-.9,.060),.9,.5),c.SUN+.9),(fade(sd.sea(c.END-V[19]+.1,.045),.7,.5),V[19]-.12)];return bed(c.END,B+[(fx.wind(c.CUT[1]-.2,.014),.1)])
def sound(want=16.5):
    """her voice always wins: whatever plays under a line is turned down until that line has room"""
    I=items();G=np.ones(len(I));B=beds()
    for k in range(7):
        y,rep=build(c.LN,c.V,[(a,s,v*q) for (a,s,v),q in zip(I,G)],B,c.END);low=[i for i,r in enumerate(rep) if r<want-1]
        if not low:break
        for i in low:
            for j,(a,s,v) in enumerate(I):
                if a<c.E[i] and a+min(len(s)/SR,.9)>c.V[i]:G[j]*=10**(-min(6,want-rep[i])/20)
    return y,rep
if __name__=='__main__':
    y,rep=sound();sd.save('out/b4.wav',y);print('voice above the rest, dB:',[round(float(r),1) for r in rep],'lowest',float(min(rep)),'seconds',round(len(y)/SR,2),'end',round(c.END,2))

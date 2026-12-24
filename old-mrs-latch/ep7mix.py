"""Sound for episode 7, The colander. Every sound follows ep7.py's clock. python3 ep7mix.py"""
import sys;sys.path.insert(0,'voice')
import numpy as np,sound as sd,sfx2 as fx,ep7 as c
from mixlib import build
from ep1mix import bp,flip,rustle,SR
def n_(s,k):return np.random.RandomState(k).randn(int(s*SR))
def fade(y,a=.4,b=.4):
    t=np.arange(len(y))/SR;return y*np.clip(t/a,0,1)*np.clip((len(y)/SR-t)/b,0,1)
def pan(s=1.3,v=1.,p=1.,k=3):
    """thin enameled metal, tapped or set down: a short clank, then a small ring that wobbles"""
    t=np.arange(int(s*SR))/SR;R=np.random.RandomState(k);y=np.zeros(len(t))
    for f,d,a in((417,.20,.9),(689,.26,1.),(1033,.30,.8),(1571,.22,.6),(2240,.15,.45),(3130,.09,.3),(4410,.05,.2)):
        for q in(1.,1.006):y+=a*.5*np.sin(2*np.pi*f*p*q*t+R.rand()*6.28)*np.exp(-t/d)
    y[:600]+=bp(R.randn(600),900,7000)*np.exp(-np.arange(600)/110.)*.9;return y*.15*v
def crow(p=1.,s=.95,v=1.,quick=False,k=5):
    """a rooster: a rough voice that jumps up and falls off slowly. quick: only the last long note, for the gap between two of her lines"""
    N=[(.0,.62,.42,.66,.50,1.)] if quick else [(.0,.13,.52,.72,.66,.6),(.16,.10,.74,.80,.74,.7),(.29,.12,.70,.92,.84,.8),(.44,s-.44,.80,1.,.52,1.)]
    y=np.zeros(int((s+.05)*SR));R=np.random.RandomState(k)
    for a,d,f0,f1,f2,g in N:
        n=int(d*SR);t=np.arange(n)/SR;q=t/d;f=np.interp(q,[0,.22,.45,1],[f0,f1,f1*.97,f2])*840*p*(1+.010*np.sin(2*np.pi*27*t));f=f*(1+.006*sd.lp(R.randn(n),60)/.03);ph=np.cumsum(f)/SR
        x=sum(np.sin(2*np.pi*ph*h)*w for h,w in((1,1.),(2,.85),(3,.62),(4,.36),(5,.22),(6,.12)));x=x*.75+bp(x,1500,3400)*.7+bp(R.randn(n),1300,4200)*.30;e=np.minimum(t/.016,1)*np.clip((d-t)/(.45*d),0,1)**.7;i=int(a*SR);y[i:i+n]+=x*e*g
    return y*.105*v
def chew(n=6,s=1.0,v=1.,k=11):
    R=np.random.RandomState(k);y=np.zeros(int((s+.5)*SR))
    for i in range(n):
        x=fx.crunch(k+i,.5+.5*R.rand());a=int((s*i/n+.03*R.rand())*SR);m=min(len(x),len(y)-a);y[a:a+m]+=x[:m]
    return y*v
def hiss(s=.5,v=1.,k=21):
    """a drop of wax reaches the flame"""
    t=np.arange(int(s*SR))/SR;return bp(n_(s,k),2600,8200)*np.exp(-t/.09)*np.minimum(t/.004,1)*.20*v
def items():
    V,E,SW,CUT=c.V,c.E,c.SW,c.CUT;I=[(a-.10,sd.swing(.92),.95) for a in SW]+[(a+.06,flip(i+1),.46) for i,a in enumerate(SW)]
    I+=[(.02,pan(1.2,1.,1.,3),.70),*[(c.WALK+.18+.36*i,fx.tock(40+i,.5,.9+.1*(i%2)),.22) for i in range(5)],(SW[0]+.34,pan(.9,.8,1.12,4),.34),(V[1]+1.28,fx.grumble(.45,1.),.50),(V[1]+1.99,fx.pop_(1.),.50),(V[1]+2.02,fx.grumble(.30,.9),.30),(V[1]+2.40,fx.pop_(.9),.46),(V[1]+2.45,pan(.6,.5,1.3,6),.22),(E[1]+.02,fx.grumble(.30,1.),.34)]
    I+=[(CUT[1]+.02,sd.whoosh(.45),.40),(CUT[1]+.12,fx.scratch(.6,31,1.),.46),(V[2]+1.36,sd.whoosh(.5),.46),(V[2]+1.64,fx.thud(.8),.55),(V[3]+.06,sd.creak(.42,96,.9),.52),(V[3]+.62,fx.grumble(.35,1.),.38),(E[3]+.10,fx.grumble(.40,1.1),.40)]
    I+=[(c.FALL-.02,fx.crunch(41,1.),.75),(c.FALL+.02,sd.crack(),.80),(c.FALL+.30,fx.clatter(9,.45,8),.55),(c.FALL+.70,fx.tock(9,.8,.8),.40),(c.EAT-.04,sd.whoosh(.35),.45),(c.EAT+.02,pan(.7,.7,1.5,9),.40),(c.EAT+.10,chew(6,1.0,1.),.55),(c.EAT+.25,fx.grumble(.55,1.2),.45),(E[4]+.05,fx.grumble(.40,1.3),.42)]
    I+=[(SW[2]+.30,fx.thud(1.),.60),(SW[2]+.52,fx.scratch(.5,33,1.),.50),(V[5]+.42,fx.scratch(.35,35,1.),.40),(V[5]+.78,fx.grumble(.35,1.),.40),(E[5]+.06,fx.knock(1.) if False else fx.thud(.7),.45)]
    I+=[(CUT[2]+.02,sd.whoosh(.40),.36),(CUT[2]+.48,pan(.5,.4,1.35,12),.24),(E[6]+.10,fx.grumble(.35,.8),.34),(SW[3]+.36,fx.scratch(.30,37,.9),.34)]
    I+=[(V[8]-.02,fx.pip(1),.40),(V[8]+.01,pan(.4,.5,1.60,13),.34),(V[9]-.02,fx.pip(2),.40),(V[9]+.01,pan(.4,.5,1.80,14),.34),(E[10]+.02,fx.clatter(5,.35,15),.26),(V[11]+.02,fx.gulp(),.44),(E[11]+.04,fx.grumble(.40,1.1),.40)]
    I+=[(c.FLIP-.04,sd.whoosh(.55),.55),(c.FLIP+.50,pan(1.3,1.2,.92,16),.95),(c.FLIP+.52,fx.thud(.8),.45),(V[13]+.02,pan(.4,.5,1.60,17),.34),(V[14]+.02,pan(.4,.5,1.80,18),.34)]
    I+=[(CUT[3]+.02,sd.whoosh(.45),.36),(V[15]+.80,hiss(.5,1.,21),.50),(E[15]+.06,pan(.6,.6,1.2,19),.30),(SW[5]+.17,hiss(.5,1.,22),.50),(SW[5]+.55,pan(.8,.9,1.05,20),.42),(V[16]+.02,pan(.4,.5,1.60,23),.30),(V[17]-.25,hiss(.4,1.,24),.40),(V[17]+.02,pan(.4,.5,1.80,25),.30)]
    I+=[(CUT[4]+.02,sd.whoosh(.40),.34),(CUT[4]+.30,rustle(12,.18),.34),(V[18]-.02,fx.tock(12,.7,1.3),.22),(E[19]-.05,crow(1.28,.66,.80,True,5),.72),(E[20]-.05,crow(1.02,.66,1.,True,6),.78),(E[21]+.02,rustle(14,.26),.46),(SW[6]+.30,fx.tock(13,.8,.9),.34)]
    I+=[(c.HUSH+.02,crow(.80,1.0,1.25,False,7),1.15),(c.HUSH+.05,rustle(15,.40),.40),(c.SUN-.05,sd.whoosh(1.4),.42),(E[22]+.02,fx.grumble(.45,1.3),.50),(E[22]+.10,sd.whoosh(.45),.36),(E[22]+.38,fx.pop_(.8),.40)]
    I+=[(CUT[5]+.02,sd.whoosh(.40),.32),(CUT[5]+.12,pan(1.2,1.,1.,26),.50),(c.COME-.02,sd.whoosh(.85),.60)]+[(g[k]+.01,pan(.4,.4,(1.60,1.80)[k],27+k),.20) for g in c.GHOST for k in(0,1)]+[(c.CLAW+.12,fx.scratch(.14,41,1.),.40),(c.CLAW+.15,pan(.8,.8,1.15,31),.50),(c.CLAW+.37,pan(.8,.8,1.25,32),.44),(c.EYE-.01,fx.pop_(.9),.50),(c.EYE+1.30,fx.grumble(.40,.9),.40)];return I
def beds():
    """winter wind outside the door all night, stopped by the sunrise. Then almost nothing"""
    V,E=c.V,c.E;return [(fade(fx.wind(c.SUN+.4,.030),.5,.5),.02),(fade(sd.sea(c.END-c.CUT[5],.016),1.,.5),c.CUT[5])]
def sound(want=16.5):
    """her voice always wins: whatever plays under a line is turned down until that line has room"""
    from mixlib import bed
    I=items();G=np.ones(len(I));B=bed(c.END,beds())
    for k in range(7):
        y,rep=build(c.LN,c.VV,[(a,s,v*q) for (a,s,v),q in zip(I,G)],B,c.END);low=[i for i,r in enumerate(rep) if r<want-1]
        if not low:break
        for i in low:
            for j,(a,s,v) in enumerate(I):
                if a<c.EE[i]-.06 and a+min(len(s)/SR,.9)>c.VV[i]:G[j]*=10**(-min(6,want-rep[i])/20)
    return y,rep
if __name__=='__main__':
    y,rep=sound();sd.save('out/b7.wav',y);print('voice above the rest, dB:',[round(float(r),1) for r in rep],'lowest',float(min(rep)),'seconds',round(len(y)/SR,2),'end',round(c.END,2))

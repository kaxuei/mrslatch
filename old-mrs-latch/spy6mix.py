"""Sound for the repaired episode 5. Her recordings are the old ones; every other sound follows spy6.py's clock. python3 spy6mix.py"""
import sys;sys.path.insert(0,'voice')
import numpy as np,sound as sd,sfx2 as fx,spy6 as c
from mixlib import build,bed
from ep1mix import bp,flip,rustle,foot,SR
def n_(s,k):return np.random.RandomState(k).randn(int(s*SR))
def fade(y,a=.4,b=.4):
    t=np.arange(len(y))/SR;return y*np.clip(t/a,0,1)*np.clip((len(y)/SR-t)/b,0,1)
def match(k=2):
    """a match dragged along its box, and the little roar when it catches"""
    t=np.arange(int(.55*SR))/SR;return bp(n_(.55,k),1500,6500)*(np.exp(-t/.05)*.5+np.minimum(np.maximum(t-.12,0)/.04,1)*np.exp(-np.maximum(t-.12,0)/.14)*.7)*.5
def chalk(s,k):
    """a pencil on paper: three short strokes"""
    t=np.arange(int(s*SR))/SR;return bp(n_(s,k),1800,6200)*np.abs(np.sin(np.pi*3*t/s))**1.5*.22
def roll(s=.5,k=7):
    """a wooden pen rolls over planks and stops"""
    t=np.arange(int(s*SR))/SR;f=16*(1-t/s*.7);return bp(n_(s,k),300,1900)*(np.sin(2*np.pi*np.cumsum(f)/SR)>.4)*(1-t/s)*.30
def items():
    V,E,SW,CUT=c.V,c.E,c.SW,c.CUT;I=[(a-.10,sd.swing(.92),.95) for a in SW]+[(a+.06,flip(i+1),.50) for i,a in enumerate(SW)]
    I+=[(.30,rustle(3,.28),.36),(1.70,rustle(4,.22),.30),(SW[0]+.34,rustle(5,.24),.50),(V[1]+1.02,rustle(6,.20),.34)]
    for i,(w,_) in enumerate(c.ROWS):I+=[(c.SAY[i]+.045*j,fx.pip(i*2+j),.50) for j in range(len(w))]+[(c.SAY[i]-.03,fx.tock(80+i,.6,.6),.46)]
    I+=[(SW[1]+.16,fx.thud(.7),.75),(SW[1]+.5,sd.creak(.7,62,.6),.40),(V[7]+1.6,sd.creak(.5,74,.5),.28)]
    a=CUT[1]-.02;k=0
    while a<V[8]+.95:I.append((a,foot(1.,k),.40));a+=.36;k+=1
    I+=[(V[8]+1.08,sd.whoosh(.3),.28),(V[8]+3.0,sd.whoosh(.35),.40),(SW[2]+.10,fx.handbell(1.),.62),(SW[2]+.42,sd.whoosh(.4),.34),(V[10]+.10,sd.whoosh(.4),.36),(E[9]+.18,fx.grumble(.40,.9),.42),(E[10]+.18,fx.grumble(.45,.9),.48),(V[11]-.02,sd.whoosh(.3),.42)]
    I+=[(c.GO+.12+.17*i,foot(1.,i+20),.46*(1-.17*i)) for i in range(4)]+[(c.GO+.40,fx.tock(60,.7,.8),.55),(c.GO+.42,roll(.45,8),.60),(c.GO+.57,fx.tock(66,.7,.7),.50),(c.GO+.60,roll(.35,9),.50)]
    I+=[(CUT[2]+.02+.10*i,fx.pop_(.6),.45) for i in range(4)]+[(q-.16,chalk(.26,30+i),.85) for i,q in enumerate(c.FILL)]+[(q+.02,fx.pip(2+i,.7),.30) for i,q in enumerate(c.FILL)]
    I+=[(c.PEEK,fx.pop_(.8),.40),(c.PEEK+.10,rustle(22,.14),.30),(SW[4]+.12,fx.pop_(1.),.60),(SW[4]+.20,fx.tock(92,.6,.8),.42),(V[13]+.95,sd.whoosh(.3),.30),(E[13]+.10,rustle(9,.18),.30)]
    I+=[(q,fx.pip(3+i,.7),.34) for i,(_,q) in enumerate(c.SLIP)]+[(q+1.18,fx.tock(88+i,.5,.7),.26) for i,(_,q) in enumerate(c.SLIP)]+[(V[14]+2.15+.42*i,chalk(.34,50+i),.62) for i in range(5)]
    I+=[(CUT[3]+.10,rustle(41,.26),.55),(V[15]+1.58,flip(14),.44),(V[15]+2.18,flip(15),.44),(E[15]-1.9,fx.grumble(.45,1.1),.34),(SW[6]+.36,sd.whoosh(.3),.44),(c.BURN-.14,match(),.75),(c.BURN+.02,fade(fx.fire(2.5),.15,.7),.62)]
    I+=[(V[16]+.32,fx.thud(.55),.55),(V[16]+1.60,sd.whoosh(.25),.30)]
    for k in c.K2:I+=[(k-.085,sd.latch(1.),.62),(k+.07,sd.clink(1,1.),.50)]
    a=CUT[4]+.10;k=0;st=.50
    while a<SW[8]-.15:I.append((a,fx.clock(1.,1. if k%2 else 1.12),.46));near=min(abs(a-q) for q in c.FLIP);a+=.125 if near<.42 else st;k+=1
    a=SW[8]+.75
    while a<c.END-.3:I.append((a,fx.clock(1.,1. if k%2 else 1.12),.26));a+=.50;k+=1
    I+=[(q-.02,flip(20+i),.62) for i,q in enumerate(c.FLIP)]+[(c.FLIP[1]+.02,sd.clink(2,.9),.34),(c.FLIP[1]+.06,sd.whoosh(.35),.32)]
    I+=[(c.TELL-.03,fx.pop_(.9),.45)]+[(c.TELL+.09*j,fx.pip(2+(j*5)%12,.8),.36) for j in range(17)]+[(c.COME,sd.whoosh(.85),.80),(c.KEYV-.085,sd.latch(1.2),.90),(c.KEYV+.07,sd.clink(1,.94),.70)];return I
def beds():
    """surf while the boats wait, voices in the camp, and nothing but the clock before the last line"""
    V,E,SW,CUT=c.V,c.E,c.SW,c.CUT;return bed(c.END,[(fx.wind(SW[0],.016),0.),(fade(sd.sea(CUT[1]-SW[1],.070),.35,.4),SW[1]+.02),(fade(fx.murmur(CUT[3]-SW[5]-.05,3,1.,.92)*.55,.3,.3),SW[5]+.05)])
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
    y,rep=sound();sd.save('out/b5.wav',y);print('voice above the rest, dB:',[round(float(r),1) for r in rep],'lowest',float(min(rep)),'seconds',round(len(y)/SR,2),'end',round(c.END,2))

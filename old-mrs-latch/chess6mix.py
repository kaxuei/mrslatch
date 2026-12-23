"""Sound for the repaired episode 3. Her recordings are the old ones; every other sound follows chess6.py's clock. python3 chess6mix.py"""
import sys;sys.path.insert(0,'voice')
import numpy as np,sound as sd,sfx2 as fx,chess6 as c
from mixlib import build,bed
from ep1mix import bp,flip,rustle,SR
def n_(s,k):return np.random.RandomState(k).randn(int(s*SR))
def match(v=1.):
    """a match: the scrape, the flare, then it settles"""
    t=np.arange(int(.75*SR))/SR;return (bp(n_(.75,41),2200,8000)*np.exp(-((t-.05)/.045)**2)*.9+bp(n_(.75,42),500,3600)*np.clip((t-.07)/.03,0,1)*np.exp(-np.clip(t-.10,0,9)/.16)*.8+bp(n_(.75,43),160,700)*np.clip((t-.12)/.1,0,1)*np.exp(-np.clip(t-.2,0,9)/.18)*.35)*.30*v
def slide(s=.34,v=1.):
    """felt under a chess piece on polished wood"""
    t=np.arange(int(s*SR))/SR;return bp(n_(s,44),420,2300)*np.sin(np.pi*t/s)**.8*(1+.35*np.sin(2*np.pi*31*t))*.13*v
def box(v=1.,p=1.):
    """a heavy cabinet comes down on a wooden floor"""
    t=np.arange(int(.42*SR))/SR;return (sum(a*np.sin(2*np.pi*f*p*t)*np.exp(-t/d) for f,d,a in((92,.11,1.),(168,.07,.6),(301,.040,.3)))+bp(n_(.42,45),200,1500)*np.exp(-t/.020)*.8)*np.minimum(t/.001,1)*.38*v
def key(k,big=.45):return [(k-.03,sd.latch(),big*.55),(k+.01,sd.clink(1,1+.02*(int(k*10)%5)),big),(k+.13,sd.clink(1,1.12),big*.35)]
def items():
    V,E,SW,CUT=c.V,c.E,c.SW,c.CUT;I=[(a-.10,sd.swing(.92),.95) for a in SW]+[(a+.06,flip(i+1),.55) for i,a in enumerate(SW)]
    M=c.S1.MOVE;D=SW[0]+.62
    for i,m in enumerate(M):
        I.append((m-.02,fx.gears(.28,16,.5),.34 if m<SW[0] else .55));I+=[(m+.24,fx.tock(4+i,.8,.9),.60)] if i%2 else []
    I+=[(D-.02,sd.creak(.50,104,.8),.60),(D+.02,fx.gears(.55,13,.6),.60),(V[2]+1.58,match(),.80)]
    I+=[(CUT[1]+.02,sd.whoosh(.42),.42)]
    for i,k in enumerate(c.CH):I+=[(k+.0,slide(),.95),(k+.33,fx.tock(30+i,.6,1.1),.55)]
    for i,k in enumerate(c.BK):I+=[(k-.10,fx.gears(.38,18,.5),.50),(k+.0,slide(.25),.8),(k+.24,fx.tock(40+i,1.,.8),.78)]
    I+=[(V[4]+1.2,fx.gears(1.25,12,.6,True),.42),(c.SWEEP-.02,sd.whoosh(.35),1.1),(c.SWEEP+.06,fx.clatter(34,1.2),1.0),(c.SWEEP+.12,fx.thud(.6),.6)]
    I+=[(CUT[2]+.02,sd.whoosh(.45),.42)];[I.extend(key(k,.55 if i<2 else .42)) for i,k in enumerate(c.KEYS[:8])];I+=[(p-.10,rustle(50+i,.16),.40) for i,p in enumerate(c.POPS)]
    I+=[(CUT[3]+.02,sd.whoosh(.42),.42)]+[(k-.03,fx.cough(1+i%2),1.0 if i%2==0 else .55) for i,k in enumerate(c.COUGH)]+[(k+.16,box(.9 if i%2==0 else .6,1.+.05*i),.80) for i,k in enumerate(c.COUGH)]
    I+=[(c.GEAR-.05,fx.gears(CUT[4]-c.GEAR+.02,11,1.,True),1.),(c.GEAR+1.05,fx.cough(3),.24),(c.GEAR+2.2,fx.cough(3),.20)]
    I+=[(CUT[4]+.02,sd.whoosh(.45),.45),(V[11]+.82,sd.creak(.35,120,.6),.40),(V[11]+2.12,box(.35,1.6),.50),(V[11]+2.34,sd.creak(.42,95,1.),.48),(V[11]+2.70,box(.4,1.5),.55),(E[11]+.06,fx.grumble(.40,1.1),.42),(V[12]-.30,rustle(9,.25),.60)]
    I+=key(c.KEYS[8],.60)+key(c.KEYS[9],.52)
    F=c.S6.FALL;I+=[(CUT[5]+.02,rustle(33,.40),1.),(CUT[5]+.24,rustle(34,.25),.65),(SW[6]+.22,fx.murmur(CUT[6]-SW[6]-.28,5,1.,1.2),.62),(F+.05,rustle(35,.38),.55),(F+.45,fx.thud(.35),.55),(F+.45,rustle(36,.16),.95)]
    I+=[(V[15]+h,sd.whoosh(.40),.26) for h in(.95,1.55,2.35,2.9)]+[(c.COME-.02,sd.whoosh(.85),.75)]+key(c.KEYS[10],.95);return I
def sound(want=16.5):
    """her voice always wins: whatever plays under a line is turned down until that line has room"""
    I=items();G=np.ones(len(I));w=1.05
    for k in range(7):
        y,rep=build(c.LN,c.V,[(a,s,v*q) for (a,s,v),q in zip(I,G)],bed(c.END,[(fx.clap(c.SW[7]-c.CUT[6]+.20,30,w),c.CUT[6]-.04)]),c.END)
        low=[i for i,r in enumerate(rep) if r<want-1]
        if not low:break
        for i in low:
            for j,(a,s,v) in enumerate(I):
                if a<c.E[i] and a+min(len(s)/SR,.9)>c.V[i]:G[j]*=10**(-min(6,want-rep[i])/20)
            if i==15:w*=10**(-min(6,want-rep[i])/20)
    return y,rep
if __name__=='__main__':
    y,rep=sound();sd.save('out/b3.wav',y);print('voice above the rest, dB:',[float(r) for r in rep],'lowest',float(min(rep)),'seconds',round(len(y)/SR,2),'end',round(c.END,2))

"""Sound for the repaired episode 2. Her recordings are the old ones; every other sound follows butter6.py's clock. python3 butter6mix.py"""
import sys;sys.path.insert(0,'voice')
import numpy as np,sound as sd,sfx2 as fx,butter6 as c
from mixlib import build,bed
from ep1mix import bp,flip,rustle,SR
def n_(s,k):return np.random.RandomState(k).randn(int(s*SR))
def spill(s=1.0,v=1.):
    """milk out of a pail: a slap, then it runs"""
    t=np.arange(int(s*SR))/SR;x=bp(n_(s,31),350,2600)*np.exp(-t/.07)*1.1+bp(n_(s,32),700,4200)*np.exp(-t/.34)*(.55+.45*np.sin(2*np.pi*(7*t-2.2*t*t))**2)*.55
    for k in range(9):
        a=.06+.085*k+.02*(k%3);i=int(a*SR);q=t[:len(t)-i];f=420+90*((k*5)%7);x[i:]+=np.sin(2*np.pi*(f*q+f*1.8*q*q))*np.exp(-q/.030)*.16
    return x*np.minimum(t/.002,1)*np.clip((s-t)/.2,0,1)*.30*v
def plop(v=1.):
    """a lump of butter into warm porridge"""
    t=np.arange(int(.34*SR))/SR;return (np.sin(2*np.pi*(210*t-190*t*t))*np.exp(-t/.075)*.9+bp(n_(.34,33),200,1500)*np.exp(-t/.03)*.8)*np.minimum(t/.002,1)*.40*v
def sniff(v=1.):t=np.arange(int(.20*SR))/SR;return bp(n_(.20,34),1500,6200)*np.sin(np.pi*t/.20)**1.5*.11*v
def pail(v=1.,p=1.):
    """an empty wooden pail on a table"""
    t=np.arange(int(.40*SR))/SR;return (sum(a*np.sin(2*np.pi*f*p*t)*np.exp(-t/d) for f,d,a in((172,.075,.8),(296,.050,.55),(530,.030,.35),(910,.016,.25)))+bp(n_(.40,35),300,2400)*np.exp(-t/.014)*.9)*np.minimum(t/.0008,1)*.34*v
def flump(v=1.):
    """a heavy cow sits down for good, on straw"""
    t=np.arange(int(.6*SR))/SR;return (np.sin(2*np.pi*(72*t-26*t*t))*np.exp(-t/.13)*1.+bp(n_(.6,36),160,900)*np.exp(-t/.10)*.45+bp(n_(.6,37),2200,6500)*np.exp(-t/.16)*.10)*np.minimum(t/.004,1)*.55*v
def walk(a,b,every,k0,v,p=1.):
    o=[];k=0
    while a<b:o.append((a,fx.crunch(k0+k,p),v));a+=every;k+=1
    return o
def items():
    V,E,SW,CUT=c.V,c.E,c.SW,c.CUT;I=[(a-.10,sd.swing(.92),.95) for a in SW]+[(a+.06,flip(i+1),.70) for i,a in enumerate(SW)]
    I+=[(1.96,fx.moo(.75,1.05),.55),(V[1]-.05,fx.grumble(.35),.28),(V[3]-.08,pail(.6,.8),.50),(V[3]+.10,rustle(3,.3),.35)]
    I+=[(a,flip(20+i),.42) for i,a in enumerate((V[3]+.30,V[3]+.98,V[4]-.02))]+[(V[4]+.02,fx.pop_(.7),.45),(V[4]+.30,rustle(5,.16),.60),(V[4]+.42,rustle(6,.12),.45),(V[4]+.60,rustle(8,.30),.50),(V[4]+.90,fx.crunch(9,.8),.42)]
    I+=[(V[6]+1.12+.45*k,sniff(1.),.55) for k in range(3)]
    I+=[(CUT[1]+.02,sd.whoosh(.45),.42),(c.DROP-.34,sd.whoosh(.34),.38),(c.DROP,plop(),.95),(c.DROP+.18,plop(.3),.60),(c.DROP+.30,fx.jingle(.7),.42)]
    I+=[(V[9]+1.10,sd.creak(.95,64,.4),.32),(c.RAGE-.01,fx.thud(.6),.80),(c.RAGE+.05,fx.steam(CUT[2]-c.RAGE-.06),.95),(c.RAGE+.18,fx.grumble(.8,1.2),.85)]
    I+=walk(CUT[2]+.05,CUT[2]+1.38,.357,20,.62,1.1)+[(V[10]+1.52,fx.moo(.55,1.08),.34),(V[10]+2.0,fx.clonk(.22),.30),(c.KILL-.52,sd.creak(.4,78,.4),.40)]
    a=SW[2]+.10;I+=[(a+.02,fx.moo(.34,1.42),.55),(a+.36,pail(1.2),1.),(a+.36,spill(1.15),1.),(a+.42,flump(),1.05),(a+.56,pail(.45,1.08),.7),(a+.62,fx.clonk(.8),.60),(a+.86,fx.clonk(.35,1.03),.45),(a+1.10,fx.clonk(.18,1.05),.35)]
    I+=walk(CUT[3]+.05,CUT[3]+.75,.357,50,.45)+[(V[12]+.52,fx.grumble(.75,.9),.60),(V[12]+.50,fx.spoon(),.45)]
    for k in range(7):q=V[13]+.10+.52*k;I+=[(q+.12,fx.slurp(k),.60),(q+.34,fx.gulp(),.42)]
    I+=[(V[14]-.45,sd.creak(.55,92,.4),.40),(c.DIG+.22,fx.pop_(1.),.55),(E[15]+.22,fx.gulp(),.50),(E[15]+.42,sd.creak(1.0,54,.4),.34)]
    I+=walk(CUT[4]+.12,SW[4]-.40,.357,60,.60)+walk(SW[4]+.30,CUT[5]-.05,.374,80,.55)+[(SW[4]+.52,pail(1.1,1.05),.95),(SW[4]+.72,pail(.4,1.12),.60)]+[(SW[4]+.62+.75*k,fx.clonk(.24,1.02+.02*(k%2)),.32) for k in range(3)]+[(E[17]+.28,fx.moo(.55,1.14),.40)]
    I+=[(CUT[5]+.02,sd.creak(.55,80,.5),.45)]+walk(CUT[5]+.10,CUT[5]+1.15,.357,110,.42)+[(V[19]-.55,flip(31),.42),(c.HM,fx.moo(.65,1.10),.75),(c.HM+.05,fx.pop_(.7),.45),(c.HM+.72,bp(n_(.50,38),2600,8500)*np.hanning(int(.50*SR))*.15,.80)]
    I+=[(CUT[6]+.02,sd.whoosh(.45),.42),(V[20]+.02,fx.pop_(.6),.35),(c.ON-.34,sd.whoosh(.34),.36),(c.ON,plop(1.1),.95),(c.ON+.18,plop(.3),.60),(c.COME-.02,sd.whoosh(.85),.75),(V[22]-.12,fx.jingle(2.2),.95)];return I
def sound(want=16.5):
    """her voice always wins: whatever plays under a line is turned down until that line has room"""
    C=c.CUT;g=lambda s,v,a=.4,b=.5:(lambda y,q:y*np.clip(q/a,0,1)*np.clip((s-q)/b,0,1))(fx.wind(s,v)[:int(s*SR)],np.arange(len(fx.wind(s,v)[:int(s*SR)]))/SR)
    I=items();G=np.ones(len(I));w=.040
    for k in range(7):
        y,rep=build(c.LN,c.V,[(a,s,v*q) for (a,s,v),q in zip(I,G)],bed(c.END,[(g(C[5]-C[4]+.3,w,.15,.3),C[4]),(g(C[4]-.3,.012),0.),(g(c.END-C[5],.012),C[5])]),c.END)
        low=[i for i,r in enumerate(rep) if r<want-1]
        if not low:break
        for i in low:
            for j,(a,s,v) in enumerate(I):
                if a<c.E[i] and a+min(len(s)/SR,.9)>c.V[i]:G[j]*=10**(-min(6,want-rep[i])/20)
            if c.CUT[4]<c.V[i]<c.CUT[5] and k>2:w*=.8
    return y,rep
if __name__=='__main__':
    y,rep=sound();sd.save('out/b2.wav',y);print('voice above the rest, dB:',[float(r) for r in rep],'lowest',float(min(rep)),'seconds',round(len(y)/SR,2),'end',round(c.END,2))

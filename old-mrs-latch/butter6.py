"""Episode 2 again: The butter, with the finish of episode 6. Her voice and her words are the ones already posted; only the picture is new.
python3 butter6.py stills 540 1.5,4.6     quick pictures
python3 butter6.py scene 1080 1           one whole scene"""
from reel6 import *
from mixlib import layout
from gnome6 import nisse,cow,lock,EYE
from dress6 import On
from cast import cr,limb,ell
# ---------------------------------------------------------------- the clock: the same recordings and pauses as ep2.py
LN=[('This bowl of porridge killed a cow.','v2a',4.78,7.27,.15),('Well.','v2a',8.35,8.54,1.12),('He did.','v2a',9.11,9.92,.36),
('He guards the farm.','v2a',13.04,14.19,.80),('All year.','v2a',14.70,15.63,.42),('For free.','v2a',15.94,16.47,.42),('He only asks for one thing.','v2a',17.34,19.53,.95),
('Porridge on Christmas Eve,','v2a',20.55,22.28,.62),('with butter on top.','v2a',22.87,24.09,.34),
('This year, there was no butter.','v2b',4.75,6.91,1.75),('So he marched out to the barn, and he killed their best cow.','v2b',8.88,13.07,2.75),
('Then he went back.','v2b',14.06,14.80,2.05),('He was still hungry.','v2b',15.73,16.79,.50),('He ate, and he ate, all the way down.','v2b',18.14,21.45,.90),
('And at the bottom of the bowl,','v2b',22.53,23.86,.85),('there was the butter.','v2b',24.94,25.88,.95),
("He walked through the snow to the neighbor's farm,",'vx',4.80,7.93,3.10),('and he took their best cow.','vx',8.49,10.32,.40),
('He put her in the empty stall.','vx',12.04,14.30,1.35),('He never said a word.','vx',15.91,17.63,1.00),
('So, rule one.','v2c',21.96,23.22,1.85),('Butter goes on top.','v2c',23.90,25.99,.45),('Merry Christmas.','v2c',29.45,30.57,1.65)]
V,E=layout(LN);END=round((E[22]+1.6)*24)/24
SW=[E[0]+.30,V[9]-.52]                                                          # when each swing starts: who killed the cow, the butter is gone
RAGE=E[9]+.72;DROP=V[8]+.42                                                     # he sees it, the butter lands
CUT=[0,V[7]-.22,V[10]-.42]
LIGHT=dict(key=2.60,fill=.33,tint=(.72,.68,.92),ref=1.35)
snap=(-1.2,1.2)
def lx(t):
    if t<CUT[1]:return lamp(t,SW[0],-1.2,1.2)
    return lamp(t,SW[1],1.2,-1.2)
def P3(a,b,c=None,x=.0,z=.308,up=0.):
    l=[a,b]+([c] if c else []);y=(1.74,1.395,1.05) if c else (1.57+up,1.215+up);return [(s,x,q,z) for s,q in zip(l,y)]
def P1(a,x=.0,z=.33,y=1.38):return [(a,x,y,z)]
A,Q=-.26,.34                                                                     # the words sit in the bowl's shadow, on the side away from the lamp
PG=[(P3('This bowl','of porridge','killed a cow.',x=Q),-1,SW[0]+.06),(P1('Well.',x=A),V[1]-.06,V[2]-.12),(P1('He did.',x=A),V[2]-.06,E[2]+.40),(P3('He guards','the farm.',x=A),V[3]-.06,E[3]+.26),(P1('All year.',x=A),V[4]-.06,E[4]+.20),(P1('For free.',x=A),V[5]-.06,E[5]+.50),(P3('He only asks','for one thing.',x=A),V[6]-.06,99),
 (P3('Porridge on','Christmas Eve,',x=A),V[7]-.06,E[7]+.16),(P3('with butter','on top.',x=A),V[8]-.06,SW[1]+.06),(P3('This year,','there was','no butter.',x=Q),V[9]-.06,RAGE+.9)]
def page(t):
    o=np.zeros((H,W),np.uint8)
    for l,a,b in PG:
        c=(CUT+[END])[np.searchsorted(CUT,max(a,0),'right')]
        if a-1e-6<=t<min(b,c):o=np.maximum(o,say(l,t,a,b))
    return o
# ---------------------------------------------------------------- acting
def step(t,t0,n):return float(np.clip((on2(t)-t0)*12/n,0,1))
def pop(x):return 0. if x<=0 else (.62,1.10,.97,1.)[min(3,int(x*12+1e-6))] if x<.34 else 1.
def nods(t,t0,a=.12,w=.42):x=(t-t0)/w;return a*math.sin(math.pi*x)**2 if 0<x<1 else 0.
def turn(t,t0,w=.40):p=np.clip((t-t0)/w,0,1);k=math.cos(math.pi*p);return (0 if k>0 else 1),max(abs(k),.05)
def bl(t,*k):return .12 if any(a<=t<a+.13 for a in k) else 1.                       # one blink
RM=.545
def cutlow(*S,y=.42):
    """nobody's coat lies on the table: only the shadow of the real object crosses it"""
    for s in S:s.a[int((TOP-y)*PX*SS):]=0
def bowlsh(s,cx,K,foot,fw,wide=.82,wall=.43,lump=1.,pat=0.):
    """the bowl's own shadow: from where the real one stands, over the table, up the wall. pat: how far the butter is above it, None for no butter"""
    r=np.random.RandomState(4);y=np.linspace(wall/K,RM,26);hw=np.sqrt(np.maximum(.49-(y-.56)**2*1.1,.01))*K*wide;yy=y*K;top=RM*K;rr=hw[-1];e=.075
    a=np.linspace(0,np.pi/2,7);lip=np.concatenate([[(cx+rr+.02-e+e*math.sin(q),top+.05-e+e*math.cos(q)) for q in a],[(cx+rr+.01-e+e*math.cos(q),top-.06-e*math.sin(q)) for q in a],[(cx-rr-.01+e-e*math.sin(q),top-.06-e*math.cos(q)) for q in a],[(cx-rr-.02+e-e*math.cos(q),top+.05-e+e*math.sin(q)) for q in a]])
    s.solid([np.concatenate([np.stack([cx-hw,yy],1),np.stack([cx+hw,yy],1)[::-1]]),lip]);h=hw[0]
    if lump>0:
        x=np.linspace(-1,1,40);z=top+.04+.17*lump*np.maximum(0,1-x*x)**.7*(1+.13*np.sin(x*9+1)+.07*np.sin(x*17));s.solid([np.concatenate([np.stack([cx+x*rr*.86,z],1),[(cx+rr*.86,top-.05),(cx-rr*.86,top-.05)]])])
    if pat is not None:
        u=np.array([(-.40,0),(-.42,.26),(-.36,.32),(.34,.34),(.41,.28),(.42,.03),(.36,-.02)]);s.solid([cr([tuple(p+(cx+.06,top+.17+pat)) for p in u],n=5)])
        if pat<.02:s.solid([cr([(cx-.62,top+.15),(cx-.40,top+.21),(cx+.44,top+.21),(cx+.70,top+.14),(cx+.4,top+.05),(cx-.4,top+.05)],n=5)])
    for q in(-.62,-.30,.02,.36,.68):s.open([np.stack([cx+q*rr*1.0+np.linspace(-.13,.13,9)*(1),np.full(9,top-.16)+.02*np.cos(np.linspace(-3,3,9))+np.r_[np.zeros(9)]],1)[[0,4,8]]],.0)
    s.solid([np.array([[cx-h,wall],[cx+h,wall],[foot+fw,0],[foot-fw,0]])]);return s
def snowroof(s,P,h=.10,seed=2):
    """snow lies thick on a roof line, and a little of it hangs over"""
    P=np.asarray(P,float);r=np.random.RandomState(seed);t=np.linspace(0,1,30);x=np.interp(t,np.linspace(0,1,len(P)),P[:,0]);y=np.interp(t,np.linspace(0,1,len(P)),P[:,1]);s.solid([np.concatenate([np.stack([x,y+h*(.75+.35*np.sin(t*11+seed)*.5+.25*np.sin(np.pi*t))],1),np.stack([x,y-.03-.05*np.maximum(0,np.sin(t*26+seed))],1)[::-1]])])
def house(s,x,y,k,lit=1):
    """the farmhouse: log walls, a chimney, one small window with somebody home"""
    q=lambda P:np.array([(x+a*k,y+b*k) for a,b in P],float);s.solid([q([(-.62,-2.2),(-.62,.62),(0,1.16),(.62,.62),(.62,-2.2)]),q([(.24,.8),(.24,1.42),(.44,1.42),(.44,.7)])]);snowroof(s,q([(-.80,.50),(0,1.20),(.80,.50)]),.10*k);snowroof(s,q([(.20,1.41),(.48,1.41)]),.07*k,3)
    s.open([q([(-.62,b),(.62,b),(.62,b+.018),(-.62,b+.018)]) for b in(-.62,-.44,-.26,-.08,.10,.28,.46)],.30)
    if lit:s.open([q([(-.34+a,.02+b),(-.18+a,.02+b),(-.18+a,.18+b),(-.34+a,.18+b)]) for a in(0,.19) for b in(0,.19)],.90)
def barn(s,x,y,k,door=0.):
    q=lambda P:np.array([(x+a*k,y+b*k) for a,b in P],float);s.solid([q([(-.95,-2.2),(-.95,.50),(-.62,.98),(.62,.98),(.95,.50),(.95,-2.2)])]);snowroof(s,q([(-1.08,.46),(-.66,1.00),(.66,1.00),(1.08,.46)]),.11*k,5)
    s.open([q([(a,-.9),(a+.016,-.9),(a+.016,.62),(a,.62)]) for a in np.arange(-.86,.9,.172)],.28);s.open([q([(-.30,-.62),(.30,-.62),(.30,-.60),(-.30,-.60)]),q([(-.32,-.95),(-.30,-.95),(-.30,.10),(-.32,.10)]),q([(.30,-.95),(.32,-.95),(.32,.10),(.30,.10)]),q([(-.32,.08),(.32,.08),(.32,.11),(-.32,.11)])],.62);s.open([limb([tuple(q([(-.29,-.6)])[0]),tuple(q([(.29,.08)])[0])],[.010,.010])],.5)
def season(s,x,y,k,n):
    """what sits on his hat through the year: a flower, a bird, a leaf, snow"""
    if n==0:
        for a in range(7):s.thin([ell(x+.15*k*math.cos(a*.898+.2),y+.20*k+.15*k*math.sin(a*.898+.2),.115*k,.062*k,a*.898+.2,18)],.80)
        s.solid([ell(x,y+.20*k,.065*k,.065*k)])
    if n==1:
        c=lambda P:np.array([(x+a*k,y+b*k) for a,b in P],float);s.solid([cr([tuple(p) for p in c([(-.42,.16),(-.20,.24),(-.04,.36),(.12,.38),(.20,.30),(.17,.18),(.02,.07),(-.16,.08)])],n=6),c([(.18,.33),(.32,.29),(.18,.26)]),limb([tuple(c([(-.01,.09)])[0]),tuple(c([(-.03,-.05)])[0])],[.010*k,.010*k]),limb([tuple(c([(.05,.09)])[0]),tuple(c([(.05,-.05)])[0])],[.010*k,.010*k])]);s.hole([ell(x+.125*k,y+.315*k,.018*k,.018*k)])
    if n==2:
        t=np.linspace(0,1,40);w=.17*k*np.sin(np.pi*t)**.8*(1+.30*np.abs(np.sin(t*13)));d=np.array([.62,.78]);m=np.array([-.78,.62]);c=np.array([x-.05*k,y-.02*k])+d*t[:,None]*.62*k;s.thin([np.concatenate([c+m*w[:,None],(c-m*w[:,None])[::-1]])],.74);s.solid([ribbon6(c,np.linspace(.013,.003,40)*k)]+[ribbon6(np.linspace(c[i],c[min(39,i+7)]+sg*m*w[min(39,i+7)]*.8,8),np.linspace(.008,.002,8)*k) for i in(6,13,20,27) for sg in(1,-1)])
    if n==3:
        a=np.linspace(0,np.pi,30);s.solid([np.stack([x+.30*k*np.cos(a),y-.05*k+.22*k*np.sin(a)*(1+.10*np.sin(a*7))],1),ell(x-.20*k,y-.05*k,.11*k,.07*k),ell(x+.22*k,y-.07*k,.10*k,.06*k)])
from sh6 import ribbon as ribbon6
GX,GY,GU=.02,-.16,.0063                                                          # where he stands
def tip(perk,hat,f=1,nod=0.):
    """the end of his hat, on the wall"""
    from gnome6 import NK;from figs import rot
    p=rot(np.array([[-132*(1-perk)-52+36*hat,-122-126*perk+68*(1-perk)]]),nod,NK)[0];return GX+f*p[0]*GU,(510-p[1])*GU+GY
CB=(-.02,3.55,-.02,.57)
class S1:
    """who killed the cow"""
    id='fbowl';soft=(1.,.72,.92,1.15);cam=((.40,1.00),(.10,-.12),(.10,.15))
    def pose(s,t):return '0,0,0,0,0'
    def state(s,t):
        x=t-SW[0];w,k=turn(t,SW[0]+.02,.42)
        if w==0:return ('cow',round(k,2),round(.5+.5*math.sin(t*6.6),1) if t<1.9 else 0.,round(max(0,math.sin((t-1.98)*4.2)) if 1.98<t<2.72 else 0.,1),round(.35*max(0,math.sin(t*2.3+.6))**6,2),round(.10*math.sin(t*2.6),2),round(nods(t,.55,.05)-(.12*ss(1.9,2.1,t)-.12*ss(2.6,2.9,t)),2))
        f,q=1,1.
        for a in(V[3]+.30,V[3]+.98,V[4]-.02):
            j,z=turn(t,a,.34)
            if j:f=-f
            if z<.999 and abs(t-a-.17)<.18:q=z
        sea=min(3,int((t-V[4])/.30)) if t>=V[4]-.02 else -1
        look=round(-1.+2*step(t,V[2]-.05,3)-0*t,1) if t<V[3] else 1.;kind='happy' if V[5]<t<E[5]+.6 or t>V[6]+1.2 else 'round'
        nod=round(nods(t,V[2]+.05,.13)+nods(t,V[5]+.05,-.10)+.16*ss(V[6]+.30,V[6]+.9,on2(t))+nods(t,V[6]+1.5,.05,.3)+nods(t,V[6]+1.85,.05,.3),3);farm=round(ss(0,1,step(t,V[3]-.10,6)),2)
        return ('nis',round(k*q,2),f,look,kind,bl(on2(t),4.12,6.62,9.75),nod,farm,sea,round(shiver(x-.42,.9,1.5,2.4),2),round(.35*max(0,math.sin((t-V[6]-1.1)*7)) if t>V[6]+1.1 else 0.,1))
    def draw(s,st):
        P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(-.10);bowlsh(N,*CB,pat=None);k=st[1];done=lambda:(cutlow(P,B,F),([P,B,F,N],[]))[1]
        if st[0]=='cow':cow(F,-.22,-.28,.0078,k,nod=st[6],chew=st[2],moo=st[3],ear=st[4],bell=st[5]);return done()
        _,k,f,look,kind,eye,nod,farm,sea,hat,sn=st
        if farm>0:house(P,-1.86,1.72-2.2*(1-farm),.86);barn(P,1.90,1.60-2.4*(1-farm),.86)
        nisse(B,GX,GY,GU,f*k,nod=nod*.25,head=False);nisse(F,GX,GY,GU,f*k,nod=nod,look=look,kind=kind,eye=eye,hat=hat*.5,body=False,blow=hat*.4,mouth=sn*.4)
        if sea>=0:tx,ty=tip(1.,hat*.5,f*k,nod);season(F,tx,ty+.07,1.18,sea)
        return done()
class S2:
    """what he asks for, and what he got"""
    id='fbowl';soft=(1.,.72,.92,1.15);cam=((.55,1.25),(-.12,.10),(.12,.16))
    def pose(s,t):
        if t<DROP-.36 or t>=SW[1]+.10:return '0,0,0,0,0'
        if t<DROP:x=(t-DROP+.36)/.36;return '3,0,0,0,%.3f'%(2.9*(1-x*x))
        x=t-DROP;return '3,0,0,0,%.3f'%(.11*abs(math.sin(math.pi*x/.17))*math.exp(-7*x) if x<.30 else 0)
    def state(s,t):
        p=s.pose(t).split(',');pat=None if p[0]!='3' else round(float(p[4])*1.72,2);x=t-SW[1];up=ss(0,1,step(t,CUT[1]+.04,7));w,k=turn(t,SW[1]+.02,.36)
        if x<.20:nod=.10*nods(t,V[7]+.9,1.)-.16*ss(DROP-.5,DROP-.36,on2(t))*(1-ss(DROP-.2,DROP,on2(t)))+nods(t,DROP+.02,.10,.4);return ('glad',round(up,2),round(nod,3),pat,round(shiver(t-DROP,.8,1.7,2.2)+.25*math.sin(t*2.4),2),bl(on2(t),14.6),'happy' if t>DROP+.1 or V[7]+.8<t<V[7]+1.5 else 'round',k)
        a=on2(t);dr=ss(V[9]+1.15,V[9]+2.2,a);r=ss(RAGE,RAGE+.12,a);sh=(.045 if int(a*12)%2 else -.045)*r;perk=1-.92*dr*(1-r)+.10*r
        return ('mad',round(perk,2),round(.26*ss(V[9]-.1,V[9]+.35,a)*(1-r)-.05*r+.02*r*math.sin(a*31),3),round(sh,3),'angry' if r>.4 else 'sad' if dr>.35 else 'wide',bl(a,V[9]+.75,V[9]+.98),round(r,2),round(.5*r,2),k)
    def draw(s,st):
        P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(-.10)
        if st[0]=='glad':
            _,up,nod,pat,hat,eye,kind,k=st;bowlsh(N,*CB,pat=pat);y=GY-3.2*(1-up);nisse(B,GX,y,GU,k,nod=nod*.25,head=False);nisse(F,GX,y,GU,k,nod=nod,look=.6,kind=kind,eye=eye,hat=hat,body=False,mouth=.25 if kind=='happy' else 0);cutlow(P,B,F);return [P,B,F,N],[]
        _,perk,nod,sh,kind,eye,r,mo,k=st;bowlsh(N,*CB,pat=None);g=1+.10*r;nisse(B,GX+sh,GY+.05*r,GU*g,k,nod=nod*.25,belly=r,head=False);nisse(F,GX+sh,GY+.05*r,GU*g,k,nod=nod,look=.9,kind=kind,eye=eye,perk=perk,body=False,mouth=mo,blow=-.5*r)
        if r>.5:                                                                 # a kettle has the same trouble
            q=np.linspace(0,1,26);w=(a_:=st[3]*60)*.5
            for sd in(-1,1):
                for i,(l,h,b) in enumerate(((1.02,.86,.10),(1.22,.30,.075),(.80,1.30,.055))):X=GX+sh+sd*(.70+l*q);Y=3.00+h*q**1.5+(.05+.05*q)*np.sin(q*8.5-i*1.9+w*sd)*q;F.thin([ribbon6(np.stack([X,Y],1),b*np.sin(np.pi*np.clip(q*.93+.05,0,1))**.7*(.45+.75*q)+.003)],.58)
        cutlow(P,B,F);return [P,B,F,N],[]
SC=[S1(),S2()];VER=dict(fbowl=2)
LOOK=[1.5,4.6,6.6,8.0,9.2,12.0,14.0,15.9,18.9,20.2,21.5]
if __name__=='__main__':
    r=Reel(globals(),'b2',light=LIGHT,cam=MID,rt='./rt_new' if os.path.exists('rt_new') else './rt');r.main()

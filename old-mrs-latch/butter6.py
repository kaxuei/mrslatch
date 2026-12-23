"""Episode 2 again: The butter, with the finish of episode 6. Her voice and her words are the ones already posted; only the picture is new.
python3 butter6.py stills 540 1.5,4.6     quick pictures
python3 butter6.py scene 1080 1           one whole scene"""
from reel6 import *
from mixlib import layout
from gnome6 import nisse,cow,lock,EYE,C,st,qb,ribbon,rot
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
KILL=E[10]+.12;DIG=V[15]-.42;TAKE=V[17]-.30;HM=E[19]+.30;ON=V[21]+1.42;COME=V[22]-.95
SW=[E[0]+.30,V[9]-.52,KILL,DIG,TAKE,V[22]-1.75]                                # when each swing starts: who killed the cow, no butter, the cow falls, the butter, he took theirs, and everybody is happy
RAGE=E[9]+.72;DROP=V[8]+.42                                                     # he sees it, the butter lands
CUT=[0,V[7]-.22,V[10]-.42,V[11]-.30,V[16]-.42,V[18]-.34,V[20]-.50,END]
LIGHT=dict(key=2.60,fill=.33,tint=(.72,.68,.92),ref=1.35)
snap=(-1.2,1.2)
def lx(t):
    if t<CUT[1]:return lamp(t,SW[0],-1.2,1.2)
    if t<CUT[2]:return lamp(t,SW[1],1.2,-1.2)
    if t<CUT[3]:return lamp(t,SW[2],-1.2,1.2)
    if t<CUT[4]:return lamp(t,SW[3],1.2,-1.2)
    if t<CUT[5]:return lamp(t,SW[4],1.2,-1.2)
    if t<CUT[6]:return -1.2
    return lamp(t,SW[5],1.2,-1.2)
def P3(a,b,c=None,x=.0,z=.308,up=0.):
    l=[a,b]+([c] if c else []);y=(1.50+up,1.165+up,.83+up) if c else (1.36+up,1.015+up);return [(s,x,q,z) for s,q in zip(l,y)]
def P1(a,x=.0,z=.33,y=1.20):return [(a,x,y,z)]
A,Q=-.26,.34                                                                     # the words sit in the bowl's shadow, on the side away from the lamp
PG=[(P3('This bowl','of porridge','killed a cow.',x=Q),-1,SW[0]+.06),(P1('Well.',x=A),V[1]-.06,V[2]-.12),(P1('He did.',x=A),V[2]-.06,E[2]+.40),(P3('He guards','the farm.',x=A),V[3]-.06,E[3]+.26),(P1('All year.',x=A),V[4]-.06,E[4]+.20),(P1('For free.',x=A),V[5]-.06,E[5]+.50),(P3('He only asks','for one thing.',x=A),V[6]-.06,99),
 (P3('Porridge on','Christmas Eve,',x=A),V[7]-.06,E[7]+.16),(P3('with butter','on top.',x=A),V[8]-.06,SW[1]+.06),(P3('This year,','there was','no butter.',x=Q),V[9]-.06,RAGE+.9),
 (P3('So he','marched out','to the barn,',x=.42,z=.285),V[10]-.06,V[10]+2.34),(P3('and he','killed their','best cow.',x=.42,z=.285),V[10]+2.38,SW[2]+.04),
 (P3('Then he','went back.',x=A),V[11]-.06,E[11]+.30),(P3('He was','still hungry.',x=A),V[12]-.06,E[12]+.46),(P3('He ate,','and he ate,',x=A),V[13]-.06,V[13]+2.24),(P3('all the','way down.',x=A),V[13]+2.28,E[13]+.36),(P3('And at the bottom','of the bowl,',x=A,z=.285,up=.13),V[14]-.06,SW[3]+.04),(P3('there was','the butter.',x=Q,up=.13),V[15]-.04,E[15]+2.2),
 (P3('He walked','through the snow',x=-.30,z=.30),V[16]-.06,V[16]+1.66),(P3("to the neighbor\u2019s",'farm,',x=-.30,z=.30),V[16]+1.70,SW[4]+.04),(P3('and he took','their best cow.',x=.36),V[17]+.02,E[17]+.60),
 (P3('He put her','in the empty','stall.',x=.42,z=.262,up=.07),V[18]-.06,E[18]+.50),(P3('He never','said a word.',x=.42,z=.290),V[19]-.06,E[19]+.9),
 (P1('So, rule one.',x=A),V[20]-.06,E[20]+.30),(P3('Butter goes','on top.',x=A),V[21]-.06,SW[5]+.04),(P3('Merry','Christmas.',x=.0,z=.36),V[22]-.06,99)]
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
KB,WB=3.10,.73
def bowlsh(s,cx,K,foot,fw,wide=WB,wall=.43,lump=1.,pat=0.):
    """the bowl's own shadow: from where the real one stands, over the table, up the wall. pat: how far the butter is above it, None for no butter"""
    r=np.random.RandomState(4);y=np.linspace(wall/K,RM,26);hw=np.sqrt(np.maximum(.49-(y-.56)**2*1.1,.01))*K*wide;yy=y*K;top=RM*K;rr=hw[-1];e=.075
    a=np.linspace(0,np.pi/2,7);lip=np.concatenate([[(cx+rr+.02-e+e*math.sin(q),top+.05-e+e*math.cos(q)) for q in a],[(cx+rr+.01-e+e*math.cos(q),top-.06-e*math.sin(q)) for q in a],[(cx-rr-.01+e-e*math.sin(q),top-.06-e*math.cos(q)) for q in a],[(cx-rr-.02+e-e*math.cos(q),top+.05-e+e*math.sin(q)) for q in a]])
    s.solid([np.concatenate([np.stack([cx-hw,yy],1),np.stack([cx+hw,yy],1)[::-1]]),lip]);h=hw[0]
    if lump>0:
        x=np.linspace(-1,1,40);z=top+.04+.17*lump*np.maximum(0,1-x*x)**.7*(1+.13*np.sin(x*9+1)+.07*np.sin(x*17));s.solid([np.concatenate([np.stack([cx+x*rr*.86,z],1),[(cx+rr*.86,top-.05),(cx-rr*.86,top-.05)]])])
    if pat is not None:
        u=np.array([(-.40,0),(-.42,.26),(-.36,.32),(.34,.34),(.41,.28),(.42,.03),(.36,-.02)]);s.solid([cr([tuple(p*K/3.55+(cx+.06,top+.15+pat)) for p in u],n=5)])
        if pat<.02:s.solid([cr([(cx-.54,top+.14),(cx-.35,top+.19),(cx+.38,top+.19),(cx+.61,top+.13),(cx+.35,top+.05),(cx-.35,top+.05)],n=5)])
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
GX,GY,GU=.02,-.36,.0063                                                          # where he stands
def tip(perk,hat,f=1,nod=0.):
    """the end of his hat, on the wall"""
    from gnome6 import NK;from figs import rot
    p=rot(np.array([[-132*(1-perk)-52+36*hat,-122-126*perk+68*(1-perk)]]),nod,NK)[0];return GX+f*p[0]*GU,(510-p[1])*GU+GY
CB=(-.02,KB,-.02,.57)
def inbowl(*S):
    """whoever comes out of the bowl stays in the bowl: below the rim nothing shows outside it"""
    y=np.linspace(.43/KB,RM,30);hw=np.sqrt(np.maximum(.49-(y-.56)**2*1.1,.01))*KB*WB-.07;yy=y*KB;m=np.zeros((H*SS,W*SS),np.uint8);q=PX*SS
    P=np.concatenate([np.stack([CB[0]-hw,yy],1),np.stack([CB[0]+hw,yy],1)[::-1]]);cv2.fillPoly(m,[np.round(np.stack([(P[:,0]-X0)*q,(TOP-P[:,1])*q],1)).astype(np.int32)],1);k=int((TOP-RM*KB)*q)
    for s in S:s.a[k:]*=m[k:]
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
        P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(-.10);bowlsh(N,*CB,pat=None);k=st[1];done=lambda:(inbowl(P,B,F),([P,B,F,N],[]))[1]
        if st[0]=='cow':cow(F,.56,.42,.0065,k,slim=.86,nod=st[6],chew=st[2],moo=st[3],ear=st[4],bell=st[5]);return done()
        _,k,f,look,kind,eye,nod,farm,sea,hat,sn=st
        if farm>0:house(P,-1.10,2.02-2.2*(1-farm),.70);barn(P,1.04,2.14-2.5*(1-farm),.52)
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
        p=s.pose(t).split(',');pat=None if p[0]!='3' else round(float(p[4])*.80,2);x=t-SW[1];up=ss(0,1,step(t,CUT[1]+.04,7));w,k=turn(t,SW[1]+.02,.36)
        if x<.20:nod=.10*nods(t,V[7]+.9,1.)-.16*ss(DROP-.5,DROP-.36,on2(t))*(1-ss(DROP-.2,DROP,on2(t)))+nods(t,DROP+.02,.10,.4);return ('glad',round(up,2),round(nod,3),pat,round(shiver(t-DROP,.8,1.7,2.2)+.25*math.sin(t*2.4),2),bl(on2(t),14.6),'happy' if t>DROP+.1 or V[7]+.8<t<V[7]+1.5 else 'round',k)
        a=on2(t);dr=ss(V[9]+1.15,V[9]+2.2,a);r=ss(RAGE,RAGE+.12,a);sh=(.045 if int(a*12)%2 else -.045)*r;perk=1-.92*dr*(1-r)+.10*r
        return ('mad',round(perk,2),round(.26*ss(V[9]-.1,V[9]+.35,a)*(1-r)-.05*r+.02*r*math.sin(a*31),3),round(sh,3),'angry' if r>.4 else 'sad' if dr>.35 else 'wide',bl(a,V[9]+.75,V[9]+.98),round(r,2),round(.5*r,2),k)
    def draw(s,st):
        P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(-.10)
        if st[0]=='glad':
            _,up,nod,pat,hat,eye,kind,k=st;bowlsh(N,*CB,pat=pat);y=GY-3.2*(1-up);nisse(B,GX,y,GU,k,nod=nod*.25,head=False);nisse(F,GX,y,GU,k,nod=nod,look=.6,kind=kind,eye=eye,hat=hat,body=False,mouth=.25 if kind=='happy' else 0);inbowl(P,B,F);return [P,B,F,N],[]
        _,perk,nod,sh,kind,eye,r,mo,k=st;bowlsh(N,*CB,pat=None);g=1+.10*r;nisse(B,GX+sh,GY-.16*r,GU*g,k,nod=nod*.25,belly=r,head=False);nisse(F,GX+sh,GY-.16*r,GU*g,k,nod=nod,look=.9,kind=kind,eye=eye,perk=perk,body=False,mouth=mo,blow=-.5*r)
        if r>.5:                                                                 # a kettle has the same trouble
            q=np.linspace(0,1,26);w=(a_:=st[3]*60)*.5
            for sd in(-1,1):
                for i,(l,h,b) in enumerate(((1.02,.86,.10),(1.22,.30,.075),(.80,1.30,.055))):X=GX+sh+sd*(.70+l*q);Y=3.00+h*q**1.5+(.05+.05*q)*np.sin(q*8.5-i*1.9+w*sd)*q;F.thin([ribbon6(np.stack([X,Y],1),b*np.sin(np.pi*np.clip(q*.93+.05,0,1))**.7*(.45+.75*q)+.003)],.58)
        inbowl(P,B);return [P,B,F,N],[]
# ---------------------------------------------------------------- the pail, the barn, the snow
def spin(s,a,o,dy=0.):
    """tip a finished shadow over, about one point on the wall"""
    if abs(a)<1e-4 and abs(dy)<1e-4:return s
    q=PX*SS;c=((o[0]-X0)*q,(TOP-o[1])*q);M=cv2.getRotationMatrix2D(c,math.degrees(a),1.);M[1,2]-=dy*q;s.a=cv2.warpAffine(s.a,M,(s.a.shape[1],s.a.shape[0]),flags=cv2.INTER_LINEAR);return s
def pailsh(s,cx,K,foot,fw,tip=0.,wall=.43,milk=1.):
    """the pail's own shadow, from the same sizes as the real one. tip: 0 standing, 1 on its side"""
    rb,rt_,h=.440*K,.515*K,.70*K;a=-tip*math.pi/2;o=np.array([cx+rb,wall]);c,n=math.cos(a),math.sin(a)
    r=lambda P:(np.asarray(P,float)-o)@np.array([[c,n],[-n,c]])+o+[0,-0.]
    top=[(cx-rt_+ (2*rt_)*q,wall+h+.018*K*math.sin(q*41+1)*.5) for q in np.linspace(0,1,52)]
    s.solid([r([(cx-rb,wall)]+top+[(cx+rb,wall)]),r([(cx-rt_-.01,wall+h-.05),(cx-rt_-.005,wall+1.02*K),(cx-rt_+.035,wall+1.045*K),(cx-rt_+.085*K-.02,wall+1.045*K),(cx-rt_+.085*K,wall+1.01*K),(cx-rt_+.085*K,wall+h-.05)])])
    s.open([r([(cx-rt_+.030*K,wall+.86*K),(cx-rt_+.055*K,wall+.86*K),(cx-rt_+.055*K,wall+.94*K),(cx-rt_+.030*K,wall+.94*K)])],.75)
    for y in(.155,.535):
        R=(.440+.075*y/.70+.022)*K;s.solid([r([(cx-R,wall+(y-.033)*K),(cx+R,wall+(y-.033)*K),(cx+R,wall+(y+.033)*K),(cx-R,wall+(y+.033)*K)])])
    q=[r([(cx-rb,wall),(cx+rb,wall)]),r([(cx+rb,wall),(cx+rt_,wall+h)])];x0,x1=(cx-rb,cx+rb) if tip<.5 else (cx+rb,cx+rb+h)
    s.solid([np.array([[x0,wall+.01],[x1,wall+.01],[foot+fw,0],[foot-fw,0]])]);return s
def beams(s,dy=0.):
    """the inside of the barn: a roof beam, a post, straw that hangs down, a coil of rope on a nail"""
    q=lambda P:np.array([(a,b+dy) for a,b in P],float)
    s.solid([q([(-3.3,4.62),(3.3,4.70),(3.3,4.98),(-3.3,4.90)]),q([(1.62,.43),(1.86,.43),(1.84,4.7),(1.64,4.7)]),q([(1.70,3.86),(1.62,4.02),(.92,4.72),(1.12,4.72)]),q([(-1.70,.43),(-1.90,.43),(-1.88,4.7),(-1.70,4.7)]),q([(-1.78,3.86),(-1.70,4.02),(-1.00,4.72),(-1.20,4.72)])],.80)
    r=np.random.RandomState(3)
    s.solid([ribbon6(np.stack([a+.10*np.sin(np.linspace(0,2,9)+a)*np.linspace(0,1,9),4.66+dy-np.linspace(0,l,9)],1),np.linspace(.012,.002,9)) for a,l in zip(r.uniform(-1.7,1.7,34),r.uniform(.08,.34,34))],.80)
    t=np.linspace(0,2*np.pi,30)
    for k,w in((1.,.030),(.80,.026),(.62,.022)):s.solid([ribbon6(np.stack([-1.79+.25*k*np.sin(t),3.05+dy+.36*k*np.cos(t)],1),np.full(30,w))],.80)
def cowup(s,x,y,u,f=1,**k):
    from gnome6 import cow as c;c(s,x,y,u,f,**k)
class S3:
    """the barn. nobody touches her: the pail goes over, and so does she"""
    id='fpail';soft=(1.,.72,.92,1.15);cam=((.40,1.05),(-.10,.12),(.10,.16))
    def pose(s,t):
        x=t-SW[2]-.10
        if x<=0:return '0,0.56,0,-1'
        a=1.5708*min(1.,(x/.36)**2) if x<.36 else 1.5708-.13*abs(math.sin(math.pi*(x-.36)/.20))*math.exp(-6*(x-.36)) if x<.76 else 1.5708
        return '%.3f,%.2f,%.2f,-1'%(a,max(0.,.56*(1-x/.30)),1.15*ss(.24,.95,x))
    def state(s,t):
        a=on2(t);x=a-SW[2]-.10;w=ss(0,1,step(t,CUT[2]+.02,16));gx=round(2.95-1.67*w,2);by=round(.055*abs(math.sin(a*8.8))*(w<1),3);stop=V[10]+1.0
        fall=0. if x<0 else min(1.,(x/.42)**2);gone=x>.50
        if x<.50:
            moo=round(max(0,math.sin((a-V[10]-1.55)*4.6)) if V[10]+1.55<a<V[10]+2.2 else 0.,1);nod=round(.05*math.sin(a*2.2)+.10*ss(stop+.1,stop+.4,a)+(-.16*ss(KILL-.5,KILL-.35,a)),2)
            return ('two',gx,by,nod,round(.5+.5*math.sin(a*6.6),1) if a<KILL-.5 else 0.,moo,round(.35*max(0,math.sin(a*2.3+.6))**6,2),round(.10*math.sin(a*2.6),2),round(fall,3),round(ss(KILL-.55,KILL-.40,a),2),bl(a,V[10]+3.0),round(min(1.,max(0,(lx(a)+1.2)/2.4)),2),round(float(s.pose(a).split(',')[0])/1.5708,3))
        dr=ss(.95,1.35,x);return ('one',1.28,0.,round(.20*ss(.55,.85,x)-.12*ss(1.1,1.3,x),2),round(1-.55*dr,2),bl(a,SW[2]+1.0,SW[2]+1.24),round(shiver(x-.40,.8,1.6,2.6),2))
    def draw(s,st):
        P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(-.10);beams(P);u=.0052
        if st[0]=='two':
            _,gx,by,nod,ch,moo,ear,bell,fall,lean,eye,go,tp=st;C=Sh(-.36);cowup(C,-1.12,.55,.0050,1,nod=nod,chew=ch,ear=ear,moo=max(moo,.8*(fall>0)),bell=bell+.5*fall,eye=1.);spin(C,1.45*fall,(-1.75,.60),-.55*fall)
            cutlow(C);F.a=np.maximum(F.a,C.a);pailsh(N,.42-2.72*go,1.80,-.34+.98*go,.40,tp)
            g=nisse(B,gx,by-.10,u,-1,nod=-.03*lean,head=False);nisse(F,gx-.10*lean,by-.10,u,-1,nod=.05+.08*lean,kind='angry',look=1.,eye=eye,perk=1.,blow=.5*(gx>1.3),body=False,mouth=.0)
        else:
            _,gx,by,nod,perk,eye,hat=st;pailsh(N,-2.30,1.80,.64,.40,1.);nisse(B,gx,-.10,u,-1,head=False);nisse(F,gx,-.10,u,-1,nod=nod,kind='wide',look=.7,eye=eye,perk=perk,hat=hat,body=False)
        cutlow(P,B,F);return [P,B,F,N],[]
def meal(t):
    """how much porridge is left: one step lower with every mouthful"""
    k=int(np.clip((on2(t)-V[13]-.10)/.52,-1,6))+1;return (.455,.43,.39,.34,.29,.25,.21,.17)[k]
class S4:
    """all the way down"""
    id='fbowl';soft=(1.,.72,.92,1.15);cam=((.45,1.45),(.10,-.08),(.12,.22))
    def pose(s,t):
        up=ss(V[14]-.45,V[14]+.25,on2(t));tp=round(.50*up,2)
        if t>=SW[3]+.10:return '2,0.10,0.50,-1,0,0.31,0'
        return '%s,%.2f,%.2f,%s,0,%.2f,0'%('0' if up<=0 else '1',meal(t),tp,'1' if t>=V[12]+.5 and up<=0 else '0' if up<=0 else '-1',.31*up)
    def state(s,t):
        a=on2(t);w=ss(0,1,step(t,CUT[3]+.02,8));up=ss(V[14]-.45,V[14]+.25,a);x=a-SW[3];c=(a-V[13]-.10)/.52;eat=0<=c<7;by=.05*abs(math.sin(a*8.8))*(w<1)
        be=round(np.clip(c/7,0,1),1)
        if x<.20:
            dip=max(0,math.sin(2*math.pi*(c%1)-.4)) if eat else 0.;nod=.24*ss(V[12]-.1,V[12]+.3,a)*(not eat)+.42*dip+.10*ss(V[14]-.2,V[14]+.2,a)
            return ('eat',round(.02+2.9*(1-w),2),round(by-.16*dip,3),round(nod,2),be,round(.3+.5*(1-dip),1) if eat else 0.,'happy' if eat else 'round',round(up,2),bl(a,V[12]+.25,V[14]+.55),round(.03*math.sin(a*37)*(V[12]+.55<a<V[13]-.15),3),round(shiver(a-V[13]-c//1*.52-.1,.25,2.,3.) if eat else 0,2))
        dr=ss(E[15]+.35,E[15]+1.5,a);lk=1. if a<E[15]+.55 else -1.2 if a<E[15]+1.6 else 1.
        return ('see',.02,0.,round(.20-.30*ss(.24,.34,x)+.24*ss(E[15]+.2,E[15]+.6,a)*(lk>0)+.10*dr,2),1.,round(.55*(1-ss(E[15],E[15]+.4,a)),1),'wide' if dr<.5 else 'sad',1.,bl(a,SW[3]+.75,SW[3]+.98,E[15]+1.2),round(1-.95*dr,2),lk)
    def draw(s,st):
        P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(-.10);up=st[7];bowlsh(N,*CB,lump=0,pat=None)
        if up>0:rr=math.sqrt(max(.49-(RM-.56)**2*1.1,.01))*KB*WB;N.solid([ell(CB[0],RM*KB,rr+.02,.02+rr*math.sin(.50*up)*.62,0,60)])
        if st[0]=='eat':
            _,gx,by,nod,be,mo,kind,_,eye,sh,hat=st;nisse(B,gx+sh,GY+by*.5,GU,1,nod=nod*.2,belly=be*2.2,head=False);nisse(F,gx+sh,GY+by+.24*up,GU,1,nod=nod,look=1.,kind=kind,eye=eye,mouth=mo,hat=hat,body=False)
        else:_,gx,by,nod,be,mo,kind,_,eye,perk,lk=st;nisse(B,gx,GY,GU,1,nod=nod*.2,belly=2.2,head=False);nisse(F,gx,GY+.24,GU,1,nod=nod,look=lk,kind=kind,eye=eye,mouth=mo,perk=perk,body=False)
        inbowl(P,B,F);return [P,B,F,N],[]
def fir(s,x,y,h,v=.8,seed=1):
    r=np.random.RandomState(seed);L=[];R_=[]
    for i in range(6):
        q=i/6;w=.30*h*(1-q)**.9+.03;yy=y+h*(.12+.86*q);L+=[(x-w,yy-.02*h),(x-w*.52,yy+.10*h)];R_+=[(x+w*(1+.08*r.rand()),yy-.02*h),(x+w*.52,yy+.10*h)]
    s.solid([np.array(L+[(x,y+h*1.06)]+R_[::-1]),np.array([(x-.03*h,y-.3),(x+.03*h,y-.3),(x+.03*h,y+.2*h),(x-.03*h,y+.2*h)])],v)
HILL=lambda x:.43+(1.27+.10*np.sin(x*1.6+.5)+.05*np.sin(x*3.4+1.9))*np.clip(1-(np.abs(x)/1.80)**8.,0,1)**.55
def wholecow(s,x,y,u,f=1,step=0.,nod=0.,ear=0.,bell=0.,chew=0.,eye=1.):
    """all of her, walking. The head is the one from the barn"""
    o=On(s,x,y,u,f);sw=math.sin(step);sw2=math.sin(step+math.pi)
    for hx,a in((-118,sw),(-92,sw2),(104,sw2),(128,sw)):                       # four legs, two and two
        k=30*a;ky=6*max(0,a);o.solid([limb([(hx,330),(hx+k*.45,410),(hx+k-6*a,470-ky),(hx+k,498-ky)],[25,14,9.5,9]),np.array([(hx+k-12,494-ky),(hx+k+12,494-ky),(hx+k+17,512-ky),(hx+k-14,512-ky)],float)],.96 if hx in(-118,128) else .90)
    o.solid([C([(-168,176),(-120,160),(-40,170),(50,168),(120,150),(168,150),(186,200),(176,280),(150,336),(90,362),(0,372),(-80,362),(-140,344),(-176,280),(-182,220)]),limb([(-172,186),(-196,236),(-192 +8*sw,300),(-198+14*sw,372)],[7,6,4.5,3.5]),ell(-198+14*sw,384,9,20),ell(-70,372,34,20),C([(130,168),(176,110),(214,70),(250,120),(226,190),(190,262),(150,280)])])
    o.open([st([(-150,206),(-60,196),(40,200),(120,186)],2.6)],.30);o.open([C([(-60,196),(-10,186),(40,206),(30,262),(-20,286),(-66,250)]),C([(-150,250),(-118,236),(-96,276),(-122,320),(-152,300)]),C([(92,230),(126,216),(146,262),(120,310),(90,284)])],.20)
    cow(s,x+f*238*u,y+126*u,u*.62,f,nod=nod,chew=chew,ear=ear,bell=bell,eye=eye,neck=False)
    b=On(s,x+f*196*u,y+.0,u,f);b.solid([ribbon(qb((158,128),(196,214),(236,168),18),np.full(18,9.))]);b.open([ribbon(qb((160,130),(197,212),(234,170),18),np.full(18,1.4))],.42)
    p=np.array([198.,196.]);b=On(s,x,y,u,f);b.solid([rot(q,bell,p) for q in(C([(186,192),(180,226),(172,246),(226,246),(218,226),(212,192)]),ell(199,250,7,7))])
def walker(B,F,x,y,u,f,step,**k):
    """the whole gnome, boots and all"""
    o=On(B,x,y,u,f);sw=math.sin(step)
    for hx,a in((-62,sw),(58,-sw)):q=26*a;l=16*max(0,-a);o.solid([C([(hx+q-34,548-l),(hx+q-36,500-l),(hx+q+26,500-l),(hx+q+34,540-l),(hx+q+78,552-l),(hx+q+84,574-l),(hx+q-34,574-l)])])
    nisse(B,x,y,u,f,head=False,belly=k.pop('belly',0.));nisse(F,x,y,u,f,body=False,**k)
class S5:
    """through the snow, and back with company"""
    id='fpail';soft=(1.,.72,.92,1.15);cam=((.40,1.05),(.16,-.12),(.12,.16));LAND=.52
    def pose(s,t):
        x=t-SW[4]-.12
        if x<=0:return '1.571,0.00,1.15,-1'
        if x<.40:h=2.7*(1-(x/.40)**2)
        else:q=x-.40;h=.16*abs(math.sin(math.pi*q/.20))*math.exp(-6*q) if q<.60 else 0.
        return '1.571,0.00,1.15,%.3f'%h
    def state(s,t):
        a=on2(t);x=a-SW[4]
        if x<.20:g=np.clip((a-CUT[4])/(SW[4]-CUT[4]),0,1);w=1. if a<SW[4]-.35 else 0.;return ('go',round(-1.00+1.06*g,2),round(a*8.8*w,2),round(2.6*g,2),round(.12+.10*math.sin(a*8.8)*w,2),bl(a,CUT[4]+1.5,SW[4]-.22),round(a*1.0,2))
        g=(a-SW[4]-.2)/(CUT[5]-SW[4]-.2);return ('back',round(-.56-.30*g,2),round(a*8.4,2),round(2.6-.9*g,2),round(.55+.10*math.sin(a*8.4),2),bl(a,SW[4]+1.4),round(a*1.0,2))
    def draw(s,st):
        P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(-.10);k,gx,sp,far,perk,eye,sn=st;X=np.linspace(-1.80,1.80,160)
        dx=1.08
        if k=='go':house(P,dx,HILL(dx)+.62,.66)
        [fir(P,q,HILL(q)-.10,h,.74,i) for i,(q,h) in enumerate(((-1.12,1.05),(-.50,.85),(.34,1.0)) if k=='go' else ((-.84,1.0),(-.26,.8),(.22,1.05),(1.14,1.1)))]
        r=np.random.RandomState(8);P.thin([ell((q-1.7+.25*math.sin(sn*2+i))%4.2-2.1,(5.2-(v+sn*(.55+.5*w))%3.3),.022+.020*w,.022+.020*w,0,10) for i,(q,v,w) in enumerate(r.uniform(0,1,(46,3))*[4.2,3.3,1])],.62)       # snow falls in front of the lamp too
        q=np.concatenate([np.stack([X,HILL(X)],1),[(1.80,.43),(-1.80,.43)]]);N.solid([q]);N.solid([np.array([(-1.80,.44),(1.80,.44),(1.12,0),(.30,0)])])
        bob=.05*abs(math.sin(sp));u=.00345
        if k=='go':walker(F,F,gx,HILL(gx)+.17+bob-.02,u,1,sp,perk=perk,kind='sad',look=1.,eye=eye,nod=.10,blow=-.8,belly=.8)
        else:
            cx=gx+1.52;yc=(HILL(cx-.5)+HILL(cx+.4))/2-.02;wholecow(F,cx,yc+.03*abs(math.sin(sp*.9)),.0033,-1,sp*.9,nod=.05+.04*math.sin(sp*.9),ear=.15*math.sin(sp*.5),bell=.3*math.sin(sp*.9));gy=HILL(gx)+.17+bob-.02
            F.solid([ribbon6(qb((gx+.42,gy+.95),(gx+.70,gy+.62),(cx-.81,yc+1.03),24),np.full(24,.016))]);walker(F,F,gx,gy,u,-1,sp,perk=perk,kind='round',look=1.,eye=eye,nod=.02,blow=-.5,belly=.8)
        cutlow(P,F);return [P,B,F,N],[]
class S6:
    """she is not the same cow. he hopes nobody looks closely"""
    id='fpail';soft=(1.,.72,.92,1.15);cam=((.45,1.10),(-.12,.10),(.12,.17))
    def pose(s,t):return '1.571,0.00,1.15,0.000'
    def state(s,t):
        a=on2(t);w=ss(0,1,step(t,CUT[5]+.02,13));m=a-HM;f,k=turn(t,V[19]-.55);jump=.13*abs(math.sin(math.pi*min(1,max(0,m-.04)/.24)))
        lk=1. if a<V[19] else (1.2 if int((a-V[19])/.55)%2 else -1.6)
        return (round(-3.1+2.35*w,2),round(.05*abs(math.sin(a*8.8))*(w<1),3),round(.5+.5*math.sin(a*6.6),1) if m<-.2 else 0.,round(max(0,math.sin(m*4.6)) if 0<m<.68 else 0.,1),round(.3*max(0,math.sin(a*2.3+.6))**6,2),round(.10*math.sin(a*2.6)+shiver(a-CUT[5]-1.1,.3,1.6,2.2),2),round(-.10*(0<m<.68)+.03*math.sin(a*2),2),-1 if f==0 else 1,round(k,2),round(jump,3),'wide' if 0<m<.9 else 'round',lk if m<0 or m>.9 else -1.6,round((.62 if a<V[19] else .45)+.6*(0<m<.5),2),bl(a,V[19]+.62,E[19]-.1,HM+1.15),round(.12*ss(V[18]+.6,V[18]+1.,a)*(a<V[19]-.4),2))
    def draw(s,st):
        P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(-.10);x,by,ch,moo,ear,bell,nod,gf,gk,jp,kind,lk,perk,eye,gn=st;beams(P);pailsh(N,.42,1.80,-.98,.40,0.)
        cow(F,x-.37,.55+by,.0050,1,nod=nod,chew=ch,moo=moo,ear=ear,bell=bell);u=.0050;gx=1.04;gy_=-.02+jp;nisse(B,gx,gy_,u,gf*gk,head=False,belly=1.2);nisse(F,gx,gy_,u,gf*gk,nod=gn,look=lk,kind=kind,eye=eye,perk=min(1.05,perk),body=False);cutlow(P,B,F);return [P,B,F,N],[]
class S7:
    """rule one"""
    id='fbowl';soft=(1.,.72,.92,1.15);cam=((.55,1.35),(.12,-.06),(.12,.20))
    def pose(s,t):
        if t<ON-.36:return '0,0,0,0,0'
        if t<ON:x=(t-ON+.36)/.36;return '3,0,0,0,%.3f'%(2.9*(1-x*x))
        x=t-ON;return '3,0,0,0,%.3f'%(.11*abs(math.sin(math.pi*x/.17))*math.exp(-7*x) if x<.30 else 0)
    def state(s,t):
        a=on2(t);p=s.pose(t).split(',');pat=None if p[0]!='3' else round(float(p[4])*.80,2);x=a-SW[5];on=a-ON
        nod=.08*ss(V[20]-.1,V[20]+.2,a)*(a<V[21]-.1)+nods(a,V[21]+.05,.10)-.16*ss(ON-.5,ON-.36,a)*(on<0)+nods(a,ON+.02,.12,.4)
        if x<.20:return ('rule',round(nod,2),pat,-1.6 if a<V[21]-.05 else 1.,'round' if on<.1 else 'happy',bl(a,V[20]+.55),round(shiver(on,.8,1.7,2.2),2),round(1-ss(0,1,step(t,CUT[6]+.02,6)),2))
        jig=.07*abs(math.sin((a-SW[5])*5.2));return ('end',pat,round(jig,3),round(.07*math.sin(a*5.2),2),round(.4*math.sin(a*5.2),2),round(.5+.5*math.sin(a*6.6),1),round(1-ss(0,1,step(t,COME,9)),3),0.)
    def draw(s,st):
        P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(-.10)
        if st[0]=='rule':_,nod,pat,lk,kind,eye,hat,dn=st;y=GY-3.2*dn;bowlsh(N,*CB,pat=pat);nisse(B,GX,y,GU,1,nod=nod*.25,head=False,belly=.8);nisse(F,GX,y,GU,1,nod=nod,look=lk,kind=kind,eye=eye,hat=hat,body=False)
        else:_,pat,jig,nod,hat,ch,dz,_=st;bowlsh(N,*CB,pat=pat);(up_(N,dz,hat) if dz<.95 else 0);cow(F,-1.03,1.12+.02*ch,.0036,1,slim=.35,nod=nod*.6-.04,chew=ch,bell=hat*.5);u=.0038;nisse(B,.98,.80+jig,u,-1,head=False,belly=.8);nisse(F,.98,.80+jig,u,-1,nod=nod,look=1.,kind='happy',hat=hat,mouth=.3,body=False)
        inbowl(P,B,F);return [P,B,F,N],[]
def up_(N,dz,hat):
    """the viewer comes up out of the bowl too"""
    G=Sh(-.10);guest(G,-.02,2.78-3.0*dz,.74,hat);G.a[int((TOP-RM*KB)*PX*SS):]=0;np.maximum(N.a,G.a,out=N.a)
def guest(s,x,y,k,hat=0.):
    """the viewer's head on the wall, in a borrowed hat: two ears, no eyes, no beard"""
    q=lambda P:np.array([(x+a*k,y+b*k) for a,b in P],float);sm=lambda P:cr([tuple(p) for p in q(P)],n=8)
    s.solid([sm([(-.47,.30),(-.45,-.10),(-.33,-.42),(-.12,-.58),(.12,-.58),(.33,-.42),(.45,-.10),(.47,.30),(.30,.55),(-.30,.55)]),sm([(-.44,.10),(-.56,.14),(-.58,-.04),(-.52,-.20),(-.42,-.18)]),sm([(.44,.10),(.56,.14),(.58,-.04),(.52,-.20),(.42,-.18)]),q([(-.25,-.40),(.25,-.40),(.30,-1.6),(-.30,-1.6)])])
    c=cr([tuple(p) for p in q([(0,.42),(-.02,.86),(.05+.05*hat,1.24),(.22+.12*hat,1.56),(.46+.22*hat,1.72)])],False,10);n=len(c);z=np.linspace(0,1,n);s.solid([ribbon6(c,(.50*(1-z)**.80+.05)*k)])
    s.solid([ell(c[-1][0],c[-1][1],.125*k,.125*k)]+[ell(c[-1][0]+.115*k*math.cos(a),c[-1][1]+.115*k*math.sin(a),.05*k,.034*k,a) for a in np.linspace(0,6.283,13)[:-1]]);s.solid([sm([(-.55,.34),(-.57,.18),(-.30,.12),(0,.10),(.30,.12),(.57,.18),(.55,.34),(.50,.46),(0,.40),(-.50,.46)])])
    s.open([limb([tuple(q([(a,.17+.05*abs(a))])[0]),tuple(q([(a*.98,.36+.05*abs(a))])[0])],[.010*k,.010*k]) for a in np.linspace(-.46,.46,12)],.36);d=np.gradient(c,axis=0);d/=np.hypot(d[:,0],d[:,1])[:,None];m=np.stack([-d[:,1],d[:,0]],1)
    for i in(int(n*.30),int(n*.44),int(n*.58),int(n*.72)):w=.40*(1-z[i])**.8*k;s.open([ribbon6(np.array([c[i]+m[i]*w*v+d[i]*.028*k*(1 if e%2 else -1) for e,v in enumerate(np.linspace(-1,1,11))]),np.full(11,.008*k))],.36)
BODY=[(.52,-1.6),(.56,.7),(.74,1.10),(1.22,1.40),(1.72,1.72),(2.02,2.4),(2.12,6.2)]
def you(LP,key=0.,dz=0.,zc=5.2):
    """the viewer's neck and shoulders across the table. Their head is on the wall, see guest. No key: this one is a monster story"""
    px=200;xo,zf=-3.2,-1.6;w,h=int(6.4*px),int(7.0*px);T=np.zeros((h*2,w*2),np.uint8);p=np.array(cr(BODY,False,8));p=np.concatenate([p,(p*[-1,1])[::-1]]);cv2.fillPoly(T,[np.round(np.stack([(p[:,0]-xo)*px*2,(p[:,1]+dz-zf)*px*2],1)*16).astype(np.int32)],255,cv2.LINE_AA,4)
    return [studio.bend(cv2.resize(T,(w,h),interpolation=cv2.INTER_AREA),LP,px,xo,zf,zc),None]
import studio
SC=[S1(),S2(),S3(),S4(),S5(),S6(),S7()];VER=dict(fbowl=2,fpail=1)
LOOK=[1.5,4.6,8.0,14.0,18.9,21.5,24.4,26.6,27.75,28.6,30.8,33.9,37.4,39.4,42.0,44.3,47.4,50.9,53.8,55.2,57.2,60.0,61.4,63.8]
if __name__=='__main__':
    r=Reel(globals(),'b2',light=LIGHT,cam=MID,you=you,rt='./rt_new' if os.path.exists('rt_new') else './rt');r.main()

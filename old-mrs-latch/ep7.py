"""Episode 7, The colander. Six scenes: the colander at the door, the night they come, counting, the long night, three roosters, the morning after.
python3 ep7.py stills 432 [times] | scene 1080 n | clock"""
import sys;sys.path.insert(0,'voice')
from reel6 import *
from dress3 import *
from goblin7 import *
from rock4 import *
from chess6 import P3,P1,step,pop,nods,turn,arc,rise,_warp
from spy6 import settle
from rock6 import squash,blink
from mixlib import layout
# ---------------------------------------------------------------- the clock
LN=[('Put this outside your door tonight.','v7a',4.69,7.25,.15),('In Greece, goblins come for twelve nights after Christmas.','v7a',8.41,13.20,.90),
('They come down the chimney,','v7a',14.17,15.93,.75),('and they come in at the door.','v7a',16.50,17.65,.42),('They break the chairs, and they eat the Christmas pork.','v7a',18.71,21.99,.90),('You can\u2019t keep them out.','v7b2',3.29,4.50,.75),
('But you can keep them busy.','v7b2',4.97,6.33,.65),('A goblin has to count every hole.','v7b2',6.65,9.17,.75),('One.','v7b2',9.78,10.10,.85),('Two.','v7b2',10.67,11.02,.80),('And there it stops.','v7b2',11.59,12.63,.95),
('Three is a holy number, so it can\u2019t say it.','v7c',3.63,6.77,.55),('It starts again.','v7c',7.63,8.51,.85),('One.','v7c',9.13,9.76,.55),('Two.','v7c',10.69,11.09,.55),
('It sits there all night.','v7c',12.04,13.54,.95),('One.','v7c',14.26,14.72,.95),('Two.','v7c',15.62,16.02,.75),
('Three roosters crow before dawn.','v7c',16.85,19.17,.95),('A white one,','v7c',19.85,20.55,.55),('a red one,','v7c',21.37,22.05,.65),('and a black one.','v7c',22.97,23.68,.70),
('When the black one crows,','v7d',4.30,6.06,.85),('the goblins are gone.','v7d',6.30,7.56,1.05),('In a hundred and fifty years, it never got past two.','v7d',8.46,13.20,1.30),('Last night, it said three.','v7d',14.00,16.52,1.40)]
VV,EE=layout(LN);V,E=VV[:23]+VV[24:],EE[:22]+EE[23:];HUSH,GONE=EE[22],VV[23]                      # she stops, the black one crows, then she goes on
END=round((E[24]+2.5)*24)/24
CUT=[0,V[2]-.44,V[6]-.40,V[15]-.50,V[18]-.48,V[23]-.72,END]
SW=[E[0]+.12,V[4]-.36,V[5]-.36,V[7]-.38,V[12]-.36,V[16]-.42,V[22]-.40,V[24]-.62]         # eight swings
SWS=[(SW[0],),(SW[1],SW[2]),(SW[3],SW[4]),(SW[5],),(SW[6],),(SW[7],)]
FALL=V[4]+.50;EAT=V[4]+2.10;FLIP=SW[4]-.10;CROW=[E[19]-.22,E[20]-.22,V[21]+.30,HUSH-.08];SUN=GONE-.38;COME=V[23]+.9;EYE=V[24]+1.62;WALK=.62
LIGHT=dict(key=2.60,fill=.33,tint=(.72,.68,.92),ref=1.35);snap=(-1.2,1.2)
def lx(t):
    i=min(len(SWS)-1,int(np.searchsorted(CUT,t+1e-6,'right'))-1);s=-1.2 if sum(len(x) for x in SWS[:i])%2==0 else 1.2;v=s
    for k in SWS[i]:
        if t>k-.3:v=lamp(t,k,s,-s)
        s=-s
    return v
# ---------------------------------------------------------------- her words. They sit in the bowl of the colander, in a belly, on a door
B1=dict(x=0.,z=.300,up=.42);HS=dict(x=.0,z=.262,up=1.36);BE=dict(x=.02,z=.270,up=.30);DR=dict(x=0.,z=.300,up=.86);DM=dict(x=0.,z=.300,up=.12);LY=dict(x=.05,z=.300,up=-.04);HM=dict(x=0.,z=.300,up=.22);RO=dict(x=-.04,z=.256,up=.34)
one=lambda s,k,z=.46:P1(s,x=k['x'],z=z,y=1.10+k['up'])
RX=(-1.40,-.47,.47)
PG=[(P3('Put this outside','your door tonight.',**dict(B1,z=.272)),-1,SW[0]+.04),(P1('In Greece,',x=0.,z=.33,y=1.60),V[1]-.06,V[1]+1.36),(P3('goblins come','for twelve nights',**dict(B1,z=.270)),V[1]+1.44,V[1]+3.38),(P3('after','Christmas.',**B1),V[1]+3.42,99),
 (P3('They come down','the chimney,',**HS),V[2]-.06,V[3]-.10),(P3('and they come in','at the door.',**dict(HS,z=.250)),V[3]-.06,SW[1]+.04),
 (P3('They break','the chairs,',**BE),V[4]-.06,V[4]+1.32),(P3('and they eat','the Christmas','pork.',**dict(BE,z=.250)),V[4]+1.36,SW[2]+.04),(P3('You can\u2019t','keep them','out.',**DR),V[5]-.06,99),
 (P3('But you can','keep them busy.',**dict(B1,x=.42,z=.250,up=-.09)),V[6]-.06,SW[3]+.04),(P3('A goblin has to','count every hole.',**dict(B1,z=.268,up=.30)),V[7]-.06,V[8]-.12),(one('One.',B1),V[8]-.06,V[9]-.12),(one('Two.',B1),V[9]-.06,V[10]-.14),(P3('And there','it stops.',**dict(B1,up=.30)),V[10]-.06,V[11]-.12),
 (P3('Three is','a holy number,',**dict(B1,z=.285,up=.30)),V[11]-.06,V[11]+1.92),(P3('so it can\u2019t','say it.',**dict(B1,up=.30)),V[11]+1.96,SW[4]+.04),(P3('It starts','again.',**DM),V[12]-.06,V[13]-.12),(one('One.',DM),V[13]-.06,V[14]-.12),(one('Two.',DM),V[14]-.06,99),
 (P3('It sits there','all night.',**LY),V[15]-.06,SW[5]+.04),(one('One.',HM),V[16]-.06,V[17]-.12),(one('Two.',HM),V[17]-.06,99),
 (P3('Three roosters','crow before dawn.',**RO),V[18]-.06,V[19]-.12),(P3('A white','one,',**dict(RO,x=RX[0]+.08,z=.232)),V[19]-.06,V[20]-.14),(P3('a red','one,',**dict(RO,x=RX[1],z=.270)),V[20]-.06,V[21]-.14),(P3('and a','black one.',**dict(RO,x=RX[2]+.04,z=.246)),V[21]-.06,SW[6]+.04),
 (P3('When the','black one crows,',**dict(x=.96,z=.215,up=1.26)),V[22]-.06,GONE-.10),(P3('the goblins','are gone.',**dict(x=.96,z=.240,up=1.26)),GONE-.06,99),
 (P3('In a hundred','and fifty years,',**dict(B1,z=.285,up=.52)),V[23]-.06,V[23]+2.40),(P3('it never got','past two.',**dict(B1,up=.52)),V[23]+2.44,SW[7]+.04),(P1('Last night,',x=0.,z=.34,y=1.70),V[24]-.06,V[24]+1.16),(P3('it said','three.',**dict(B1,z=.33,up=.52)),V[24]+1.22,99)]
def page(t):
    o=np.zeros((H,W),np.uint8)
    for l,a,b in PG:
        c=(CUT+[END])[np.searchsorted(CUT,max(a,0)+.2,'right')]
        if a-1e-6<=t<min(b,c):o=np.maximum(o,say(l,t,a,b))
    return o
# ---------------------------------------------------------------- the colander's shadow, and the light that comes through its holes
q2=lambda t:round(float(t),2)
def C_(p):return cr([tuple(q) for q in p],n=8)
def T_(P,c,a=0.,k=1.):return [rot(np.asarray(p,float),a,np.zeros(2))*k+np.array(c,float) for p in P]
def rows(w,d,free,big=()):
    """where the holes are: (across, down from the rim, size). free: a box that stays closed, because words go there. big: the ones that get counted"""
    o=[(x,y,.092) for x,y in big]
    for j,q in enumerate(np.linspace(.13,.93,9)):
        hw=w*(1-q**2.5)**.5*.90;n=max(1,int(round(2*hw/.30)));n-=(n+j)%2
        for i in range(n+1):
            x=-hw+2*hw*i/n if n else 0.;y=q*d
            if free and free[0]<x<free[1] and free[2]<y<free[3]:continue
            if any(math.hypot(x-a,y-b)<.22 for a,b in big):continue
            o.append((x,y,.050*(1-.25*abs(x)/w)))
    return o
def bowl(s,c,w,d,holes,dark=(),a=0.,up=1,v=.985,lit=1.):
    """the colander from the side: rolled rim, two ears to carry it, a foot ring, and light through every hole that nobody covers. up=-1: upside down. dark: how closed the first holes are"""
    G=lambda P:T_([np.asarray(p,float)*[1,up] for p in P],c,a);t=np.linspace(0,math.pi,60);X=np.sign(np.cos(t))*np.abs(np.cos(t))**.80*w;Y=-np.sin(t)**.86*d
    s.solid(G([np.stack([X,Y],1)]),v);s.solid(G([C_([(-w-.07,.02),(-w-.05,.09),(0,.10),(w+.05,.09),(w+.07,.02),(w+.05,-.06),(0,-.06),(-w-.05,-.06)]),np.array([(-w*.36,-d*.94),(w*.36,-d*.94),(w*.33,-d-.17),(-w*.33,-d-.17)]),C_([(-w*.34,-d-.12),(0,-d-.13),(w*.34,-d-.12),(w*.35,-d-.19),(0,-d-.20),(-w*.35,-d-.19)])]),v)
    for f in(-1,1):s.solid(G([ribbon(cr(np.array([(f*(w-.02),-.10),(f*(w+.20),-.07),(f*(w+.29),-.20),(f*(w+.20),-.36),(f*(w-.05),-.40)],float),False,10),.040*np.ones(41))]),v)
    s.open(G([ribbon(np.stack([np.linspace(-w*.97,w*.97,30),np.full(30,-.045)],1),.010*np.sin(np.pi*np.linspace(.03,.97,30))),ribbon(np.stack([np.linspace(-w*.30,w*.30,20),np.full(20,-d-.075)],1),.009*np.sin(np.pi*np.linspace(.05,.95,20)))]),.45)
    u=np.linspace(.10,.40,24)*math.pi;s.open(G([ribbon(np.stack([-np.cos(u)**.80*w*.965,-np.sin(u)**.86*d*.975],1),.010*np.sin(np.pi*np.linspace(.04,.96,24)))]),.34)
    H_=[];
    for i,(x,y,r) in enumerate(holes):
        k=1-(dark[i] if i<len(dark) else 0.)
        if k<.03:s.open(G([ell(x,-y,r*1.02,r*.98)]),.22);s.solid(G([ell(x,-y,r*.80,r*.76)]),v);continue
        H_.append(ell(x,-y,r*k,r*(.96-.10*y/d)*k))
    if H_ and lit>0:s.hole(G(H_)) if lit>=1 else s.open(G(H_),lit)
def head_at(s,x,y,u,f=1,nd=0.,hk=1.):return G7(s,x,y-510*u,u,f,(0,0),nd,hk)
def hand_at(o,x,y):return ((x-o.x)/(o.u*o.f),510-(y-o.y)/o.u)                     # a point on the wall, in this goblin's own units
def reach(o,sh,el,tip,kind='point',a=1.6,hk=.95,k=1.,L=122.,**kw):
    """an arm from the wall point sh over el, so that the end of the finger lands on tip. a: which way the finger points"""
    p=np.array(hand_at(o,*tip));wr=p-np.array([math.cos(a),math.sin(a)])*L*hk;arm7(o,hand_at(o,*sh),hand_at(o,*el),tuple(wr),kind,a,k,hk,**kw)
def over(F,g,w=.022,v=.46,own=False):
    """something in front of a dark shape: a thin line of light runs round it, or nobody could see it"""
    k=2*int(w*PX*SS)+1;m=cv2.GaussianBlur(cv2.dilate(g.a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))),(0,0),1.6);F.a*=1-v*np.clip(m-g.a,0,1)*(F.a>.5)
    if own:                                                                                # its eyes and mouth stay bright, even with somebody dark behind it
        f=np.zeros(g.a.shape,np.uint8);C,_=cv2.findContours((g.a>.35).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);cv2.drawContours(f,C,-1,1,-1);F.a*=1-f
    return onto(F,g)
FC=(-.04,.60);W3=1.42;RIM=2.86;D3=2.10
HB=rows(W3,D3,(-1.12,1.12,.86,1.72));CB=[(-.78,.46),(.0,.46),(.78,.46)];HC=rows(W3,D3,(-1.12,1.12,.86,1.80),CB);HE=rows(W3,D3,(-1.12,1.12,.86,1.74),CB)
def trio(s,x,y,who,u,f,mood,eye,**k):o=head_at(s,x,y,u,f,k.pop('nd',0.));HEAD[who](o,mood,eye,**k);return o
def neck(o,p,q,e,w=(56,64,80),seed=3):body7(o,[p,q,e],w,seed,34,16,inner=True,light=8)
class S1:
    """the colander, and who looks over it"""
    id='fcol';soft=(1.,.72,.95,1.25);cam=((.20,1.00),(-.08,.08),(.08,.16))
    def pose(s,t):return '-1.13'
    def state(s,t):
        a=on2(t);x=a-SW[0];r=.40*spring(x-.10,1.5)+.60*spring(a-(V[1]+1.30),1.4);o=ss(V[1]+1.62,V[1]+1.80,a)*blink(a,V[1]+3.0)
        return ('a',q2(r) if x>0 else 0.,q2(o),q2(.10*math.sin(a*7)*math.exp(-3*max(0,a-V[1]-1.3))*(a>V[1]+1.3)+.03*math.sin(a*2.2)),q2(spring(a-(V[1]+2.02),1.7)),q2(spring(a-(V[1]+2.42),1.7)),q2(ss(V[1]+3.5,V[1]+3.75,a)),q2(-1.12+2.30*(a-WALK)/1.75) if WALK<a<WALK+1.75 else 9.)
    def draw(s,st):
        _,r,e,q,a2,a3,g,wx=st;P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(-.10);u=.0055
        if a2>0:o=trio(P,1.16,1.90+1.52*a2,'rund',.0044,-1,'round',1. if a2>.8 else 0.,look=.3,ear=q);neck(o,(-20,70),(-20,150),(-10,260),(48,56,60))
        if a3>0:o=trio(P,-1.26,1.78+1.50*a3,'lite',.0043,1,'wide',1. if a3>.8 else 0.,look=.3,ear=-q,tongue=.6*g);neck(o,(0,50),(-10,130),(0,230),(34,44,48),5)
        if r>0:
            o=head_at(B,-.40,1.90+1.72*r,u,1,-.05+.06*g);neck(o,(-20,70),(-40,160),(-20,260),(44,60,66));lang(o,'wide' if g<.5 else 'round',e,.25-.5*g,.35*g,-.12+q,-.30-q)
        cutat(RIM-.02,P,B)
        if wx<5:                                                                            # somebody walks past behind it: the holes go dark one after another, and two ear tips show over the rim
            b=.07*abs(math.sin(wx*7.2));z=Sh(-.84);y=RIM-1.36+b+.52*float(ss(1.34,.80,abs(wx)));lang(head_at(z,wx,y,.0055,1,.02),'happy',0.,0.,0.,-.16+b,-.40-b);cutat(RIM-.02,z);onto(B,z)
            z=Sh(-.84);z.solid([ell(wx,1.75,.40,1.05)]);k=Sh();bowl(k,(0,RIM),W3,D3,[]);z.a*=k.a;onto(B,z)
        if r>.55:[hand7(head_at(N,x,RIM+.04+.10*min(1,r),.0058,f),(0,0),1.5,'claw',.95) for x,f in((-.88,1),(.40,-1))]
        bowl(F,(0,RIM),W3,D3,HB);settle(N,[F],.80,-.04,.58);return [P,B,F,N],[]
def house(s,x,w,eave,top,sh=0.):
    """a small Greek house: tiled roof, a chimney with a hat, a shuttered window"""
    s.solid([np.array([(x-w,.30),(x-w*.97,eave+.02),(x+w*.97,eave+.02),(x+w,.30)]),np.array([(x-w-.22,eave-.06),(x-w-.20,eave+.08),(x-.05,top),(x+.05,top),(x+w+.20,eave+.08),(x+w+.22,eave-.06)])],.985)
    for k in range(4):q=(k+.5)/4;n=int(9*(1-q))+2;Y=eave+.08+(top-eave-.08)*q;hw=(w+.20)*(1-q);s.open([ribbon(cr(np.array([(X-.07,Y+.030),(X,Y-.030),(X+.07,Y+.030)]),False,6),.0075*np.sin(np.pi*np.linspace(.05,.95,13))) for X in np.linspace(x-hw+.14,x+hw-.14,n)],.40)
    s.solid([ell(x-w-.20+(2*w+.40)*i/16,eave-.03,.075,.060) for i in range(17)],.985)
class S2:
    """down the chimney, in at the door, onto the table"""
    id='fpork';soft=(1.,.72,.92,1.2);cam=((.20,1.05),(.08,-.10),(.10,.16))
    def pose(s,t):
        a=on2(t);f=0. if a<FALL else min(1.,(a-FALL)/.34)**1.7;j=0. if a<FALL+.12 else min(1.,(a-FALL-.12)/.62);p=.10*math.sin(max(0,a-EAT)*16)*math.exp(-5*max(0,a-EAT)) if a>EAT else 0.
        return '%.2f,%.2f,%d,%.2f'%(f,j,a>=EAT,p)
    def state(s,t):
        a=on2(t)
        if a<SW[1]+.22:return ('house',q2(a%6.283),q2(ss(CUT[1]+.10,CUT[1]+.36,a)),q2(ss(V[2]+1.35,V[2]+1.62,a)),q2(ss(V[3]+.10,V[3]+.30,a)),q2(spring(a-V[3]-.35,1.8)),q2(spring(a-V[3]-.62,1.8)),q2(turn(a,SW[1])[1] if a>SW[1] else 1.))
        if a<SW[2]+.22:
            m=a>=EAT;return ('fight',q2(a%6.283),q2(ss(FALL-.12,FALL+.05,a)),int(m),q2(ss(EAT+.02,EAT+.14,a)*(1-ss(EAT+.9,EAT+1.0,a))),q2(abs(math.sin(a*13)) if m and a<EAT+1.0 else 0.),q2(turn(a,SW[1])[1] if a<SW[1]+.45 else turn(a,SW[2])[1] if a>SW[2] else 1.))
        return ('door',q2(a%6.283),q2(ss(SW[2]+.28,SW[2]+.50,a)),q2(ss(V[5]+.10,V[5]+.35,a)),q2(ss(V[5]+.42,V[5]+.62,a)),q2(ss(V[5]+.78,V[5]+.95,a)),q2(turn(a,SW[2])[1]))
    def draw(s,st):
        P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(-.10);w=st[1]
        if st[0]=='house':
            _,_,k,dn,op,g1,g2,tk=st;x=0.;house(F,x,1.42,2.42,3.84);cx=.74;b=.05*math.sin(w*9)
            F.solid([np.array([(cx-.26,2.9),(cx-.25,4.02),(cx+.25,4.02),(cx+.26,2.9)]),C_([(cx-.34,4.00),(cx-.32,4.10),(cx+.32,4.10),(cx+.34,4.00),(cx+.30,3.93),(cx-.30,3.93)])]);F.open([np.array([(cx-.22,3.62+.11*i),(cx+.22,3.62+.11*i),(cx+.22,3.632+.11*i),(cx-.22,3.632+.11*i)]) for i in range(3)],.36)
            if dn<1:
                o=head_at(B,cx-.02,4.20-1.05*dn,.0044,1);kx=26*math.sin(w*11)                                       # two hairy legs kick out of it, head first down the hole
                for d,h_,sd in((-1,(-24,60),5),(1,(22,60),6)):leg7(o,h_,(-10+d*46+kx*.4,-10),(d*34-kx,-58+14*math.sin(w*11+d)),(d*66-kx*1.3,-104),1.15,d,sd)
                tail7(o,(0,40),(-90,0),(-96+kx,-78));body7(o,[(0,60),(0,120),(0,190)],[44,46,44],4,26,10)
            L=trio(B,-.92,3.26+.60*k,'lite',.0042,1,'happy' if dn>.5 else 'wide',1.,look=.3,ear=.04*math.sin(w*5),nd=.10*math.sin(w*3));neck(L,(0,50),(10,150),(20,240),(36,46,50),5)
            # the door: a hole of light in the house, and who stands in it
            F.hole([ell(0,3.14,.17,.17)]);F.solid([np.array([(-.19,3.128),(.19,3.128),(.19,3.152),(-.19,3.152)]),np.array([(-.012,2.95),(.012,2.95),(.012,3.33),(-.012,3.33)])]);dw=.64;AR=lambda k,z=0.:np.vstack([[(x-dw*k,.40)],np.stack([x-dw*k*np.cos(np.linspace(0,math.pi,30)),1.42+z+(.36*k)*np.sin(np.linspace(0,math.pi,30))],1),[(x+dw*k,.40)]])
            F.open([ribbon(AR(1.14,.03),.012*np.ones(32))],.42);F.hole([np.vstack([[(x-dw,.30),(x-dw,1.42)],np.stack([x-dw*np.cos(np.linspace(0,math.pi,20)),1.42+.36*np.sin(np.linspace(0,math.pi,20))],1),[(x+dw,1.42),(x+dw,.30)]])]) if op>0 else None
            if op<1:lf=dw*2*(1-op);F.solid([np.vstack([[(x-dw,.30),(x-dw,1.42)],np.stack([x-dw+lf/2-lf/2*np.cos(np.linspace(0,math.pi,20)),1.42+.36*np.sin(np.linspace(0,math.pi,20))],1),[(x-dw+lf,1.42),(x-dw+lf,.30)]])]);F.open([np.array([(x-dw+lf*q,.40),(x-dw+lf*q+.012,.40),(x-dw+lf*q+.012,1.60),(x-dw+lf*q,1.60)]) for q in(.02,.27,.50,.73,.98)]+[ell(x-dw+lf*.88,1.02,.034*(1-op)+.004,.034)],.42)
            if g1>0:o=trio(P,x+.42-.20*g1,.66+.50*g1,'rund',.0040,-1,'angry',1.,mouth=.5,look=.2);neck(o,(0,90),(0,200),(0,330),(100,130,140))
            if g2>0:o=trio(P,x-.72+.36*g2,.62,'lang',.0031,1,'wide',1.,mouth=.6,ear=.2);neck(o,(-20,70),(-20,200),(-20,330),(50,60,70))
            squash(F,tk,0);squash(B,tk,0);settle(N,[F],.44,.0,1.40);return [P,B,F,N],[]
        if st[0]=='fight':
            _,_,br,m,ch,tug,tk=st;u=.0072;x=-.02;y=-.86                                       # the fat one holds it up, the other two want it
            G_=Sh(-.36);o=G7(F,x,y,u,1,(10,8),(-.24-.06*tug) if m else -.12,1.04);hy=4.06+(.05*math.sin(w*15)*tug if m else 0.)
            for sx,ex,fx,a in((-1,-1.40,-.62,-1.25),(1,1.40,.62,-1.89)):arm7(head_at(F,0,0,u,1),hand_at(head_at(F,0,0,u,1),sx*.92+x,2.02),hand_at(head_at(F,0,0,u,1),ex,2.86),hand_at(head_at(F,0,0,u,1),fx-.10*sx,hy-.36),'fist',a,1.12,1.15)
            body7(o,[(0,60),(-14,170),(4,300),(20,420)],[92,150,166,120],5,34,34);rund(o,'happy' if ch>.5 else 'angry' if br>.5 else 'round',1.,.35,.45+.5*tug if m else .30+.5*br,.10*math.sin(w*6))
            if not m:chair7(G_,0.,hy-.10,br)
            else:roast(head_at(G_,0,hy+.10,.0060,1),.10*math.sin(w*13)*tug,ch)
            onto(F,G_)
            if m:
                L=trio(B,-1.36+.05*tug,3.96,'lang',.0050,1,'angry',1.,mouth=.55+.45*tug,ear=-.35+.3*tug,nd=-.02);neck(L,(-20,70),(20,210),(110,370),(40,50,54));R_=trio(B,1.36-.05*tug,4.00,'lite',.0056,-1,'angry',1.,mouth=.6+.4*tug,ear=.2*tug,nd=.04);neck(R_,(0,50),(30,190),(110,340),(34,44,48),5)
            for l in(F,B):squash(l,tk,0)
            settle(N,[F],.98,.0,1.20);return [P,B,F,N],[]
        _,_,a1,a2,a3,a4,tk=st;j=.02*math.sin(w*23)*(a2>0)
        g=Sh(-.36);X=1.10;top=2.72;A=np.linspace(0,math.pi,40);D=np.vstack([[(-X,.40),(-X,top)],np.stack([-X*np.cos(A),top+.56*np.sin(A)],1),[(X,top),(X,.40)]]);D=rot(D,j*.9,np.array([X,.4]));g.solid([D],.985)
        g.open([np.array([(q,.55),(q+.012,.55),(q+.012,top+.46*math.sqrt(max(0,1-(q/X)**2))),(q,top+.46*math.sqrt(max(0,1-(q/X)**2)))]) for q in(-.94,.94)],.40)
        for yy in(.98,2.78):g.open([ribbon(np.stack([np.linspace(-X+.02,X-.36,40),np.full(40,yy+e)],1),.0085*np.ones(40)) for e in(-.080,.080)]+[ell(X-.30,yy,.07,.095)]+[ell(q,yy,.028,.028) for q in(-.86,-.50,-.14,.22,.56)],.46)
        g.open([ribbon(cr(np.array([(.86,1.98),(.79,1.87),(.86,1.76),(.93,1.87),(.86,1.98)]),False,8),.015*np.ones(33))],.50);onto(F,g);h_=Sh(-.36)
        # over the top, round both sides, and flat as a letter under it
        if a1>0:
            o=head_at(B,-.34,2.95+.92*a1,.0052,1,.10+.06*math.sin(w*3));neck(o,(-20,70),(-10,160),(10,290),(44,54,60));lang(o,'happy',1.,.2,.45*a2,.10*math.sin(w*5)-.30,-.46)
            [hand7(head_at(h_,xx,yy,.0056,f),(0,0),1.45,'claw',1.) for xx,yy,f in((-.74,3.18,1),(.42,3.30,-1))] if a1>.6 else None
        if a2>0:
            for xx,yy,f in((-X-.10,2.30,1),(-X-.10,1.52,1),(X+.10,2.42,-1)):hand7(head_at(h_,xx-f*.30*(1-a2),yy,.0062,f),(0,0),.05,'claw',1.)
        if a3>0:o=trio(B,X+.42-.45*(1-a3),1.74,'rund',.0050,-1,'angry',1.,mouth=.35+.3*a4,look=.3,ear=.1*math.sin(w*6));neck(o,(-20,80),(70,150),(190,190),(70,84,84))
        if a4>0:o=head_at(h_,-X-.28+.35*(1-a4),.86,.0050,-1,.0);lite(o,'happy',1.,.2,.5,.1*math.sin(w*7),1.);neck(o,(0,40),(-60,60),(-190,60),(34,36,30),5)
        over(F,h_,own=True)
        for l in(F,):squash(l,tk,0)
        settle(N,[F],.62,-.02,1.10,lo=-1.08,hi=1.08);return [P,B,F,N],[]
def chair7(s,x,y,br):
    """a little chair over his head, and then two halves of a chair"""
    R=lambda a,b,w:round_([(x+a[0],y+a[1]),(x+(a[0]+b[0])/2,y+(a[1]+b[1])/2),(x+b[0],y+b[1])],[w,w*1.06,w]);q=br*.20
    A=R((-.56,.0),(-.50,.92),.040)+R((-.18,.0),(-.20,.90),.040)+R((-.55,.70),(-.19,.68),.034)+R((-.55,.48),(-.19,.46),.034)+[np.array([(x-.62,y+.02),(x-.62,y+.13),(x-.02,y+.13),(x+.03,y+.08),(x-.03,y+.05),(x+.02,y+.02)])]+R((-.56,.02),(-.62,-.40),.036)
    B_=R((.52,.02),(.60,-.42),.036)+R((.16,.02),(.14,-.34),.036)+R((.18,-.16),(.55,-.18),.026)+[np.array([(x+.62,y+.02),(x+.62,y+.13),(x+.02,y+.13),(x+.06,y+.08),(x+.0,y+.05),(x+.05,y+.02)])]
    s.solid([rot(p+[-q,.02*br],.42*br,np.array([x-.6,y])) for p in A],.985);s.solid([rot(p+[q,.02*br],-.42*br,np.array([x+.6,y])) for p in B_],.985)
    if br>.5:s.solid([np.array([(x+a,y+b),(x+a+.10*math.cos(c),y+b+.10*math.sin(c)),(x+a+.05*math.cos(c+.9),y+b+.05*math.sin(c+.9))]) for a,b,c in((-.10,.50,.4),(.06,.62,2.),(.02,.34,1.),(-.02,.78,3.),(.16,.44,5.))],.95)
def roast(o,a,torn=0.):
    """a leg of pork with its bone, and bites out of it"""
    T=lambda Q:[rot(np.asarray(q,float),a,np.zeros(2)) for q in Q];o.solid(T([C5([(-104,10),(-96,-40),(-50,-64),(10,-58),(60,-30),(92,-8),(98,6),(88,20),(50,40),(0,62),(-56,60),(-94,40)])]+[limb([(80,4),(150,0)],[13,10]),ell(158,-9,12,11),ell(158,9,12,11)]))
    o.open(T([st([(-80+i*30,-34+i*3),(-60+i*30,0),(-70+i*30,38-i*4)],2.) for i in range(5)]+[st([(-86,-6+i*16),(-20,-20+i*18),(56,-10+i*8)],1.8) for i in range(3)]),.42)
    if torn>.3:o.s.hole(o.m(T([ell(-88,-34,20,17),ell(-66,-52,16,14),ell(-104,-12,14,12),ell(34,52,15,12),ell(52,42,12,10)])))
class S3:
    """it stops in the middle of a step, and then it has to count"""
    id='fcol';soft=(1.,.72,.95,1.25);cam=((.20,1.10),(-.10,.10),(.10,.16))
    def pose(s,t):
        a=on2(t);x=(a-FLIP)/.52
        if x<=0:return '-1.13'
        if x>=1:return '-3.14,-.04,0'
        e=ss(0,1,x);return '%.2f,-.04,%.2f'%(-1.13-2.01*e,.34*math.sin(math.pi*x))
    def state(s,t):
        a=on2(t)
        if a<SW[3]+.22:
            st_=min(1.,max(0.,(a-CUT[2])/.50));return ('walk',q2(st_),q2(ss(V[6]+.50,V[6]+.70,a)),q2(ss(V[6]+.95,V[6]+1.15,a)),q2(shiver(a-CUT[2]-.5,.10,3.,4.)),blink(a,V[6]+.62),q2(turn(a,SW[3])[1] if a>SW[3] else 1.))
        if a<SW[4]+.22:
            p=arc(a,[(0,0.),(V[7]+.85,1.),(V[8]-.10,2.),(V[9]-.34,3.),(V[9]-.06,4.),(V[10]-.42,5.),(V[11]+.30,6.),(V[11]+2.0,7.)],.18);c1=ss(V[8]+.0,V[8]+.10,a);c2=ss(V[9]+.0,V[9]+.10,a);r=lambda k:1-ss(V[11]+.55+k,V[11]+.70+k,a)
            sh=.035*math.sin(a*41) if V[10]-.20<a<V[11]+.28 else 0.;return ('count',p,q2(c1*r(.0)),q2(c2*r(.16)),q2(sh),q2(blink(a,V[7]+1.6,V[10]+.5)),int(V[10]-.1<a)+int(V[11]+.40<a),q2(turn(a,SW[3])[1] if a<SW[3]+.45 else turn(a,SW[4])[1] if a>SW[4] else 1.))
        p=arc(a,[(0,0.),(V[13]-.30,1.),(V[13]-.06,2.),(V[14]-.40,3.),(V[14]-.06,4.),(V[14]+.62,5.)],.16);return ('again',p,q2(ss(V[13],V[13]+.10,a)),q2(ss(V[14],V[14]+.10,a)),q2(.02*math.sin(a*2.5)),q2(blink(a,V[12]+.9)),q2(turn(a,SW[4])[1]))
    def draw(s,st):
        P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(-.10)
        if st[0]=='walk':
            _,x,lk,gr,sh,e,tk=st;u=.0056;dx=-1.5*(1-x);o=G7(B,-.62+dx,-.36,u,1,(142,-176),.10+.36*lk,1.);sw=18*math.sin(x*9)*(1-x)            # big: one hoof in the air above the colander
            tail7(o,(-70,120),(-170,90),(-190,-20+sw));body7(o,[(104,-104),(30,-84),(-40,-6),(-56,90)],[46,64,76,66],3,38,28)
            leg7(o,(-60,110),(-10,214),(-84,286),(-62,366),1.25,1,5);leg7(o,(-30,66),(112,16+sw*.5),(104,96+sw),(150,132+sw),1.20,1,8)
            arm7(o,(70,-86),(-6,10),(70,40-20*gr),'spread',.2,1.10,1.0);arm7(o,(104,-80),(196,-20),(276,-70-20*gr),'spread',-.7+sh*3,1.10,1.0,seed=9);lang(o,'round' if lk<.5 else 'wide',e,.1+.2*lk,.0+.35*lk,-.30+.15*lk+sh,-.46)
            bowl(F,(.42,1.74),1.30,1.20,HW);squash(B,tk,0);squash(F,tk,0);settle(N,[B,F],.58,-.04,.80);return [P,B,F,N],[]
        if st[0]=='count':
            _,p,c1,c2,sh,e,md,tk=st;u=.0060;K=lambda *v:float(np.interp(p,range(8),v));bt=K(0,0,0,0,0,0,1,1);H_=Sh(-.36)                      # head over the rim. its arm lies along the rim and one finger drops onto a hole
            hx,hy=-.74+K(0,0,.0,.05,.10,.16,.02,-.02),4.04-.22*bt;nd=.30-.36*bt;o=head_at(B,hx,hy,u,1,nd);neck(o,(-20,80),(-40,190),(-10,330),(50,70,84));lang(o,'wide' if md==1 else 'sad' if md==2 else 'round',e,K(.2,.3,.1,.2,.35,.6,.2,.2),.25*bt,-.40+(.22 if md==1 else -.16*bt),-.62)
            D=[(x,RIM-y) for x,y in CB];tx=K(.72,-.20,D[0][0]+.02,D[1][0]-.14,D[1][0]+.02,D[2][0]-.05,0,0);ty=K(3.55,3.02,D[0][1]+.02,D[1][1]+.24,D[1][1]+.02,D[2][1]+.30,0,0);hk=.95;a=2.52
            if bt<.5:wr=(tx+sh*.6-math.cos(a)*122*hk*u,ty+math.sin(a)*122*hk*u);el=(min(1.62,tx+1.40)+sh,3.16+.30*max(0,ty-2.9));kd=('point',a)
            else:wr=(hx+.88+sh*.3,hy-.52);el=(1.36,3.16);kd=('claw',2.95)
            for l,pt in((B,1),(H_,2)):z=head_at(l,0,0,u,1);arm7(z,hand_at(z,el[0]-.62,2.30),hand_at(z,*el),hand_at(z,*wr),kd[0],kd[1],1.12,hk,part=pt)
            cutat(RIM-.02,B);bowl(F,(0,RIM),W3,D3,HC,(c1,c2));hand7(head_at(H_,-1.16,RIM+.10,.0060,1),(0,0),1.5,'claw',1.);over(F,H_,own=True)
            for l in(B,F):squash(l,tk,0)
            settle(N,[F],.80,-.04,.58);return [P,B,F,N],[]
        _,p,c1,c2,b,e,tk=st;u=.0060;K=lambda *v:float(np.interp(p,range(6),v));H_=Sh(-.36);o=head_at(B,-.78,3.92+b,u,1,.32);neck(o,(-20,80),(-60,250),(-20,560),(50,78,96));lang(o,'happy' if p<1.5 else 'round',e,K(.3,.2,.1,.2,.3,.6),.2,-.40+b*3,-.62)
        D=[(x,.70+y) for x,y in CU];tx=K(.95,D[0][0]+.1,D[0][0]+.02,D[1][0]-.12,D[1][0]+.02,D[2][0]-.10);ty=K(3.2,D[0][1]+.30,D[0][1]+.02,D[1][1]+.26,D[1][1]+.02,D[2][1]+.30);a=2.40;hk=.95;wr=(tx-math.cos(a)*122*hk*u,ty+math.sin(a)*122*hk*u);el=(min(1.66,tx+1.36),2.92+.35*max(0,ty-2.4))
        for l,pt in((B,1),(H_,2)):z=head_at(l,0,0,u,1);arm7(z,hand_at(z,el[0]-.66,2.05),hand_at(z,*el),hand_at(z,*wr),'point',a,1.12,hk,part=pt)
        bowl(F,(0,.72),W3,1.92,HU,(c1,c2),up=-1)
        hand7(head_at(H_,-1.24,1.98,.0062,1),(0,0),1.2,'spread',1.);over(F,H_,own=True)
        for l in(B,F):squash(l,tk,0)
        settle(N,[B,F],.70,-.04,.98);return [P,B,F,N],[]
HW=rows(1.30,1.20,(-1.04,1.04,.34,1.02));CU=[(-.50,1.42),(.10,1.42),(.70,1.42)];HU=[(x,y,r) for x,y,r in [(a,b,.092) for a,b in CU]]+[(x,y,r) for x,y,r in rows(W3,1.92,(-1.12,1.12,.12,1.04)) if all(math.hypot(x-a,y-b)>.22 for a,b in CU)]
class S4:
    """the candle burns down, and it is still counting"""
    id='fcan';soft=(1.,.72,.95,1.2);cam=((.20,1.00),(.08,-.08),(.10,.16))
    def pose(s,t):
        a=on2(t);k=sum(a>=x for x in(V[15]+.80,SW[5]+.16,V[17]-.25));return '%.2f,%.2f'%((1.10,.98,.54,.40)[k],(.07,-.05,.08,-.06)[k])
    def state(s,t):
        a=on2(t)
        if a<SW[5]+.22:return ('back',q2(a%6.283),q2(rise(t,CUT[3]-.05,5)),q2(ss(V[15]+.9,V[15]+1.1,a)),q2(blink(a,V[15]+.7)),q2(turn(a,SW[5])[1] if a>SW[5] else 1.))
        p=arc(a,[(0,0.),(V[16]-.06,1.),(V[17]-.36,2.),(V[17]-.06,3.),(V[17]+.72,4.)],.16);return ('hat',q2(a%6.283),p,q2(ss(V[16],V[16]+.1,a)),q2(ss(V[17],V[17]+.1,a)),q2(ss(V[17]+.70,V[17]+.95,a)),q2(turn(a,SW[5])[1]))
    def draw(s,st):
        P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(-.10);w=st[1];u=.0066
        if st[0]=='back':                                                                   # on its back, the colander going round on its hooves
            _,_,r,y,e,tk=st;b=.03*math.sin(w*2);o=G7(F,.14,-1.58,u,1,(-196,72),-.74+.05*math.sin(w*2.2),1.02);H_=Sh(-.36)
            body7(o,[(-150,190),(-60,196),(70,200),(168,182)],[74,104+b*60,106+b*60,84],3,34,34,inner=False);kx=16*math.sin(w*5);tail7(o,(210,230),(280,270),(262,150+kx))
            leg7(o,(150,170),(214,20),(150,-70+kx*.5),(128,-150+kx),1.30,-1,5);leg7(o,(110,160),(20,10),(60,-70-kx*.5),(22,-150-kx),1.30,1,8);lang(o,'round',e,.3,.3,.05+.1*math.sin(w*3),-.12)
            c=(o.x+75*u,o.y+(510+330)*u);bowl(F,c,1.16,1.10,HK,a=.16*math.sin(w*5)+.0,up=1);arm7(G7(H_,o.x,o.y,u,1),(-60,150),(-34,20),(-62,-96+12*math.sin(w*9)),'point',-1.2+.12*math.sin(w*9),1.15,1.0);over(F,H_)
            for l in(F,):squash(l,tk,0)
            settle(N,[F],.60,-.30,1.15);return [P,B,F,N],[]
        _,_,p,c1,c2,yw,tk=st;K=lambda *v:float(np.interp(p,range(5),v));b=.012*math.sin(w*2.4);o=G7(B,-.16,-.60,u,1,(14,-20+b*100),.02+.05*math.sin(w*1.4),1.02)         # it wears the thing as a hat now
        body7(o,[(-20,60),(-30,160),(-10,290),(0,360)],[80,146,180,176],6,36,36);lang(o,'sad',.62+.38*(c1>0),.2,.25+.5*yw,-.78+.05*math.sin(w*3),-.62,tongue=1.);hc=(o.x+6*u,o.y+(510+20+62)*u);D=[(x,y) for x,y in CH]
        for sx,kn,ho,sd in((-90,(-230,280),(-150,400),5),(90,(236,280),(160,400),8)):leg7(o,(sx,330),kn,((kn[0]+ho[0])/2,kn[1]+80),ho,1.3,1 if sx>0 else -1,sd)
        bowl(F,hc,1.04,1.10,HH,(c1,c2),up=-1,a=.05*math.sin(w*1.4));H_=Sh(-.36);q=head_at(H_,0,0,u,-1);g=[(hc[0]+x,hc[1]+y) for x,y in D];tx=K(g[0][0]+.7,g[0][0]+.02,g[1][0]+.12,g[1][0]+.02,g[1][0]+.55);ty=K(g[0][1]+.3,g[0][1],g[1][1]+.32,g[1][1],g[1][1]+.45)
        reach(q,(.42,1.72),(1.76,2.72+.1*c1),(tx,ty),'point',.18,.95,1.12);over(F,H_)
        for l in(B,F,N):squash(l,tk,0)
        settle(N,[B],.86,-.20,1.15);return [P,B,F,N],[]
HK=rows(1.16,1.10,None);CH=[(-.36,.44),(.14,.44),(.62,.40)];HH=[(a,b,.088) for a,b in CH]+[h for h in rows(1.04,1.10,None) if all(math.hypot(h[0]-a,h[1]-b)>.20 for a,b in CH)]
def rooster(s,x,y,u,who,crow=0.,duck=0.,v=.985,f=1,T=None):
    """0 white: young and thin. 1 red: fat, a tail like a fan. 2 black: huge, long sickle feathers. crow: neck up, beak open. T: the layer its tail hangs on, thin enough for light"""
    o=G7(s,x,y,u,f);t_=G7(T or s,x,y,u,f);wd=(.88,1.12,1.06)[who];nk=-40*crow+40*duck;hx,hy=118+6*crow-6*duck,(-70,-84,-112)[who]-34*crow+56*duck;X=lambda P:[np.asarray(p,float)*[wd,1] for p in P]
    n,L_,sp=((6,132,1.3),(9,150,2.1),(8,196,1.5))[who]
    for i in range(n):
        a=-math.pi*.5-.18-sp*i/n*.8;r=L_*(.80+.25*math.sin(math.pi*(i+.5)/n));p=np.array([-92*wd,100.]);e=p+np.array([math.cos(a)*r,math.sin(a)*r]);m=p+np.array([math.cos(a+.55)*r*.75,math.sin(a+.55)*r*.75]);c=qb(tuple(p),tuple(m),tuple(e+[-18,30 if who==2 else 12]),24);W_=np.interp(np.linspace(0,1,24),[0,.5,.85,1],[8,(12,17,14)[who],(10,15,9)[who],1.5]);t_.s.thin(t_.m([ribbon(c,W_)]),.60) if T else t_.solid([ribbon(c,W_)],v);t_.open([ribbon(c[4:-3],1.8*np.sin(np.pi*np.linspace(.05,.95,17)))],.38)
    o.solid(X([C5([(-120,86),(-104,150),(-50,206),(20,222),(84,196),(118,140),(122,80),(96,40),(40,54),(-20,84),(-70,82)])]),v)
    c=cr(np.array([(66*wd,130),(96*wd,66),(104*wd,8+nk*.4),(hx,hy)],float),False,12);W_=np.linspace(62*wd,25,len(c));o.solid([ribbon(c,W_)],v)
    o.solid([lock(tuple(c[int(q*36)]+[k_*W_[int(q*36)]*.8,0]),tuple(c[int(q*36)]+[k_*(W_[int(q*36)]+10),20]),tuple(c[int(q*36)]+[k_*(W_[int(q*36)]+16+18*crow),52]),6.5) for q in np.linspace(.12,.92,7) for k_ in(-1,1)],v)
    t=-.62*crow+.24*duck;Hh=lambda P:[rot(np.asarray(p,float),t,np.zeros(2))+[hx,hy] for p in P];j=26*crow
    o.solid(Hh([ell(6,-4,34,31),C5([(28,-16),(56,-14-j*.2),(84,2-j*.3),(58,3-j*.1),(30,6)],5),C5([(26,4+j*.3),(52,8+j),(68,13+j*1.3),(48,17+j),(24,16+j*.4)],5),C5([(18,20),(30,30+j*.4),(28,58+j*.5),(14,62+j*.5),(6,40)])]),v)      # beak, wattle
    cb=((5,1.0),(5,.85),(6,1.0))[who];o.solid(Hh([C5([(-34+i*62/cb[0],-22),(-40+i*62/cb[0],-52*cb[1]-(6 if i in(1,2,3) else 0)),(-28+i*62/cb[0],-60*cb[1]-(8 if i in(1,2,3) else 0)),(-16+i*62/cb[0],-24)],5) for i in range(cb[0])]+[ell(-4,-24,34,14)]),v)
    o.s.hole(o.m(Hh([ell(12,-8,6.5,6.5*(1-.75*crow))])));o.open(Hh([st([(26,2+j*.2),(50,5+j*.5),(70,6+j*.7)],1.8),st([(-20,-34),(0,-40),(20,-34)],1.6)]),.5)
    o.open(X([ribbon(qb((-96,96),(-30,58),(16,104),20),2.2*np.sin(np.pi*np.linspace(.05,.95,20))),ribbon(qb((-60,186),(10,206),(70,176),20),2.0*np.sin(np.pi*np.linspace(.05,.95,20)))]),.36)
    o.solid([np.array([(-26,206),(30,206),(22,290),(-18,290)]),C5([(-60,312),(-46,278),(0,270),(50,278),(64,312)])],v);o.open([st([(-46,292),(0,286),(50,292)],2.)],.40);return o
FEET=((-1.16,.34),(.08,.36),(1.32,.38))
class S5:
    """three roosters, and what the third one does"""
    id='froos';soft=(1.,.72,.92,1.2);cam=((.20,1.00),(-.06,.06),(.10,.16))
    def pose(s,t):
        a=on2(t);return ','.join('%.2f'%(round(.16*max(0,math.sin(math.pi*min(1,max(0,a-c)/.30))),2)) for c in(CROW[0],CROW[1],CROW[2] if a<SW[6] else CROW[3]))+',%.2f'%ss(SW[6]+.02,SW[6]+.30,a)
    def dawn(s,t):
        if t<SUN-.02:return None
        e=float(np.interp(t,[SUN,SUN+1.5],[2.9,-3.6]));return round(e,3)
    def state(s,t):
        a=on2(t)
        if a<SW[6]+.22:
            g=lambda c,d=1.05:q2(ss(c-.10,c+.10,a)*(1-ss(c+d,c+d+.2,a)));return ('row',q2(rise(t,CUT[4]-.05,5)),g(CROW[0],.62),g(CROW[1],.62),g(CROW[2],.95),q2(turn(a,SW[6])[1] if a>SW[6] else 1.))
        return ('gone',q2(a%6.283),q2((.22*ss(V[22]+.52,V[22]+.72,a)+.78*ss(CROW[3]-.10,CROW[3]+.08,a))*(1-.35*ss(GONE+.9,GONE+1.3,a))),q2(ss(CROW[3]+.02,CROW[3]+.16,a)),q2(ss(SUN+.35,SUN+1.0,a)),q2(ss(SUN+.55,SUN+1.2,a)),q2(ss(SUN+.75,SUN+1.4,a)),q2(turn(a,SW[6])[1]))
    def draw(s,st):
        P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(-.10);u=.0062
        if st[0]=='row':
            _,r,*c,tk=st;an=max(c);L_=[Sh(-.36),Sh(-.36),Sh(-.36)];u*=.88
            for i in(2,1,0):k=1+.10*c[i];rooster(L_[i],RX[i],-.80-.05*c[i]-.06*(an>c[i])*an,u*(.96,1.0,1.20)[i]*k,i,c[i],.8*an*(c[i]<an),(.93,.96,.99)[i],1,P)
            for l in L_[::-1]:over(F,l,.014,.34)
            squash(F,tk,0);squash(P,tk,0)
            for i in range(3):settle(N,[F],.52,*FEET[i],lo=RX[i]-.40,hi=RX[i]+.40)
            return [P,B,F,N],[]
        _,w,cr_,sc,g1,g2,g3,tk=st;rooster(F,.94,-1.10,.0092,2,cr_,0.,.99,-1,P);jig=.05*math.sin(w*16)*sc
        def sink(l,g,x0,x1):                                                                # whatever is left of it runs down into the crack where the wall meets the table
            if g<=0:return
            k=PX*SS;y=int((TOP-.02)*k);M=np.float32([[1,0,0],[0,1/max(1-g,.03),y-y/max(1-g,.03)]]);l.a=cv2.warpAffine(l.a,M,(l.a.shape[1],l.a.shape[0]),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
        A1,A2,A3=Sh(-.84),Sh(-.84),Sh(-.84)
        for l,who,x,y,z,f,g,k in((A1,'lang',-1.40,3.06,.0052,1,g1,0),(A2,'lite',-.58,1.80,.0048,1,g2,1),(A3,'rund',-1.44,.98,.0048,1,g3,2)):
            o=trio(l,x+jig*(1 if k%2 else -1),y+.04*abs(math.sin(w*9+k))*sc,who,z,f,'wide' if sc>.3 else 'round',1.,mouth=.8*sc,look=.3 if f>0 else -.5,ear=.3*sc*math.sin(w*13+k));neck(o,(-10,70),(-20,230),(0,560),((44,60,66),(36,50,54),(90,120,120))[k])
            if sc>.3 and k<2:arm7(o,(-30,120),(-120,60+10*math.sin(w*17)),(-150,-70),'spread',-1.7,1.1,1.);arm7(o,(40,120),(130,60-10*math.sin(w*17)),(170,-60),'spread',-1.3,1.1,1.,seed=9)
            sink(l,g,x,x)
        onto(B,A1);over(B,A2,.020,.42,True);over(B,A3,.020,.42,True)
        squash(F,tk,0);squash(B,tk,0);settle(N,[F],.56,*FEET[2]);return [P,B,F,N],[]
CLAW=EYE+1.18;GHOST=[(V[23]+.45,V[23]+.92,V[23]+1.55),(V[23]+1.95,V[23]+2.42,V[23]+3.05),(V[23]+3.50,V[23]+4.28,V[24]-.45),(V[24]+.02,V[24]+.50,99.)]
def ghost(a,k):
    """nobody is there, and the holes still go dark: one, two, and back to the start"""
    return max(ss(g[k],g[k]+.10,a)*(1-ss(g[2]+.12*k,g[2]+.12*k+.12,a)) for g in GHOST)
class S6:
    """the morning after"""
    id='fcol';soft=(1.,.72,.95,1.25);cam=((1.15,.30),(.10,-.06),(.16,.20))
    def pose(s,t):return '-1.13,-.04,.10,0,1.32,1'
    def dawn(s,t):return -9.
    def state(s,t):
        a=on2(t);o=ss(EYE,EYE+.10,a);return ('end',q2(turn(a,SW[7])[1] if a>SW[7] else 1.),q2(ghost(a,0)),q2(ghost(a,1)),q2(o*blink(a,EYE+.62,EYE+.80,EYE+1.6)),q2(ss(EYE+.95,EYE+1.05,a)),q2(ss(EYE+.2,EYE+.35,a)),int(a>CLAW)+int(a>CLAW+.14),int(a>CLAW+.22)+int(a>CLAW+.36),round(1-float(ss(0,1,step(a,COME,10))),3),0.)
    def draw(s,st):
        _,tk,c1,c2,e,lk,gr,h1,h2,_,_=st;P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(-.10);r=3.42;k=1.08;bowl(F,(0,r),W3*k,D3*1.16,HE6,(c1,c2));x,y=CE[2]
        if e>0 or gr>0:                                                                     # the third one opens wider than a hole should, and looks at you
            R=.092+.115*gr;Y=r-y;F.solid([ell(x,Y,R*1.5,R*1.4)]);F.hole([ell(x,Y,R*1.12,max(R*e,.004))]);F.solid([ell(x+(-.03-.05*lk)*1.,Y-.02-.02*lk,R*.42,R*.50)],1.);F.open([ell(x-.035,Y+.03,R*.12,R*.12)],1.) if e>.5 else None
            F.open([ribbon(cr(np.array([(x-R*1.5,Y+R*.5),(x,Y+R*1.45),(x+R*1.5,Y+R*.5)]),False,8),.010*np.sin(np.pi*np.linspace(.05,.95,17)))],.45)
        H_=Sh(-.36)
        for h,x_,f in((h1,-1.12,1),(h2,1.34,-1)):                                            # first the fingers come up behind the rim, then they hook over it
            if h==1:hand7(head_at(B,x_,r+.02,.0060,f),(0,0),-1.45,'spread',1.)
            if h==2:hand7(head_at(H_,x_,r+.12,.0062,f),(0,0),1.5,'claw',1.)
        cutat(r-.02,B);over(F,H_,own=True)
        squash(F,tk,0);settle(N,[F],.92,-.04,.62);return [P,B,F,N],[]
CE=[(-.84,.56),(.0,.56),(.84,.56)];HE6=[(a,b,.098) for a,b in CE]+[h for h in rows(W3*1.08,D3*1.16,(-1.26,1.26,1.04,2.06)) if all(math.hypot(h[0]-a,h[1]-b)>.26 for a,b in CE)]
YOU=[(0,-.50),(.21,-.47),(.37,-.36),(.46,-.16),(.485,.08),(.49,.22),(.535,.28),(.54,.42),(.49,.54),(.455,.60),(.40,.80),(.30,.98),(.27,1.14),(.31,1.30),(.62,1.44),(1.08,1.58),(1.48,1.80),(1.74,2.2),(1.90,3.0),(2.02,6.2)]
def you(LP,key=0.,dz=0.,k=.62,z0=1.02,zc=5.2,x0=.10):
    """the viewer comes to pick it up. They have no keyhole: this one is a monster story"""
    import studio
    px=200;xo,zf=-3.2,-1.6;w,h=int(6.4*px),int(7.0*px);Q=np.array(YOU+[(-x,y) for x,y in YOU[:0:-1]],float);Q[:,1]=(Q[:,1]+.50)*k+z0;Q[:,0]*=.62;T=np.zeros((h*2,w*2),np.uint8);s=cr([tuple(q) for q in Q],n=10)
    cv2.fillPoly(T,[np.round(np.stack([(s[:,0]+x0-xo)*px*2,(s[:,1]+dz-zf)*px*2],1)*16).astype(np.int32)],255,cv2.LINE_AA,4);return [studio.bend(cv2.resize(T,(w,h),interpolation=cv2.INTER_AREA),LP,px,xo,zf,zc),None]
SC=[S1(),S2(),S3(),S4(),S5(),S6()];VER={}
LOOK=[1.4,3.2,6.2,8.2,9.8,11.4,13.0,14.6,17.2,18.9]
if __name__=='__main__':
    if sys.argv[1]=='lines':
        for i,(a,b,l) in enumerate(zip(VV,EE,LN)):print(i,round(a,2),round(b,2),l[0])
        print('cuts',[round(c,2) for c in CUT],'swings',[round(c,2) for c in SW])
    else:r=Reel(globals(),'b7',light=LIGHT,cam=MID,you=you);r.main()

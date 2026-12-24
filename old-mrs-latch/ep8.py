"""Episode 8, The house. Six scenes: the door, no letterbox, steam, two fronts, the ball, the door today.
python3 ep8.py stills 432 [times] | scene 1080 n | clock"""
import sys;sys.path.insert(0,'voice')
from reel6 import *
from cast8 import *
from goblin7 import *
from chess6 import P3,P1,step,pop,nods,turn,arc,rise,_warp
from spy6 import settle,fit,glyph
from rock6 import squash,blink
from ep7 import over
def halo(D,F,g,w=.02,v=.9):
    """g stands in front of a dark wall D: a thin line of light runs round it, and its own lines stay clear"""
    k=2*int(w*PX*SS)+1;m=cv2.GaussianBlur(cv2.dilate(g.a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))),(0,0),1.6);D.a*=1-v*np.clip(m-g.a,0,1)*(D.a>.3);f=np.zeros(g.a.shape,np.uint8);C,_=cv2.findContours((g.a>.35).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);cv2.drawContours(f,C,-1,1,-1);D.a*=1-f;F.a*=1-f;F.a*=1-v*np.clip(m-g.a,0,1)*(F.a>.3)*(1-f);onto(F,g)
from mixlib import layout
# ---------------------------------------------------------------- the clock
LN=[('Nobody has ever answered this door.','v8a',3.48,6.32,.15),('It stands in a rich street in London.','v8a',7.12,9.56,.95),('The balcony matches.','v8a',10.45,11.73,.85),('The columns match.','v8a',12.33,13.77,.70),('But the windows are only paint.','v8a',14.45,16.61,.95),
('There is no letterbox,','v8a',17.29,18.73,1.10),('because there is no house.','v8a',19.27,20.92,.60),('It is a wall,','v8b2',4.48,5.67,1.00),('five feet thick.','v8b2',6.40,7.72,.70),('Behind it is a hole,','v8b2',8.84,10.65,.95),('with a railway in it.','v8b2',11.53,12.86,.80),
('In the eighteen sixties,','v8b2',14.20,15.71,1.10),('the underground trains ran on steam.','v8b2',16.20,18.55,.55),('They needed a place to let the smoke out.','v8b2',19.30,21.64,1.00),
('So the railway knocked down two houses,','v8b2',22.66,25.04,1.10),('and put back only the fronts.','v8b2',25.61,27.91,1.05),
('They say that in the nineteen thirties, somebody sold tickets to a ball here.','v8c',4.26,9.88,1.20),('Ten guineas each.','v8c',11.04,12.40,1.00),('The guests came in evening dress,','v8c',13.78,16.16,1.10),('and they knocked.','v8c',16.60,17.59,.60),('And they knocked.','v8c',18.93,19.71,1.45),
('The trains are electric now.','v8c',20.80,22.40,1.25),('The door is still there.','v8c',23.71,24.96,1.15),('People still send it pizza.','v8c',26.26,27.63,1.35)]
V,E=layout(LN);END=round((E[23]+2.3)*24)/24
CUT=[0,V[5]-.52,V[11]-.62,V[14]-.55,V[16]-.62,V[21]-.62,END]
SW=[E[0]+.12,V[4]-.40,V[7]-.40,V[9]-.44,V[13]-.40,V[15]-.42,V[17]-.40,V[18]-.42,V[20]-.62,V[22]-.44]         # ten swings, each one shows something else
SWS=[(SW[0],SW[1]),(SW[2],SW[3]),(SW[4],),(SW[5],),(SW[6],SW[7],SW[8]),(SW[9],)]
RUN=V[4]+.86;TURN=V[6]+.20;HIT=V[14]+1.36;UP=SW[5]+.02;FAN=V[16]+3.30;JOLT=V[20]+1.02;LAND=[V[23]+.36,V[23]+.66,V[23]+1.02];COME=V[22]+.75;KNOCK=E[23]+.50
LIGHT={};snap=(-1.2,1.2)
def lx(t):
    i=min(len(SWS)-1,int(np.searchsorted(CUT,t+1e-6,'right'))-1);s=-1.2 if sum(len(x) for x in SWS[:i])%2==0 else 1.2;v=s
    for k in SWS[i]:
        if t>k-.3:v=lamp(t,k,s,-s)
        s=-s
    return v
q2=lambda t:round(float(t),2);sk=st
# ---------------------------------------------------------------- her words
MAN=dict(x=-.50,y=1.52,w=1.50,z=.27);MID_=dict(x=.0,y=3.02,w=1.42,z=.27);WAL=dict(x=.62,y=1.28,w=1.80,z=.27);POS=dict(x=-.64,y=1.66,w=1.50,z=.27);BRK=dict(x=.0,y=1.60,w=2.2,z=.31);TUN=dict(x=.0,y=2.36,w=1.66,z=.30);BOI=dict(x=.0,y=2.32,w=1.40,z=.27);BCK=dict(x=.13,y=3.02,w=1.50,z=.26);SMO=dict(x=.02,y=2.76,w=2.1,z=.30)
NAV=dict(x=-.74,y=1.58,w=1.46,z=.26);FRO=dict(x=.0,y=2.56,w=2.5,z=.32);SEL=dict(x=-.66,y=1.40,w=1.46,z=.255);HAT=dict(x=.0,y=1.86,w=1.50,z=.30);GUE=dict(x=-.30,y=1.16,w=2.5,z=.31);TUB=dict(x=.0,y=1.50,w=2.9,z=.33);DOO=dict(x=.0,y=2.24,w=1.32,z=.31)
PG=[(fit(['Nobody has','ever answered','this door.'],**MAN),-1,SW[0]+.04),(fit(['It stands in','a rich street','in London.'],**MID_),V[1]-.06,V[2]-.12),(fit(['The balcony','matches.'],**MID_),V[2]-.06,V[3]-.12),(fit(['The columns','match.'],**MID_),V[3]-.06,SW[1]+.04),(fit(['But the windows','are only paint.'],**WAL),V[4]-.06,99),
 (fit(['There is no','letterbox,'],**POS),V[5]-.06,V[6]-.12),(fit(['because there','is no house.'],**POS),V[6]-.06,SW[2]+.04),(fit(['It is a wall,'],**BRK),V[7]-.06,V[8]-.12),(fit(['five feet','thick.'],**BRK),V[8]-.06,SW[3]+.04),(fit(['Behind it is','a hole,'],**TUN),V[9]-.06,V[10]-.40),(fit(['with a railway','in it.'],**BOI),V[10]-.06,99),
 (fit(['In the 1860s,'],**BCK),V[11]-.06,V[12]-.12),(fit(['the underground','trains ran','on steam.'],**BCK),V[12]-.06,SW[4]+.04),(fit(['They needed','a place to let','the smoke out.'],**SMO),V[13]-.06,99),
 (fit(['So the railway','knocked down','two houses,'],**NAV),V[14]-.06,SW[5]+.04),(fit(['and put back','only the fronts.'],**FRO),V[15]-.06,99),
 (fit(['They say that','in the 1930s,'],**SEL),V[16]-.06,V[16]+2.36),(fit(['somebody','sold tickets'],**SEL),V[16]+2.42,V[16]+4.36),(fit(['to a ball','here.'],**SEL),V[16]+4.42,SW[6]+.04),(fit(['Ten guineas','each.'],**HAT),V[17]-.06,SW[7]+.04),(fit(['The guests came','in evening dress,'],**GUE),V[18]-.06,V[19]-.12),(fit(['and they knocked.'],**GUE),V[19]-.06,SW[8]+.04),(fit(['And they knocked.'],**GUE),V[20]-.06,99),
 (fit(['The trains are','electric now.'],**TUB),V[21]-.06,SW[9]+.02),(fit(['The door','is still','there.'],**DOO),V[22]-.06,V[23]-.20),(fit(['People still','send it','pizza.'],**DOO),V[23]-.06,99)]
def page(t):
    o=np.zeros((H,W),np.uint8)
    for l,a,b in PG:
        c=(CUT+[END])[np.searchsorted(CUT,max(a,0)+.2,'right')]
        if a-1e-6<=t<min(b,c):o=np.maximum(o,say(l,t,a,b))
    return o
# ---------------------------------------------------------------- houses, doors, walls
def pane8(s,x,y,w,h,v,bars=2,sill=True,arch=False,back=.985):
    """a sash window. v: how much light is in it"""
    s.open([B8(x-w/2,x+w/2,y,y+h)]+([np.vstack([[(x-w/2,y+h)],np.stack([x-w/2*np.cos(np.linspace(0,math.pi,16)),y+h+w*.18*np.sin(np.linspace(0,math.pi,16))],1)])] if arch else []),v)
    b=.016 if w<.4 else .030;s.solid([B8(x-b*.5,x+b*.5,y,y+h+(w*.18 if arch else 0)),B8(x-w/2,x+w/2,y+h*.5-b*.7,y+h*.5+b*.7)]+([B8(x-w/2,x+w/2,y+h*q-b*.35,y+h*q+b*.35) for q in(.25,.75)] if bars>2 else []),back)
    if sill:s.open([hl(x-w*.66,x+w*.66,y-.045,.008),hl(x-w*.66,x+w*.66,y+h+(w*.18 if arch else 0)+.05,.008)],.42)
def terrace(s,lit,bal=0.,col=0.,top=4.42):
    """three houses in one white row. The middle one has no light in it"""
    s.solid([B8(-2.6,2.6,.30,top)],.985);s.solid([B8(-2.7,2.7,top-.04,top+.10),B8(-2.6,2.6,top+.08,top+.26)]);s.open([hl(-2.5,2.5,top-.05,.009),hl(-2.5,2.5,top+.10,.008)],.42);s.open([B8(x,x+.045,top-.13,top-.075) for x in np.arange(-2.4,2.4,.10)],.36)
    for m in(-.82,.82):s.open([vl(m+q,.42,top-.15,.008) for q in(-.022,.022)],.40);s.solid([B8(m-.20,m+.20,top+.2,top+.62)]+[C_([(m+q-.045,top+.6),(m+q-.055,top+.80),(m+q+.055,top+.80),(m+q+.045,top+.6)]) for q in(-.12,.0,.12)])
    for hx,l in((-1.64,lit),(0.,0.),(1.64,lit)):
        for q in(-.50,0.,.50):
            v=.92*l;pane8(s,hx+q,3.62,.27,.50,max(v,.0),2) if v>0 else s.open([ribbon(np.array([(hx+q-.135,3.62),(hx+q+.135,3.62),(hx+q+.135,4.12),(hx+q-.135,4.12),(hx+q-.135,3.62)]),np.full(5,.007)),vl(hx+q,3.62,4.12,.006),hl(hx+q-.13,hx+q+.13,3.87,.006)],.40)
            if l>0:pane8(s,hx+q,2.42,.30,.78,v,2,True,True)
        if hx:
            s.solid([B8(hx-.50-.13,hx-.50-.06,2.42,3.24),B8(hx-.50+.06,hx-.50+.13,2.42,3.24)]);x=hx+(.0 if hx<0 else 0.);s.solid([ell(x-.02,2.62,.085,.13),ell(x-.02,2.79,.055,.060),np.array([(x-.065,2.81),(x-.058,2.89),(x-.025,2.84)]),np.array([(x+.025,2.81),(x+.018,2.89),(x-.012,2.84)]),limb([(x+.05,2.52),(x+.11,2.55),(x+.10,2.66)],[.018,.015,.008])]) if hx<0 else s.solid([limb([(hx+.5,2.42),(hx+.5,2.60)],[.055,.065]),*[leaf(hx+.5,2.58,.30,.045,a) for a in(.7,1.2,1.57,1.95,2.45)]])                    # a curtain, a cat, a plant
    # the balcony goes right across all three, and so does the row of columns
    s.solid([B8(-2.6,2.6,1.86,2.26)]);s.open([hl(-2.5,2.5,2.245,.010),hl(-2.5,2.5,1.865,.010)],.44)
    if bal>0:
        X=np.arange(-1.92,1.95,.105);n=int(bal*len(X)+.5);s.open([C_([(x-.028,1.93),(x-.018,2.06),(x-.030,2.18),(x+.030,2.18),(x+.018,2.06),(x+.028,1.93)]) for x in X[:n]],.80)
    for hx in(-1.64,0.,1.64):
        s.solid([B8(hx-.66,hx+.06,1.62,1.88)]);s.open([hl(hx-.64,hx+.04,1.70,.008)],.4)
        if col<=0:s.open([vl(hx-.58,.46,1.60,.006),vl(hx-.02,.46,1.60,.006)],.34)
        else:
            for q in(-.54,-.06):
                e=.46+1.14*col;s.open([B8(hx+q-.105,hx+q-.085,.46,e),B8(hx+q+.085,hx+q+.105,.46,e)],.88);s.open([vl(hx+q+k,.50,e-.03,.010) for k in(-.045,0.,.045)],.62)
                if col>.95:s.open([C_([(hx+q-.12,1.50),(hx+q-.10,1.585),(hx+q+.10,1.585),(hx+q+.12,1.50)])],.55)
        s.open([ribbon(np.array([(hx-.42,.46),(hx-.42,1.42),(hx-.18,1.42),(hx-.18,.46)]),np.full(4,.007)),B8(hx-.385,hx-.215,1.02,1.34),B8(hx-.385,hx-.215,.58,.94)],.26 if hx else .20)
        if hx:pane8(s,hx+.42,.72,.36,.72,.92*lit,2)
def door8(s,x,y0,w,h,v=.985,fan=1.,panels=True):
    """a big front door: two leaves, six panels, a fanlight. No handle, no number, no letterbox: the real one has none either"""
    s.solid([B8(x-w/2-.20,x+w/2+.20,y0,y0+h+.12),B8(x-w/2-.30,x+w/2+.30,y0+h+.10,y0+h+.26)],v);s.open([ribbon(np.array([(x-w/2,y0+.02),(x-w/2,y0+h),(x+w/2,y0+h),(x+w/2,y0+.02)]),np.full(4,.010)),hl(x-w/2-.26,x+w/2+.26,y0+h+.12,.010),vl(x-w/2-.10,y0+.05,y0+h+.05,.008),vl(x+w/2+.10,y0+.05,y0+h+.05,.008)],.46)
    if panels:
        for q in(-1,1):
            for a,b in((.06,.30),(.36,.66),(.72,.94)):
                g=.055;c=x+q*w*.25;hw=w*.25-.075;s.open([ribbon(np.array([(c-hw,y0+h*a),(c+hw,y0+h*a),(c+hw,y0+h*b),(c-hw,y0+h*b),(c-hw,y0+h*a)]),np.full(5,.008)),ribbon(np.array([(c-hw+g,y0+h*b-g),(c-hw+g,y0+h*a+g),(c+hw-g,y0+h*a+g)]),np.full(3,.006))],.42)
        s.open([vl(x,y0+.03,y0+h-.02,.007)],.42)
def C_(p):return cr([tuple(q) for q in p],n=8)
def bricks(s,x0,x1,y0,y1,seed=2,v=.36,free=None,h=.155,l=.40):
    r=np.random.RandomState(seed);o=[]
    for j,y in enumerate(np.arange(y0+h,y1-.02,h)):
        if not(free and free[2]<y<free[3]):o.append(hl(x0+.03,x1-.03,y,.006))
        else:o+=[hl(x0+.03,free[0],y,.006),hl(free[1],x1-.03,y,.006)]
        for x in np.arange(x0+(l*.5 if j%2 else l),x1-.05,l):
            q=x+.02*(r.rand()-.5)
            if not(free and free[0]<q<free[1] and free[2]-h<y-h*.5<free[3]+h*.5):o.append(vl(q,y-h+.02,y-.02,.006))
    s.open(o,v)
def smoke8(s,x,y,r,v,seed,n=7):
    q=np.random.RandomState(seed);t=np.linspace(0,2*np.pi,80)[:-1];R=r*(1+sum(.06*q.rand()*np.sin(k*t+q.rand()*6.3) for k in range(3,9)));s.thin([np.stack([x+R*np.cos(t),y+R*np.sin(t)*.92],1)],v)
def curl8(s,x,y,r,a=0.,v=.34):t=np.linspace(0,4.6,40);s.open([ribbon(np.stack([x+r*(1-t/6.2)*np.cos(t+a),y+r*(1-t/6.2)*np.sin(t+a)*.9],1),.013*np.sin(np.pi*np.linspace(.06,.94,40)))],v)
def loco(s,cx,cy,k,lampv=1.,free=True,w=0.):
    """the front of a steam engine, coming straight at you"""
    T=lambda P:[np.asarray(p,float)*k+[cx,cy] for p in P];g=s;R=.98
    g.solid(T([ell(0,0,R,R,0,110),B8(-1.30,1.30,-1.20,-.80),C_([(-1.34,-.92),(-1.34,.04),(-1.28,.14),(-.80,.14),(-.70,-.12),(-.70,-.92)]),C_([(1.34,-.92),(1.34,.04),(1.28,.14),(.80,.14),(.70,-.12),(.70,-.92)]),np.array([(-.26,.86),(.26,.86),(.20,1.10),(.185,1.50),(.27,1.62),(.29,1.70),(-.29,1.70),(-.27,1.62),(-.185,1.50),(-.20,1.10)])]+[ell(q*.86,-.98,.25,.25,0,50) for q in(-1,1)]+[limb([(0,-1.02),(0,-1.16),(.05,-1.26),(.12,-1.20)],[.035,.035,.030,.02])]))
    g.open(T([ringl(q*.86,-.98,.19,.008,50) for q in(-1,1)]),.40);g.open(T([ell(q*.86-.04,-.94,.05,.05) for q in(-1,1)]),.30);g.open(T([ringl(0,0,.86,.010,110)]),.42);g.open(T([ell(.925*math.cos(a),.925*math.sin(a),.014,.014,0,12) for a in np.linspace(0,2*np.pi,45)[:-1]]),.45)
    g.open(T([ribbon(np.stack([q*np.linspace(.76,1.26,8),np.full(8,.04)],1),np.full(8,.007)) for q in(-1,1)]+[ribbon(np.stack([np.linspace(-1.24,1.24,20),np.full(20,-.86)],1),np.full(20,.006))]),.36);g.open(T([ell(q*(.80+.09*i),.09,.011,.011,0,10) for q in(-1,1) for i in range(6)]),.40)
    g.solid(T([B8(-.085,.085,.92,1.12),C_([(-.10,1.10),(-.04,1.20),(.04,1.20),(.10,1.10)])]));g.hole(T([ell(0,1.03,.058*(1+.6*(1-k)),.058*(1+.6*(1-k)))])) if lampv>0 else None
    if free:g.open(T([ringl(0,.62-.0,.10,.008,30),ribbon(np.array([(-.16,.56),(.16,.68)]),np.full(2,.012))]),.44)
# ---------------------------------------------------------------- scene 1
class S1:
    """the door, the street, the paint"""
    id='fdoor';soft=(1.,.72,.92,1.25);cam=((.20,1.05),(-.12,.10),(.08,.16))
    def pose(s,t):a=on2(t);return '%.2f'%(ss(RUN,RUN+1.3,a)*1.)
    def state(s,t):
        a=on2(t)
        if a<SW[0]+.22:
            k=sum(.10*math.exp(-((a-c)/.055)**2) for c in(.30,.62,2.30));return ('door',q2(ss(.80,2.05,a)),q2(ss(1.05,2.35,a)),q2(k),q2(np.clip((a-1.55)/.42,0,1)),q2(.05*ss(1.0,1.6,a)+nods(a,2.42,.05,.5)),int(a>1.6)+int(a>2.05)+int(a>2.5),q2(turn(a,SW[0])[1] if a>SW[0] else 1.))
        if a<SW[1]+.22:
            w=ss(V[2]-.30,V[2]+.25,a);return ('street',q2(ss(SW[0]+.15,V[1]+.50,a)+w),q2(ss(V[1]+1.00,V[1]+1.30,a)*(1-ss(V[1]+2.05,V[1]+2.3,a))),q2(np.clip((a-V[2]-.05)/.75,0,1)),q2(np.clip((a-V[3]-.10)/.70,0,1)),q2(ss(V[2]+.70,V[2]+1.10,a)),q2(ss(V[2]+1.45,V[2]+1.70,a)*(1-ss(V[3]+.95,V[3]+1.15,a))),q2(a%6.283),q2(turn(a,SW[0])[1] if a<SW[0]+.45 else turn(a,SW[1])[1] if a>SW[1] else 1.))
        return ('paint',q2(np.clip((a-SW[1]-.20)/.75,0,1)),q2(ss(RUN,RUN+1.3,a)),q2(np.clip((a-V[4]-1.10)/.30,0,1)),q2(np.clip((a-V[4]-1.40)/.9,0,1)),q2(ss(V[4]+1.0,V[4]+1.2,a)),q2(turn(a,SW[1])[1]))
    def draw(s,st):
        P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(-.10)
        if st[0]=='door':
            _,bd,wl,kn,bi,nd,lost,tk=st;door8(P,1.60,.36,1.00,3.05);P.solid([B8(.72,2.6,.30,.50),B8(.60,2.6,.24,.38)]);P.open([hl(.74,1.95,.485,.009)],.4)
            u=.0074;x=-.50;y=-.34;o=caller8(F,x,y,u,1,.03+nd,bd);K=Sh(-.36);k=On(K,x,y,u,1);sleeve5(k,(66,186),(128,262),(172+60*kn,206-70*kn),(34,28,17));hand5(k,(176+60*kn,199-70*kn),-1.05+1.2*kn,'hold',1.12);halo(P,F,K,.016,.7)
            b=Sh(-.36);k=On(b,x,y,u,1);sleeve5(k,(-96,196),(-150,300),(-112,350),(33,28,17));bunch8(b,-1.33,.92+.70,1.02,-.42,wl,lost);hand5(k,(-112,352),2.6,'hold',1.12);over(F,b,.016,.40)
            r=np.random.RandomState(4)
            for i in range(lost*3):F.thin([ell(-1.62+.17*i,.52+.05*r.rand(),.085,.036,r.rand()*2-1)],.85)
            if bi>0:e=1-bi;top=y+(510+135)*u;pigeon8(F,x+.06+1.0*e,top+.045+.9*e*e,.76,-1,0. if bi>.98 else math.sin(bi*22),nd*8)
            squash(F,tk,0);squash(P,tk,0);settle(N,[F],.52,-.30,.72,lo=-2.4,hi=.62);return [P,B,F,N],[]
        if st[0]=='street':
            _,go,tip,bal,col,la,wa,w,tk=st;terrace(P,1.,bal,col)
            if la>0:g=Sh(-.36);belle8(g,-1.36,1.42-.80*(1-la),.0036,1,.10*wa,wa,w);cutat(2.25,g);halo(P,F,g,.016)
            e=min(go,1.);z=max(0.,go-1.);G=Sh(-.36);R_=Sh(-.36);b=.03*abs(math.sin(go*13))
            if go<1.98:
                xn=-1.42-1.3*(1-e)+4.4*z;xg=1.36+1.1*(1-e)-4.4*z;pram8(R_,xn+.98,.33,.86,go*3.,1,1. if .1<tip or e>.95 else 0.);nurse8(G,xn,-.62+b,.0050,1,.04*tip);dandy8(G,xg,-.52+b,.0052,-1,.10*tip,tip);halo(P,F,G);halo(P,F,R_)
            [squash(l,tk,0) for l in(F,P)]
            P.solid([B8(-2.6,2.6,.30,.46)]);settle(N,[F,P],.53,-.30,1.02);return [P,B,F,N],[]
        _,pt,dr,fl,sl,ta,tk=st
        F.solid([B8(-.40,2.7,.34,4.62),B8(-.50,2.7,4.55,4.72)],.985);F.open([hl(-.44,2.4,4.56,.009),vl(-.34,.40,4.5,.008)],.42);F.open([B8(q,q+.055,4.42,4.50) for q in np.arange(-.28,2.1,.12)],.34)
        wx,wy,ww,wh=.56,2.14,1.14,1.98;m=Sh(-.36);nb=[1,1,1,1,1,1]                               # the window is only a drawing: pale paint on a wall
        A=B8(wx-ww/2,wx+ww/2,wy,wy+wh);F.open([A],.52);bars=[B8(wx-.028,wx+.028,wy,wy+wh),B8(wx-ww/2,wx+ww/2,wy+wh*.5-.034,wy+wh*.5+.034),B8(wx-ww/2,wx+ww/2,wy+wh*.25-.02,wy+wh*.25+.02),B8(wx-ww/2,wx+ww/2,wy+wh*.75-.02,wy+wh*.75+.02)];done=pt*len(bars)
        for i,b in enumerate(bars):
            q=float(np.clip(done-i,0,1))
            if q>0:b=b.copy();(b.__setitem__((slice(None),1),b[:,1].max()-(b[:,1].max()-b[:,1])*q) if i==0 else b.__setitem__((slice(None),0),b[:,0].min()+(b[:,0]-b[:,0].min())*q));F.solid([b],.985)
        F.open([ribbon(np.vstack([A,A[:1]]),np.full(5,.014)),hl(wx-ww*.62,wx+ww*.62,wy-.07,.018),hl(wx-ww*.62,wx+ww*.62,wy+wh+.09,.014)],.60);F.open([sk([(wx-.40+q*.55,wy+1.10+.0),(wx-.24+q*.55,wy+1.34),(wx-.12+q*.55,wy+1.46)],.022) for q in(0,1)],.6)
        if dr>0:
            r=np.random.RandomState(6)
            for i in range(17):
                X=wx-ww/2+.04+i*(ww-.08)/16;l=dr*(.10+.62*r.rand()**2);w_=.013+.012*r.rand();F.open([limb([(X,wy+.02),(X,wy-l*.6),(X,wy-l)],[w_,w_*.8,w_*1.25]),ell(X,wy-l,w_*1.5,w_*2.)],.62)
            for i in range(9):X=wx-ww/2+.09+i*(ww-.18)/8;l=dr*(.12+.35*r.rand());F.solid([limb([(X,wy+wh*.47),(X,wy+wh*.47-l*.6),(X,wy+wh*.47-l)],[.018,.012,.017])],.95)
        if fl>0:                                                                              # the pigeon believed it
            g=Sh(-.36);h_=1-sl;px=wx+.30+(1.05)*(1-fl);py=3.36+.55*(1-fl)-1.05*sl**1.6;pigeon8(g,px,py,.74,-1,math.sin(fl*20) if fl<1 else .55+.3*math.sin(sl*14),0.,0. if fl<1 else .55*(1-.4*sl));over(F,g,.018,.85)
        # the painter and his ladder
        for q in(-.94,-.60):F.solid([limb([(q-.42,.36),(q-.10,2.3),(q+.18,4.05)],[.034,.034,.034])])
        F.solid([limb([(-1.36+.32*j/9*1.68,.62+j*.36),(-.98+.32*j/9*1.68,.62+j*.36)],[.026,.026]) for j in range(9)])
        o=Sh(-.36);u=.0068;x,y=-1.16,.02;T=[(wx-.02,wy+wh*(1-done)) if done<1 else (wx-ww/2+ww*(done%1 if done<4 else 1.),wy+wh*{1:.5,2:.25,3:.75}.get(min(3,int(done)),.75))][0];tx=min(T[0],.30) if done<4 else -.16;ty=T[1] if done<4 else 2.7
        painter8(o,x,y,u,1,-.05-.10*ta,((tx-x)/u,510-(ty-y)/u),ta);over(F,o,.018,.8,False);squash(F,tk,0);settle(N,[F],.52,-.30,1.02,lo=-.38,hi=9);return [P,B,F,N],[]
# ---------------------------------------------------------------- scene 2
class S2:
    """no letterbox, no house: a wall, and a hole behind it"""
    id='fside';soft=(1.,.72,.92,1.25);cam=((.20,1.10),(.10,-.12),(.08,.16))
    def pose(s,t):
        a=on2(t);q=ss(V[5]-.05,V[5]+.38,a)+.5*ss(V[5]+.72,V[5]+.98,a)+.5*ss(V[5]+1.12,V[5]+1.42,a)+ss(V[6]-.20,V[6]+.16,a);y=.13+1.07*spring(a-TURN,1.1,.85) if a>TURN else .13;return '%.2f,%.2f'%(min(y,1.28),q)
    def state(s,t):
        a=on2(t)
        if a<SW[2]+.22:
            po=ss(V[5]+.72,V[5]+.98,a)*.5+.5*ss(V[5]+1.12,V[5]+1.42,a);return ('post',q2(po*(a<V[6]-.2)),q2(.10*ss(CUT[1]+.1,V[5]+.2,a)+.05*math.sin(max(0,a-V[5])*7)*(a<V[6]-.2)),q2(ss(V[6]-.20,V[6]+.16,a)),q2(ss(TURN,TURN+.50,a)),q2(ss(TURN+.30,TURN+.62,a)),q2(abs(math.sin(np.clip((a-TURN-.50)/.35,0,1)*math.pi))),q2(turn(a,SW[2])[1] if a>SW[2] else 1.))
        if a<SW[3]+.22:return ('wall',q2(spring(a-SW[2]-.30,1.6)),int(np.clip(math.floor((a-V[8]+.06)/.20)+1,0,5)),q2(nods(a,V[8]+1.12,.12,.4)),q2(turn(a,SW[2])[1] if a<SW[2]+.45 else turn(a,SW[3])[1] if a>SW[3] else 1.))
        k=np.clip((a-V[9]-1.25)/(V[10]-V[9]-1.25),0,1)**2.4;return ('hole',q2(k),q2(ss(V[9]+.35,V[9]+1.0,a)),q2(a%6.283),q2(shiver(a-V[10],.045,6.,2.2)),q2(turn(a,SW[3])[1]))
    def draw(s,st):
        P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(-.10)
        if st[0]=='post':
            _,po,nd,fa,th,ln,cp,tk=st;d=Sh();X=1.62;door8(d,X,.36,1.02,3.05);k=1-.86*th;q_=X-.60
            if th>0:
                M=np.float32([[k,0,(1-k)*(q_-X0)*PX*SS],[0,1,0]]);_warp(d,M);pr=Sh();x0=q_+.20;pr.solid([limb([(x0,2.75),(x0+.86*th,.40)],[.045,.045]),limb([(x0,1.55),(x0+.50*th,.40)],[.038,.038]),limb([(x0,.42),(x0+.98*th,.42)],[.045,.045])],.985);onto(d,pr)
            onto(P,d);u=.0076;x=-.64+.16*ln;y=-.40;ex=26*po;L=[(-.0,0)]
            h_=((126,250),(168+ex,196),-.25) if fa<.05 else ((112,268),(124,330),1.1);o=Sh(-.36);postman8(o,x,y,u,1,.06+nd+.16*ln,True,None,cp);A=Sh(-.36);a_=On(A,x,y,u,1);arm_(a_,(66,182),*h_,'pinch',1.10,(35,29,18))
            if fa<.05:                                                                          # the letter meets a door that has no hole in it
                g=np.array([x+(168+ex+34)*u,y+(510-190)*u]);b=po;w=.62-.12*b;c=np.array([[0,0],[w*.5,.10+.24*b],[w,.05-.05*b]]);t=np.linspace(0,1,14)[:,None];c=(1-t)**2*c[0]+2*t*(1-t)*c[1]+t*t*c[2]+g;A.solid([np.concatenate([c+[0,.17],(c-[0,.17])[::-1]])],.97);A.open([ribbon(c+[0,.145],np.full(14,.007)),ribbon(np.array([c[0]+[0,.15],c[6]-[0,.02],c[-1]+[0,.15]]),np.full(3,.008))],.5)
            onto(F,o);halo(P,F,A,.018,.8);quiet(F,-1.30,.06,1.22,2.1);squash(F,tk,0);squash(P,tk,0);settle(N,[F],.52,-.10,.66,lo=-2.4,hi=.70);return [P,B,F,N],[]
        if st[0]=='wall':
            _,up,n,nd,tk=st;x0,x1,top=-1.30,1.30,2.42;F.solid([B8(x0,x1,.34,top)],.985);F.solid([B8(x0-.09,x1+.09,top-.02,top+.13)]);F.open([hl(x0-.05,x1+.05,top-.02,.010)],.42);bricks(F,x0,x1,.40,top-.04,2,.36,(-1.10,1.10,1.12,2.04))
            u=.0063;y=top-(510-250)*u-.70*(1-up);o=agent5(B,1,.0,y,u,1,.12+nd);cutat(top+.02,B);w=(x1-x0-.10)/5;R=Sh(-.36)
            for i in range(5):                                                              # a folding rule on the edge of the wall: one foot at a time
                a=x0+.05+i*w;z=.012*(1 if i%2 else -1)
                if i<n:
                    F.open([np.array([(a+.012,2.09+z),(a+w-.012,2.09-z),(a+w-.012,2.36-z),(a+.012,2.36+z)])],.92);F.solid([B8(a+w*q/8-.005,a+w*q/8+.005,2.31 if q%4 else 2.27,2.36) for q in range(1,8)],.95);o_,i_=glyph(str(i+1));G=lambda P:[p*[.20,.20]+[a+w/2,2.205] for p in P];F.solid(G(o_),.985);F.open(G(i_),.92) if i_ else None;F.solid([ell(a+w,2.22,.030,.030)]) if i<4 else None
            for sx in(-1,1):k=On(R,.0,y,u,1);sleeve5(k,(sx*96,196),(sx*168,206),(sx*196,510-(top+.42-y)/u),(32,29,18));hand5(k,(sx*194,510-(top+.34-y)/u),math.pi/2,'hold',1.15)
            over(F,R,.018,.8);squash(F,tk,0);squash(B,tk,0);settle(N,[F],.53,-.10,.80);return [P,B,F,N],[]
        _,k,gl,w,sh,tk=st;B=P;P=Sh();B.solid([B8(-2.6,2.6,.34,4.52),B8(-2.7,2.7,4.45,4.66)],.985);B.open([hl(-2.4,2.4,4.45,.010)],.42);bricks(B,-1.95,1.95,.40,4.42,5,.30,None);c=np.array([0.,2.10]);R=1.46
        A=np.linspace(0,math.pi,60);arch=np.vstack([[(c[0]-R,.34)],np.stack([c[0]-R*np.cos(A),c[1]+R*np.sin(A)],1),[(c[0]+R,.34)]]);ring=np.vstack([[(c[0]-R*1.20,.34)],np.stack([c[0]-R*1.20*np.cos(A),c[1]+R*1.20*np.sin(A)],1),[(c[0]+R*1.20,.34)]]);B.solid([ring]);B.open([ribbon(ring,np.full(len(ring),.011)),ribbon(arch,np.full(len(arch),.016))]+[ribbon(np.array([[c[0]-R*1.02*math.cos(a),c[1]+R*1.02*math.sin(a)],[c[0]-R*1.18*math.cos(a),c[1]+R*1.18*math.sin(a)]]),np.full(2,.009)) for a in np.linspace(.0,math.pi,20)],.50)
        B.solid([arch]);B.open([arch],.62*ss(.02,.55,k)) if k>.02 else None
        if k>.02:B.solid([B8(-R,R,.34,1.70)],.985)
        for q in(-1,1):B.open([np.array([(q*1.02-.03,.36),(q*1.02+.03,.36),(q*.05+.006,1.72),(q*.05-.006,1.72)])],.55)                                                      # rails that run away into the dark
        g=Sh(-.36)
        if k>0:
            K=.10+.90*k;cy=1.92+(2.32-1.92)*k+sh
            for i in range(9):
                p=(w*.55+i/9)%1;smoke8(P,c[0]+(-1 if i%2 else 1)*(.20+.95*p)*K,cy+1.35*K+(1.05+.5*(i%3)*.4)*p*K,(.18+.42*p)*K,.62*(1-p)**.7*min(1,p*5),i+int(w*0))
            loco(g,c[0],cy,K,1.,False);g.hole([ell(0,cy+1.03*K,max(.034,.058*K),max(.034,.058*K))]);quiet(g,-.80,.80,cy-.42,cy+.44) if K>.95 else None;halo(B,F,g,.018,.8)
        elif gl>0:B.hole([ell(0,2.02,.012+.05*gl,.012+.05*gl)])
        squash(F,tk,0);squash(B,tk,0);squash(P,tk,0);np.maximum(B.a,P.a,out=B.a);settle(N,[B,F],.53,-.10,.80);return [B,Sh(-.84),F,N],[]
# ---------------------------------------------------------------- scene 3
class S3:
    """steam, and where it went"""
    id='fcoal';soft=(1.,.72,.92,1.25);cam=((.20,1.10),(-.12,.12),(.08,.16))
    def sw(s,a):p=((a-CUT[2]-.35)%1.55)/1.55;return ss(.18,.40,p)*(1-ss(.55,.80,p)),p
    def pose(s,t):
        a=on2(t)
        if a<SW[4]+.05:q,p=s.sw(a);return '%.2f,%.2f,%d'%(q,.10*math.sin(a*5.2),5 if p<.40 or a<CUT[2]+.3 else 0 if p<.86 else 5)
        return '0.00,%.2f,5'%(.16*math.sin((a-SW[4])*6.)*math.exp(-1.1*(a-SW[4])))
    def state(s,t):
        a=on2(t)
        if a<SW[4]+.22:q,p=s.sw(a);return ('cab',q2(q),q2(ss(.10,.22,p)*(1-ss(.60,.72,p)) if a>CUT[2]+.3 else 0.),int(p<.40 or p>.86),q2(a%6.283),q2(ss(V[12]+.9,V[12]+1.2,a)),q2(turn(a,SW[4])[1] if a>SW[4] else 1.))
        return ('smoke',q2(np.clip((a-SW[4]-.12)/1.15,0,1)),q2(ss(V[13]+.95,V[13]+1.25,a)),q2(nods(a,V[13]+1.35,.16,.35)+nods(a,V[13]+1.85,.16,.35)),q2(a%6.283),q2(turn(a,SW[4])[1]))
    def draw(s,st):
        P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(-.10)
        if st[0]=='cab':
            _,q,fd,ld,w,lv,tk=st;c=(.02,2.70);R=1.30;B=P;B.solid([ell(*c,R,R,0,110),B8(-1.02,1.06,.36,2.2),B8(-2.6,2.6,.30,.52),np.array([(-2.6,4.36),(-1.9,4.46),(0,4.54),(1.9,4.46),(2.6,4.36),(2.6,7.),(-2.6,7.)])],.985);B.open([ringl(*c,R*.93,.011,110)],.44);B.open([ell(c[0]+R*.965*math.cos(a),c[1]+R*.965*math.sin(a),.016,.016,0,12) for a in np.linspace(0,2*math.pi,44)],.45)
            for x,y,r,a in((-.44,3.62,.17,2.2+.25*math.sin(w*9)),(.0,3.72,.20,.9+.12*math.sin(w*13)),(.46,3.62,.17,-.4)):
                B.open([ell(x,y,r,r)],.86);B.solid([ringl(x,y,r*1.02,.016),limb([(x,y),(x+r*.72*math.cos(a),y+r*.72*math.sin(a))],[.014,.006]),ell(x,y,.022,.022)]+[ell(x+r*.80*math.cos(g),y+r*.80*math.sin(g),.009,.009,0,10) for g in np.linspace(-.7,3.8,9)])
            B.open([ribbon(cr(np.array(p),False,8),np.full(8*(len(p)-1)+1,.008)) for p in([(-.44,3.45),(-.50,3.34),(-.86,3.24)],[(.46,3.45),(.56,3.34),(.90,3.20)])],.4)
            fx,fy,fw,fh=.14,1.40,.52,.36;fl=1+.06*math.sin(w*23)+.04*math.sin(w*37)
            B.open([ringl(fx,fy,fw+.07,.010,50,0,2*math.pi,fh+.07)],.46)
            if fd>.03:
                e=lambda k:[ell(fx,fy,fw*fd*k,fh*(.35+.65*fd)*k)];B.hole(e(1.));B.solid([C_([(fx-fw*.62*fd+i*fw*.31*fd-.045,fy-fh*.8*fd),(fx-fw*.62*fd+i*fw*.31*fd,fy-fh*.35+.10*fl*math.sin(w*11+i*2)),(fx-fw*.62*fd+i*fw*.31*fd+.045,fy-fh*.8*fd)]) for i in range(5)],.30)
            for g in(-1,1):B.solid([C_([(fx+g*(fw*fd+.0),fy-fh),(fx+g*(fw*fd+.0),fy+fh),(fx+g*(fw*fd+fw*.9*(1-.3*fd)),fy+fh*.8),(fx+g*(fw*fd+fw*.9*(1-.3*fd)),fy-fh*.8)])]) if fd>.03 else None
            D=Sh(-.36);driver8(D,-1.36,-.30,.0066,1,.04+.05*math.sin(w*5)+.08*lv,lv,w);T_=Sh(-.36);stoker8(T_,1.62-.16*q,-.62,.0068,-1,.16+.10*q,q if ld else max(q,.75));halo(P,F,D);halo(P,F,T_);squash(F,tk,0);squash(P,tk,0);settle(N,[P,F],.53,-.35,.80);return [P,Sh(-.84),F,N],[]
        _,g,hk,cg,w,tk=st
        for i,(x,y,r,a) in enumerate(((.0,1.65,.52,.0),(-.42,2.10,.62,.10),(.46,2.18,.64,.16),(-.85,2.62,.70,.24),(.02,2.72,.86,.20),(.88,2.70,.70,.30),(-1.22,3.22,.62,.42),(-.38,3.36,.70,.36),(.52,3.34,.70,.40),(1.32,3.18,.52,.50),(-1.66,3.74,.50,.62),(-.86,3.94,.52,.60),(.06,3.92,.50,.62))):
            k=np.clip((g-a)/.38,0,1);k=k*(2-k)
            if k>0:smoke8(F,x*k+(1-k)*.0+.02*math.sin(w*1.3+i),1.5+(y-1.5)*k+.02*math.sin(w*1.7+i*2),r*(.35+.65*k),.90,i+3);curl8(F,x*k,1.5+(y-1.5)*k,r*.62*k,i*1.1,.30) if k>.6 else None
        quiet(F,-1.02,1.06,2.02,3.36) if g>.8 else None
        F.solid([np.array([(-.52,.30),(.52,.30),(.40,.72),(.36,1.30),(.50,1.52),(.55,1.70),(-.55,1.70),(-.50,1.52),(-.36,1.30),(-.40,.72)])]);F.open([hl(-.46,.46,1.54,.012),hl(-.35,.35,1.28,.010),hl(-.38,.38,.76,.010)],.44);F.open([ell(-.30+.15*i,.56,.018,.018) for i in range(5)],.45);F.open([ribbon(cr(np.array([(-.28,1.20),(-.31,.95),(-.30,.80)]),False,8),.018*np.sin(np.pi*np.linspace(.05,.95,17)))],.4)
        B.solid([B8(.98,2.6,.34,3.02),B8(.90,2.6,2.98,3.14)],.985);B.open([hl(.94,2.4,2.985,.009)],.42);bricks(B,1.0,2.3,.40,2.94,4,.34)
        o=Sh(-.36);cougher8(o,1.24+.05*math.sin(cg*8),1.18,.0056,-1,.10+cg,hk,w);cutat(3.10,o);halo(P,F,o,.02,.85);squash(F,tk,0);squash(B,tk,0);settle(N,[F],.53,-.35,.60);return [P,B,F,N],[]
# ---------------------------------------------------------------- scene 4
class S4:
    """two houses down, two fronts up"""
    id='ffall';soft=(1.,.72,.92,1.25);cam=((.20,1.10),(.12,-.10),(.10,.16))
    def pose(s,t):
        a=on2(t)
        if a<HIT+.18:q=ss(HIT-.02,HIT+.18,a) if a>HIT-.02 else .12*max(0,math.sin((a-V[14]-.62)*22))*math.exp(-6*max(0,a-V[14]-.62))*(a>V[14]+.62);return '0,%.2f,0.00'%q
        if a<UP+.10:return '1,0.00,0.00'
        return '2,0.00,%.2f'%min(1.03,spring(a-UP-.10,1.0,.72))
    def state(s,t):
        a=on2(t)
        if a<SW[5]+.22:
            k1,k2=V[14]+.62,HIT;h=ss(k1-.24,k1,a)*(1-ss(k1+.10,k1+.44,a))+ss(k2-.24,k2,a);return ('ham',q2(h),q2(np.clip((a-k1)/.60,0,1)),q2(np.clip((a-k2)/.60,0,1)),q2(nods(a,k1,.10,.3)+nods(a,k2,.10,.3)),q2(turn(a,SW[5])[1] if a>SW[5] else 1.))
        u=spring(a-UP-.06,1.0,.72);return ('front',q2(min(u,1.06)),q2(ss(V[15]+1.10,V[15]+1.35,a)),q2(.5+.5*math.sin(max(0,a-V[15]-1.3)*13) if a>V[15]+1.3 else 0.),q2(ss(V[15]+1.75,V[15]+1.95,a)),q2(a%6.283))
    def draw(s,st):
        P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(-.10)
        if st[0]=='ham':
            _,h,d1,d2,nd,tk=st
            for x,d,sd in((1.62,d1,3),(.58,d2,4)):                                          # each house drops into its own cellar, and the bricks jump
                y=-3.3*d**1.8;g=Sh(-.84);w=.50;a=.16*d;g.solid([B8(x-w,x+w,.30+y,3.62+y),np.array([(x-w-.08,3.58+y),(x-.0,4.16+y),(x+w+.08,3.58+y)]),B8(x-.38,x-.20,3.7+y,4.32+y),B8(x+.20,x+.38,3.7+y,4.32+y)],.985);g.open([hl(x-w,x+w,3.56+y,.010),hl(x-w,x+w,1.52+y,.009)],.42)
                [pane8(g,x+q,z+y,.23,.42,.9*(1-min(1,d*3)),2) for q in(-.30,0.,.30) for z in(1.72,2.36,2.98)];pane8(g,x+.22,.70+y,.34,.56,.9*(1-min(1,d*3)),2);g.open([ribbon(np.array([(x-.36,.36+y),(x-.36,1.22+y),(x-.08,1.22+y),(x-.08,.36+y)]),np.full(4,.008))],.42)
                if d>0:g.a=np.where(cv2.warpAffine(np.ones_like(g.a),cv2.getRotationMatrix2D((((x*(1-(-.84-Z)/(LZ-Z)))-X0)*PX*SS,(TOP-.4)*PX*SS),math.degrees(-a),1.),(g.a.shape[1],g.a.shape[0]))>0,cv2.warpAffine(g.a,cv2.getRotationMatrix2D((((x*(1-(-.84-Z)/(LZ-Z)))-X0)*PX*SS,(TOP-.4)*PX*SS),math.degrees(-a),1.),(g.a.shape[1],g.a.shape[0])),0)
                onto(B,g)
                if d>.05:
                    r=np.random.RandomState(sd)
                    for i in range(26):
                        vx=(r.rand()-.5)*2.0;vy=1.6+2.6*r.rand();T=d*.95;X=x+(r.rand()-.5)*.8+vx*T*.8;Y=max(.40+.36*r.rand()*max(0,1-abs(X-x)/.8),.7+vy*T-4.4*T*T);B.solid([rot(B8(-.085,.085,-.038,.038),r.rand()*6+T*9*(r.rand()-.5)*(Y>.8),np.zeros(2))+[X,Y]],.96)
                    for i in range(6):smoke8(P,x+(i-2.5)*.24*(.5+d),.62+.5*d*r.rand()+.2*(i%2),.16+.30*d,.36*(1-d)**.6*min(1,d*6),i+sd)
            B.solid([B8(-2.6,2.6,.30,.46)]);x,y,u=-.74,-.42,.0072;o=Sh(-.36);n=navvy8(o,x,y,u,1,-.10+.26*h+nd,h);A=Sh(-.36);k=On(A,x,y,u,1);hammer8(k,h);over(o,A,.016,.42);onto(F,o);quiet(F,-1.36,-.12,1.10,2.06);squash(F,tk,0);settle(N,[F],.52,-.12,.86,lo=-2.4,hi=.16);return [P,B,F,N],[]
        _,up,wv,wa,cat,w=st;g=Sh(-.36);X=1.72;top=4.16;ho=[]
        g.solid([B8(-X,X,.34,top),B8(-X-.10,X+.10,top-.04,top+.12)],.985);g.open([hl(-X,X,top-.06,.010),vl(0,.42,top-.1,.010),hl(-X,X,1.78,.010),hl(-X,X,1.98,.010)],.44);g.open([B8(q,q+.05,top-.15,top-.09) for q in np.arange(-X+.05,X-.05,.11)],.36)
        for hx in(-.86,.86):
            for q in(-.52,0.,.52):g.hole([B8(hx+q-.17,hx+q+.17,3.14,3.86)]);g.solid([B8(hx+q-.012,hx+q+.012,3.14,3.86),B8(hx+q-.17,hx+q+.17,3.48,3.52)]);g.open([hl(hx+q-.22,hx+q+.22,3.09,.010)],.44)
            g.hole([B8(hx+.16,hx+.62,.72,1.52)]);g.solid([B8(hx+.38,hx+.40,.72,1.52),B8(hx+.16,hx+.62,1.10,1.14)]);g.open([ribbon(np.array([(hx-.60,.42),(hx-.60,1.50),(hx-.20,1.50),(hx-.20,.42)]),np.full(4,.010)),B8(hx-.54,hx-.26,1.02,1.42),B8(hx-.54,hx-.26,.54,.94)],.30);g.open([vl(hx+q,.42,1.70,.012) for q in(-.68,-.12)],.5)
        if up<.97:                                                                          # they lie on their backs, and come up like scenery
            k=max(up,.06);M=np.float32([[1,0,0],[0,k,(1-k)*(TOP-.36*(1-0)-0)*PX*SS]]);_warp(g,M)
        for q in(-1,1):P.solid([limb([(q*1.42,.36+3.80*up),(q*1.50,(.36+3.80*up+5.2)/2),(q*1.52,5.3)],[.022,.022,.022])],.95);P.solid([ell(q*1.42,.38+3.82*up,.055,.055)],.95)
        if wv>0:                                                                            # there is nothing behind it but daylight and a man
            o=Sh(-.84);y=1.92-.6*(1-wv);navvy8(o,-.36,y,.0033,1,.04);k=On(o,-.36,y,.0033,1);sleeve5(k,(84,176),(170,170),(196+22*wa,70),(34,28,17),False);hand5(k,(197+24*wa,58),-1.5+.5*(wa-.5),'palm',1.15);m=np.zeros_like(o.a);z=Sh(-.84);z.solid([B8(-.86+.52-.17,-.86+.52+.17,3.14,3.86),B8(.86-.52-.17,.86-.52+.17,3.14,3.86),B8(-.86-.17,-.86+.17,3.14,3.86)]);o.a*=(z.a>.5);onto(B,o)
        if cat>0:pigeon8(g,-1.10,4.27+.5*(1-cat),.52,-1,0. if cat>.98 else math.sin(cat*18))
        onto(F,g);settle(N,[F],.53,-.12,1.10);return [P,B,F,N],[]
# ---------------------------------------------------------------- scene 5
class S5:
    """tickets, coins, guests, snow"""
    id='fball';soft=(1.,.72,.92,1.25);cam=((.20,1.12),(-.14,.12),(.08,.16))
    def pose(s,t):
        a=on2(t);n=1 if a<FAN else min(10,1+int((a-FAN)/.085));c=max(0,int((a-SW[6]-.10)/.10));k=lambda i,m:min(m,max(0,(c+2-i)//3));J=shiver(a-JOLT,.02,7.,3.);h,m=(.66,.0)
        if a>SW[7]:h,m=.6833,.20
        if a>SW[8]-.02:z=ss(SW[8]-.02,SW[8]+.62,a);h=.6833+(1.03-.6833)*z;m=.20+4*z+.16*z
        return '%d,%d,%d,%.3f,%.3f,%d'%(n,k(0,9) if a>SW[6] else 0,k(1,7) if a>SW[6] else 0,h,m,k(2,5) if a>SW[6] else 0)
    def state(s,t):
        a=on2(t)
        if a<SW[6]+.22:n=1 if a<FAN else min(9,1+int((a-FAN)/.085));return ('sell',n,q2(.04*math.sin(a*2.6)+nods(a,V[16]+2.6,.10,.5)),q2(ss(CUT[4],CUT[4]+.4,a)),q2(turn(a,SW[6])[1] if a>SW[6] else 1.))
        if a<SW[7]+.22:return ('hat',q2(a-SW[6]),q2(abs(shiver(a-V[17]-.9,.05,5.,4.))),q2(turn(a,SW[6])[1] if a<SW[6]+.45 else turn(a,SW[7])[1] if a>SW[7] else 1.))
        sn=a>SW[8]+.16;k=sum(math.exp(-((a-c)/.06)**2) for c in([V[19]+.42,V[19]+.72,V[19]+1.02] if not sn else [V[20]+.40,V[20]+.72]));j=a-JOLT;return ('guests',q2(k),q2(np.clip((a-SW[7]-.12)/.50,0,1)),int(sn),q2(abs(math.sin(min(max(j,0)/.42,1)*math.pi))*math.exp(-2*max(j,0))),q2(max(0.,j)),q2(a%6.283),q2(turn(a,SW[7])[1] if a<SW[7]+.45 else turn(a,SW[8])[1] if SW[8]<a<SW[8]+.45 else 1.))
    def draw(s,st):
        P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(-.10)
        if st[0]=='sell':
            _,n,nd,up,tk=st;o=Sh(-.36);u=.0080;x,y=-.66,-.62-.5*(1-up)
            if n==0:seller8(o,x,y,u,1,nd-.02,0);
            else:seller8(o,x,y,u,1,nd,n)
            onto(F,o);quiet(F,-1.40,.08,.98,1.84);squash(F,tk,0);settle(N,[F],.52,-.22,.76,lo=-2.4,hi=.40);return [P,B,F,N],[]
        if st[0]=='hat':
            _,t,sh,tk=st;x=0.;y0=.56;hw=1.02;F.solid([np.vstack([[(x-hw*.90,3.18)],cr(np.array([(x-hw*.90,3.1),(x-hw*.87,2.2),(x-hw*.93,1.2),(x-hw*1.02,.60),(x-hw*.97,.50),(x-hw*.5,.46),(x,.45),(x+hw*.5,.46),(x+hw*.97,.50),(x+hw*1.02,.60),(x+hw*.93,1.2),(x+hw*.87,2.2),(x+hw*.90,3.1)]),False,8),[(x+hw*.90,3.18)]]),C_([(x-hw*1.62,3.50),(x-hw*1.50,3.24),(x-hw*1.1,3.13),(x,3.09),(x+hw*1.1,3.13),(x+hw*1.50,3.24),(x+hw*1.62,3.50),(x+hw*1.52,3.50),(x+hw*1.40,3.33),(x+hw*1.0,3.25),(x,3.22),(x-hw*1.0,3.25),(x-hw*1.40,3.33),(x-hw*1.52,3.50)])])
            F.open([np.array([(x-hw*.885,2.98),(x+hw*.885,2.98),(x+hw*.865,2.66),(x-hw*.865,2.66)])],.34);F.solid([C_([(x+hw*.40,2.82),(x+hw*.52,2.98),(x+hw*.66,2.94),(x+hw*.66,2.70),(x+hw*.52,2.66)]),C_([(x+hw*.40,2.82),(x+hw*.28,2.98),(x+hw*.14,2.94),(x+hw*.14,2.70),(x+hw*.28,2.66)]),ell(x+hw*.40,2.82,.06,.08)],.96);F.open([ribbon(cr(np.array([(x-hw*.76,2.50),(x-hw*.74,1.7),(x-hw*.80,.9)]),False,10),.026*np.sin(np.pi*np.linspace(.04,.96,21))),ribbon(cr(np.array([(x-hw*.62,2.50),(x-hw*.60,2.0),(x-hw*.62,1.5)]),False,10),.014*np.sin(np.pi*np.linspace(.04,.96,21))),hl(x-hw*1.4,x+hw*1.4,3.165,.010)],.44)
            A=Sh(-.36);k_=On(A,2.62,-.10+sh,.0080,-1);sleeve5(k_,(-60,330),(60,250),(134,132),(40,34,21));hand5(k_,(138,124),-1.15,'hold',1.25);over(F,A,.018,.7)
            r=np.random.RandomState(9)                                                       # an upside-down hat. It rains money
            for i in range(26):
                a=t-.10-i*.060
                if a<0:continue
                X=-.72+1.44*r.rand();Y=5.4-9.0*a*a*.62-1.2*a;ph=r.rand()*6+a*11
                if Y<3.42:
                    if i%3==0:F.solid([ell(X*.9,3.36+.05*(i%5)*.6,.17,.05,r.rand()-.5)])
                    continue
                q=abs(math.cos(ph));P.solid([ell(X,Y,.16,max(.16*q,.022),.3*math.sin(ph))],.96);P.open([ringl(X,Y,.115,.010,30,0,6.283,max(.115*q,.012))],.45) if q>.35 else None
            squash(F,tk,0);squash(P,tk,0);settle(N,[F],.58,-.22,.62);return [P,B,F,N],[]
        _,k,co,sn,jp,j,w,tk=st;door8(P,1.80,.36,.82,3.55);P.solid([B8(1.1,2.6,.26,.46)]);z=.20*jp;D=Sh()
        if sn and 0<j<1.6:                                                                    # a train goes by behind the door
            for i in range(7):
                p=(j*1.1-i*.10)
                if 0<p<1:smoke8(B,1.30+.45*math.sin(i*2.2)+.2*p,3.75+1.3*p,.22+.42*p,.72*(1-p)**.6,i+2)
        sq=[Sh(),Sh(),Sh(),Sh()]
        for i,(kd,x,y,u,nd) in enumerate(((0,-1.30,-.02,.0068,.02),(2,-.22,.24,.0068,.0),(1,-.80,-.72,.0070,.04),(3,.42,-.90,.0072,.06))):
            e=ss(.18*i,.18*i+.44,co);X=x-2.4*(1-e);b=.05*abs(math.sin(co*14+i))*(co<1);g=sq[i];guest8(g,kd,X,y+b+z*(1+.3*(i%2)),u,1,nd+.05*math.sin(w*2+i)-(.10*jp),max(0.,1.-1.3*(j>0)*min(j*2.2,1)) if sn else 0.,w)
            if kd==3:
                h=On(g,X,y+b+z,u,1);arm_(h,(64,176),(118,250),(148+22*k,196-10*k),-.35,'hold',1.05);o_=np.array([h.x+(156+22*k)*u,h.y+(510-190)*u]);g.solid([limb([tuple(o_+[-.34,-1.1]),tuple(o_),tuple(o_+[.17,.52])],[.024,.024,.024]),ell(o_[0]+.18,o_[1]+.56,.062,.062)])
            halo(P,F,g,.018,.8)
        if sn and j>0:
            r=np.random.RandomState(3)
            for i in range(30):
                X=-1.7+2.5*r.rand();Y=4.0-.9*r.rand()-3.2*j*j-.3*j;R=.03+.05*r.rand()
                if Y>.45:P.solid([C_([(X-R,Y),(X,Y+R*.8),(X+R,Y),(X,Y-R*.8)])],.9)
        quiet(F,-1.62,1.02,.74,1.66);[squash(l,tk,0) for l in(F,P)];settle(N,[F],.52,-.22,1.0,lo=-2.4,hi=1.16);return [P,B,F,N],[]
# ---------------------------------------------------------------- scene 6
class S6:
    """the door today"""
    id='fstep';soft=(1.,.72,.92,1.25);cam=((1.12,.24),(.12,-.06),(.16,.10))
    def pose(s,t):
        a=on2(t);o=[]
        for L in LAND:
            x=a-L;o.append(-1. if x<-.32 else 2.9*(1-((x+.32)/.32)**2) if x<0 else .16*abs(math.sin(math.pi*x/.15))*math.exp(-9*x) if x<.30 else 0.)
        j=.012*math.sin(a*60)*(CUT[5]+.12<a<V[21]+.35 or SW[9]-.20<a<SW[9]+.12);return ','.join('%.2f'%v if v>=0 else '-1' for v in o)+',%.3f'%j
    def state(s,t):
        a=on2(t)
        if a<SW[9]+.20:return ('tube',q2(-4.6*(1-ss(CUT[5]+.02,V[21]-.02,a))+5.0*ss(SW[9]-.22,SW[9]+.18,a)**1.6),q2(a%6.283))
        return ('end',q2(spring(a-SW[9]-.24,1.4)),q2(ss(V[23]+1.20,V[23]+1.55,a)),q2(ss(LAND[2]-.1,LAND[2]+.1,a)),round(1-float(ss(0,1,step(a,COME,12))),3),q2(ss(COME+.9,COME+1.3,a)+.22*sum(math.exp(-((a-c)/.055)**2) for c in(KNOCK,KNOCK+.34))))
    def draw(s,st):
        P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(-.10)
        if st[0]=='tube':
            _,d,w=st;g=Sh(-.36);n=2.9;j=.012*math.sin(w*50);T=lambda P:[p+[d,j] for p in P];g.solid(T([C_([(-n,.62),(-n,3.55),(-n+.10,3.95),(-n+.5,4.12),(n-.5,4.12),(n-.10,3.95),(n,3.55),(n,.62)]),B8(-n+.2,n-.2,.40,.66)]),.985)
            W_=[(-1.92,.50),(-1.02,.74),(1.02,.74),(1.92,.50)];g.hole(T([rr(x-w_/2-.06*0,x+w_/2,2.16,3.42,.10) for x,w_ in((-1.28,1.10),(1.28,1.10))]));g.hole(T([rr(q-.14,q+.14,2.16,3.42,.09) for q in(-.18,.18)]))
            for i,(kd,x,u,f) in enumerate(((0,-1.52,.0046,1),(1,-1.02,.0044,-1),(2,1.04,.0046,-1),(3,1.56,.0042,-1))):o=Sh(-.84);rider8(o,kd,x+d,.94+j-(.10 if kd==3 else 0),u,f,.16 if kd!=2 else .30+.03*math.sin(w*3),w);z=Sh(-.84);z.solid(T([rr(-1.28-.55,-1.28+.55,2.16,3.42,.1),rr(1.28-.55,1.28+.55,2.16,3.42,.1)]));o.a*=(z.a>.5);onto(B,o)
            B.solid(T([limb([(-1.27,3.45),(-1.27,2.0)],[.022,.022]),limb([(1.31,3.45),(1.31,2.0)],[.022,.022])]))
            g.open(T([hl(-n+.1,n-.1,3.60,.010),hl(-n+.1,n-.1,1.98,.010),hl(-n+.1,n-.1,.86,.012),ribbon(np.array([(-.36,.70),(-.36,3.52),(.36,3.52),(.36,.70)]),np.full(4,.012)),vl(0,.70,3.52,.008)]),.46);g.open(T([B8(-n+.1,n-.1,.94,1.00)]),.5);g.solid(T([ell(q,.42,.17,.17) for q in(-1.5,-1.0,1.0,1.5)]));g.open(T([ringl(q,.42,.11,.010,30) for q in(-1.5,-1.0,1.0,1.5)]),.4);quiet(g,-1.62+max(d,-9),1.62+d,1.08,1.94) if abs(d)<.05 else None
            onto(F,g);settle(N,[F],.53,.34,1.05) if abs(d)<.6 else None;return [P,B,F,N],[]
        _,up,bi,pz,_,_=st;k=min(up,1.05);x=0.;y0=.36;h=3.44*k;door8(F,x,y0,1.60,max(h,.3));F.solid([B8(x-1.42,x+1.42,.28,.44),B8(x-1.28,x+1.28,.42,.56)]);F.open([hl(x-1.36,x+1.36,.43,.010),hl(x-1.22,x+1.22,.555,.009)],.4)
        for q in(-1.14,1.14):F.solid([B8(q-.17,q+.17,.5,y0+h+.02),C_([(q-.25,y0+h-.12),(q-.20,y0+h+.10),(q+.20,y0+h+.10),(q+.25,y0+h-.12)]),B8(q-.23,q+.23,.54,.70)]);F.open([vl(q+z,.76,y0+h-.16,.012) for z in(-.09,-.03,.03,.09)],.46)
        F.solid([B8(-1.52,1.52,y0+h+.08,y0+h+.40),B8(-1.60,1.60,y0+h+.36,y0+h+.48)]);F.open([hl(-1.48,1.48,y0+h+.12,.010),hl(-1.56,1.56,y0+h+.37,.010)],.44);F.open([C_([(X_-.026,y0+h+.17),(X_-.016,y0+h+.25),(X_-.026,y0+h+.33),(X_+.026,y0+h+.33),(X_+.016,y0+h+.25),(X_+.026,y0+h+.17)]) for X_ in np.linspace(-1.42,1.42,24)],.66)
        quiet(F,-.70,.70,1.58,2.92)
        if bi>0:pigeon8(F,-1.06+.9*(1-bi),y0+h+.535+.7*(1-bi),.62,1,0. if bi>.98 else math.sin(bi*20),.3*(pz-.5)*0)
        settle(N,[F],.53,.34,.92);return [P,B,F,N],[]
YOU=[(0,-.50),(.21,-.47),(.37,-.36),(.46,-.16),(.485,.08),(.49,.22),(.535,.28),(.54,.42),(.49,.54),(.455,.60),(.40,.80),(.30,.98),(.27,1.14),(.31,1.30),(.62,1.44),(1.08,1.58),(1.48,1.80),(1.74,2.2),(1.90,3.0),(2.02,6.2)]
def you(LP,key=0.,dz=0.,k=.66,z0=.62,zc=5.2,x0=-.74):
    """the viewer comes to the door and lifts a hand to knock. key: how far the hand is up, more than 1 while it knocks"""
    import studio
    px=200;xo,zf=-3.2,-1.6;w,h=int(6.4*px),int(7.0*px);Q=np.array(YOU+[(-x,y) for x,y in YOU[:0:-1]],float);Q[:,1]=(Q[:,1]+.50)*k+z0;Q[:,0]*=.62;T=np.zeros((h*2,w*2),np.uint8);S=[cr([tuple(q) for q in Q],n=10)+[x0,0]]
    if key>.02:
        q=min(key,1.);e=max(0.,key-1.);H_=np.array([x0+.98+.03*q,z0+2.0-1.62*q-.40*e]);G=lambda P:[p*[1.,1.]+H_ for p in P]
        S+=[limb([(x0+.70,z0+2.35),(x0+1.02,z0+2.05-.3*q),tuple(H_+[.02,.40]),tuple(H_+[.0,.20])],[.24,.22,.135,.115])]+G([C_([(-.17,.04),(-.19,.14),(-.13,.25),(.0,.29),(.13,.25),(.185,.14),(.17,.03),(.0,.0)])]+[ell(-.128+.085*i,.035-.022*(i in(1,2)),.049,.062) for i in range(4)]+[limb([(-.19,.22),(-.215,.13),(-.15,.07)],[.05,.05,.042])])
    for s in S:cv2.fillPoly(T,[np.round(np.stack([(s[:,0]-xo)*px*2,(s[:,1]+dz-zf)*px*2],1)*16).astype(np.int32)],255,cv2.LINE_AA,4)
    return [studio.bend(cv2.resize(T,(w,h),interpolation=cv2.INTER_AREA),LP,px,xo,zf,zc),None]
SC=[S1(),S2(),S3(),S4(),S5(),S6()];VER={}
LOOK=[1.2,2.8,5.0,7.6]
if __name__=='__main__':
    if sys.argv[1]=='lines':
        for i,(a,b,l) in enumerate(zip(V,E,LN)):print(i,round(a,2),round(b,2),l[0])
        print('cuts',[round(c,2) for c in CUT],'swings',[round(c,2) for c in SW])
    else:r=Reel(globals(),'b8',light=LIGHT,cam=MID,you=you);r.main()

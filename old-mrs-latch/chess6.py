"""Episode 3 again: The chess machine, with the finish of episode 6. Her voice and her words are the ones already posted; only the picture is new.
python3 chess6.py stills 540 1.5,4.6     quick pictures
python3 chess6.py scene 1080 1           one whole scene"""
from reel6 import *
from mixlib import layout
import cut
from dress3 import *
import dress6
from cut import MOUTH
# ---------------------------------------------------------------- the clock: the same recordings and pauses as ep3.py
LN=[('This machine beat Napoleon at chess.','v3a',4.28,7.86,.15),('There was a man inside.','v3a',8.81,10.45,1.20),('He sat in the dark, with a candle and a tiny chessboard.','v3a',11.82,16.16,.70),
('They say Napoleon tried to cheat. Three times.','v3a',17.61,21.80,1.25),('The third time, the machine knocked every piece off the board.','v3a',23.43,27.36,.75),
('The inventor knew the trick.','v3b',5.49,7.24,2.05),('So did the next owner.','v3b',8.10,9.42,.50),('So did at least six chess masters.','v3b',10.31,13.22,.50),
('One of them had a cold, and coughed in the middle of a game.','v3b',15.95,19.97,1.35),('After that, the gears got louder.','v3b',22.49,24.91,1.15),
('In America, it was William Schlumberger.','v3c',3.99,6.87,1.95),('One hot day in Baltimore, he climbed out too early.','v3c',7.67,11.94,.95),('Two boys on a roof saw him.','v3c',12.83,14.74,.55),
('The newspaper printed it.','v3c',15.73,17.53,1.25),('Hardly anyone believed it.','v3c',18.47,19.84,.45),('For twelve years, crowds clapped for the machine.','v3c',20.93,25.03,1.45),('They never knew it was him.','v3c',25.93,27.09,1.25),('Now you do.','v3c',28.19,28.86,2.05)]
V,E=layout(LN);END=round((E[17]+1.8)*24)/24
CUT=[0,V[3]-.30,V[5]-.34,V[8]-.36,V[10]-.42,V[13]-.32,V[15]-.38,END]
SW=[3.34,E[3]+.14,E[5]+.08,E[6]+.06,E[8]+.50,V[11]-.42,V[14]-.42,V[16]-.16]         # eight swings, each one shows something else
CH=[V[3]+.75,V[3]+2.62,V[4]+.35];BK=[V[3]+1.58,V[3]+3.42];SWEEP=E[4]-.34               # he tries, the machine puts it back, and the third time
COUGH=[V[8]+2.12,V[8]+2.36,V[8]+3.34,V[8]+3.58];GEAR=SW[4]+.30
POPS=[V[7]+.36+.24*i for i in range(6)];KEYS=[V[5]+.95,V[6]+.72]+[p+.42 for p in POPS]+[V[12]+.62,V[12]+.90,E[16]+1.42];COME=E[16]+.38
K8=[k-.07 for k in KEYS[:8]];K2=[k-.07 for k in KEYS[8:10]];KEYV=KEYS[10]-.07                     # for chk.py: the moment each key lands
LIGHT={}
snap=(-1.2,1.2)
SWS=[(SW[0],),(SW[1],),(SW[2],SW[3]),(SW[4],),(SW[5],),(SW[6],),(SW[7],)]
def lx(t):
    i=min(len(SWS)-1,int(np.searchsorted(CUT,t+1e-6,'right'))-1);s=-1.2 if sum(len(x) for x in SWS[:i])%2==0 else 1.2;v=s
    for k in SWS[i]:
        if t>k-.3:v=lamp(t,k,s,-s)
        s=-s
    return v
# ---------------------------------------------------------------- her words, cut out of the shadow
def P3(a,b,c=None,x=.0,z=.300,up=0.,g=None):
    l=[a,b]+([c] if c else []);g=g or z*1.13;y=(1.165+g,1.165,1.165-g) if c else (1.19+g/2,1.19-g/2);return [(s,x,q+up,z) for s,q in zip(l,y)]
def P1(a,x=.0,z=.33,y=1.18):return [(a,x,y,z)]
W2=dict(x=.16,z=.285,up=.52);W3=dict(x=.24,z=.268,up=.66);R_=dict(x=-.80,z=.236,up=1.02);NP=dict(x=.98,z=.240,up=-.03);TK=dict(x=-.80,z=.252,up=.0);LB=dict(x=-.96,z=.256,up=.64)
PG=[(P3('This machine','beat Napoleon','at chess.',**W3),-1,E[0]+.03),(P3('There was','a man','inside.',**dict(R_,z=.262)),V[1]-.06,E[1]+.40),(P3('He sat','in the dark,',**R_),V[2]-.06,V[2]+1.56),(P3('with','a candle',**dict(R_,z=.255)),V[2]+1.60,V[2]+2.58),(P3('and a tiny','chessboard.',**R_),V[2]+2.62,99),
 (P3('They say','Napoleon','tried to cheat.',**NP),V[3]-.06,V[3]+2.80),(P1('Three times.',x=.98,z=.272,y=1.14),V[3]+2.84,SW[1]+.04),(P3('The third','time,',**TK),V[4]-.06,V[4]+1.14),(P3('the machine','knocked every',**TK),V[4]+1.18,V[4]+2.66),(P3('piece off','the board.',**TK),V[4]+2.70,99),
 (P3('The inventor','knew the trick.',**W2),V[5]-.06,SW[2]+.06),(P3('So did','the next owner.',**W2),V[6]-.10,SW[3]+.08),(P3('So did at least','six chess masters.',**dict(W2,z=.272,x=.18)),V[7]-.10,99),
 (P3('One of them','had a cold,',**dict(R_,x=-.785,z=.206)),V[8]-.06,V[8]+2.04),(P3('and coughed','in the middle','of a game.',**dict(R_,x=-.785,z=.204)),V[8]+2.08,SW[4]+.04),(P3('After that,','the gears','got louder.',**W3),V[9]-.06,99),
 (P1('In America,',z=.33,x=.16,y=1.71),V[10]-.06,V[10]+1.02),(P3('it was William','Schlumberger.',**W2),V[10]+1.06,SW[5]+.05),(P3('One hot day','in Baltimore,',**LB),V[11]-.06,V[11]+2.70),(P3('he climbed out','too early.',**dict(LB,z=.238)),V[11]+2.74,E[11]+.34),(P3('Two boys','on a roof','saw him.',**LB),V[12]-.06,99),
 (P3('The newspaper','printed it.',x=.0,z=.33,up=.55),V[13]-.06,SW[6]+.05),(P3('Hardly anyone','believed it.',x=.0,z=.33,up=.55),V[14]-.06,99),
 (P3('For twelve','years,',**W2),V[15]-.06,V[15]+1.90),(P3('crowds clapped','for the','machine.',**dict(W3,z=.262)),V[15]+1.94,SW[7]+.05),(P3('They never','knew it','was him.',**W3),V[16]-.06,E[16]+.86),(P1('Now you do.',z=.33,x=.16,y=1.71),V[17]-.06,99)]
def page(t):
    o=np.zeros((H,W),np.uint8)
    for l,a,b in PG:
        c=(CUT+[END])[np.searchsorted(CUT,max(a,0)+.2,'right')]
        if a-1e-6<=t<min(b,c):o=np.maximum(o,say(l,t,a,b))
    return o
# ---------------------------------------------------------------- acting
def step(t,t0,n):return float(np.clip((on2(t)-t0)*12/n,0,1))
def pop(x):return 0. if x<=0 else (.62,1.10,.97,1.)[min(3,int(x*12+1e-6))] if x<.34 else 1.
def nods(t,t0,a=.12,w=.42):x=(t-t0)/w;return a*math.sin(math.pi*x)**2 if 0<x<1 else 0.
def turn(t,t0,w=.40):p=np.clip((t-t0)/w,0,1);k=math.cos(math.pi*p);return (0 if k>0 else 1),max(abs(k),.05)
def arc(t,K,d=.25):
    a=K[0][1]
    for t0,v in K[1:]:a+=(v-a)*ss(0,1,(on2(t)-t0)/d)
    return round(float(a),2)
def rise(t,t0,n=6):return ss(0,1,step(t,t0,n))
def keyh(t):
    o=[]
    for k in KEYS:
        x=t-k;o.append('-1' if x<-.42 else '%.2f'%(2.7*(1-((x+.42)/.42)**2)) if x<0 else '%.3f'%(.09*abs(math.sin(math.pi*x/.13))*math.exp(-9*x)) if x<.26 else '0')
    while o and o[-1]=='-1':o.pop()
    return ','.join(o)
def mach(t,x=-.28,yaw=.09,k=1.04,arm=0.,door=0.,wheel=0.,bow=0.,v=0,keys=True):
    s='%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%d'%(x,yaw,k,arm,door,wheel,bow,v);q=keyh(t) if keys else '';return s+(','+q if q else '')
def solo(s,fn,*a,clip=None,y=None,**k):
    """one person on a sheet of their own, so that light through one coat never opens another"""
    g=Sh(s.z);r=fn(g,*a,**k)
    if y is not None:cutat(y,g)
    onto(s,g,clip);return r
def lightbox(s,box,c,r,dark,soft=.32):
    """inside the box it is dark except round the candle"""
    q=PX*SS;(x0,y0),(x1,y1),(cx,cy)=(s.to(np.array(p)) for p in((box[0],box[2]),(box[1],box[3]),c));i0,i1,j0,j1=int((TOP-y1)*q),int((TOP-y0)*q),int((x0-X0)*q),int((x1-X0)*q);yy,xx=np.mgrid[i0:i1,j0:j1].astype(np.float32)
    d=np.hypot(X0+xx/q-cx,(TOP-yy/q-cy)*1.04);l=1-np.clip((d-r*(1-soft))/(2*r*soft+1e-4),0,1);l=l*l*(3-2*l) if r>.01 else l*0;a=s.a[i0:i1,j0:j1];np.maximum(a,dark*(1-l*(1-.10*np.clip(d/max(r,.01),0,1))),out=a)
B4=lambda x0,x1,y0,y1:np.array([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],float)
G=2.30;G3=2.50;NZ=.42;ND=.82                                  # how tall the cabinet stands on the wall; its layer hangs right over its back edge
def cab(N,x0,x1,g,fx=-.28,k=1.04,**q):box3(N,x0,x1,g,fx/.914,1.02*k/.914,**q)
def onwall(P,z,l):
    """light is cut in the plane of the words; move it to where a nearer layer's shadow falls with the lamp at l"""
    q=(z-Z)/(LZ-Z);return [p+[(LREF[0]-l)*q/(1-q),0] for p in P]
def cell(N,win,who,w=1.,dark=0.,cr_=0.,wind=0.,ph=0.,lit=1.,up=None,k0=1.2,**k):
    """the cut-open cabinet: a board floor, a candle on a shelf, and whoever is folded up inside"""
    x0,x1,y0,y1=win
    if w<=.02:return []
    N.hole([B4(x0,x0+(x1-x0)*w,y0,y1)]);g=Sh(N.z);insider(g,who,x0+.70,y0,.0050,up=(x0+.99,y1),**k);sx,sy=x0+1.27,y0+1.20
    g.solid([B4(sx-.23,x1,sy-.045,sy),np.array([(sx-.02,sy-.04),(x1,sy-.04),(x1,sy-.24)])]);fl=stub(g,sx,sy,.86,ph,wind,lit);g.solid([B4(x0,x1,y0-.02,y0+.025)]);g.open([B4(x0+.1+i*.34,x0+.112+i*.34,y0,y0+.025) for i in range(5)],.6)
    if dark>0:lightbox(g,win,(sx-.10,sy+.30),cr_,dark)
    onto(N,g,clip=(x0,x0+(x1-x0)*w,y0,y1));return onwall(fl,N.z,k0) if w>.95 else []
class S1:
    """what it beat, and who was in it"""
    id='fturk';soft=(1.,.72,.92,ND);cam=((.35,1.05),(.12,-.10),(.10,.16))
    ARM=[(0,.02),(.75,.34),(1.45,.0),(2.15,.30),(2.70,.02),(V[2]+3.05,.30),(V[2]+3.75,.02)];MOVE=[k for k,_ in ARM[1:]]
    def wheel(s,t):return round(sum(.42*ss(0,1,(on2(t)-k)/.25) for k in s.MOVE if k>SW[0])+.7*ss(0,1,(on2(t)-SW[0]-.62)/.5),2)
    def pose(s,t):return mach(t,arm=arc(t,s.ARM),door=1.95*ss(0,1,(on2(t)-SW[0]-.62)/.5),wheel=s.wheel(t))
    def state(s,t):
        a=on2(t);e=rise(t,SW[0]+.02,5);arm=arc(t,s.ARM);pl=round(.5*math.sin(a*2.1)+shiver(a-SW[0]-.3,1.2,1.4,2.),1)
        if a<SW[0]+.40:return ('A',arm,round(.03+nods(a,.95,.12)-.10*ss(1.7,1.95,a)+.16*ss(2.5,2.8,a),2),round(turn(t,SW[0]+.0,.44)[1] if a<SW[0]+.22 else 0.,2),round(e,2),pl,1. if 2.72<a<3.2 else 0.)
        dk=ss(V[2]+.10,V[2]+.50,a);lit=ss(V[2]+1.62,V[2]+1.80,a);fl=.03*math.sin(a*11)+.02*math.sin(a*27)
        return ('B',arm,round(ss(0,1,step(t,SW[0]+.42,5)),2),round(.94*dk,2),round((.70+.56*ss(V[2]+2.62,V[2]+3.0,a)+fl)*lit,2),round(a*1.,2),1. if lit>0 or dk<.1 and False else 0.,round(-.10*ss(V[1]-.1,V[1]+.3,a)*(1-ss(V[1]+1.2,V[1]+1.7,a))+.10*ss(V[2]+2.7,V[2]+3.0,a),2),pl)
    def draw(s,st):
        P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(NZ);arm=st[1]
        if st[0]=='A':
            _,arm,nd,k,e,pl,mo=st;g=G3+(3.02-G3)*e;px,pu=-.86+1.28*e,.0031-.0005*e;cab(N,-1.58+.06*e,1.60-.04*e,g);player(F,px,g-.03,pu,1,arm,plume=pl);MOUTH['napoleon']=mo*.6
            if k>0:
                Q_=Sh(-.84);napoleon(Q_,0,0,.0061,-1,nd)                             # he turns to the wall and is gone
                T_=np.float32([[k,0,(1.10-0*k)*PX*SS+(1-k)*(-X0)*PX*SS],[0,1,-1.14*PX*SS]]);onto(B,_warp(Q_,T_));cutat(g-.02,B)
            MOUTH.clear();hx,hy=hand_at(px,g-.03,pu,1,arm);k2=1-e
            if k2>.3:[pieceS(P,q,x,g-.03,h*k2) for q,x,h in((1,.04,.36),(0,.28,.30),(3,.50,.54))];pieceS(P,0,hx+.02,hy-.30,.30) if arm>.06 else pieceS(P,0,hx+.02,g-.03,.30)
            cutat(g-.05,F,P);return [P,B,F,N],[]
        _,arm,w,dk,r,ph,lit,nd,pl=st;g=3.02;cab(N,-1.52,1.56,g,seams=.0);player(F,.42,g-.03,.0026,1,arm,plume=pl);cutat(g-.05,F);fl=cell(N,(-.04,1.46,.80,2.82),'williams',w,dk,r,.03*math.sin(ph*7),ph,lit,hand=arm*3.0,nod=nd);return [P,B,F,N],fl
def _warp(s,M):s.a=cv2.warpAffine(s.a,M.astype(np.float32),(s.a.shape[1],s.a.shape[0]),flags=cv2.INTER_LINEAR);return s
class S2:
    """he cheats, it notices"""
    id='fchess';soft=(1.,.72,.92,1.15);cam=((.35,1.00),(-.10,.12),(.10,.16))
    def pawn(s,t):
        a=0.
        for i,c in enumerate(CH):
            a=max(a,0)+(1-a)*ss(0,1,(on2(t)-c)/.34) if on2(t)>=c else a
            if i<2 and on2(t)>=BK[i]:a*=1-ss(0,1,(on2(t)-BK[i])/.25)
        return round(float(a),2)
    def pose(s,t):x=on2(t)-SWEEP;return '%.2f,%.3f'%(s.pawn(t),-1 if x<=0 else min(x,1.2))
    def state(s,t):
        a=on2(t);p=s.pawn(t);x=a-SWEEP
        if a<SW[1]+.22:
            sn=max([ss(c-.32,c-.08,a)*(1-ss(c+.42,c+.66,a)) for c in CH[:2]]+[0]);bk=max([ss(k-.22,k-.02,a)*(1-ss(k+.34,k+.6,a)) for k in BK]+[0])
            return ('A',p,round(sn,2),round(bk,2),round(.06*(sn<.1)+.16*sn-.14*bk+.02*math.sin(a*1.7),2),1. if BK[0]+.15<a<BK[0]+.5 or BK[1]+.15<a<BK[1]+.5 else 0.,round(turn(t,SW[1]-.02,.4)[1],2),round(1-rise(t,CUT[1]-.02,3),2))
        up=ss(V[4]+1.2,V[4]+2.4,a);arm=.95*up-1.55*ss(0,.16,x)+.52*ss(.22,.6,x)+.10*ss(V[4]+.7,V[4]+.95,a)*(1-up)
        return ('B',p,round(arm,2),round(x,2) if x<1.3 else 1.3,round(-.04*ss(V[4]+.5,V[4]+.8,a)+.12*ss(V[4]+1.3,V[4]+1.8,a)-.34*ss(0,.12,x)+.16*ss(.9,1.3,x),2),1. if .05<x<1.25 else 0.,round(.05*up-.07*ss(0,.2,x),2),round(shiver(x,1.5,1.5,2.),1))
    def draw(s,st):
        P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(-.10);y=.43;N.solid([B4(-1.62,1.62,.40,.60),np.array([(-1.62,.44),(1.62,.44),(1.30,0),(-1.30,0)])]);N.open([B4(-1.50,1.50,.545,.553)],.35);b=.60
        if st[0]=='A':
            _,p,sn,bk,nd,mo,k,dn=st;u=.0096;x,y0=.98,-1.16-3.4*dn;MOUTH['napoleon']=mo*.5;g=Sh(-.36);napoleon(g,x+.05*bk,y0,u,-1,nd);MOUTH.clear()
            px=.02-.36*p;to=lambda a,c:((x-a)/u,510-(c-y0)/u)
            quiet(g,.20,1.76,.6,1.62)
            if sn>.05:o=On(g,x,y0,u,-1);h=to(px+.13+.55*(1-sn),b+.56+.22*(1-sn));reach(o,(66,196),((66+h[0])/2+6,(196+h[1])/2+22),h,(26,20,13))
            if k<.99:_warp(g,np.float32([[k,0,(1-k)*(x-X0)*PX*SS],[0,1,0]]))
            onto(F,g);solo(B,player,-1.52+.24*bk-.9*dn,b,.0036,1,round(.46-.62*bk,2));cutat(.44,F,B)
            for q,xx,h in((3,-1.02,.78),(0,-.74,.44)):pieceS(P,q,xx,b,h)
            pieceS(P,0,px,b,.46);return [P,B,F,N],[]
        _,p,arm,t,nd,mo,lean,pl=st;g=Sh(-.36);player(g,-.72,.56,.0054,1,arm,lean,plume=pl);quiet(g,-1.66,.14,.60,1.64);onto(F,g);MOUTH['napoleon']=mo;solo(B,napoleon,1.18+.20*ss(0,.2,t)*(1-.5*ss(.7,1.2,t)),-.42+.10*math.sin(math.pi*min(1,max(0,t/.3))),.0060,-1,nd);MOUTH.clear();cutat(.44,F,B)
        for i,(q,xx,h,vx,vy,sp) in enumerate(((3,.34,.80,1.7,3.4,7),(0,.62-.30*p+.30,.46,2.6,2.9,-9),(1,.60,.52,1.1,3.9,6),(0,1.18,.46,1.9,3.2,-8),(2,.10,.70,.5,3.6,5))):
            z=t-.03-.03*i
            if z<=0:pieceS(P,q,xx,b,h)
            elif z<1.1:Y=b+.25+vy*z-4.4*z*z;(pieceS(P,q,xx+vx*z*.55,Y,h,sp*z) if Y>.2 else 0)
        cutat(.2,P);return [P,B,F,N],[]
MAST=(('smith',-1.24,0,1,0,False,0),('ronold',-.28,0,1,2,True,2),('father',.72,0,-1,0,False,1),('williams',-.82,1,1,3,False,2),('branwell',.18,1,-1,1,False,0),('agent2',1.10,1,-1,3,False,2))
class S3:
    """everybody who knew. One key for each of them"""
    id='fturk';soft=(1.,.72,.92,ND);cam=((.30,1.00),(.10,-.10),(.10,.15))
    def pose(s,t):return mach(t,x=-.24,yaw=-.07,v=3)
    def state(s,t):
        a=on2(t);n=[round(pop(a-k),2) for k in KEYS[:8]]
        if a<SW[2]+.22:return ('one',0,round(turn(t,SW[2]-.0,.40)[1] if a>SW[2] else 1.,2),round(.05+nods(a,V[5]+.55,.12,.5)+.02*math.sin(a*1.6),2),n[0],round(1-rise(t,CUT[2]+.02,6),2))
        if a<SW[3]+.22:q=turn(t,SW[2]-.0,.40)[1] if a<SW[2]+.42 else turn(t,SW[3],.40)[1] if a>SW[3] else 1.;return ('one',1,round(q,2),round(.02-nods(a,V[6]+.45,.12,.5)+.10*ss(V[6]+.7,V[6]+1.,a),2),n[1],0.)
        return ('six',tuple(round(1-ss(0,1,step(t,p-.12,5)),2) for p in POPS),tuple(n[2:]),round(.03*math.sin(a*1.5),2))
    def draw(s,st):
        P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(NZ);cab(N,-1.60,1.50,G,-.24);K=[]
        if st[0]=='one':
            _,i,k,nd,n,dn=st;u=(.0102,.0092)[i];x=(.06,-.02)[i];y0=(-.86,-.93)[i]-3.4*dn;g=Sh(-.36);(inventor,owner)[i](g,x,y0,u,(1,-1)[i],nd);cutat(G-.06,g)
            if k<.99:_warp(g,np.float32([[k,0,(1-k)*(x-X0)*PX*SS],[0,1,0]]))
            onto(F,g);K=keyhole6(F,x,y0,u,(1,-1)[i],n*(k>.9),cy=(130,118)[i],cx=(-36,-36)[i],z=(.84,.70)[i])
        else:
            _,dn,n,sw=st
            for i,(w,x,bk,f,ne,sp,co) in enumerate(MAST):
                if dn[i]>=.98:continue
                u=.0060 if not bk else .0055;y0=.32+1.40*bk-3.0*dn[i];L_=B if bk else F;solo(L_,gent,w,x,y0,u,f,sw*(1 if i%2 else -1),0.,ne,sp,co,y=G-.06);K+=[p for p in keyhole6(L_,x,y0,u,f,n[i],cx=-30,cy=150 if bk else 140,z=.90)]
            B.a*=.86                                                              # the back row stands farther from the wall lamp, so the faces in front stay clear
        return [P,B,F,N],[_z(p) for p in K]
def _z(p):return p
class S4:
    """a cold, and what they did about it"""
    id='fturk';soft=(1.,.72,.92,ND);cam=((.45,1.15),(-.10,.10),(.12,.18))
    def hop(s,t):x=[on2(t)-c for c in COUGH];return max([.075*math.sin(math.pi*q/.17) if 0<q<.17 else 0 for q in x]+[0])
    def pose(s,t):a=on2(t);w=0. if a<GEAR else 3.4*min(1.6,a-GEAR);return mach(t,x=-.28,yaw=.06,door=1.95 if a>SW[4]-1.2+.5 else 1.95*ss(0,1,(a-SW[4]+1.2)/.5),wheel=w,v=3)
    def state(s,t):
        a=on2(t)
        if a<SW[4]+.22:
            c=max([1-abs(a-k-.06)/.12 for k in COUGH]+[0]);pre=ss(COUGH[0]-.55,COUGH[0]-.10,a)*(a<COUGH[0]);sick=1 if a<COUGH[0] else 0;L_=ss(COUGH[0]+.28,COUGH[0]+.46,a)
            return ('in',round(c,2),round(-.22*pre+.05*math.sin(a*2),2),round(s.hop(t),3),round(.42*c,2),round(L_,2),round(a,2),round(.04*math.sin(a*2.2),2),round(1-rise(t,CUT[3]+.02,5),2),round(ss(E[8]+.1,E[8]+.3,a),2))
        w=(a-GEAR)*2.4 if a>GEAR else 0.;return ('gears',round(w,2),round(1-ss(0,1,step(t,SW[4]+.16,6)),2),round(.018*math.sin(a*38)*(a>GEAR+.2),3))
    def draw(s,st):
        P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(NZ)
        if st[0]=='in':
            _,c,nd,hop,wind,lk,ph,sw,dn,hush=st;g=3.02;cab(N,-1.66,1.42,g+hop,seams=0.);fl=cell(N,(-.18,1.32,.80+hop,2.82+hop),'ronold',1.,.90,1.22,wind,ph,1.-.55*c,hand=.1*sw,nod=nd,cough=c,scarf=True,k0=-1.2);player(F,.28,g-.03+hop,.0026,1,.02+.10*c,0,plume=3*c);cutat(g-.05+hop,F)
            for i,(w,x,d) in enumerate((('agent1',-.70,0.),('smith',-1.36,.10))):f=-1 if i==0 and lk>.5 else 1;MOUTH[w]=.5*lk;solo(B,gent,w,x,1.36+d-2.2*dn,.0044,f,.12*lk+sw*(1-lk),0.,(1,0)[i],False,(0,1)[i],y=g-.05)
            MOUTH.clear();return [P,B,F,N],fl
        _,w,dn,j=st;cab(N,-1.52+j,1.58+j,G3);y=-3.6*dn;gearS(F,-.80+j,3.44+y,1.08,w,18);gearS(F,.93-j,4.18+y,.78,-w*18/13+.10,13);gearS(B,1.16+j,2.80+y,.60,w*18/10+.2,10);gearS(B,-1.40-j,4.80+y*1.1,.46,-w*18/9,9,arms=4)
        cutat(G3-.06,F,B);return [P,B,F,N],[]
class S5:
    """his name, and the roof next door"""
    id='fturk';soft=(1.,.72,.92,ND);cam=((.35,1.05),(.12,-.10),(.10,.16))
    def pose(s,t):return mach(t,x=.10,yaw=.10,v=3)
    def state(s,t):
        a=on2(t);n=round(pop(a-V[10]-1.45),2)
        if a<SW[5]+.22:return ('him',round(turn(t,SW[5],.40)[1] if a>SW[5] else 1.,2),round(.10-.16*ss(V[10]-.05,V[10]+.25,a)+.14*ss(V[10]+1.2,V[10]+1.6,a)+.02*math.sin(a*1.6),2),n,round(1-rise(t,CUT[4]+.02,6),2))
        pk=ss(V[11]+1.02,V[11]+1.27,a)*(1-ss(V[11]+1.95,V[11]+2.12,a));cl=max(.27*pk,ss(V[11]+2.55,V[11]+3.40,a));see=ss(KEYS[8]-.24,KEYS[8]-.08,a);bo=ss(0,1,step(t,V[12]-.28,6));kn=.03*math.sin(a*30)*(V[11]+1.7<a<V[11]+2.5)
        return ('out',round(cl,2),round(see,2),round(bo,2),round(kn,3),round(max(.62*ss(V[11]+.84,V[11]+1.09,a)*(1-ss(V[11]+1.98,V[11]+2.14,a)),1.05*ss(V[11]+2.35,V[11]+2.70,a)),2),round(a*1.,2) if cl>.9 and see<.5 else 0.,round(pop(a-KEYS[8]),2),round(pop(a-KEYS[9]),2),round(rise(t,SW[5]+.12,6),2))
    def draw(s,st):
        P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(NZ);K=[]
        if st[0]=='him':
            _,k,nd,n,dn=st;cab(N,-1.52,1.58,G,.10);u,x,y0=.0100,.0,-.86-3.4*dn;g=Sh(-.36);schlum(g,x,y0,u,1,nd);cutat(G-.06,g)
            if k<.99:_warp(g,np.float32([[k,0,(1-k)*(x-X0)*PX*SS],[0,1,0]]))
            onto(F,g);return [P,B,F,N],keyhole6(F,x,y0,u,1,n*(k>.9),cx=-40,cy=140,z=.92)
        _,cl,see,bo,kn,lid,ph,k1,k2,gr=st;g=G+.24*gr;x0,x1=-1.90,.0;cab(N,x0+kn,x1+kn,g,-.36,.72,seams=.18,lid=1. if lid<.02 else 0.);sk=dress6.st
        if lid>=.02:N.solid([B4(x0+1.02,x1,g-.17,g)]);boardlid(N,x0+.10+kn,g-.06,lid*1.70)
        if cl>0:
            u,x,y0=.0062,-.66,g-3.72+2.54*cl;w=.5+.5*math.sin(ph*9) if ph else 0.;MOUTH['schlum']=.8 if see>.5 else .35;q=Sh(-.36);schlum(q,x,y0,u,1,round(-.12*(1-see)+.10*see,2));MOUTH.clear()
            if see<.6 and cl>.6:                                                   # he mops his neck
                o=On(q,x,y0,u,1);reach(o,(58,186),(112,222),(92,96-16*w),(26,22,14),False);o.solid([C([(72,70-16*w),(100,64-16*w),(116,92-16*w),(110,140-10*w),(96,170-6*w),(86,140-10*w),(74,110-16*w)])],.93);o.open([sk([(88,78-16*w),(94,110-14*w),(97,150-8*w)],1.5)],.45)
            cutat(g-.06,q);onto(F,q)
        rx0,rx1,ry,rp=.36,1.74,2.10,2.80;
        if bo>0:
            for i,(w,x,y,kk) in enumerate((('ronboy',.70,1.70,k1),('pupil2',1.29,1.76,k2))):MOUTH[w]=.9*see;yy=y-1.9*(1-bo);solo(B,lad,w,x,yy,.0046,-1,round(.02+.10*see*(1 if i else -1),2),0.,(see*.75 if i==0 and see>.2 else None));K+=keyhole6(B,x,yy,.0046,-1,kk,cx=-14,cy=164,z=.86)
            MOUTH.clear();m=(rx0+rx1)/2;B.hole([np.array([(rx0-.08,ry-.03),(m,rp),(rx1+.08,ry-.03),(rx1+.2,-.3),(rx0-.2,-.3)])])      # the ridge hides their legs
        rooftop(B,rx0,rx1,ry,rp)
        return [P,B,F,N],K
class S6:
    """in print, and it changed nothing"""
    id='fnews';soft=(1.,.72,.92,1.15);cam=((.40,1.05),(-.10,.10),(.10,.16));FALL=E[14]+.12
    def pose(s,t):x=on2(t)-s.FALL;a=0. if x<=0 else 1.66*min(1,(x/.46)**2) if x<.46 else 1.66-.10*abs(math.sin(math.pi*(x-.46)/.16))*math.exp(-8*(x-.46)) if x<.8 else 1.66;return '%.3f'%a
    def state(s,t):
        a=on2(t);x=a-SW[6];la=math.sin(a*15.7)
        if x<.20:return ('page',round(1-rise(t,CUT[5]-.02,3),2),0.,0.)
        return ('laugh',round(ss(0,1,step(t,SW[6]+.16,5)),2),round(la,2),round(math.sin(a*15.7+1.9),2))
    def draw(s,st):
        P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(-.10);k=st[0];up=st[1];bend=lambda y,j:.03*np.sin(y*2+j)
        x0,x1,y1=-1.30,1.30,3.10;yy=np.linspace(.43,y1,14)-(2.9*st[1] if k=='page' else 0)
        N.solid([np.concatenate([np.stack([x0+bend(yy,0),yy],1),np.stack([x1+bend(yy,2),yy],1)[::-1]]),np.array([(x0,.44),(x1,.44),(.42,0),(-1.22,0)])])
        if k=='page':
            d=2.9*st[1];N.open([B4(-1.18,1.18,2.80-d,2.86-d),B4(-1.18,1.18,2.74-d,2.755-d)],.42);r=np.random.RandomState(4)
            for c in(-1.18,-.36,.46):N.open([B4(c,c+.72*(1 if j%4 else .6),.52+.075*j-d,.535+.075*j-d) for j in range(5)],.38)
            N.open([B4(-.004,.004,.5-d,3.05-d)],.18);return [P,B,F,N],[]
        _,up,la,lb=st
        for i,(w,x,y,u,f,ne,co) in enumerate((('agent1',-.98,1.30,.0060,1,1,0),('owner',.06,1.26,.0058,-1,0,1),('lady',.98,1.16,.0058,-1,0,0))):
            q=la if i%2 else lb;MOUTH[{'lady':'emily'}.get(w,w)]=.55+.45*q;yy=y-2.6*(1-up)+.035*q;nd=-.16+.07*q
            solo(F if i!=1 else B,owner if w=='owner' else lady if w=='lady' else gent,*(() if w in('owner','lady') else (w,)),x,yy,u,f,nd,y=y1-.03) if w in('owner','lady') else solo(F,gent,w,x,yy,u,f,nd,0.,ne,False,co,y=y1-.03)
        MOUTH.clear()
        for x,sg in((-1.29,1),(1.29,-1)):grip(N,x,2.02,sg,.02*la,1.06)                  # the hands that hold it
        return [P,B,F,N],[]
class S7:
    """who they were clapping for"""
    id='fturk';soft=(1.,.72,.92,1.0);cam=((.35,1.15),(-.10,.06),(.10,.18));BOW=[(0,0),(V[15]+.35,.24),(V[15]+1.5,.02),(V[15]+2.3,.26),(V[15]+3.3,.02)]
    def pose(s,t):return mach(t,x=-.12,yaw=.08,k=.95,arm=arc(t,[(0,.02),(V[15]+.35,-.24),(V[15]+1.5,.10),(V[15]+2.3,-.24),(V[15]+3.3,.06)]),bow=-arc(t,s.BOW)*-1,v=1)
    def state(s,t):
        a=on2(t);x=a-SW[7]
        if x<.22:return ('clap',arc(t,s.BOW),arc(t,[(0,.02),(V[15]+.35,-.24),(V[15]+1.5,.10),(V[15]+2.3,-.24),(V[15]+3.3,.06)]),round(turn(t,SW[7],.40)[1] if x>0 else 1.,2),round(a,3),round(1-rise(t,CUT[6]+.02,6),2))
        cr_=ss(0,1,step(t,SW[7]+.18,5));kk=pop(a-KEYS[10]-.04);return ('end',round(.24-.05*ss(V[16]+.2,V[16]+.8,a)-.20*ss(KEYS[10]-.1,KEYS[10]+.3,a)+.012*math.sin(a*1.6),3),round(a%6.283,2),round(cr_,2),round(1-ss(0,1,step(t,COME,9)),3),round(kk,2))
    def draw(s,st):
        P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(-.20)
        if st[0]=='clap':
            _,bow,arm,k,t,dn=st;x0,x1=-1.30,1.34;box3(N,x0,x1,G3,-.10,1.0);g=Sh(-.36);player(g,-.08,G3-.03,.0029,1,arm,bow,plume=.6*math.sin(t*3));cutat(G3-.05,g)
            if k<.99:_warp(g,np.float32([[k,0,(1-k)*(-.08-X0)*PX*SS],[0,1,0]]))
            onto(F,g);c=lambda q:abs(math.sin(t*9.4+q))
            for i,(w,x,y,u,f) in enumerate((('agent1',-1.50,1.02,.0050,1),('lady',1.50,.98,.0050,-1))):
                b=.03*math.sin(t*9.4+i);MOUTH[{'lady':'emily'}.get(w,w)]=.5*(math.sin(t*5+i*2)>.2);d=-3.*dn
                if w=='lady':solo(B,lady,x,y+b+d,u,f,-.10)
                else:solo(B,gent,w,x,y+b+d,u,f,-.10,0.,1,False,0)
                g_=Sh(B.z);below(On(g_,x,y+b+d,u,f),w=='lady');cutat(-.10,g_);onto(B,g_);g_=Sh(B.z);applaud(On(g_,x,y+b+d,u,f),c(i*.8),118.);onto(B,g_)
            MOUTH.clear()
            for j,(x,h_,s_) in enumerate(((-1.02,.95,1),(1.02,1.55,-1),(-.96,2.35,1),(.98,2.9,-1))):
                z=(t-V[15]-h_)/1.15
                if 0<z<1:hatS(P,x+.16*z*s_,3.5+6.2*z-6.2*z*z,.74,z*5.5*s_,j%2)
            for j in range(3):
                z=((t-V[15]-.8-j*.52)*.62)
                if z>0:z%=1.;x=(-1.9 if j%2 else 1.9)*(1-z)+(-.7+.5*j)*z;roseS(P,x,2.7+4.2*z-4.2*z*z,.74,z*6+j)
            return [P,B,F,N],[]
        _,nd,ph,cr_,dz,kk=st;box3(N,-1.60,1.52,G3,-.10,1.0);u,x,y0=.0098,-.34,-.66-3.2*(1-cr_);solo(F,schlum,x,y0,u,1,nd,y=G3-.06);g=Sh(-.36);fl=stub(g,1.14,G3-.03-3.2*(1-cr_),1.45,ph);onto(F,g)
        K=keyhole6(F,x,y0,u,1,1. if cr_>.95 else 0.,cx=-40,cy=124,z=.92);return [P,B,F,N],K+[p for p in fl]
YOU=[(0,-.50),(.21,-.47),(.37,-.36),(.46,-.16),(.485,.08),(.49,.22),(.535,.28),(.54,.42),(.49,.54),(.455,.60),(.40,.80),(.30,.98),(.27,1.14),(.31,1.30),(.62,1.44),(1.08,1.58),(1.48,1.80),(1.74,2.2),(1.90,3.0),(2.02,6.2)]
def you(LP,key=1.,dz=0.,k=.58,z0=.66,zc=5.2):
    """the viewer: head, ears, neck and shoulders on the table, and a keyhole now that they know"""
    from figs import keyhole
    px=200;xo,zf=-3.2,-1.6;w,h=int(6.4*px),int(7.0*px);out=[];Q=np.array(YOU+[(-x,y) for x,y in YOU[:0:-1]],float);Q[:,1]=(Q[:,1]+.50)*k+z0;Q[:,0]*=.60
    for part in(0,1):
        T=np.zeros((h*2,w*2),np.uint8);S=[cr([tuple(q) for q in Q],n=10)] if part==0 else [np.stack([s[:,0]*.0058,s[:,1]*.0078+z0+2.56*k],1) for s in keyhole(0,0,key)] if key>0 else []
        for s in S:cv2.fillPoly(T,[np.round(np.stack([(s[:,0]-xo)*px*2,(s[:,1]+dz-zf)*px*2],1)*16).astype(np.int32)],255,cv2.LINE_AA,4)
        out.append(studio.bend(cv2.resize(T,(w,h),interpolation=cv2.INTER_AREA),LP,px,xo,zf,zc))
    return out
import studio
SC=[S1(),S2(),S3(),S4(),S5(),S6(),S7()];VER=dict(fturk=3,fchess=2,fnews=1)
LOOK=[1.2,4.6,6.2,8.4,11.3,14.1,16.0,18.8,21.6,22.4,25.0,27.0,30.6,33.0,34.4,38.6,43.6,47.0,49.4,51.6,54.4,56.6,60.2,65.0,68.4]
if __name__=='__main__':
    r=Reel(globals(),'b3',light=LIGHT,cam=MID,you=you,rt='./rt_c3');r.main()

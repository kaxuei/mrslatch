"""Episode 5 again: The crossword spy, with the finish of episode 6. Her voice and her words are the ones already posted; only the picture is new.
python3 spy6.py stills 540 1.5,4.6     quick pictures
python3 spy6.py scene 1080 1           one whole scene"""
from reel6 import *
from mixlib import layout
from dress3 import *
from cast5 import *
import dress6
from chess6 import step,pop,nods,turn,arc,rise,_warp,solo,YOU,you
from props import N as GN,WORDS,OPEN
from tex import font
# ---------------------------------------------------------------- the clock: the same recordings and pauses as ep5.py
LN=[('In nineteen forty-four, this crossword looked like a spy.','v5a',4.65,9.03,.15),('It printed the secret names for D-Day.','v5a',10.21,12.74,1.25),('Utah.','v5a',13.60,14.27,.65),('Omaha.','v5a',14.92,15.53,.50),('Overlord.','v5a',16.22,17.02,.50),('Mulberry.','v5a',17.54,18.41,.50),('Neptune.','v5a',18.95,19.74,.50),
('The invasion was five days away.','v5a',20.53,22.77,1.15),('So the spy hunters went to find the man who made it.','v5b',5.19,9.96,1.55),('He was a headmaster.','v5b',12.00,13.49,.95),('He asked them if there was a law against words.','v5b',15.55,18.68,.80),
('They let him go.','vx',29.87,30.66,1.15),('But he let his pupils fill in his puzzles.','v5b',22.89,27.05,1.05),('One of them, Ronald, was fourteen.','vx',19.43,22.74,.75),('He had been listening to the soldiers camped by the school.','vx',24.59,28.10,.70),
('The headmaster read his notebook, and told him to burn it.','v5c',5.59,10.24,1.35),('He made him swear never to tell.','v5c',11.64,14.58,1.15),('Ronald kept that secret for forty years.','v5c',16.41,19.67,1.95),('He was fifty-four when he finally told.','v5c',21.24,23.71,.90),('Now you know too.','v5c',25.68,26.92,1.90)]
V,E=layout(LN);END=round((E[19]+1.8)*24)/24
CUT=[0,V[8]-.30,V[12]-.32,V[15]-.34,V[17]-.34,END]
SW=[3.06,V[7]-.32,V[9]-.24,V[11]-.24,V[13]-.30,V[14]-.26,V[15]+2.80,V[16]-.24,V[18]-.30]      # nine swings, each one shows something else
SAY=[V[i]-.02 for i in range(2,7)]                                               # the five names, on the paper and on the wall together
GO=V[11]+.62;BURN=V[15]+3.35;KL=[V[16]+1.86,V[16]+2.22];K2=[k-.07 for k in KL];FLIP=[V[17]+.62,V[17]+1.50,V[17]+2.12,V[17]+2.74];TELL=V[18]+1.42;COME=E[18]+.35;YL=E[18]+1.42;KEYV=YL-.07
LIGHT={};snap=(-1.2,1.2)
SWS=[(SW[0],SW[1]),(SW[2],SW[3]),(SW[4],SW[5]),(SW[6],SW[7]),(SW[8],)]
def lx(t):
    i=min(len(SWS)-1,int(np.searchsorted(CUT,t+1e-6,'right'))-1);s=-1.2 if sum(len(x) for x in SWS[:i])%2==0 else 1.2;v=s
    for k in SWS[i]:
        if t>k-.3:v=lamp(t,k,s,-s)
        s=-s
    return v
# ---------------------------------------------------------------- her words, cut out of the shadow
_F=font('TeX Gyre Adventor','Bold',200)
def wide(l):return _F.getlength(l)/200-.028*(len(l)-1)
def fit(L_,x,y,w,z=.30,g=1.13):
    """lines as large as this width allows, centered on (x, y)"""
    z=min([z]+[w/wide(l) for l in L_]);n=len(L_);return [(l,x,y-.36*z+((n-1)/2-i)*g*z,round(z,4)) for i,l in enumerate(L_)]
ROWS=[('UTAH',2),('OMAHA',1),('OVERLORD',0),('MULBERRY',0),('NEPTUNE',1)];CL=.268;RX,RY=-.10-4*CL,2.70                       # the list on the paper: one square for each letter
def row(i):w,c=ROWS[i];return [(ch,RX+(c+j+.5)*CL,RY-i*.315-.072,.245) for j,ch in enumerate(w)]
A_=dict(x=-.10,y=1.70,w=2.02,z=.31);H_=dict(x=-.56,y=1.72,w=1.62,z=.28);M_=dict(x=.90,y=1.86,w=1.42,z=.27);U_=dict(x=-.74,y=1.74,w=1.36,z=.25);R1=dict(x=-.42,y=1.86,w=1.34,z=.30);D_=dict(x=-.78,y=1.82,w=1.40,z=.27);B_=dict(x=.06,y=1.50,w=1.46,z=.30);O_=dict(x=-.34,y=1.56,w=1.42,z=.30)
PG=[(fit(['In 1944,','this crossword'],**dict(A_,y=1.76,z=.29)),-1,SW[0]+.02),(fit(['looked like','a spy.'],**dict(A_,y=1.80)),SW[0]+.12,E[0]+.50),(fit(['It printed','the secret names','for D-Day.'],**dict(A_,y=1.80)),V[1]-.06,E[1]+.30)]+[(row(i),SAY[i],SW[1]+.02) for i in range(5)]+[
 (fit(['The invasion','was five','days away.'],**dict(A_,y=1.88,z=.28)),V[7]-.10,99),
 (fit(['So the','spy hunters'],**H_),V[8]-.06,V[8]+1.76),(fit(['went to find','the man'],**H_),V[8]+1.80,V[8]+3.66),(fit(['who made it.'],**H_),V[8]+3.70,SW[2]+.02),
 (fit(['He was','a headmaster.'],**M_),V[9]-.08,E[9]+.45),(fit(['He asked them','if there was'],**M_),V[10]-.06,V[10]+1.44),(fit(['a law','against words.'],**M_),V[10]+1.48,SW[3]+.02),(fit(['They let','him go.'],**M_),V[11]-.08,99),
 (fit(['But he let','his pupils'],**U_),V[12]-.06,V[12]+2.06),(fit(['fill in','his puzzles.'],**U_),V[12]+2.10,SW[4]+.02),
 (fit(['One of them,'],**R1),V[13]-.10,V[13]+.88),(fit(['Ronald,'],**dict(R1,z=.36)),V[13]+.90,V[13]+2.08),(fit(['was','fourteen.'],**R1),V[13]+2.12,SW[5]+.02),
 (fit(['He had been','listening'],x=-.98,y=1.72,w=1.12,z=.26),V[14]-.08,V[14]+1.30),(fit(['to the','soldiers'],x=.92,y=1.72,w=1.04,z=.26),V[14]+1.34,V[14]+2.36),(fit(['camped by','the school.'],x=.92,y=1.72,w=1.08,z=.26),V[14]+2.40,99),
 (fit(['The headmaster','read','his notebook,'],**D_),V[15]-.06,V[15]+2.62),(fit(['and told him','to burn it.'],**dict(D_,x=-.88,w=1.22)),SW[6]+.12,E[15]+.62),
 (fit(['He made him','swear'],**B_),V[16]-.08,V[16]+1.60),(fit(['never','to tell.'],**B_),V[16]+1.64,99),
 (fit(['Ronald kept','that secret'],**O_),V[17]-.06,V[17]+1.60),(fit(['for forty','years.'],**O_),V[17]+1.64,SW[8]+.02),(fit(['He was','fifty-four'],**O_),V[18]-.08,V[18]+1.40),(fit(['when he','finally told.'],**O_),V[18]+1.44,E[18]+.90),(fit(['Now you','know too.'],**O_),V[19]-.06,99)]
def page(t):
    o=np.zeros((H,W),np.uint8)
    for l,a,b in PG:
        a=max([a]+[w+.50 for w in SW if w+.15<a<w+.50])                             # words wait until their shadow has grown
        c=(CUT+[END])[np.searchsorted(CUT,max(a,0)+.2,'right')]
        if a-1e-6<=t<min(b,c):o=np.maximum(o,say(l,t,a,b,0 if len(l[0][0])==1 else 2))
    return o
# ---------------------------------------------------------------- small tools
sk=dress6.st
B4=lambda x0,x1,y0,y1:np.array([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],float)
def stem(s,x0,x1,y1,cx,hw,v=1.,fade=0.):
    """a shadow narrows down to the foot of the thing that throws it"""
    q=(s.z+.36)/9.96;a,b=(cx-hw)/(1-q),(cx+hw)/(1-q);t=np.linspace(0,1,18);e=t*t*(3-2*t);y=y1+(.43-y1)*t;g=Sh(s.z);g.solid([np.concatenate([np.stack([x0+(a-x0)*e,y],1),np.stack([x1+(b-x1)*e,y],1)[::-1]]),np.array([(a,.45),(b,.45),(b,near(s.z)),(a,near(s.z))])]+([B4(x0,x1,y1-.01,y1+fade)] if fade else []),v)
    if fade:k=PX*SS;Y_=lambda y:int((TOP-y*(1-q_)-LREF[1]*q_)*k);q_=(s.z-Z)/(LZ-Z);r0,r1=Y_(y1+fade),Y_(y1);g.a[r0:r1]*=np.linspace(0,1,r1-r0,dtype=np.float32)[:,None];g.a[:r0+1]=0
    onto(s,g);return s
def settle(N,S,y1,cx,hw,lo=-9.,hi=9.,L=0.):
    """from y1 down these bodies narrow together to the foot of their object. lo, hi: only what stands between them. L: where the lamp rests, so the layers meet without a ledge"""
    k=PX*SS;Q_=lambda z:(z-Z)/(LZ-Z);X_=lambda x,q:x*(1-q)+L*q;U_=lambda x,q:(x-L*q)/(1-q);R_=lambda y,q:int((TOP-y*(1-q)-LREF[1]*q)*k);E_=[];C_=[];qn=Q_(N.z);M=np.zeros_like(N.a)
    for s in S:
        q=Q_(s.z);c0,c1=max(0,int((X_(lo,q)-X0)*k)),min(s.a.shape[1],int((X_(hi,q)-X0)*k));C_.append((c0,c1));r=R_(y1,q);w=np.where(s.a[r-2,c0:c1]>.5)[0]
        if len(w):E_+=[U_(X0+(c0+w[0])/k,q),U_(X0+(c0+w[-1]+1)/k,q)]
        m=np.zeros_like(s.a);a=slice(R_(y1+.27,q),r+12);m[a,c0:c1]=s.a[a,c0:c1];z=(1-qn)/(1-q);np.maximum(M,cv2.warpAffine(m,np.float32([[z,0,(L*(qn-q*z)-X0*(1-z))*k],[0,z,(TOP*(1-z)+z*LREF[1]*q-LREF[1]*qn)*k]]),(M.shape[1],M.shape[0])),out=M)
    if not E_:return
    x0,x1=min(E_),max(E_);G=lambda q:L*q/(1-q);g=Sh(N.z);stem(g,x0+G(qn),x1+G(qn),y1+.004,cx,hw,.97,.22);n=R_(y1,qn)-2;g.a[:n]=np.minimum(g.a[:n],M[:n]);onto(N,g);f=U_(cx,qn)
    for s,(c0,c1) in zip(S,C_):                                                   # the body itself follows the same curve and ends inside it
        q=Q_(s.z);h=Sh(s.z);stem(h,x0+G(q),x1+G(q),y1+.01,X_(f,q),hw*(1-q)/(1-qn),1.);r=R_(y1,q);b=s.a[r:,c0:c1];np.minimum(b,h.a[r:,c0:c1],out=b);n=int(.42*k);b[:n]*=np.linspace(1,0,n,dtype=np.float32)[:,None];b[n:]=0
def spinS(s,a,c):
    """turn a whole layer round a point"""
    k=PX*SS;x,y=(c[0]-X0)*k,(TOP-c[1])*k;C,S=math.cos(a),math.sin(a);return _warp(s,np.float32([[C,S,x-C*x-S*y],[-S,C,y+S*x-C*y]]))
def edgeon_(s,k,x):return _warp(s,np.float32([[k,0,(1-k)*(x-X0)*PX*SS],[0,1,0]])) if k<.99 else s
_G={}
def glyph(c):
    """the outline of a letter, one unit high, and the holes in it"""
    if c not in _G:
        from PIL import Image,ImageDraw
        im=Image.new('L',(300,300),0);ImageDraw.Draw(im).text((150,230),c,font=_F,fill=255,anchor='ms');C,h=cv2.findContours((np.array(im)>127).astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);f=lambda p:np.stack([(p[:,0,0]-150)/148.,(156-p[:,0,1])/148.],1).astype(float)
        _G[c]=([f(p) for p,q in zip(C,h[0]) if q[3]<0],[f(p) for p,q in zip(C,h[0]) if q[3]>=0])
    return _G[c]
def tile(s,x,y,k,a,c,v=.98):
    """one square of a crossword with its letter cut out: a word somebody let slip"""
    r=lambda P:[rot(p*k,a,np.zeros(2))+[x,y] for p in P];o,i=glyph(c);s.solid(r([np.array([(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)])]),v);s.open(r([p*.60 for p in o]),1.);s.solid(r([p*.60 for p in i]),v) if i else 0
def arm(o,sh,el,wr,a,kind='hold',k=1.,w=(33,27,17),gown=False):
    (gownarm if gown else sleeve5)(o,sh,el,wr);hand5(o,(wr[0]+math.cos(a)*6,wr[1]+math.sin(a)*6),a,kind,k)
def puffs(s,x,y,t,r=.10,n=4):
    """pipe smoke: rings that rise, spread and thin out"""
    for i in range(n):
        q=(t*.42+i/n)%1.;s.thin([ell(x+.10*math.sin(q*5+i*2)+.10*q,y+.95*q,r*(.45+1.1*q),r*(.36+.9*q),q*2+i)],.60*(1-q)**.8*min(1,q*6))
# ---------------------------------------------------------------- the crossword on the wall
def paper(s,x0,x1,y1,wob=0.,v=.975,dy=0.):
    """a sheet of newspaper: edges that wave a little, the fold, columns of print"""
    y=np.linspace(.90,y1,16);b=lambda p:.022*np.sin(y*2.1+p)*(1+wob);X=np.linspace(0,1,16);t=.020*np.sin(X*5+1+wob);s.solid([np.concatenate([np.stack([x0+b(0),y],1),np.stack([x0+(x1-x0)*X,y1+t],1),np.stack([x1+b(2),y],1)[::-1]])],v)
def grid(s,x0,y1,c,v=.86,bold=True):
    """white squares let the lamp through, black squares do not"""
    e=c*.055;s.open([B4(x0+q*c+e,x0+(q+1)*c-e,y1-(r+1)*c+e,y1-r*c-e) for r,q in OPEN],v)
def lensS(s,x,y,r,z=1.55,a=-.9):
    """a magnifying glass over it: what lies under the lens is larger"""
    k=PX*SS;cx,cy=(x-X0)*k,(TOP-y)*k;m=cv2.warpAffine(s.a,np.float32([[z,0,cx*(1-z)],[0,z,cy*(1-z)]]),(s.a.shape[1],s.a.shape[0]),flags=cv2.INTER_LINEAR);c=np.zeros(s.a.shape,np.uint8);cv2.circle(c,(int(cx*16),int(cy*16)),int(r*k*16),255,-1,cv2.LINE_AA,4);c=c.astype(np.float32)/255;s.a[:]=s.a*(1-c)+np.clip(m*.93+.05,0,1)*c
    t=np.linspace(0,2*np.pi,90);s.solid([ribbon(np.stack([x+r*np.cos(t),y+r*np.sin(t)],1),np.full(90,r*.085))]);d=np.array([math.cos(a),math.sin(a)]);p=np.array([x,y])+d*r;s.solid([limb([tuple(p),tuple(p+d*r*.30)],[r*.075,r*.075]),limb([tuple(p+d*r*.26),tuple(p+d*r*.8),tuple(p+d*r*1.55)],[r*.12,r*.155,r*.12])]);return p+d*r*1.05
def balloon(s,x,y,k,a=0.,cable=None):
    """a barrage balloon: a fat silver fish on a cable"""
    r=lambda P:rot(np.array(P,float)*k,a,np.zeros(2))+[x,y];s.solid([r(cr([(-.50,.02),(-.36,.17),(-.05,.23),(.30,.17),(.50,.02),(.32,-.13),(-.05,-.19),(-.36,-.12)],n=8)),r(cr([(-.30,.12),(-.50,.34),(-.68,.36),(-.64,.16),(-.46,.03)],n=6)),r(cr([(-.30,-.06),(-.48,-.30),(-.66,-.32),(-.62,-.12),(-.46,.01)],n=6)),r(cr([(-.36,.05),(-.62,.10),(-.74,.0),(-.60,-.07),(-.36,-.03)],n=6))],.95);s.open([ribbon(np.array(r([(-.44,.05),(-.1,.10),(.30,.08),(.47,.02)])),[.006*k]*4),ribbon(np.array(r([(-.42,-.03),(-.1,-.06),(.30,-.05),(.46,.0)])),[.006*k]*4)],.4)
    if cable:
        p=np.array(r([(.02,-.19)]))[0];t=np.linspace(0,1,14)[:,None];c=p+(np.array(cable)-p)*t;c[:,0]+=.10*np.sin(np.pi*t[:,0]);s.solid([ribbon(c,np.full(14,.007)),ribbon(np.array([p,p+[-.10*k,.03*k]]),[.005]*2)])
def craft(s,x0,x1,y1):
    """a landing craft from the front: the ramp that will drop, high steel sides, ribs and hooks"""
    m=(x0+x1)/2;w=(x1-x0)/2;s.solid([np.array([(x0+.10,.62),(x1-.10,.62),(x1,y1),(x0,y1)]),np.array([(x0-.10,.86),(x0+.07,.74),(x0+.12,y1+.30),(x0-.05,y1+.34),(x0-.17,y1+.12)]),np.array([(x1+.10,.86),(x1-.07,.74),(x1-.12,y1+.30),(x1+.05,y1+.34),(x1+.17,y1+.12)]),B4(x0-.02,x1+.02,y1-.05,y1+.045)])
    for q in(-1,1):s.solid([ell(m+q*(w-.18),y1+.06,.05,.075)]);s.open([ell(m+q*(w-.18),y1+.065,.022,.040)],1.);s.open([ribbon(np.array([(m+q*(w-.035),.80),(m+q*(w+.0),y1-.10)]),[.008]*2),ribbon(np.array([(m+q*(w-.12),.80),(m+q*(w-.10),y1-.10)]),[.006]*2)],.42)
    s.open([B4(x0+.18,x1-.18,y1-.150,y1-.138)]+[B4(x0+.22+i*(x1-x0-.44)/14,x0+.22+i*(x1-x0-.44)/14+.035,.74,.90) for i in range(15)],.36)
def soldiers(L_,R,t,y=0.,k=1.):
    for i,(x,yy,u,f,kd) in enumerate(R):solo(L_,gi5,kd,x,yy+y+.02*math.sin(t*2.1+i*1.7),u*k,f,round(.05*math.sin(t*1.3+i*2.3),2),y=1.6)
class S1:
    """what the paper looked like, and what it knew"""
    PAP=(-.45,.92)
    id='fcross';soft=(1.,.72,.92,1.15);cam=((.35,1.05),(.12,-.08),(.10,.16))
    def pose(s,t):return '%d'%sum(on2(t)>=k-.01 for k in SAY)
    def state(s,t):
        a=on2(t)
        if a<SW[0]+.22:q=ss(.15,1.25,a);r=ss(1.65,2.7,a);return ('lens',round(.92-.84*q-.52*r,2),round(3.02+.60*q-.30*r+.03*math.sin(a*2.6),2))
        if a<SW[1]+.22:
            f=1
            for k in(SAY[1]-.1,SAY[3]-.1):f=-f if a>=k+.17 else f
            q=min([abs(math.cos(math.pi*np.clip((a-k)/.34,0,1))) for k in(SAY[1]-.1,SAY[3]-.1)]);pk=ss(E[0]+.15,E[0]+.40,a)*(1-ss(V[1]+1.0,V[1]+1.3,a));return ('spy',f,round(max(q,.06),2),round(.03+.10*ss(SAY[4],SAY[4]+.2,a)-.05*pk+nods(a,V[1]+1.35,.09,.5)+.015*math.sin(a*1.7),2),round(-.30*pk+.01*math.sin(a*2.3),2),int(a>=E[1]+.30),round(1-rise(t,SW[0]+.06,4),2))
        return ('sea',round(a,2),round(1-rise(t,SW[1]+.10,6),2))
    def draw(s,st):
        P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(-.10);F_=s.PAP
        if st[0]=='lens':
            _,x,y=st;g=Sh(-.36);paper(g,-1.36,1.12,4.55);c=2.26/GN;grid(g,-1.25,4.42,c);p=lensS(g,x,y,.56);settle(N,[g],1.0,*F_,L=-1.2);onto(F,g);h=Sh(-.10);o=On(h,p[0],p[1]-510*.0068,.0068,-1);k=lambda a,b:(-(a-p[0])/.0068,-(b-p[1])/.0068)
            sleeve5(o,k(2.15,p[1]-1.30),k(1.72,p[1]-.92),k(p[0]+.20,p[1]-.20),(48,42,26));hand5(o,k(p[0]+.12,p[1]-.12),math.atan2(-24,34),'hold',1.35);onto(N,h);return [P,B,F,N],[]
        if st[0]=='spy':
            _,f,k,nd,dy,rows,dn=st;g=Sh(-.84);u=.0094;spy5(g,-.10,-1.34-3.*dn,u,f,nd);y1=3.02+dy;cutat(y1-.20,g);edgeon_(g,k,-.10);onto(B,g);x0,x1=-1.36,1.16;paper(F,x0,x1,y1,.3);settle(N,[F],1.0,*F_,L=1.2)
            F.open([B4(x0+.12,x1-.12,y1-.13,y1-.118)],.40)
            if rows:
                for i,(w,c) in enumerate(ROWS):
                    yb=RY-i*.315
                    for j in range(8):
                        X_=RX+j*CL;on=c<=j<c+len(w)
                        if on:F.open([B4(X_+.014,X_+CL-.014,yb-.135,yb+.135)],.30);F.solid([B4(X_+.026,X_+CL-.026,yb-.123,yb+.123)],.965)
            for x,sg in((x0+.02,1),(x1-.02,-1)):grip(N,x,1.98+dy,sg,.02*nd*10*sg,.96)
            return [P,B,F,N],[]
        _,t,dn=st;a=.022*math.sin(t*1.9);g=Sh(-.36);craft(g,-1.32,1.04,2.48);spinS(g,a,(-.1,.6));b=Sh(-.84);soldiers(b,[(-.88,.40,.0052,1,0),(-.14,.46,.0051,1,0),(.58,.41,.0052,1,0)],t,-1.8*dn);p=Sh(-1.1);soldiers(p,[(-.58,1.30,.0045,1,0),(.20,1.34,.0044,1,0)],t+3,-2.2*dn);cutat(2.36,b,p);spinS(b,a,(-.1,.6));spinS(p,a*.8,(-.1,.6));p.a*=.80
        for i,(x,y,k) in enumerate(((-1.12,4.60,.74),(.28,4.86,.62),(1.22,4.34,.70))):balloon(P,x+.03*math.sin(t*.9+i),y-3.*dn*(1+.2*i)+.03*math.sin(t*1.4+i*2),k,.05*math.sin(t+i*2),(-.9+.7*i,2.9))
        settle(N,[g],1.0,*F_,L=-1.2);onto(F,g);np.maximum(P.a,p.a,out=P.a);onto(B,b);return [P,B,F,N],[]
# ---------------------------------------------------------------- the headmaster's desk
def bellS(s,x,y0,k,a=0.):
    """the hand bell: a lip, a waist, a turned handle"""
    p=np.array([(.46,0),(.46,.035),(.40,.09),(.31,.20),(.26,.34),(.235,.45),(.17,.53),(.07,.56),(.065,.60),(.085,.66),(.095,.78),(.075,.93),(.090,1.04),(.075,1.13),(.03,1.17)]);q=cr(np.concatenate([p,(p*[-1,1])[::-1]]),n=6)*k;c=np.array([0,.0]);s.solid([rot(q,a,c)+[x,y0]]);s.open([rot(ribbon(np.array([(-w,h),(0,h-.012),(w,h)])*k,[.004*k]*3),a,c)+[x,y0] for w,h in((.40,.105),(.30,.24),(.265,.36),(.235,.46))],.42);s.open([rot(ribbon(np.array([(-.052,.70),(-.060,.80),(-.044,.94)])*k,[.004*k]*3),a,c)+[x,y0]],.35)
def doffed(s,who,x,y,u,f,nod,k):
    """a spy hunter lifts his hat"""
    if k<.05:return agent5(s,who,x,y,u,f,nod)
    P=np.array([-42.,-44.]);M=lambda Q:rot(np.asarray(Q,float)+[-10*k,-(40 if who else 34)*k],-.42*k,P);h0=H5(None,nod);w=h0([M([(-64,-46)])])[0][0]          # the arm on the outside, so the bright wall is behind it
    o=agent5(s,who,x,y,u,f,nod,0.,1.);h=H5(o,nod);el=(-150+8*k,150-40*k);c=math.atan2(w[1]-el[1],w[0]-el[0]);d=np.array([math.cos(c),math.sin(c)]);sleeve5(o,(-66,184),el,tuple(w-d*30),(33,26,17));(bowlerhat if who==0 else trilbyhat)(o,lambda Q:h([M(p) for p in Q]));hand5(o,tuple(w-d*24),c,'hold',1.05);return o
class S2:
    """two men with hats, and the man they came for"""
    id='fbell';rest=True;soft=(1.,.78,.92,1.1);cam=((.35,1.05),(-.10,.10),(.10,.16));INK=(-.92,.86);BELL=(1.12,.66)
    def pose(s,t):
        x=on2(t)-SW[2]-.10;b=.13*math.exp(-2.6*x)*math.sin(2*math.pi*2.1*x) if 0<x<1.5 else 0.;p=lambda k:min(1.,max(0.,(on2(t)-k)/.42))**1.7;return '%.3f,%.2f,%.2f'%(b,p(GO),p(GO+.17))
    def state(s,t):
        a=on2(t)
        if a<SW[2]+.22:pt=ss(V[8]+3.02,V[8]+3.24,a)*(1-ss(E[8]+.15,E[8]+.4,a));lk=turn(t,V[8]+1.06,.36);return ('hunt',round(.02+nods(a,V[8]+.55,.10,.5)+.02*math.sin(a*1.5),2),lk[0],round(lk[1],2),round(-.03+nods(a,V[8]+2.2,.10,.5)-.05*pt,2),round(pt,2),round(a,2),round(1-rise(t,CUT[1]+.0,6),2))
        w=on2(t)-SW[2]-.3;sw=round(.5*math.exp(-1.5*w)*math.sin(6.5*w)+.35*nods(a,V[10]+.2,1.,.8),2) if w>0 else 0.;ask=ss(V[10]+.10,V[10]+.36,a)*(1-ss(E[10]+.25,E[10]+.5,a));tk=round(.5+.5*math.sin(a*19),1) if V[10]<a<E[10] and a%1.1<.86 else 0.
        d=ss(V[11]+.02,V[11]+.26,a);out=ss(0,1,(a-GO-.10)/.62);lk=turn(t,V[10]+2.36,.34);return ('ask',round(.04-.10*ask+nods(a,V[9]+.55,.10,.5)+.03*math.sin(a*1.4)*(1-ask),2),round(ask,2),tk,sw,lk[0],round(lk[1],2),round(d,2),round(out,2),round(-.05*ask+.02*math.sin(a*1.9),2),round(1-rise(t,SW[2]+.10,5),2),round(a,2) if ask<.5 else 0.)
    def draw(s,st):
        P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(.40)
        if st[0]=='hunt':
            _,n0,side,k,n1,pt,t,dn=st;g=Sh(-.36);bellS(g,1.24,.40,2.30,0.);settle(N,[g],.62,*s.BELL,L=-1.2);onto(F,g)
            g=Sh(-.84);x1=-.04;o=agent5(g,1,x1,.66-3.6*dn,.0056,1 if side else -1,n1)
            if pt>.03:arm(o,(58,176),(58+52*pt,206-20*pt),(58+112*pt,196-58*pt),-.42*pt,'point',.95)
            edgeon_(g,k,x1);quiet(g,-.60,.52,1.30,2.16);g2=Sh(-.36);o=agent5(g2,0,-1.06,.22-3.6*dn,.0059,1,n0);pipe5(o,n0);quiet(g2,-1.52,-.2,1.30,2.16);settle(N,[g,g2],1.06,*s.INK,L=-1.2);onto(B,g);onto(F,g2);puffs(P,-.50,3.10-3.6*dn,t);return [P,B,F,N],[]
        _,nd,ask,tk,sw,side,k,d,out,n2,dn,t=st;g=Sh(-.36);x,y0,u=1.00,-.10-3.8*dn,.0076;o=master5(g,x,y0,u,-1,nd,tk,sw)
        if ask>.03:arm(o,(66,182),(66+30*ask,262-20*ask),(66+44*ask,262-112*ask),-1.0*ask,'palm',1.05,gown=True)
        quiet(g,.12,1.66,1.44,2.32);settle(N,[g],1.10,*s.BELL,L=-1.2 if d>0 else 1.2);onto(F,g);z=.05*abs(math.sin(out*9.5))-.02*out
        g=Sh(-.84);doffed(g,1,-.56-2.5*out,1.02+z,.0047,(1 if side==0 else -1) if out<.02 else -1,n2,d);edgeon_(g,k,-.56);onto(B,g);solo(B,doffed,0,-1.24-2.3*out,.52+z,.0050,1 if out<.02 else -1,n2,d)
        if out<.02:settle(N,[B],1.04,*s.INK,L=-1.2 if d>0 else 1.2)
        puffs(P,-.62,3.0,t) if d<.05 and t else 0;return [P,B,F,N],[]
# ---------------------------------------------------------------- the pupils
CELLS=[(1,2,'U'),(2,2,'T'),(3,2,'A'),(4,2,'H'),(3,0,'O'),(3,1,'M'),(3,3,'H'),(3,4,'A'),(0,0,0),(0,1,0),(1,0,0),(5,4,0),(6,4,0),(6,3,0),(5,2,0),(6,2,0),(1,4,0),(0,4,0)];FILL=[V[12]+.95+.33*i for i in range(8)]
def easel(s,x0,y1,c,n,k=1.):
    """a blackboard on an easel: every square the pupils fill in lets the light through"""
    w,h=5*c,7*c;s.solid([limb([(x0+.10,y1+.16),(x0-.02,1.2),(x0-.06,.43),(x0-.05,near(s.z))],[.035,.038,.036,.036]),limb([(x0+w-.10,y1+.16),(x0+w+.02,1.2),(x0+w+.05,.43),(x0+w-.02,near(s.z))],[.035,.038,.036,.036])]);s.solid([B4(x0-.09,x0+w+.09,y1-h-.09,y1+.09),B4(x0-.14,x0+w+.14,y1-h-.14,y1-h-.075)],.97);s.a*=.86;s.open([B4(x0-.045,x0+w+.045,y1+.040,y1+.050),B4(x0-.045,x0+w+.045,y1-h-.050,y1-h-.040)],.4)
    for i,(r,q,ch) in enumerate(CELLS):
        X_,Y_=x0+q*c,y1-(r+1)*c;e=.012;s.open([B4(X_+e,X_+c-e,Y_+e,Y_+c-e)],.34);s.solid([B4(X_+e*1.7,X_+c-e*1.7,Y_+e*1.7,Y_+c-e*1.7)],.955)
        if ch and n[i]>0:
            v=n[i];m=(1-v)*c*.42;s.open([B4(X_+e*1.7+m,X_+c-e*1.7-m,Y_+e*1.7,Y_+c-e*1.7)],1.)
            if v>.8:o,h_=glyph(ch);f=lambda P:[p*c*.60+[X_+c/2,Y_+c/2] for p in P];s.solid(f(o));s.open(f(h_),1.) if h_ else 0
def tentS(s,x,w,y1,op=0.,v=.80):
    """an army tent: the ridge, the door flaps, the ropes and pegs"""
    s.solid([np.array([(x-w,.43),(x-w*.90,.80),(x-.02,y1),(x+.02,y1),(x+w*.90,.80),(x+w,.43)]),limb([(x,y1-.02),(x,y1+.13)],[.022,.018])],v);s.open([np.array([(x-.01,y1-.22),(x-.02-w*.30*op,.44),(x+.02+w*.24*op,.44)])],.72);s.solid([ribbon(np.array([(x-.02,y1-.03),(x-w*1.18,.45)]),[.007]*2),ribbon(np.array([(x+.02,y1-.03),(x+w*1.18,.45)]),[.007]*2)],.95);s.open([ribbon(np.array([(x-.03,y1-.12),(x-w*.52,.50)]),[.006]*2),ribbon(np.array([(x+.03,y1-.12),(x+w*.52,.50)]),[.006]*2)],.42)
PEEK=V[13]+1.92
SLIP=[(c,V[14]+.50+.20*i) for i,c in enumerate('OMAHAUTAH')]
class S3:
    """the pupils, the boy, and what he heard"""
    id='fmug';soft=(1.,.76,.92,1.1);cam=((.35,1.10),(.10,-.10),(.10,.16));MUG=(-1.0,.50);TENT=(1.06,.66)
    def pose(s,t):
        x=on2(t)-SW[4]-.12;u=1.-math.exp(-7*x)*math.cos(15*x) if x>0 else 0.;u=1. if x>.62 else u;a=on2(t);w=max([math.sin((a-k)*24)*.05*math.exp(-9*(a-k)) if 0<a-k<.25 else 0 for k in FILL[::2]]+[0,shiver(x,.07,2.4,4.) if x<.8 else 0],key=abs);return '%.2f,%.3f'%(u,w)
    def state(s,t):
        a=on2(t)
        if a<SW[4]+.22:
            n=tuple(round(pop(a-k),2) for k in FILL);i=sum(a>=k-.16 for k in FILL)-1;j=min(max(i,0),7);p=np.array(CELLS[j][:2],float);q=np.array(CELLS[max(j-1,0)][:2],float);z=ss(0,1,(a-FILL[j]+.16)/.16);c=q+(p-q)*z;return ('class',n,round(float(c[0]),2),round(float(c[1]),2),round(ss(FILL[0]-.42,FILL[0]-.18,a)*(1-ss(FILL[7]+.4,FILL[7]+.62,a)),2),tuple(round(.04*math.sin(a*1.5+i*1.9)+nods(a,V[12]+.5+i*.7,.12,.45),2) for i in range(4)),tuple(round(1-rise(t,CUT[2]+.0+.10*i,5),2) for i in range(4)))
        if a<SW[5]+.22:g=arc(t,[(0,.02),(V[13]+.95,-.10),(V[13]+1.5,.04),(V[13]+2.20,.12),(V[13]+2.9,.0)]);return ('ron',g,round(1-rise(t,SW[4]+.08,5),2),round(ss(V[13]+1.0,V[13]+1.25,a)*(1-ss(V[13]+1.75,V[13]+2.0,a)),2),round(.02*math.sin(a*1.7),2),round(1-rise(t,PEEK,4),2),round(-.16+.20*ss(PEEK+.42,PEEK+.62,a)+.03*math.sin(a*2.2),2) if a>PEEK else 0.)
        wr=ss(V[14]+1.95,V[14]+2.2,a);tk=lambda p:round(.5+.5*math.sin(a*17+p),1) if a<E[14]+.1 else 0.;tl=[]
        for i,(c,k) in enumerate(SLIP):
            z=(a-k)/1.25
            if 0<z<1:tl.append((c,round(z,3),i))
        first=(a-V[14])%1.7<.85;return ('camp',round(-.10+.06*wr+.02*math.sin(a*2),2),round(wr,2),round(a%6.283,2) if wr>.6 else 0.,tk(0) if first else 0.,0. if first else tk(1),tuple(tl),round(1-rise(t,SW[5]+.08,5),2),round(.05*math.sin(a*2.4),2))
    def draw(s,st):
        P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(.40)
        if st[0]=='class':
            _,n,r,q,up,nd,dn=st;c=.198;ex,ey=.60,3.96;easel(N,ex,ey,c,n)
            for i,(kd,x,y0,u,f) in enumerate(((1,-.98,.98,.0054,1),(3,-.14,.92,.0054,1))):solo(B,pupil5,kd,x,y0-3.8*dn[i],u,f,nd[i])
            B.a*=.80
            g=Sh(-.36);pupil5(g,0,-1.24,-.16-3.*dn[2],.0058,1,nd[2]);onto(F,g);g=Sh(-.36);x,y0,u=-.42,-.22-3.*dn[3],.0058;o=pupil5(g,2,x,y0,u,1,nd[3]-.10*up)
            if up>.03:
                T=np.array([(ex+(q+.62)*c-x)/u,510-(ey-(r+.62)*c-y0)/u]);R0=np.array([58.,300.]);h=R0+(T+[-34,22]-R0)*up;arm(o,(50,178),((50+h[0])/2+16,(178+h[1])/2+34),tuple(h),-.62,'pinch',.95,w=(28,22,14));e=h+np.array([math.cos(-.62),math.sin(-.62)])*30;o.solid([limb([tuple(e+[-34,-46]),tuple(e),tuple(e+[14,18])],[3.6,3.6,.5])])
            onto(F,g);quiet(F,-1.52,.06,1.30,2.16);settle(N,[F,B],1.02,*s.MUG,-2.9,.86,L=-1.2);return [P,B,F,N],[]
        if st[0]=='ron':
            _,nd,dn,tp,sw,pk,pn=st;u,x,y0=.0094,-.44,-1.06-3.4*dn;g=Sh(-.36);o=ron5(g,x,y0+.02*tp,u,1,nd+sw)
            quiet(g,-1.12,.26,1.40,2.34);settle(N,[g],1.16,*s.MUG,L=1.2);onto(F,g);solo(B,gi5,0,1.24,.30-1.3*pk,.0033,-1,pn) if pk<.98 else 0;tentS(B,1.14,.52,1.50,0.,.86);settle(N,[B],.56,*s.TENT,.4,2.9,L=1.2);return [P,B,F,N],[]
        _,nd,wr,ph,t0,t1,tl,dn,sw=st;tentS(P,.96,.92,3.62-1.2*dn,.7,.62);u,x,y0=.0076,-1.04,-.34;g=Sh(-.36);o=ron5(g,x,y0,u,1,nd,0.)
        if wr<.97:k=1-wr;arm(o,(-30,186),(-84,150*k+250*wr),(-46,52*k+300*wr),-1.15*k+.4*wr,'palm',1.05,w=(27,22,14)) if k>.3 else 0
        if wr>.05:
            w=wr;o.solid([np.array([(60,300-60*w),(150,268-60*w),(168,330-60*w),(78,364-60*w)],float)],.99);o.open([sk([(72,318-60*w),(156,286-60*w)],1.4),sk([(76,332-60*w),(140,308-60*w)],1.2)],.42);j=5*math.sin(ph*13);arm(o,(48,190),(66,330-40*w),(104+j,262-62*w),.35,'pinch',.95,w=(27,22,14));e=np.array([134+j,270-62*w]);o.solid([limb([tuple(e+[-16,-44]),tuple(e),tuple(e+[6,18])],[3.6,3.6,.5])])
        quiet(g,-1.52,-.36,1.28,2.10);settle(N,[g],1.02,*s.MUG,L=-1.2);onto(F,g)
        g=Sh(-.36);gi5(g,0,.56,.20-3.6*dn,.0052,1,.05+sw,t0);quiet(g,.2,1.1,1.28,2.1);g1=g;g=Sh(-.36);gi5(g,1,1.24,.16-3.6*dn,.0053,-1,.04-sw,t1);quiet(g,.8,1.7,1.28,2.1);settle(N,[g1,g],.98,*s.TENT,L=-1.2);onto(F,g1);onto(F,g);quiet(F,.44,1.42,1.28,2.10)
        for c,z,i in tl:a=np.array([.40,3.02]);b=np.array([-.62,2.98]) if i<5 else np.array([-.16,2.30]);m=np.array([-.10,4.55-.12*(i%3)]);p=(1-z)**2*a+2*z*(1-z)*m+z*z*b;tile(P,p[0],p[1],.215*(min(1,z*5)*min(1,(1-z)*5+.35)),.5*math.sin(i*2.1+z*5),c)
        return [P,B,F,N],[]
# ---------------------------------------------------------------- the notebook
def flamesS(s,x,w,y,h,t,v=.66):
    """tongues of fire over the edge of a book: dark at the rim, light in the middle"""
    T=[(-.33,.56,.36,-.10),(-.10,1.0,.50,.12),(.20,.78,.44,.16),(.40,.42,.28,-.08),(.02,.50,.80,0.)];I=[]
    for i,(c,k,b,ln) in enumerate(T):
        k*=1+.16*math.sin(t*9+i*2.4)+.08*math.sin(t*21+i);q=.10*math.sin(t*6.5+i*1.7);xx=x+c*w;H_=h*k;b*=w;O=[(-.40,0),(-.52,.10),(-.52,.22),(-.40,.36),(-.20,.50),(-.12+ln,.64),(-.10+ln*2.2,.80),(.06+ln*4,1.0),(.10+ln*2.6,.82),(.16+ln,.66),(.32,.50),(.48,.32),(.52,.18),(.42,.06),(.36,0)]
        f=lambda m,n_:cr([tuple((xx+a*b*m+q*max(0,v)**1.7*n_,y-.05+v*H_*n_)) for a,v in O],n=6);s.thin([f(1.,1.)],v);I.append(f(.62,.66))
    s.open(I,.70);s.open([(p-[x,y-.05])*[.70,.60]+[x,y-.05] for p in I],.55);s.solid([ell(x+w*(.7*math.sin(i*2.3+t*2)),y+h*((t*.8+i*.23)%1.)*1.35,.012,.016) for i in range(5)],.8);return []
def bookS(s,x0,x1,y1,cut=0.,t=0.,cross=False):
    """a book from the front. cut: how much of it is gone, with a ragged edge"""
    y=y1-(y1-.43)*cut;X=np.linspace(x0,x1,40);r=(.05*np.sin(X*17+t*2)+.035*np.sin(X*41+1)) if cut>.01 else 0*X;s.solid([np.concatenate([np.stack([X,y+r],1),np.array([(x1,.42),(x0,.42)])])]);s.open([B4(x0+.10,x0+.112,.45,y-.10),B4(x0+.17,x1-.08,.60,.612)]+([B4(x0+.17,x1-.08,y1-.10,y1-.088),B4(x0+.17,x0+.182,.60,y1-.09),B4(x1-.09,x1-.08,.60,y1-.09)] if cut<.05 else []),.40)
    if cross:m=(x0+x1)/2+.04;s.open([B4(m-.030,m+.030,y1-.62,y1-.18),B4(m-.13,m+.13,y1-.36,y1-.30)],1.)
class S4:
    """read, burn, swear"""
    id='fnote';soft=(1.,.76,.92,1.1);cam=((.35,1.10),(-.10,.10),(.12,.18));DISH=(-.74,.62);BIB=(1.10,.50)
    def pose(s,t):
        a=on2(t);b=min(1.,max(0.,(a-BURN)/1.9));b=round(b,2);k=[]
        for q in KL:
            x=a-q;k.append('-1' if x<-.34 else '%.2f'%(2.4*(1-((x+.34)/.34)**2)) if x<0 else '%.3f'%(.09*abs(math.sin(math.pi*x/.13))*math.exp(-9*x)) if x<.26 else '0')
        return '%.2f,%s'%(b,','.join(k))
    def state(s,t):
        a=on2(t)
        if a<SW[6]+.22:rd=ss(V[15]+.35,V[15]+.65,a);return ('read',round(.06+.10*rd+.04*math.sin(a*5.5)*rd,2),round(rd,2),round(.12+.10*ss(V[15]+1.6,V[15]+2.0,a)+.015*math.sin(a*2),2),round(1-rise(t,CUT[3]+.0,6),2),int(V[15]+1.60<a)+int(V[15]+2.2<a))
        if a<SW[7]+.22:p=ss(SW[6]+.30,SW[6]+.52,a);return ('burn',round(p,2),round(min(1.,max(0.,(a-BURN)/1.9)),2),round(a,2),round(.05+nods(a,V[15]+3.6,.10,.45),2),round(.20+.02*math.sin(a*2.4),2),round(1-rise(t,SW[6]+.08,5),2))
        h=ss(V[16]+.12,V[16]+.36,a);sh_=ss(V[16]+1.55,V[16]+1.80,a);return ('swear',round(h,2),round(sh_,2),round(.02*math.sin(a*1.8),2),round(pop(a-KL[0]),2),round(pop(a-KL[1]),2),round(1-rise(t,SW[7]+.08,5),2))
    def draw(s,st):
        P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(.30)
        if st[0]=='read':
            _,nd,rd,rn,dn,pg=st;x,y0,u=-.82,-.16-3.6*dn,.0078;g=Sh(-.36);o=master5(g,x,y0,u,1,nd,0.,.06*pg);quiet(g,-1.52,-.08,1.38,2.30);k=1-rd;Y=130*k;J=-16
            o.solid([np.array([(96+J,150+Y),(180+J,120+Y),(196+J,214+Y),(110+J,246+Y)],float),np.array([(180+J,120+Y),(196+J,116+Y),(214+J,206+Y),(196+J,214+Y)],float)],.99);o.open([sk([(104+J,170+Y),(176+J,144+Y)],1.5),sk([(108+J,186+Y),(178+J,160+Y)],1.3),sk([(180+J,122+Y),(196+J,212+Y)],2.)],.5)
            if pg:q=(-1)**pg*8;o.solid([np.array([(180+J,120+Y),(150+J+q,92+Y),(166+J+q,180+Y),(196+J,214+Y)],float)],.86)
            arm(o,(56,186),(88,330+Y*.2),(122,250+Y),-.75,'hold',1.05,gown=True);settle(N,[g],1.02,*s.DISH,L=-1.2);onto(F,g);solo(B,ron5,1.26,-.30-3.6*dn,.0059,-1,rn,0.,False);settle(N,[B],.92,*s.BIB,L=-1.2);return [P,B,F,N],[]
        if st[0]=='burn':
            _,p,b,t,nd,rn,dn=st;x,y0,u=-.86,-.10,.0074;g=Sh(-.36);o=master5(g,x,y0,u,1,nd,0.,.3*math.sin(t*3)*math.exp(-(t-SW[6])*1.2))
            if p>.03:arm(o,(60,176),(60+66*p,206),(60+122*p,196+6*p),.62*p,'point',1.05,gown=True)
            quiet(g,-1.58,-.20,1.38,2.26);settle(N,[g],1.02,*s.DISH,L=1.2);onto(F,g);solo(B,ron5,1.24,-.36,.0060,-1,rn,0.,False);settle(N,[B],.86,*s.BIB,L=1.2);x0,x1,y1=.02,.82,1.80;fl=[]
            if b<.97:
                bookS(N,x0,x1,y1-2.6*dn,b,t);ye=y1-(y1-.43)*b
                if b>.0:h=1.5*min(1,b*7)*(1-.5*b);fl=flamesS(F,(x0+x1)/2,(x1-x0)*1.02,ye,h,t);puffs(P,(x0+x1)/2-.05,ye+h*.9,t*1.6,.16,5)
            return [P,B,F,N],fl
        _,h,sh_,sw,k1,k2,dn=st;u,x,y0=.0066,-.98,.62-3.6*dn;g=Sh(-.84);o=master5(g,x,y0,u,1,.05+sw,0.,.1*sw)
        if sh_>.03:arm(o,(58,182),(92,196+50*(1-sh_)),(64,100+150*(1-sh_)),-1.42,'point',1.0,gown=True)
        onto(B,g);K=keyhole6(B,x,y0,u,1,k1,cx=-44,cy=196,z=.92);v,x2,y2=.0062,.98,.40-3.6*dn;g=Sh(-.36);o=ron5(g,x2,y2,v,-1,.02-sw,0.,False,False,False);arm(o,(52,190),(96,236),(124,190-40*(1-h)),.16,'flat',1.10)
        if h>.03:arm(o,(-46,190),(-86,162),(-80,150-94*h),-1.50,'palm',1.10)
        onto(F,g);K+=keyhole6(F,x2,y2,v,-1,k2,cx=-16,cy=176,z=.90);G_=Sh(-.10);bookS(G_,-.80,.92,2.36);m=.06;G_.open([B4(m-.024,m+.024,1.93,2.21),B4(m-.095,m+.095,2.085,2.133)],.75);settle(N,[B],.86,*s.DISH,L=-1.2);settle(N,[F,G_],.86,*s.BIB,-.95,2.9,L=-1.2);onto(N,G_);return [P,B,F,N],K
# ---------------------------------------------------------------- forty years
class S5:
    """one boy, one key, forty years"""
    id='fclock';soft=(1.,.76,.92,1.1);cam=((.35,1.20),(.10,-.06),(.10,.18));CLK=(-.58,1.18)
    def pose(s,t):
        a=on2(t);y=sum(a>=k-.01 for k in FLIP);h=0.
        for k in FLIP:h+=min(1.,max(0.,(a-k+.30)/.42))
        x=a-YL;v='-1' if x<-.38 else '%.2f'%(2.6*(1-((x+.38)/.38)**2)) if x<0 else '%.3f'%(.09*abs(math.sin(math.pi*x/.13))*math.exp(-9*x)) if x<.26 else '0';x=a-FLIP[1]+.02;m='0' if x<0 else '%.2f'%(2.8*(x/.34)**2) if x<.34 else '-1'
        return '%.3f,%.3f,%d,%s,%s'%((.30+h*1.25)%1,(.62+h*3)%1,y,v,m)
    def state(s,t):
        a=on2(t)
        if a<SW[8]+.22:
            w,k=turn(t,FLIP[1]-.12,.40);lf=[]
            for i,q in enumerate(FLIP):
                z=(a-q)/1.0
                if 0<=z<1:lf.append((i,round(z,3)))
            return ('years',w,round(k,2),round(.04+.02*math.sin(a*1.6)+nods(a,V[17]+.9,.08,.5),2),tuple(lf),round(1-rise(t,CUT[4]+.0,6),2),1.)
        tl=[]
        for i,c in enumerate('UTAHOMAHAOVERLORD'):
            z=(a-TELL-.09*i)/1.7
            if 0<z<1:tl.append((c,round(z,3),i))
        tk=round(.5+.5*math.sin(a*16),1) if TELL-.05<a<E[18]+.55 else 0.;return ('end',round(.02-.09*ss(TELL-.3,TELL,a)+.05*ss(E[18]+.6,E[18]+1.0,a)-.10*ss(V[19]-.1,V[19]+.25,a)+.012*math.sin(a*1.5),3),tk,tuple(tl),round(1-rise(t,SW[8]+.08,5),2),round(1-ss(0,1,step(t,COME,9)),3),round(pop(a-YL-.04),2))
    def draw(s,st):
        P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(.30);x=-.36
        if st[0]=='years':
            _,w,k,nd,lf,dn,ky=st;g=Sh(-.36);u,y0=((.0092,-1.06),(.0088,-.76))[w];y0-=3.4*dn;(ron5,ronman)[w](g,x,y0,u,1,nd);quiet(g,-1.06,.38,1.18,2.02);K=[]
            if k>.9 and dn<.02:K=keyhole6(F,x,y0,u,1,ky,cx=-44,cy=(136,142)[w],z=.80)
            settle(N,[g],1.10,*s.CLK,L=-1.2);edgeon_(g,k,x);onto(F,g)
            for i,z in lf:a=np.array([1.30,1.35]);p=a+[-.5*z*(1 if i%2 else -.35)+.2*math.sin(z*6),3.6*z-2.1*z*z];q=.46*(1-.2*z);c=max(.12,abs(math.cos(z*7+.3)));r=lambda P_:[rot(np.asarray(e_,float)*[q,q*c],.6*math.sin(z*5+i),np.zeros(2))+p for e_ in P_];P.solid(r([B4(-.5,.5,-.43,.43)]),.92);P.open(r([B4(-.5,.5,.24,.26)]),.5);[P.open(r([o_*.30+[(j-1.5)*.21,-.06] for o_ in glyph(ch)[0]]),1.) for j,ch in enumerate(str(1944+10*i))]
            return [P,B,F,N],K
        _,nd,tk,tl,dn,dz,kk=st;g=Sh(-.36);u,y0=.0090,-.80-3.4*dn;ronold(g,x,y0,u,1,nd,tk);quiet(g,-1.06,.38,1.18,2.02);settle(N,[g],1.10,*s.CLK,L=1.2);onto(F,g);K=keyhole6(F,x,y0,u,1,1. if dn<.02 else 0.,cx=-46,cy=150,z=.80)
        for c,z,i in tl:an=.55+.9*math.sin(i*2.4);r=1.9*z**.8;p=np.array([.14,3.40])+[r*math.cos(an)*.95+.15*z,r*math.sin(an)*.72+.25*math.sin(z*4+i)];tile(P,p[0],p[1],.25*min(1,z*4)*(1-.55*max(0,z-.6)/.4),1.2*math.sin(i*1.3)*z,c,.97)
        return [P,B,F,N],K
SC=[S1(),S2(),S3(),S4(),S5()];VER=dict(fcross=2,fbell=1,fmug=1,fnote=2,fclock=4)
LOOK=[.6,2.2,3.7,5.2,7.4,10.8,14.6,16.4,18.4,21.2,23.6,26.0,28.6,30.2,32.4,33.1,35.2,37.6,39.6,41.4,43.4,45.4,49.0,51.6,52.8,54.2,56.6,58.8,60.6,63.0,64.6,66.0,68.6]
def you(LP,key=1.,dz=0.,_y=you):
    """the viewer sits a little further back here, so the key ends right at the keyhole"""
    return _y(LP,key,dz,.53)
if __name__=='__main__':
    r=Reel(globals(),'b5',light=LIGHT,cam=MID,you=you,rt='./rt_x5');r.main()

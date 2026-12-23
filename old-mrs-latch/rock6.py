"""Episode 4 again: The rock, with the finish of episode 6. Her voice and her words are the ones already posted; only the picture is new.
python3 rock6.py stills 540 1.5,4.6     quick pictures
python3 rock6.py scene 1080 1           one whole scene"""
from reel6 import *
from mixlib import layout
from dress3 import *
from troll6 import *
from rock4 import *
from chess6 import P3,P1,step,pop,nods,turn,arc,rise,_warp
from cast2 import bird,gull
# ---------------------------------------------------------------- the clock: the same recordings and pauses as ep4.py
LN=[('These two rocks were almost home.','v4a2',5.50,8.48,.15),('They were trolls.','v4a',7.07,8.23,1.30),('Husband and wife.','v4a2',11.49,13.07,.45),
('Trolls only walk at night.','v4a',10.53,12.55,1.05),('One touch of sunlight, and they turn to stone.','v4a2',19.50,22.66,.55),
('One night, they saw a ship.','v4a2',24.65,26.71,1.75),('A big one, with three masts.','v4a2',28.20,30.39,.55),('She said it was too heavy.','v4b',4.04,5.99,.95),('He said, just one ship.','v4b',7.11,9.31,.50),
('So they waded out, and they pulled.','v4b',10.14,13.45,.85),('All night long, they pulled.','v4b',14.35,16.44,1.35),('Then the sky turned pink.','v4b',17.46,19.02,1.45),('She said, leave it.','v4b',19.70,20.70,.55),('He said, we\u2019re almost home.','v4b',21.57,23.51,.55),
('She could have run.','v4b',24.36,25.34,1.10),('She stayed.','v4b',26.34,27.13,.95),('They\u2019re still standing there, off the south coast of Iceland,','v4c',4.30,9.11,3.35),('with the ship between them.','v4c',9.92,11.58,.40),
('So, rule one.','v4c',15.08,17.48,1.15),('Steal smaller ships.','v4c',18.70,20.73,.45)]
V,E=layout(LN);END=round((E[19]+2.4)*24)/24
SUN=E[15]+.60;CUT=[0,V[5]-.45,V[10]-.62,SUN+1.70,END]
SW=[E[0]+.10,V[6]-.36,V[9]-.34,V[14]-.46,V[17]-.26]                                      # five swings, each one shows something else
FLASH=V[4]+1.66;PULL=V[9]+2.10;HV=[V[10]+.10,V[10]+1.05,V[10]+2.00,V[11]+1.62,V[13]+.62];LET=V[12]+.12;BACK=V[15]-.10;COME=E[19]+.05;BOAT=V[18]+1.6;WAKE=V[19]+.42
LIGHT=dict(key=2.60,fill=.33,tint=(.72,.68,.92),ref=1.35);snap=(-1.2,1.2)
SWS=[(SW[0],),(SW[1],SW[2]),(SW[3],),(SW[4],)]
def lx(t):
    i=min(len(SWS)-1,int(np.searchsorted(CUT,t+1e-6,'right'))-1);s=-1.2 if sum(len(x) for x in SWS[:i])%2==0 else 1.2;v=s
    for k in SWS[i]:
        if t>k-.3:v=lamp(t,k,s,-s)
        s=-s
    return v
# ---------------------------------------------------------------- her words, cut out of the sea
W2=dict(x=0.,z=.290,up=.10)
PG=[(P3('These two rocks','were almost home.',**dict(W2,z=.272)),-1,SW[0]+.04),(P1('They were trolls.',z=.315,y=1.28),V[1]-.06,V[2]-.10),(P1('Husband and wife.',z=.300,y=1.28),V[2]-.06,V[3]-.14),(P3('Trolls only','walk at night.',**W2),V[3]-.06,V[4]-.10),
 (P3('One touch','of sunlight,',**W2),V[4]-.06,V[4]+1.54),(P3('and they turn','to stone.',**W2),V[4]+1.58,99),
 (P3('One night,','they saw a ship.',**dict(W2,z=.28)),V[5]-.06,SW[1]+.04),(P3('A big one,','with three masts.',**dict(W2,z=.272)),V[6]-.06,V[7]-.12),(P3('She said it was','too heavy.',**dict(W2,z=.28)),V[7]-.06,V[8]-.10),(P3('He said,','just one ship.',**W2),V[8]-.06,SW[2]+.04),
 (P3('So they','waded out,',**W2),V[9]-.06,V[9]+2.04),(P1('and they pulled.',z=.315,y=1.28),V[9]+2.08,99),
 (P3('All night long,','they pulled.',**W2),V[10]-.06,V[11]-.14),(P3('Then the sky','turned pink.',**W2),V[11]-.06,V[12]-.12),(P3('She said,','leave it.',**W2),V[12]-.06,V[13]-.10),(P3('He said, we\u2019re','almost home.',**W2),V[13]-.06,SW[3]+.04),
 (P3('She could','have run.',**W2),V[14]-.06,V[15]-.12),(P1('She stayed.',z=.36,y=1.28),V[15]-.06,SUN+.10),
 (P3('They\u2019re still','standing there,',**W2),V[16]-.06,V[16]+2.44),(P3('off the south coast','of Iceland,',**dict(W2,z=.252)),V[16]+2.48,SW[4]+.04),(P3('with the ship','between them.',**W2),V[17]-.02,V[18]-.16),(P1('So, rule one.',z=.330,y=1.28),V[18]-.06,V[19]-.14),(P3('Steal','smaller ships.',**dict(W2,z=.30)),V[19]-.06,99)]
def page(t):
    o=np.zeros((H,W),np.uint8)
    for l,a,b in PG:
        c=(CUT+[END])[np.searchsorted(CUT,max(a,0)+.2,'right')]
        if a-1e-6<=t<min(b,c):o=np.maximum(o,say(l,t,a,b))
    return o
# ---------------------------------------------------------------- the sea, the sky, and how they move
def crest(L,y,t,d=-1,k=1.):
    """a wave that breaks at the end of the sea, away from the middle. L: where it ends, d: which way it breaks"""
    b=1+.10*math.sin(t*1.5+(d>0)*1.7);h=.36*b*k;e=.03*math.sin(t*1.5+.9);q=lambda a,c:(L-d*a,y+c)
    return [q(.74,0),q(.56,.05*h/.36),q(.40,.42*h),q(.24,.86*h),q(.08,1.04*h),q(-.055-e,.92*h),q(-.125-e,.60*h),q(-.115-e,.34*h),q(-.06,.52*h),q(.015,.56*h),q(.055,.30*h),q(.035,-.12),q(.02,-.36)]
def swell(s,t,y=1.72,am=.045,v=.985,L=-1.44,R=1.44,kl=1.,kr=.8):
    """the sea they stand in. It never runs from edge to edge: it ends in a breaking wave, and from there it falls away to where the real thing stands. L, R: its ends. Beyond 2 it runs out of the picture"""
    a,z=max(L+.70,-2.4) if L>-2 else -2.4,min(R-.70,2.4) if R<2 else 2.4;x=np.linspace(a,z,260);f=np.clip((x-a)/.3,0,1)*np.clip((z-x)/.3,0,1) if R<2 else np.clip((x-a)/.3,0,1)
    q=y+f*(am*np.sin(x*3.3-t*1.5)+am*.55*np.sin(x*7.1+t*2.1)+am*1.1*np.maximum(0,np.sin(x*3.3-t*1.5))**5);side=lambda e,d:[(e-d*.05,.94),(e-d*.13,.66),(e-d*.17,.43),(e-d*.22,.18),(e-d*.28,-.10)]
    lf=cr(np.array(crest(L,y,t,-1,kl)+side(L,-1),float),False,8);rt=cr(np.array(crest(R,y,t,1,kr)+side(R,1),float),False,8) if R<2 else np.array([(2.4,y),(2.4,-.10)]);s.solid([np.vstack([np.stack([x,q],1),rt,lf[::-1]])],v)
    for e,d,k in((L,-1,kl),(R,1,kr)):
        if abs(e)>2:continue
        c=np.array(crest(e,y,t,d,k),float);s.open([ribbon(cr(c[[2,3,4,5]]+[d*.0,-.055],False,10),.010*np.sin(np.pi*np.linspace(.05,.95,31))),ribbon(cr(c[[1,2,3,4]]+[-d*.0,-.13],False,10),.008*np.sin(np.pi*np.linspace(.05,.95,31)))],.42)
        for m in range(3):                                                                 # drops off the top of it
            p=(t*.75+m/3+(d>0)*.2)%1.;s.solid([ell(e+d*(.12+.14*p),y+.30*k+.12*p-.34*p*p-.05*m,.016*(1-.5*p),.020*(1-.5*p))],v)
    for k in range(3):
        yy=q-.085-.05*k-.012*np.sin(x*5+k*2-t*1.1);m=(np.sin(x*(4.1+k*.7)-t*(1.2+.3*k)+k*2.1)>.30+.15*k);i=np.where(np.diff(np.concatenate([[0],m.astype(int),[0]])))[0].reshape(-1,2);w=[ribbon(np.stack([x[a:b],yy[a:b]],1),.0085*np.sin(np.pi*np.linspace(.03,.97,b-a))) for a,b in i if b-a>9]
        if w:s.open(w,.42-.08*k)
def wade(*S,L=-1.44,R=1.44,k=1.):
    """what is under water is not seen, and whoever stands in it goes in between its two ends, with a round flank"""
    cutat(1.42,*S)
    for e,d in((L,-1),(R,1)):
        if abs(e)>2:continue
        q=cr(np.array([(e-d*.16,1.30),(e-d*.13,1.62),(e-d*.07,1.90*k+.0),(e+d*.06,2.16*k),(e+d*.30,2.40*k),(e+d*.70,2.56*k)],float),False,10);q=np.vstack([q,[(e+d*2,2.56*k),(e+d*2,.2),(e-d*.16,.2)]])
        for s in S:s.hole([q])
def moon(x,y,r):a=np.linspace(.42*math.pi,1.58*math.pi,40);b=np.linspace(1.50*math.pi,.50*math.pi,40);return np.vstack([np.stack([x+r*np.cos(a),y+r*np.sin(a)],1),np.stack([x+r*.36+r*.86*np.cos(b),y+r*.86*np.sin(b)],1)])
def cloud(s,x,y,k=1.,m=True):
    """a cloud with the moon cut out of it"""
    P=[ell(x+a*k,y+b*k,c*k,d*k) for a,b,c,d in((-.56,-.08,.20,.12),(-.30,.05,.30,.22),(.06,.14,.36,.30),(.40,.04,.28,.20),(.66,-.07,.18,.11))]+[C_(np.array([(-.74,-.16),(-.4,-.21),(.0,-.19),(.45,-.22),(.82,-.15),(.6,-.02),(-.5,-.02)])*k+[x,y])];s.solid(P,.95)
    s.open([ribbon(cr(np.array(p)*k+[x,y],False,8),.008*k*np.sin(np.pi*np.linspace(.04,.96,17))) for p in([(-.52,-.02),(-.36,.10),(-.18,.12)],[(.36,.08),(.48,.04),(.58,-.03)],[(-.30,-.12),(-.05,-.10),(.22,-.13)])],.38);return [moon(x+.05*k,y+.12*k,.21*k)] if m else []
def C_(p):return cr([tuple(q) for q in p],n=8)
def squash(s,k,x):
    if k<.995:_warp(s,np.float32([[k,0,(1-k)*(x-X0)*PX*SS],[0,1,0]]))
def blink(t,*K):return 0. if any(k<=t<k+.10 for k in K) else 1.
def talk(t,a,b,f=17):return round(.35+.65*abs(math.sin((t-a)*f*.5)),2) if a<=t<b else 0.
q2=lambda t:round(t,3)
def rocks(F,ship=False,y=-.10,ex=0.):
    """what the light leaves: hers on the left, his on the right"""
    stone4(F,1,-.98-ex,y,1.80);stone4(F,0,1.00+ex,y,1.86)
    if ship:stone4(F,2,.04,y+.70,1.40)
    wade(F,k=.80)
XA,XB,Y0,U,XS=-.82,1.57,.13,.0049,.46                                                          # where they stand: she in front of the ship, he behind it
TR=.20
def hauling(B,F,xa,xb,xs,ys,K,off,tight,ph,let=0.,rope=True):
    """her fists on the rope, his on the rail"""
    bow=(xs-.80*K,ys+.50*K);a=On(B,xa,Y0-.5*off,U,1);b=On(B,xb,Y0+.03*ph-.5*off,U,-1);g=lambda x,y:(xa+x*U,(BASE-y)*U+Y0-.5*off)
    if rope and let<1:p,q=g(112,176),g(62,200);z=.10*(1-tight);rope4(F,[bow,((bow[0]+p[0])/2,(bow[1]+p[1])/2-z-.3*let),(p[0],p[1]-.5*let),(q[0],q[1]-.5*let),(xa+.10,q[1]+.10-.5*let)],.019)
    if let<.5:paw(a,(40,250),(80,262),(108,180),'fist',w=(34,30,23));paw(a,(20,260),(30,280),(60,204),'fist',w=(34,30,23))
    paw(b,(80,260),(150,268),(188,176),'fist',w=(46,40,27));paw(b,(80,280),(200,280),(222,192),'fist',w=(46,40,27))
class S1:
    """two rocks, and who they are"""
    id='frock';soft=(1.,.70,.95,1.25);cam=((.20,1.00),(-.08,.06),(.08,.16))
    def pose(s,t):return '0,-9,0'
    def dawn(s,t):
        a=V[4]+.55
        if t<a:return None
        e=float(np.interp(t,[a,V[4]+1.15,FLASH,FLASH+.24,FLASH+1.62,FLASH+2.1,99],[2.9,1.62,1.50,.06,.02,2.9,2.95]));return round(e,3) if e<2.9 else None
    def lit(s,t):return ('stone',q2(on2(t)))
    def state(s,t):
        a=on2(t);x=a-SW[0];f,k=turn(a,SW[0]);k=k if x>0 else 1.
        if not f:g=np.clip((a-.55)/.9,0,1);return ('rock',q2(a),round(k,2),round(float(g),2))
        sad=a>FLASH;m=lambda *v:round(sum(v),3);bu=nods(a,V[2]+.30,1.,.62)+nods(a,V[2]+1.05,.55,.5);up=ss(V[3]-.05,V[3]+.22,a)*(1-ss(V[4]+.02,V[4]+.2,a));sun=ss(V[4]+.95,V[4]+1.15,a);rec=ss(FLASH+.02,FLASH+.20,a);af=a-(FLASH+1.75);sh=.030*math.exp(-3*af)*math.sin(af*38) if af>0 else 0
        k1='happy' if V[2]+.25<a<E[2]+.35 else 'wide' if V[4]+1.0<a<FLASH or 0<af<.5 else 'sad' if af>0 else 'round';k2='happy' if V[2]+.32<a<E[2]+.30 else 'wide' if V[4]+1.1<a<FLASH+1.9 else 'angry' if af>.2 else 'round'
        return ('troll',q2(a),round(k,2),m(-.075,.085*bu,-.02*up,.05*sun),m(-.075,.080*bu,-.02*up,-.09*rec*(af<.3)),m(.02*math.sin(a*2.1),-.24*up,.10*sun),m(.02*math.sin(a*2.1+1),-.24*up,.05*sun,.07*(af>.25)),k1,k2,blink(a,3.95,V[3]+1.1,V[4]+.3),blink(a,4.10,V[3]+1.25),round(sh,3),round(float(ss(V[3]-.15,V[3]+.35,a)*(1-ss(V[4]+.35,V[4]+.75,a))),2),round(math.sin(a*2.6)*(.5+bu),2),round(float(np.clip((a-V[2]+.05)/.7,0,1)),2))
    def draw(s,st):
        P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(-.10);t=st[1];swell(N,t)
        if st[0]=='stone':rocks(F);return [P,B,F,N],[]
        if st[0]=='rock':
            _,_,k,g=st;rocks(F);squash(F,k,0);top=top4(1,-.98,-.10,1.80)
            if g>0:
                r=1-g;x,y=top[0]+2.6*r,top[1]+1.3*r*r+.05
                F.solid(bird(x,y+.10,t*15,.62) if g<1 else gull(top[0],top[1]-.01,.50,1))
            return [P,B,F,N],[]
        _,_,k,l1,l2,n1,n2,k1,k2,e1,e2,sh,mo,sw,go=st;Li=[]
        y0=1.02;karl(F,.50+sh,y0,.0045,-1,n1,l1,k1,e1,.3,sway=sw,tail=sw);kerling(F,-.80,y0,.0045,1,n2,l2,k2,e2,.3,sway=sw)
        if go<1:
            x,y=-.86-1.5*go,4.02+.9*go
            F.solid(gull(-.86,3.95,.50,1) if go<=0 else bird(x,y,t*17,.62))
        wade(F);squash(F,k,0)
        if mo>0:Li=cloud(P,-.95-1.5*(1-mo),4.62,.86)
        return [P,B,F,N],Li
class S2:
    """a ship, and an argument about it"""
    id='fship';soft=(1.,.70,.95,1.25);cam=((.30,1.10),(.10,-.08),(.08,.18))
    def heavy(s,a):return nods(a,V[7]+.55,1.,.7)+nods(a,V[7]+1.30,.6,.6)
    def pose(s,t):
        a=on2(t);x=.62-.10*ss(CUT[1],SW[1],a);h=s.heavy(a);j=ss(PULL,PULL+.18,a);rp=a>=SW[2]+.10;r=.035*math.sin(a*1.7)*(1-j)
        if a<V[7] or V[7]+2.<a<PULL:r=round(r/.0175)*.0175                                    # she rides at anchor in a few small steps, so few pictures are needed
        return '%.3f,%.2f,%.2f,%.3f,%.2f,%.2f,%d'%(.52-.10*j,.92,3.02,r-.10*h+.05*j*math.exp(-3*(a-PULL)) if j>0 or h>.01 else r,j if rp else 0,round(.5*h,2),rp)
    def state(s,t):
        a=on2(t);m=lambda *v:round(sum(v),3)
        if a<SW[1]+.18:return ('far',q2(a),round(float(rise(a,CUT[1]+.10)),2),round(turn(a,SW[1],.36)[1] if a>SW[1] else 1.,2),blink(a,17.0),blink(a,17.2))
        if a<V[7]-.30:return ('big',q2(a),round(turn(a,SW[1],.36)[1],2))
        h=s.heavy(a);c=ss(0,1,step(a,V[7]-.30,5));her=rise(a,V[7]-.22,5);him=rise(a,V[8]-.24,5);w=ss(0,1,step(a,SW[2]+.10,6));j=ss(PULL,PULL+.18,a);ph=math.exp(-2.2*max(0,a-PULL))
        no=.13*math.sin((a-V[7])*11) if V[7]+.05<a<E[7]-.1 else 0.;k2='angry' if V[7]-.1<a<E[7]+.3 or a>PULL-.05 else 'round' if a<V[8]+.5 else 'sad' if a<SW[2] else 'wide';k1='sad' if V[8]<a<E[8]+.3 else 'angry' if a>PULL-.05 else 'round'
        return ('two',q2(a),round(float(c),2),round(float(her),2),round(float(him),2),m(no,.10*j*ph),m(.05*math.sin((a-V[8])*8) if V[8]<a<E[8] else 0,.10*j*ph),k1,k2,blink(a,V[7]+1.6,V[9]+.5),blink(a,V[8]+.9,V[9]+.7),talk(a,V[8]+.62,E[8]),talk(a,V[7]+.30,E[7],15),round(float(w),2),round(float(j),2),round(h,2),round(float(ph),2))
    def draw(s,st):
        P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(-.10);t=st[1];Li=[]
        if st[0]=='far':
            _,_,up,k,e1,e2=st;swell(N,t,1.68,.05,R=2.4);y0=-.40-1.3*(1-up);u=.0051;x=.62-.10*(t-CUT[1]);ship4(P,x,1.62+.03*math.sin(t*1.7),.72,.30,-1,.03*math.sin(t*1.3),t)
            kerling(F,XA,y0+.02*math.sin(t*2),u,1,-.05,0,'wide',e2,.8,sway=math.sin(t*2.)*.4);karl(F,XB,y0-.02+.02*math.sin(t*2+1),u,-1,-.05,0,'wide',e1,.8,sway=math.sin(t*2.)*.5,ear=.48,tree=TR);wade(F,R=2.4);squash(F,k,0);squash(P,k,0);Li=cloud(P,-.35+.06*(t-CUT[1]),4.10,1.15);return [P,B,F,N],Li
        if st[0]=='big':
            _,_,k=st;swell(N,t,1.68,.06,L=-1.50,R=1.50);ship4(F,-.02,1.46+.04*math.sin(t*1.7),2.06,.30,-1,.035*math.sin(t*1.3),t);wade(F,L=-1.52,R=1.52,k=.80);squash(F,k,0);return [P,B,F,N],[]
        _,_,c,her,him,n2,n1,k1,k2,e1,e2,m1,m2,w,j,h,ph=st;swell(N,t,1.70,.055,R=1.44+.96*c);K=2.06+(.78-2.06)*c;xs=-.02+(XS+.02)*c-.03*j;yb=1.46+.12*c+.03*math.sin(t*1.7);rl=.035*math.sin(t*1.3)*(1-j)+.17*h-.05*j*ph;ship4(F,xs,yb,K,.30,-1,rl,t)
        xa,xb,ya,yb_=XA-.03*j,XB-.04*w-.03*j,Y0-2.4*(1-her),Y0-2.4*(1-him)
        if her>0:o=kerling(B,xa,ya,U,1,n2,-.02-.05*j,k2,e2,.6,m2,sway=math.sin(t*2.2)*.5+j*ph)
        if him>0:o1=karl(B,xb,yb_,U,-1,n1,.02+.05*j,k1,e1,.6,m1,sway=math.sin(t*2.2)*.6+j*ph,ear=.46,tree=TR)
        h_=abs(math.sin((t-V[8])*6)) if t<E[8] else 0.
        if c>.9:Li=cloud(P,-1.05+.05*(t-V[7])*.2,4.24,1.02)
        if her>.9 and w<.3 and t<V[8]:paw(On(B,xa,ya,U,1),(60,240),(110,270),(190,140-60*h),'flat',w=(36,31,23))
        if him>.9 and w<.3:paw(On(B,xb,yb_,U,-1),(90,280),(196,220),(208,16-10*h_),'up',w=(42,36,26))
        if w>.3:hauling(B,F,xa,xb,xs,yb,K,(1-w),j,0.)
        wade(B,R=2.4);return [P,B,F,N],Li
def home(s,out,t):
    """a round door in a round hill, and somebody left the light on"""
    m=lambda q:(np.array(q,float)-[-1.5,0])*[.90,1.]+[-1.5-out,0];X=-1.06;s.solid([cr([tuple(q) for q in m([(-1.60,1.40),(-1.58,1.80),(-1.54,2.16),(-1.45,2.46),(-1.29,2.71),(-1.07,2.83),(-.84,2.77),(-.66,2.60),(-.51,2.34),(-.40,2.02),(-.30,1.70),(-.22,1.40)])],n=8)],.96)
    c=X-.26;s.solid([m([(c-.075,2.60),(c-.060,3.05),(c+.075,3.05),(c+.090,2.60)]),m([(c-.10,3.03),(c-.10,3.10),(c+.115,3.10),(c+.115,3.03)])],.96)
    G=[(-1.50,2.30,-.07),(-1.44,2.44,-.05),(-1.17,2.76,-.03),(-1.02,2.80,.03),(-.93,2.78,.05),(-.74,2.66,.06),(-.62,2.52,.08),(-.52,2.32,.09),(-.44,2.10,.09)]
    s.solid([ribbon(m(qb((a+q,b-.03),(a+q+k*.4,b+.10),(a+q+k,b+.17-.05*abs(z)),10)),.011*np.linspace(1,.1,10)) for a,b,k in G for z,q in((0,0),(1,.03),(-1,-.03))],.96)       # grass on the roof
    for k in range(3):q=(t*.35+k/3)%1.;s.solid([m(ell(c+.02+.10*math.sin(q*5+k),3.20+.62*q,.050+.07*q,.040+.055*q))],.50*(1-q)+.12)
    s.open([ribbon(m(cr(np.array(p),False,8)),.010*np.sin(np.pi*np.linspace(.04,.96,17))) for p in([(-1.44,2.20),(-1.34,2.44),(-1.18,2.60)],[(-.78,2.62),(-.64,2.44),(-.55,2.22)],[(-1.28,2.62),(-1.10,2.70),(-.92,2.68)])],.35)
    r=.215;y=1.98;a=np.linspace(0,2*np.pi,40)[:-1];ring=lambda k:np.stack([X+r*k*np.cos(a),y+r*k*np.sin(a)],1);s.solid([m(ring(1.22))],.99)
    return [m(ring(1.)),m(ell(X-.36,2.16,.055,.055))] if out<.3 else []
class S3:
    """all night, and one minute too long"""
    id='fship';soft=(1.,.70,.95,1.25);cam=((.35,1.20),(-.08,.10),(.10,.16));after=('frock','%.3f'%(1.2 if len([x for x in SW if x<SUN])%2 else -1.2),'1,-9,0')
    def go(s,a):return sum(ss(0,.34,a-h) for h in HV)
    def pose(s,t):
        a=on2(t);g=s.go(a);sl=1-ss(LET,LET+.35,a);ph=sum(nods(a,h,1.,.55) for h in HV);return '%.3f,%.2f,%.2f,%.3f,%.2f,%.2f,1'%(.42-.085*g,.92+.036*g,3.02,round(-.05*ph,3),round(float(sl),2),round(.35*ph*(a>LET),2))
    def dawn(s,t):
        if t<V[11]-.25:return None
        return round(float(np.interp(t,[V[11]-.25,E[11],V[13],V[15],SUN,SUN+1.25,99],[2.9,1.95,1.72,1.52,1.42,-2.9,-9])),3)
    def lit(s,t):return ('stone',q2(on2(t)))
    def state(s,t):
        a=on2(t);m=lambda *v:round(float(sum(v)),3);g=s.go(a);ph=sum(nods(a,h,1.,.55) for h in HV);run=ss(0,1,step(a,LET+.30,5))*0+ss(0,1,step(a,SW[3]+.16,4))*(1-ss(0,1,step(a,BACK,6)));k=turn(a,SW[3],.36)[1] if a>SW[3] else 1.;bk=a>=BACK+.18;aw=SW[3]+.16<a<BACK+.18
        look=ss(V[11]+.55,V[11]+.8,a)*(1-ss(V[12]-.05,V[12]+.1,a));k1='angry' if ph>.25 else 'wide' if V[11]+.6<a<V[12]+.2 else 'sad' if V[13]-.1<a<BACK else 'round' if a<BACK+.2 else 'sad';k2='angry' if ph>.25 and a<LET or V[12]-.1<a<V[13]+.3 else 'wide' if V[11]+.5<a<V[14]-.3 else 'round' if a<BACK else 'sad'
        return ('haul',q2(a),m(g),m(ph),round(float(ss(LET,LET+.30,a)),2),m(look),k1,k2,blink(a,V[10]+.8,V[13]+1.3),blink(a,V[10]+1.6,V[14]+.9),talk(a,V[13]+.72,E[13]),talk(a,V[12]+.45,E[12],15),round(k,2),int(aw),int(bk),round(float(ss(0,1,step(a,BACK,6))),2),round(float(ss(V[12]-.05,V[12]+.15,a)*(1-ss(V[13]-.2,V[13],a))),2))
    def draw(s,st):
        if st[0]=='stone':return SC[3].draw(('stone',st[1],1.,0.,-1.))
        P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(-.10);_,t,g,ph,let,look,k1,k2,e1,e2,m1,m2,k,aw,bk,hd,no=st;Li=[];swell(N,t,1.70,.05,R=2.4)
        if t<V[11]+.5:g_=min(g,3.);Li=cloud(P,-1.05+.62*g_,4.10+.42*math.sin(math.pi*min(1,(g_+.35)/3.6))-1.2*ss(V[11]+.1,V[11]+.5,t)*0,1.02)
        K=.76;wob=.03*math.sin(t*1.3)
        if aw or bk:                                                                             # she could have run
            r=1-hd;xs=.86*r+XH*hd;ship4(P,xs,1.60,.66,.30,-1,wob,t)
            Li+=home(P,1.6*hd,t)
            if bk:kerling(B,XA,Y0,U,1,-.03+.05*hd,.02*hd,k2,e2,.6,0.,sway=math.sin(t*2.)*.4)
            else:kerling(B,.06,Y0,U*.94,-1,-.06,.0,k2,e2,.5,0.,sway=math.sin(t*2.)*.5)
            karl(B,XB+.06*r,Y0,U,-1,-.04+.05*bk,.02,k1,e1,.7,0.,sway=math.sin(t*1.8)*.4,ear=-.05,tree=TR)
            if bk:hands(F,hd)
            else:paw(On(B,XB+.06*r,Y0,U,-1),(80,260),(150,268),(188,176),'fist',w=(46,40,27))
            wade(P,B,R=2.4);[squash(q,k,0) for q in(P,B,F)];return [P,B,F,N],Li
        xs=XS-.02*g;ys=1.58+.05*ph;xa,xb=XA-.05*max(ph,.25)*(1-let),XB-.04-.07*ph;ship4(F,xs-.05*ph,ys,K,.30,-1,-.06*ph+wob,t)
        kerling(B,xa,Y0,U,1,.10*ph*(1-let)-.12*look+.13*no*math.sin(t*12),-.03-.07*ph*(1-let)+.03*let,k2,e2,.6,max(m2,.6*(ph>.7)*(1-let)),sway=math.sin(t*2.2)*.4+ph)
        karl(B,xb,Y0+.03*ph,U,-1,.10*ph-.08*look,.02+.08*ph,k1,e1,.6-1.2*look,max(m1,.7*(ph>.6)),sway=math.sin(t*2.2)*.5+ph,ear=.46-.25*look,tree=TR)
        hauling(B,F,xa,xb,xs-.05*ph,ys,K,0.,max(ph,.35),ph,let)
        if let>.5 and t<V[13]+.2:paw(On(B,xa,Y0,U,1),(60,250),(110,262),(190,150+8*math.sin(t*12)),'flat',w=(36,31,23))
        wade(B,R=2.4);[squash(q,k,0) for q in(P,B,F)];return [P,B,F,N],Li
def fin(P,w):
    """a finger or an arm: a smooth bend with round ends"""
    c=cr(np.array(P,float),False,10);v=np.interp(np.linspace(0,1,len(c)),np.linspace(0,1,len(w)),w);return [ribbon(c,v),ell(*c[0],v[0],v[0]),ell(*c[-1],v[-1],v[-1])]
XH=.38                                                                               # where their hands meet, over the ship
def hands(F0,q=1.,dy=.40):
    """he holds his hand out over the ship, and she puts hers in it. q: how far hers has come"""
    class F:solid=staticmethod(lambda L,v=1.:F0.solid([np.asarray(p,float)+[XH,0] for p in L],v));open=staticmethod(lambda L,v:F0.open([np.asarray(p,float)+[XH,0] for p in L],v))
    r=1-q;S=lambda P,dx=0.,e=0.:[(x+dx,y+dy+e) for x,y in P];sol=lambda L,v=.975:F.solid(L,v);cut=lambda P,w,v=.42:F.open([ribbon(cr(np.array(P,float),False,10),w*np.sin(np.pi*np.linspace(.06,.94,len(cr(np.array(P,float),False,10)))))],v)
    sol(fin([(1.06,1.30),(.93,1.60),(.76,1.94),(.53,2.10+.62*dy),(.30,2.24+dy)],[.20,.20,.175,.130,.088]))                                                    # his arm, out of the water
    sol([ribbon(qb((.40+a*.7,2.175+a*.80+dy),(.33+a*.75,2.235+a*1.1+dy),(.272+a*.6+.018*(k%2),2.275+a*1.45+dy),12),.034*np.sin(np.pi*np.linspace(.3,1,12))+.001) for k,a in enumerate(np.linspace(-.085,.085,7))])     # fur at the wrist
    sol([ell(.155,2.292+dy,.150,.092,.30)]+fin(S([(.10,2.245),(-.04,2.215),(-.150,2.262),(-.185,2.345)]),[.054,.052,.046,.032])+fin(S([(.12,2.225),(.00,2.170),(-.110,2.182),(-.165,2.235)]),[.052,.048,.042,.028]))    # his palm up, fingers curled
    a=np.array((-.55-.38*r,1.92-.18*r));b=np.array((-.285-.40*r,2.480-(.66+dy)*r+dy));d=(b-a)/np.hypot(*(b-a));n=np.array([-d[1],d[0]]);c=lambda x,y:tuple(b+d*x+n*y)
    sol(fin([(-.94-.08*r,1.30),(-.78-.10*r,1.60),a,(a+b)/2+(-.025,.02),b],[.16,.16,.145,.108,.074]));sol([ribbon(np.array([c(-.02,-.094),c(-.008,0),c(-.02,.094)]),np.full(3,.024))]+[ell(*c(.010,t),.019,.016) for t in np.linspace(-.085,.085,6)])       # her arm and her cuff
    h=np.array((-.160-.40*r,2.480-(.70+dy)*r+dy));g=lambda *P:[h+p for p in P];sol([ell(h[0]+.01,h[1]-.005,.112,.070,-.28)])
    for x,y,k in((.350,-.150,.030),(.330,-.205,.029),(.285,-.245,.026)):sol(fin(g((.05,.012-.3*(.15+y)*-1),(.18,-.035+.45*(y+.15)),(x-.06,y+.055),(x,y-.01)),[.040,.038,.034,k*.86]))     # her fingers, laid in his
    if r<.35:sol(fin(S([(.275,2.330),(.255,2.440),(.165,2.500),(.075,2.490)]),[.058,.050,.044,.031]))                                                    # and his thumb closes over them
    else:sol(fin(S([(.275,2.330),(.275,2.430),(.235,2.520),(.180,2.585)]),[.058,.050,.044,.031]))
    cut(g((.12,-.030),(.22,-.080),(.300,-.150)),.0085);cut(g((.09,-.060),(.18,-.115),(.245,-.185)),.0085);cut([c(-.052,-.070),c(-.040,0),c(-.052,.070)],.010)
    if r<.35:cut(S([(.232,2.345),(.212,2.420),(.150,2.456),(.085,2.452)]),.0095)
    cut(S([(.075,2.212),(-.03,2.196),(-.115,2.222)]),.0085);cut([(.78,2.04),(.60,2.10+.55*dy),(.42,2.235+.9*dy)],.015);cut([a+n*.075+d*.06,(a+b)/2+n*.062,b+n*.046-d*.08],.013)
XE=(-.97,1.66,.0056)                                                                # at the end they stand closer to us: where she is, where he is, how large
class S4:
    """they never let go"""
    id='frock';soft=(1.,.70,.95,1.25);cam=((1.20,.35),(.10,-.06),(.16,.20))
    def pose(s,t):
        a=on2(t);x=ss(0,1,(a-BOAT)/2.0)
        if a<BOAT:return '1,-9,0'
        b=a if a<BOAT+2.1 else BOAT+2.1;return '1,%.2f,%.2f'%(2.55-2.32*x,.07*math.sin((b-BOAT)*4.2)*(1-ss(BOAT+1.5,BOAT+2.1,b)))
    def dawn(s,t):return -9.
    def state(s,t):
        a=on2(t);x=a-SW[4];f,k=turn(a,SW[4]);k=k if x>0 else 1.
        if not f:return ('stone',q2(a),round(k,2),round(float(np.clip((a-V[16]-.4)/1.1,0,1)),2),round(float(np.clip((a-CUT[3])/5.,0,1)),2))
        w=ss(WAKE,WAKE+.12,a);g=ss(WAKE+.55,WAKE+.67,a);return ('end',q2(a%62.83),round(k,2),round(float(w),2),round(float(g),2),round(float(ss(E[19]-.05,E[19]+.1,a)),2),round(1-float(ss(0,1,step(a,COME,9))),3),0.)
    def draw(s,st):
        P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(-.10);t=st[1];swell(N,t,1.68,.045,R=1.44 if st[0]=='stone' else 2.4)
        if st[0]=='stone':
            _,_,k,g,fl=st;rocks(F,True);squash(F,k,0);top=top4(1,-.98,-.10,1.80)
            for i,(vx,y,ph,sz) in enumerate(() if fl<=0 else ((-.34,4.62,0,.70),(-.30,4.92,1.3,.52),(.26,4.30,2.6,.60))):x=(1.5 if vx<0 else -1.4)+vx*fl*9;P.solid(bird(x,y+.06*math.sin(t*1.5+i),t*8+ph,sz),.95)
            if 0<g<1:r=1-g;F.solid(bird(top[0]+2.4*r,top[1]+.15+1.4*r*r,t*15,.62))
            if g>=1:F.solid(gull(top[0],top[1]-.01,.50,1))
            return [P,B,F,N],[]
        _,_,k,w,g,sh,_,_=st;u=.0045;ship4(P,XH,1.60,.66,.30,-1,0.,1.3)
        kerling(B,XE[0],Y0,XE[2],1,.02*math.sin(t*.9)+.05*g,.02,'angry' if g>.5 else 'round',g,.75);karl(B,XE[1],Y0,XE[2],-1,.02*math.sin(t*.9+1)+.10*w*(1-sh),.02,'happy' if sh>.5 else 'wide',w,.2-1.1*g*(1-sh),ear=.35*w-.05,tree=TR)
        hands(F);wade(B,R=2.4);F.solid(gull(XE[0]-.02,Y0+(BASE+118)*XE[2],.50,1))
        for q in(P,B,F):squash(q,k,0)
        return [P,B,F,N],[]
YOU=[(0,-.50),(.21,-.47),(.37,-.36),(.46,-.16),(.485,.08),(.49,.18),(.70,.02),(.98,-.10),(1.22,-.12),(1.10,.10),(.94,.26),(.74,.42),(.50,.54),(.455,.60),(.40,.80),(.30,.98),(.27,1.14),(.31,1.30),(.62,1.44),(1.08,1.58),(1.48,1.80),(1.74,2.2),(1.90,3.0),(2.02,6.2)]
def you(LP,key=0.,dz=0.,k=.70,z0=1.70,zc=5.2,x0=-.60):
    """the viewer has the ears for it too, and a small tree. It falls on the map, beside the little boat"""
    px=200;xo,zf=-3.2,-1.6;w,h=int(6.4*px),int(7.0*px);Q=np.array(YOU+[(-x,y) for x,y in YOU[:0:-1]],float);Q[:,1]=(Q[:,1]+.50)*k+z0;Q[:,0]*=.60;T=np.zeros((h*2,w*2),np.uint8)
    S=[cr([tuple(q) for q in Q],n=10)]+[cr([(f*.22,z0+.26),(f*.36,z0+.13),(f*.55,z0+.05),(f*.47,z0+.27),(f*.35,z0+.42),(f*.23,z0+.50)],n=8) for f in(-1,1)]+[limb([(.0,z0+.05),(.02,z0-.18),(-.015,z0-.40)],[.042,.032,.018]),limb([(.015,z0-.14),(.12,z0-.30)],[.022,.012]),limb([(.005,z0-.22),(-.11,z0-.36)],[.020,.010])]+[ell(a,z0+b,.066,.042,c) for a,b,c in((-.03,-.47,1.4),(.05,-.42,.6),(.16,-.35,.5),(.14,-.26,-.4),(-.14,-.40,2.4),(-.12,-.31,3.4))]
    for s in S:cv2.fillPoly(T,[np.round(np.stack([(s[:,0]+x0-xo)*px*2,(s[:,1]+dz-zf)*px*2],1)*16).astype(np.int32)],255,cv2.LINE_AA,4)
    import studio;return [studio.bend(cv2.resize(T,(w,h),interpolation=cv2.INTER_AREA),LP,px,xo,zf,zc),None]
SC=[S1(),S2(),S3(),S4()];VER=dict(frock=1,fship=2)
LOOK=[1.2,3.32,4.8,6.4,9.6,12.7,13.6,15.0,16.9,19.8,22.8,25.4,28.6,30.6,32.3,34.0,36.9,38.2,40.2,43.0,44.9,46.2,47.0,50.0,54.6,57.8,60.4,62.9]
if __name__=='__main__':
    r=Reel(globals(),'b4',light=LIGHT,cam=MID,you=you,rt='./rt_r4');r.main()

"""Episode 6: the paper fairies. One clock for the picture and the sound.
python3 ep6.py stills 540            one picture from every part, small and quick
python3 ep6.py scene 720 2           one whole scene, drawn and filmed
python3 ep6.py all 1080              every scene, then join them with ep6mix.py and fin.py"""
import hashlib,glob,studio
from eng6 import *
from mixlib import layout
import dress6 as d6
# ---------------------------------------------------------------- the clock: text, recording, start, end, silence before
LN=[('This fairy fooled the man behind Sherlock Holmes.','v6e',8.22,11.76,.10),('She was a drawing on a hatpin.','v6a2',7.56,9.62,.78),
 ('Two cousins made her, Elsie and Frances.','v6a',14.22,17.46,1.0),('They took five photographs of fairies.','v6a',18.66,21.18,1.0),
 ("Elsie's own father didn't believe it.",'v6e',4.36,6.82,1.25),('Sir Arthur Conan Doyle did.','v6b2',8.34,10.60,1.15),('He studied the photographs through a strong lens.','v6b',11.68,14.78,.85),('He saw what looked like pencil, and called it her hair.','v6b',16.28,20.16,.95),
 ('Years later, he wrote that no matching picture had been found.','v6c2',3.58,7.98,1.35),("It was in a children's book.",'v6c2',8.98,10.44,1.0),('So was one of his own stories.','v6c2',11.38,13.06,1.25),
 ('The cousins agreed to wait until he died of old age.','v6c2',13.92,17.62,1.45),('He died in nineteen thirty.','v6d',5.14,6.84,1.1),('They waited fifty more years.','v6d',8.54,10.72,1.45),
 ('Elsie said all five photographs were fake.','v6d',12.24,15.32,1.15),('Frances only confessed to four.','v6d',16.68,18.66,1.9)]
V,E=layout(LN);END=65.0
SW=[3.40,E[4]+.36,E[9]+.42,E[12]+.50,E[15]+.45]                                  # when each swing starts: her blank back, Conan Doyle, his face in the book, fifty years, the empty table
CUT=[0,E[1]+.42,E[3]+.48,E[7]+.62,E[10]+.62,END]
KK=[V[2]+1.80,V[2]+2.52];KEYV=E[15]+2.55                                         # Elsie's key, Frances's key, yours
LAND=[V[3]+a for a in(.30,.66,1.02,1.42,1.86)]                                  # the five photographs
FALL=[V[14]+a for a in(.62,1.10,1.60,2.16)];ROCK=V[14]+2.62                       # four fall, the fifth only rocks
OPEN=V[9]+.50;TURN=V[4]+1.30;LIFT=V[6]-.10;NEAR=V[7]-.42;SINK=V[9]-.42;BOW=V[12]+.30;GONE=V[12]+.98;LOOKS=V[11]+1.72;MEET=V[13]+2.72;AWAY=V[15]+1.36
def lx(t):
    if t<CUT[1]:return lamp(t,SW[0],-1.2,1.2)
    if t<CUT[2]:return -1.2
    if t<CUT[3]:return lamp(t,SW[1],-1.2,1.2)
    if t<CUT[4]:return lamp(t,SW[2],-1.2,1.2)
    return lamp(t,SW[3],-1.2,1.2) if t<SW[4]-.3 else lamp(t,SW[4],1.2,-1.0)
def P3(a,b,c=None,x=.33,z=.308,up=0.):
    l=[a,b]+([c] if c else []);y=(1.74,1.395,1.05) if c else (1.57+up,1.215+up);return [(s,x,q,z) for s,q in zip(l,y)]
C2,C3,C4,C5=.22,.50,.40,-.18                                                      # where the words sit in each scene
PG=[(P3('This fairy fooled','the man behind','Sherlock Holmes.'),-1,3.46),(P3('She was','a drawing','on a hatpin.'),V[1]-.06,99),
 (P3('Two cousins','made her,',x=C2),V[2]-.06,V[2]+1.58),(P3('Elsie','and Frances.',x=C2),V[2]+1.72,E[2]+.44),(P3('They took five','photographs','of fairies.',x=C2),V[3]-.06,99),
 (P3('Elsie’s own','father didn’t','believe it.',x=C3),V[4]-.06,SW[1]-.02),(P3('Sir Arthur','Conan Doyle did.',x=C3+.32,up=.09),V[5]-.06,E[5]+.34),(P3('He studied','the photographs',x=C3+.32,up=.09),V[6]-.06,V[6]+1.26),(P3('through a','strong lens.',x=C3+.32,up=.09),V[6]+1.32,E[6]+.34),(P3('He saw what','looked like pencil,',x=C3+.34,z=.290,up=.09),V[7]-.06,V[7]+2.56),(P3('and called it','her hair.',x=C3+.32,up=.09),V[7]+2.62,99),
 (P3('Years later,','he wrote that',x=C4),V[8]-.06,V[8]+1.76),(P3('no matching','picture had','been found.',x=C4),V[8]+1.82,E[8]+.34),(P3('It was in a','children’s book.',x=C4),V[9]-.06,SW[2]-.02),(P3('So was one of','his own stories.',x=C4+.32,up=.09),V[10]-.06,99),
 (P3('The cousins','agreed to wait',x=C5),V[11]-.06,V[11]+1.56),(P3('until he died','of old age.',x=C5),V[11]+1.62,E[11]+.36),(P3('He died in','nineteen thirty.',x=C5),V[12]-.06,SW[3]-.02),(P3('They waited','fifty more years.',x=C5+.42),V[13]-.06,E[13]+.44),(P3('Elsie said all','five photographs','were fake.',x=C5+.42),V[14]-.06,E[14]+.62),(P3('Frances only','confessed to four.',x=C5+.42),V[15]-.06,SW[4]-.02)]
def page(t):
    o=np.zeros((H,W),np.uint8)
    for l,a,b in PG:
        c=CUT[np.searchsorted(CUT,max(a,0),'right')]
        if a-1e-6<=t<min(b,c):o=np.maximum(o,say(l,t,a,b))
    return o
# ---------------------------------------------------------------- small helpers for acting
def step(t,t0,n,hold=1.):
    """0 to 1 in n drawings"""
    return float(np.clip((on2(t)-t0)*12/n,0,1))
def pop(x):
    """up a little too far, then right"""
    return 0. if x<=0 else (.62,1.10,.97,1.)[min(3,int(x*12+1e-6))] if x<.34 else 1.
def nods(t,t0,a=.12,n=1,w=.42):x=(t-t0)/w;return a*math.sin(math.pi*x)**2 if 0<x<n else 0.
def turn(t,t0,w=.40):
    """a flat shadow spins once: how wide, and which picture we see. Never nothing, so there is always a line"""
    p=np.clip((t-t0)/w,0,1);k=math.cos(math.pi*p);return (0 if k>0 else 1),max(abs(k),.05)
def base(s,cx,hw,top,foot,fw,wall=.43,r=.08,skew=0.):
    """the big shadow of the thing on the table: from its real foot, over the table, up the wall"""
    a=np.linspace(0,np.pi/2,6);R=np.array([(cx+hw-r+r*math.sin(q),top+skew-r+r*math.cos(q)) for q in a]);L_=np.array([(cx-hw+r-r*math.cos(q),top-skew-r+r*math.sin(q)) for q in a]);s.solid([np.concatenate([L_,R,[(cx+hw,wall-.012)],[(cx-hw,wall-.012)]]),np.array([[cx-hw,wall],[cx+hw,wall],[foot+fw,0],[foot-fw,0]])]);return s
def cutlow(*S,y=.42):
    """nobody's coat lies on the table: only the shadow of the real object crosses it"""
    for s in S:s.a[int((TOP-y)*PX*SS):]=0
# ---------------------------------------------------------------- scene 1: the fairy in the pot
CX,K,FX,FU,WD=.33,3.45,.42,.0039,1.08;YT=.612*K;EDGE=4.90
def turn1(t):
    """she spins on her pin as the light passes, shows her blank back, and stops side on"""
    x=t-SW[0];return -.10*ss(-.20,-.03,x)*(1-ss(0,.10,x))+EDGE*(1-(1-np.clip(x/.70,0,1))**2.3)+shiver(x-.62,.30,2.7,4.6)
def sway1(t):return shiver(t-SW[0]-.06,.70,1.9,2.6)
def facing(t):return math.cos(.08+turn1(t)-math.atan2(lx(t)+1.55,9.5))           # how wide she looks from the lamp
class S1:
    id='fpot';soft=(1.,.62,.92,1.28);cam=((.62,1.12),(.02,-.13),(.13,.16))
    def pose(s,t):
        x=t-SW[0];return '0,0' if x<-.21 else '%.3f,%.3f'%(EDGE,0) if x>1.42 else '%.3f,%.3f'%(turn1(t),sway1(t))
    def state(s,t):x=t-SW[0];return (t if -.21<=x<=1.42 else (0. if x<0 else 5.6),)
    def draw(s,st):
        t=st[0];k=facing(t);P,B,F,N=Sh(),Sh(-.84),Sh(),Sh(.085);sw=sway1(t);pot(P,CX,K,-1.55,.47,wide=WD);plants(B,CX,K,sw,WD,lambda z:z<0);plants(N,CX,K,sw,WD,lambda z:z>=0)
        fairy6(F,FX,YT,FU,k) if abs(k)>.075 else edgeon(F,FX,YT,FU,bead=1)
        if abs(k)<=.45:pin(F,FX+.135,YT,FU)
        return [P,B,F,N],[]
# ---------------------------------------------------------------- scene 2: the camera, two cousins, five photographs
FAN=[(-1.80,4.32,.30),(-.92,4.90,.13),(.04,4.58,.0),(.98,4.90,-.13),(1.62,4.32,-.30)]
def camshade(s,cx=.0,foot=-1.52,fw=.62):
    """box, strap, winding key: the same camera, seen by the lamp"""
    base(s,cx,1.78,2.02,foot,fw,r=.13);c=np.array([(cx-1.0,1.96),(cx-.95,2.20),(cx-.56,2.38),(cx,2.43),(cx+.56,2.38),(cx+.95,2.20),(cx+1.0,1.96)]);s.solid([ribbon(cr(c,False,8),np.full(len(cr(c,False,8)),.052))]);s.solid([ell(cx-1.0,2.03,.085,.065),ell(cx+1.0,2.03,.085,.065),np.array([(cx+1.76,1.34),(cx+1.90,1.34),(cx+1.90,1.50),(cx+1.76,1.50)]),cr([(cx+1.88,1.18),(cx+1.96,1.18),(cx+1.98,1.42),(cx+1.96,1.66),(cx+1.88,1.66),(cx+1.90,1.42)],n=5)])
def drop(t,t0,h=1.15):
    """a thing falls the last bit and lands: height, tip, roll, spin"""
    x=t-t0
    if x<-.26:return None
    if x<0:q=-x/.25;return (h*q*q*.9,.22*q,-.30*q,.55*q)
    return (.055*abs(math.sin(math.pi*x/.17))*math.exp(-11*x) if x<.34 else 0.,.10*math.exp(-9*x)*math.cos(24*x) if x<.42 else 0.,.03*math.exp(-9*x)*math.sin(24*x) if x<.42 else 0.,0.)
class S2:
    id='fcam';soft=(1.,.80,.92,1.10);cam=((.55,1.05),(-.10,.06),(.11,.17))
    def pose(s,t):
        o=[]
        for k in KK:
            x=t-k-.07
            if x<-.26:o.append('-1,0,0,0');continue
            if x<0:q=-x/.25;o.append('%.3f,%.3f,%.3f,%.3f'%(1.7*q*q,.9*q,-.7*q,1.3*q));continue
            h=.13*abs(math.sin(math.pi*x/.19))*math.exp(-8*x) if x<.38 else 0;o.append('%.3f,%.3f,%.3f,%.3f'%(h,h*1.3,-h*1.6,h*1.2))
        for k in LAND:d=drop(t,k);o.append('-1,0,0,0' if d is None else '%.3f,%.3f,%.3f,%.3f'%d)
        return ','.join(o)
    def state(s,t):
        kh=[pop(t-k-.07) for k in KK];up=max(0,1-step(t,CUT[1]+.10,4));fa=[round(pop(t-k+.02),2) for k in LAND];sh=[round(shiver(t-k-.05,.10,2.6,3.6),3) if t<k+1.1 else 0. for k in LAND]
        ne=nods(t,KK[0]+.05,.10)+nods(t,LAND[2],.07);nf=nods(t,KK[1]+.05,.10)+nods(t,LAND[1],.07);return (tuple(kh),round((1-ss(0,1,1-up))*1.,3),tuple(fa),tuple(sh),round(ne,3),round(nf,3),round(shiver(t-KK[0]-.1,.35)+shiver(t-LAND[0],.3),3),round(shiver(t-KK[1]-.1,.35)+shiver(t-LAND[1],.3),3))
    def draw(s,st):
        kh,dn,fa,sh,ne,nf,se,sf=st;P,B,F,N=Sh(),Sh(-.84),Sh(),Sh(.05);camshade(P);y=-.86-3.0*dn;u=.0097
        for (x,yy,a),k,r in zip(FAN,fa,sh):                                       # each photograph sends up a paper fairy on a pin
            if k<=0:continue
            f=1 if x<=.1 else -1;c=np.array([.0,1.9]);tip=np.array([x*.92,yy-.07]);d=tip-c;tp=c+d*(.35+.65*min(k,1.1));G=Sh();tq=B.to(tp[None])[0];fairy6(G,0,3.0,.00118,f*(.95 if k>=.9 else .5));M=cv2.getRotationMatrix2D(((0-X0)*PX*SS,(TOP-3.0)*PX*SS),math.degrees(a*.55+r),1);M[:,2]+=[tq[0]*PX*SS,-(tq[1]-3.0)*PX*SS]       # her feet stay on her pin
            G.a=cv2.warpAffine(G.a,M,(W*SS,H*SS),flags=cv2.INTER_LINEAR);np.maximum(B.a,G.a,out=B.a);B.solid([ribbon(qb(c,(c+tp)/2+[a*.35+r,0],tp+d/np.linalg.norm(d)*.10,14),np.full(14,.0125))])
            if G.amb is not None:am=cv2.warpAffine(G.amb,M,(W*SS,H*SS));B.amb=am if B.amb is None else np.maximum(B.amb,am)
        d6.frances(F,-.88,y,u,1,nod=.02+nf,sway=sf);d6.elsie(F,.94,y+.02,u*.97,-1,nod=.02+ne,sway=se);cutlow(F);return [P,B,F,N],d6.keyhole6(None,-.88,y,u,1,kh[1],cx=6,cy=156,z=.70)+d6.keyhole6(None,.94,y+.02,u*.97,-1,kh[0],cx=30,cy=156,z=.70)
# ---------------------------------------------------------------- scene 3: the photograph, a father, Conan Doyle and his lens
LC0,LC1,LR1=(-1.13,4.22),(-.64,3.76),1.30
def photoshade(s,cx=.46):base(s,cx,1.68,2.08,-1.34,.84,r=.035,skew=.045)
def strokes():
    """her head in pencil, one line at a time: outline first, then the hair"""
    w,b,_=p6.fairy();S=[];hd=b[0];i=np.argsort([math.atan2(q[1]+640,q[0]-5) for q in hd]);n=len(hd);k0=int(np.argmin(np.hypot(hd[:,0]-4,hd[:,1]+555)));hd=np.roll(hd,-k0,0)
    for a in np.array_split(np.arange(n),5):S.append(hd[np.r_[a,min(a[-1]+1,n-1)]])
    S.append(cr([(-14,-560),(-20,-546),(-46,-534),(-62,-516),(-68,-494)],False,8));S.append(cr([(18,-560),(20,-546),(44,-536),(58,-516),(62,-494)],False,8))
    for j,p in enumerate(b[1:6]):S.append(np.concatenate([p,p[:1]]))
    H_=[]
    for j in range(15):                                                        # combed back from her forehead, round her head, down to her collar
        q=j/14;H_.append(cr([(31-13*q,-671+30*q),(8-6*q,-689+33*q),(-24+3*q,-682+36*q),(-46+13*q,-655+27*q),(-54+17*q,-620+16*q),(-49+17*q,-590+9*q),(-55+20*q+3*math.sin(j*2.1),-563+7*math.sin(j*1.7)),(-62+24*q+4*math.sin(j*1.3),-540+9*math.sin(j*2.3))],False,8))
    return S,H_
class S3:
    id='fbig';soft=(1.,.80,.72,1.05);cam=((.50,1.02),(.12,-.08),(.11,.17))
    def pose(s,t):return '0'
    def state(s,t):
        if t<SW[1]:w,k=(turn(t,TURN) if t<SW[1]-.02 else (1,1.));who='father'
        x=t-SW[1]
        if x<.02:nod=.13*(1-ss(TURN-.35,TURN-.1,t))*(t>=CUT[2])+(.0 if t<TURN else -.05);dn=1-step(t,CUT[2]+.06,4);return ('father',w,round(k,3),round(nod+nods(t,TURN+.72,.05,2,.22),3),round(dn,2),0,0,0,0,0.,0.)
        w,k=turn(t,SW[1]+.02,.42)
        if w==0:return ('father',1,round(k,3),-.05,0.,0,0,0,0,0.,0.)
        up=round(ss(0,1,step(t,LIFT,6)),3);z=round(ss(0,1,step(t,NEAR,6)),3);n=nods(t,V[5]+1.55,.13,1,.50);stu=round(.5*math.sin(2*math.pi*(on2(t)-V[6])/1.9)*(up>=1 and z<=0),2) if t<NEAR else 0.
        ln=int(np.clip((on2(t)-V[7]-.02)*12,0,24)) if z>=1 else 0;hr=round(1.*math.sin((on2(t)-V[7]-2.7)*2*math.pi/1.5),2) if t>V[7]+2.55 else 0.;return ('doyle',w,round(k,3),round(.04+n+.05*up,3),0.,up,z,stu,ln,hr,round(pop(t-V[6]-1.32),2))
    def draw(s,st):
        who,w,k,nod,dn,up,z,stu,ln,hr,fy=st;P,B,F,N=Sh(),Sh(-.84),Sh(),Sh(.12);photoshade(P)
        if who=='father':d6.wright(F,.50,-1.66-3.2*dn,.0121,(-1 if w==0 else 1)*k,nod=nod);cutlow(F);return [P,B,F,N],[]
        u=.0118;x0=.90+.90*z;d6.doyle(F,x0,-1.60,u,-k,nod=nod+.05*z);cutlow(F)
        if up<=0:return [P,B,F,N],[]
        ua=u*(1+z*(LR1/.735-1));cx,cy=LC0[0]*(1-z)+LC1[0]*z+.07*stu,LC0[1]*(1-z)+LC1[1]*z-(1-up)*3.1;xa=cx+168*ua;ya=cy-(510-14)*ua;A=Sh(.12);o=d6.On(A,xa,ya,ua,-1);d6.glasshand(o,(168,14),(152,122));d6.lensring(o,(168,14))
        g=[]
        if fy>0 and z<1:                                                          # the fairy stands in his glass, then he goes closer, into her face
            G=Sh();q=z*z*(3-2*z);uf=.00123*(.0142/.00123)**z*fy;fx,fh=-55*(1-q)-3*q,452*(1-q)+612*q;fairy6(G,cx-fx*uf,cy-fh*uf,uf,1.,1.);m=np.zeros(G.a.shape,np.uint8);c=G.to(np.array([[cx,cy]]))[0];rr=.735*ua/u-.045
            cv2.circle(m,(int((c[0]-X0)*PX*SS),int((TOP-c[1])*PX*SS)),int(rr*PX*SS),1,-1);G.a*=m;F.a=np.maximum(F.a,G.a)
        if z>=1:                                                                  # what he saw
            S,H_=strokes();uf=.0142;C=np.array([cx,cy]);T=lambda p,v=0:np.stack([cx+.04+(p[:,0]+v)*uf,cy-(p[:,1]+612)*uf],1);n1=len(S)
            for j,p in enumerate(S+H_):
                if ln<=j*.85:break
                if j>=n1:                                                          # hair first looks like straight pencil, then it moves
                    e=np.clip((p[:,1]+690)/130,0,1)**1.4;p=p+np.stack([hr*9*e*np.sin(e*3+j*.5)+hr*7*e,0*e],1)
                q=T(p);r=np.hypot(*(q-C).T);q=q[r<LR1-.10]
                if len(q)<3:continue
                m=len(q);wd=((.0185 if j<n1 else .0140)+.004*np.sin(np.linspace(0,9,m)+j))*np.clip(np.minimum(np.arange(m),np.arange(m)[::-1])/3+.35,0,1);g.append(ribbon(q,wd))
            if g:F.solid(g,.90)
        cutlow(A);return [P,B,F,A],[]
# ---------------------------------------------------------------- scene 4: the gift book
ROW=[(-1.66,.20,3.65),(-1.20,.23,4.55),(-.66,.27,4.02),(1.13,.26,4.72),(1.58,.18,3.86),(1.89,.12,4.34)]
def bookblock(s,x,hw,y1,r=.03,ribs=True):
    s.solid([np.array([(x-hw,.42),(x-hw,y1-r),(x-hw+r,y1),(x+hw-r,y1),(x+hw,y1-r),(x+hw,.42)])])
    if ribs:s.open([np.array([(x-hw+.02,y),(x+hw-.02,y),(x+hw-.02,y+.022),(x-hw+.02,y+.022)]) for y in(y1-.36,y1-.44,2.35)],.38)
def ourbook(s,q,x=.34):
    """q 0 shut, 1 lying wide open to the lamp"""
    y1=4.86-2.72*ss(0,1,q);hw=.62+1.04*ss(0,1,q);d=.055*ss(.2,1,q);a=np.linspace(0,1,9);lo=.43
    rt_=[(x+hw*v,y1-d+d*1.9*math.sin(math.pi*min(v*1.15,1))) for v in a];lf=[(x-hw*v,y1-d+d*1.9*math.sin(math.pi*min(v*1.15,1))) for v in a[::-1]];s.solid([np.array(lf+rt_+[(x+hw,lo-.012),(x-hw,lo-.012)]),np.array([[x-hw,lo],[x+hw,lo],[-.56,0],[-1.62,0]])])
    if q<=0:s.open([np.array([(x-hw+.02,y),(x+hw-.02,y),(x+hw-.02,y+.022),(x-hw+.02,y+.022)]) for y in(4.50,4.42,2.35)]+[ell(x+.27*math.cos(k*.6981),3.42+.27*math.sin(k*.6981),.062,.062) for k in range(9)],.34)                        # the daisies on its cover, a little thinner than the board
    if q>.5:s.solid([np.array([(x-hw-.05,lo),(x-hw-.05,y1-.10),(x-hw,y1-.10),(x-hw,lo)]),np.array([(x+hw+.05,lo),(x+hw+.05,y1-.10),(x+hw,y1-.10),(x+hw,lo)])]);s.open([ribbon(np.array([(x,y1-.03),(x,1.98)]),np.array([.010,.004]))],.5)
class S4:
    id='fbook';soft=(1.,.80,.95,1.15);cam=((.55,1.06),(-.08,.10),(.11,.17))
    def pose(s,t):
        x=t-OPEN;q=2.2*(1-(1-np.clip(x/.50,0,1))**2.2)+shiver(x-.46,.10,2.6,5.) if x>0 else 0.;y=t-SW[2]-.10;p=2.02*(1-(1-np.clip(y/.46,0,1))**2.) if y>0 else 0.
        if x>1.3:q=2.2
        return '%.3f,%.3f'%(max(q,0),p)
    def state(s,t):
        up=step(t,CUT[3]+.06,5);dn=step(t,SINK,5);q=round(step(t,OPEN+.04,5),2);lens=round((on2(t)-V[8]-1.75)/2.5,3) if V[8]+1.70<t<SINK else -1;bh=round(min(1,up*1.2)*(1-step(t,OPEN+.20,3)),3);x=t-SW[2];fa=tuple(round(pop(t-OPEN-a),2) for a in(.30,.52,.70));w,k=turn(t,SW[2]+.02,.42)
        if x<.02:return (round(ss(0,1,up)*(1-ss(0,1,dn)),3),q,lens,fa,1.,0,0,0.,round(shiver(t-OPEN-.5,.08,2.2,3.),3) if t<OPEN+1.6 else 0.,bh)
        return (0.,1.,-1,(1.,1.,1.) if w==0 else (0,0,0),round(k,3),w,round(k,3) if w else 0,round(.02+.15*ss(V[10]+.62,V[10]+.95,on2(t)),3),0.,0.)
    def draw(s,st):
        row,q,lens,fa,fk,w,dk,nod,r,bh=st;P,B,F,N=Sh(),Sh(-.84),Sh(),Sh(.10);ourbook(P,q)
        if bh>.2:P.solid([np.array([(-1.82,.42),(-1.82,2.02*bh),(2.04,2.02*bh),(2.04,.42)])])
        if row>0:
            for i,(x,hw,y1) in enumerate(ROW):bookblock(B,x,hw,y1-(1-row)*4.6 if y1-(1-row)*4.6>.6 else .6)
        if lens>=0:                                                               # a circle of lamplight looks along the shelf and passes ours by
            v=np.clip(lens,0,1);xs=np.interp(v,[0,.16,.24,.38,.46,.62,.66,.80,.88,1],[-2.5,-1.60,-1.60,-.86,-.86,.44,.44,1.38,1.38,3.2]);c=(xs,3.32+.10*math.sin(v*9));rr=.60;ring=np.stack([c[0]+(rr+.03)*np.cos(np.linspace(0,2*np.pi,90)),c[1]+(rr+.03)*np.sin(np.linspace(0,2*np.pi,90))],1)
            for l in(P,B):l.open([ell(c[0],c[1],rr,rr,0,80)],.74)
            N.solid([ribbon(ring,np.full(90,.040)),limb([(c[0]+.44,c[1]-.46),(c[0]+.60,c[1]-.64)],[.05,.05]),limb([(c[0]+.60,c[1]-.64),(c[0]+.84,c[1]-.92),(c[0]+1.06,c[1]-1.18)],[.055,.085,.07])])
        y=2.06
        for (x,u,f,l),k in zip(((.29,.0036,1,F),(-.84,.0024,1,B),(1.21,.0024,-1,B)),fa):
            if k>0:fairy6(l,x,y-(1-min(k,1))*1.2+(k-1 if k>1 else 0)*.5,u,f*(fk if fk>.04 else .04)*(1 if k>=.9 else .6),1.+r)
        if w and dk>0:d6.doyle(F,.48,-1.62,.0121,-dk,nod=nod);cutlow(F)
        return [P,B,F,N],[]
# ---------------------------------------------------------------- scene 5: the wait, the confession, the empty table
PR=[(-1.90,.53,1.86,.03),(-.88,.43,2.10,-.02),(-.06,.44,2.04,.02),(.80,.44,2.11,-.02),(1.72,.41,2.06,.02)]
PX5=[-1.80,-.84,-.03,.80,1.62]
def printshade(s,f,dx=0.):
    """five photographs, five shadows. One falls and its shadow goes with it"""
    for (x,hw,y1,sk),k,x0 in zip(PR,f,PX5):
        x+=dx;h=.43+(y1-.43)*k
        if k>.03:s.solid([np.array([(x-hw,h-sk),(x+hw,h+sk),(x+hw,.418),(x-hw,.418)]),np.array([(x-hw,.43),(x+hw,.43),(x0+.40,0),(x0-.40,0)])])
class S5:
    soft=(1.,1.,.92,1.10);cam=((.50,1.12),(.10,-.10),(.10,.19));id='ffive'
    def pose(s,t):
        if t>=SW[4]+.12:return 'fend'
        x=t-SW[3];o=['1' if x>.14 else '0']
        for i in range(5):
            if i<4:y=t-FALL[i];a=0. if y<=0 else min(1.70,.35*y*3+1.70*(y/.36)**2) if y<.36 else 1.70-.16*abs(math.sin(math.pi*(y-.36)/.18))*math.exp(-9*(y-.36)) if y<.75 else 1.70
            else:y=t-ROCK;a=.30*math.exp(-2.1*y)*math.sin(2*math.pi*1.7*y) if 0<y<1.75 else 0.
            o.append('%.3f'%a)
        return ','.join(o)
    def state(s,t):
        x=t-SW[3]
        if t>=SW[4]+.12:return ('end',round(.86+.14*math.cos(2*math.pi*(on2(t)-SW[4])/1.25),3) if t>SW[4]+1.0 else 1.,round(1-ss(0,1,step(t,KEYV-1.10,9)),3),pop(t-KEYV-.07))
        fl=tuple(round(max(0.,math.cos(min(1.57,max(0.,float(a))))),2) for a in s.pose(t).split(',')[1:5])+(1.,)
        if x<.18:
            up=round(1-ss(0,1,step(t,CUT[4]+.06,5)),2);ag=V[11]+.50;w,k=turn(t,LOOKS);bw=ss(BOW,BOW+.55,on2(t));dn=round(ss(0,1,step(t,GONE,7)),3);af=ss(GONE+.70,GONE+.95,on2(t))      # the girls nod behind him, he looks from one to the other, then he bows and is gone
            fn=lambda a,b:round(.02+nods(t,a,.14)+nods(t,b,.10)+.13*bw-.10*af,3);return ('young',up,fn(ag,V[11]+3.05),fn(ag+.22,LOOKS+.42),round(.02+.20*bw,3),w,round(k*(1.-min(1,max(0,x/.18))),2),dn,fl)
        g=round(min(1,(x-.10)/.30),2);sp=.55*abs(math.sin((on2(t)-V[14])*8.2)) if V[14]<t<E[14] and int((t-V[14])*12)%5!=4 else 0.;w,k=turn(t,AWAY);m,q=turn(t,MEET);e,z=turn(t,MEET+.14)            # fifty years back to back, then they face each other, then Frances turns away
        return ('old',g,round(sp,2),-1 if m==0 or w else 1,round(q if t<AWAY-.1 else k,3),-1 if e else 1,round(z,3),round(nods(t,V[13]+.62,.11)+nods(t,V[14]+.9,.07),3),round(nods(t,V[13]+1.45,.11)+nods(t,ROCK+.35,.10)-.02,3),fl)
    def draw(s,st):
        P,B,F,N=Sh(),Sh(-.84),Sh(),Sh(.05)
        if st[0]=='end':fairy6(F,.10,.50,.0053,1.,st[1]);return [P,B,F,N],[]
        if st[0]=='young':
            _,up,nf,ne,nd,w,k,dn,fl=st;y=-4.8*up;u=.0083;printshade(P,fl)
            if k>.06 and dn<1:d6.doyle(B,C5-.04,-4.8*up*1.1-3.6*dn,.0090,(1 if w==0 else -1)*k,nod=nd)
            d6.frances(F,-1.62,y,u,1,nod=nf);d6.elsie(F,1.12,y,u*.98,-1,nod=ne);cutlow(F,B);return [P,B,F,N],(d6.keyhole6(None,-1.62,y,u,1,1.,cx=8,cy=184,z=.80)+d6.keyhole6(None,1.12,y,u*.98,-1,1.,cx=30,cy=190,z=.80) if up<.1 else [])
        _,g,sp,fw,fk,ew,ek,nf,ne,fl=st;u=.0097;y=-.30;xa,xb=-.66,1.06;import cut as _c;_c.MOUTH['oldelsie']=sp;printshade(P,fl,.34);d6.oldfrances(F,xa,y,u,fw*fk*g,nod=nf);d6.oldelsie(F,xb,y,u,ew*ek*g,nod=ne);_c.MOUTH.pop('oldelsie',None);cutlow(F,y=1.99)
        for x,s in((xa,-1),(xb,1)):                                               # long coats, so there is always something dark behind her words
            q=np.linspace(0,1,12);a=.70*g+.17*g*q**1.4;yy=2.02-1.60*q;F.solid([np.concatenate([np.stack([x-a,yy],1),np.stack([x+a,yy],1)[::-1]])],.90);F.solid([ribbon(np.stack([x+c*(a),yy],1),np.linspace(.010,.020,12)) for c in(-.72,-.38,.30,.66)],.99)
        q=np.linspace(-1,1,41);F.solid([np.concatenate([np.stack([(xa+xb)/2+.62*q,2.02+.42*np.exp(-(q/.30)**2)],1),np.array([(xb-.4,.42),(xa+.4,.42)])])],.90) if g>=1 else None          # the coats touch, with one smooth fold between them
        return [P,B,F,N],((d6.keyhole6(None,xa,y,u,fw,fk,cx=6,cy=218,z=.72) if fk>.3 else [])+(d6.keyhole6(None,xb,y,u,ew,ek,cx=18,cy=218,z=.72) if ek>.3 else []) if g>=1 else [])
SC=[S1(),S2(),S3(),S4(),S5()]
def which(t):return min(4,int(np.searchsorted(CUT,t+1e-6,'right'))-1)
# ---------------------------------------------------------------- light: which pictures of the room each drawing needs
def spec(i,t):
    """what is on the table and where the lamp is, for one drawing"""
    p=SC[i].pose(t);sc=SC[i].id
    if p=='fend':sc,p='fend','0'
    l=lx(t);l=min((-1.2,1.2,-1.0),key=lambda v:abs(v-l)) if min(abs(l+1.2),abs(l-1.2),abs(l+1.0))<.011 else l;return (sc,'%.3f'%l,p)
def plan(i):
    """every drawing of a scene, and for the quick ones the two finished pictures they borrow the room's light from"""
    a,b=int(round(CUT[i]*12)),int(math.ceil(CUT[i+1]*12-1e-6));T=[spec(i,k/12) for k in range(a,b)];runs=[]
    for k,s in enumerate(T):
        if runs and runs[-1][0]==s:runs[-1][2]=k+1
        else:runs.append([s,k,k+1])
    full=[r for r in runs if r[2]-r[1]>=6];keep={r[0] for r in full};D={}
    if not full:full=[runs[0]];keep={runs[0][0]}
    for s,x,y in runs:
        if s in keep:D[s]=None;continue
        A=[r for r in full if r[2]<=x][-1:] or full[:1];B=[r for r in full if r[1]>=y][:1] or full[-1:];la,lb,l=float(A[0][0][1]),float(B[0][0][1]),float(s[1]);q=(l-la)/(lb-la) if abs(lb-la)>.1 else (x-A[0][2]+1)/max(1,B[0][1]-A[0][2]+1);D[s]=(A[0][0],B[0][0],round(float(np.clip(q,0,1)),3))
    return D
VER=dict(fpot=1,fcam=3,fbig=3,fbook=2,ffive=4,fend=1)                            # raise a number when that set changes in rt.cpp, so its pictures are drawn again
def buf(w,s):return f'buf/e6_{w}_{hashlib.md5(repr((s,VER[s[0]])).encode()).hexdigest()[:12]}.buf'
def proxy(s,fn):
    """tell the room where the big shadow is, so the light that bounces back is right"""
    i=next(i for i in range(5) if SC[i].id==s[0]) if s[0]!='fend' else 4;K=[k/12 for k in range(int(math.ceil(CUT[i]*12-1e-6)),int(math.ceil(CUT[i+1]*12-1e-6))) if spec(i,k/12)==s];K=K or [CUT[i]+.5];st=SC[i].state(K[len(K)//2]);a=np.max([c.a for c in SC[i].draw(st)[0]],0)
    m=(cv2.resize(a.astype(np.float32),(W,H),interpolation=cv2.INTER_AREA)*255).clip(0,255).astype(np.uint8);import struct;open(fn+'.tex','wb').write(struct.pack('<3i',W,H,1)+m.tobytes());open(fn+'.cards','w').write(f'{Z} {X0} {X1} 0 {TOP} {fn}.tex\n');return fn+'.cards'
def render(w,todo,spp=(25,16),jobs=4):
    """todo: {spec: None for finished, else quick}. Big ones first, one core each"""
    J=sorted([(s,m) for s,m in todo.items() if not os.path.exists(buf(w,s))],key=lambda j:j[1] is not None);n=len(J);R_=[];t0=time.time();env=dict(os.environ,THREADS=str(max(1,(os.cpu_count() or 4)//min(jobs,max(1,n)))))
    while J or R_:
        for r in R_[:]:
            if r[0].poll() is not None:
                assert r[0].returncode==0,r[1];os.replace(r[1]+'.part',r[1]);R_.remove(r)
        while J and len(R_)<jobs:
            s,m=J.pop(0);f=buf(w,s);env=dict(env,CARDS=proxy(s,f) if m is None else 'none');R_.append((subprocess.Popen(['./rt',s[0],str(w),str(w*16//9),str(spp[m is not None]),f+'.part','.05',s[1],str(int(m is not None)),s[2]],env=env,stderr=subprocess.DEVNULL),f))
        time.sleep(.03)
    print('plates',n,round(time.time()-t0,1),flush=True)
def card(sh):return sh.card()
YOU=[(0,-.50),(.21,-.47),(.37,-.36),(.46,-.16),(.485,.08),(.49,.22),(.535,.28),(.54,.42),(.49,.54),(.455,.60),(.40,.80),(.30,.98),(.27,1.14),(.31,1.30),(.62,1.44),(1.08,1.58),(1.48,1.80),(1.74,2.2),(1.90,3.0),(2.02,6.2)]
def you(LP,key=1.,dz=0.,k=1.72,z0=.55,zc=5.2):
    """the viewer: head, ears, neck and shoulders on the table. This camera sits low, so everything is drawn longer"""
    from cut import cr;from figs import keyhole
    px=200;xo,zf=-3.2,-1.6;w,h=int(6.4*px),int(7.0*px);out=[];Q=np.array(YOU+[(-x,y) for x,y in YOU[:0:-1]],float);Q[:,1]=(Q[:,1]-z0)*k+z0
    for part in(0,1):
        T=np.zeros((h*2,w*2),np.uint8);S=[cr([tuple(q) for q in Q],n=10)] if part==0 else [np.stack([s[:,0]*.0078,s[:,1]*.0125*k*.92+2.92],1) for s in keyhole(0,0,key)] if key>0 else []
        for s in S:cv2.fillPoly(T,[np.round(np.stack([(s[:,0]-xo)*px*2,(s[:,1]+dz-zf)*px*2],1)*16).astype(np.int32)],255,cv2.LINE_AA,4)
        out.append(studio.bend(cv2.resize(T,(w,h),interpolation=cv2.INTER_AREA),LP,px,xo,zf,zc))
    return out
class One:
    def __init__(s,w):s.w=w;s.P=Plates();s.key=None;s.st=None;s.i=None
    def frame(s,n,sp=None):
        t=n/FPS;i=which(t);t2=max(on2(t),math.ceil(CUT[i]*12-1e-6)/12);S=SC[i]
        if s.i!=i:s.i=i;s.D=plan(i);s.st=None;s.key=None;extras(soft=S.soft,stain=1.)
        p=spec(i,t2);m=s.D.get(p);s.P.use(buf(s.w,p),mix=(buf(s.w,m[0]),buf(s.w,m[1]),m[2]) if m else None);w,h=s.P.wh;st=S.state(t2);wd=page(t);key=(p,repr(st),int(wd.astype(np.int64).sum()),n//2)
        if key!=s.key:
            if repr(st)!=s.st:
                lay_,kh=S.draw(st);s.cd=[c.card() for c in lay_];am=np.zeros((H,W),np.uint8)
                for c in lay_:
                    if c.amb is not None:am=np.maximum(am,(cv2.resize(c.amb,(W,H),interpolation=cv2.INTER_AREA)*255).astype(np.uint8))
                s.am=am;s.kh=np.zeros((H*2,W*2),np.uint8);fill(s.kh,kh) if kh else None;s.kh=cv2.resize(s.kh,(W,H),interpolation=cv2.INTER_AREA);s.st=repr(st)
            l0,l1=lx(t2-1/FPS),lx(t2+1/FPS);v=abs(l1-l0) if m else 0;q=5 if v>.30 else 3 if v>.10 else 1;acc=0;lt=np.maximum(wd,s.kh)
            for j in range(q):                                                     # the lamp keeps moving while the shutter is open
                u=t2+(j/(q-1)-.5)*1.1/FPS if q>1 else t2;cd=s.cd
                if q>1 and i==0 and j!=q//2 and abs(facing(u)-facing(t2))>.10:cd=[c.card() for c in S.draw((u,))[0]]
                L_=lx(u);dk,li=list(cd),[(Z,X0,X1,0,TOP,lt)]
                if st[0]=='end' and st[2]<.999:vw=you((L_,2.35,9.6),st[3],5.2*st[2]);dk.append(vw[0]);li.append(vw[1])
                acc=acc+shade((dk,li+[(Z,X0,X1,0,TOP,s.am)]),prm(L_,seed=n//2+1),w,h).astype(np.float32)
            s.img=(acc/q+.5).clip(0,255).astype(np.uint8);s.key=key
        a,b=CUT[i],CUT[i+1];q=(t-a)/(b-a);q=.35*ss(0,1,q)+.65*q;c=S.cam;return travel(s.img,s.P.D,*[x[0]+(x[1]-x[0])*q for x in c])
def need(w,ns):
    """only the pictures of the room these frames use"""
    T={}
    for n in ns:
        t=n/FPS;i=which(t);D=plan(i);p=spec(i,max(on2(t),math.ceil(CUT[i]*12-1e-6)/12));m=D.get(p);T[p]=m
        if m:T.setdefault(m[0],None);T.setdefault(m[1],None);T[m[0]]=T[m[1]]=None
    return T
def shots(w,ns,spp=(9,4),fn='out/_e6_%04d.png'):
    render(w,need(w,ns),spp);k=min(4,len(ns));env=dict(os.environ,THREADS='1',OMP_NUM_THREADS='1');ps=[subprocess.Popen([sys.executable,'ep6.py','_still',str(w),fn]+[str(n) for n in ns[j::k]],env=env) for j in range(k)];assert not any([p.wait() for p in ps])
def film(w,a,b,fn,k=4,crf=15):
    e=[a+(b-a)*i//k//2*2 for i in range(k)]+[b];env=dict(os.environ,THREADS='1',OMP_NUM_THREADS='1');tag=os.path.basename(fn)[:-4];ps=[subprocess.Popen([sys.executable,'ep6.py','_part',str(w),str(e[i]),str(e[i+1]),f'out/_{tag}_{i}.mp4',str(crf)],env=env) for i in range(k)];assert not any([p.wait() for p in ps])
    open(f'out/_{tag}.txt','w').write(''.join(f"file '_{tag}_{i}.mp4'\n" for i in range(k)));subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-i',f'out/_{tag}.txt','-c','copy',fn],check=True)
def frames(i):return int(math.ceil(CUT[i]*FPS-1e-6)),int(math.ceil(CUT[i+1]*FPS-1e-6))
def scene(w,i,spp=(25,16)):
    t0=time.time();render(w,plan(i),spp);a,b=frames(i);film(w,a,b,f'out/ep6s{i+1}_{w}.mp4');print('scene',i+1,round(time.time()-t0,1),flush=True)
LOOK=[1.5,3.75,5.5, 8.6,10.4,13.9, 16.0,17.6,20.9,24.4,28.4,29.9, 32.6,34.2,38.3,41.0, 44.0,46.0,49.2,52.6,56.4,60.4, 64.6]
if __name__=='__main__':
    c=sys.argv[1];w=int(sys.argv[2]) if len(sys.argv)>2 else 540
    if c=='stills':shots(w,[int(t*FPS) for t in ([float(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else LOOK)])
    if c=='_still':
        o=One(w)
        for n in sorted(int(x) for x in sys.argv[4:]):cv2.imwrite(sys.argv[3]%n,o.frame(n))
    if c=='_part':
        o=One(w);f=None;a,b=int(sys.argv[3]),int(sys.argv[4])
        for n in range(a,b):im=o.frame(n);f=f or Film(sys.argv[5],im.shape[1],im.shape[0],int(sys.argv[6]));f.add(im)
        f.close()
    if c=='scene':scene(w,int(sys.argv[3])-1)
    if c=='all':
        for i in range(5):scene(w,i)
    if c=='clock':
        for i in range(5):D=plan(i);print('scene',i+1,round(CUT[i],2),round(CUT[i+1],2),'finished',sum(m is None for m in D.values()),'quick',sum(m is not None for m in D.values()))
        print('swings',[round(x,2) for x in SW],'keys',[round(x,2) for x in KK],round(KEYV,2),'land',[round(x,2) for x in LAND],'fall',[round(x,2) for x in FALL],'open',OPEN)

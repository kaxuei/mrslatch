import os,sys
P_='/home/user/mrslatch/old-mrs-latch';HERE=os.path.dirname(os.path.abspath(__file__));os.chdir(P_);sys.path.insert(0,P_);os.environ.update(PVT=HERE,BUFDIR=HERE+'/buf')
_a=sys.argv;sys.argv=['x'];from spy6 import *;import spy6;sys.argv=_a
from cast2 import eye
from gnome6 import lock
WHO=os.environ.get('IDEA','hide');CUT=[0,4.];END=4.;SW=[0];snap=(-1.2,1.2)
def lx(t):return {'hide':1.2,'col':-1.2,'seal':1.2,'house':-1.2}[WHO]
WD={'house':fit(['Nobody has','ever answered','this door.'],x=.10,y=2.50,w=1.44,z=.26),'hide':fit(['Nobody has','ever seen','the Hidebehind.'],x=-.08,y=1.56,w=1.52,z=.27),'col':fit(['Put this','outside your','door tonight.'],x=-.10,y=1.78,w=1.42,z=.26),'seal':fit(['Children gave','the ambassador','this eagle.'],x=-.04,y=1.62,w=1.46,z=.26)}
def page(t):return say(WD[WHO],t+3,0,99)
ell_=lambda x,y,a,b,r=0,n=40:ell(x,y,a,b,r,n)
def trunk(s,x,w0,w1,y0,y1,seed,v=.985,br=()):
    """a trunk with bark at its edge, light in the cracks, and a few dead branches"""
    r=np.random.RandomState(seed);y=np.linspace(y0,y1,60);q=(y-y0)/(y1-y0);w=(w0+(w1-w0)*q+.12*np.exp(-(y-y0)*4)*w0*3)/2;c=x+.05*np.sin(y*.9+seed)+.02*np.sin(y*2.3+seed*2);j=lambda:cv2.GaussianBlur(r.randn(1,60).astype(np.float32),(0,0),1.1)[0]*.022
    s.solid([np.concatenate([np.stack([c-w+j(),y],1),np.stack([c+w+j(),y],1)[::-1]])],v)
    for i in range(int(16*w0/.5)):
        a=r.rand()*(y1-y0-1)+y0;b=a+.25+.5*r.rand();k=(r.rand()-.5)*1.5;t=np.linspace(a,b,9);cc=np.interp(t,y,c)+k*np.interp(t,y,w)*.95+.012*np.sin(t*14+i);s.open([ribbon(np.stack([cc,t],1),.007*np.sin(np.pi*np.linspace(0,1,9))+.0005)],.30)
    for yy,d,l,a in br:
        cx=np.interp(yy,y,c);p=np.array([(cx,yy),(cx+d*l*.45,yy+l*a*.35),(cx+d*l*.8,yy+l*a*.8),(cx+d*l,yy+l*a*1.15)]);C_=cr(p,False,8);W_=np.linspace(.050,.004,len(C_));s.solid([ribbon(C_,W_)],v)
        for k in(.45,.68):
            m=C_[int(k*len(C_))];e=m+np.array([d*l*.26,l*(.34 if k<.5 else -.10)]);s.solid([ribbon(cr([tuple(m),tuple((m+e)/2+[0,.02]),tuple(e)],False,5),np.linspace(.018,.002,len(cr([tuple(m),tuple((m+e)/2),tuple(e)],False,5))))],v)
def pines(s,seed,y0,v,n=9):
    r=np.random.RandomState(seed)
    for i in range(n):
        x=-1.9+3.8*(i+.5*r.rand())/n;h=1.6+1.5*r.rand();w=.22+.10*r.rand();P=[(x,y0+h)];L_=[];k=9
        for j in range(k):
            q=(j+1)/k;L_.append((x-w*q*(1+.15*r.rand()),y0+h*(1-q)+.02));L_.append((x-w*q*.55,y0+h*(1-q)+.05))
        R_=[(2*x-a,b+.015*r.rand()) for a,b in L_];s.thin([np.array(P+L_+R_[::-1])],v)
def beast(s,x,y,f=1.,k=1.,eyeo=1.):
    """tall and thin, hair to the ground, half behind a trunk. The head leans out, a long jaw, one eye"""
    r=np.random.RandomState(7);T=lambda a,b:(x+f*a*k,y+b*k)
    s.solid([cr([T(-.30,0),T(-.30,1.2),T(-.24,2.0),T(-.14,2.44),T(.04,2.66),T(.22,2.70),T(.34,2.60),T(.40,2.40),T(.44,2.0),T(.46,1.2),T(.50,0)],n=8)],.99)
    H_=[(-.08,2.52),(-.06,2.86),(.06,3.12),(.28,3.24),(.50,3.18),(.63,3.03),(.70,2.88),(.86,2.76),(.99,2.66),(1.00,2.58),(.90,2.55),(.80,2.55),(.86,2.49),(.84,2.43),(.70,2.42),(.56,2.40),(.42,2.30),(.20,2.28)];s.solid([cr([T(*p) for p in H_],n=8)],.99)
    s.open([ribbon(cr([T(.98,2.575),T(.84,2.545),T(.70,2.52),T(.60,2.55)],False,6),np.full(len(cr([T(0,0),T(1,1),T(2,2),T(3,3)],False,6)),.0075))],.62);s.open([ell(*T(.93,2.665),.022,.012,-.4)],.55)
    for i in range(5):q=.66+.055*i;s.open([np.array([T(q,2.532),T(q+.030,2.536),T(q+.013,2.490)])],.70)
    for i in range(60):                                                            # hair off the back and the arm side
        b=.15+2.3*r.rand();sd=1 if r.rand()<.72 else -1;a=(.45 if sd>0 else -.28)*(1-.10*max(0,b-1.6))-.02*sd;l=.24+.22*r.rand();s.solid([ribbon(qb(T(a-.05*sd,b+.05),T(a+sd*.07,b-.04),T(a+sd*(.02+.07*r.rand()),b-l),9),np.linspace(.026,.001,9)*k)],.97)
    for i in range(20):q=i/19;a=.02+.50*q;b=3.10+.14*math.sin(q*3.1);l=.38+.16*r.rand();s.solid([ribbon(qb(T(a,b),T(a-.20,b+.07),T(a-.34-.05*r.rand(),b-l),9),np.linspace(.026,.001,9)*k)],.97)
    for i in range(12):q=i/11;s.solid([ribbon(qb(T(.44+.34*q,2.42+.01*i%2),T(.45+.34*q,2.32),T(.40+.33*q,2.16+.05*r.rand()),8),np.linspace(.022,.001,8)*k)],.97)
    for i in range(26):b=.4+2.0*r.rand();a=-.10+.42*r.rand();s.open([ribbon(qb(T(a,b),T(a+.03,b-.16),T(a+.02*r.randn(),b-.34),8),.0065*np.sin(np.pi*np.linspace(0,1,8))+.0004)],.36)
    for i in range(7):q=i/6;s.open([ribbon(qb(T(.10+.30*q,3.08+.04*math.sin(q*3)),T(.0+.30*q,2.98),T(-.02+.30*q,2.76),8),.0065*np.sin(np.pi*np.linspace(0,1,8))+.0004)],.34)
    for i in range(26):q=i/25;a=.08+.52*q;b=3.14+.09*math.sin(q*3.1)-.10*q**3;l=.20+.16*r.rand();s.solid([ribbon(qb(T(a,b-.02),T(a-.10+.05*q,b+.12+.05*r.rand()),T(a-.26+.05*q,b+.02-l*.5),9),np.linspace(.026,.001,9)*k)],.97)
    for i in range(7):q=i/6;s.solid([ribbon(qb(T(.40+.05*q,3.16),T(.50+.10*q,3.10-.02*i),T(.47+.12*q,2.98-.10*q-.03*r.rand()),8),np.linspace(.020,.001,8)*k)],.97)
    for i in range(4):q=.70+.05*i;s.solid([np.array([T(q,2.555),T(q+.026,2.553),T(q+.012,2.500)])],.99)
    if eyeo>.04:s.hole([np.array(p) for p in eye(*T(.560,2.885),.070*k,eyeo,'angry',f)]);s.solid([ell(*T(.592,2.868),.019*k,.030*k)]);s.solid([ribbon(np.array([T(.40,3.000),T(.55,2.955),T(.72,2.875)]),[.006,.030,.004])])
def claw(s,p,f,k=1.):
    """long fingers round the edge of a trunk"""
    for i in range(4):
        y=p[1]-i*.085*k;s.solid([ribbon(cr([(p[0],y),(p[0]+f*.13*k,y+.03*k),(p[0]+f*.25*k,y-.005*k),(p[0]+f*.33*k,y-.075*k)],False,6),np.r_[np.linspace(.034,.028,12),np.linspace(.026,.001,len(cr([(p[0],y),(p[0]+1,y),(p[0]+2,y),(p[0]+3,y)],False,6))-12)]*k)],.985)
def drw_hide():
    P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(-.02);pines(B,3,1.0,.30,8);pines(B,5,.9,.34,7)
    beast(P,.62,.78,1.,1.06)
    trunk(F,.42,.62,.48,.60,6.4,8,br=[(4.75,-1,.80,.55)]);claw(F,(.20,3.10),-1,1.25)
    trunk(P,1.93,.34,.24,.40,6.2,5,br=[(4.1,-1,.55,.8)]);trunk(B,-.72,.22,.16,.5,6.2,9,.80)
    st_=Sh(-.36);y=np.linspace(.55,2.12,50);r=np.random.RandomState(3);j=lambda:cv2.GaussianBlur(r.randn(1,50).astype(np.float32),(0,0),.8)[0]*.022;hw=.90+.42*np.exp(-(y-.55)*3.4)+.03*np.sin(y*5);x=np.linspace(-1,1,26);cap_=np.stack([-.10+x*hw[-1],2.12+.13*np.sqrt(1-x*x)+.035*x],1)
    st_.solid([np.concatenate([np.stack([-.10-hw+j(),y],1),cap_,np.stack([-.10+hw+j(),y],1)[::-1]])]);st_.open([ribbon(np.stack([-.10+x*.86,2.12-.11*np.sqrt(1-x*x)+.035*x],1),.007*np.sqrt(1-x*x)+.0005)],.34)
    for i in range(17):q=-.95+1.9*i/16;yy=np.linspace(1.02+.1*r.rand(),1.30+.16*r.rand(),7);st_.open([ribbon(np.stack([-.10+q*np.interp(yy,y,hw),yy],1),.008*np.sin(np.pi*np.linspace(0,1,7))+.0005)],.30)
    c=cr([(-.42,2.16),(-.18,2.52),(.16,2.84),(.52,3.05),(.90,3.36)],False,10);w=np.interp(np.linspace(0,1,len(c)),[0,.5,.9,.96,1],[.056,.048,.050,.075,.03]);ax=Sh(-.10);ax.solid([ribbon(c,w),ell(c[-1][0],c[-1][1],.066,.066)]);ax.solid([np.array([(-.60,2.42),(-.26,2.62),(-.10,2.14),(-.64,2.05)])]);onto(N,ax)
    quiet(st_,-1.0,.82,1.02,2.06);settle(N,[st_],1.02,-.12,.90,L=1.2);onto(F,st_)
    return [P,B,F,N],[]
def drw_col():
    P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(-.02);g=Sh(-.36);cx,cy,R=-.16,1.92,1.24;g.solid([ell(cx,cy,R,R*.97,0,90),ell(cx,cy,R+.045,R*.97+.045,0,90)])
    for q in(-1,1):t=np.linspace(-math.pi/2,math.pi/2,24);C_=np.stack([cx+q*(R+.02+.24*np.cos(t)),cy+.22*np.sin(t)],1);g.solid([ribbon(C_,np.full(24,.040))])
    dp=.168
    for k in range(3,8):
        pk=k*dp;n=int(6.2831853*math.sin(pk)/.185+.5)
        for j in range(n):
            a=(j+(k&1)*.5)*2*math.pi/n+.09;rr=math.sin(pk)*R/math.sin(1.42);x,y=cx+rr*math.cos(a),cy+rr*math.sin(a)*.97;sq=max(.30,math.cos(pk))
            if (abs(x-cx)<.80 and abs(y-1.62)<.52) or y<1.14:continue
            g.open([ell(x,y,.050*sq+.006,.050,a,20)],1.)
    settle(N,[g],1.02,-.05,.66,L=-1.2);onto(F,g)
    # the goblin that has to count them
    o=On(P,1.10,.93,.0062,-1);S_=o.solid;r=np.random.RandomState(4);h=lambda Q:Q
    b=Sh(-.84);o=On(b,1.16,.70,.0070,-1)
    o.solid([C5([(-52,70),(-110,110),(-150,180),(-170,300),(-176,520),(120,520),(110,330),(92,200),(66,120),(34,82)],10)],.985)
    o.solid([C5([(38,-40),(48,-24),(52,-10),(64,2),(92,20),(112,40),(108,54),(86,52),(62,46),(66,56),(78,62),(74,72),(58,74),(52,86),(38,104),(24,118),(4,96),(-20,100),(-50,84),(-62,50),(-66,10),(-58,-28),(-36,-52),(-4,-62),(22,-56)],8)])
    for sg,a in((1,(-8,-50)),(1,(-40,-36))):o.solid([C5([a,(a[0]-30,a[1]-44),(a[0]-52,a[1]-104),(a[0]-50,a[1]-150),(a[0]-24,a[1]-128),(a[0]+8,a[1]-74),(a[0]+26,a[1]-10)],8)],.98);o.open([C5([(a[0]-10,a[1]-36),(a[0]-34,a[1]-84),(a[0]-42,a[1]-128),(a[0]-22,a[1]-108),(a[0]-2,a[1]-60)],8)],.34)
    for i in range(46):                                                            # a mane down his neck and back
        q=i/45;a=np.array([-34-26*math.sin(q*2.6)-60*q**2-30*q,-56+300*q]);l=34+16*r.rand();w=2.5+1.2*r.rand();o.solid([lock(tuple(a+[8,0]),tuple(a+[-l*.6,-10+8*r.rand()]),tuple(a+[-l,l*.55]),w*1.9)],.97)
    for i in range(30):a=(-120+190*r.rand(),170+300*r.rand());o.open([st([a,(a[0]-5,a[1]+16),(a[0]-3,a[1]+34)],1.6)],.32)
    for i in range(9):a=(18+7*i,92-2*abs(i-3));o.solid([lock(a,(a[0]+3,a[1]+22),(a[0]-4,a[1]+44),4.4)],.97)
    o.open([st([(44,60),(66,58),(80,64)],1.6),st([(86,36),(98,42),(92,50)],1.5),st([(14,24),(28,34),(34,50)],1.4)],.40)
    for i in range(3):o.open([np.array([(56+i*8,59),(62+i*8,58.6),(59+i*8,67)],float)],.75)
    e=ell(28,-10,10,10.5);o.s.hole(o.m([e]));o.solid([ell(32,-9,3.4,5)]);o.solid([lock((8,-26),(28,-34),(50,-18),6),lock((10,-30),(30,-40),(46,-28),5)])
    onto(B,b)
    h=Sh(-.36);o=On(h,1.16,.70,.0070,-1);sleeve5(o,(60,176),(118,196),(196,96),(27,20,11),cuff=False);r=np.random.RandomState(9)
    for i in range(20):q=i/19;a=np.array([110+80*q,204-100*q]);o.solid([lock(tuple(a),tuple(a+[8,14]),tuple(a+[4,30+12*r.rand()]),4.4)],.97)
    o.solid([ell(202,92,17,14,.5)]+[q_ for a,l,b_ in((1.20,84,.16),(.55,40,1.0),(.20,38,1.1),(-.1,34,1.1)) for q_ in round_([(206,94),(206+l*.55*math.cos(a),94+l*.55*math.sin(a)),(206+l*math.cos(a+b_*.3),94+l*math.sin(a+b_*.3))],[7.2,5.8,2.6])],.98)
    onto(N,h);return [P,B,F,N],[]
def drw_seal():
    P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(-.02);g=Sh(-.36);cx,cy=-.06,1.66;g.solid([ell(cx,cy,1.24,1.20,0,90)])
    S=lambda f,x,y:(cx+f*x,cy+y)
    def feathers(f,s):
        for n,l0,l1,w,v in((12,1.34,.92,.088,.97),(10,.98,.66,.082,.98)):
            for i in range(n):
                q=i/(n-1);a=math.radians(72-84*q);x,y=.66+.36*math.sin(q*1.7),.98-.50*q;l=l0+(l1-l0)*q;p0=np.array([x-.10*math.cos(a),y-.16*math.sin(a)]);p1=p0+[l*math.cos(a),l*math.sin(a)];m=(p0+p1)/2+[.05,.03];c=qb(S(f,*p0),S(f,*m),S(f,*p1),18);u=np.linspace(0,1,18);W_=w*np.sqrt(np.clip(1-((u-.60)/.42).clip(0)**2,0,1))*(.75+.25*u);s.solid([ribbon(c,W_)],v);s.open([ribbon(c[2:-1],np.full(15,.0055))],.36);s.open([ribbon(c[5:]+[f*W_[5]*.98,0],np.full(13,.004))],.30)
    w=Sh(-.36);feathers(-1,w);w.solid([cr([S(-1,.10,.72),S(-1,.36,1.10),S(-1,.66,1.24),S(-1,1.02,1.02),S(-1,1.16,.58),S(-1,.8,.3)],n=8)]);[w.open([ribbon(cr([S(-1,.46+.17*i,1.12-.10*i),S(-1,.51+.17*i,1.04-.10*i),S(-1,.59+.17*i,1.06-.10*i)],False,5),np.full(len(cr([S(-1,0,0),S(-1,1,1),S(-1,2,2)],False,5)),.006))],.36) for i in range(4)]
    # his other wing is an ear
    E=Sh(-.36);e0=np.array([cx+1.04,cy+1.34]);k=1.04;q=lambda P_:[tuple(e0+np.array(p)*k) for p in P_]
    E.solid([cr(q([(-.40,-.62),(-.44,-.20),(-.50,.24),(-.42,.62),(-.18,.88),(.14,.94),(.42,.78),(.56,.46),(.52,.10),(.36,-.20),(.24,-.44),(.16,-.70),(-.02,-.88),(-.24,-.86)]),n=9)])
    E.open([ribbon(cr(q([(-.30,.16),(-.34,.46),(-.20,.70),(.08,.78),(.32,.64),(.42,.36),(.36,.08),(.22,-.14)]),False,9),np.interp(np.linspace(0,1,len(cr(q([(0,0)]*0+[(-.30,.16),(-.34,.46),(-.20,.70),(.08,.78),(.32,.64),(.42,.36),(.36,.08),(.22,-.14)]),False,9))),[0,.15,.5,.85,1],[.004,.040,.052,.040,.004]))],.62)
    E.open([ribbon(cr(q([(-.10,.50),(.10,.52),(.20,.34),(.16,.10),(.06,-.10),(.02,-.30),(-.10,-.44)]),False,9),np.interp(np.linspace(0,1,len(cr(q([(-.10,.50),(.10,.52),(.20,.34),(.16,.10),(.06,-.10),(.02,-.30),(-.10,-.44)]),False,9))),[0,.2,.6,1],[.003,.030,.034,.003]))],.50)
    E.open([cr(q([(-.24,.12),(-.10,.22),(.02,.10),(-.02,-.12),(-.14,-.26),(-.22,-.14)]),n=8)],.42);E.solid([cr(q([(-.34,.02),(-.20,.02),(-.17,-.08),(-.24,-.18),(-.36,-.18)]),n=7)])
    E.solid([cr([S(1,.10,.50),S(1,.30,.92),S(1,.56,1.02),S(1,.80,.92),S(1,.98,.52),S(1,.6,.3)],n=8)])
    h=Sh(-.36);H=lambda P_:[(cx-.04+a*.0086,cy+1.16-b*.0092+1.36) for a,b in P_]
    h.solid([cr(H([(56,160),(46,96),(40,52),(28,22),(8,4),(-16,-2),(-40,6),(-60,18),(-84,26),(-104,42),(-108,66),(-98,74),(-90,60),(-72,56),(-58,62),(-52,78),(-52,110),(-62,150),(-84,210),(84,210)]),n=8)]);r=np.random.RandomState(2)
    for i in range(13):a=(22-3*(i%3),10+12*i);h.solid([ribbon(qb(*H([a,(a[0]+20,a[1]+3),(a[0]+27,a[1]+27)]),10),np.linspace(.050,.001,10))],.98)
    h.open([ribbon(np.array(H([(-58,44),(-76,44),(-94,52)])),[.004,.010,.004]),ribbon(np.array(H([(-38,16),(-52,18),(-64,26)])),[.003,.011,.003])],.42);[h.open([ribbon(qb(*H([p,(p[0]+5,p[1]+9),(p[0]+2,p[1]+20)]),8),.0065*np.sin(np.pi*np.linspace(0,1,8))+.0004)],.36) for p in [(-34+11*(i%6)+5*(i//6%2)+r.rand()*3,62+17*(i//6)+r.rand()*5) for i in range(30)]]
    onto(P,w);onto(P,E);onto(F,h);t=np.linspace(0,2*np.pi,90);g.open([ribbon(np.stack([cx+1.13*np.cos(t),cy+1.09*np.sin(t)],1),np.full(90,.010))],.30)
    quiet(g,-1.10,.98,1.02,2.20);settle(N,[g],1.0,-.02,.62,L=1.2);onto(F,g);return [P,B,F,N],[]
def puff_(s,x,y,r,v,seed):
    """one ball of steam: lumps round the edge, thinner than iron"""
    q=np.random.RandomState(seed);t=np.linspace(0,2*np.pi,90)[:-1];R=r*(1+sum(.07*q.rand()*np.sin(k*t+q.rand()*6.3) for k in range(3,9)));s.thin([np.stack([x+R*np.cos(t),y+R*np.sin(t)*.92],1)],v)
def drw_house():
    P,B,F,N=Sh(),Sh(-.84),Sh(-.36),Sh(-.02);cx,cy,R=.10,2.32,.98;g=Sh(-.36)
    for i,(x,y,r,v) in enumerate(((.16,4.30,.30,.62),(.36,4.62,.36,.55),(.05,4.82,.34,.45),(.72,4.86,.40,.46),(1.10,5.16,.42,.38),(.44,5.24,.46,.40),(1.52,5.42,.40,.30),(-.20,4.52,.22,.40),(.90,5.62,.5,.30))):puff_(P,x,y,r,v,i)
    g.solid([ell(cx,cy,R,R,0,110)]);g.solid([B4(cx-1.30,cx+1.30,1.12,1.52),cr([(cx-1.34,1.40),(cx-1.34,2.36),(cx-1.28,2.46),(cx-.80,2.46),(cx-.70,2.2),(cx-.70,1.40)],n=5),cr([(cx+1.34,1.40),(cx+1.34,2.36),(cx+1.28,2.46),(cx+.80,2.46),(cx+.70,2.2),(cx+.70,1.40)],n=5)])
    g.solid([np.array([(cx-.26,3.18),(cx+.26,3.18),(cx+.20,3.42),(cx+.185,3.86),(cx+.27,3.98),(cx+.29,4.06),(cx-.29,4.06),(cx-.27,3.98),(cx-.185,3.86),(cx-.20,3.42)])])
    for q in(-1,1):g.solid([ell(cx+q*.86,1.34,.25,.25,0,50),B4(cx+q*.86-.10,cx+q*.86+.10,1.1,1.4)]);g.open([ribbon(np.stack([cx+q*.86+.19*np.cos(np.linspace(0,6.283,50)),1.34+.19*np.sin(np.linspace(0,6.283,50))],1),np.full(50,.008))],.40);g.open([ell(cx+q*.86-.04,1.38,.05,.05)],.30)
    t=np.linspace(0,2*np.pi,120);g.open([ribbon(np.stack([cx+.86*np.cos(t),cy+.86*np.sin(t)],1),np.full(120,.010))],.42);g.open([ell(cx+.925*math.cos(a),cy+.925*math.sin(a),.014,.014,0,12) for a in np.linspace(0,2*np.pi,45)[:-1]],.45)
    for q in(-1,1):g.open([ribbon(np.stack([cx+q*np.linspace(.76,1.26,8),np.full(8,2.36)],1),np.full(8,.007))],.36);g.open([ell(cx+q*(.80+.09*i),2.41,.011,.011,0,10) for i in range(6)],.40)
    g.open([ribbon(np.stack([np.linspace(cx-1.24,cx+1.24,20),np.full(20,1.46)],1),np.full(20,.006))],.34)
    la=Sh(-.36);la.solid([B4(cx-.085,cx+.085,3.24,3.44),cr([(cx-.10,3.42),(cx-.04,3.52),(cx+.04,3.52),(cx+.10,3.42)],n=5)]);onto(g,la);g.hole([ell(cx,3.35,.058,.058)])
    quiet(g,cx-.80,cx+.80,1.92,2.78);settle(N,[g],1.12,-.24,.62,L=-1.2);onto(F,g);return [P,B,F,N],[]
class S0:
    id={'hide':'fhide','col':'fcol','seal':'fseal','house':'fhouse'}[WHO];soft=(1.,.72,.92,1.25);cam=((0,0),(0,0),(0,0))
    def pose(s,t):return '0'
    def state(s,t):return (WHO,)
    def draw(s,st):return globals()['drw_'+st[0]]()
SC=[S0()];VER={k:int(os.environ.get('V','1')) for k in('fhouse','fhide','fcol','fseal')}
LIGHT={} if WHO in('seal','house') else dict(key=2.60,fill=.33,tint=(.72,.68,.92),ref=1.35)
if __name__=='__main__':
    r=Reel(globals(),'pv'+WHO,light=LIGHT,cam=MID,you=None,rt=HERE+('/rt_pv2' if WHO=='house' else '/rt_pv'))
    if len(_a)>1 and _a[1]=='go':r.shots(int(_a[2]),[48],spp=(int(_a[3]),4),fn=HERE+f'/{WHO}_%04d.png')
    else:r.main()

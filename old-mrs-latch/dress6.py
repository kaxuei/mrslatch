"""The people of episode 6 as shadows with depth: skin and hair stop the lamp, cloth lets a little through, seams and folds are dark.
Every painter takes (s, x, y, u, f): a layer from sh6, where she stands, how far to sink her, size, and which way she faces (1 right, -1 left)."""
from sh6 import *
import cut
from cut import person,BASE
from cast import small
import cast6 as c6
from cast6 import nodded,armto
C=lambda P,n=8:cr(P,n=n)
cut.WHO['doyle6']=dict(coat=True,topM=None,jawM=None,
 face=[(35,-47),(42,-36),(45.4,-26),(48.6,-19),(47.4,-12),(47,-7),(51,-1),(58,6.4),(66,12.4),(69.6,16.6),(67.4,21),(60,23.4),(54,25),(55,34),(55.6,44),(53,48),(56.6,53),(58.6,60),(55.6,67.4),(48,72)],
 jawF=[(48,72),(44,76),(47,82),(48,89),(45,95),(40,102)],
 topF=[(-39,68),(-45,62),(-50.6,52),(-52,42),(-56,32),(-60,16),(-61.6,-3),(-59,-22),(-52,-39),(-40,-52),(-22,-61.6),(-2,-65),(16,-62.4),(28,-55.4),(35,-47)])
class On:
    """carries drawing units to the wall"""
    def __init__(o,s,x,y,u,f):o.s,o.x,o.y,o.u,o.f=s,x,y,u,f
    def m(o,P):return [np.stack([o.x+o.f*p[:,0]*o.u,(BASE-p[:,1])*o.u+o.y],1) for p in (P if isinstance(P,list) else [P])]
    def solid(o,P,v=1.):o.s.solid(o.m(P),v);return o
    def thin(o,P,v):o.s.thin(o.m(P),v);return o
    def open(o,P,v):o.s.open(o.m(P),v);return o
def flower(x,y,r,a=0.,n=5):
    """petals with a gap between them, so it reads as a flower and not as a ball"""
    return [ell(x+r*.62*math.cos(a+k*2*math.pi/n),y+r*.62*math.sin(a+k*2*math.pi/n),r*.46,r*.33,a+k*2*math.pi/n,18) for k in range(n)]
def leaf(x,y,l,w,a):
    d=np.array([math.cos(a),math.sin(a)]);n=np.array([-d[1],d[0]]);t=np.linspace(0,1,9)[:,None];c=np.array([x,y])+d*l*t;h=n*w*np.sin(np.pi*t**.8);return np.concatenate([c+h,(c-h)[::-1]])
def cloth(o,neck,v):
    """everything under the collar line lets a little light through"""
    o.open([np.array(list(neck)+[(260,neck[-1][1]+60),(260,520),(-260,520),(-260,neck[0][1]+60)],float)],v)
def st(p,w=1.2):
    """a stroke that starts and ends in nothing"""
    return limb(p,[.08,w*.7,w,w*.8,.08])
def round_(P,w):
    """a limb with round ends"""
    return [limb(P,w),ell(*P[0],w[0],w[0]),ell(*P[-1],w[-1],w[-1])]
def folds(o,L,v=.97,w=1.7):o.solid([limb(p,[.1,w*.8,w,w*.5,.1]) for p in L],v)
def bloom(o,h,a,b,r,t,lf=1.,la=-1.6):
    """leaves first and faint, the flower over them, a dark middle"""
    o.thin(h([leaf(a,b,r*1.75*lf,r*.40,la-.75),leaf(a,b,r*1.65*lf,r*.38,la+.80)]),.80);o.s.hole(o.m(h([ell(a+(b*0),b,.1,.1)])));o.thin(h(flower(a,b,r,t)),.86);o.solid(h([ell(a,b,r*.25,r*.25)]))
def lace(o,A,B,n,r,v=.72):
    """a scalloped lace collar hanging between two curves"""
    t=np.linspace(0,1,40);a=cr(A,False,12);b=cr(B,False,12);f=lambda P,q:np.stack([np.interp(q,np.linspace(0,1,len(P)),P[:,k]) for k in(0,1)],1);o.open([np.concatenate([f(a,t),f(b,t)[::-1]])],.30);q=(np.arange(n)+.5)/n;e=f(b,q);m=f(a,q)*.45+e*.55
    o.thin([ell(p[0],p[1],r,r*.92) for p in e],v);o.open([ell(p[0],p[1]+r*.12,r*.42,r*.40) for p in e],.62);o.open([ell(p[0],p[1],r*.26,r*.26) for p in m],.60);o.solid([ribbon(f(a,t),np.full(40,1.6)),ribbon(f(b,t),np.full(40,1.0))],.95)
def frances(s,x,y,u,f=1,nod=0.,br=0.,sway=0.):
    """the younger one: long wavy hair, a ring of flowers, a lace collar"""
    o=On(s,x,y,u,f);P=small('frances',nod,br,.80,14);d=np.array([0,14.]);h=lambda Q:[q+d for q in nodded(Q,nod)];o.solid(P)
    cloth(o,[(-36,120),(-8,128),(24,122)],.17)
    folds(o,[[(-46,190),(-52,250),(-50,330)],[(-20,200),(-22,280),(-28,370)],[(8,206),(14,280),(14,370)],[(30,190),(42,250),(50,330)]]);o.solid([limb([(-30,214),(10,232),(50,212)],[1.2,1.8,1.2])],.95)
    lace(o,[(-40,112),(-12,122),(20,116),(32,110)],[(-64,140),(-34,160),(4,162),(34,148),(43,130)],9,7.6)
    sw=lambda y:sway*max(0,(y-60)/140)**1.5*16
    H=C([(-14,70),(-48,62),(-66,60),(-76+sw(84),84),(-70+sw(106),106),(-80+sw(130),130),(-72+sw(152),152),(-80+sw(178),178),(-66+sw(196),196),(-52+sw(184),184),(-40+sw(196),196),(-30+sw(176),176),(-22,150),(-20,110)]);o.solid([H],.985)
    for a,y0,y1 in((-66,88,168),(-58,64,184),(-48,80,176),(-39,72,190),(-31,96,166)):
        m=lambda q:y0+(y1-y0)*q;o.open([st([(a+2,m(0)),(a-5+sw(m(.33)),m(.33)),(a+3+sw(m(.66)),m(.66)),(a-4+sw(y1),y1)],1.15)],.40)
    o.solid([limb([(-70+sw(120),120),(-90+sw(140),138),(-86+sw(166),166),(-98+sw(188),190)],[1.8,1.5,.4]),limb([(-60+sw(186),188),(-68+sw(206),206),(-60+sw(222),222)],[2.4,1.8,.4]),limb([(-40+sw(190),190),(-34+sw(208),208),(-42+sw(218),220)],[2.2,1.4,.4])],.93)
    o.solid(h([limb([(-62,-22),(-46,-44),(-20,-58),(8,-61),(30,-50)],[3.2,3.6,3.6,3.2])]))
    for i,(a,b,r) in enumerate([(-62,-22,13),(-47,-46,15),(-24,-61,14),(1,-68,16),(24,-61,14),(39,-45,11)]):bloom(o,h,a,b,r,.3+i*.8,1.,-2.5+i*.36)
    return o
def elsie(s,x,y,u,f=1,nod=0.,br=0.,sway=0.):
    """the older one: a big ribbon, a long tail of hair, a sailor collar"""
    o=On(s,x,y,u,f);P=person('elsie',0,nod,br);h=lambda Q:nodded(Q,nod);o.solid(P);cloth(o,[(-34,104),(-6,116),(22,108)],.15)
    folds(o,[[(-40,206),(-58,280),(-66,390)],[(-8,212),(-14,300),(-22,400)],[(26,206),(36,290),(44,390)],[(56,214),(74,290),(90,380)]])
    K=C([(-30,100),(-58,116),(-84,142),(-90,196),(-56,204),(-20,200),(4,176),(24,140),(28,110),(0,114)]);o.solid([K],.965);q=lambda k:np.stack([-30+(K[:,0]+30)*k,150+(K[:,1]-150)*k],1)
    for k in(.90,.80):o.open([ribbon(np.concatenate([q(k),q(k)[:1]]),np.full(len(K)+1,1.15))],.52)
    o.solid([ell(40,146,9,11,.3),C([(38,140),(62,146),(76,168),(72,196),(60,186),(50,164)]),C([(34,150),(48,170),(50,206),(38,216),(30,190),(28,164)])],.95);o.open([st([(46,150),(58,164),(64,180)],1.3),st([(37,160),(41,180),(40,200)],1.3)],.5)
    sw=lambda y:sway*max(0,(y-60)/200)**1.4*26
    T=C([(-40,48),(-58,62),(-70,92),(-78+sw(126),126),(-76+sw(160),160),(-88+sw(196),196),(-80+sw(232),232),(-88+sw(262),262),(-70+sw(250),250),(-60+sw(262),262),(-48+sw(226),226),(-38+sw(180),180),(-30+sw(130),130),(-22,92)]);o.solid([T],.985)
    for a,y0,y1 in((-70,104,214),(-60,74,244),(-50,92,226),(-42,70,196)):
        m=lambda q:y0+(y1-y0)*q;o.open([st([(a+4,y0),(a-4+sw(m(.4)),m(.4)),(a-8+sw(m(.7)),m(.7)),(a-3+sw(y1),y1)],1.3)],.42)
    o.open(h([st([(-46,-6),(-49,14),(-50,34)],1.2),st([(-36,-34),(-43,-8),(-47,30)],1.2),st([(-20,-48),(-33,-16),(-42,28)],1.2)]),.42)
    o.solid([limb([(-86+sw(196),200),(-100+sw(226),226),(-96+sw(252),254)],[1.8,1.4,.4]),limb([(-70+sw(250),250),(-74+sw(276),276),(-66+sw(290),290)],[2.2,1.5,.4]),limb([(-36,20),(-30,40),(-24,60)],[1.4,1.2,.4])],.94)
    B=np.array([-50.,46.]);b=lambda Q:h([rot(p,.10-sway*.10,B) for p in Q]);L1=C([(-50,46),(-66,24),(-94,10),(-116,18),(-118,40),(-104,56),(-76,56)]);L2=C([(-50,46),(-44,22),(-26,4),(-10,8),(-10,26),(-24,42)]);o.thin(b([L1,L2]),.86);o.solid(b([limb([(-54,44),(-78,34),(-104,30)],[2.6,2.0,.6]),limb([(-54,48),(-76,48),(-98,50)],[2.,1.6,.5]),limb([(-47,42),(-34,26),(-18,16)],[2.2,1.7,.5]),ell(-50,46,10,9)]))
    o.thin(b([C([(-54,50),(-74,72),(-98,104),(-110,132),(-92,128),(-74,104),(-50,64)]),C([(-48,52),(-54,84),(-66,120),(-52,128),(-42,96),(-40,62)])]),.84)
    return o
def coat(o,neck,v=.09):
    cloth(o,neck,v)
def wright(s,x,y,u,f=1,nod=0.,br=0.):
    """her father: flat cap, scarf knotted at his throat, coat collar turned up"""
    o=On(s,x,y,u,f);h=lambda Q:nodded(Q,nod);o.solid(person('wright',0,nod,br));coat(o,[(-44,112),(0,122),(40,112)])
    o.solid(h([ell(-2,-68,7,4.5),limb([(-60,-26),(-20,-20),(34,-28)],[1.4,2.6,1.6])]));o.open(h([st([(-56,-30),(-20,-25),(30,-33)],1.3),st([(-4,-64),(-28,-50),(-44,-34)],1.),st([(2,-64),(28,-54),(50,-40)],1.)]),.42)
    o.solid([C([(-42,70),(-54,76),(-64,98),(-66,128),(-40,138),(-20,126),(-24,96),(-30,78)])],.975);o.open([st([(-46,82),(-55,104),(-54,126)],1.3)],.45)
    o.solid([C([(-24,92),(10,96),(40,90),(52,98),(50,114),(20,122),(-20,118)]),C([(38,104),(56,110),(72,130),(84,160),(70,166),(54,146),(36,122)]),C([(32,110),(44,134),(48,168),(34,172),(26,146),(22,118)])],.97);o.open([st([(-14,104),(14,108),(40,102)],1.3),st([(48,116),(62,134),(72,154)],1.3),st([(33,122),(38,144),(39,164)],1.2)],.45)
    folds(o,[[(-40,140),(-20,190),(6,262),(14,380)],[(44,176),(30,220),(20,300)],[(-74,170),(-70,240),(-76,330)],[(-58,176),(-50,250),(-56,360)]],.98,2.2);o.solid([ell(30,266,5,5),ell(32,316,5,5),ell(33,366,5,5)]);o.open([st([(-36,146),(-14,196),(12,262)],1.1)],.35)
    return o
def glasshand(o,g,grip,P0=(58,176),E0=(118,286),r=62.,tone=1.):
    """his arm comes up from the elbow, the cuff shows, four fingers close round the handle. g: middle of the lens, grip: where he holds it"""
    g=np.array(g,float);w=np.array(grip,float);ax=(w-g)/np.linalg.norm(w-g);el=np.array(E0,float);sh=np.array(P0,float);fa=(w-el)/np.linalg.norm(w-el);wr=w-fa*30;n=np.array([-fa[1],fa[0]])
    o.solid(round_([tuple(sh),tuple((sh+el)/2+[-6,6]),tuple(el)],[40,40,33])+round_([tuple(el),tuple((el+wr)/2),tuple(wr)],[33,27,20.5]),.93)
    m1=(sh+el)/2;o.open([st([tuple(sh+[-34,-4]),tuple(m1+[-40,14]),tuple(el+[-27,14])],1.5),st([tuple(el+n*20),tuple(el*.6+wr*.4+n*23),tuple(el*.2+wr*.8+n*19)],1.4)],.40);o.solid([st([tuple(el+[-30,-10]),tuple(el+[-12,-18]),tuple(el+[8,-22])],2.4),st([tuple(el+[-24,8]),tuple(el+[-6,-2]),tuple(el+[16,-6])],2.0)])
    cf=lambda a,b,w0,w1:np.array([wr+fa*a+n*w0,wr+fa*b+n*w1,wr+fa*b-n*w1,wr+fa*a-n*w0]);o.solid([cf(-4,0,21.5,21.5)]);o.thin([cf(0,11,18,16.5)],.70);o.solid([cf(10,11.6,16.8,16.6)]);o.solid([ell(*(wr+fa*5-n*9),2.4,2.4)])                                        # shirt cuff and its button
    o.solid([ribbon(np.stack([g+ax*(r+2),g+ax*(r+18)]),np.array([6.5,6.5])),ribbon(np.stack([g+ax*(r+16),g+ax*(r+44),g+ax*(r+74),g+ax*(r+104)]),np.array([7.5,9.5,8.5,9.8]))]+[ell(*(g+ax*(r+18)),9,9)])
    q=np.array([-ax[1],ax[0]]);q=q if np.dot(q,w-el)>0 else -q                     # the side of the handle the fingers wrap to
    o.solid([limb([wr+fa*11,wr+fa*20,w+fa*4],[13.0,16.5,16.5]),ell(w[0],w[1],17,19,math.atan2(ax[1],ax[0]))])
    for k in range(4):
        c=w+ax*(-20+k*11.6)+q*4;t=c+q*(17-1.6*abs(k-1.3));o.solid([limb([c-q*10,(c+t)/2+ax*.5,t],[6.2,6.1,5.0]),ell(t[0],t[1],5.0,5.0)]);o.open([st([tuple(c+ax*5.8-q*7),tuple(c+ax*5.8+q*4),tuple(c+ax*5.8+q*15)],.9)],.50 if k<3 else 0.)
    th=w-ax*22-q*8;o.solid(round_([tuple(w-q*12),tuple(th),tuple(th-ax*13+q*7),tuple(th-ax*16+q*16)],[8,7.4,6.2,4.8]));return o
def lensring(o,g,r=62.,inside=None):
    """the rim, then the light it lets through"""
    o.s.hole(o.m([ell(g[0],g[1],r+1,r+1,0,90)]));t=np.linspace(0,2*np.pi,120);R=np.stack([g[0]+(r+4.5)*np.cos(t),g[1]+(r+4.5)*np.sin(t)],1);o.solid([ribbon(R,np.full(120,5.4))]);o.thin([ell(g[0],g[1],r,r,0,90)],.10);R2=np.stack([g[0]+(r-7)*np.cos(t),g[1]+(r-7)*np.sin(t)],1);o.thin([ribbon(R2,np.full(120,2.2))],.16);return o
def doyle(s,x,y,u,f=1,nod=0.,br=0.,arm=None,grip=None,r=62.,front=None):
    """a big man: strong nose, walrus moustache, ear, wing collar, tie, lapels and a watch chain. front: the layer his arm and lens hang in"""
    o=On(s,x,y,u,f);h=lambda Q:nodded(Q,nod);P=person('doyle6',0,nod,br);k=np.clip((P[0][:,1]-100)/90,0,1);P[0][:,0]*=1+.24*k*k*(3-2*k);o.solid(P);coat(o,[(-50,113),(0,125),(44,113)])
    o.solid(h([C([(55,21),(62,22),(69,25.4),(74.4,31),(77,38),(77.6,46),(75,53.6),(71.4,49),(65,46.6),(57,45.4),(47,46),(35,50),(28,49),(35,42),(42,33),(48,26)])]))                                        # the moustache starts under his nose and hangs past his lip
    o.open(h([st([(58,26),(66,31),(71,38),(73.6,46)],1.0),st([(52,29),(46,36),(37,44.6)],1.0),st([(56,31),(61,37),(64,43)],.9)]),.42)
    o.open(h([st([(-9,-3),(-19,-7),(-25,1),(-23,12),(-15,22),(-10,24)],1.5),st([(-11,3),(-17,3),(-18,10),(-13,15)],1.1)]),.50)                                                                              # his ear
    o.open(h([st([(27,-49),(6,-51),(-16,-45),(-34,-30)],1.3),st([(20,-42),(-2,-42),(-20,-34)],1.0),st([(-50,4),(-47,24),(-41,42)],1.1),st([(-4,-9),(-3,4),(-1,18)],1.0)]),.34)                                 # side parting, clipped back, sideburn
    V=[(-6,112),(24,120),(52,110),(54,150),(47,190),(38,226),(22,190),(4,150)]                                                                                                                             # shirt front: one layer of linen, so more light comes through
    o.open([C(V)],.34);Q=C([(-37,91),(4,101),(44,93),(52,90),(60,100),(63,107),(50,109),(6,119),(-38,111)]);o.solid([Q]);o.open([np.array([4,105])+(Q-[4,105])*[.955,.90]],.42);o.solid([limb([(-38,111),(6,119),(50,109)],[1.2,1.6,1.2])]);o.solid([st([(46,95),(49,103),(58,106)],1.4)])
    o.solid([C([(31,107),(45,106),(49,118),(43,128),(31,127),(27,117)]),C([(33,125),(43,126),(52,158),(46,198),(38,208),(29,198),(27,158)])]);o.open([st([(37,130),(40,158),(38,190)],1.2),st([(33,112),(40,116),(45,121)],1.)],.42)      # knot and tie
    o.solid([np.array([(-14,110),(-40,132),(-52,176),(-30,172),(-34,188),(4,252),(36,300),(38,226),(18,186),(2,148)],float),np.array([(52,108),(70,126),(84,168),(66,168),(72,182),(56,238),(38,300),(38,226),(49,186),(54,148)],float)],.985)      # lapels, two layers of cloth
    o.open([st([(-40,133),(-52,175),(-31,172),(-34,188),(4,252),(34,298)],1.3),st([(70,127),(84,167),(67,168),(72,182),(56,238),(40,296)],1.2)],.50);folds(o,[[(-96,190),(-88,270),(-92,380)],[(-72,196),(-62,280),(-66,390)],[(92,200),(84,280),(88,390)]],.985,2.4)
    o.solid([ell(37,322,5.5,5.5),ell(38,366,5.5,5.5),C([(-62,214),(-40,206),(-36,221),(-58,229)]),leaf(-56,213,18,4.4,-1.35),leaf(-47,211,16,4,-1.0)],.97)
    if arm is not None:
        a=On(front,x,y,u,f) if front is not None else o;glasshand(a,arm,grip,r=r)
    return o
def specs(o,h,x=55,y=-3):
    R=lambda a,b,r:np.stack([a+r*.46*np.cos(np.linspace(0,2*np.pi,40)),b+r*np.sin(np.linspace(0,2*np.pi,40))],1);o.solid(h([ribbon(R(x+1,y,13),np.full(40,1.7)),limb([(x-4,y-4),(x-24,y-6),(x-47,y-2)],[1.7,1.7,1.4])]))
def oldelsie(s,x,y,u,f=1,nod=0.,br=0.):
    """Elsie at eighty: set hair, glasses, a blouse with a big soft bow"""
    o=On(s,x,y,u,f);h=lambda Q:nodded(Q,nod);o.solid(person('oldelsie',0,nod,br));specs(o,h);cloth(o,[(-34,108),(-6,120),(22,110)],.12)
    o.open(h([limb(p,[.4,1.0,.4]) for p in([(-54,-20),(-40,-34),(-20,-40)],[(-58,8),(-44,-8),(-26,-14)],[(-54,34),(-40,20),(-24,16)],[(-12,-54),(8,-60),(26,-52)],[(-20,-30),(2,-38),(24,-36)])]),.42)
    o.thin([C([(12,112),(30,94),(56,90),(70,104),(66,124),(44,132),(22,124)]),C([(6,112),(-12,100),(-34,102),(-40,118),(-24,130),(-4,124)])],.86);o.thin([C([(12,118),(30,138),(44,176),(40,204),(24,196),(14,160)]),C([(6,120),(8,150),(0,190),(-14,196),(-14,160),(-4,130)])],.84);o.solid([ell(9,115,10,9),limb([(14,113),(34,108),(56,106)],[2.4,1.8,.5]),limb([(4,115),(-14,113),(-30,114)],[2.2,1.7,.5]),limb([(14,124),(26,150),(32,184)],[2.,1.6,.4]),limb([(4,124),(2,150),(-6,182)],[1.8,1.5,.4])])
    folds(o,[[(-46,140),(-34,200),(-26,300),(-30,400)],[(44,150),(38,210),(34,300),(34,400)],[(-74,210),(-80,290),(-92,390)],[(62,220),(72,290),(88,380)]],.97,2.0);o.solid([ell(6,250,4.6,4.6),ell(4,300,4.6,4.6),ell(2,350,4.6,4.6)]);return o
def oldfrances(s,x,y,u,f=1,nod=0.,br=0.):
    """Frances in her seventies: a hat with flowers on it again, glasses, a brooch"""
    o=On(s,x,y,u,f);h=lambda Q:nodded(Q,nod);o.solid(person('oldfrances',0,nod,br));specs(o,h,53,-1);cloth(o,[(-34,108),(-6,120),(22,110)],.12)
    o.solid(h([limb([(-60,-18),(-20,-26),(36,-36)],[1.6,3.,1.8])]));o.open(h([st([(-54,-24),(-18,-33),(34,-43)],1.4)]),.45)
    for i,(a,b,r) in enumerate([(-50,-40,14),(-37,-65,16),(-10,-75,13)]):bloom(o,h,a,b,r,.2+i,1.,-2.6+i*.55)
    o.solid([C([(-34,96),(-56,112),(-60,140),(-30,168),(4,182),(16,176),(-8,148),(-20,122)]),C([(22,104),(44,114),(50,134),(34,166),(18,178),(16,150),(18,126)])],.975);o.open([st([(-46,122),(-34,150),(0,174)],1.2),st([(40,122),(36,144),(22,168)],1.1)],.42);o.solid([ell(15,184,10,12)]);o.open([ell(15,184,5.6,7.4)],.62);o.solid([ell(15,182,2.6,3.6)],.9)
    folds(o,[[(14,198),(12,280),(10,400)],[(-56,200),(-62,290),(-76,390)],[(-34,210),(-36,300),(-44,400)],[(46,210),(58,290),(72,380)]],.97,2.0);o.solid([ell(24,226,4.8,4.8),ell(25,280,4.8,4.8),ell(26,334,4.8,4.8)]);return o
def keyhole6(s,x,y,u,f,k,cx=-3,cy=172,z=.86):
    """light through a keyhole in somebody's chest: the number of people who know"""
    if k>0:
        o=On(s,x,y,u,f);return o.m(keyhole(cx,cy,k,z))
    return []

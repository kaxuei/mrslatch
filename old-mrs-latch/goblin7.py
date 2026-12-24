"""The three goblins of episode 7 (kallikantzaroi), as shadows with depth. Thin, hairy, on goat legs, and each with its own face.
lang: donkey ears, one with a bite out of it, a nose that hangs over his lip, a goatee. rund: horns, tusks, a belly. lite: no bigger than a cat, ears like a bat, one huge eye, a tongue.
Joints are given in drawing units, y points down, facing right. Monsters have one eye of light."""
from cast5 import *
from gnome6 import lock,qb
from troll6 import eye4,hairs
class G7(On):
    """hd: where the head sits. nd: how far it nods"""
    def __init__(o,s,x,y,u,f=1,hd=(0,0),nd=0.,hk=1.):super().__init__(s,x,y,u,f);o.hd=np.array(hd,float);o.nd=nd;o.hk=hk
    def h(o,Q):return [rot(q,o.nd,np.zeros(2))*o.hk+o.hd for q in Q]
def turned(Q,a,c):return [rot(q,a,np.array(c,float)) for q in Q]
def fur(o,c,w,side,n,l,seed=1,v=.98,lean=.30,a=0.,b=1.):
    """hair standing off one side of a body part, lying back toward the tail"""
    r=np.random.RandomState(seed);d=np.gradient(c,axis=0);d/=np.maximum(np.hypot(d[:,0],d[:,1]),1e-6)[:,None];m=np.stack([-d[:,1],d[:,0]],1)*side;w=np.broadcast_to(w,len(c));L_=[]
    for i in range(n):
        q=int((a+(b-a)*(i+.5)/n)*(len(c)-1));k=l*(.65+.7*r.rand());p=c[q]+m[q]*w[q]*.72;e=c[q]+m[q]*(w[q]+k*(1-lean))+d[q]*k*(.55+lean);L_.append(lock(tuple(p),tuple(c[q]+m[q]*(w[q]+k*.30)+d[q]*k*.35),tuple(e),7+4*r.rand()))
    o.solid(L_,v)
def strokes(o,c,w,n,seed=2,v=.34,l=26,a=.06,b=.94):
    """light between the hairs"""
    r=np.random.RandomState(seed);d=np.gradient(c,axis=0);d/=np.maximum(np.hypot(d[:,0],d[:,1]),1e-6)[:,None];m=np.stack([-d[:,1],d[:,0]],1);w=np.broadcast_to(w,len(c));P=[]
    for i in range(n):q=int((a+(b-a)*r.rand())*(len(c)-1));p=c[q]+m[q]*w[q]*(1.5*r.rand()-.75);k=l*(.7+.7*r.rand());P.append(st([tuple(p),tuple(p+d[q]*k*.5+m[q]*3),tuple(p+d[q]*k)],1.9))
    o.open(P,v)
def body7(o,P,w,seed=1,hair=34,n=26,v=.985,light=16,inner=True):
    """a hunched back from the neck to the rump: P the middle line, w how thick it is at each point"""
    c=cr(np.array(P,float),False,14);W_=np.interp(np.linspace(0,1,len(c)),np.linspace(0,1,len(w)),w);o.solid([ribbon(c,W_),ell(c[0][0],c[0][1],W_[0],W_[0]),ell(c[-1][0],c[-1][1],W_[-1],W_[-1])],v);fur(o,c,W_,1,n,hair,seed,v);fur(o,c,W_,-1,n//2,hair*.55,seed+7,v,.75) if inner else None;strokes(o,c,W_,light,seed+3);return c,W_
def tail7(o,p,q,e,tuft=26):
    c=qb(p,q,e,22);o.solid([ribbon(c,np.linspace(7,3.4,22))]+[lock(e,(e[0]+math.cos(a)*tuft*.7,e[1]+math.sin(a)*tuft*.7),(e[0]+math.cos(a+.3)*tuft*1.5,e[1]+math.sin(a+.3)*tuft*1.5),7) for a in np.linspace(-2.8,.2,6)+math.atan2(e[1]-q[1],e[0]-q[0])+1.3])
def leg7(o,hip,knee,hock,hoof,k=1.,toe=1,seed=5,v=.985):
    """a goat's leg: the thigh is all wool, the heel bends the wrong way, the hoof is split"""
    hip,knee,hock,hoof=(np.array(p,float) for p in(hip,knee,hock,hoof));A=lambda a,b,w:round_([tuple(a),tuple((a+b)/2),tuple(b)],[q*k for q in w])
    o.solid(A(hip,knee,(38,34,22))+A(knee,hock,(22,16,11))+A(hock,hoof,(11,9,10)),v);r=np.random.RandomState(seed);d=knee-hip;L_=np.hypot(*d);d=d/L_;m=np.array([-d[1],d[0]])
    o.solid([lock(tuple(hip+d*L_*q+m*s*30*k*(1-.35*q)),tuple(hip+d*(L_*q+16*k)+m*s*44*k*(1-.35*q)),tuple(hip+d*(L_*q+(40+14*r.rand())*k)+m*s*38*k*(1-.35*q)),7.5*k) for s in(-1,1) for q in np.linspace(.0,.92,8)],v)
    e=hock-knee;e=e/max(np.hypot(*e),1e-6);t=np.array([-e[1],e[0]]);o.solid([lock(tuple(knee+e*(8+16*i)*k+t*s*12*k),tuple(knee+e*(22+16*i)*k+t*s*22*k),tuple(knee+e*(44+16*i)*k+t*s*15*k),5.5*k) for i in range(3) for s in(-1,1)],v)
    g=hoof-hock;g=g/max(np.hypot(*g),1e-6);n=np.array([-g[1],g[0]])*-toe;H=lambda x,y:tuple(hoof+n*x*k+g*y*k);o.solid([C5([H(-13,-10),H(0,-14),H(13,-10),H(27,14),H(28,22),H(-15,22),H(-17,8)],6)],v);o.open([st([H(5,-6),H(9,8),H(12,21)],2.2)],.62)
    o.open([st([tuple(hip+d*L_*q+m*j),tuple(hip+d*(L_*q+14)+m*(j+2)),tuple(hip+d*(L_*q+30)+m*j)],1.9) for q,j in((.10,-12),(.22,10),(.42,-6),(.56,9),(.70,-3))],.34)
def nails(o,F,v):o.solid(F,v)
def hand7(o,p,a,kind='spread',k=1.,v=.985,bend=0.,fold=0):
    """long knobbly fingers, a nail on each. point: one finger out. spread: all of them. claw: hooked over an edge. fist: round something. fold: how many fingers are folded away while it counts"""
    c,s=math.cos(a),math.sin(a);Q=lambda x,y:(p[0]+k*(x*c-y*s),p[1]+k*(x*s+y*c))
    def F(P,w,nail=1.):
        L_=round_([Q(*q) for q in P],[r*k for r in w]);L_+=[ell(*Q(*P[i]),w[i]*k*1.16,w[i]*k*1.16) for i in range(1,len(P)-1)];a_,b=np.array(P[-2],float),np.array(P[-1],float);d=(b-a_)/max(np.hypot(*(b-a_)),1e-6);n=np.array([-d[1],d[0]])
        if nail:e=b+d*24*nail+n*5*nail;L_.append(C5([Q(*(b-n*w[-1]*1.0-d*2)),Q(*(b+d*12*nail-n*3.2)),Q(*e),Q(*(b+d*10*nail+n*5.0)),Q(*(b+n*w[-1]*1.0-d*2))],5))
        return L_
    o.solid([ell(*Q(13,0),21*k,15.5*k,a),ell(*Q(0,0),12*k,11*k)],v)
    if kind=='point':o.solid(F([(24,-7),(54,-13+bend*4),(86,-8+bend*14),(112,2+bend*30)],[7.6,6.6,5.6,4.2],1.15)+[x for q in(0,8,15) for x in F([(24,q),(46,q+3),(37,q+13)],[7.,6.2,5.],.5)]+F([(4,-12),(20,-24),(40,-23)],[7,6,4.6],.7),v);o.open([st([Q(26,3),Q(42,6)],1.5),st([Q(26,11),Q(40,14)],1.5),st([Q(30,-9),Q(80,-9+bend*12)],1.4)],.42)
    if kind=='spread':o.solid([x for i,(b,l) in enumerate(((-.42,74),(-.13,86),(.15,82),(.44,66))) for x in (F([(24*math.cos(b),24*math.sin(b)),(l*.58*math.cos(b),l*.58*math.sin(b)-4),(l*math.cos(b*1.12),l*math.sin(b*1.12))],[7.2,6.4,4.6]) if i>=fold else F([(24*math.cos(b),24*math.sin(b)),(40*math.cos(b),40*math.sin(b)+4),(30*math.cos(b),30*math.sin(b)+12)],[7.,6.2,5.],.4))]+F([(2,-13),(20,-34),(44,-46)],[7.4,6.2,4.6],.8),v)
    if kind=='claw':o.solid([x for q,l in((-13,1.),(-4,1.1),(5,1.06),(13,.9)) for x in F([(22,q),(50*l,q-9),(70*l,q+8),(73*l,q+32*l)],[7.,6.4,5.4,4.2])]+F([(4,14),(18,30),(34,34)],[7,6,4.6],.8),v);o.open([st([Q(24,q),Q(46,q-6)],1.5) for q in(-8,1,9)],.40)
    if kind=='fist':o.solid([x for q in(-12,-4,4,12) for x in F([(18,q),(37,q-1),(34,q+8)],[7.2,6.6,5.4],.35)]+F([(2,-14),(20,-20),(34,-10)],[7,6.2,5],.4),v);o.open([st([Q(20,q),Q(38,q-1)],1.5) for q in(-8,0,8)],.42)
    if kind=='flat':o.solid([x for q,l in((-9,80),(-2,88),(5,82),(11,68)) for x in F([(22,q),(l*.55,q-3),(l,q+2)],[7,6.2,4.4])]+F([(4,-12),(22,-26),(44,-28)],[7,6,4.6],.8),v);o.open([st([Q(24,q),Q(66,q)],1.3) for q in(-5,2,8)],.40)
def arm7(o,sh,el,wr,kind='spread',a=None,k=1.,hk=1.,v=.985,seed=4,bend=0.,fold=0,part=3):
    """a long thin arm with a fringe of hair under it. a: which way the hand points. part: 1 only the upper arm (when it is behind something), 2 only the rest, 3 all"""
    sh,el,wr=(np.array(p,float) for p in(sh,el,wr));o.solid((round_([tuple(sh),tuple((sh+el)/2),tuple(el)],[21*k,16*k,12.5*k]) if part&1 else [])+(round_([tuple(el),tuple((el+wr)/2),tuple(wr)],[13.5*k,12*k,8.6*k]) if part&2 else [])+[ell(*el,15*k,14*k)],v);r=np.random.RandomState(seed)
    for p,q,w0,w1,n in((sh,el,17,11,7),(el,wr,11,7,9))[part==2:2-(part==1)]:
        d=q-p;L_=np.hypot(*d);d=d/max(L_,1e-6);m=np.array([-d[1],d[0]]);m=m if m[1]>0 or abs(m[1])<.15 else -m;o.solid([lock(tuple(p+d*L_*t+m*w0*.6*k),tuple(p+d*(L_*t+9*k)+m*(w0+15*r.rand())*k),tuple(p+d*(L_*t+(16+12*r.rand())*k)+m*(w0+16+16*r.rand())*k),5.4*k) for t in np.linspace(.05,.86,n)],v)
        o.open([st([tuple(p+d*L_*t+m*-3),tuple(p+d*(L_*t+18*k)+m*2)],1.7) for t in(.22,.48,.72)],.34)
    if part&2:hand7(o,tuple(wr),math.atan2(*(wr-el)[::-1]) if a is None else a,kind,hk,v,bend,fold)
def warts(o,L_):o.solid(o.h([ell(x,y,r,r) for x,y,r in L_]))
def lang(o,mood='round',eye=1.,look=0.,mouth=0.,ear=0.,ear2=0.,wind=0.,v=.99,tongue=0.):
    j=30*mouth;h=o.h
    for q,z,k in((-.42+ear2,.90,.94),(ear,1.,1.)):
        T=lambda Q:[rot(np.array(p,float)*[1,k],q,np.array([-36.,-66.])) for p in Q];o.solid(h(T([C5([(-60,-52),(-82,-108),(-98,-176),(-96,-232),(-80,-262),(-60,-230),(-38,-176),(-22,-116),(-14,-70)],9)])),v*z+.0)
        o.open(h(T([C5([(-52,-84),(-72,-136),(-82,-190),(-78,-224),(-62,-196),(-46,-148),(-36,-98)],8)])),.36);o.solid(h(T([lock((-50,-80),(-62,-120),(-74,-160),5),lock((-42,-80),(-50,-112),(-56,-140),4.4)])))
        if k==1.:o.s.hole(o.m(h(T([np.array([(-112,-214),(-84,-204),(-90,-196),(-80,-190),(-88,-182),(-110,-178)],float)]))))                                                           # somebody bit him once
        else:o.solid(h(T([lock((-80,-250),(-92,-282),(-70,-300),6)])))
    o.solid(h([C5([(-66,24),(-80,-18),(-68,-60),(-32,-88),(14,-90),(46,-75),(62,-56),(72,-38),(100,-20),(134,6),(164,40),(184,76),(186,98),(172,106),(155,90),(134,73),(112,64),(102,68),(98,77),(60,84),(0,82),(-42,62)]),
        C5([(-46,40),(-22,70),(30,88+j*.3),(70,90+j*.8),(98,86+j),(113,96+j),(110,114+j),(86,125+j),(40,124+j*.7),(-10,112+j*.4),(-52,84)])]),v)
    if mouth>.05:o.open(h([C5([(6,86),(56,86),(96,79),(98,86+j),(62,90+j*.82),(16,90+j*.36)],7)]),.82)
    else:o.open(h([st([(14,92),(58,95),(102,84)],2.6),st([(6,80),(12,92),(6,104)],2.2)]),.44)
    if tongue>.03:c=qb((40,96+j*.6),(96,104+j+10*tongue),(104+20*tongue,130+j+70*tongue),18);o.solid(h([ribbon(c,np.interp(np.linspace(0,1,18),[0,.7,1],[11,9,3]))]),v)
    o.solid(h([np.array(t,float) for t in([(40,82),(54,82),(48,102)],[(79,78),(92,77),(87,98)],[(62,94+j*.8),(74,93+j*.85),(66,74+j*.8)],[(20,84),(30,84),(26,95)])]))
    o.open(h([st([(156,84),(166,76),(178,86)],3.),st([(-8,18),(8,46),(38,60)],2.4),st([(16,-6),(38,3),(62,-4)],2.),st([(22,4),(42,11),(60,6)],1.6),st([(76,-24),(96,-10),(108,6)],1.7),st([(92,30),(120,46),(142,64)],1.8)]),.40);warts(o,((118,-13,6.),(150,18,7.5),(152,12,4)));o.solid(h([st([(120,-18),(128,-30),(138,-32)],1.6),st([(152,8),(164,-2),(172,0)],1.5)]))
    hairs(o,[((-50,-60),(-104,-50),(-118,0),15),((-64,-30),(-116,-6),(-120,54),16),((-62,4),(-104,40),(-98,100),16),((-40,40),(-76,80),(-60,136),14),((-20,-86),(-60,-104),(-92,-86),11),((6,-90),(-10,-118),(-40,-118),8)])
    hairs(o,[((70+i*9,116+j-abs(i-2)*3),(72+i*9+wind*10,146+j),(56+i*10+wind*26,178+j-6*abs(i-2)),6.4) for i in range(5)]+[((20+i*15,120+j*.6),(18+i*15,136+j*.6),(8+i*15,150+j*.6),4.6) for i in range(4)])
    eye4(o,(30,-34),mood,eye,look,19.);o.solid(h([lock((-4,-56),(34,-80),(80,-46),10)] if mood!='angry' else [lock((-6,-66),(36,-60),(84,-24),11)]))
def rund(o,mood='round',eye=1.,look=0.,mouth=0.,ear=0.,v=.99,wind=0.):
    j=34*mouth;h=o.h
    for a,b,c,w in(((-26,-92),(-44,-158),(-100,-164),18),((18,-98),(14,-158),(-34,-182),17)):
        q=qb(a,b,c,22);W_=np.linspace(w,1.6,22);o.solid(h([ribbon(q,W_)]),v);o.open(h([st([tuple(q[i]+[-W_[i]*.7,2]),tuple(q[i]+[0,-3]),tuple(q[i]+[W_[i]*.7,0])],1.6) for i in(5,8,11,14)]),.40)
    T=lambda Q:turned(Q,ear,(-72.,-22.));o.solid(h(T([C5([(-66,-46),(-118,-62),(-178,-44),(-212,0),(-214,34),(-186,30),(-138,8),(-84,2)])])),v);o.open(h(T([C5([(-92,-36),(-136,-42),(-180,-22),(-198,10),(-160,-2),(-108,-12)])])),.36);hairs(o,[((-100,-20),(-130,-6),(-156,18),5),((-96,-26),(-128,-22),(-160,-4),5)])
    o.solid(h([C5([(-94,34),(-102,-18),(-84,-70),(-38,-102),(16,-104),(56,-86),(78,-60),(86,-42),(104,-50),(126,-38),(134,-10),(122,14),(102,22),(94,32),(98,42),(60,52),(-20,58),(-72,52)]),
        C5([(-94,20),(-62,50),(0,60),(56,56+j*.5),(104,48+j),(134,58+j),(140,86+j),(112,120+j),(50,142+j*.8),(-24,138+j*.5),(-90,108),(-118,62)])]),v)
    if mouth>.05:o.open(h([C5([(-6,58),(50,54),(96,43),(100,48+j),(58,56+j*.6),(4,62+j*.3)],7)]),.82);o.solid(h([np.array(t,float) for t in([(18,54),(32,53),(26,70)],[(50,52),(64,50),(58,68)])]))
    else:o.open(h([st([(-16,64),(50,64),(112,46)],2.8),st([(-26,52),(-18,64),(-26,78)],2.4)]),.44)
    o.solid(h([lock((122,68+j),(152,46+j),(146,4+j),11,18),lock((86,62+j),(98,44+j),(94,16+j),8)]),v);o.open(h([st([(134,54+j),(146,38+j),(146,18+j)],2.)]),.42)
    o.open(h([ell(118,-16,6.5,9,.2)]),.62);o.open(h([st([(98,-40),(106,-20),(100,6)],2.2),st([(22,-4),(48,4),(74,-8)],2.),st([(-40,10),(-22,36),(8,46)],2.4),st([(-50,96),(0,116),(54,118)],2.2),st([(-30,112),(10,128),(48,130)],1.8),st([(10,-78),(34,-72),(56,-60)],1.8)]),.40);warts(o,((-6,-104,8),(112,-48,6.)))
    hairs(o,[((-60,-80),(-116,-84),(-140,-40),14),((-80,-50),(-134,-30),(-146,24),15),((-90,60),(-130,90),(-124,150),17),((-60,100),(-90,140),(-70,186),16),((-20,126),(-36,160),(-16,196),14),((22,134),(16,164),(36,194),13),((58,130+j*.6),(64,158+j*.6),(84,178+j*.6),11),((-30,-100),(-66,-118),(-96,-108),9)])
    eye4(o,(46,-36),mood,eye,look,17.);o.solid(h([lock((10,-62),(50,-84),(92,-50),11)] if mood!='angry' else [lock((8,-70),(48,-64),(96,-30),12)]))
def lite(o,mood='wide',eye=1.,look=0.,mouth=0.,ear=0.,tongue=0.,v=.99,wind=0.):
    j=26*mouth;h=o.h
    for q,k in((.42+ear*.6,.86),(ear,1.)):
        T=lambda Q:[rot(np.array(p,float)*[k,1],q,np.array([-30.,-40.])) for p in Q];o.solid(h(T([C5([(-14,-70),(-56,-128),(-126,-176),(-178,-184),(-172,-140),(-186,-104),(-156,-76),(-160,-40),(-116,-26),(-60,-6)],8)])),v);o.open(h(T([C5([(-40,-70),(-84,-122),(-150,-160),(-148,-118),(-116,-70),(-76,-38)],8)])),.34);o.open(h(T([st([(-46,-52),(-100,-96),(-158,-104)],2.),st([(-50,-40),(-96,-62),(-144,-50)],2.)])),.40)
    o.solid(h([C5([(-58,12),(-68,-30),(-50,-70),(-8,-88),(36,-80),(62,-56),(68,-34),(82,-32),(100,-44),(112,-34),(102,-12),(80,2),(72,14),(76,24),(50,34),(0,38),(-40,32)]),C5([(-54,14),(-20,36),(30,38+j*.6),(66,28+j),(82,34+j),(78,54+j),(44,68+j*.9),(-6,66+j*.5),(-50,48)])]),v)
    if mouth>.05:o.open(h([C5([(2,38),(40,36),(72,24),(72,30+j),(42,38+j*.7),(10,42+j*.4)],7)]),.82)
    else:o.open(h([st([(-2,44),(40,45),(76,32)],2.6),st([(-10,32),(-4,44),(-12,56)],2.)]),.44)
    o.solid(h([np.array(t,float) for t in([(48,33),(58,31),(55,48)],[(60,30),(70,26),(68,44)])]))
    if tongue>.03:c=qb((34,42+j*.7),(92,46+j+6*tongue),(96+16*tongue,70+j+60*tongue),18);o.solid(h([ribbon(c,np.interp(np.linspace(0,1,18),[0,.7,1],[9,8,3]))]),v);o.open(h([st([tuple(c[5]),tuple(c[10]),tuple(c[15])],1.5)]),.36)
    o.open(h([ell(100,-28,4.6,6.4,.5),st([(-22,2),(-8,20),(14,28)],2.),st([(8,8),(30,14),(52,8)],1.8)]),.42)
    hairs(o,[((-14+i*13,-82),(-28+i*15+wind*8,-120-10*(i%2)),(-34+i*20+wind*22,-150-16*((i*2)%3)),7.4) for i in range(5)]+[((-54,-20),(-88,14),(-80,62),12),((-46,20),(-72,54),(-54,96),12),((-10,60),(-20,84),(-4,108),9),((26,64+j*.6),(28,84+j*.6),(44,100+j*.6),7)])
    eye4(o,(22,-28),mood,eye,look,25.)
HEAD=dict(lang=lang,rund=rund,lite=lite)
def bite(o,f):pass
if __name__=='__main__':                                                        # a quick look at all of them, for checking the outlines
    im=[]
    s=Sh();o=G7(s,-1.75,.75,.0062,1,(60,-40));body7(o,[(20,10),(-50,60),(-90,150),(-70,250),(-10,320)],[34,46,56,58,52],3,38);arm7(o,(-20,90),(90,190),(170,90),'point',-.5);leg7(o,(-10,310),(80,350),(10,430),(40,500));lang(o,'wide',1,.4,.4)
    o=G7(s,.25,.55,.0052,1,(50,0));body7(o,[(10,60),(-20,150),(0,260),(30,340)],[70,120,150,110],5,36,30);leg7(o,(-30,370),(40,420),(-20,470),(20,520));arm7(o,(40,120),(150,190),(220,90),'spread',-.9);rund(o,'angry',1,.3,.5)
    o=G7(s,1.75,.0,.0062,1,(20,60));body7(o,[(0,110),(-40,170),(-30,240),(0,280)],[26,34,40,36],8,26,18);leg7(o,(0,280),(60,300),(10,360),(30,410),.7);arm7(o,(0,150),(60,190),(120,150),'claw',.1,.75,.75);lite(o,'wide',1,.5,.5,0,1.)
    A=cv2.resize(s.a,(W,H),interpolation=cv2.INTER_AREA);cv2.imwrite(sys.argv[1],((1-A[int(2.*PX):int(6.9*PX)])*255).astype(np.uint8))

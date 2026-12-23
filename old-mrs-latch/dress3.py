"""The people of episode 3 as shadows with depth. Painters take (s, x, y, u, f): a layer from sh6, where they stand, how far to sink them, size, which way they face.
The player is drawn from props3.py, the same numbers as the painted figure on the table."""
from dress6 import *
import dress6 as d6,props3 as p3,cast2
from cast6 import CR
from figs import keyhole
# ---------------------------------------------------------------- the machine
def wall(P,x,y,g,f=1,a=0.,c=(0,0)):
    """from the paper figure's own units to the wall. a: how far he bows, about his seat"""
    o=[]
    for p in P:q=rot(np.asarray(p,float),a,np.array(c,float));o.append(np.stack([x+f*q[:,0]*g,y-q[:,1]*g],1))
    return o
def player(s,x,y,g,f=1,arm=0.,bow=0.,front=None,look=1.,plume=0.):
    """arm: turns up (+) about the rivet, the same angle as on the table. front: the layer his arm hangs in"""
    d=p3.turk();T=lambda P,a=0.:wall(P,x,y,g,f,bow+a);strokes=lambda L,w:[limb([tuple(q) for q in p],[.3,w,w,.3]) for p in L]
    pl=lambda P:[rot(p,plume*.12,np.array([74.,-640.])) for p in P];s.thin(T(pl(d['plume'])),.70);s.solid(T(pl([limb([tuple(d['quill'][0][0]),tuple(d['quill'][0][20]),tuple(d['quill'][0][-1])],[3,2.4,.8])]+[limb([tuple(a),tuple((a+b)/2),tuple(b)],[1.1,.9,.3]) for a,b in d['barb']])),.94)
    s.solid(T(d['robe']),.93);s.solid(T([limb(p,[1.2,5.,7.]) for p in d['fold']]),1.);s.solid(T(d['skin']+d['cap']))
    s.solid(T(d['fur']),.99);s.open(T([ribbon(np.concatenate([d['fur'][0],d['fur'][0][:1]]),np.full(len(d['fur'][0])+1,1.8))]),.42);s.open(T(d['frog']),.55)
    s.solid(T(d['turban']),.95);s.open(T(strokes(d['wrap'],2.8)),.40);s.solid(T([limb([(p[0]+4,p[1]+9) for p in q],[1,8,8,1]) for q in d['wrap'][:4]]),1.);s.solid(T(d['band']));s.open(T(strokes([[(-90,-569),(-10,-581),(60,-577),(93,-566)]],2.)),.45);s.open(T([ell(74,-630,23,25)]),.60);s.solid(T([ell(74,-630,14,16)]))
    s.solid(T(d['stache']));s.open(T(strokes([[(84,-444),(112,-436),(140,-414)],[(38,-526),(60,-538),(84,-530)]],2.2)),.45);s.open(T(strokes([[(-30,-488),(-20,-498),(-9,-484),(-14,-462),(-24,-452)]],2.4)),.45);s.open(T(strokes([[(-2,-500),(4,-444),(26,-408),(60,-394)]],2.)),.36)
    A=p3.arm();q=front or s;R=lambda P:T([rot(p,-arm,p3.RIV) for p in P]);q.solid(R(A['sleeve']+A['cuff']+A['hand']));q.open(R([ribbon(np.concatenate([A['cuff'][0],A['cuff'][0][:1]]),np.full(len(A['cuff'][0])+1,2.))]),.50);q.open(R(strokes([[(-30,-250),(30,-184),(110,-142),(200,-170)],[(30,-268),(76,-236),(126,-228),(196,-228)]],2.2)),.30);q.open(R([ell(*p3.RIV,19,19)]),.55);q.solid(R([ell(*p3.RIV,13,13)]));return s
def hand_at(x,y,g,f=1,arm=0.,bow=0.):return wall([rot(np.array([[316.,-176.]]),-arm,p3.RIV)],x,y,g,f,bow)[0][0]
def near(z):
    """how low a layer has to be drawn for its shadow to start at the table right under it"""
    q=(z+.36)/9.96;return -2.35*q/(1-q)
def box3(s,x0,x1,top,foot,fw,wall=.43,seams=.22,lift=0.,tilt=0.,lid=1.,front=True):
    """the cabinet's own shadow: lid, body, plinth, little feet, and the light that comes through the cracks round its doors"""
    w=x1-x0;h=top-wall;R=lambda a,b,c,d:np.array([(x0+a*w,wall+b*h),(x0+c*w,wall+b*h),(x0+c*w,wall+d*h),(x0+a*w,wall+d*h)]);S=[R(.035,.10,.965,.93)]+([R(0,.915,1,1.0)] if lid else [])+[R(.018,.90,.982,.93),R(.012,.075,.988,.17),R(.055,0,.125,.09),R(.875,0,.945,.09)]
    if tilt or lift:S=[rot(p+[0,lift],tilt,np.array([x1,wall])) for p in S]
    s.solid(S);s.solid([np.array([[x0+.055*w,wall+.02*h],[x1-.055*w,wall+.02*h],[foot+fw,near(s.z)],[foot-fw,near(s.z)]])])
    if seams and front:
        L=[R(a,.24,a+.0045,.88) for a in(.345,.655)]+[R(.05,.225,.95,.231)];L=[rot(p+[0,lift],tilt,np.array([x1,wall])) for p in L] if tilt or lift else L;s.open(L,seams)
    return s
# ---------------------------------------------------------------- the people
def head_(who,nod=0.):
    """only the head and neck, closed under the collar"""
    from cut import WHO
    w=WHO[who];t=[p[:2] for p in w['topF']];f=[p[:2] for p in w['face']];j=[p[:2] for p in w['jawF']];return [rot(np.concatenate([C([*t,*f,*j[1:3],(20,92),(-20,92)],8)]),nod,CR)]
def napoleon(s,x,y,u,f=1,nod=0.,br=0.,hat=0.):
    """the hat worn sideways, a high collar, a coat cut away over a white waistcoat, a star on his chest. hat: it jumps off his head"""
    o=On(s,x,y,u,f);h=lambda Q:nodded(Q,nod);P=person('napoleon',0,nod,br);o.solid(P if hat<=0 else [p for p in P]);cloth(o,[(-44,112),(0,120),(42,112)],.10)
    H=[C([(-119,-20),(-117,-38),(-88,-58),(-54,-86),(-16,-101),(22,-98),(54,-82),(88,-56),(114,-36),(119,-20),(96,-22),(50,-34),(0,-38),(-50,-34),(-92,-18)])];o.solid(h(H));o.open(h([st([(-112,-28),(-84,-50),(-52,-77),(-16,-92),(20,-89),(52,-74),(84,-50),(110,-30)],1.7)]),.42)
    K=np.array([14.,-70.]);o.open(h([ell(*K,13,13)]),.62);o.solid(h([ell(*K,8.6,8.6)]));o.open(h([ell(*K,4.4,4.4)]),.70);o.open(h([limb([(14,-60),(17,-48),(19,-38)],[2.6,2.4,2.])]),.5)                    # the cockade
    o.solid([C([(-41,66),(-50,82),(-54,112),(-34,128),(2,132),(38,124),(48,108),(47,82),(40,70),(26,84),(-10,88)])],.985);o.open([st([(-49,86),(-50,108),(-32,121),(2,125),(34,117),(44,104)],1.4)],.5)       # stiff collar
    V=[(2,130),(38,124),(56,150),(66,200),(62,270),(66,340),(18,340),(20,260),(2,190)];o.open([C(V)],.36);o.solid([ell(46,166+q*34,4.4,4.4) for q in range(5)],.98)                                             # waistcoat
    o.solid([C([(-6,128),(-34,150),(-40,190),(-12,196),(14,236),(22,300),(16,360),(-30,360),(-60,250),(-70,170),(-44,132)]),C([(44,122),(66,140),(82,180),(70,190),(72,240),(68,300),(74,360),(96,360),(98,240),(96,170),(74,128)])],.975);o.open([st([(-6,130),(-32,152),(-38,188),(-12,196),(13,236),(20,300)],1.6),st([(45,124),(64,142),(79,180),(69,190),(70,240)],1.5)],.50)
    for k in range(8):                                                             # a star on his coat
        a=k*math.pi/4;o.open([np.array([(-14+math.cos(a-.30)*5,232+math.sin(a-.30)*5),(-14+math.cos(a)*(17 if k%2 else 13),232+math.sin(a)*(17 if k%2 else 13)),(-14+math.cos(a+.30)*5,232+math.sin(a+.30)*5)])],.72)
    o.open([ell(-14,232,5.4,5.4)],.72);E=np.array([-84.,128.]);o.solid([ell(-80,130,30,14,.12)]+[limb([(-106+q*6.8,136+abs(q-3)*-.5),(-108+q*6.8,150),(-108+q*6.8,160)],[3.0,2.8,2.2]) for q in range(8)]);o.open([st([(-104,132),(-80,136),(-56,136)],1.5)],.5)           # epaulette with its fringe
    o.open(h([st([(-12,-4),(-22,-8),(-27,2),(-24,14),(-15,20)],1.4),st([(-46,-20),(-49,10),(-44,44)],1.2),st([(-38,-24),(-41,6),(-37,34)],1.1)]),.42);return o
def reach(o,sh,el,ha,w=(30,25,17),finger=True):
    """an arm that does something: shoulder, elbow, hand, one finger out"""
    sh,el,ha=(np.array(p,float) for p in(sh,el,ha));fa=(ha-el)/np.linalg.norm(ha-el);wr=ha-fa*34;n=np.array([-fa[1],fa[0]]);o.solid(round_([tuple(sh),tuple((sh+el)/2),tuple(el)],[w[0],w[0]*.96,w[1]])+round_([tuple(el),tuple((el+wr)/2),tuple(wr)],[w[1],w[1]*.86,w[2]]),.965)
    o.open([st([tuple(sh+[-4,18]),tuple((sh+el)/2+n*(w[0]*.7)),tuple(el+n*(w[1]*.7))],1.5)],.35);cf=lambda a,b,q:np.array([wr+fa*a+n*q,wr+fa*b+n*q,wr+fa*b-n*q,wr+fa*a-n*q]);o.solid([cf(-15,-1,w[2]+5)]);o.open([cf(1,8,w[2]*.80)],.0);o.thin([cf(-1,9,w[2]*.84)],.72)
    o.solid([limb([wr+fa*8,wr+fa*20,ha-fa*4],[w[2]*.72,w[2]*.86,w[2]*.70]),ell(*(ha-fa*2),w[2]*.80,w[2]*.74)]);t=fa*.80-n*.60*np.sign(n[1] if abs(n[1])>.01 else 1)*-1;t/=np.linalg.norm(t)
    if finger:o.solid([limb([ha-fa*3,ha+fa*12,ha+fa*24+[0,5]],[6.4,5.6,3.8]),limb([ha-fa*6+n*4,ha+n*13+fa*8,ha+n*12+fa*17],[5.6,4.8,3.4]),limb([ha-fa*8-n*4,ha-n*13+fa*3,ha-n*14+fa*12],[5.6,4.8,3.4])])
    return o
def pieceS(s,kind,x,y,h,a=0.,v=1.):
    """a chess piece turned on a lathe: 0 pawn, 1 rook, 2 bishop, 3 king"""
    t=[(0,.30),(.05,.30),(.07,.27),(.11,.25),(.13,.19),(.17,.17),(.24,.115),(.45,.080),(.60,.085)]
    top={0:[(.64,.150),(.67,.150),(.69,.09),(.72,.12),(.78,.165),(.85,.180),(.92,.160),(.97,.10),(1.,0)],1:[(.66,.15),(.72,.185),(.94,.185),(1.,.20),(1.,0)],2:[(.62,.15),(.65,.15),(.67,.08),(.72,.12),(.80,.135),(.88,.10),(.93,.045),(.95,.045),(.975,.05),(1.,0)],3:[(.62,.16),(.65,.16),(.67,.09),(.74,.12),(.84,.165),(.86,.15),(.875,.05),(.89,.05),(.90,.03),(.925,.03),(.925,.085),(.955,.085),(.955,.03),(1.,.03),(1.,0)]}[kind]
    P=np.array(t+top);q=np.concatenate([np.stack([P[:,1],P[:,0]],1),np.stack([-P[:,1],P[:,0]],1)[::-1]])*h
    if abs(a)>1e-4:q=rot(q-[0,h*.42],a,np.zeros(2))+[0,h*.42]
    s.solid([q+[x,y]],v)
    if kind==1:
        for k in(-.09,.09):b=np.array([(k-.03,.955),(k+.03,.955),(k+.03,1.02),(k-.03,1.02)])*h;b=rot(b-[0,h*.42],a,np.zeros(2))+[0,h*.42] if abs(a)>1e-4 else b;s.open([b+[x,y]],1.)
    for yy,w in((.09,.24),(.655,.13)):b=np.array([(-w,yy),(w,yy),(w,yy+.012),(-w,yy+.012)])*h;b=rot(b-[0,h*.42],a,np.zeros(2))+[0,h*.42] if abs(a)>1e-4 else b;s.open([b+[x,y]],.35)
    return s
def inventor(s,x,y,u,f=1,nod=0.,br=0.):
    """Kempelen: a powdered wig with rolled curls and a ribbon, a lace cravat, a coat with big cuffs' braid"""
    o=On(s,x,y,u,f);h=lambda Q:nodded(Q,nod);o.solid(person('inventor',0,nod,br));cloth(o,[(-44,112),(0,122),(42,112)],.10)
    for i,(a,b,r) in enumerate(((-52,4,17),(-55,27,16),(-50,48,14))):
        o.solid(h([ell(a,b,r+8,r*.86)]));t=np.linspace(0,2*np.pi*1.4,34);q=np.stack([a+(r+4)*(1-t/11.)*np.cos(t+2.6),b+r*.66*(1-t/11.)*np.sin(t+2.6)],1);o.open(h([ribbon(q,np.linspace(1.6,.8,34))]),.50)                   # three rolled curls over the ear
    o.open(h([st([(24,-60),(-6,-56),(-36,-40),(-52,-16)],1.4),st([(28,-52),(2,-44),(-24,-28),(-38,-6)],1.3),st([(14,-66),(-22,-60),(-52,-38)],1.1)]),.40)
    B=np.array([-66.,64.]);o.solid(h([C([(-66,64),(-84,50),(-104,50),(-106,70),(-88,78)]),C([(-66,64),(-62,46),(-46,40),(-40,56),(-50,68)]),C([(-70,70),(-88,92),(-98,124),(-108,150),(-90,156),(-78,120),(-60,84)]),ell(-67,64,9,9)]));o.open(h([st([(-72,62),(-88,58),(-100,60)],1.3),st([(-74,82),(-86,110),(-96,144)],1.2)]),.48)
    lace(o,[(6,100),(24,106),(42,102)],[(2,176),(26,196),(56,172)],5,9.5);o.thin([C([(10,100),(40,100),(56,132),(48,160),(26,178),(6,156),(0,126)])],.55);o.solid([st([(14,108),(10,140),(16,168)],2.),st([(28,108),(30,144),(27,180)],2.),st([(40,106),(48,140),(42,164)],2.)],.96)
    o.solid([C([(-34,96),(-8,104),(-4,150),(6,230),(14,330),(-24,330),(-40,230),(-52,140)]),C([(48,100),(66,112),(78,170),(74,250),(74,330),(46,330),(52,230),(56,150)])],.975);o.open([st([(-6,110),(-2,160),(8,240),(16,326)],1.8),st([(52,112),(58,160),(54,240),(48,326)],1.7),st([(-16,110),(-14,160),(-4,240),(2,326)],1.1)],.5);o.open([ell(-10+q*2.6,166+q*34,4.6,4.6) for q in range(5)],.62);folds(o,[[(-70,150),(-60,230),(-66,340)],[(84,160),(84,240),(88,340)]],.98,2.2);return o
def owner(s,x,y,u,f=1,nod=0.,br=0.):
    """Maelzel, the showman: a tall hat, side whiskers, a big bow at his neck, fur on his collar"""
    o=On(s,x,y,u,f);h=lambda Q:nodded(Q,nod);o.solid(person('owner',0,nod,br));cloth(o,[(-44,112),(0,122),(42,112)],.10);o.solid(h([limb([(-78,-24),(-48,-31),(-2,-33),(44,-32),(74,-28)],[.8,4.0,4.8,4.0,.8])]));o.open(h([np.array([(-47,-48),(43,-48),(43.6,-37),(-47.6,-37)])]),.42);o.open(h([st([(-36,-120),(-34,-86),(-36,-52)],2.2),st([(-28,-122),(-26,-90)],1.2)]),.38)
    o.solid(h([C([(-34,-20),(-20,-18),(-10,6),(2,28),(10,46),(-4,54),(-22,40),(-36,14)])]));o.open(h([st([(-26,-8),(-14,16),(-2,40)],1.4),st([(-32,2),(-22,24),(-10,46)],1.2)]),.48);o.open(h([st([(-12,-6),(-3,-12),(3,-2),(-2,10)],1.4)]),.45)
    o.solid([C([(-34,84),(0,92),(40,86),(52,96),(50,112),(4,120),(-38,110)])]);o.open([st([(-32,94),(2,102),(46,96)],1.3)],.45);Q=np.array([36.,112.]);o.solid([C([(36,112),(20,94),(-2,98),(-4,122),(16,130)]),C([(36,112),(54,96),(76,104),(76,126),(56,132)]),C([(32,116),(22,142),(14,176),(34,172),(42,140)]),C([(38,116),(50,140),(62,170),(74,158),(58,130)]),ell(36,113,9,10)]);o.open([st([(28,110),(12,106),(2,112)],1.4),st([(46,110),(60,108),(70,114)],1.3),st([(30,130),(26,152)],1.2)],.5)
    F=[(-46,92),(-68,110),(-84,144),(-78,196),(-46,250),(-20,320),(-2,320),(-10,240),(-24,180),(-26,130),(-30,104)];G=[(56,104),(82,120),(96,156),(88,210),(66,262),(54,320),(38,320),(46,250),(56,190),(58,140)]
    for P in(F,G):
        c=C(P);t=np.arange(len(c));e=c+1.0*np.stack([np.cos(t*2.4),np.sin(t*1.9)],1)*3.4;o.solid([e],.975);m=c.mean(0);r=np.random.RandomState(len(P))
        for i in range(4,len(c)-3,7):
            a=c[i]*.80+m*.20;o.open([st([tuple(a),tuple(a+[2.5,8]),tuple(a+[1.,17])],1.2)],.34)
    o.open([st([(20,184),(22,250),(20,320)],1.3)],.35);o.solid([ell(28,212+q*40,5.,5.) for q in range(3)],.98);folds(o,[[(-66,240),(-58,300),(-62,380)],[(86,240),(84,300),(88,380)]],.98,2.2);return o
def quiet(s,x0,x1,y0,y1,v=.985,soft=.10):
    """where words go, nothing else shines through, and nobody sees where that begins"""
    q=PX*SS;x0,y0=s.to(np.array([x0,y0]));x1,y1=s.to(np.array([x1,y1]));m=np.zeros_like(s.a);m[max(0,int((TOP-y1+soft)*q)):int((TOP-y0-soft)*q),max(0,int((x0-X0+soft)*q)):int((x1-X0-soft)*q)]=1;m=cv2.GaussianBlur(m,(0,0),soft*q*.62);k=s.a>.25;s.a[k]+=((v-s.a)*np.clip(m*1.25,0,1)).clip(0)[k]
def cutat(y,*S):
    """nothing of these people shows below this height"""
    for s in S:s.a[int((TOP-y)*PX*SS):]=0
def onto(s,g,clip=None):
    """lay one drawing over another. clip: only inside this box (x0 x1 y0 y1)"""
    if clip:
        q=PX*SS;m=np.zeros_like(g.a);x0,x1,y0,y1=clip;(a,b),(c,d)=g.to(np.array([x0,y0])),g.to(np.array([x1,y1]));k=(slice(int((TOP-d)*q),int((TOP-b)*q)),slice(int((a-X0)*q),int((c-X0)*q)));m[k]=g.a[k];g.a=m
    np.maximum(s.a,g.a,out=s.a);return s
EAR=[st([(-11,-5),(-21,-9),(-26,1),(-23,13),(-15,20)],1.4),st([(-12,1),(-17,2),(-17,9)],1.)]
def gent(s,who,x,y,u,f=1,nod=0.,br=0.,neck=0,specs_=False,coat_=0,small_=False):
    """a man of the 1820s. neck: 0 wrapped cravat, 1 bow, 2 thick scarf, 3 plain high collar. coat_: 0 wide lapels, 1 shawl collar, 2 buttoned up"""
    o=On(s,x,y,u,f);h=lambda Q:nodded(Q,nod);o.solid(small(who,nod,br) if small_ else person(who,0,nod,br));cloth(o,[(-44,112),(0,122),(42,112)],.10);o.open(h(EAR),.45)
    if specs_:specs(o,h,54,0)
    if neck==0:o.solid([C([(-36,82),(0,90),(38,84),(46,96),(42,112),(2,120),(-40,108)]),C([(16,116),(36,112),(46,140),(38,168),(22,160)])],.99);o.open([st([(-34,94),(2,102),(42,95)],1.4),st([(-36,104),(2,112),(40,104)],1.2),st([(28,118),(34,140),(31,158)],1.2)],.48)
    if neck==1:o.solid([C([(-36,84),(0,92),(38,86),(44,98),(2,112),(-40,104)]),C([(30,104),(12,90),(-8,94),(-8,116),(12,120)]),C([(30,104),(48,92),(66,98),(66,118),(50,122)]),ell(30,105,8,8)]);o.open([st([(22,102),(8,100),(-2,106)],1.3),st([(40,102),(52,102),(60,108)],1.2)],.5)
    if neck==2:o.solid([C([(-46,70),(-60,86),(-62,112),(-30,132),(6,136),(42,126),(54,106),(48,80),(34,72),(10,84),(-24,80)]),C([(24,120),(48,116),(58,170),(64,232),(36,240),(28,180)])],.99);o.open([st([(-54,88),(-30,104),(8,108),(46,94)],1.6),st([(-56,104),(-28,120),(8,124),(48,110)],1.5),st([(36,132),(42,180),(46,226)],1.4)],.48);o.solid([limb([(38+q*6,236),(39+q*6,248),(38+q*6,256)],[2.2,2.,1.4]) for q in range(5)])
    if neck==3:o.solid([C([(-40,72),(-50,90),(-50,114),(-26,126),(6,128),(38,122),(46,106),(44,80),(36,76),(24,88),(-14,90)])],.985);o.open([st([(-45,92),(-44,110),(-22,119),(8,121),(38,114)],1.4)],.5)
    if coat_==0:o.solid([C([(-14,112),(-44,134),(-58,180),(-34,178),(-38,194),(2,256),(18,330),(-20,330),(-60,250),(-72,170),(-48,128)]),C([(50,110),(72,130),(86,172),(68,172),(74,188),(56,246),(44,330),(76,330),(92,240),(94,160),(76,124)])],.98);o.open([st([(-42,134),(-57,179),(-35,178),(-38,194),(2,256),(16,320)],1.5),st([(71,130),(85,171),(69,172),(74,188),(56,246),(46,320)],1.4)],.48)
    if coat_==1:o.solid([C([(-24,104),(-52,122),(-62,168),(-44,222),(-6,280),(16,340),(24,340),(16,250),(2,180),(-4,130)]),C([(52,104),(76,122),(84,170),(66,230),(44,290),(38,340),(30,340),(38,240),(50,180),(56,130)])],.98);o.open([st([(-50,124),(-61,168),(-43,222),(-6,280),(14,334)],1.5),st([(75,124),(83,170),(66,230),(45,290)],1.4)],.48)
    if coat_==2:o.open([st([(30,130),(34,200),(32,330)],1.5)],.45);o.open([ell(14,150+q*36,4.6,4.6) for q in range(6)]+[ell(52,150+q*36,4.6,4.6) for q in range(6)],.48)
    folds(o,[[(-72,190),(-64,260),(-68,360)],[(86,200),(82,270),(88,360)]],.985,2.2);return o
def curls(o,h,L,v=.42,w=1.3):o.open(h([st(p,w) for p in L]),v)
def schlum(s,x,y,u,f=1,nod=0.,br=0.,big=True):
    """William Schlumberger: curly hair, a strong nose, shoulders that stoop"""
    o=On(s,x,y,u,f);h=lambda Q:nodded(Q,nod);P=person('schlum',0,nod,br);b=P[0];k=np.clip((b[:,1]-96)/50,0,1)*np.clip((330-b[:,1])/180,0,1)*(b[:,0]<20);b[:,0]-=20*k;b[:,1]-=10*k;o.solid(P);cloth(o,[(-52,112),(0,122),(42,112)],.10)
    curls(o,h,[[(-58,-20),(-48,-30),(-40,-20),(-48,-12)],[(-62,12),(-50,2),(-42,14),(-52,20)],[(-58,40),(-48,30),(-38,40),(-46,48)],[(-34,-44),(-22,-54),(-14,-44),(-24,-36)],[(-6,-52),(6,-60),(14,-50),(6,-42)],[(18,-52),(28,-54),(32,-46),(24,-42)],[(-40,-2),(-30,-10),(-24,2)],[(-28,-24),(-18,-30),(-12,-20)],[(-4,-32),(6,-36),(12,-28)]],.44,1.7)
    o.solid(h([ell(a,b_,7,6.4) for a,b_ in((-66,-8),(-69,18),(-65,40),(-54,54),(-52,-38),(-36,-54),(-14,-64),(8,-66),(28,-60),(40,-50))]));o.solid(h([C([(-20,-14),(-10,-10),(-5,10),(-8,28),(-18,30),(-24,8)])]));o.open(h(EAR),.46);o.open(h([st([(26,-20),(36,-24),(42,-19)],1.2)]),.30)
    o.solid([C([(-38,82),(0,92),(40,85),(48,97),(44,113),(2,121),(-42,109)]),C([(30,108),(12,94),(-10,98),(-10,122),(12,126)]),C([(30,108),(50,96),(68,102),(68,124),(50,128)]),C([(26,112),(18,140),(12,170),(30,168),(37,138)]),C([(32,112),(44,138),(54,164),(66,156),(50,126)]),ell(30,109,9,9)]);o.open([st([(-36,93),(2,102),(42,95)],1.4),st([(22,106),(8,104),(-4,110)],1.3),st([(40,106),(52,106),(62,112)],1.3),st([(24,124),(21,146),(20,160)],1.1)],.5)
    o.solid([C([(-18,112),(-52,130),(-68,176),(-42,176),(-46,194),(-2,258),(14,340),(-30,340),(-70,250),(-84,170),(-60,126)]),C([(52,110),(74,130),(88,172),(70,172),(76,188),(58,246),(44,340),(80,340),(94,240),(96,160),(78,124)])],.98);o.open([st([(-50,131),(-67,175),(-43,176),(-46,194),(-2,258),(12,330)],1.6),st([(73,130),(87,171),(71,172),(76,188),(58,246),(46,330)],1.5)],.50);o.open([ell(14,276,5,5),ell(18,322,5,5)],.55)
    folds(o,[[(-86,196),(-76,270),(-80,360)],[(-100,230),(-94,300),(-98,370)],[(88,210),(84,280),(90,360)]],.985,2.4);return o
def lady(s,x,y,u,f=1,nod=0.,br=0.):
    """a deep bonnet with a feather and ribbons under her chin"""
    o=On(s,x,y,u,f);h=lambda Q:nodded(Q,nod);o.solid(person('emily',0,nod,br));cloth(o,[(-36,108),(-6,120),(24,112)],.14)
    B=C([(-20,60),(-44,58),(-66,40),(-78,8),(-74,-30),(-52,-60),(-20,-74),(14,-78),(44,-86),(70,-84),(80,-66),(66,-44),(48,-34),(34,-20),(20,10),(6,40)]);o.solid(h([B]),.985);o.open(h([st([(44,-80),(28,-52),(10,-16),(-4,36)],1.7),st([(66,-78),(46,-54),(26,-24)],1.3)]),.46);o.solid(h([limb([(16,-70),(-10,-20),(-26,48)],[5,6,5])]));o.open(h([st([(12,-68),(-13,-20),(-29,44)],1.2)]),.4)
    F_=cr([(-34,-62),(-60,-92),(-98,-98),(-126,-70)],False,12);t=np.linspace(0,1,len(F_));o.thin(h([ribbon(F_,17*np.sin(np.pi*t**.8)**.7+1)]),.80);o.solid(h([ribbon(F_,1.6*(1.2-t))]));o.solid(h([C([(2,56),(14,68),(30,72),(26,84),(8,82)]),C([(6,76),(-4,100),(-16,130),(2,136),(14,104)]),C([(14,78),(26,104),(38,128),(48,116),(30,88)])]));o.open(h([st([(4,82),(-4,104),(-8,126)],1.1)]),.45)
    o.solid([C([(-44,120),(-84,146),(-104,196),(-70,214),(-20,206),(20,200),(56,210),(72,190),(56,150),(26,118),(-8,128)])],.965);o.open([st([(-80,156),(-96,194),(-68,206),(-20,198),(22,192),(54,202)],1.5)],.46);folds(o,[[(-60,216),(-66,300),(-76,400)],[(-20,212),(-24,300),(-30,400)],[(24,210),(32,300),(40,400)]],.98,2.);return o
def insider(g,who,x,y,u,hand=0.,nod=0.,cough=0.,scarf=False,up=None):
    """the man in the box: back against the wall, knees up, a board with pegs on his knees. hand: how far his lever hand has moved. up: where the rods leave through the roof"""
    o=On(g,x,y,u,1);j=np.array([24*cough,16*cough]);o.solid([C([(-122,509),(-138,440),(-132,372),(-106,320),(-66,298),(-18,300),(10,326),(18,380),(6,440),(-4,509)])],.94);o.open([C([(-20,330),(-2,340),(2,390),(-8,440),(-24,400)])],.16);o.solid([limb([(-120,360),(-112,430),(-118,500)],[.3,3,.3]),limb([(-90,330),(-84,420),(-96,500)],[.3,3,.3])])
    q=.80;P=head_(who,.20+nod+.46*cough)[0]*q+[-18,232]+j;o.solid([P]);z=lambda L:[rot(np.asarray(p,float),.20+nod+.46*cough,CR)*q+[-18,232]+j for p in L];o.open(z(EAR),.45);o.open(z([st([(-44,-30),(-52,0),(-48,34)],1.4),st([(-26,-46),(-38,-20),(-40,10)],1.3)]),.40);o.solid([C([(-52,300),(-26,292),(8,300),(22,314),(14,330),(-24,328),(-56,320)])]);o.open([st([(-48,308),(-22,304),(12,312)],1.6)],.45)
    if scarf:o.solid([C([(-64,286),(-30,276),(10,286),(30,302),(22,326),(-20,334),(-66,320)]),C([(2,318),(26,316),(36,366),(34,414),(10,414),(6,366)])]);o.open([st([(-58,300),(-26,292),(20,304)],1.8),st([(-60,314),(-24,310),(18,320)],1.7),st([(16,334),(22,370),(20,406)],1.4)],.5);o.solid([limb([(12+k*6,412),(13+k*6,422),(12+k*6,430)],[2.2,2.,1.3]) for k in range(4)])
    o.solid([limb([(-74,486),(-20,452),(40,420),(92,398)],[34,37,34,27]),limb([(92,398),(104,446),(92,494)],[27,23,17]),C([(74,484),(104,482),(140,494),(150,503),(148,510),(72,510)]),ell(90,400,27,26)]);o.open([st([(-30,476),(30,446),(76,420)],1.6),st([(110,410),(118,446),(106,486)],1.5)],.36);o.open([st([(78,503),(110,503),(146,505)],1.4)],.5)
    k=lambda a,b:(a+b*0,b);T=lambda a,b:rot(np.array([[a,b]],float),-.12,np.array([92.,372.]))[0]
    o.solid([np.array([T(36,366),T(152,366),T(152,376),T(36,376)])]);o.solid([limb([tuple(T(a,367)),tuple(T(a,352-(5 if i%3==0 else 0))),tuple(T(a,349-(7 if i%3==0 else 0)))],[2.6,2.6,4.2]) for i,a in enumerate((46,60,73,99,112,126,141))])                      # pegs
    hx,hy=84+26*hand,338-20*abs(hand);sh=np.array([-46,338.]);el=np.array([14+8*hand,392-10*hand]);o.solid(round_([tuple(sh),tuple((sh+el)/2+[-4,8]),tuple(el)],[27,25,20])+round_([tuple(el),tuple((el+[hx,hy])/2),(hx-10,hy+4)],[20,16,11.5]));o.solid([ell(hx,hy+1,13,11),limb([(hx+4,hy+4),(hx+13,hy+10),(hx+12,hy+20)],[5,4.4,3]),limb([(hx+8,hy-3),(hx+17,hy+4),(hx+16,hy+14)],[4.6,4,2.8])]);o.open([st([tuple(sh+[-16,8]),tuple((sh+el)/2+[-18,20]),tuple(el+[-14,12])],1.5),st([(el[0]+4,el[1]+12),((el[0]+hx)/2,(el[1]+hy)/2+12),(hx-14,hy+12)],1.3)],.42)
    if up is not None:                                                            # the rods that carry his hand up to the painted arm
        r=np.array([(up[0]-x)/u,510-(up[1]-y)/u]);J=np.array([(hx*.55+r[0]*.45)+5,(hy+r[1])/2+4.]);A=np.array([hx+2,hy-6.]);o.solid([*[np.array([p_+n_,q_+n_,q_-n_,p_-n_]) for p_,q_ in((A,J),(J,r)) for n_ in[np.array([-(q_-p_)[1],(q_-p_)[0]])/np.linalg.norm(q_-p_)*3.4]],ell(*J,7,7),ell(*A,6,6),ell(*J,8.5,8.5)]);o.open([ell(*J,2.6,2.6)],.8)
    return o
def stub(g,x,y,k,t=0.,wind=0.,lit=1.):
    """a stub of candle in a tin dish. Returns the flame, which is light"""
    w=lambda P:np.array([(x+a*k,y+b*k) for a,b in P],float);r=lambda P:cr([tuple(p) for p in w(P)],n=6);g.solid([w([(-.075,.05),(.075,.05),(.072,.30),(.03,.325),(-.04,.315),(-.075,.29)]),r([(-.20,.0),(.20,.0),(.235,.07),(.19,.055),(-.19,.055),(-.235,.07)]),limb([tuple(w([(.21,.05)])[0]),tuple(w([(.29,.09)])[0]),tuple(w([(.25,.0)])[0])],[.014*k,.014*k,.014*k]),limb([tuple(w([(0,.30)])[0]),tuple(w([(.004,.35)])[0]),tuple(w([(.01*wind,.375)])[0])],[.008*k]*3)])
    f=.10*math.sin(t*9.)*.3+wind;h=.26*lit*(1+.06*math.sin(t*17.));return [r([(-.050,.40),(-.02+f*.12,.36),(.045,.40),(.052+f*.20,.36+h*.45),(f*.42,.38+h),(-.045+f*.18,.36+h*.5)])] if lit>.05 else []
def gearS(s,x,y,r,a,n=16,v=.97,arms=5):
    t=np.arange(n*8);q=t%8;R=np.where((q>=1)&(q<=3),r,np.where((q==0)|(q==4),r*.955,r*.87));A=t*2*math.pi/(n*8)+a;s.solid([np.stack([x+R*np.cos(A),y+R*np.sin(A)],1)],v)
    for k in range(arms):
        b=a+(k+.5)*2*math.pi/arms;w=math.pi/arms-.17;g=np.linspace(-w,w,12);s.hole([np.concatenate([np.stack([x+r*.70*np.cos(b+g),y+r*.70*np.sin(b+g)],1),np.stack([x+r*.27*np.cos(b+g[::-1]*.55),y+r*.27*np.sin(b+g[::-1]*.55)],1)])])
    s.hole([ell(x,y,r*.075,r*.075)]);c=np.linspace(0,2*np.pi,80);s.open([ribbon(np.stack([x+r*.775*np.cos(c),y+r*.775*np.sin(c)],1),np.full(80,r*.010))],.42);s.open([ell(x+r*.17*math.cos(a+k*2.094),y+r*.17*math.sin(a+k*2.094),r*.022,r*.022) for k in range(3)],.8)
def clap(s,x,y,k,o,v=.985):
    """two hands, seen from the front row. o: how far apart"""
    for f in(-1,1):
        T=lambda P:[rot(np.stack([p[:,0],p[:,1]],1),-.34*o-.10,np.array([0.,-.55]))*[f*k,k]+[x+f*(.030+.20*o)*k,y] for p in P];s.solid(T([C([(.02,-.10),(.10,-.16),(.22,-.10),(.26,.08),(.24,.26),(.06,.28),(.0,.12)]),*[q for a,w in(([(.06,.24),(.06,.42),(.05,.56)],[.040,.038,.032]),([(.125,.26),(.13,.48),(.125,.64)],[.040,.038,.032]),([(.19,.25),(.20,.44),(.205,.58)],[.038,.036,.031]),([(.245,.20),(.27,.34),(.285,.45)],[.033,.031,.027]),([(.05,-.02),(-.02,.12),(-.045,.26)],[.050,.044,.034])) for q in round_(a,w)],np.array([(.02,-.12),(.23,-.12),(.27,-.60),(.0,-.60)]),np.array([(-.02,-.26),(.27,-.26),(.33,-.95),(-.06,-.95)])]),v);s.open(T([np.array([(-.02,-.27),(.27,-.27),(.272,-.30),(-.02,-.30)])]+[st([(.09,.0),(.15,-.03),(.20,.02)],.008)]),.5)
def hatS(s,x,y,k,a,kind=0):
    P=[np.array([(-.24,.02),(-.20,.40),(.20,.40),(.24,.02)]),limb([(-.42,.05),(-.2,.0),(.2,.0),(.42,.05)],[.02,.035,.035,.02])] if kind==0 else [C([(-.24,0),(-.22,.20),(-.04,.28),(.18,.22),(.24,0)]),C([(.16,-.03),(.34,-.02),(.44,.03),(.30,.07),(.16,.06)])]
    s.solid([rot(p*k,a,np.array([0,.18*k]))+[x,y] for p in P]);s.open([rot(np.array([(-.225,.07),(.225,.07),(.215,.13),(-.215,.13)])*k,a,np.array([0,.18*k]))+[x,y]],.42)
def roseS(s,x,y,k,a):
    r=lambda P:[rot(p*k,a,np.zeros(2))+[x,y] for p in P];s.solid(r([limb([(-.42,0),(0,.02),(.30,0)],[.018,.018,.018])]));s.thin(r([leaf(-.12,.0,.24,.055,2.3),leaf(-.02,.0,.22,.05,-2.2)]),.8);s.thin(r([ell(.40+.055*math.cos(q),.055*math.sin(q),.085,.070,q) for q in np.arange(5)*1.257]),.80);s.solid(r([ell(.39,0,.075,.070)]));s.open(r([ribbon(np.stack([.39+.045*t*np.cos(t*7),.045*t*np.sin(t*7)],1),np.full(24,.006)) for t in(np.linspace(.2,1,24),)]),.55)
def rooftop(s,x0,x1,y,peak):
    """the house next door: gable, shingles, chimney"""
    m=(x0+x1)/2;s.solid([np.array([(x0+.10,.0),(x0+.10,y),(x1-.10,y),(x1-.10,.0)]),np.array([(x0-.06,y-.03),(m,peak),(x1+.06,y-.03),(x1+.02,y-.11),(x0-.02,y-.11)]),np.array([(x1-.52,y+.2),(x1-.52,peak+.12),(x1-.22,peak+.12),(x1-.22,y+.1)]),np.array([(x1-.56,peak+.09),(x1-.56,peak+.19),(x1-.18,peak+.19),(x1-.18,peak+.09)])])
    for i in range(1,5):
        q=i/5;a,b=x0+(m-x0)*q,x1+(m-x1)*q;yy=y+(peak-y)*q;s.open([ribbon(np.stack([np.linspace(a,b,30),yy-.02+.012*np.abs(np.sin(np.linspace(0,1,30)*np.pi*9*(1-q*.8)))],1),np.full(30,.007))],.34)
    s.open([np.array([(x1-.52,peak-.02-.10*i),(x1-.22,peak-.02-.10*i),(x1-.22,peak-.034-.10*i),(x1-.52,peak-.034-.10*i)]) for i in range(3)],.34)
def lad(s,who,x,y,u,f=1,nod=0.,br=0.,point=None):
    o=gent(s,who,x,y,u,f,nod,br,1,False,2,True)
    if point is not None:reach(o,(40,176),(84,206-30*point),(150,176-52*point),(22,18,12.5))
    return o
def boardlid(s,x,y,a,w=.36,l=1.04):
    """half of the top, swung up: the chessboard is on it"""
    e=np.array([math.cos(a),math.sin(a)]);n=np.array([.94,.34])*w;P=lambda u,v:np.array([x,y])+e*l*u+n*v;s.solid([np.array([P(-.02,-.10),P(1.03,-.10),P(1.03,1.10),P(-.02,1.10)])]);s.open([np.array([P(i/6,j/4),P((i+1)/6,j/4),P((i+1)/6,(j+1)/4),P(i/6,(j+1)/4)]) for i in range(6) for j in range(4) if (i+j)%2],.34);s.solid([ell(*P(0,.0),.055,.055),ell(*P(0,1.),.055,.055)])
def grip(s,x,y,g,j=0.,up=0.):
    """a hand round the edge of a page: the back of it and the sleeve outside, four fingers on the paper. g: +1 when the page is to the right. up: how far above the hand its shoulder is"""
    T=lambda P:[np.stack([x+g*p[:,0],y+p[:,1]+j],1) for p in P];s.solid(T([C([(.05,.30),(-.10,.34),(-.21,.22),(-.25,.02),(-.20,-.16),(-.06,-.24),(.05,-.20)]),*round_([(-.18,-.02),(-.44,-.36),(-1.00,-.80)] if not up else [(-.18,-.02),(-.39,.20),(-.37,up*.58),(-.04,up)],[.115,.150,.200] if not up else [.115,.150,.180,.215])]));s.open(T([limb([(-.36,-.16),(-.25,-.23),(-.12,-.27)],[.012,.016,.012])] if not up else [limb([(-.15,.155),(-.255,.075),(-.335,-.035)],[.010,.014,.010]),limb([(-.41,up*.42),(-.43,up*.58),(-.40,up*.72)],[.004,.010,.004])]),.5)
    s.open(T([ell(.075,.24-.125*i,.128,.060,-.10) for i in range(4)]),.36);s.solid(T([ell(.060,.24-.125*i,.125,.050,-.10) for i in range(4)]));s.open(T([ell(.150,.236-.125*i,.022,.017) for i in range(4)]),.22)
def below(o,skirt):
    """the rest of somebody who stands on the floor behind the table"""
    if skirt:o.solid([C([(-112,430),(-10,440),(92,430),(112,560),(120,760),(-134,760),(-124,560)])],.86);folds(o,[[(-70,440),(-84,560),(-92,740)],[(-24,440),(-28,560),(-30,740)],[(30,440),(40,560),(44,740)]],.96,2.6)
    else:o.solid([C([(-104,430),(0,440),(100,430),(104,540),(84,600),(-92,612),(-112,540)]),np.array([(-88,560),(-8,560),(-14,780),(-74,780)],float),np.array([(6,560),(82,560),(72,780),(14,780)],float)],.90);folds(o,[[(-60,440),(-66,520),(-64,596)],[(44,440),(50,520),(48,590)]],.96,2.4)
def applaud(o,k,up=0.):
    """clapping toward the stage: both arms come forward from the shoulder, two hands open and shut like a book. k: how far apart"""
    def hand(w,a,v):
        d=np.array([math.sin(a),-math.cos(a)]);n=np.array([d[1],-d[0]]);s=1 if a>.62 else -1;c=lambda q,m:tuple(w+d*q+n*m*s)
        o.solid(round_([c(-4,0),c(16,-1.5),c(32,0),c(50,5),c(62,11)],[10,13.5,11.5,7.5,4.])+round_([c(10,6),c(24,16),c(37,18)],[6.5,5.5,3.6]),v)
    m=.62;d=np.array([math.sin(m),-math.cos(m)]);n=np.array([-d[1],d[0]])
    for j,(sh,el,wr,v) in enumerate((((44,170),(112,206),(140,132),.93),((34,176),(98,222),(128,146),.985))):
        sh,el,wr=(np.array(p,float)+[0,-up*q] for p,q in((sh,0),(el,.5),(wr,1.)));s=(-1 if j==0 else 1);w=wr-n*s*(3+9*k)*-1*-1;o.solid(round_([tuple(sh),tuple((sh+el)/2+[0,6]),tuple(el)],[30,28,23])+round_([tuple(el),tuple((el+w)/2),tuple(w)],[23,19,13]),v)
        fa=(w-el)/np.linalg.norm(w-el);q=np.array([-fa[1],fa[0]]);b=lambda x,r:np.array([w+fa*x+q*r,w+fa*(x+9)+q*r,w+fa*(x+9)-q*r,w+fa*x-q*r]);o.solid([b(-13,18.5)],v);o.open([b(-3,14.)],.36);hand(w+fa*4,m-s*(.03+.52*k),v)
    o.open([st([(24,190),(66,222),(96,240)],1.5),st([(112,214),(124,184),(132,160)],1.3)],.34)

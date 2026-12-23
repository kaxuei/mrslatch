"""Shadows for episode 6. A shadow here has depth: light comes through wings and thin cloth, veins and hems stay dark.
The shadow of an object is drawn from the object's own numbers, so the two always match."""
from studio import *
import studio as _s,math
import props6 as p6
SS=2;L.extras.argtypes=[ctypes.POINTER(ctypes.c_float)];LREF=np.array([0,2.35]);LZ=9.6
def extras(foot=.40,rise=.115,warm=1.,far=.08,soft=(0,0,0,0),heart=.44,plaster=.60,floor=.55,corner=.36,stain=0.,wall=0.,over=0.):
    """soft: how blurred each layer is, in card order. heart: big shapes go deep, thin parts stay light. plaster: trowel marks seen inside the shadow.
    floor: red light coming back up from the table. corner: the dark line where wall meets table. stain: color of light that came through a painted wing. wall=1: shadow people and words fall on the wall and the table, never on the real objects. over=1: the last shadow is the viewer, and falls on the real objects too"""
    L.extras((ctypes.c_float*16)(foot,rise,warm,far,*soft,heart,plaster,floor,corner,stain,wall,over,0))
def off():L.extras((ctypes.c_float*16)(1,*[0]*15))
def box(polys,pad=3):
    """the patch of the wall these shapes touch, in fine pixels"""
    P=np.concatenate(polys);a=(P[:,0].min()-X0)*PX*SS;b=(P[:,0].max()-X0)*PX*SS;c=(TOP-P[:,1].max())*PX*SS;d=(TOP-P[:,1].min())*PX*SS
    x0,x1=max(0,int(a)-pad),min(W*SS,int(b)+pad+1);y0,y1=max(0,int(c)-pad),min(H*SS,int(d)+pad+1);return x0,y0,max(1,x1-x0),max(1,y1-y0)
def ink(b,polys,M=None):
    x0,y0,w,h=b;M=np.zeros((h,w),np.uint8) if M is None else M
    for p in polys:cv2.fillPoly(M,[np.round(np.stack([(p[:,0]-X0)*PX*SS-x0,(TOP-p[:,1])*PX*SS-y0],1)*16).astype(np.int32)],255,cv2.LINE_AA,4)
    return M
class Sh:
    """one layer of shadow: how much lamplight is stopped, 0..1. z is how near the lamp the layer hangs; nearer layers blur more and slide farther when the lamp swings"""
    def __init__(s,z=Z):s.z=z;s.a=np.zeros((H*SS,W*SS),np.float32);s.amb=None
    def to(s,p):return p if s.z==Z else p+(LREF-p)*((s.z-Z)/(LZ-Z))
    def _r(s,b):return s.a[b[1]:b[1]+b[3],b[0]:b[0]+b[2]]
    def solid(s,polys,v=1.):
        polys=[s.to(p) for p in polys if len(p)>2];b=box(polys);r=s._r(b);np.maximum(r,ink(b,polys)*np.float32(v/255.),out=r);return s
    def thin(s,polys,v):
        """leaves, petals and cloth: two thin layers stop more than one"""
        polys=[s.to(p) for p in polys if len(p)>2];b=box(polys);r=s._r(b);r[:]=1-(1-r)*(1-ink(b,polys)*np.float32(v/255.));return s
    def open(s,polys,v):
        """let some lamplight back through, only where something already stops it"""
        polys=[s.to(p) for p in polys if len(p)>2];b=box(polys);s._r(b)[:]*=1-ink(b,polys)*np.float32(v/255.);return s
    def hole(s,polys):return s.open(polys,1.)
    def card(s):return (s.z,X0,X1,0,TOP,(cv2.resize(s.a,(W,H),interpolation=cv2.INTER_AREA)*255+.5).clip(0,255).astype(np.uint8))
# pot and plants: PL in rt.cpp holds the same table
PLANT=[(0,-.29,.12,-.17,.05,.36,.0105),(0,-.22,.20,-.04,.08,.26,.009),(0,-.12,.26,-.10,.06,.19,.009),(0,.06,.28,.05,.07,.17,.0085),(0,.17,.24,.09,.05,.24,.010),(0,.27,.14,.10,.02,.27,.0105),(0,.33,-.02,.06,-.02,.36,.010),(0,-.33,-.04,-.12,-.03,.46,.010),(0,-.16,-.26,-.10,-.04,.30,.009),(0,.16,-.27,.09,-.05,.32,.009),
 (1,-.25,.02,-.13,.10,.30,0),(1,.23,.06,.05,.08,.33,0),(1,-.31,.14,-.12,.10,.13,0),(2,-.20,.12,-.26,.10,.17,.050),(2,.20,.18,.20,.10,.11,.048),(2,-.02,.30,-.10,.17,.05,.040),(2,.30,.04,.14,.02,.17,.042)]
def qb(a,b,c,n=16):t=np.linspace(0,1,n)[:,None];return (1-t)**2*np.array(a,float)+2*t*(1-t)*np.array(b,float)+t*t*np.array(c,float)
def ribbon(c,w):
    """a curve with a width at every point"""
    d=np.gradient(c,axis=0);n=np.stack([-d[:,1],d[:,0]],1)/np.maximum(np.hypot(d[:,0],d[:,1]),1e-6)[:,None];w=np.asarray(w)[:,None];return np.concatenate([c+n*w,(c-n*w)[::-1]])
def petal(c,a,l,w,tilt,n=9):
    """one rounded daisy petal, seen a little from the side"""
    u=np.linspace(0,1,n);ww=w*np.sqrt(np.clip(1-((u-.56)/.46)**2,0,1))+w*.10*(1-u);r=l*(.18+.82*u);d=np.array([math.cos(a),math.sin(a)]);m=np.array([-d[1],d[0]]);q=np.concatenate([d*r[:,None]+m*ww[:,None],(d*r[:,None]-m*ww[:,None])[::-1]]);q[:,1]*=tilt;return q+c
def plants(s,cx,K,sway=0.,wide=1.,pick=None):
    """pick: which of the plants belong to this layer. Every leaf gives by its own amount, as the real ones do"""
    T=np.linspace(0,1,16)
    for i,(k,x,z,dx,dz,h,w) in enumerate(PLANT):
        if pick and not pick(z):continue
        sw=sway*(.62+.11*((i*5)%8));f=lambda x,y:(cx+(x*wide+sw*max(0,y-.60)*(.55+max(0,y-.60)))*K,y*K);b=f(x,.575);t=f(x+dx,.60+h);m=f(x+dx*.22,.60+h*.72);r=np.random.RandomState(i+2)
        if k==0:c=qb(b,m,t);s.solid([ribbon(c,w*K*(1.12-T)**.6*1.15)])
        elif k==1:
            s.solid([ribbon(qb(b,m,t),K*(.0095-.002*T))]);tl=math.cos(math.atan2(.42,1.));C=np.array(t)
            for ring,(n,l,v) in enumerate(((14,.096,.72),(9,.066,.35))):
                for q in range(n):s.thin([petal(C,(q+.5*ring)*2*math.pi/n+.1+.05*(r.rand()-.5),l*K*(.92+.16*r.rand()),.0112*K,tl)],v)
            s.solid([ell(C[0],C[1],.0250*K,.0228*K)])
            s.solid([ell(C[0]+.0238*K*math.cos(q*.9),C[1]+.0215*K*math.sin(q*.9),.0042*K,.0042*K) for q in range(7)])                                           # the crumbly edge of the middle
        else:
            tp=f(x+dx,.60+h);mid=((b[0]+tp[0])/2,(b[1]+tp[1])/2+.34*math.hypot(tp[0]-b[0],tp[1]-b[1])*.75);c=qb(b,mid,tp,24);u=np.linspace(0,1,24);ww=w*K*np.sin(np.pi*u**.72)**.8*.82
            d=np.gradient(c,axis=0);n=np.stack([-d[:,1],d[:,0]],1)/np.maximum(np.hypot(d[:,0],d[:,1]),1e-6)[:,None];s.thin([ribbon(c,ww)],.74);s.thin([np.concatenate([c,(c-n*ww[:,None])[::-1]])],.34)      # one half of the leaf leans away from the lamp
            s.solid([ribbon(c,.0052*K*(1.1-u))]+[ribbon(qb(c[g],(c[g]+c[min(23,g+4)])/2+sd*n[g]*ww[g]*.55,c[min(23,g+5)]+sd*n[min(23,g+5)]*ww[min(23,g+5)]*.90,7),np.linspace(.0030,.0014,7)*K) for g in range(3,18,3) for sd in(1,-1)])
def pot(s,cx,K,foot,fw,wall=.43,wide=1.):
    """rim, belly and drainage wedge down to where the real pot stands. A pot is round, so its lip turns a corner instead of ending like a box"""
    r=np.random.RandomState(5);n=46;rr=.455*K*wide;top=[];e=.020*K
    for i in range(n+1):x=-1+2*i/n;top.append((cx+x*rr*.955,(.640+.012*(r.rand()-.5)+.034*max(0,1-x*x)**.5*(.4+r.rand()))*K))
    hw=lambda y:(.300+.130*y/.62)*K*wide;a=np.linspace(0,np.pi/2,7);y1,y0=.640*K,.500*K
    rim=np.array([(cx+rr-e+e*math.sin(t),y1-e+e*math.cos(t)) for t in a]+[(cx+rr*.990-e*.8+e*.8*math.cos(t),y0+e*.8-e*.8*math.sin(t)) for t in a]+[(cx-rr*.990+e*.8-e*.8*math.sin(t),y0+e*.8-e*.8*math.cos(t)) for t in a]+[(cx-rr+e-e*math.cos(t),y1-e+e*math.sin(t)) for t in a])
    y=np.linspace(.520*K,wall-.01,14);bl=lambda q:hw(q/K)*(1+.012*np.sin((q/K-.12)/.40*np.pi));B=np.concatenate([np.stack([cx-bl(y),y],1),np.stack([cx+bl(y),y],1)[::-1]])
    s.solid([np.array(top+[(cx+rr*.95,.58*K),(cx-rr*.95,.58*K)]),rim,B]);h=hw(wall/K)
    for q,hh,l in((-.83,.030,-.012),(-.60,.022,.010),(-.38,.028,.006),(.44,.024,-.008),(.70,.034,.014),(.90,.020,.010)):s.solid([limb([(cx+q*rr,.640*K),(cx+q*rr+l*K*.5,(.640+hh*.6)*K),(cx+q*rr+l*K,(.640+hh)*K)],[.006*K,.0045*K,.0012*K])])                  # moss and crumbs on the lip
    s.solid([np.array([[cx-h,wall],[cx+h,wall],[foot+fw,0],[foot-fw,0]])]);return s
def cells(s,w,vv,x,y,u,k,seed=3):
    """a wing the lamp shines through: each pane between the veins lets a little more or less light by, stained by the paint on it"""
    f=lambda p:s.to(np.stack([x+p[:,0]*u*k,y-p[:,1]*u],1))
    if s.amb is None:s.amb=np.zeros((H*SS,W*SS),np.float32)
    for wi,(poly,root) in enumerate(zip(w,((-26,-522),(-32,-492)))):
        b=box([f(poly)],12);x0,y0,bw,bh=b;M=ink(b,[f(poly)]);V=np.zeros_like(M)
        for c,a,e in vv:ink(b,[ribbon(f(c),np.maximum(np.linspace(a,e,len(c))*.78*u,.0052))],V)
        rim=np.zeros_like(M);cs,_=cv2.findContours((M>127).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);cv2.drawContours(rim,cs,-1,255,max(2,int(5.6*u*PX*SS)),cv2.LINE_AA)
        pane=((M>127)&(np.maximum(V,rim)<110)).astype(np.uint8);n,lab=cv2.connectedComponents(pane,connectivity=4);r=np.random.RandomState(seed+wi);t=(r.rand(max(n,2))*.17).astype(np.float32);t[0]=0
        yy,xx=np.mgrid[y0:y0+bh,x0:x0+bw].astype(np.float32);R0=f(np.array([root],float))[0];d=np.hypot(((X0+xx/(PX*SS))-R0[0])/max(abs(k),.12),(TOP-yy/(PX*SS))-R0[1])/(430*u);m=M/np.float32(255)
        edge=cv2.GaussianBlur(rim/np.float32(255),(0,0),9)                       # paint pools along the edge of the wing
        body=np.clip(.84-.50*d**.75,.36,.92)+t[lab]-.05+.22*edge;a=np.clip(np.maximum(body*m,np.maximum(V*m,rim)/255.),0,1);q=s._r(b);q[:]=1-(1-q)*(1-a);g=s.amb[y0:y0+bh,x0:x0+bw];np.maximum(g,m*(1-a)*(.6+.4*np.clip(d,0,1)),out=g)
def fairy6(s,x,y,u,k=1.,wing=1.):
    """k: how wide she looks from the lamp. 1 facing it, 0 edge on, minus when it shines on her back"""
    w,b,_=p6.fairy(wing);vv,sp=p6.wingwork(wing);kk=k if abs(k)>.035 else (.035 if k>=0 else -.035);f=lambda P:[np.stack([x+p[:,0]*u*kk,y-p[:,1]*u],1) for p in P]
    if abs(k)>.16:
        cells(s,w,vv,x,y,u,kk);s.thin(f([ell(a,c,d,e,t) for a,c,d,e,t in sp]),.55).solid(f([ell(a,c,d*.55,e*.55,t) for a,c,d,e,t in sp]))
    else:s.solid(f(w))
    head,crown,skirt=b[0],b[1:11],b[11];hem=[ell(-88+q*13.4,-300+18*abs(np.sin(q*1.57))+7*np.cos(q),3.4,3.4) for q in range(15)]
    s.solid(f([head]+b[12:18]+b[23:]));s.solid(f(crown[5:]));s.thin(f(crown[:5]),.86);s.solid(f([ell(*p.mean(0),4.2,4.2) for p in crown[:5]]))
    body=cr([(-16,-556),(14,-556),(34,-540),(44,-520),(40,-490),(33,-462),(30,-440),(40,-410),(-40,-410),(-34,-444),(-36,-476),(-42,-510),(-36,-538)],n=8);s.solid(f([body]))
    s.thin(f([skirt]),.80);s.thin(f([np.array([(p[0]*.86-1,p[1]*.955-15) for p in skirt])]),.40).solid(f([limb([(-14+q*13,-440),(-22+q*22,-360),(-34+q*30,-290)],[2.6,2.4,1.2]) for q in range(-1,4)]))                             # folds of a thin skirt
    L_=[s.to(p) for p in f(b[18:23])];bx=box(L_);r=s._r(bx);np.maximum(r,ink(bx,L_)*np.float32(1/255.)*(1-ink(bx,[s.to(p) for p in f([skirt])])*np.float32(1/255.)),out=r)      # her legs come out from under the hem, not through it
    s.solid(f([limb(P,[2.1,1.7,.7]) for P in([(-56,-590),(-73,-576),(-70,-560)],[(-36,-566),(-46,-548),(-58,-552)],[(34,-676),(47,-670),(48,-656)])]))                      # loose hair
    s.solid(f([limb([(36,-660),(45,-664),(50,-670)],[1.5,1.3,.7]),limb([(-38,-446),(-60,-412),(-52,-386)],[4,4,2.4]),cr([(-34,-452),(-62,-474),(-66,-446),(-38,-442)],n=6)]))
    return s
def edgeon(s,x,y,u,side=0.,bead=1.):
    """what is really there: a sheet of paper seen from the side, and the pin that holds it"""
    h=890*u;t=np.linspace(0,1,24);c=np.stack([x+u*(10*np.sin(t*3.3)-14*t*t),y+t*h],1);s.solid([ribbon(c,.027*(1.08-t*.50)*(1+.16*np.sin(t*23)*np.sin(t*9)))]);pin(s,x+.135+side,y,u,bead);return s
def pin(s,x,y,u,bead=1.):
    h=2.34;s.solid([limb([(x,y-.05),(x,y+h)],[.0165,.0165]),ell(x,y+h+.075,.088,.088),limb([(x-.040,y+h-.022),(x+.040,y+h-.022)],[.018,.018])]);return s

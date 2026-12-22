"""Shadows for episode 6. A shadow here has depth: light comes through wings and thin cloth, veins and hems stay dark.
The shadow of an object is drawn from the object's own numbers, so the two always match."""
from studio import *
import studio as _s,math
import props6 as p6
SS=2;L.extras.argtypes=[ctypes.POINTER(ctypes.c_float)]
def extras(foot=.42,rise=.115,warm=1.,far=.08):L.extras((ctypes.c_float*8)(foot,rise,warm,far,0,0,0,0))
def off():L.extras((ctypes.c_float*8)(1,0,0,0,0,0,0,0))
def mask(polys,ss=SS):
    M=np.zeros((H*ss,W*ss),np.uint8);fill(M,[p for p in polys if len(p)>2],ss);return M
class Sh:
    """how much lamplight is stopped, 0..1, painted layer by layer"""
    def __init__(s):s.a=np.zeros((H*SS,W*SS),np.float32)
    def solid(s,polys,v=1.):s.a=np.maximum(s.a,mask(polys)*(v/255.));return s
    def veil(s,A):s.a=1-(1-s.a)*(1-A);return s                                 # two thin layers stop more than one
    def card(s,z=Z):return (z,X0,X1,0,TOP,(cv2.resize(s.a,(W,H),interpolation=cv2.INTER_AREA)*255+.5).clip(0,255).astype(np.uint8))
# pot and plants: PL in rt.cpp holds the same table
PLANT=[(0,-.29,.12,-.17,.05,.36,.0105),(0,-.22,.20,-.04,.08,.26,.009),(0,-.12,.26,-.10,.06,.19,.009),(0,.06,.28,.05,.07,.17,.0085),(0,.17,.24,.09,.05,.24,.010),(0,.27,.14,.10,.02,.27,.0105),(0,.33,-.02,.06,-.02,.36,.010),(0,-.33,-.04,-.12,-.03,.46,.010),(0,-.16,-.26,-.10,-.04,.30,.009),(0,.16,-.27,.09,-.05,.32,.009),
 (1,-.25,.02,-.13,.10,.30,0),(1,.23,.06,.05,.08,.33,0),(1,-.31,.14,-.12,.10,.13,0),(2,-.20,.12,-.26,.10,.17,.050),(2,.20,.18,.20,.10,.11,.048),(2,-.02,.30,-.10,.17,.05,.040),(2,.30,.04,.14,.02,.17,.042)]
def qb(a,b,c,n=16):t=np.linspace(0,1,n)[:,None];return (1-t)**2*np.array(a,float)+2*t*(1-t)*np.array(b,float)+t*t*np.array(c,float)
def ribbon(c,w):
    """a curve with a width at every point"""
    d=np.gradient(c,axis=0);n=np.stack([-d[:,1],d[:,0]],1)/np.maximum(np.hypot(d[:,0],d[:,1]),1e-6)[:,None];w=np.asarray(w)[:,None];return np.concatenate([c+n*w,(c-n*w)[::-1]])
def plants(s,cx,K,sway=0.,wide=1.):
    f=lambda x,y:(cx+(x*wide+sway*max(0,y-.60)*(.55+max(0,y-.60)))*K,y*K);T=np.linspace(0,1,16)
    for i,(k,x,z,dx,dz,h,w) in enumerate(PLANT):
        b=f(x,.575);t=f(x+dx,.60+h);m=f(x+dx*.22,.60+h*.72)
        if k==0:s.solid([ribbon(qb(b,m,t),w*K*(1.12-T)**.6*1.15)],1.)
        elif k==1:
            s.solid([ribbon(qb(b,m,t),K*(.0095-.002*T))]);r=np.random.RandomState(i+2);an=math.atan2(.42,1.);pet=[]
            for q in range(14):
                a=q*2*math.pi/14+.1;l=(.050+.010*(r.rand()-.5))*K;u=np.linspace(0,1,12);ww=.0132*K*np.sin(np.pi*np.clip(u*.92+.08,0,1))**.7;c=np.stack([u*l*1.62*np.cos(a),u*l*1.62*np.sin(a)*math.cos(an)],1)+np.array(t);pet.append(ribbon(c,ww))
            s.veil(mask(pet)/255.*.80).solid([ell(t[0],t[1],.0235*K,.0215*K)])
        else:
            tp=f(x+dx,.60+h);mid=((b[0]+tp[0])/2,(b[1]+tp[1])/2+.34*math.hypot(tp[0]-b[0],tp[1]-b[1])*.75);c=qb(b,mid,tp,22);u=np.linspace(0,1,22);s.veil(mask([ribbon(c,w*K*np.sin(np.pi*u**.72)**.8*.82)])/255.*.92).solid([ribbon(c,.0045*K*(1.1-u))])
def pot(s,cx,K,foot,fw,wall=.43,wide=1.):
    """rim, belly and drainage wedge down to where the real pot stands"""
    r=np.random.RandomState(5);n=46;rr=.455*K*wide;top=[]
    for i in range(n+1):x=-1+2*i/n;top.append((cx+x*rr*.975,(.640+.012*(r.rand()-.5)+.030*max(0,1-x*x)**.5*(.4+r.rand()))*K))
    hw=lambda y:(.300+.130*y/.62)*K*wide
    pol=lambda P:np.array([p for a,b in zip(P,P[1:]+P[:1]) for p in(tuple(np.array(a)*.975+np.array(b)*.025),tuple(np.array(a)*.025+np.array(b)*.975))])       # straight sides, slightly worn corners
    q=[np.array(top+[(cx+rr*.98,.58*K),(cx-rr*.98,.58*K)]),pol([(cx-rr,.638*K),(cx+rr,.638*K),(cx+rr*.985,.500*K),(cx-rr*.985,.500*K)]),
       np.array([[cx-hw(.505),.52*K],[cx+hw(.505),.52*K],[cx+hw(wall/K),wall-.01],[cx-hw(wall/K),wall-.01]])]
    a=hw(wall/K);s.solid(q);s.solid([np.array([[cx-a,wall],[cx+a,wall],[foot+fw,0],[foot-fw,0]])]);return s
def cells(w,vv,x,y,u,k,seed=3):
    """a wing the lamp shines through: each pane between the veins lets a little more or less light by"""
    f=lambda p:np.stack([x+p[:,0]*u*k,y-p[:,1]*u],1);A=np.zeros((H*SS,W*SS),np.float32)
    for wi,(poly,root) in enumerate(zip(w,((-26,-522),(-32,-492)))):
        M=mask([f(poly)]);V=np.zeros_like(M)
        for c,a,b in vv:
            n=len(c);cc=f(c);fill(V,[ribbon(cc,np.maximum(np.linspace(a,b,n)*.78*u,.0052))],SS)
        rim=np.zeros_like(M);cs,_=cv2.findContours((M>127).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);cv2.drawContours(rim,cs,-1,255,max(2,int(5.6*u*PX*SS)),cv2.LINE_AA)
        pane=((M>127)&(np.maximum(V,rim)<110)).astype(np.uint8);n,lab=cv2.connectedComponents(pane,connectivity=4);r=np.random.RandomState(seed+wi);t=r.rand(n)*.13;t[0]=0
        yy,xx=np.mgrid[0:H*SS,0:W*SS].astype(np.float32);R0=f(np.array([root],float))[0];d=np.hypot(((X0+xx/(PX*SS))-R0[0])/max(abs(k),.12),(TOP-yy/(PX*SS))-R0[1])/(430*u)
        body=np.clip(.86-.50*d**.75,.40,.92)+t[lab]-.05;a=np.maximum(body*(M/255.),np.maximum(V*(M/255.),rim)/255.);A=1-(1-A)*(1-a)
    return A
def fairy6(s,x,y,u,k=1.,wing=1.):
    """k: how wide she looks from the lamp. 1 facing it, 0 edge on, minus when it shines on her back"""
    w,b,_=p6.fairy(wing);vv,sp=p6.wingwork(wing);kk=k if abs(k)>.035 else (.035 if k>=0 else -.035);f=lambda P:[np.stack([x+p[:,0]*u*kk,y-p[:,1]*u],1) for p in P]
    if abs(k)>.16:
        s.veil(cells(w,vv,x,y,u,kk));s.veil(mask(f([ell(a,c,d,e,t) for a,c,d,e,t in sp]))/255.*.62).solid(f([ell(a,c,d*.55,e*.55,t) for a,c,d,e,t in sp]))
    else:s.solid(f(w))
    head,crown,skirt=b[0],b[1:11],b[11];hem=[ell(-88+q*13.4,-300+18*abs(np.sin(q*1.57))+7*np.cos(q),3.4,3.4) for q in range(15)]
    s.solid(f([head]+b[12:]));s.solid(f(crown),.94)
    body=cr([(-16,-556),(14,-556),(34,-540),(44,-520),(40,-490),(33,-462),(30,-440),(40,-410),(-40,-410),(-34,-444),(-36,-476),(-42,-510),(-36,-538)],n=8);s.solid(f([body]))
    s.veil(mask(f([skirt]))/255.*.86).solid(f([limb([(-14+q*13,-440),(-22+q*22,-360),(-34+q*30,-290)],[2.6,2.4,1.2]) for q in range(-1,4)]))                             # folds of a thin skirt
    s.solid(f([limb([(-36+q*7,-690+abs(q-4)*3),(-62+q*6,-640),(-66+q*4.5-6*np.sin(q*2.1),-566+9*np.sin(q*1.3))],[2.4,2.2,.8]) for q in range(6)]))                      # loose hair
    s.solid(f([limb([(36,-660),(45,-664),(50,-670)],[1.5,1.3,.7]),limb([(-38,-446),(-60,-412),(-52,-386)],[4,4,2.4]),cr([(-34,-452),(-62,-474),(-66,-446),(-38,-442)],n=6)]))
    return s
def edgeon(s,x,y,u,side=0.,bead=1.):
    """what is really there: a sheet of paper seen from the side, and the pin that holds it"""
    h=890*u;t=np.linspace(0,1,24);c=np.stack([x+u*(10*np.sin(t*3.3)-14*t*t),y+t*h],1);s.solid([ribbon(c,.027*(1.08-t*.50)*(1+.16*np.sin(t*23)*np.sin(t*9)))]);pin(s,x+.135+side,y,u,bead);return s
def pin(s,x,y,u,bead=1.):
    h=2.34;s.solid([limb([(x,y-.05),(x,y+h)],[.0165,.0165]),ell(x,y+h+.075,.088,.088),limb([(x-.040,y+h-.022),(x+.040,y+h-.022)],[.018,.018])]);return s

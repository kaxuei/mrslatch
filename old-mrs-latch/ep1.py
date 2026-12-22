"""Episode 1: These Three Men Never Existed. One function per scene; every time comes from cues.py."""
import sys,time
from sets import *
from film import arr,ss,out,push,shut,spr,dropkey,rects,Writer,grab,put,FPS,w,h
import cues as c
LP=(-1.2,2.35,9.6);S1=lambda *l:[(x,y,z,s) for x,y,z,s in l]
def pop(t,k):return [0,.35,.85,1.12,1.][min(4,max(0,int((t-k)*FPS+1.01)))] if t>=k-1/FPS else 0
def cv(t,*kv):return float(np.interp(t,[a for a,_ in kv],[v for _,v in kv]))
def br(t,T=2.6):return np.sin(2*np.pi*t/T)*.5+.5
def lay(P,K,L,D=None):return cards(P,K,[(l,o) for l,o in L if o>0],D=D)
def wrap(M,T,z=Z):return [(z,X0,X1,0,TOP,M)],[(z,X0,X1,0,TOP,T)]
def line(*l,y=2.10,dy=.33,s=.30,x=0.):return [(t,x,y-i*dy,s) for i,t in enumerate(l)]
class Scene:
    """swaps ray-traced plates as the lamp moves. p: 0 = lamp on the right, 1 = lamp on the left"""
    pre=None;cur=None;last=None;img=None
    def plate(s,p):
        want='A' if p<=0 else 'B' if p>=1 else f'{s.pre}M%02d'%int(np.clip(round(p*12),1,11))
        if want!=s.cur:
            if want in 'AB':put(s.A if want=='A' else s.B)
            else:load(f'buf/{want}.buf',0);arr(0,3)[:]=s.A['F']*(1-p)+s.B['F']*p;arr(5,3)[:]=s.A['AL']
            s.cur=want
        return 1.2*np.cos(np.pi*np.clip(p,0,1))
    def keys(s,withkey,bare,cs,pr,n,rows):
        load(f'buf/{withkey}.buf');mk=arr(4,4).reshape(h,w,4)[...,3].copy();full=shade(cs,pr,w,h);load(f'buf/{bare}.buf');mb=arr(4,4).reshape(h,w,4)[...,3].copy();b=shade(cs,pr,w,h);B=grab()
        km=np.clip(mk-mb,0,1);km[:rows[0]+12]=0;km[rows[1]-12:]=0;R=[list(r) for r in rects(km,n)]
        for p,q in zip(R,R[1:]):
            if p[2]>q[0]:p[2]=q[0]=int((p[2]-58+q[0]+46)/2)
        R=[tuple(r) for r in R];s.R=R;s.S=[spr(full,b,r,km) for r in R];assert len(R)==n,(withkey,len(R));return B
    def draw(s,sig,cs,pr):
        if sig!=s.last:s.img=shade(cs(),pr,w,h);s.last=sig
        return s.img.copy()
    def drop(s,f,t,lands):
        for sp,r,k in zip(s.S,s.R,lands):
            if t>=k+.07-4/FPS:dropkey(f,sp,r,t,k+.07)
def swp(t,a):return 0. if t<a[0] else 1. if t>=a[1] else (t-a[0])/(a[1]-a[0])
# ---------------------------------------------------------------- 1. three hats
Qa=[('These three men',.02,2.27,.43),('never existed.',.02,1.83,.43)];Qb=[('They were',.02,2.27,.43),('three sisters,',.02,1.83,.43)];Qc=[('hiding behind',.02,2.17,.385),('men\u2019s names.',.02,1.77,.385)]
Nm=[[('Currer was',.02,2.27,.43),('Charlotte.',.02,1.83,.43)],[('Ellis was',.02,2.27,.43),('Emily.',.02,1.83,.43)],[('Acton was',.02,2.27,.43),('Anne.',.02,1.83,.43)]]
class Three(Scene):
    pre=''
    def __init__(s):s.B=s.keys('C','B',sisters((0,0,0),(1,1,1)),prm(-1.2),3,(1300,1900));load('buf/A.buf');s.A=grab()
    def frame(s,t,t2,seed):
        V=c.V;p=swp(t,c.SW1);lx=s.plate(p);m=tuple(1-ss(.18+.08*k,.66+.08*k,p) for k in range(3));b=br(t2)
        k1,k2,k3=c.KEY[:3]
        nod=(cv(t2,(0,0),(1.0,0),(1.15,-.05),(2.6,-.05),(4.3,0),(4.5,.07),(7.0,.07),(7.2,-.06),(9.6,-.06),(9.8,.08),(11.6,.08),(11.9,-.03),(17,-.03)),
             cv(t2,(0,.02),(1.7,.02),(1.85,-.03),(4.7,-.03),(4.9,.09),(7.4,.09),(7.6,0),(12.0,0),(12.2,.10),(14.0,.10),(14.3,.02),(17,.02)),
             cv(t2,(0,0),(1.3,0),(1.45,.05),(5.2,0),(5.4,.10),(7.8,.10),(8.0,-.05),(14.3,-.05),(14.5,.10),(17,.10)))
        key=tuple(pop(t,k) for k in(k1,k2,k3));L=[(Qa,1. if t<c.SW1[0]-.04 else shut(t,-9,c.SW1[0]+.13)),(Qb,shut(t,V[1]-.02,V[2]-.05)),(Qc,shut(t,V[2]-.02,V[3]-.14))]
        L+=[(Nm[i],shut(t,V[3+i]-.02,(V[4+i]-.12) if i<2 else 99)) for i in range(3)]
        ln=[(l,o) for l,o in L if o>0];ln=ln[0] if ln else (None,0)
        f=s.draw((s.cur,round(lx,4),m,key,ln[0] and ln[0][0][0],ln[1],seed),lambda:sisters(m,key,nod,(b,1-b,b),*ln),prm(lx,seed=seed))
        s.drop(f,t,c.KEY[:3]);return push(f,1+.030*t/c.CUT[1])
# ---------------------------------------------------------------- 2. the postman
class Letter(Scene):
    pre='L'
    def __init__(s):s.B=s.keys('LK','L1',wrap(*cards(*letter('charlotte',kf=1,dx=-.08))),prm(-1.2),1,(1360,1600));load('buf/L0.buf');s.A=grab()
    def frame(s,t,t2,seed):
        V=c.V;p=swp(t,c.SW2);lx=s.plate(p);e=ss(0,1,p);dx=.12-.20*e;b=br(t2,2.9);T0=c.CUT[1]
        turn=abs(np.cos(np.pi*e));who='postman' if e<.5 else 'charlotte'
        if who=='postman':a=cv(t2,(T0,.75),(17.6,.75),(18.0,-.06),(18.2,0),(24.4,0),(24.9,.55),(30,.55));nl=cv(t2,(17,.0),(19.4,0),(19.6,.08),(21.6,.08),(21.8,-.03),(24.2,-.03),(24.6,.12),(30,.12))
        else:a=cv(t2,(26,.95),(c.BOOK,.95),(c.BOOK+.42,-.07),(c.BOOK+.62,0),(40,0));nl=cv(t2,(26,.05),(28,.05),(28.4,-.05),(30.4,-.05),(30.7,.06),(40,.06))
        nf=cv(t2,(17,.0),(18.2,0),(18.4,.10),(22.0,.10),(22.2,-.06),(23.0,-.06),(23.15,.05),(23.35,-.06),(23.55,.05),(23.75,-.05),(25.2,-.05),(26.5,.03),(28.6,.03),(28.9,.16),(30.35,.16),(30.6,-.05),(40,-.05))
        x=.04+dx;sp=c.SPLIT2
        L=[(line('One day the postman','came looking for','Currer Bell.',x=x,s=.315),shut(t,V[6]-.02,V[7]-.20)),(line('Their own father','told him there was','no such person.',x=x,s=.315),shut(t,V[7]-.02,c.SW2[0]+.10)),
           (line('He only learned','the truth when',y=2.03,dy=.40,x=x,s=.36),shut(t,V[8]+.10,sp-.06)),(line('Charlotte handed','him the book.',y=2.03,dy=.40,x=x,s=.36),shut(t,sp))]
        kf=pop(t,c.KEY[3]);f=s.draw((s.cur,round(lx,4),kf,tuple(o for _,o in L),seed),lambda:wrap(*lay(*letter(who,turn,a,nl,nf,1.,kf,b,dx),L)),prm(lx,seed=seed))
        s.drop(f,t,c.KEY[3:4]);return push(f,1+.030*(t-T0)/(c.CUT[2]-T0))
# ---------------------------------------------------------------- 3. the London office
class Office(Scene):
    def __init__(s):put(s.keys('OK','O0',wrap(*cards(*office(ks=1,kw=1,ns=-.06,nw=-.04))),prm(-1.2),2,(1360,1600)))
    def frame(s,t,t2,seed):
        V=c.V;T0=c.CUT[2];b=br(t2,2.8);sx=-2.15;dy=0
        for i,k in enumerate(c.STEPS):q=out((t2-k+.10)/.24);sx+=(.75,.75,.65)[i]*q;dy+=.05*np.sin(np.pi*np.clip((t2-k+.10)/.24,0,1))
        a=cv(t2,(T0,.9),(33.9,.9),(34.3,-.06),(34.5,0),(40,0));na=cv(t2,(T0,0),(32.6,0),(32.8,.07),(35.6,.07),(35.8,-.02),(40,-.02));nc=cv(t2,(T0,.04),(34.0,.04),(34.3,-.05),(40,-.05))
        ns=cv(t2,(T0,.17),(32.05,.17),(32.25,-.06),(34.5,-.06),(34.8,.13),(36.1,.13),(36.3,-.08),(40,-.08));nw=cv(t2,(T0,.19),(32.35,.19),(32.55,-.04),(35.0,-.04),(35.3,.12),(36.5,.12),(36.7,-.07),(40,-.07))
        L=[(line('She walked into her','London publisher',y=1.66,dy=.35,s=.32,x=-.14),shut(t,V[9]-.02,c.SPLIT3-.06)),(line('and told','two men there.',y=1.66,dy=.35,s=.32,x=-.14),shut(t,c.SPLIT3))]
        k5,k6=pop(t,c.KEY[4]),pop(t,c.KEY[5]);P=lambda:office(sx,na,nc,a,ns,nw,k5,k6,b)
        def cs():
            p,k=P();n=len(p);return wrap(*lay([q+np.stack([0*q[:,0],dy*np.clip((q[:,1]-.05)/.5,0,1)],1) if q[:,0].max()<.0 and dy else q for q in p],k,L))
        f=s.draw((round(sx,3),k5,k6,tuple(o for _,o in L),seed),cs,prm(-1.2,seed=seed));s.drop(f,t,c.KEY[4:6]);return push(f,1+.022*(t-T0)/(c.CUT[3]-T0))
# ---------------------------------------------------------------- 4. the ship
class Ship(Scene):
    def __init__(s):put(s.keys('NK','N0',wrap(*cards(*ship(0,1)),-1.62),prm(-1.2,lr=.05),7,(1320,1680)))
    def frame(s,t,t2,seed):
        V=c.V;T0=c.CUT[3];dx=.20-.055*(t2-T0);k=pop(t,c.KEY[6]);nod=cv(t2,(T0,.10),(39.1,.10),(39.4,-.06),(41.2,-.06),(41.5,.08),(50,.08));x=-.10+dx
        L=[(line('Even a friend in','New Zealand','knew.',y=2.02,dy=.31,s=.265,x=x),shut(t,V[10]-.02,V[11]-.12)),(line('That makes','seven.',y=1.94,dy=.39,s=.34,x=x),shut(t,V[11]-.02))]
        f=s.draw((k,tuple(o for _,o in L),seed),lambda:wrap(*lay(*ship(t2-T0,k,nod,dx),L),-1.62),prm(-1.2,lr=.05,seed=seed))
        for i,(sp,r) in enumerate(zip(s.S,s.R)):
            if i<6:dropkey(f,sp,r,t,-9)
            elif t>=c.KEY[6]+.07-4/FPS:dropkey(f,sp,r,t,c.KEY[6]+.07)
            q=(t-c.TICK[i])/.34
            if 0<=q<1:                                                 # each key catches the light in turn as she counts
                x0,y0,x1,y1=r;m=sp[2];hh,ww=m.shape;yy,xx=np.mgrid[0:hh,0:ww];g=np.exp(-(((yy-xx*.35)-(q*1.5-.25)*hh)/(.16*hh))**2)*m*np.sin(np.pi*q)**.5
                f[y0:y1,x0:x1]=np.clip(f[y0:y1,x0:x1]*(1-.6*g[...,None])+(f[y0:y1,x0:x1].mean(2,keepdims=True)*2.0+34)*g[...,None]*np.array([.46,.78,1.0]),0,255).astype(np.uint8)
        z=1+.020*(t-T0)/(c.CUT[4]-T0)+.034*ss(41.3,43.0,t);return push(f,z,1000)
# ---------------------------------------------------------------- 5. the brother
class Brother(Scene):
    pre='P'
    def __init__(s):s.B=s.keys('E','D',endcards(LP),prm(-1.2,lr=.05),1,(1200,1910));load('buf/P1.buf' if __import__('os').path.exists('buf/P1.buf') else 'buf/D.buf');s.A=grab()
    def frame(s,t,t2,seed):
        V=c.V;T0=c.CUT[4];b=br(t2,3.4);w3,w4=swp(t,c.SW3),swp(t,c.SW4);p=1-w3 if t<c.SW4[0] else w4;lx=s.plate(p);D=None
        nod=cv(t2,(T0,.08),(44.6,.08),(44.8,.15),(47.0,.15),(47.2,.06),(48.7,.06),(48.85,-.05),(49.2,-.05),(53,.10),(55.0,.10),(55.3,.18),(58.7,.18),(59.0,.28),(63.8,.28),(64.2,.12),(80,.12))
        e3,e4=ss(0,1,w3),ss(0,1,w4);kid=(e3>=.5 and t<c.SW4[0]) or (t>=c.SW4[0] and e4<.5);P=[]
        if kid:
            k=abs(np.cos(np.pi*(e3 if t<c.SW4[0] else e4)));ab=cv(t2,(49,.5),(50.0,.35),(50.35,-.10),(50.6,0),(51.4,0),(51.7,-.09),(52.0,0),(60,0))
            r=[1-out((t2-49.62-.10*i)/.42)+ss(52.86+.03*i,53.2+.03*i,t2) for i in range(3)];Q=kids(ab,-.12,cv(t2,(49,-.10),(50.2,-.10),(50.5,-.30),(60,-.30)),b)
            nb=len(boy(0,0,0));n1,n2,n3=(len(small(q)) for q in('girl1','girl2','girl3'));B0=flip(Q[:nb],-.10,max(k,.02));G=[];i=nb
            for n,d in zip((n1,n2,n3),r):G+=[q+np.array([0,-2.3*d]) for q in Q[i:i+n]];i+=n
            P=B0+G+[q*np.array([max(k,.25),1.]) for q in Q[i:]]
        else:
            k=abs(np.cos(np.pi*(e3 if t<c.SW4[0] else e4))) if (0<w3<1 or 0<w4<1) else 1.;br_=None if t<c.SW4[0] or t2>=c.BRUSH+.46 else cv(t2,(53,0),(c.BRUSH,0),(c.BRUSH+.50,2.65),(80,2.65));dx=dy=0.
            for i,q in enumerate(c.WALK):u=out((t2-q+.12)/.30);dx+=.95*u;dy+=.06*np.sin(np.pi*np.clip((t2-q+.12)/.30,0,1))
            if dx<3.7:P=[q+np.array([dx,dy]) for q in man(nod,b,br_)];P=flip(P,.02,max(k,.02)) if k<1 else P
            kd=out((t2-c.DOOR_IN)/.34)*(1-ss(c.DOOR_OUT-.16,c.DOOR_OUT,t))
            if kd>.01:D=door(kd,.05*np.sin(2*np.pi*t2/1.9))
        P=P+boxshadow(out((t2-c.BOX)/.55) if t2>c.BOX else 0)
        ln=lambda *l,y,dy=.33,s=.288,x=0.:line(*l,y=y,dy=dy,s=s,x=x);v=V[15]
        L=[(ln('Their brother','lived in the','same house.',y=1.60),shut(t,V[12]-.02,V[13]-.12)),(ln('Nobody','told him.',y=1.50),shut(t,V[13]-.02,c.SW3[0]+.08)),
           (ln('He had been','the family\u2019s','great hope.',y=1.28,x=-.02,s=.295),shut(t,V[14]+.14,c.SW4[0]+.08)),
           (ln('Charlotte','wrote',y=1.50),shut(t,v+.20,v+.98)),(ln('that their books','would only have','reminded him',y=1.58,dy=.32,s=.248),shut(t,v+1.02,v+4.16)),(ln('of his','wasted talent.',y=1.50,s=.28),shut(t,v+4.20,V[16]-.45)),
           (ln('He died in 1848,',y=1.42,s=.272),shut(t,V[16]-.02,c.WALK[0]-.10)),(ln('at thirty-one.',y=1.09,s=.272),shut(t,V[16]+2.62,c.WALK[0]-.10)),
           (ln('He never knew.',y=1.04,x=.05,s=.30),shut(t,V[17]-.02)),(ln('Now you do.',y=.69,x=.05,s=.30),shut(t,V[18]-.02))]
        u=out((t-c.SHADOW)/.80);dz=5.6*(1-u) if t>=c.SHADOW else None;kk=pop(t,c.KEY[7])
        def cs():
            a,q=wrap(*lay(P,[],L,D),-1.62)
            if dz is not None:v0,v1=viewer(LP,kk,dz);a.append(v0);q.append(v1)
            return a,q
        f=s.draw((s.cur,round(lx,4),kk,dz,tuple(o for _,o in L),seed),cs,prm(lx,lr=.05,seed=seed))
        s.drop(f,t,c.KEY[7:8]);return push(f,1+.036*(t-T0)/(c.CUT[5]-T0))
SC=[Three,Letter,Office,Ship,Brother]
def run(i,only=None,scale=1,part=None):
    a,b=part[:2] if part else c.CUT[i:i+2];tag=f'{i}{part[2]}' if part else str(i);S=SC[i]();n0,n1=int(round(a*FPS)),int(round(b*FPS));t0=time.time();wr=None if only else Writer(f'out/ep1_{tag}.mp4');res=[]
    for n in (only or range(n0,n1)):
        f=S.frame(n/FPS,(n//2*2)/FPS,n//2+1)
        if only:res.append(cv2.resize(f,(w//scale,h//scale),interpolation=cv2.INTER_AREA))
        else:
            wr.add(f)
            if (n-n0)%48==0:print(i,n-n0,n1-n0,round(time.time()-t0),flush=True)
    if wr:wr.close();print(i,'done',round(time.time()-t0),flush=True)
    return res
if __name__=='__main__':
    i=int(sys.argv[1])
    if len(sys.argv)>2 and sys.argv[2] in 'abc':run(i,part={'a':(c.CUT[4],49.0,'a'),'b':(49.0,54.0,'b'),'c':(54.0,c.CUT[5],'c')}[sys.argv[2]])
    elif len(sys.argv)>2:
        ts=[float(x) for x in sys.argv[2].split(',')];r=run(i,[int(round(x*FPS)) for x in ts],int(sys.argv[3]) if len(sys.argv)>3 else 4);cv2.imwrite(f'out/_ep{i}.png',np.hstack(r))
    else:run(i)

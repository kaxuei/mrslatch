"""Shared engine for episodes 2 to 5: plates, lamp swings, keys, words, viewer."""
import sys,time,os
from sets import *
from cast2 import *
from film import arr,ss,out,push,shut,spr,dropkey,rects,Writer,grab,put,FPS,w,h
LP=(-1.2,2.35,9.6);HI,LO=-1.62,-.36
BLUE=dict(key=2.60,fill=.33,tint=(.72,.68,.92),ref=1.35);RED={}
def pop(t,k):return [0,.35,.85,1.12,1.][min(4,max(0,int((t-k)*FPS+1.01)))] if t>=k-1/FPS else 0
def cv(t,*kv):return float(np.interp(t,[a for a,_ in kv],[v for _,v in kv]))
def snap(t,*kv,d=.16):
    """hold a pose, then move to the next one quickly with a small overshoot"""
    v=kv[0][1]
    for a,b in kv[1:]:
        if t<a:break
        q=(t-a)/d;v=b if q>=1.6 else v+(b-v)*(1.12*ss(0,1,q) if q<1 else 1.12-.12*(q-1)/.6)
    return float(v)
def br(t,T=2.6):return np.sin(2*np.pi*t/T)*.5+.5
def lines(*l,x=0.,y=1.28,dy=.34,s=.30):return [(t,x,y-i*dy,s) for i,t in enumerate(l)]
def on(t,a,b=99):return a<=t<b
def swp(t,a):return 0. if t<a[0] else 1. if t>=a[1] else (t-a[0])/(a[1]-a[0])
def fig(P,z,cut=None):
    """dark shapes and light shapes to cards"""
    return P
def cards2(D,L,W=[],over=[],z=HI):
    """D dark, L light, W words with their shutter, over: dark shapes laid over the light"""
    M,T=two(D,L)
    if over:
        o=np.zeros((H*2,W2),np.uint8);fill(o,over);o=cv2.resize(o,(globals()['W_'],H),interpolation=cv2.INTER_AREA);T=np.minimum(T,255-o);M=np.maximum(M,o)
    for l,k in W:
        if k>0:T=np.maximum(T,words(l,k))
    return [(z,X0,X1,0,TOP,M)],[(z,X0,X1,0,TOP,T)]
import studio as _s
W_=_s.W;W2=_s.W*2
HAT=[(-.44,-.20),(-.46,-.46),(-.30,-.86),(-.02,-1.10),(.36,-1.06),(.74,-.72),(.84,-.44),(.70,-.42),(.50,-.62),(.42,-.44),(.46,-.20)]
def viewer2(LP,key=1.,dz=0.,kind='',zc=5.2,x=0.,kz=1.66):
    """the viewer's own shadow on the table. kind: '' plain, 'horns', 'hat'"""
    px=200;x0,zf=-3.2,-1.6;ww,hh=int(6.4*px),int((7.0+max(0,zc-5.2)*1.4)*px);o=[]
    ex=[]
    if kind=='horns':
        for f in(1,-1):ex.append(cr([(f*.10,-.30),(f*.20,-.56),(f*.44,-.72),(f*.60,-1.02),(f*.56,-1.24),(f*.80,-.96),(f*.78,-.62),(f*.60,-.36),(f*.42,-.14)],n=8))
    if kind=='hat':ex+=[cr(HAT,n=8),limb([(-.54,-.18),(0,-.30),(.54,-.18)],[.12,.13,.12]),ell(.80,-.36,.17,.17)]
    for part in(0,1):
        Q=np.zeros((hh*2,ww*2),np.uint8);S=[cr(_s.VH,n=10)]+ex if part==0 else [np.stack([s[:,0]*.0078,s[:,1]*.0125+kz],1) for s in keyhole(0,0,key)] if key>0 else []
        for s in S:cv2.fillPoly(Q,[np.round(np.stack([(s[:,0]+x-x0)*px*2,(s[:,1]+dz-zf)*px*2],1)*16).astype(np.int32)],255,cv2.LINE_AA,4)
        o.append(_s.bend(cv2.resize(Q,(ww,hh),interpolation=cv2.INTER_AREA),LP,px,x0,zf,zc))
    return o
PREV=bool(os.environ.get('PREV'))
PMAP=dict(b0L='tbowl0',b0R='tbowl0R',b1='tbowl1',b2='tbowl2',b3='tbowl3',bell='tbell',rkL='trocks',rkR='trocksR',tsh='tship',chL='chess',chR='chessR',bd0='board0',bd1='board1',st='stub',ppL='paper',ppR='paperR',dk='desk',ph='paperh')
if PREV:
    w,h=432,768
    def push(f,z,cy=900):return cv2.warpAffine(f,np.float32([[z,0,w/2*(1-z)],[0,z,cy*.4*(1-z)]]),(w,h)) if z>1.0001 else f
class Show:
    """one episode. subclasses give cuts, plates and a frame function"""
    CUT=[];END=0;name='';look={}
    def __init__(s):s.bufs={};s.cur=None;s.last=None;s.img=None
    def buf(s,n):
        if n not in s.bufs:
            if len(s.bufs)>7:s.bufs.pop(next(iter(s.bufs)))
            load(f'buf/{n}.buf');s.bufs[n]=grab()
        return s.bufs[n]
    def use(s,n):
        if s.cur!=n:
            if PREV:load(f't/{PMAP[n]}.buf')
            else:put(s.buf(n))
            s.cur=n
    def swing(s,p,R_,L_,pre):
        """p 0: lamp on the right (plate R_), 1: lamp on the left (plate L_)"""
        if PREV:s.use(R_ if p<.5 else L_)
        elif p<=0:s.use(R_)
        elif p>=1:s.use(L_)
        else:
            m=f'{pre}M%02d'%int(np.clip(round(p*12),1,11));A,B_=s.buf(R_),s.buf(L_)
            if s.cur!=m:load(f'buf/{m}.buf',0);s.cur=m;arr(5,3)[:]=A['AL']
            arr(0,3)[:]=A['F']*(1-p)+B_['F']*p
        return 1.2*np.cos(np.pi*np.clip(p,0,1))
    def sprites(s,keyed,bare,cs,pr,n,rows):
        if PREV:return []
        load(f'buf/{keyed}.buf');mk=arr(4,4).reshape(h,w,4)[...,3].copy();full=shade(cs,pr,w,h);put(s.buf(bare));mb=arr(4,4).reshape(h,w,4)[...,3].copy();b=shade(cs,pr,w,h);s.cur=bare
        km=np.clip(mk-mb,0,1);km[:rows[0]+12]=0;km[rows[1]-12:]=0
        for _ in range(3):                                                    # two keys that touch: part them at the narrowest column
            c,_l,st,_q=cv2.connectedComponentsWithStats((km>.05).astype(np.uint8));big=[tuple(q[:4]) for q in st[1:] if q[4]>900]
            if len(big)>=n:break
            x,y,a,b_=max(big,key=lambda q:q[2]);cs_=km[y:y+b_].sum(0)[x+a//3:x+2*a//3];i=x+a//3+int(np.argmin(cs_));km[:,i-1:i+1]=0
        R_=[list(r) for r in rects(km,n)];assert len(R_)==n,(keyed,len(R_))
        for q in R_:q[1]=max(q[1],rows[0]+3);q[3]=min(q[3],rows[1]-3)             # never past the strip that was drawn
        for p,q in zip(R_,R_[1:]):
            if p[2]>q[0]:p[2]=q[0]=int((p[2]-58+q[0]+46)/2)
        return [(spr(full,b,tuple(r),km),tuple(r)) for r in R_]
    def draw(s,sig,cs,pr):
        k=(s.cur,sig)
        if k!=s.last:s.img=shade(cs(),pr,w,h);s.last=k
        return s.img.copy()
    def shake(s,f,t,at,amp=8):
        for a in at:
            q=int((t-a)*FPS+1e-6)
            if t>=a and q<5 and not PREV:return cv2.warpAffine(f,np.float32([[1,0,0],[0,1,[amp,-amp*.6,amp*.35,-amp*.2,amp*.1][q]]]),(w,h),borderMode=cv2.BORDER_REPLICATE)
        return f
    def run(s,only=None,scale=4,part=None,tag=''):
        t0=time.time();res=[];rng=only
        if rng is None:a,b=part or (0,s.END);rng=range(int(round(a*FPS)),int(round(b*FPS)))
        wr=None if only else Writer(f'out/{s.name}{tag}.mp4')
        for n in rng:
            f=s.frame(n/FPS,(n//2*2)/FPS,n//2+1)
            if only:res.append(cv2.resize(f,(w//scale,h//scale),interpolation=cv2.INTER_AREA))
            else:
                wr.add(f)
                if (n-rng[0])%96==0:print(tag,n-rng[0],len(rng),round(time.time()-t0),flush=True)
        if wr:wr.close();print(tag,'done',round(time.time()-t0),flush=True)
        return res
def main(S):
    a=sys.argv
    if len(a)>1 and a[1]=='part':S().run(part=(float(a[2]),float(a[3])),tag=a[4])
    elif len(a)>1:
        sc=int(a[2]) if len(a)>2 else 4;x=S();r=x.run([int(round(float(q)*FPS)) for q in a[1].split(',')],sc);k=int(a[3]) if len(a)>3 else len(r);rows=[r[i:i+k] for i in range(0,len(r),k)];cv2.imwrite(f'out/_{x.name}.png',np.vstack([np.hstack(q+[np.zeros_like(r[0])]*(k-len(q))) for q in rows]))
    else:S().run()

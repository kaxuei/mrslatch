"""Shadow layouts for the new scenes. Each returns (dark polygons, light polygons)."""
import numpy as np
from studio import *
import studio as st
from cast import *
rect=lambda a,b,c,d:np.array([[a,c],[a,d],[b,d],[b,c]],float)
def up(P,dy,dx=0.):return [p+np.array([dx,dy]) for p in P]
def hrt(k,x,u,f=1,s=.72,y=146):return place(heart(k,s,y),x,u,f) if k>0 else []
def flip(P,x,k):
    """turn a paper figure on its own upright axis; k=1 facing, 0 edge-on"""
    return [np.stack([x+(p[:,0]-x)*k,p[:,1]],1) for p in P]
def letter(who='postman',turn=1.,a=0.,nl=0.,nf=.06,kc=1.,kf=0.,b=0.,dx=0.):
    u=.0080;xl,xf=-1.12+dx,1.24+dx;P=place(postman(nl,b,a) if who=='postman' else charlotte(nl,b,a,'book'),xl,u);K=hrt(kc,xl,u) if who!='postman' else []
    if turn<1:P=flip(P,xl,max(turn,.02));K=flip(K,xl,max(turn,.02))
    P+=place(father(nf,1-b),xf,u,-1)+[rect(xl-.03,xf+.01,.45,2.42)];return P,K+hrt(kf,xf,u,-1)
def office(sx=0.,na=0.,nc=0.,a=0.,ns=.16,nw=.18,ks=0.,kw=0.,b=0.):
    u=.0064;xa,xc,xs,xw=-1.82,-.93,.74,1.46;S=place(person('anne',0,na,b),xa,u)+place((lambda q:q[:1]+q[3:])(charlotte(nc,1-b,a,'letter')),xc,u)+[rect(xa,xc,.45,1.86)];KS=hrt(1,xa,u)+hrt(1,xc,u)
    S=up(S,0,sx);KS=up(KS,0,sx);R=place(smith(ns,b),xs,u,-1)+place(williams(nw,1-b),xw,u,-1)+[rect(-2.02,xw,.45,1.97)]
    return S+R,KS+hrt(ks,xs,u,-1)+hrt(kw,xw,u,-1)
def ship(t=0.,k=0.,nod=0.,dx=0.):
    sh,an=ship2(t);u=.0052;M=up(place(bust('mary',330,86,nod,0),0,u),.43+.022*np.sin(t*1.5+1),1.38);K=[]
    if k>0:hk=place(heart(k,1.05,150),0,u);K=[p+np.array([1.38,.43+.022*np.sin(t*1.5+1)-(BASE-330)*u*0]) for p in hk]
    if K:                                              # the bust is moved down when it is cut, so the keyhole moves with it
        K=up(K,-(BASE-330)*u)
    M+=[cr([(1.12,1.55),(1.62,1.55),(1.78,1.10),(1.92,.60),(2.02,.0),(1.0,.0),(1.02,.8)],n=8)]
    return up(sh,.0,dx)+up(M,0,dx)+[waves(t)],up(K,0,dx)
def door(k=1.,nod=0.):
    """a lit room behind him, three people writing inside; k squeezes it shut"""
    x0,x1,y1=-2.16,-.98,3.30;xh=x1;u=.0030;F=place(person('charlotte',0,.20+nod,0),-1.90,u)+place(person('emily',0,.22-nod,0),-1.60,u*1.02)+place(person('anne',0,.20+nod,0),-1.19,u,-1)
    F=up(F,.42);F+=[rect(-2.3,-.9,-.3,1.30),limb([(-1.42,1.08),(-1.42,1.24)],[.022,.018])];c=lambda q:np.stack([np.clip(q[:,0],x0+.0,x1),q[:,1]],1)
    D=[rect(x0,x1,-.2,y1)];sq=lambda q:np.stack([xh+(c(q)[:,0]-xh)*k,q[:,1]],1);return [sq(q) for q in D],[sq(q) for q in F]
def man(nod=.10,br=0.,a=None,x=.02,dy=0.):
    P=bust('branwell',300,80,nod,br);u=.0114
    if a is not None:A=[p+np.array([0,BASE-300.]) for p in arm(a,'brush',(24,186))];A=[np.stack([p[:,0]*.80-4,(p[:,1]-(BASE-300))*.88+(BASE-300)-8],1) for p in A];P=P+A
    return up(place(P,x,u),dy)
def kids(a=0.,nb=-.12,ng=-.30,b=0.):
    P=up(place(boy(nb,b,a),-.16,.0100),-1.35)+up(place(small('girl1',ng,1-b),-1.42,.0068),-.62)+up(place(small('girl2',ng,b),1.46,.0068,-1),-.70)+up(place(small('girl3',ng-.04,1-b),.82,.0056,-1),-.74)
    return P+[rect(-1.45,1.45,-.2,1.60)]
def boxshadow(k=1.,x=.05):
    """what the box throws when nobody is standing behind it"""
    h=1.80*k;q=.80;return [np.array([[x-1.40,-.2],[x-1.36,h*q],[x+1.36,h*q],[x+1.40,-.2]]),np.array([[x-1.45,h*(q+.018)],[x-1.42,h],[x+1.42,h],[x+1.45,h*(q+.018)]])] if k>.03 else []
def cards(P,K=[],lines=None,op=1.,D=None):
    M,T=two(P,K)
    if D is not None:                                 # doorway: light everywhere the man and the writers are not
        R,F=D;m=np.zeros((H*2,W*2),np.uint8);fill(m,R);fill(m,F,v=0);m=cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA);r=np.zeros((H*2,W*2),np.uint8);fill(r,R);r=cv2.resize(r,(W,H),interpolation=cv2.INTER_AREA)
        T=np.maximum(T,np.minimum(m,255-M));M=np.maximum(M,r)
    for l,o in (lines or []):
        if o>0:T=np.maximum(T,words(l,o))
    return M,T

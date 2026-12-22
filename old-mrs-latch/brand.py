import sys,numpy as np,cv2,subprocess,studio as s
from studio import *
from latch import latch,heart
LX=-1.2;LP=(LX,2.35,9.6);WZ=-1.;K=(9.6-Z)/(9.6-WZ)
def wall2card(P):P=np.asarray(P,float);return np.stack([LP[0]+(P[:,0]-LP[0])*K,LP[1]+(P[:,1]-LP[1])*K],1)
def lady(u,cx,cy,x0,y0,nod=0.,o=1.):
    """figure units -> wall units; (x0,y0) in the figure lands on (cx,cy) on the wall"""
    q=lambda p:wall2card(np.stack([cx+(p[:,0]-x0)*u,cy-(p[:,1]-y0)*u],1))
    S,Hh=latch(nod);return [q(p) for p in S],[q(p) for p in Hh],[q(p) for p in heart(o)]
def masks(S,holes,light):
    M=np.zeros((s.H*2,s.W*2),np.uint8);fill(M,S);fill(M,holes,v=0);M=cv2.resize(M,(s.W,s.H),interpolation=cv2.INTER_AREA)
    T=np.zeros((s.H*2,s.W*2),np.uint8);fill(T,light);T=cv2.resize(T,(s.W,s.H),interpolation=cv2.INTER_AREA);return M,T
def logo(n=1440,spp=49):
    u=3.2*1.86/720/1.;S,Hh,K1=lady(u,0,2.35,(360-376)/1.86,(360-279)/1.86);M,T=masks(S,Hh,K1);c=([(Z,s.X0,s.X1,0,s.TOP,M)],[(Z,s.X0,s.X1,0,s.TOP,T)])
    save_cards('logo',c[0]);subprocess.run(['./rt','logo',str(n),str(n),str(spp),'buf/logo.buf','.05',str(LX),'0'],check=True,stderr=subprocess.DEVNULL);w,h=load('buf/logo.buf')
    im=shade(c,prm(LX,lr=.045),w,h);cv2.imwrite('out/logo.png',im);return im
if __name__=='__main__':
    im=logo();n=im.shape[0];yy,xx=np.mgrid[:n,:n];c=((xx-n/2)**2+(yy-n/2)**2<(n/2)**2)[...,None];ci=np.where(c,im,245).astype(np.uint8)
    big=cv2.resize(ci,(900,900),interpolation=cv2.INTER_AREA);strip=np.full((900,260,3),245,np.uint8);y=20
    for z in (180,110,72,48,32):strip[y:y+z,40:40+z]=cv2.resize(ci,(z,z),interpolation=cv2.INTER_AREA);y+=z+30
    cv2.imwrite('out/_logo.png',np.hstack([big,strip]))

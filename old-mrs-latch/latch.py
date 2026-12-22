"""Old Mrs Latch, as one cut-paper outline. Face about 100 tall, y down, facing +x. A door key is her hairpin."""
import numpy as np,cv2
from figs import cr,limb,ell,rot,keyhole
from cut import path
HEAD=[(20,92),(23,84),(27,77),(25,71),(29,66.5),(37,66.5),(45,66),(51,60.5),(51,54),(46,49),(40.2,45.5),(43.6,42.8),(43.6,40.6),(39.4,38.6),(43.4,36.8),(44,34),(42.4,31),(47,29.6),(54,31),(60.5,29.4),(62.6,23.4),(59,14),(52.4,4),(45.6,-4),(42.4,-9.6),(45,-17),(45,-25),(43,-31.5,1),
 (51,-37),(53.5,-47),(47,-58),(34,-66),(18,-70),(4,-70.5),(-8,-68,1),(-5,-77),(-9,-92),(-22,-105),(-41,-109),(-60,-103),(-72,-88),(-73,-70),(-64,-55),(-54,-49,1),(-62,-36),(-68,-18),(-69,2),(-65,21),(-56,37),(-46,46),(-50,54),(-44,58,1),(-38,62),(-36,68)]
BACK=[(-36,68),(-48,74),(-70,83),(-94,100),(-112,126),(-122,160),(-126,200),(-127,250),(-127,300),(-127,360),(-125,560)]
FRONT=[(112,560),(108,360),(103,300),(96,250),(86,206),(73,170),(58,141),(50,128,1),(53,120),(48,113),(42,113,1),(45,106),(41,99.5),(35,100,1),(37,93),(32,88),(25,90),(20,92)]
def hairpin(a=-.30,c=(-36,-80)):
    """bow (the ring you hold) in front, teeth behind"""
    c=np.array(c,float);S=[limb([(-76,0),(56,0)],[3.4,3.4]),limb([(42,0),(48,0)],[6.4,6.4]),np.array([[-75,0],[-63,0],[-63,16],[-75,16]],float),np.array([[-56,0],[-47,0],[-47,12],[-56,12]],float)]
    ring=[ell(76,0,21,19)];hole=[ell(76,0,11.6,10.4)]
    r=lambda q:rot(np.asarray(q,float),a,np.zeros(2))+c
    return [r(s) for s in S+ring],[r(h) for h in hole]
def latch(nod=0.):
    P=np.vstack([path(HEAD,260),path(BACK,80),path(FRONT,80)]);S,Hh=hairpin()
    k=np.clip((96-P[:,1])/40,0,1)[:,None];c=np.array([-6.,86.]);P=P*(1-k)+rot(P,nod,c)*k
    return [P]+[rot(s,nod,c) for s in S],[rot(h,nod,c) for h in Hh]
def heart(o=1.,s=1.36,x=-16,y=141):return keyhole(x,y,o,s)
def mask(size,u,ox,oy,nod=0.,o=1.,ss=3):
    """dark and light masks in pixels: point*u+offset"""
    n=size*ss;D=np.zeros((n,n),np.uint8);T=D.copy();S,Hh=latch(nod);q=lambda s:[np.round((s*u+[ox,oy])*ss*16).astype(np.int32)]
    for s in S:cv2.fillPoly(D,q(s),255,cv2.LINE_AA,4)
    for s in Hh:cv2.fillPoly(D,q(s),0,cv2.LINE_AA,4)
    for s in heart(o):cv2.fillPoly(T,q(s),255,cv2.LINE_AA,4)
    r=lambda m:cv2.resize(m,(size,size),interpolation=cv2.INTER_AREA);return r(D),r(T)
if __name__=='__main__':
    D,T=mask(720,1.86,376,279);im=np.zeros((720,720,3),np.uint8);im[:]=(45,67,211);d=(D/255.)[...,None];im=(im*(1-d)+np.array([17,17,89])*d);t=(T/255.)[...,None];im=(im*(1-t)+np.array([174,214,232])*t).astype(np.uint8)
    yy,xx=np.mgrid[:720,:720];c=((xx-360)**2+(yy-360)**2<360**2)[...,None];ci=np.where(c,im,245).astype(np.uint8)
    strip=np.full((720,240,3),245,np.uint8);y=20
    for s in (150,96,64,40,28):strip[y:y+s,40:40+s]=cv2.resize(ci,(s,s),interpolation=cv2.INTER_AREA);y+=s+24
    cv2.imwrite('out/_latch.png',np.hstack([im,ci,strip]))

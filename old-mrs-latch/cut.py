"""People as single cut-paper outlines. Same face, two disguises: m=1 is the lie (men), m=0 is the truth (women).
Units: face about 100 tall, y down, facing +x, feet at BASE. A point with a third value is a sharp corner."""
import numpy as np, cv2, math
from figs import cr,limb,ell,rot,keyhole
BASE=510
def path(pts,n):
    segs=[];cur=[]
    for p in pts:
        cur.append(p[:2])
        if len(p)>2 and len(cur)>1:segs.append(cur);cur=[p[:2]]
    if len(cur)>1:segs.append(cur)
    P=np.vstack([cr(s,False,10) if len(s)>2 else np.array(s,float) for s in segs])
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1)+1e-6)];t=np.linspace(0,d[-1],n)
    return np.stack([np.interp(t,d,P[:,0]),np.interp(t,d,P[:,1])],1)
C=1
FRONT_F=[(10,97),(19,107),(34,118),(52,133),(66,154),(69,176),(64,196),(74,222),(90,252,C),(70,258,C),(80,310),(90,380),(82,450),(60,BASE)]
FRONT_M=[(36,96),(42,103),(60,109),(80,121),(92,146),(95,182),(90,214),(86,260),(86,320),(87,380),(80,450),(60,BASE)]
BACK_F=[(-60,BASE),(-82,450),(-92,380),(-88,320),(-76,276,C),(-104,270,C),(-92,226),(-80,184),(-68,152),(-50,130),(-33,114),(-22,102),(-18,90),(-18,76)]
BACK_M=[(-60,BASE),(-80,450),(-88,380),(-87,320),(-87,260),(-93,214),(-99,180),(-95,146),(-82,121),(-62,109),(-46,102),(-42,88),(-39,68,C)]
WHO={
'charlotte':dict(
 face=[(35,-36),(40.5,-26),(42.5,-17),(40,-9),(43.5,0),(50.5,10),(55.5,17),(53,22),(45.5,23.6),(44.8,26.4),(47.8,29.4),(48,31.8),(44.4,34),(46.4,37.2),(45.2,41),(41.2,44),(42,48.6),(42.6,53),(39,58)],
 jawF=[(39,58),(30,60.5),(18,62),(10.5,69),(8,82),(9,96)],
 jawM=[(39,58),(35,61),(40,66,C),(34,78),(31,88),(36,96)],
 topF=[(-18,76),(-24,66),(-40,64),(-60,60),(-74,46),(-75,27),(-64,14),(-54,10),(-55,-6),(-54,-24),(-45,-42),(-29,-55),(-8,-60),(12,-59),(26,-52),(33,-43),(35,-36)],
 topM=[(-39,68),(-37,52),(-44,34),(-47,12),(-47,-10),(-45,-25,C),(-67,-24,C),(-69,-31,C),(-43,-37,C),(-39,-78),(-44,-124,C),(-2,-129),(42,-125,C),(37,-82),(40,-41,C),(66,-41,C),(65,-34,C),(35,-34)]),
'emily':dict(
 face=[(36,-37),(41,-27),(44,-18),(43,-10),(48,-2),(54.5,6),(59,14),(59,19),(53,22.6),(46,23.8),(45.4,26.8),(47.4,29.8),(47.2,32.4),(43.8,34.8),(45.8,37.8),(45.2,41.6),(42.4,45),(46,50),(46.4,56),(41,61)],
 jawF=[(41,61),(31,62),(19,61.5),(11.5,69),(9.5,82),(9,96)],
 jawM=[(41,61),(37,64),(42,69,C),(35,80),(32,89),(36,96)],
 topF=[(-18,76),(-22,66),(-32,58),(-42,44),(-47,28),(-50,14),(-62,12),(-80,4),(-91,-14),(-88,-36),(-73,-50),(-57,-50),(-46,-55),(-29,-63),(-7,-67),(14,-65),(29,-57),(38,-47),(41,-40),(36,-37)],
 topM=[(-39,68),(-48,64),(-57,52),(-55,34),(-52,14),(-50,-6),(-49,-19),(-68,-13),(-82,-12),(-84,-20),(-68,-29),(-47,-38),(-43,-60),(-31,-79),(-6,-87),(20,-82),(36,-64),(41,-45),(62,-41),(80,-32),(80,-25),(60,-27),(36,-33)]),
'anne':dict(
 face=[(34,-36),(39,-25),(40.6,-16),(38,-8.6),(40,-1),(45.5,8),(51.6,12.6),(51.8,16.6),(47.4,20),(42.6,21.8),(42.2,24.8),(45.4,27.8),(46,30.4),(42.6,32.8),(44.2,35.8),(43,39.4),(38.6,42.2),(38.8,46.4),(38,51),(33.6,56)],
 jawF=[(33.6,56),(27,59),(17,60),(10.5,68),(8.5,82),(9,96)],
 jawM=[(33.6,56),(41,58),(47,68),(46,82),(39,92),(36,96)],
 topF=[(-18,76),(-16,96),(-22,114),(-35,118),(-39,107),(-34,99),(-47,95),(-49,84),(-41,77),(-55,72),(-56,60),(-47,53),(-60,47),(-60,34),(-50,28),(-58,18),(-55,2),(-54,-16),(-48,-34),(-34,-49),(-14,-58),(6,-59),(22,-53),(31,-44),(34,-36)],
 topM=[(-39,68),(-43,60),(-55,47),(-53,33),(-61,20),(-55,6),(-61,-9),(-54,-24),(-51,-41),(-37,-55),(-18,-64),(3,-67),(22,-63),(38,-55),(47,-44),(43,-36),(34,-36)]),
'branwell':dict(
 face=[(36,-38),(41,-28),(45,-19),(43,-11),(49,-2),(57,8),(63,16.6),(60,22),(50,24),(45.6,26.6),(48,30),(48,32.6),(44.4,35),(46.6,38),(46,42),(43,45),(46.4,50),(51,58),(53,69),(44,67)],
 jawF=[(44,67),(36,64),(40,71,C),(34,81),(31,89),(36,96)],jawM=None,
 topF=[(-39,68),(-45,66),(-60,56),(-58,42),(-66,28),(-59,14),(-66,-2),(-58,-16),(-60,-32),(-48,-44),(-42,-58),(-24,-64),(-12,-73),(8,-70),(20,-72),(34,-62),(47,-55),(46,-44),(36,-38)],topM=None,coat=True)}
N=dict(front=70,jaw=26,face=90,top=240,back=80)
def bust(who,cut,half,nod=0.0,breathe=0.0):
    P=person(who,0,nod,breathe)[0].copy();k=np.clip((P[:,1]-150)/(cut-150),0,1);y=np.minimum(P[:,1],cut);P[:,0]*=1-(1-half/88.)*k**1.6;P[:,1]=y+(BASE-cut);return [P]
MOUTH={}                                                                       # who -> 0 shut .. 1 wide open
def speak(face,jaw,o):
    """open the mouth: everything under the lip line swings down from a hinge near the ear"""
    if o<=.01:return face,jaw
    i=min((k for k,p in enumerate(face) if 31<p[1]<37 and k and face[k-1][0]>=p[0]),key=lambda k:abs(face[k][1]-34),default=None)
    if i is None:return face,jaw
    h=np.array([-4.,26.]);a=.27*o
    def sw(p,w):
        q=rot(np.array([p[:2]],float),a*w,h)[0];return (q[0],q[1])+tuple(p[2:])
    up=face[i];F=list(face[:i])+[(up[0]-5*o,up[1]-.5*o),(up[0]-19*o,up[1]+2.5*o)]+[sw((up[0]-6*o,up[1]+1.5),1)]+[sw(p,1) for p in face[i+1:]]
    J=[sw(p,float(np.clip((88-p[1])/24,0,1))) for p in jaw];J[0]=F[-1];return F,J
def person(who,m=0.0,nod=0.0,breathe=0.0):
    w=WHO[who];o=MOUTH.get(who,0.)
    if o>.01 and m<=0:w=dict(w);w['face'],w['jawF']=speak(w['face'],w['jawF'],o)
    g=lambda F,M,k:path(F,N[k]) if (M is None or m<=0) else path(M,N[k]) if m>=1 else path(F,N[k])*(1-m)+path(M,N[k])*m
    coat=w.get('coat');ff,fb=(FRONT_M,BACK_M) if coat else (FRONT_F,BACK_F)
    front=g(ff,FRONT_M,'front')[::-1];back=g(fb,BACK_M,'back')[::-1]           # base->neck, nape->base
    jaw=g(w['jawF'],w['jawM'],'jaw')[::-1];face=path(w['face'],N['face'])[::-1];top=g(w['topF'],w['topM'],'top')[::-1]
    # head parts turn a little around the neck, easing out toward the collar
    H=np.vstack([jaw,face,top]);k=np.clip((104-H[:,1])/40,0,1);c=np.array([-6.,86.]);R=rot(H,nod,c);H=H*(1-k[:,None])+R*k[:,None]
    P=np.vstack([front,H,back]);P[:,1]-=breathe*np.clip((BASE-P[:,1])/BASE,0,1)*4
    S=[P]
    if who=='charlotte' and m<.55:                                              # a pen pushed through her bun
        q=1-m/.55;o=np.array([-64.,38.]);Q=[limb([(-34,70),(-64,37),(-101,-4)],[2.6,2.9,2.3]),limb([(-101,-4),(-108,-12),(-114,-19)],[3.1,2.0,.5])]
        S+=[rot(o+(s-o)*q,nod,c) for s in Q]
    return S
def heart(open_,s=.72,y=150):return keyhole(-3,y,open_,s)
if __name__=='__main__':
    im=[]
    for m in (1,.5,0):
        row=np.full((620,900),255,np.uint8)
        for i,(who,f) in enumerate((('charlotte',1),('emily',1),('anne',-1))):
            for s in person(who,m):
                q=s.copy();q[:,0]*=f;q=np.round((q*[.85,.85]+[150+i*150,150])*16).astype(np.int32);cv2.fillPoly(row,[q],0,cv2.LINE_AA,4)
        q=np.round((person('branwell',0)[0]*.95+[780,150])*16).astype(np.int32);cv2.fillPoly(row,[q],0,cv2.LINE_AA,4);im.append(row[:470])
    cv2.imwrite('out/_cut.png',np.vstack(im))

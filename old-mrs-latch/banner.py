import sys,numpy as np,cv2,subprocess,studio as s
from studio import *
from figs import ell
from brand import wall2card,LX
s.X0,s.X1=-6.,6.;s.TOP=6.;s.W=int((s.X1-s.X0)*PX);s.H=int(s.TOP*PX)
U=.0053
#       who       man? x   faces y
CROWD=[('branwell',0,-4.76,1,2.21),('anne',1,-3.99,-1,2.16),('emily',1,-3.17,1,2.22),('charlotte',0,-2.37,-1,2.15),('charlotte',1,-1.30,1,2.10),('emily',0,-.46,-1,2.25),('anne',0,.34,1,2.17),('anne',1,1.16,1,2.21),('branwell',0,2.04,1,2.18)]
SH=[(x,y-.87,.66,.325) for _,_,x,_,y in CROWD]                      # wide shoulders, so nobody has a flat gap beside them
def cards():
    P=[];q=lambda a:wall2card(a)
    for who,m,x,f,y in CROWD:
        for p in person(who,m):P.append(q(np.stack([x+f*p[:,0]*U,np.maximum(y-p[:,1]*U,-.2)],1)))
    for x,y,rx,ry in SH[:-1]:P.append(q(ell(x,y,rx,ry,0,60)))
    P.append(q(ell(1.93,2.18-.90,.50,.33,0,60)))
    for p in troll(0.,0.):P.append(q(np.stack([3.70+(p[:,0]+.86)*.55,p[:,1]*.55-.05],1)))
    P.append(q(np.array([[-5.6,-.3],[-5.6,1.36],[2.2,1.36],[2.2,-.3]])))
    M=np.zeros((s.H*2,s.W*2),np.uint8);fill(M,P);M=cv2.resize(M,(s.W,s.H),interpolation=cv2.INTER_AREA)
    c=wall2card([[TX,TY]])[0];T=words([(TXT,c[0],c[1],SZ)])
    L2=np.zeros((s.H*2,s.W*2),np.uint8);kx,ky=wall2card([[KX,KY]])[0];fill(L2,[np.stack([kx+k[:,0]*.0040,ky-k[:,1]*.0040],1) for k in keyhole(0,0)]);T=np.maximum(T,cv2.resize(L2,(s.W,s.H),interpolation=cv2.INTER_AREA))
    return [(Z,s.X0,s.X1,0,s.TOP,M)],[(Z,s.X0,s.X1,0,s.TOP,T)]
TXT='Somebody always knew';TX,TY,SZ=-.17,1.225,.385;KX,KY=2.31,1.375
def words(lines):
    im=Image.new('L',(s.W*2,s.H*2),0);d=ImageDraw.Draw(im)
    for l,x,y,sz in lines:track(d,((x-s.X0)*PX*2,(s.TOP-y)*PX*2),l,font('TeX Gyre Adventor','Bold',int(sz*PX*2)),-sz*PX*2*.028,255,'c')
    return np.array(im.resize((s.W,s.H),Image.BOX))
def run(w,h,spp,buf,fn,render=True):
    c=cards();save_cards('banner',c[0])
    if render:subprocess.run(['./rt','banner',str(w),str(h),str(spp),buf,'.05',str(LX),'0'],check=True,stderr=subprocess.DEVNULL)
    a,b=load(buf);im=shade(c,prm(LX,lr=.05),a,b);cv2.imwrite(fn,im);return im
if __name__=='__main__':
    full=sys.argv[1]=='full';im=run(2560 if full else 1280,1440 if full else 720,49 if full else 4,'buf/banner.buf' if full else 'buf/bt.buf','out/banner.png' if full else 'out/_banner.png','norender' not in sys.argv)
    if not full:
        g=im.copy();cv2.rectangle(g,(253,254),(1026,466),(255,255,255),1);cv2.imwrite('out/_banner_g.png',g)

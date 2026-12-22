import numpy as np,ctypes,struct,cv2,sys,subprocess,os
from PIL import Image,ImageDraw
from figs import cr,limb,ell,rot,keyhole,troll,ship,rope,wmask
from cut import person,heart,bust,BASE
from tex import font,track
L=ctypes.CDLL('./libcomp.so');L.ptr.restype=ctypes.POINTER(ctypes.c_float)
class Card(ctypes.Structure):_fields_=[('z',ctypes.c_float),('x0',ctypes.c_float),('x1',ctypes.c_float),('y0',ctypes.c_float),('y1',ctypes.c_float),('w',ctypes.c_int),('h',ctypes.c_int),('m',ctypes.POINTER(ctypes.c_uint8))]
def pack(cs):
    A=(Card*max(1,len(cs)))();keep=[]
    for i,(z,x0,x1,y0,y1,m) in enumerate(cs):
        m=np.ascontiguousarray(m);keep.append(m);A[i]=Card(z,x0,x1,y0,y1,m.shape[1],m.shape[0],m.ctypes.data_as(ctypes.POINTER(ctypes.c_uint8)))
    return A,keep
PX=240;X0,X1,TOP=-3.4,3.4,7.0;W,H=int((X1-X0)*PX),int(TOP*PX);Z=-.36
def fill(M,polys,ss=2,v=255):
    for s in polys:cv2.fillPoly(M,[np.round(np.stack([(s[:,0]-X0)*PX*ss,(TOP-s[:,1])*PX*ss],1)*16).astype(np.int32)],v,cv2.LINE_AA,4)
def place(polys,x,u,f=1):return [np.stack([x+f*s[:,0]*u,(BASE-s[:,1])*u],1) for s in polys]
def words(lines,open_=1.0):
    """letters as holes; open_ squeezes each line like a shutter"""
    im=Image.new('L',(W*2,H*2),0);d=ImageDraw.Draw(im)
    for l,x,y,sz in lines:track(d,((x-X0)*PX*2,(TOP-y)*PX*2),l,font('TeX Gyre Adventor','Bold',int(sz*PX*2)),-sz*PX*2*.028,255,'c')
    a=np.array(im.resize((W,H),Image.BOX))
    if open_<1:
        for l,x,y,sz in lines:
            t,b=int((TOP-y-sz*.80)*PX),int((TOP-y+sz*.26)*PX);c=(t+b)//2;h=int((b-t)/2*open_);a[t:c-h]=0;a[c+h:b]=0
    return a
def two(polys,light,z=Z):
    M=np.zeros((H*2,W*2),np.uint8);fill(M,polys)
    cs,hi=cv2.findContours(M,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
    if hi is not None:
        for q,g in zip(cs,hi[0]):
            if g[3]>=0 and cv2.contourArea(q)<2600:cv2.drawContours(M,[q],-1,255,-1);cv2.drawContours(M,[q],-1,255,2)
    M=cv2.resize(M,(W,H),interpolation=cv2.INTER_AREA)
    T=np.zeros((H*2,W*2),np.uint8);fill(T,[p for p in light if len(p)]);T=cv2.resize(T,(W,H),interpolation=cv2.INTER_AREA)
    return M,T
#            who        x     size   facing
SIS=[('charlotte',-1.36,.0080,1),('emily',.03,.0089,1),('anne',1.42,.0083,-1)]
def sisters(m=(0,0,0),key=(1,1,1),nod=(0,0,0),br=(0,0,0),lines=None,open_=1.0,dx=0.0):
    P,K=[],[]
    for (w,x,u,f),mm,k,n,b in zip(SIS,m,key,nod,br):P+=place(person(w,mm,n,b),x+dx,u,f);K+=place(heart(k,.72,146),x+dx,u,f) if k>0 else []
    P+=[np.array([[-1.3+dx,.45],[-1.3+dx,2.64],[1.36+dx,2.64],[1.36+dx,.45]])]
    M,T=two(P,K)
    if lines:T=np.maximum(T,words(lines,open_))
    return [(Z,X0,X1,0,TOP,M)],[(Z,X0,X1,0,TOP,T)]
Q1=[('These three men',.02,2.27,.43),('never existed.',.02,1.83,.43)]
Q2=[('They were',.02,2.27,.43),('three sisters.',.02,1.83,.43)]
def toObj(P,xo,w0,y1=.40):
    """below the wall line the shadow runs unbroken back to the thing that casts it"""
    lo,hi=P;return np.array([[lo,y1+.012],[hi,y1+.012],[xo+w0,0],[xo-w0,0]])
R1=[('This rock was',-.52,2.84,.37),('almost home.',-.52,2.46,.37)]
def trollcards(lean=0.,arm=0.,dx=.17,sag=.10,lines=R1,open_=1.,up=.36,step=0.):
    S=[s+np.array([dx,up]) for s in troll(lean,arm)+ship()+rope(sag)]
    S+=[toObj((-1.90+dx,-1.10+dx),-1.05,.50),toObj((-.16+dx,.64+dx),-1.05,.55),toObj((1.18+dx,2.0+dx),1.18,.30)]
    M,T=two(S,[]);T=np.maximum(T,words(lines,open_)) if lines else T
    return [(Z,X0,X1,0,TOP,M)],[(Z,X0,X1,0,TOP,T)]
E1=[('He never knew.',.0,1.50,.288),('Now you do.',.0,1.15,.288)]
VH=[(0,-.46),(.24,-.42),(.41,-.24),(.48,.06),(.50,.24),(.545,.34),(.53,.52),(.46,.60),(.38,.86),(.27,1.08),(.255,1.26),(.40,1.40),(.98,1.55),(1.48,1.78),(1.78,2.2),(1.92,3.0),(2.02,6.2),(-2.02,6.2),(-1.92,3.0),(-1.78,2.2),(-1.48,1.78),(-.98,1.55),(-.40,1.40),(-.255,1.26),(-.27,1.08),(-.38,.86),(-.46,.60),(-.53,.52),(-.545,.34),(-.50,.24),(-.48,.06),(-.41,-.24),(-.24,-.42)]
def bend(T,LP,px,x0,zf,zc):
    lx,ly,lz=LP;yt=ly*.94;h,w=1000,1500;xa,xb=-3.2,3.2
    yy=(1-(np.arange(h)+.5)/h)*yt;xx=xa+(np.arange(w)+.5)/w*(xb-xa);xg,yg=np.meshgrid(xx,yy);t=ly/(ly-yg);zt=lz+(zc-lz)*t;xt=lx+(xg-lx)*t
    return (zc,xa,xb,0,yt,cv2.remap(T,((xt-x0)*px-.5).astype(np.float32),((zt-zf)*px-.5).astype(np.float32),cv2.INTER_LINEAR,borderValue=0))
def viewer(LP,key=1.0,dz=0.0,zc=5.2,x=.0,kz=1.66):
    px=200;x0,zf=-3.2,-1.6;w,h=int(6.4*px),int(7.0*px);out=[]
    for part in (0,1):
        T=np.zeros((h*2,w*2),np.uint8);S=[cr(VH,n=10)] if part==0 else [np.stack([s[:,0]*.0078,s[:,1]*.0125+kz],1) for s in keyhole(0,0,key)] if key>0 else []
        for s in S:cv2.fillPoly(T,[np.round(np.stack([(s[:,0]+x-x0)*px*2,(s[:,1]+dz-zf)*px*2],1)*16).astype(np.int32)],255,cv2.LINE_AA,4)
        out.append(bend(cv2.resize(T,(w,h),interpolation=cv2.INTER_AREA),LP,px,x0,zf,zc))
    return out
def endcards(LP,key=1.0,dz=0.0,nod=.17,br=0.,lines=E1,open_=1.):
    M,T=two(place(bust('branwell',300,80,nod,br),.02,.0114),[]);T=np.maximum(T,words(lines,open_)) if lines else T
    v=viewer(LP,key,dz);return [(-1.62,X0,X1,0,TOP,M),v[0]],[(-1.62,X0,X1,0,TOP,T),v[1]]
#      lamp            key  fill exp sat  dawn: edge soft r g b  grain seed shadow tint  black slope, words: sharp r g b ref
def prm(lx=-1.2,dawn=None,seed=1,key=2.72,fill=.30,tint=(.74,.64,1.25),ref=1.0,lr=.085):
    d=dawn or (0,0,0,0,0);return [lx,2.35,9.6,lr,key,fill,1.0,1.02,*d,.020,seed,*tint,.0,.10,.16,.42,1.0,.83,.54,ref, 1.35,.92,.62, 1.5,.95,.80]
def trace(scene,w,spp,out,lx=-1.2,ap=.05,direct=0,extra=()):
    subprocess.run(['./rt',scene,str(w),str(w*16//9),str(spp),out,str(ap),str(lx),str(direct),*extra],check=True,stderr=subprocess.DEVNULL)
def load(buf,clean=5):
    wh=(ctypes.c_int*2)();assert L.load(buf.encode(),wh)==0
    if clean:L.clean(clean,ctypes.c_float(.6))
    return wh[0],wh[1]
def shade(cards,p,w,h):
    o=np.zeros((h,w,3),np.uint8);A,k=pack(cards[0]);B,k2=pack(cards[1]);L.shade((ctypes.c_float*32)(*p),A,len(cards[0]),B,len(cards[1]),o.ctypes.data_as(ctypes.POINTER(ctypes.c_uint8)));return o
def save_cards(scene,cards):
    with open(f'cards_{scene}.txt','w') as f:
        for i,(z,x0,x1,y0,y1,m) in enumerate(cards):
            fn=f'buf/card_{scene}_{i}.tex';open(fn,'wb').write(struct.pack('<3i',m.shape[1],m.shape[0],1)+m.tobytes());f.write(f'{z} {x0} {x1} {y0} {y1} {fn}\n')
DAWN=(2.02,.05,4.6,.80,.20)
SHOT={'1':('knew0',1.2,lambda:sisters((1,1,1),(0,0,0),lines=Q1),lambda:prm(1.2)),
      '2':('knew',-1.2,lambda:sisters(lines=Q2),lambda:prm(-1.2)),
      '3':('troll',-1.2,lambda:trollcards(),lambda:prm(-1.2,DAWN,key=2.60,fill=.33,tint=(.72,.68,.92),ref=1.35)),
      '4':('end',-1.2,lambda:endcards((-1.2,2.35,9.6)),lambda:prm(-1.2,lr=.05))}
if __name__=='__main__':
    w=int(sys.argv[2]);spp=int(sys.argv[3])
    for s in sys.argv[1]:
        sc,lx,cards,p=SHOT[s];c=cards();save_cards(sc,c[0]);b=f'buf/s{s}_{w}.buf'
        if spp:trace(sc,w,spp,b,lx)
        W1,H1=load(b);cv2.imwrite(f'out/s{s}_{w}.png',shade(c,p(),W1,H1))

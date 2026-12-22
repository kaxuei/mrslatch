import sys,time,subprocess
from studio import *
import sound as sd
FPS=24;w,h=1080,1920;N=w*h
def arr(k,c):return np.ctypeslib.as_array(L.ptr(k),shape=(N*c,))
def ss(a,b,x):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def out(x):x=np.clip(x,0,1);return 1-(1-x)**3
def push(img,s,cy=900):
    if s<=1.0001:return img
    return cv2.warpAffine(img,np.float32([[s,0,540*(1-s)],[0,s,cy*(1-s)]]),(w,h),flags=cv2.INTER_CUBIC)
def shut(t,a,b=99):
    """words open and close like a shutter over three drawings"""
    if t<a or t>=b:return 0.
    k=int((t-a)*FPS+1e-6);j=int((b-t)*FPS+1e-6);return min([.3,.75,1.][min(k,2)],[.3,.75,1.][min(j,2)])
def spr(full,bare,rect,mask):x0,y0,x1,y1=rect;return full[y0:y1,x0:x1].copy(),bare[y0:y1,x0:x1].copy(),mask[y0:y1,x0:x1].copy()
DROP=[(-1,-330),(0,-190),(1,-70),(2,0),(3,-26),(4,-34),(5,-24),(6,0),(7,-7),(8,0)]
def dropkey(img,S,rect,t,land):
    """the key falls in, lands on `land`, and bounces twice"""
    full,bare,m=S;k=int(round((t-land)*FPS))+2
    x0,y0,x1,y1=rect
    if k<-1:return
    if k>8:img[y0:y1,x0:x1]=full;return
    dy=dict(DROP)[max(k,-1)];a=m[...,None].astype(np.float32)
    if dy==0:img[y0:y1,x0:x1]=full;return
    Y0,Y1=y0+dy,y1+dy;roi=img[Y0:Y1,x0:x1].astype(np.float32);sp=full.astype(np.float32);al=a
    if k<2:
        bl=(1,(15,27)[k<1]);sp=cv2.blur(sp*a,bl);al=cv2.blur(m.astype(np.float32),bl)[...,None];img[Y0:Y1,x0:x1]=(roi*(1-al)+sp).astype(np.uint8)
    else:img[Y0:Y1,x0:x1]=(roi*(1-al)+sp*al).astype(np.uint8)
def rects(mask,n):
    c,lab,st,_=cv2.connectedComponentsWithStats((mask>.05).astype(np.uint8));big=np.isin(lab,[i for i in range(1,c) if st[i][4]>900 and st[i][3]>24]).astype(np.uint8);mask*=cv2.dilate(big,np.ones((3,3),np.uint8));r=sorted([tuple(s[:4]) for s in st[1:] if s[4]>900])[:n];return [(x-46,y-34,x+a+58,y+b+30) for x,y,a,b in r]
class Writer:
    def __init__(s,fn):s.p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-crf','15','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',fn],stdin=subprocess.PIPE)
    def add(s,f):s.p.stdin.write(f.tobytes())
    def close(s):s.p.stdin.close();s.p.wait()
def grab():return {k:arr(i,c).copy() for k,i,c in(('F',0,3),('KO',1,3),('KS',2,3),('PS',3,4),('PO',4,4),('AL',5,3),('NR',6,3))}
def put(d):
    for k,i,c in(('F',0,3),('KO',1,3),('KS',2,3),('PS',3,4),('PO',4,4),('AL',5,3),('NR',6,3)):
        if k in d:arr(i,c)[:]=d[k]
# ------------------------------------------------------------------ film 1
T_SW,T_B,T_CUT,T_IN,T_KEY,T1=1.90,2.90,6.30,8.00,9.15,11.70
KH=(3.55,4.00,4.45);LAND=(3.62,4.07,4.52)
def film1(only=None,fn='out/film1.mp4'):
    LPx=1.2;load('buf/C.buf');mC=arr(4,4).reshape(h,w,4)[...,3].copy();full=shade(sisters((0,0,0),(1,1,1)),prm(-LPx),w,h)
    load('buf/B.buf');mB=arr(4,4).reshape(h,w,4)[...,3].copy();bare=shade(sisters((0,0,0),(1,1,1)),prm(-LPx),w,h);B=grab()
    km=np.clip(mC-mB,0,1);km[:1300]=0;R=rects(km,3);S=[spr(full,bare,r,km) for r in R];print(R)
    load('buf/A.buf');A=grab();cur='A';last=None;cache={}
    wr=None if only else Writer(fn);t0=time.time()
    for n in range(int(T1*FPS)):
        t=n/FPS;t2=(n//2*2)/FPS
        if only is not None and n not in only:continue
        seed=n//2+1
        if t<T_CUT:
            if t<T_SW:p=0.
            elif t<T_B:p=(t-T_SW)/(T_B-T_SW)
            else:p=1.
            lx=LPx*np.cos(np.pi*p)
            want='A' if p==0 else 'B' if p==1 else 'M%02d'%int(np.clip(round(p*12),1,11))
            if want!=cur:
                if want[0]=='M':load(f'buf/{want}.buf',0);arr(0,3)[:]=A['F']*(1-p)+B['F']*p;arr(5,3)[:]=A['AL']
                else:put(A if want=='A' else B)
                cur=want
            m=tuple(1-ss(.18+.08*k,.66+.08*k,p) for k in range(3))
            b=np.sin(2*np.pi*t2/2.6)*.5+.5
            # small acting: held poses with quick moves between them
            g=lambda *kv:float(np.interp(t2,[a for a,_ in kv],[v for _,v in kv]))
            nod=(g((0,0),(.8,0),(.95,-.05),(1.6,-.05),(3.3,0),(3.5,.07),(4.9,.07),(5.1,-.06),(6.3,-.06)),
                 g((0,.02),(1.3,.02),(1.45,-.03),(3.75,-.03),(3.95,.09),(5.2,.09),(5.4,0),(6.3,0)),
                 g((0,0),(1.0,0),(1.15,.05),(3.0,0),(4.2,0),(4.4,.10),(5.4,.10),(5.6,-.05),(6.3,-.05)))
            key=tuple([0,.35,.85,1.12,1.][min(4,max(0,int((t-k)*FPS+1.01)))] if t>=k-1/FPS else 0 for k in KH)
            if t<T_SW+.13:ln,op=Q1,(1. if t<T_SW-.04 else shut(t,-9,T_SW+.13))
            else:ln,op=(Q2,shut(t,T_B+.08))
            sig=(want,round(lx,4),m,round(b,3),nod,key,op,seed)
            if sig!=last:img=shade(sisters(m,key,nod,(b,1-b,b),ln if op>0 else None,op),prm(lx,seed=seed),w,h);last=sig
            f=img.copy()
            for sp,r,ld in zip(S,R,LAND):
                if t>=ld-4/FPS:dropkey(f,sp,r,t,ld)
            f=push(f,1+.022*t/T_CUT)
        else:
            if cur!='D':
                if 'E' not in cache:
                    load('buf/E.buf');mE=arr(4,4).reshape(h,w,4)[...,3].copy();LPp=(-1.2,2.35,9.6);fE=shade(endcards(LPp),prm(-1.2,lr=.05),w,h);load('buf/D.buf');mD=arr(4,4).reshape(h,w,4)[...,3].copy();fD=shade(endcards(LPp),prm(-1.2,lr=.05),w,h)
                    k2=np.clip(mE-mD,0,1);k2[:1200]=0;R2=rects(k2,1);S2=spr(fE,fD,R2[0],k2);cache['E']=1;print(R2)
                cur='D'
            u=out((t-T_IN)/.80);dz=5.6*(1-u) if t>=T_IN else None
            nod=float(np.interp(t2,[6.3,7.0,7.2,9.8,10.1,12],[.10,.10,.17,.17,.21,.21]));b=np.sin(2*np.pi*t2/3.4)*.5+.5
            key=[0,.35,.85,1.12,1.][min(4,max(0,int((t-T_KEY)*FPS+1.01)))] if t>=T_KEY-1/FPS else 0
            o1,o2=shut(t,T_CUT+.30),shut(t,T_KEY+.50)
            sig=(dz,nod,round(b,3),key,o1,o2,seed)
            if sig!=last:
                c=endcards(LPp,key,dz if dz is not None else 9,nod,b,None)
                T=c[1][0][5]
                for l,o in((E1[0],o1),(E1[1],o2)):
                    if o>0:T=np.maximum(T,words([l],o))
                c[1][0]=(*c[1][0][:5],T);img=shade(c,prm(-1.2,lr=.05,seed=seed),w,h);last=sig
            f=img.copy()
            if t>=T_KEY+.07-4/FPS:dropkey(f,S2,R2[0],t,T_KEY+.07)
            f=push(f,1+.02*(t-T_CUT)/(T1-T_CUT))
        if only is not None:cv2.imwrite(f'out/f1_{n:03d}.png',f)
        else:
            wr.add(f)
            if n%24==0:print(n,round(time.time()-t0),flush=True)
    if wr:
        wr.close();it=[(T_SW-.02,sd.swing(1.05),1.0)]
        for k,l in zip(KH,LAND):it+=[(k-.085,sd.latch(),.62),(l-.0,sd.clink(1,1+.03*(k-4)),.55)]
        it+=[(T_IN,sd.whoosh(.85),.9),(T_KEY-.085,sd.latch(1.2),.95),(T_KEY+.07,sd.clink(1,.94),.75)]
        sd.save('out/film1.wav',sd.mix(T1,it,sd.room(T1)))
# ------------------------------------------------------------------ film 2
RK=[(-.62,0),(-.60,.22),(-.55,.52),(-.47,.80),(-.44,1.08),(-.33,1.36),(-.22,1.62),(-.10,1.84),(.0,1.93),(.12,1.90),(.20,1.70),(.30,1.44),(.36,1.16),(.46,.88),(.51,.56),(.60,.26),(.64,0)]
E2=[('Rule one:',-.86,2.40,.33),('steal smaller',-.86,2.05,.33),('ships.',-.86,1.70,.33)]
def stone(lines=None,open_=1.):
    r=np.array(RK);S=[path_poly(np.stack([r[:,0]*2.35-.86,r[:,1]*2.15+.36],1)),toObj((-.86-1.42,-.86+1.46),-1.05,.62)]
    b=np.array([(-.80,.46),(-.36,0),(.36,0),(.80,.46),(.30,.30),(.02,.80),(-.28,.28)])*1.25+[1.62,.36];S+=[b,toObj((1.18,2.06),1.18,.36)]
    M,T=two(S,[]);T=np.maximum(T,words(lines,open_)) if lines else T
    return [(Z,X0,X1,0,TOP,M)],[(Z,X0,X1,0,TOP,T)]
def path_poly(P):
    q=cr(P,False,8);rg=np.random.RandomState(3);n=len(q);q=q+np.stack([np.convolve(rg.randn(n),np.ones(3)/3,'same')*.022,np.zeros(n)],1);return np.vstack([q,[P[-1][0],P[0][1]],P[0]])
def film2(only=None,fn='out/film2.mp4',T1=8.4):
    load('buf/T.buf');ps=arr(3,4).reshape(h,w,4).copy();po=arr(4,4).reshape(h,w,4).copy();P=np.where((ps[...,3:]>po[...,3:]),ps,po)[...,:3];E=P[...,0]+P[...,1]*.10+P[...,2]*.16
    night=dict(key=2.60,fill=.33,tint=(.72,.68,.92),ref=1.35);dawnp=(-99,.05,4.6,.80,.20);wr=None if only else Writer(fn);last=None;sc=[];t0=time.time()
    steps=(.35,1.25,2.15)
    for n in range(int(T1*FPS)):
        if only is not None and n not in only:continue
        t=n/FPS;t2=(n//2*2)/FPS;seed=n//2+1
        # each step: lean, heave, settle; the ship follows half a beat later
        go=sum(out((t2-s)/.42) for s in steps);dx=.54-.10*go
        ph=[max(0,1-abs(t2-s-.12)/.34) for s in steps];hv=max(ph);lean=-.045*hv+(-.16*ss(3.0,3.22,t2));arm=float(np.interp(t2,[0,.35,.75,1.25,1.65,2.15,2.55,9],[-.10,-.10,.12,.12,-.10,-.10,.05,.05]))
        up=.36+.035*hv;edge=float(np.interp(t,[0,2.3,3.0,3.75,4.75,9],[3.6,3.6,2.05,1.95,-4.2,-4.2])) if t<3.0 else 2.05-.10*ss(3.0,3.75,t) if t<3.75 else 1.95-6.2*ss(3.75,4.85,t)
        o1=shut(t,-9,3.6);o2=shut(t,5.15)
        sA=(round(dx,4),round(lean,4),round(arm,4),round(up,4),o1,seed) if t<4.9 else None;sB=(o2,seed)
        if (sA,sB)!=last:
            fA=shade(trollcards(lean,arm,dx,.10-.07*hv,R1 if o1>0 else None,o1,up),prm(-1.2,seed=seed,**night),w,h) if sA else None
            fB=shade(stone(E2 if o2>0 else None,o2),prm(-1.2,dawnp,seed=seed,**night),w,h) if t>=2.2 else None
            last=(sA,sB)
        if fA is None:f=fB
        elif fB is None:f=fA
        else:
            k=np.clip((E-edge)/.05+.5,0,1);k=(k*k*(3-2*k)*255).astype(np.uint8);k=cv2.merge([k,k,k]);f=cv2.add(cv2.multiply(fA,255-k,scale=1/255),cv2.multiply(fB,k,scale=1/255))
        sh=0
        for s in steps:
            q=int((t-s-.06)*FPS)
            if 0<=q<4:sh=[7,-4,2,-1][q]
        if sh:f=cv2.warpAffine(f,np.float32([[1,0,0],[0,1,sh]]),(w,h),borderMode=cv2.BORDER_REPLICATE)
        f=push(f,1.012+.02*t/8.4)
        if only is not None:cv2.imwrite(f'out/f2_{n:03d}.png',f)
        else:
            wr.add(f)
            if n%24==0:print(n,round(time.time()-t0),flush=True)
    if wr:
        wr.close();it=[]
        for i,s in enumerate(steps):it+=[(s+.05,sd.step(1),.95-.05*i),(s+.12,sd.creak(.62,88+7*i),.55)]
        it+=[(3.75,sd.whoosh(1.1),.45),(3.98,sd.crack(),.85)]
        sd.save(fn.replace('.mp4','.wav'),sd.mix(T1,it,sd.sea(T1)+sd.room(T1)))
if __name__=='__main__':
    only=[int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else None
    (film1 if sys.argv[1]=='1' else film2)(only)

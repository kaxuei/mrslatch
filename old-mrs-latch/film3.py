"""Same scene, same moves, longer holds so a narrator fits. Every version shares this exact picture."""
from film import *
CUE=dict(l1=.15,swing=2.95,l2=3.9,keys=(5.95,6.28,6.61),l3=6.9,cut=9.55,l4=9.85,l5=12.7,shadow=13.85,key=14.95,l6=15.3,end=17.6)
Q3=[('hiding behind',.02,2.17,.385),('men\u2019s names.',.02,1.77,.385)]
B1=[('Their brother',.0,1.60,.288),('lived in the',.0,1.27,.288),('same house.',.0,.94,.288)]
def film3(only=None,fn='out/film3.mp4'):
    C=CUE;LPx=1.2;T_SW,T_B=C['swing'],C['swing']+1.0;LAND=[k+.07 for k in C['keys']]
    load('buf/C.buf');mC=arr(4,4).reshape(h,w,4)[...,3].copy();full=shade(sisters((0,0,0),(1,1,1)),prm(-LPx),w,h)
    load('buf/B.buf');mB=arr(4,4).reshape(h,w,4)[...,3].copy();bare=shade(sisters((0,0,0),(1,1,1)),prm(-LPx),w,h);B=grab()
    km=np.clip(mC-mB,0,1);km[:1300]=0;R=rects(km,3);S=[spr(full,bare,r,km) for r in R]
    load('buf/A.buf');A=grab();cur='A';last=None;ready=False;wr=None if only else Writer(fn);t0=time.time()
    for n in range(int(C['end']*FPS)):
        t=n/FPS;t2=(n//2*2)/FPS;seed=n//2+1
        if only is not None and n not in only:continue
        g=lambda *kv:float(np.interp(t2,[a for a,_ in kv],[v for _,v in kv]))
        if t<C['cut']:
            p=0. if t<T_SW else (t-T_SW) if t<T_B else 1.;lx=LPx*np.cos(np.pi*p)
            want='A' if p==0 else 'B' if p==1 else 'M%02d'%int(np.clip(round(p*12),1,11))
            if want!=cur:
                if want[0]=='M':load(f'buf/{want}.buf',0);arr(0,3)[:]=A['F']*(1-p)+B['F']*p;arr(5,3)[:]=A['AL']
                else:put(A if want=='A' else B)
                cur=want
            m=tuple(1-ss(.18+.08*k,.66+.08*k,p) for k in range(3));b=np.sin(2*np.pi*t2/2.6)*.5+.5
            a=T_B;nod=(g((0,0),(1.0,0),(1.15,-.05),(2.6,-.05),(a+.3,0),(a+.5,.07),(a+2.6,.07),(a+2.8,-.06),(9.6,-.06)),
                 g((0,.02),(1.7,.02),(1.85,-.03),(a+.7,-.03),(a+.9,.09),(a+3.0,.09),(a+3.2,0),(9.6,0)),
                 g((0,0),(1.3,0),(1.45,.05),(a,0),(a+1.2,0),(a+1.4,.10),(a+3.4,.10),(a+3.6,-.05),(9.6,-.05)))
            key=tuple([0,.35,.85,1.12,1.][min(4,max(0,int((t-k)*FPS+1.01)))] if t>=k-1/FPS else 0 for k in C['keys'])
            if t<T_SW+.13:ln,op=Q1,(1. if t<T_SW-.04 else shut(t,-9,T_SW+.13))
            elif t<C['l3']-.02:ln,op=Q2,shut(t,C['l2']-.02,C['l3']-.02)
            else:ln,op=Q3,shut(t,C['l3']-.02)
            sig=(want,round(lx,4),m,round(b,3),nod,key,ln[0][0],op,seed)
            if sig!=last:img=shade(sisters(m,key,nod,(b,1-b,b),ln if op>0 else None,op),prm(lx,seed=seed),w,h);last=sig
            f=img.copy()
            for sp,r,ld in zip(S,R,LAND):
                if t>=ld-4/FPS:dropkey(f,sp,r,t,ld)
            f=push(f,1+.026*t/C['cut'])
        else:
            LPp=(-1.2,2.35,9.6)
            if not ready:
                load('buf/E.buf');mE=arr(4,4).reshape(h,w,4)[...,3].copy();fE=shade(endcards(LPp),prm(-1.2,lr=.05),w,h);load('buf/D.buf');mD=arr(4,4).reshape(h,w,4)[...,3].copy();fD=shade(endcards(LPp),prm(-1.2,lr=.05),w,h)
                k2=np.clip(mE-mD,0,1);k2[:1200]=0;R2=rects(k2,1);S2=spr(fE,fD,R2[0],k2);ready=True;last=None
            u=out((t-C['shadow'])/.80);dz=5.6*(1-u) if t>=C['shadow'] else None;c0=C['cut']
            nod=g((c0,.08),(c0+1.0,.08),(c0+1.2,.15),(C['l5']+.4,.15),(C['l5']+.65,.21),(20,.21));b=np.sin(2*np.pi*t2/3.4)*.5+.5
            key=[0,.35,.85,1.12,1.][min(4,max(0,int((t-C['key'])*FPS+1.01)))] if t>=C['key']-1/FPS else 0
            L_=[(B1,shut(t,C['l4']-.02,C['l5']-.10)),([E1[0]],shut(t,C['l5']-.02)),([E1[1]],shut(t,C['l6']-.02))]
            sig=(dz,nod,round(b,3),key,tuple(o for _,o in L_),seed)
            if sig!=last:
                c=endcards(LPp,key,dz if dz is not None else 9,nod,b,None);T=c[1][0][5]
                for l,o in L_:
                    if o>0:T=np.maximum(T,words(l,o))
                c[1][0]=(*c[1][0][:5],T);img=shade(c,prm(-1.2,lr=.05,seed=seed),w,h);last=sig
            f=img.copy()
            if t>=C['key']+.07-4/FPS:dropkey(f,S2,R2[0],t,C['key']+.07)
            f=push(f,1+.024*(t-c0)/(C['end']-c0))
        if only is not None:cv2.imwrite(f'out/f3_{n:03d}.png',f)
        else:
            wr.add(f)
            if n%48==0:print(n,round(time.time()-t0),flush=True)
    if wr:wr.close();print('done',flush=True)
if __name__=='__main__':film3([int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else None)

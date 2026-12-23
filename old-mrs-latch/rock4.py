"""Shadows of the two rocks, the ship and the ship after sunrise, from the same numbers as the real ones on the table (colH, sheerY, hullW, MS in rt.cpp)."""
from dress6 import *
HX=.094
RY={0:.28,1:-.22,2:-.10}                                                                 # how each rock is turned on the table, as in rt.cpp
def trace(w=900):
    """python3 rock4.py: looks at the three real rocks from the lamp's side and saves their outlines and cracks"""
    import subprocess,json,os,studio;D={}
    for v,ry in RY.items():
        f=f'/dev/shm/mask{v}.buf';subprocess.run(['./rt_r4','fmask',str(w),str(w*16//9),'4',f,'.0','0','1',f'{v},{ry}'],env=dict(os.environ,CARDS='none',THREADS='4'),check=True,stderr=subprocess.DEVNULL)
        studio.load(f,0);h=w*16//9;P=np.ctypeslib.as_array(studio.L.ptr(4),shape=(w*h*4,)).reshape(h,w,4).copy();Q=np.ctypeslib.as_array(studio.L.ptr(3),shape=(w*h*4,)).reshape(h,w,4).copy();os.remove(f)
        P=np.where(P[...,3:]>Q[...,3:],P,Q);m=((P[...,2]>-1.)&(P[...,2]<1.)&(P[...,1]>.012)&(P[...,3]>.5)).astype(np.uint8);yy,xx=np.nonzero(m);X=P[...,0][m>0];Y=P[...,1][m>0];ax,bx=np.polyfit(xx,X,1);ay,by=np.polyfit(yy,Y,1);to=lambda c:[[round(float(ax*a+bx),4),round(max(0.,float(ay*b+by)),4)] for a,b in c]
        C=[c[:,0] for c in cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0] if cv2.contourArea(c)>60];O=[to(cv2.approxPolyDP(c[:,None],.8,True)[:,0]) for c in C]
        z=cv2.GaussianBlur(P[...,2]*(m>0)-9.*(m==0),(0,0),1.);g=cv2.morphologyEx(np.where(m>0,P[...,2],0).astype(np.float32),cv2.MORPH_BLACKHAT,np.ones((3,17),np.float32));g[cv2.erode(m,np.ones((9,9),np.uint8))==0]=0;k=(g>.020).astype(np.uint8);k=cv2.morphologyEx(k,cv2.MORPH_CLOSE,np.ones((9,3),np.uint8));K=[]
        for c in cv2.findContours(k,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0]:
            x,y,ww,hh=cv2.boundingRect(c)
            if hh<34:continue
            rows=[(float(np.mean(np.nonzero(k[q,x:x+ww])[0]))+x,q) for q in range(y,y+hh,5) if k[q,x:x+ww].any()];K.append(to(rows))
        D[v]=dict(out=O,crack=K);print(v,[len(o) for o in O],len(K),'top',max(p[1] for o in O for p in o))
    json.dump(D,open('tex/rocks4.json','w'),separators=(',',':'))
_R={}
def shape4():
    import json
    if not _R:_R.update({int(k):v for k,v in json.load(open('tex/rocks4.json')).items()})
    return _R
def stone4(s,v,x,y,k,f=1,v_=1.,marks=.36):
    """v: 0 his, 1 hers, 2 the ship. k: size. A little light gets in along the cracks"""
    D=shape4()[v];T=lambda c:np.stack([x+f*np.array(c)[:,0]*k,y+np.array(c)[:,1]*k],1);s.solid([T(o) for o in D['out']],v_)
    for c in D['crack']:
        if len(c)>=6:n=len(c);P=T(c);P[:,0]=np.convolve(np.pad(P[:,0],1,'edge'),[.25,.5,.25],'valid');s.open([ribbon(P,.0095*k*np.sin(np.pi*np.linspace(.05,.98,n))**.7)],marks)
def top4(v,x,y,k,f=1):p=max((p for o in shape4()[v]['out'] for p in o),key=lambda p:p[1]);return x+f*p[0]*k,y+p[1]*k
MS=((-.47,1.16),(.04,1.40),(.46,1.08));SL=((.50,.74,.255,.225),(.755,.935,.215,.170),(.945,1.060,.160,.120))
ss_=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
sheer=lambda X:.37+.11*X*X+.100*ss_(-.45,-.40,X)*0+.100*(1-ss_(-.45,-.40,X))+.05*ss_(.40,.80,X)
def ship4(s,x,y,k,yaw=.30,f=1,roll=0.,t=0.,sail=.80,wind=1.,flag=True,low=0.,v=.985):
    """x,y: the middle of her keel. low: how much of her is under water. The sails let the lamp through; ropes, yards and seams don't"""
    cy,sy=math.cos(yaw),math.sin(yaw);R=lambda P:rot(P,roll,np.array([0.,.25]))
    def T(P):P=np.asarray(P,float);Q=R(np.stack([P[:,0]*cy+(P[:,2] if P.shape[1]>2 else 0)*sy,P[:,1]],1));return np.stack([x+f*Q[:,0]*k,y+Q[:,1]*k],1)
    ln=lambda a,b,w0,w1=None,v_=v:s.solid([ribbon(T(np.array([np.array(a)+(np.array(b)-np.array(a))*q for q in np.linspace(0,1,5)])),np.linspace(w0,w1 or w0,5)*k)],v_)
    X=np.linspace(-.78,.84,60);top=[(a,sheer(a),0) for a in X];bow=[(.84,.50,0),(.80,.38,0),(.71,.20,0),(.60,.0,0)];hull=T(top+bow+[(-.70,0,0),(-.74,.2,0)])
    for m,(mx,mh) in enumerate(MS):
        kk=(mh-.06)/1.10
        for a,b,w0,w1 in SL:
            y0,y1=a*kk,b*kk;g=(1.06 if m==1 else .94);q=np.linspace(-1,1,17);sa,ca=.80,.60;bl=lambda u,h:.060*(1-u*u)*(.35+.65*math.sin(math.pi*(.15+.80*(1-h))))*wind+.010
            P=lambda u,h:(mx+(u*(w0+(w1-w0)*h)*g)*sa+bl(u,h)*ca,(y0+.030*(1-u*u)*(1-h)+(y1-y0)*h),(u*(w0+(w1-w0)*h)*g)*ca-bl(u,h)*sa)
            s.thin([T([P(u,1) for u in q]+[P(1,h) for h in(.75,.5,.25)]+[P(u,0) for u in q[::-1]]+[P(-1,h) for h in(.25,.5,.75)])],sail)
            for u in(-.6,-.2,.2,.6):s.open([ribbon(T([P(u,h) for h in np.linspace(.04,.96,7)]),np.full(7,.0035)*k)],.30)
            s.open([ribbon(T([P(u,.36) for u in q]),np.full(17,.0032)*k)],.26);s.solid([ribbon(T([P(u*.98,.98) for u in q]),np.full(17,.004)*k)],.96)
            for u in np.linspace(-.8,.8,7):s.solid([ribbon(T([P(u,.62),P(u,.52)]),np.full(2,.003)*k)],.93)               # reef points
            ln(P(-1.13,1.015),P(1.13,1.015),.0105)
        ln((mx,.2,0),(mx-.02,mh,0),.020,.0085)
        for d in(-.12,-.06,0.,.06):
            ln((mx-.012,mh*.86,0),(mx+d*1.5,float(sheer(mx+d*1.5)),.18),.0036,v_=.94)
        for q in np.linspace(.12,.80,8):a=np.array((mx-.012,mh*.86,0.));b=lambda d:np.array((mx+d*1.5,float(sheer(mx+d*1.5)),.18));ln(b(-.12)+(a-b(-.12))*q,b(.06)+(a-b(.06))*q,.0024,v_=.90)        # something to climb
    for a,b in(((.44,1.04,0),(1.03,.65,0)),((.45,.80,0),(.84,.545,0)),((.02,1.385,0),(.44,1.055,0)),((-.49,1.145,0),(.02,1.0,0)),((-.49,1.12,0),(-.77,.56,0))):ln(a,b,.0040,v_=.95)
    s.solid([hull],v);ln((.70,.46,0),(1.05,.66,0),.017,.008);s.solid([T([(-.69,.5,0),(-.69,.60,0),(-.51,.60,0),(-.51,.5,0)])],v)
    s.solid([ribbon(T([(a,sheer(a)+.030,0) for a in np.linspace(-.40,.76,20)]),np.full(20,.0055)*k)]+[ribbon(T([(a,sheer(a)-.005,0),(a,sheer(a)+.033,0)]),np.full(2,.005)*k) for a in np.linspace(-.38,.74,17)],.96)                 # a rail
    s.open([ribbon(T([(a,sheer(a)-d,0) for a in np.linspace(-.76,.80-d*.35,30)]),np.full(30,w)*k) for d,w in((.045,.0095),(.095,.0035),(.135,.0030),(.18,.0028),(.23,.0026))],.36)
    s.open([T([(a-.017,float(sheer(a))-.150,0),(a+.017,float(sheer(a))-.150,0),(a+.017,float(sheer(a))-.118,0),(a-.017,float(sheer(a))-.118,0)]) for a in np.linspace(-.62,.50,8)],.62)                                             # little square windows
    if flag:
        q=np.linspace(0,1,14);yy=1.385+.012*np.sin(q*7-t*9)*q;w=.034*(1-.55*q);s.solid([T(np.concatenate([np.stack([.02-q*.22,yy+w,0*q],1),np.stack([.02-q*.22,yy-w,0*q],1)[::-1]]))],.95)
    return T
def rope4(s,P,w=.026,v=.985):
    """a rope with its twist showing"""
    c=cr(np.array(P,float),False,24);s.solid([ribbon(c,np.full(len(c),w))],v);d=np.gradient(c,axis=0);d/=np.hypot(d[:,0],d[:,1])[:,None]+1e-9;n=np.stack([-d[:,1],d[:,0]],1);L=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(c,axis=0).T))])
    for a in np.arange(.03,L[-1]-.03,.075):
        i=int(np.searchsorted(L,a));i=min(i,len(c)-1);p=c[i];s.open([limb([tuple(p-d[i]*.022-n[i]*w*.85),tuple(p),tuple(p+d[i]*.022+n[i]*w*.85)],[.002,.0055,.002])],.42)
    return c
def sea4(s,y,t,am=.05,x0=-1.56,x1=1.56,foot=.43,v=.94,ph=0.,crest=.40):
    """water that begins at the table, with a little light on every wave"""
    x=np.linspace(x0,x1,150);e=np.clip(np.minimum(x-x0,x1-x)/.16,0,1);q=y+am*np.sin(x*2.9+t*1.6+ph)+am*.5*np.sin(x*6.3-t*2.2+ph)+am*.8*np.maximum(0,np.sin(x*2.9+t*1.6+ph))**6;q=foot+(q-foot)*(1-(1-e)**2)**.5
    s.solid([np.vstack([np.stack([x,q],1),[[x1,foot-.06],[x0,foot-.06]]])],v)
    for k in range(1,4):
        yy=q-.13*k-.03*np.sin(x*3.7+k*2+t*1.1);m=(np.sin(x*(3.1+k*.7)-t*(1.2+.3*k)+k*2.1)>.25)&(yy>foot+.05)&(e>.9);i=np.where(np.diff(np.concatenate([[0],m.astype(int),[0]])))[0].reshape(-1,2)
        s.open([ribbon(np.stack([x[a:b],yy[a:b]],1),.0085*np.sin(np.pi*np.linspace(.03,.97,b-a))) for a,b in i if b-a>9],crest*(1-.2*k))
    return x,q
if __name__=='__main__':trace()

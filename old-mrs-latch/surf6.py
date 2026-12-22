"""The room for episode 6: a troweled plaster wall and a worn painted table, painted by hand into two maps.
Channels: tint r g b (128 = the scene's own wall or table color), bump x, bump y, roughness. Run once: python3 surf6.py"""
import numpy as np,cv2,struct,os,sys
R=np.random.RandomState
def noise(h,w,sy,sx,seed,o=1):
    """soft noise with features about sy by sx pixels, 0..1"""
    a=np.zeros((h,w),np.float32);amp=1.;tot=0
    for k in range(o):
        r=R(seed+k*17);g=r.rand(max(3,int(h/sy)+3),max(3,int(w/sx)+3)).astype(np.float32);a+=amp*cv2.resize(g,(w,h),interpolation=cv2.INTER_CUBIC);tot+=amp;amp*=.5;sy,sx=max(1.2,sy/2),max(1.2,sx/2)
    return a/tot
def st(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def lines(h,w,L):
    M=np.zeros((h,w),np.uint8)
    for p,wd,v in L:cv2.polylines(M,[np.round(np.asarray(p,np.float32)*16).astype(np.int32)],False,int(v),max(1,int(wd)),cv2.LINE_AA,4)
    return M.astype(np.float32)/255
def walk(r,p,a,n,step,turn):
    P=[p]
    for _ in range(n):a+=turn*r.randn();p=(p[0]+step*np.cos(a),p[1]+step*np.sin(a));P.append(p)
    return P
def pack(fn,tint,H,ppu,bump,rough):
    gx=cv2.Sobel(H,cv2.CV_32F,1,0,ksize=3)/8*ppu;gy=cv2.Sobel(H,cv2.CV_32F,0,1,ksize=3)/8*ppu
    A=np.dstack([(tint*128).clip(0,255),(128+gx*bump*127).clip(0,255),(128+gy*bump*127).clip(0,255),(rough*255).clip(0,255)]).astype(np.uint8);open(fn,'wb').write(struct.pack('<3i',A.shape[1],A.shape[0],A.shape[2])+A.tobytes());return A
def wall(ppu=300):
    X=6.8;Y=7.0;w,h=int(X*ppu),int(Y*ppu);r=R(11);yy,xx=np.mgrid[0:h,0:w].astype(np.float32)/ppu
    H=noise(h,w,520,560,1,4)*.050
    # overlapping trowel passes: each one wipes the last, leaves fine drag lines and a little ridge along its edge
    drag=noise(h*1,w,3.2,900,5,1)*.6+noise(h,w,7,1400,6,1)*.4
    for i in range(150):
        cx,cy=r.rand()*X,r.rand()*Y;a=r.choice([.5,-.6,2.4])+r.randn()*.45;ln=.85+1.3*r.rand();wd=.24+.36*r.rand();k=r.randn()*.35
        m=int((ln+wd+.2)*ppu);x0,x1,y0,y1=[int(q) for q in(max(0,cx*ppu-m),min(w,cx*ppu+m),max(0,cy*ppu-m),min(h,cy*ppu+m))]
        dx,dy=xx[y0:y1,x0:x1]-cx,yy[y0:y1,x0:x1]-cy;u=dx*np.cos(a)+dy*np.sin(a);v=-dx*np.sin(a)+dy*np.cos(a)+k*u*u
        e=wd*(1-.35*(u/ln)**2);M=st(0,.05,e-np.abs(v))*st(0,.30,ln-np.abs(u));sy=(np.abs(v*ppu*1.0+i*97)%h).astype(np.int32);sx=((u+4)*ppu*.6).astype(np.int32)%w
        S=drag[sy,sx]-.5;B=cv2.GaussianBlur(H[y0:y1,x0:x1],(0,0),16);rid=np.exp(-((e-np.abs(v)-.012)/.011)**2)*st(-.2,.6,np.sin(u*5+i))*st(0,.2,ln-np.abs(u))
        H[y0:y1,x0:x1]=H[y0:y1,x0:x1]*(1-M*.86)+(B+S*.0042*(.4+r.rand())+.0030)*M*.86+rid*.0045*(r.rand()>.35)
    H+=noise(h,w,4.5,4.5,30,2)*.0030+noise(h,w,14,14,33,1)*.0022                                   # brushed paint over the plaster
    pit=np.zeros((h,w),np.uint8)
    for _ in range(420):cv2.circle(pit,(int(r.rand()*w),int(r.rand()*h)),int(1+2.6*r.rand()**2),255,-1,cv2.LINE_AA)
    pit=cv2.GaussianBlur(pit.astype(np.float32)/255,(0,0),.8);H-=pit*.007
    C=[]
    for x0,y0,a,n in((.35,.4,1.15,46),(6.45,1.2,1.9,52),(5.55,6.95,-2.1,30),(1.5,6.9,-1.1,22)):
        P=walk(r,(x0*ppu,y0*ppu),a,n,11,.13);C.append((P,2,235));j=P[len(P)//2];C.append((walk(r,j,a+.9*(1 if r.rand()>.5 else -1),n//3,9,.16),1,190))
    ck=cv2.GaussianBlur(lines(h,w,C),(0,0),.75);H-=ck*.016
    # small places where the red paint came off. Few, and near the edges of the picture
    chip=np.zeros((h,w),np.float32);nz=noise(h,w,16,16,41,3)
    for x,y,q in((.62,2.35,.058),(.50,2.52,.030),(6.18,3.55,.062),(6.34,3.40,.028),(6.02,.72,.040),(.98,6.3,.050),(5.9,5.95,.030),(.80,4.6,.030)):
        d=np.sqrt((xx-x)**2*1.4+(yy-y)**2)/q+(nz-.5)*2.1;chip=np.maximum(chip,st(1.05,.96,d))
    H-=chip*.010
    cav=H-cv2.GaussianBlur(H,(0,0),7);cv=np.clip(cav/.0036,-1.5,1.5);big=(H-cv2.GaussianBlur(H,(0,0),70))/.012
    mot=noise(h,w,300,330,51,5)-.5;mo2=noise(h,w,90,100,61,4)-.5;t=np.ones((h,w,3),np.float32)
    t*=(1+.105*cv+.085*np.clip(big,-1.4,1.4)+.42*mot+.16*mo2+.05*(noise(h,w,2.2,2.2,71)-.5))[...,None]
    hue=(noise(h,w,240,260,81,4)-.5)*2;t*=1+hue[...,None]*np.array([.02,.34,.10],np.float32)                                       # older, more orange coats show through
    run=noise(h,w,900,26,91,2);t*=(1-.085*st(.58,.80,run)*st(.2,2.4,yy))[...,None]                                           # faint runs from an old damp patch
    t*=(1-.26*st(6.74,7.0,yy+.05*noise(h,w,60,60,95,2)))[...,None]                                                              # scuffed where it meets the table
    t*=(1-.62*ck)[...,None];t*=(1-.35*pit)[...,None];c=chip[...,None];rim=(st(0,.5,chip)*st(1,.5,chip))[...,None]
    t=t*(1-c)+c*np.array([1.02,3.4,4.3],np.float32)*(.80+.3*nz)[...,None];t*=1-.25*rim
    pack('tex/wall6.tex',t,H,ppu,1.0,np.full((h,w),.93,np.float32));return t,H
SEAM=(-1.02,.62,2.34,4.12)
def table(ppu=330):
    X=6.8;Z0,Z1=-2.6,6.0;w,h=int(X*ppu),int((Z1-Z0)*ppu);r=R(23);yy,xx=np.mgrid[0:h,0:w].astype(np.float32)/ppu;zz=yy+Z0;H=np.zeros((h,w),np.float32);t=np.ones((h,w,3),np.float32);seam=np.zeros((h,w),np.float32)
    b=[Z0]+list(SEAM)+[Z1]
    for i in range(len(b)-1):
        y0,y1=int((b[i]-Z0)*ppu),int((b[i+1]-Z0)*ppu);n=y1-y0;s=100+i*31
        warp=noise(n,w,300,700,s,2)*2-1;kx,ky=r.rand()*X,.25+.5*r.rand();kd=np.sqrt(((xx[:n]-kx)*.55)**2+(yy[:n]-ky*(b[i+1]-b[i]))**2);kn=np.exp(-(kd/.16)**2)
        ph=(yy[:n]*ppu/15.+warp*3.4+kn*7+noise(n,w,40,900,s+3,2)*3.2);g=.5+.5*np.cos(ph*2*np.pi*.5);g=g**1.6                    # year rings, bent round a knot
        fine=noise(n,w,2.0,420,s+5,1)*.6+noise(n,w,4.6,800,s+6,1)*.4;sh=noise(n,w,60,60,s+9,3)
        H[y0:y1]+=g*.0030*(.35+.9*sh)+fine*.0026+noise(n,w,180,700,s+7,2)*.014-kn*.004
        t[y0:y1]*=(1+(r.rand()-.5)*.13+.10*(g-.5)*(.4+sh)+.13*(fine-.5))[...,None]*(1+(r.rand(3)-.5)*np.array([.02,.16,.10])).astype(np.float32);t[y0:y1]*=(1-.22*kn)[...,None]
    wob=(noise(h,w,70,70,140,3)-.5)*.030
    for q in SEAM:d=np.abs(zz-q+wob*.35);seam=np.maximum(seam,st(.018,.007,d));H-=.030*np.exp(-(d/.022)**2)
    H+=noise(h,w,2.2,90,150)*.0022+noise(h,w,5,5,151,2)*.0012
    mot=noise(h,w,260,420,160,5)-.5;t*=(1+.42*mot+.05*(noise(h,w,2,2,161)-.5))[...,None]
    # paint worn through along the plank edges and where hands go: dark wood, with a thin pale rim of old primer
    ed=np.min([np.abs(zz-q) for q in SEAM],0);nz=noise(h,w,26,60,170,4);wear=nz-.60+.30*np.exp(-(ed/.050)**2)+.62*(noise(h,w,420,520,171,2)-.5);wo=st(.285,.325,wear);pr=st(.255,.285,wear)*(1-wo)
    H-=wo*.004;gr=noise(h,w,3,300,175,2)
    t=t*(1-pr[...,None]*.55)+pr[...,None]*.55*np.array([1.45,3.6,3.6],np.float32);t=t*(1-wo[...,None])+wo[...,None]*np.array([.36,1.25,.92],np.float32)*(.65+.8*gr)[...,None]
    S=[]
    for _ in range(58):
        x,y=r.rand()*w,r.rand()*h;a=r.choice([.15,-.35,.9])+r.randn()*.35;S.append((walk(r,(x,y),a,6,6+22*r.rand()**2,.05),1,60+150*r.rand()))
    sc=cv2.GaussianBlur(lines(h,w,S),(0,0),.55);H-=sc*.0045;t+=sc[...,None]*np.array([.26,1.15,1.15],np.float32)*.55
    dent=np.zeros((h,w),np.uint8)
    for _ in range(46):cv2.ellipse(dent,(int(r.rand()*w),int(r.rand()*h)),(int(2+6*r.rand()),int(2+3*r.rand())),r.rand()*180,0,360,255,-1,cv2.LINE_AA)
    de=cv2.GaussianBlur(dent.astype(np.float32)/255,(0,0),1.6);H-=de*.006;t*=(1-.22*de)[...,None]
    ro=.33+.30*mot+.16*(noise(h,w,60,90,180,3)-.5)+.30*wo+.22*pr+.25*sc
    for cx,cz,rr,a0,am in((1.72,3.02,.34,.4,.75),(1.86,3.22,.34,3.0,.45)):                                                             # a cup stood here twice
        d=np.sqrt((xx-X/2-cx)**2+(zz-cz)**2);an=np.arctan2(zz-cz,xx-X/2-cx);k=np.exp(-((d-rr+.010*(nz-.5))/.012)**2)*(.35+.65*st(-.5,.6,np.cos(an-a0)))*am;t*=(1-.36*k)[...,None];ro+=.20*k
    t*=(1-.55*st(.10,0,zz-Z0+.03*noise(h,w,40,40,190,2)))[...,None]                                                             # dust and dark in the crack along the wall
    t=t*(1-.80*seam[...,None])+.80*seam[...,None]*np.array([.16,.22,.22],np.float32);ro+=.4*seam
    pack('tex/table6.tex',t,H,ppu,1.0,ro.clip(.16,.9));return t,H
if __name__=='__main__':
    os.makedirs('tex',exist_ok=True)
    import threading;o={};T=[threading.Thread(target=lambda n=n,f=f:o.__setitem__(n,f())) for n,f in(('w',wall),('t',table))];[q.start() for q in T];[q.join() for q in T]
    for n,col in(('w',(.87,.090,.050)),('t',(.76,.070,.042))):
        t,H=o[n];g=cv2.Sobel(H,cv2.CV_32F,1,1,ksize=3) if 0 else cv2.Sobel(H,cv2.CV_32F,1,0,ksize=3)/8*300+cv2.Sobel(H,cv2.CV_32F,0,1,ksize=3)/8*300;I=(t*np.array(col,np.float32)*(1-g*1.6).clip(.3,1.7)[...,None]*.8).clip(0,1)**(1/2.2)*255
        cv2.imwrite(f'out/_{n}6.png',cv2.resize(I[...,::-1].astype(np.uint8),None,fx=.4,fy=.4,interpolation=cv2.INTER_AREA))

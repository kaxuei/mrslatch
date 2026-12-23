"""Printed things for episode 6, part two: five photographs of our own making, their backs, the gift book, a tracing, small lettering.
Nothing here is copied from the real photographs or the real book."""
import numpy as np,cv2,struct,math,os,sys
from PIL import Image,ImageDraw
from figs import cr,limb,ell,rot
import props6 as p6
from props6 import fairy,wingwork
from tex import font
from cut import person
from cast import small
import cast6
SEP=np.array([(34,20,13),(92,58,36),(168,124,82),(222,194,150),(243,228,196)],np.float32)
def sepia(L,warm=0.):
    x=np.clip(L,0,1)*4;i=np.minimum(x.astype(int),3);f=(x-i)[...,None];c=SEP[i]*(1-f)+SEP[i+1]*f;return c*(np.array([1.02,.955,.80])**warm)
class Pic:
    def __init__(s,w,h,seed):s.w,s.h=w,h;s.r=np.random.RandomState(seed);s.L=np.full((h,w),.30,np.float32)
    def n(s,sc):return cv2.resize(s.r.rand(max(2,int(s.h/sc)+1),max(2,int(s.w/sc)+1)).astype(np.float32),(s.w,s.h),interpolation=cv2.INTER_CUBIC)
    def m(s,P,soft=.0):
        M=np.zeros((s.h,s.w),np.uint8)
        for p in P:cv2.fillPoly(M,[np.round(np.asarray(p)*16).astype(np.int32)],255,cv2.LINE_AA,4)
        M=M.astype(np.float32)/255;return cv2.GaussianBlur(M,(0,0),soft) if soft else M
    def put(s,M,v,a=1.):s.L=s.L*(1-M*a)+(v if np.isscalar(v) else v)*M*a
    def leaves(s,n,y0,y1,l,v,soft,x0=0,x1=1,up=False):
        for v_,P in ((v[0],[]),(v[1],[]),(v[2],[])):
            for _ in range(n//3):
                x=s.w*(x0+(x1-x0)*s.r.rand());y=s.h*(y0+(y1-y0)*s.r.rand());a=(-1.57+s.r.randn()*.45) if up else s.r.rand()*6.28;k=l*s.w*(.6+.8*s.r.rand());d=np.array([math.cos(a),math.sin(a)]);q=np.array([-d[1],d[0]]);t=np.linspace(0,1,8)[:,None];c=np.array([x,y])+d*k*t+q*k*.22*t*t*(s.r.rand()-.5)*2;e=q*k*(.07 if up else .20+.10*s.r.rand())*np.sin(np.pi*t**.8);P.append(np.concatenate([c+e,(c-e)[::-1]]))
            s.put(s.m(P,soft),v_,.92)
    def body(s,P,v,light=(.6,-.5),depth=.22,soft=1.4,grain=0.):
        """a shape with a lit side and a dark side"""
        M=s.m(P,soft);b=cv2.GaussianBlur(s.m(P),(0,0),s.w*.030);gx=cv2.Sobel(b,cv2.CV_32F,1,0,ksize=5);gy=cv2.Sobel(b,cv2.CV_32F,0,1,ksize=5);k=np.abs(gx).max()+1e-6;sh=-(gx*light[0]+gy*light[1])/k;s.put(M,np.clip(v+depth*sh+grain*(s.n(9)-.5),0,1));return M
def girl(p,who,x,y,u,f=1,nod=0.,wreath=True):
    """head and shoulders in profile, from the same outline as her shadow"""
    T=lambda P:[np.stack([x+f*q[:,0]*u,y+q[:,1]*u],1) for q in P];B=person(who,0,nod,0) if who=='elsie' else small(who,nod,0,.80,14);dy=0 if who=='elsie' else 14.;b=B[0]
    if who=='elsie':hair=[cr([(39,-42),(34,-52),(20,-62),(0,-65),(-22,-60),(-39,-49),(-50,-33),(-55,-14),(-54,4),(-52,22),(-49,38),(-60,66),(-74,110),(-80,170),(-84,240),(-52,250),(-34,180),(-22,110),(-12,70),(-10,40),(-2,18),(4,-6),(20,-28)],n=8)]
    else:hair=[cr([(33,-34+dy),(28,-47+dy),(16,-56+dy),(-4,-60+dy),(-24,-56+dy),(-42,-46+dy),(-54,-30+dy),(-62,-10+dy),(-66,10+dy),(-68,46),(-72,90),(-80,130),(-78,178),(-64,196),(-40,194),(-24,150),(-16,110),(-12,70),(-14,40),(-4,16),(6,-6),(20,-20)],n=8)]
    neck=[cr([(-120,150),(-40,112),(-10,122),(20,116),(40,124),(80,170),(110,300),(120,520),(-150,520)],n=8)]
    p.body(T([b]),.70,depth=.20,soft=1.6);p.body(T(neck),.86,depth=.26,soft=1.8,grain=.03)
    for q in range(7):p.put(p.m(T([limb([(-70+q*24,190+6*(q%3)),(-74+q*26,300),(-84+q*31,470)],[.3,2.6,.4])]),2.2),.62,.55)
    p.put(p.m(T([ell(24,18+dy,13,10)]),5),.60,.30);p.put(p.m(T([limb([(33,-13+dy),(38,-10+dy),(43,-13+dy)],[.4,1.9,.5])]),.8),.20,.85);p.put(p.m(T([limb([(30,-22+dy),(37,-25+dy),(43,-22+dy)],[.3,1.3,.3])]),1.),.34,.7);p.put(p.m(T([limb([(36,31+dy),(43,30.4+dy),(48,31+dy)],[.3,1.5,.5])]),.9),.34,.8);p.put(p.m(T([cr([(36,60+dy),(14,62+dy),(6,84),(12,104),(24,92),(30,72)],n=6)]),5),.50,.55)
    p.body(T(hair),.27,depth=.22,soft=1.4);r=p.r
    for q in range(26):
        a=r.rand();xa=-52+a*52;p.put(p.m(T([limb([(xa+16,-44+10*r.rand()+dy),(xa-4,-4+dy),(xa-14+6*r.rand(),70),(xa-22+10*r.rand(),150)] if who!='elsie' else [(xa+22,-50+8*r.rand()),(xa-2,-14),(xa*.6-22,34),(xa*.5-40,120)],[.2,1.,1.1,.2])]),.9),.46 if q%3 else .14,.55)
    if wreath and who!='elsie':
        for i,(a,c) in enumerate([(-60,-14),(-47,-34),(-26,-48),(-2,-54),(21,-48),(35,-33)]):
            for k in range(5):p.body(T([ell(a+7*math.cos(k*1.257+i),c+7*math.sin(k*1.257+i),6.2,4.6,k*1.257+i)]),.88,depth=.10,soft=1.)
            p.put(p.m(T([ell(a,c,3,3)]),.8),.40,.9)
    if who=='elsie':p.body(T([cr([(-50,46),(-66,24),(-94,10),(-116,18),(-118,40),(-104,56),(-76,56)],n=8),cr([(-50,46),(-44,22),(-26,4),(-10,8),(-10,26),(-24,42)],n=8)]),.90,depth=.2)
def fay(p,x,y,u,f=1,a=0.,wing=1.,v=1.,ghost=1.):
    """the paper fairy, sharper than the girl beside her. That is what gives her away"""
    w,b,_=fairy(wing);vv,sp=wingwork(wing);c=np.zeros(2);T=lambda P:[rot(np.stack([f*q[:,0]*u,q[:,1]*u],1),a,c)+[x,y] for q in P];g=ghost
    for q in w:p.put(p.m(T([q]),.5),.80*v,.86*g)
    for c_,s0,s1 in vv:p.put(p.m(T([limb([tuple(c_[0]),tuple(c_[len(c_)//2]),tuple(c_[-1])],[s0*.5,s0*.4,s1*.5])]),.4),.40,.85*g)
    p.put(p.m(T([ell(q[0],q[1],q[2],q[3],q[4]) for q in sp]),.6),.45,.7*g)
    p.put(p.m(T([b[0]]+b[12:]),.5),.84*v,.97*g);p.put(p.m(T([b[11]]),.5),.93*v,.97*g)
    for q in range(-1,4):p.put(p.m(T([limb([(-14+q*13,-440),(-22+q*22,-360),(-34+q*30,-290)],[1.2,1.8,.6])]),.5),.55,.8*g)
    p.put(p.m(T([p6.HAIR]),.5),.24,.95*g);p.put(p.m(T(b[1:6]),.5),.90,.95*g)
    M=p.m(T([b[0]]+b[11:]),.4);e=np.clip(cv2.dilate(M,np.ones((3,3)))-cv2.erode(M,np.ones((3,3))),0,1);p.put(e,.22,.42*g)
def scene(k):
    """1 Frances and a dancer, 2 Elsie and a gnome, 3 a leap, 4 a flower for Elsie, 5 the bower"""
    W_,H_=(1000,712) if k==1 else (720,930);p=Pic(W_,H_,20+k);b=p.n(130)*.6+p.n(52)*.4;p.L=.10+.42*b;p.L=cv2.GaussianBlur(p.L,(0,0),W_*.012);p.leaves(90,-.05,.62,.050,(.16,.34,.50),W_*.010)
    fall=np.exp(-((np.linspace(0,1,W_)[None]-.80)/.10)**2)*np.clip(1-np.linspace(0,1.5,H_)[:,None],0,1);p.put(np.clip(cv2.GaussianBlur(fall.astype(np.float32)*(.5+.8*p.n(20)),(0,0),6),0,1),.72,.55)                              # a little waterfall, out of focus
    if k==1:
        girl(p,'frances',250,250,1.55);p.leaves(130,.74,1.02,.045,(.14,.30,.46),2.2);p.leaves(90,.82,1.06,.050,(.10,.40,.58),1.2);p.leaves(50,.80,.98,.055,(.20,.44,.62),1.0,up=True)
        fay(p,700,618,.50,-1);fay(p,900,650,.36,-1,.10,.8);fay(p,520,672,.31,1,-.08,.9)
    if k==2:
        girl(p,'elsie',250,250,1.65);p.leaves(120,.80,1.04,.055,(.14,.32,.50),1.4);p.leaves(50,.80,1.0,.075,(.22,.46,.64),1.,up=True);G=lambda P:[np.stack([560+q[:,0],760+q[:,1]],1) for q in P]                                           # a gnome with moth wings
        p.put(p.m(G([cr([(10,-150),(60,-250),(120,-260),(110,-190),(70,-140)],n=8),cr([(14,-120),(80,-140),(124,-100),(90,-70),(40,-84)],n=8)]),.6),.74,.85);p.put(p.m(G([cr([(-34,-170),(-6,-190),(26,-168),(34,-110),(40,-40),(-46,-40),(-40,-110)],n=8)]),.5),.40,.97);p.put(p.m(G([limb([(-14,-50),(-20,-10),(-22,40)],[13,10,8]),limb([(16,-50),(26,-12),(18,40)],[13,10,8])]),.5),.82,.97);p.put(p.m(G([cr([(-44,40),(-12,30),(-8,50),(-52,50)],n=6),cr([(-2,40),(28,30),(32,50),(-10,50)],n=6)]),.5),.16,.97)
        p.put(p.m(G([limb([(-24,-154),(-64,-128),(-104,-152)],[11,9,6])]),.5),.40,.97);p.put(p.m(G([ell(-8,-205,29,27),cr([(-34,-206),(-52,-198),(-34,-194)],n=5),cr([(-32,-190),(-26,-140),(-4,-128),(12,-150),(16,-190)],n=6)]),.5),.88,.97);p.put(p.m(G([cr([(-40,-216),(-14,-226),(24,-220),(16,-260),(38,-330),(-2,-292),(-30,-250)],n=8)]),.5),.18,.97);p.put(p.m(G([ell(-20,-208,3,3)]),.4),.15,1.)
    if k==3:
        girl(p,'frances',190,330,1.72,1,-.06);p.leaves(90,.86,1.04,.060,(.14,.32,.50),1.6);fay(p,560,600,.50,-1,.34,1.);p.leaves(40,.86,1.02,.08,(.22,.42,.60),1.,up=True)
    if k==4:
        girl(p,'elsie',520,300,1.6,-1,.05);p.leaves(100,.82,1.04,.060,(.14,.32,.50),1.6);p.leaves(44,.72,1.0,.09,(.22,.46,.64),1.,0,.45,True);fay(p,170,720,.52,1,.05,.92);S=lambda P:P;p.put(p.m([limb([(236,404),(262,360),(258,318)],[2.4,2.,1.6])],.5),.30,.95)
        for q in range(6):p.put(p.m([ell(258+15*math.cos(q*1.047),306+15*math.sin(q*1.047),11,7,q*1.047)],.5),.92,.95)
        p.put(p.m([ell(258,306,6,6)],.5),.40,.95)
    if k==5:
        p.leaves(160,.10,1.04,.085,(.18,.44,.66),2.4,up=True);fay(p,250,640,.52,1,.03,1.,1.02,.62);fay(p,520,560,.46,-1,-.05,.8,1.0,.48);M=p.m([cr([(300,420),(420,360),(520,420),(560,560),(500,700),(380,720),(300,600)],n=8)],26);p.put(M,.80,.42);p.leaves(90,.30,1.04,.110,(.24,.52,.78),1.0,up=True)                 # a sheen in the grass
    L=cv2.GaussianBlur(p.L,(0,0),.7);yy,xx=np.mgrid[-1:1:H_*1j,-1:1:W_*1j];L=np.clip(L*1.10-.02,0,1)*(1-.34*np.clip((xx**2+yy**2)*.62,0,1)**1.6);L=L+(p.r.randn(H_,W_)*.026).astype(np.float32);return np.clip(L,0,1).astype(np.float32)
def write(fn,I,w,h,round_=.0,rough=0.,seed=1,hu=None):
    """I: colors, the whole picture is paper. The 4th channel is the distance to the edge, h in table units"""
    H_,W_=I.shape[:2];M=np.zeros((H_,W_),np.uint8);k=3;cv2.rectangle(M,(k,k),(W_-k-1,H_-k-1),1,-1);r=np.random.RandomState(seed)
    if rough:
        for (cx,cy) in((k,k),(W_-k,k),(k,H_-k),(W_-k,H_-k)):cv2.circle(M,(int(cx+r.randint(-3,4)),int(cy+r.randint(-3,4))),int(rough*W_*(.5+r.rand())),0,-1)
        for _ in range(2):y=r.randint(H_//5,H_*4//5);x=k if r.rand()<.5 else W_-k;cv2.fillPoly(M,[np.array([(x,y),(x+(14 if x==k else -14),y+5),(x,y+11)],np.int32)],0)
    s=H_/h;d=cv2.distanceTransform(M,cv2.DIST_L2,5)-cv2.distanceTransform(1-M,cv2.DIST_L2,5);d=cv2.GaussianBlur(d,(0,0),1.2)/s*936./h*1.;D=((d/60.*.5+.5).clip(0,1)*255);A=np.dstack([I.clip(0,255),D]).astype(np.uint8);open(fn,'wb').write(struct.pack('<3i',W_,H_,4)+A.tobytes())
def hand_(d,xy,t,z,fill,anchor='mm',fam='TeX Gyre Chorus',st='MediumItalic'):d.text(xy,t,font=font(fam,st,z),fill=fill,anchor=anchor)
SIZE={1:(1.00,.744),2:(.78,.974),3:(.78,.974),4:(.78,.974),5:(.78,.974)}
def prints():
    pv=[]
    for k in range(1,6):
        L=scene(k);H_,W_=L.shape;b=int(.052*max(W_,H_));p=Pic(W_+2*b,H_+2*b,60+k);paper=np.float32([240,229,203])*(.955+.05*p.n(60)+.035*p.n(4))[...,None]
        for old in(0,1):
            I=paper.copy();S=sepia(L*(.86 if old else 1.)+(.12 if old else 0.),1.1 if old else 0.);I[b:b+H_,b:b+W_]=S;cv2.rectangle(I,(b-2,b-2),(b+W_+1,b+H_+1),(150,120,84),1)
            yy,xx=np.mgrid[0:I.shape[0],0:I.shape[1]].astype(np.float32);e=np.minimum(np.minimum(xx,I.shape[1]-xx),np.minimum(yy,I.shape[0]-yy))/b
            if old:
                I*=np.float32([.955,.865,.665]);I*=(1-.20*np.exp(-e*1.1)*(.5+p.n(40)))[...,None];r=np.random.RandomState(k)
                for _ in range(3):
                    c=(r.randint(0,I.shape[1]),r.randint(0,I.shape[0]));q=r.randint(40,110);d=np.hypot(xx-c[0],yy-c[1])+18*(p.n(70)-.5);I*=(1-.13*np.exp(-((d-q)/4.5)**2)-.05*(d<q))[...,None]                        # rings and foxing
                fx=(p.n(13)>.93)*cv2.GaussianBlur(p.n(90),(0,0),9);I*=(1-.30*fx)[...,None];x0=r.randint(W_//4,W_*3//4);ln=np.exp(-((xx-x0-(yy-H_/2)*.35)/1.3)**2);I=I*(1-ln[...,None]*.55)+np.float32([236,214,170])*ln[...,None]*.55                                                         # one soft crease
            w,h=SIZE[k];write(f'tex/print{k}{"o" if old else ""}.tex',I,w,h,rough=.012 if old else .0,seed=k)
            if not old:pv.append(I)
        if k==1:                                                              # the big one: glued on a card mount, dated in pencil
            m=int(.075*W_);p2=Pic(W_+2*m,H_+int(2.5*m),77);C_=np.float32([150,132,108])*(.90+.14*p2.n(90)+.07*p2.n(4))[...,None];C_[m:m+H_,m:m+W_]=sepia(L);cv2.rectangle(C_,(m-14,m-14),(m+W_+13,m+H_+13),(206,186,150),3);im=Image.fromarray(C_.clip(0,255).astype(np.uint8));d=ImageDraw.Draw(im);hand_(d,(m+W_*.5,m+H_+m*.82),'Cottingley, July 1917',int(m*.86),(52,42,36));C_=np.array(im).astype(np.float32)
            e=np.minimum.reduce([np.mgrid[0:C_.shape[0],0:C_.shape[1]][1],C_.shape[1]-np.mgrid[0:C_.shape[0],0:C_.shape[1]][1],np.mgrid[0:C_.shape[0],0:C_.shape[1]][0],C_.shape[0]-np.mgrid[0:C_.shape[0],0:C_.shape[1]][0]]);wr=np.clip(1-e/9.,0,1)*np.clip((p2.n(9)*.6+p2.n(30)*.6-.62)*4,0,1);C_=C_*(1-wr[...,None]*.6)+np.float32([214,198,168])*wr[...,None]*.6
            write('tex/bigprint.tex',C_,1.92,1.92*C_.shape[0]/C_.shape[1],rough=.008);pv.append(C_)
            q=Pic(620,620,5);cx,cy=700,618-330;R=150;crop=np.array(Image.fromarray((np.clip(L,0,1)*255).astype(np.uint8)).crop((cx-R,cy-R,cx+R,cy+R)).resize((620,620),Image.BICUBIC)).astype(np.float32)/255;G=sepia(crop);im=Image.fromarray(G.clip(0,255).astype(np.uint8));A=np.array(im);open('tex/lens.tex','wb').write(struct.pack('<3i',620,620,3)+A.tobytes());pv.append(A.astype(np.float32))
        p3=Pic(360,int(360*SIZE[k][1]/SIZE[k][0]),90+k);B=np.float32([206,186,146])*(.90+.12*p3.n(70)+.06*p3.n(4))[...,None];im=Image.fromarray(B.clip(0,255).astype(np.uint8));d=ImageDraw.Draw(im);write(f'tex/plain.tex',np.array(im).astype(np.float32),*SIZE[k],rough=.012,seed=k) if k==3 else None;hand_(d,(180,p3.h*.50),str(k),int(p3.h*.95),(46,38,40),fam='TeX Gyre Pagella',st='Bold');write(f'tex/back{k}.tex',np.array(im).astype(np.float32)[::-1,::-1],*SIZE[k],rough=.012,seed=k)
    return pv
def cloth(w,h,col,seed):
    p=Pic(w,h,seed);y,x=np.mgrid[0:h,0:w].astype(np.float32);t=.5+.25*np.sin(x*1.57+p.n(20)*2)+.25*np.sin(y*1.57+p.n(24)*2);return np.float32(col)*(.82+.20*t+.16*(p.n(80)-.5)+.10*(p.n(6)-.5))[...,None],p
def giftbook():
    w,h=960,1268;I,p=cloth(w,h,(30,78,88),3);im=Image.new('L',(w,h),0);d=ImageDraw.Draw(im)
    for k,z in((58,7),(74,3)):d.rectangle((k,k,w-k,h-k),outline=255,width=z)
    F=lambda z:font('TeX Gyre Schola','Bold',z)
    for t,y,z in(('PRINCESS',210,104),('MARY\u2019S',330,104),('GIFT BOOK',470,122)):d.text((w/2,y),t,font=F(z),fill=255,anchor='mm')
    d.line((250,566,w-250,566),fill=255,width=5);gold=np.array(im).astype(np.float32)/255
    P=lambda L:[np.stack([w/2+q[:,0],880+q[:,1]],1) for q in L];ring=[];lv=[];ct=[]                                         # a ring of daisies, ours
    for k in range(11):
        a=k*2*math.pi/11;c=np.array([math.cos(a)*205,math.sin(a)*205])
        for j in range(9):b=j*2*math.pi/9+k;ring.append(ell(c[0]+25*math.cos(b),c[1]+25*math.sin(b),17,7.5,b))
        ct.append(ell(c[0],c[1],11,11));a+=math.pi/11;c=np.array([math.cos(a)*205,math.sin(a)*205]);lv+=[ell(c[0]+10*s*math.cos(a),c[1]+10*s*math.sin(a),22,8,a+s*.9) for s in(-1,1)]
    m=lambda L:p.m(P(L),.7)[...,None];I=I*(1-m(lv))+np.float32([120,150,84])*m(lv);I=I*(1-m(ring))+np.float32([240,230,206])*m(ring);I=I*(1-m(ct))+np.float32([214,152,52])*m(ct)
    w_,b_,_=fairy();s=.34;f=[np.stack([w/2+18+q[:,0]*s,1040+q[:,1]*s],1) for q in w_+b_];M=p.m(f,.6)[...,None];gold=np.maximum(gold,M[...,0]);wear=(p.n(9)*.6+p.n(3)*.4>.22);g=(gold*wear)[...,None];I=I*(1-g)+np.float32([226,176,92])*(.80+.35*p.n(30))[...,None]*g
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32);e=np.minimum(np.minimum(xx,w-xx),np.minimum(yy,h-yy));wr=np.clip(1-e/26,0,1)*np.clip((p.n(22)*.6+p.n(7)*.4-.42)*5,0,1);co=np.clip(1-np.hypot(np.minimum(xx,w-xx),np.minimum(yy,h-yy))/70,0,1);wr=np.maximum(wr,(co*1.6*p.n(12)).clip(0,1));I=I*(1-wr[...,None]*.8)+np.float32([176,150,112])*wr[...,None]*.8;p.save=None
    A=np.dstack([I.clip(0,255),(gold*255)]).astype(np.uint8);open('tex/gift.tex','wb').write(struct.pack('<3i',w,h,4)+A.tobytes())
    # the page she came from, and the page that carries his story
    W2,H2=900,1190;p=Pic(W2,H2,8);pg=np.float32([240,228,198])*(.95+.05*p.n(120)+.03*p.n(4))[...,None]
    a=p.m([np.array([(80,84),(W2-80,84),(W2-80,960),(80,960)],float)],1.)[...,None];sky=np.float32([196,206,178])*(1-.25*np.linspace(0,1,H2)[:,None,None])*(.92+.16*p.n(90))[...,None];J=pg*(1-a)+sky*a
    q=Pic(W2,H2,9);q.L[:]=0
    for v,n,y0,y1,l in(((116,140,92),60,.10,.42,.10),((86,116,70),70,.16,.5,.09)):
        q.L[:]=0;q.leaves(n,y0,y1,l,(1,1,1),1.2);J=J*(1-(q.L[...,None]*a*.55))+np.float32(v)*(q.L[...,None]*a*.55)
    g=p.m([cr([(70,770),(200,740),(420,762),(640,736),(840,770),(840,980),(70,980)],n=8)],1.)[...,None]*a;J=J*(1-g)+np.float32([104,134,70])*(.8+.4*p.n(26))[...,None]*g
    if not os.path.exists('tex/fairy.tex'):p6.paperfairy()
    b=open('tex/fairy.tex','rb').read();fw,fh,_=struct.unpack('<3i',b[:12]);T=np.frombuffer(b[12:],np.uint8).reshape(fh,fw,4)
    def stick(J,cx,foot,hh,flip,turn=0.):
        k=hh/fh;t=cv2.resize(T,None,fx=k,fy=k,interpolation=cv2.INTER_AREA).astype(np.float32);t=t[:,::-1] if flip else t;t[...,3]=np.clip((t[...,3]-140)/14,0,1)
        if turn:M_=cv2.getRotationMatrix2D((t.shape[1]/2,t.shape[0]*.95),math.degrees(turn),1);t=cv2.warpAffine(t,M_,(t.shape[1],t.shape[0]))
        y0=int(foot-hh*.975);x0=int(cx-t.shape[1]/2);r=J[y0:y0+t.shape[0],x0:x0+t.shape[1]];m_=t[...,3:];r[:]=r*(1-m_)+t[...,:3]*m_;return J
    J=stick(J,250,866,470,True,.06);J=stick(J,680,872,450,False,-.05);J=stick(J,466,930,640,False)
    q.L[:]=0;q.leaves(130,.76,.82,.07,(1,1,1),.8,.09,.91,True);J=J*(1-q.L[...,None]*a*.85)+np.float32([70,104,46])*q.L[...,None]*a*.85;cv2.rectangle(J,(80,84),(W2-80,960),(96,78,56),3)
    im=Image.fromarray(J.clip(0,255).astype(np.uint8));d=ImageDraw.Draw(im);d.text((W2/2,1030),'A SPELL FOR A FAIRY',font=font('TeX Gyre Schola','Regular',44),fill=(58,42,34),anchor='mm');A=np.array(im);open('tex/page1.tex','wb').write(struct.pack('<3i',W2,H2,3)+A.tobytes());p1=A
    im=Image.fromarray(pg.clip(0,255).astype(np.uint8));d=ImageDraw.Draw(im);d.text((W2/2,190),'BIMBASHI JOYCE',font=font('TeX Gyre Schola','Bold',84),fill=(44,30,26),anchor='mm');d.line((330,262,570,262),fill=(44,30,26),width=4);d.text((W2/2,330),'A. CONAN DOYLE',font=font('TeX Gyre Schola','Regular',58),fill=(150,40,30),anchor='mm');r=np.random.RandomState(4)
    for i in range(19):
        x=112 if i>2 else 250;y=450+i*34;e=W2-112 if i!=18 else 520
        while x<e:l=min(r.randint(16,86),e-x);d.rectangle((x,y,x+l,y+9),fill=(118,98,84));x+=l+13
    d.rectangle((112,442,228,540),outline=(150,40,30),width=4);d.text((170,492),'I',font=font('TeX Gyre Schola','Bold',96),fill=(150,40,30),anchor='mm');A=np.array(im);open('tex/page2.tex','wb').write(struct.pack('<3i',W2,H2,3)+A.tobytes());return [I,p1,A]
def spines():
    for i,(t,z) in enumerate((('NURSERY RHYMES',92),('FABLES',100),('BIRDS AND BEASTS',84))):
        im=Image.new('L',(1100,190),0);d=ImageDraw.Draw(im);d.text((550,96),t,font=font('TeX Gyre Schola','Bold',z),fill=255,anchor='mm')
        for x in(40,58,1042,1060):d.line((x,0,x,190),fill=255,width=6)
        a=np.array(im).astype(np.float32);n=cv2.resize(np.random.RandomState(i).rand(24,130).astype(np.float32),(1100,190));a*=(n>.16);open(f'tex/spine{i}.tex','wb').write(struct.pack('<3i',1100,190,1)+cv2.GaussianBlur(a,(0,0),.8).astype(np.uint8).tobytes())
    im=Image.new('L',(620,220),0);d=ImageDraw.Draw(im);d.rectangle((10,10,609,209),outline=255,width=5);d.text((310,78),'QUARTER PLATE',font=font('TeX Gyre Adventor','Bold',62),fill=255,anchor='mm');d.text((310,156),'No. 1',font=font('TeX Gyre Schola','Italic',62),fill=255,anchor='mm');open('tex/plate.tex','wb').write(struct.pack('<3i',620,220,1)+cv2.GaussianBlur(np.array(im),(0,0),.8).tobytes())
def tracing():
    """a sheet with the fairy copied in pencil, twice, and the start of a third"""
    W_,H_=900,1080;p=Pic(W_,H_,12);I=np.float32([236,228,206])*(.93+.07*p.n(100)+.04*p.n(4))[...,None];w,b,_=fairy();vv,_s=wingwork()
    for cx,f,s,fl,a in((300,560,.56,1,.95),(660,1010,.50,-1,.85),(250,1030,.42,1,.45)):
        T=lambda P,o=0:[np.stack([cx+fl*q[:,0]*s+o,f+q[:,1]*s-o],1) for q in P];L=[]
        for q in w+[b[0]]+b[11:]:
            for o in(0,2):M=np.zeros((H_,W_),np.uint8);cv2.polylines(M,[np.round(T([q],o)[0]*16).astype(np.int32)],True,255,2,cv2.LINE_AA,4);L.append(M*(1. if o==0 else .45))
        for c,a0,a1 in vv:M=np.zeros((H_,W_),np.uint8);cv2.polylines(M,[np.round(T([c])[0]*16).astype(np.int32)],False,255,1,cv2.LINE_AA,4);L.append(M*.8)
        M=(np.max(L,0)/255*a*(.5+.7*p.n(18))).clip(0,1)[...,None]*.85;I=I*(1-M)+np.float32([66,62,68])*M
    write('tex/trace.tex',I,1.25,1.5,rough=.01);return I
def envelope():
    """addressed in ink, stamped, a bit grubby. The stamp is ours"""
    W_,H_=1100,652;p=Pic(W_,H_,31);I=np.float32([222,203,162])*(.92+.09*p.n(90)+.05*p.n(4))[...,None];im=Image.fromarray(I.clip(0,255).astype(np.uint8));d=ImageDraw.Draw(im)
    for a,b in(((8,8),(550,-160)),((1092,8),(550,-160))):d.line((*a,*b),fill=(196,174,132),width=3)
    ink=(38,40,66);F=lambda z:font('TeX Gyre Chorus','MediumItalic',z)
    for t,x,y,z in(('Miss Elsie Wright',150,300,104),('Cottingley',260,410,96),('Yorkshire',390,520,96)):d.text((x,y),t,font=F(z),fill=ink,anchor='lm')
    d.rectangle((880,48,1048,250),fill=(150,40,34));d.rectangle((892,60,1036,238),outline=(232,206,170),width=4);d.text((964,132),'1',font=font('TeX Gyre Schola','Bold',112),fill=(238,216,180),anchor='mm');d.text((964,212),'PENNY',font=font('TeX Gyre Schola','Bold',30),fill=(238,216,180),anchor='mm')
    A=np.array(im).astype(np.float32)
    M=np.zeros((H_,W_),np.uint8);cv2.circle(M,(820,150),88,255,5,cv2.LINE_AA);cv2.circle(M,(820,150),62,255,3,cv2.LINE_AA)
    for k in range(5):cv2.polylines(M,[np.stack([np.linspace(900,1080,40),92+k*30+7*np.sin(np.linspace(0,9,40))],1).astype(np.int32)],False,255,5,cv2.LINE_AA)
    m=Image.fromarray(M);dd=ImageDraw.Draw(m);dd.text((820,150),'1920',font=font('TeX Gyre Heros','Bold',40),fill=255,anchor='mm');M=np.array(m).astype(np.float32)/255*(p.n(5)*.6+.45);A=A*(1-M[...,None]*.8)+np.float32([40,34,38])*M[...,None]*.8
    write('tex/envelope.tex',A,1.62,.96,rough=.012,seed=4);return A
def leaves_():
    W2,H2=900,1190;p=Pic(W2,H2,18);pg=np.float32([236,222,190])*(.95+.05*p.n(120)+.03*p.n(4))[...,None];im=Image.fromarray(pg.clip(0,255).astype(np.uint8));d=ImageDraw.Draw(im);r=np.random.RandomState(9)
    for i in range(27):
        x=112;y=170+i*34;e=W2-112 if i%9!=8 else 420
        while x<e:l=min(r.randint(16,86),e-x);d.rectangle((x,y,x+l,y+9),fill=(118,98,84));x+=l+13
    A=np.array(im);open('tex/verso.tex','wb').write(struct.pack('<3i',W2,H2,3)+A.tobytes())
    I=np.float32([196,178,132])*(.94+.06*p.n(100)+.03*p.n(4))[...,None]                                     # endpaper: small daisies in rows, and a child's name plate
    P=[];C=[]
    for a in range(9):
        for b in range(12):
            c=np.array([50+a*100+(50 if b%2 else 0),50+b*100]);P+=[ell(c[0]+14*math.cos(k*1.047),c[1]+14*math.sin(k*1.047),9,5,k*1.047) for k in range(6)];C.append(ell(c[0],c[1],6,6))
    m=p.m(P,.7)[...,None];I=I*(1-m)+np.float32([232,220,188])*m;m=p.m(C,.7)[...,None];I=I*(1-m)+np.float32([150,96,52])*m;im=Image.fromarray(I.clip(0,255).astype(np.uint8));d=ImageDraw.Draw(im);d.rectangle((190,330,710,640),fill=(238,226,196),outline=(96,70,48),width=6);d.text((450,410),'THIS BOOK BELONGS TO',font=font('TeX Gyre Schola','Bold',34),fill=(96,70,48),anchor='mm');d.line((250,560,650,560),fill=(96,70,48),width=4);A=np.array(im);open('tex/endpaper.tex','wb').write(struct.pack('<3i',W2,H2,3)+A.tobytes())
if __name__=='__main__':
    os.makedirs('out',exist_ok=True);pv=prints();g=giftbook();spines();t=tracing();envelope();leaves_();f=lambda a,h=620:cv2.resize(np.asarray(a).clip(0,255).astype(np.uint8),(int(a.shape[1]*h/a.shape[0]),h),interpolation=cv2.INTER_AREA)
    cv2.imwrite('out/_p1.png',np.hstack([f(a,520) for a in pv])[...,::-1]);cv2.imwrite('out/_p2.png',np.hstack([f(a,900) for a in g+[t]])[...,::-1])

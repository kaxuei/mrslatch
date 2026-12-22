"""Printed things for episode 6: the paper fairy (color plus a cut line the renderer can follow)."""
import numpy as np,cv2,struct,os,math
from figs import cr,limb,ell,rot
S=2.2;X0,X1,Y0,Y1=-330,330,-912,24;W,H=int((X1-X0)*S),int((Y1-Y0)*S);RANGE=60.
def fairy(wing=1.):
    """dancing and piping, on one toe. Feet at y=0, up is negative. Returns wings, body, wing veins"""
    h=[cr([(6,-690),(26,-684),(39,-668),(42,-650),(41,-640),(47,-629),(53,-621),(50,-615),(44,-613),(46,-607),(43,-603),(45,-598),(39,-592),(38,-582),(28,-577),(16,-577),(10,-566),(12,-545),(-14,-545),(-12,-566),(-22,-568),(-36,-562),(-54,-566),(-64,-579),(-59,-590),(-52,-596),(-60,-608),(-65,-627),(-59,-648),(-50,-669),(-26,-688)],n=8)]
    rose=lambda x,y,r,t:(lambda a:np.stack([x+r*(.72+.42*abs(np.cos(2.5*a))**.6)*np.cos(a+t),y+r*(.72+.42*abs(np.cos(2.5*a))**.6)*np.sin(a+t)],1))(np.linspace(0,2*np.pi,50,endpoint=False))   # five round petals
    h+=[rose(-44+q*21,-694+(q-2)**2*5.0,13.2-abs(q-2)*1.1,.3+q*.7) for q in range(5)]
    h+=[limb([(-41+q*20,-694+(q-2)**2*4.6),(-42+q*20.6,-707+(q-2)**2*4.9),(-45+q*22.4,-719+(q-2)**2*5.6)],[4.6,4.2,.8]) for q in range(5)]                   # a leaf standing up behind each flower
    b=[cr([(-16,-556),(14,-556),(34,-540),(44,-520),(40,-490),(33,-462),(30,-440),(44,-405),(66,-360),(92,-318),(104,-290),(80,-300),(72,-262),(52,-290),(36,-244),(16,-284),(-6,-240),(-24,-284),(-52,-250),(-58,-292),(-88,-276),(-80,-318),(-60,-366),(-44,-410),(-34,-444),(-36,-476),(-42,-510),(-36,-538)],n=8)]
    b+=[limb([(24,-530),(68,-513),(104,-545),(88,-590)],[16,13.5,11.5,11,8.5,6]),limb([(10,-528),(54,-494),(108,-528),(119,-582)],[16,13.5,11.5,11,8.5,6])]
    b+=[limb([(50,-606),(110,-586),(176,-560)],[4.5,5.5,7]),limb([(50,-608),(116,-606),(186,-600)],[4.5,5.5,7]),ell(86,-598,11,9,.3),ell(120,-592,11,9,.3)]
    b+=[limb([(8,-300),(15,-212),(9,-140),(11,-52)],[27,23.5,18.5,17,18.5,16,11,8.6]),cr([(2,-58),(20,-58),(23,-40),(28,-22),(35,-7),(35,1),(26,3),(17,-6),(8,-22),(2,-40)],n=8)]
    b+=[cr([(6,-300),(3,-250),(-4,-200),(-14,-172),(-32,-160),(-54,-163),(-84,-173),(-116,-187),(-146,-199),(-172,-206),(-170,-220),(-142,-220),(-112,-221),(-82,-220),(-62,-218),(-51,-230),(-49,-262),(-50,-300)],n=8),ell(-104,-203,9,8),cr([(-162,-222),(-180,-226),(-202,-240),(-222,-259),(-232,-266),(-231,-255),(-216,-232),(-200,-214),(-184,-204),(-164,-203)],n=8)]
    b+=[limb([(79+q*7.6,-594),(81+q*7.6,-607),(78+q*7.4,-614.5+q*.5)],[4.0,3.7,2.9]) for q in range(3)]+[limb([(112+q*7.6,-588),(115+q*7.8,-601),(111+q*7.6,-609+q*.6)],[4.0,3.7,2.9]) for q in range(3)]                       # fingers closed over the pipes
    w=[cr([(-18,-524),(-66,-640),(-112,-748),(-176,-846),(-236,-884),(-268,-858),(-262,-806),(-292,-778),(-280,-732),(-304,-696),(-276,-652),(-272,-618),(-222,-590),(-150,-556),(-80,-520)],n=9),
       cr([(-24,-500),(-110,-510),(-206,-506),(-280,-474),(-304,-420),(-278,-392),(-268,-350),(-226,-344),(-200,-310),(-150,-326),(-100,-372),(-64,-420),(-34,-466)],n=9)]
    w=[np.stack([-10+(p[:,0]+10)*wing,p[:,1]],1) for p in w]
    v=[limb([(-40,-540),(-130,-700),(-222,-842)],[4,3.5,1.5]),limb([(-40,-530),(-160,-640),(-268,-712)],[4,3.5,1.5]),limb([(-42,-494),(-160,-462),(-276,-432)],[4,3.5,1.5]),limb([(-42,-480),(-130,-400),(-206,-342)],[4,3.5,1.5])]
    return w,h+b,v
def bz(a,b,c,n=14):t=np.linspace(0,1,n)[:,None];return (1-t)**2*np.array(a,float)+2*t*(1-t)*np.array(b,float)+t*t*np.array(c,float)
def wingwork(wing=1.):
    """the same veins and spots go on the paper and in its shadow. veins: (points, width root, width tip); spots: (x y rx ry turn)"""
    V=[];U=(-26,-522);D=(-32,-492)
    up=[(-196,-868),(-250,-868),(-268,-818),(-284,-772),(-300,-704),(-272,-630),(-196,-578)];dn=[(-196,-506),(-288,-466),(-300,-414),(-270,-368),(-226,-344),(-196,-312),(-128,-346)]
    for R0,E,bend in((U,up,.10),(D,dn,-.10)):
        T=[]
        for i,e in enumerate(E):
            m=((R0[0]+e[0])/2+(e[1]-R0[1])*bend*(1-i/3),(R0[1]+e[1])/2-(e[0]-R0[0])*bend*(1-i/3));c=bz(R0,m,e);V.append((c,4.6,1.3));T.append(c)
        for i in range(len(T)-1):                                              # forks near the edge, and little bridges between the veins
            a,b=T[i],T[i+1];g=(a[-1]+b[-1])/2*1.;k=9;g=g+(g-np.array(R0))*.005
            V.append((bz(a[k-1],(a[-2]+g)/2,g*.985+np.array(R0)*.015),2.4,1.0));V.append((bz(b[k-2],(b[-2]+g)/2,g*.94+np.array(R0)*.06),2.0,.9))
            for q in((3,4),(6,6)) if i%2 else ((5,4),(8,9)):V.append((bz(a[q[0]],(a[q[0]]+b[q[1]])/2+np.array([-4,-5]),b[q[1]],7),1.7,1.3))
    P=[(-208,-790,18,25,.5),(-238,-712,15,21,.9),(-150,-692,11,16,.6),(-226,-642,9,12,.9),(-236,-428,21,18,.2),(-200,-366,13,12,.3),(-160,-468,10,9,0),(-262,-390,8,9,0)]
    f=lambda x:-10+(np.asarray(x,float)+10)*wing
    return [(np.stack([f(c[:,0]),c[:,1]],1),a,b) for c,a,b in V],[(f(x),y,rx*max(.05,abs(wing)),ry,t) for x,y,rx,ry,t in P]
HAIR=cr([(0,-694),(24,-688),(36,-668),(24,-664),(6,-650),(4,-620),(-4,-590),(-12,-568),(-22,-568),(-36,-562),(-54,-566),(-64,-579),(-59,-590),(-52,-596),(-60,-608),(-65,-627),(-59,-648),(-50,-669),(-26,-688)],n=8)
def px(p):return np.round(np.stack([(p[:,0]-X0)*S,(p[:,1]-Y0)*S],1)*16).astype(np.int32)
def mk(P):
    M=np.zeros((H,W),np.uint8)
    for p in P:cv2.fillPoly(M,[px(np.asarray(p,float))],255,cv2.LINE_AA,4)
    return M.astype(np.float32)/255
def noise(sc,seed):
    r=np.random.RandomState(seed);a=r.rand(max(2,int(H/sc)),max(2,int(W/sc))).astype(np.float32);return cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC)
def wash(I,P,col,seed,edge=.30,grad=0.):
    """watercolor: uneven, darker where the paint pooled at the edge"""
    M=mk(P);inn=cv2.GaussianBlur(M,(0,0),7*S/2);pool=(1-((inn-.5)*2).clip(0,1))*edge;n=(noise(46,seed)-.5)*.34+(noise(14,seed+1)-.5)*.16;yy=np.linspace(0,1,H)[:,None];a=(M*(.80+n+pool)).clip(0,1)[...,None]
    c=np.array(col,np.float32)*(1+grad*(yy-.5))[...,None];return I*(1-a)+I*(c/255)*a
def ink(I,P,w=1.7,col=(58,40,34),seed=3,fill=False):
    """pen line round the whole group (fill: the shape itself is the pen stroke)"""
    M=mk(P);L=(M*255).astype(np.uint8) if fill else np.zeros((H,W),np.uint8)
    if not fill:
        cs,_=cv2.findContours((M>.5).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);cv2.drawContours(L,[cv2.approxPolyDP(k,1.2,True) for k in cs],-1,255,max(1,int(w*S*.8)),cv2.LINE_AA);L=cv2.GaussianBlur(L,(0,0),.7)
    a=(L.astype(np.float32)/255*(.62+.55*noise(20,seed))).clip(0,1)[...,None];return I*(1-a)+np.array(col,np.float32)*a
def paperfairy():
    w,b,v=fairy();I=np.full((H,W,3),(244,236,216),np.float32);I*=(.965+.06*noise(5,1)+.03*noise(2,2))[...,None];paper=I.copy();SKIN=(240,200,170)
    def lay(I,P,col,seed,edge=.3,grad=0.,w=1.6,line=True):
        a=mk(P)[...,None];I=I*(1-a)+paper*a;I=wash(I,P,col,seed,edge,grad);return ink(I,P,w) if line else I
    head,crown,skirt,armA,armB,p1,p2,h1,h2,leg,foot,th,sh,ft=b[0],b[1:11],b[11],b[12],b[13],b[14],b[15],b[16],b[17],b[18],b[19],b[20],b[21],b[22]
    I=lay(I,[w[0]],(236,206,122),5,.45,-.3,1.9);I=lay(I,[w[1]],(230,196,112),6,.45,-.3,1.9)
    vv,sp=wingwork();E=[ell(x,y,a,b,t) for x,y,a,b,t in sp];edge=mk(w)-mk([np.array([-30,-515])+(p-np.array([-30,-515]))*.90 for p in w]);edge=cv2.GaussianBlur(edge.clip(0,1),(0,0),9)
    ro=(edge*(.55+.5*noise(60,71)))[...,None]*mk(w)[...,None];I=I*(1-ro*.80)+I*(np.array((214,112,82),np.float32)/255)*ro*.80                                          # rose edge bleeding into the yellow
    root=np.exp(-(((np.linspace(X0,X1,W)[None]+30)/95)**2+((np.linspace(Y0,Y1,H)[:,None]+512)/75)**2))[...,None]*mk(w)[...,None];I=I*(1-root*.45)+I*(np.array((150,170,120),np.float32)/255)*root*.45
    I=wash(I,E,(186,74,52),8,.55);I=wash(I,[ell(x,y,a*.55,b*.55,t) for x,y,a,b,t in sp],(70,60,84),9,.6);I=ink(I,[ell(x-a*.22,y-b*.28,a*.17,b*.17) for x,y,a,b,t in sp],fill=True,col=(250,238,214));I=ink(I,E,.9,(112,52,42))
    I=ink(I,[limb([tuple(c[0]),tuple(c[len(c)//2]),tuple(c[-1])],[a*.36,(a+b)*.18,b*.36]) if len(c)<8 else limb([tuple(c[k]) for k in(0,4,9,len(c)-1)],[a*.40,a*.34,(a+b)*.17,b*.30]) for c,a,b in vv],fill=True,col=(112,66,46))
    I=lay(I,[th,sh,ft],(226,184,152),11,.3);I=lay(I,[leg,foot],SKIN,12,.28)
    I=ink(I,[limb([(-2,-60),(10,-66),(22,-60)],[1.4,1.8,1.4]),limb([(-163,-214),(-169,-206),(-163,-196)],[1.2,1.6,1.2])],fill=True)
    I=lay(I,[armB],(226,184,152),13,.3,w=1.4);I=lay(I,[skirt],(96,150,140),14,.55,.5,1.9)
    I=ink(I,[limb([(-14+q*13,-440),(-22+q*22,-360),(-34+q*30,-290)],[1.0,1.5,.5]) for q in range(-1,4)],fill=True,col=(40,82,80));I=wash(I,[cr([(-70+q*34,-372),(-52+q*34,-330),(-60+q*34,-286),(-76+q*34,-322)],n=6) for q in range(5)],(60,112,116),41,.4)
    I=ink(I,[ell(-88+q*13.4,-300+18*abs(np.sin(q*1.57))+7*np.cos(q),3.1,3.1) for q in range(15)],fill=True,col=(246,240,222));I=ink(I,[limb([(-30+q*10,-552+3*abs(q-3)),(-26+q*10,-536+3*abs(q-3)),(-21+q*10,-552+3*abs(q-3))],[1.2,1.5,1.2]) for q in range(7)],fill=True,col=(248,240,222))
    I=lay(I,[limb([(-35,-448),(31,-446)],[7,7]),cr([(-34,-452),(-58,-470),(-62,-446),(-38,-442)],n=6),limb([(-38,-446),(-56,-414),(-50,-392)],[4,4,2.5])],(196,86,70),15,.3,w=1.0)
    I=lay(I,[head],SKIN,10,.22,w=1.4);I=lay(I,[skirt*[1,0]+np.minimum(skirt*[0,1],[0,-470])*[1,1]],(96,150,140),14,.2,.5,.1,False) if 0 else I
    I=lay(I,[p1],(150,98,56),16,.4,w=1.1);I=lay(I,[armA],SKIN,17,.28,w=1.4);I=lay(I,[p2],(162,108,62),18,.4,w=1.1);I=lay(I,[h1],SKIN,19,.2,w=1.1);I=lay(I,[h2],SKIN,20,.2,w=1.1)
    for f_ in b[23:]:I=lay(I,[f_],SKIN,31,.25,w=.9)
    I=lay(I,[HAIR],(112,58,34),21,.6,w=1.5);I=ink(I,[limb([(-44+q*7.4,-680+abs(q-4)*2.4),(-50+q*6.6+4*np.sin(q),-632),(-48+q*4.6,-586+3*np.sin(q*2))],[.5,1.15,.5]) for q in range(10)],fill=True,col=(56,26,20));I=ink(I,[limb([(-34+q*11,-672+q*2),(-38+q*10,-640),(-40+q*9,-612)],[.4,.9,.4]) for q in range(5)],fill=True,col=(196,128,78))
    I=ink(I,[limb([(23,-641),(30,-638),(37,-641)],[.8,1.9,.6]),limb([(22,-655),(30,-660),(38,-656)],[.6,1.4,.5])],fill=True);I=wash(I,[ell(25,-616,9,7)],(232,140,122),22,.0)
    for q in range(5):I=lay(I,[b[6+q]],(104,146,92),23+q,.4,w=.9)
    for q in(0,4,1,3,2):I=lay(I,[b[1+q]],(222,106,100),23+q,.4,w=1.0);x_,y_=b[1+q].mean(0);I=wash(I,[ell(x_,y_,3.6,3.6)],(236,190,96),40+q,.5)
    M=(mk(w+b)>.5).astype(np.uint8);M=cv2.morphologyEx(cv2.dilate(M,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(13*S),)*2)),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(9*S),)*2))        # the scissors left a thin white margin
    d=cv2.distanceTransform(M,cv2.DIST_L2,5)-cv2.distanceTransform(1-M,cv2.DIST_L2,5);d=cv2.GaussianBlur(d,(0,0),2.2)/S;D=((d/RANGE*.5+.5).clip(0,1)*255)
    A=np.dstack([I.clip(0,255),D]).astype(np.uint8);os.makedirs('tex',exist_ok=True);open('tex/fairy.tex','wb').write(struct.pack('<3i',W,H,4)+A.tobytes())
    q=np.where(D[...,None]>127,I,200).clip(0,255).astype(np.uint8);return q
def enc(M,I,fn,hu,s):
    """pack a color picture with the distance to its cut line, hu = height in drawing units"""
    d=cv2.distanceTransform(M,cv2.DIST_L2,5)-cv2.distanceTransform(1-M,cv2.DIST_L2,5);d=cv2.GaussianBlur(d,(0,0),1.6)/s*936./hu;D=((d/RANGE*.5+.5).clip(0,1)*255);A=np.dstack([I.clip(0,255),D]).astype(np.uint8);open(fn,'wb').write(struct.pack('<3i',A.shape[1],A.shape[0],4)+A.tobytes());return D
def sheet():
    """the drawing paper she came out of: her hole, a second fairy only half painted, brush tests and pencil marks. 1.50 by 1.846, she was 1.66 tall there"""
    global W,H,X0,X1,Y0,Y1
    o=(W,H,X0,X1,Y0,Y1);U=936/1.66;ww,hh=1.50*U,1.846*U;X0,Y0=-405,-958;X1,Y1=X0+ww,Y0+hh;W,H=int(ww*S*.8),int(hh*S*.8);s_=S*.8;P=lambda p:np.round(np.stack([(p[:,0]-X0)*s_,(p[:,1]-Y0)*s_],1)*16).astype(np.int32)
    def m(L,wd=0):
        M=np.zeros((H,W),np.uint8)
        for p in L:cv2.fillPoly(M,[P(np.asarray(p,float))],255,cv2.LINE_AA,4) if not wd else cv2.polylines(M,[P(np.asarray(p,float))],wd!=1.01,255,max(1,int(round(wd))),cv2.LINE_AA,4)
        return M.astype(np.float32)/255
    w_,b,v=fairy();I=np.full((H,W,3),(238,229,206),np.float32)*(.955+.06*noise(5,1)+.05*noise(120,4)+.03*noise(2,2))[...,None]
    hole=(m(w_+b)>.5).astype(np.uint8);hole=cv2.dilate(hole,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(12*s_),)*2));full=np.ones((H,W),np.uint8);r=np.random.RandomState(4);full[:3]=full[-3:]=0;full[:,:3]=full[:,-3:]=0
    k=np.array([(X0+.0*ww,Y1-60),(X0+70,Y1-20),(X0+130,Y1+9),(X0-9,Y1+9)],float);cv2.fillPoly(full,[P(k)],0,cv2.LINE_8,4)                                                 # a corner already snipped
    cutl=np.zeros((H,W),np.float32);g=cv2.GaussianBlur(cv2.dilate(hole,np.ones((3,3),np.uint8)).astype(np.float32),(0,0),4)-hole;I*=(1-.14*g.clip(0,1))[...,None]
    # what is left of the first drawing's guide lines
    pen=lambda L,a,wd=1.01:np.maximum(0,m(L,wd))*a*(.55+.6*noise(9,31));G=pen([np.array([(-10,-945),(-6,52)]),np.array([(-330,-524),(330,-530)]),np.array([(-300,-300),(320,-296)]),np.array([(-240,-884),(200,-560)])],.30)
    # the second fairy, smaller, turned round, drawn in pencil and started in paint
    q=lambda L:[np.stack([262-(p[:,0]+10)*.52,-60+(p[:,1]+40)*.52-250*0],1) for p in L];w2,b2,_=fairy(.92);A=q(w2);B=q(b2);sh=lambda L:[p+np.array([2.5,-2.]) for p in L]
    clear=1-cv2.dilate(hole,np.ones((25,25),np.uint8)).astype(np.float32);clear=cv2.GaussianBlur(clear,(0,0),2)
    wa=m([A[0]])*(.45+.35*noise(40,8))*clear;I=I*(1-wa[...,None]*.75)+I*(np.array((236,190,96),np.float32)/255)*wa[...,None]*.75;G=np.maximum(G,(pen(A+B,.72)+pen(sh(A)+sh(B),.30)+pen([c for c,_,_ in [(q([c])[0],0,0) for c,_,_ in wingwork(.92)[0][:14]]],.42))*clear)
    for i,(c,x,y) in enumerate((((236,196,96),-352,-420),((196,86,70),-356,-352),((96,150,140),-348,-286),((112,58,34),-354,-226),((186,74,52),-350,-168))):                       # brush tests down the margin
        t=m([limb([(x-24,y),(x,y-5+3*(i%2)),(x+30,y+3)],[13,15,9])])*(.55+.5*noise(16,40+i))*clear;I=I*(1-t[...,None])+I*(np.array(c,np.float32)/255)*t[...,None]
    for x,y,a in((150,-880,30),(210,-846,11),(-370,-80,16),(330,-560,9)):t=m([ell(x,y,a,a*.9)]);t=(t*.18+(t-cv2.erode(t,np.ones((7,7),np.uint8))).clip(0,1)*.45)*clear;I=I*(1-t[...,None]*.6)+I*(np.array((120,150,140),np.float32)/255)*t[...,None]*.6
    I=I*(1-G[...,None]*.80)+np.array((70,66,70),np.float32)*G[...,None]*.80
    M=full*(1-hole);D=enc(M,I,'tex/sheet.tex',hh,s_);pv=np.where(D[...,None]>127,I,90).clip(0,255).astype(np.uint8);W,H,X0,X1,Y0,Y1=o;return pv
def stamp():
    """pressed into the pot while the clay was wet (a made-up maker)"""
    from PIL import Image,ImageDraw
    from tex import font
    w,h=640,320;im=Image.new('L',(w,h),0);d=ImageDraw.Draw(im);d.ellipse((14,10,w-14,h-10),outline=255,width=11);d.ellipse((38,32,w-38,h-32),outline=255,width=4)
    for t,y,z in(('LATCH & SON',118,72),('POTTERS',204,50)):d.text((w/2,y),t,font=font('TeX Gyre Adventor','Bold',z),fill=255,anchor='mm')
    a=cv2.GaussianBlur(np.array(im),(0,0),2.4);a=(a*(.55+.6*cv2.resize(np.random.RandomState(3).rand(20,40).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC))).clip(0,255).astype(np.uint8);open('tex/stamp.tex','wb').write(struct.pack('<3i',w,h,1)+a.tobytes())
if __name__=='__main__':
    os.makedirs('out',exist_ok=True);cv2.imwrite('out/_fairy.png',paperfairy()[...,::-1]);cv2.imwrite('out/_sheet.png',sheet()[...,::-1]);stamp();print(W,H)

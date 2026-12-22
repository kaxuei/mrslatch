"""Printed things for episode 6: the paper fairy (color plus a cut line the renderer can follow)."""
import numpy as np,cv2,struct,os,math
from figs import cr,limb,ell,rot
S=2.2;X0,X1,Y0,Y1=-330,330,-912,24;W,H=int((X1-X0)*S),int((Y1-Y0)*S);RANGE=60.
def fairy(wing=1.):
    """dancing and piping, on one toe. Feet at y=0, up is negative. Returns wings, body, wing veins"""
    h=[cr([(6,-690),(26,-684),(39,-668),(42,-650),(41,-640),(47,-629),(53,-621),(50,-615),(44,-613),(46,-607),(43,-603),(45,-598),(39,-592),(38,-582),(28,-577),(16,-577),(10,-566),(12,-545),(-14,-545),(-12,-566),(-26,-572),(-46,-575),(-56,-590),(-50,-600),(-58,-616),(-57,-645),(-46,-670),(-24,-687)],n=8)]
    h+=[ell(-34+q*17,-690+abs(q-2)*5-6,10,9) for q in range(5)]+[ell(-34+q*17,-704+abs(q-2)*6-4,5,6) for q in range(5)]
    b=[cr([(-16,-556),(14,-556),(34,-540),(44,-520),(40,-490),(33,-462),(30,-440),(44,-405),(66,-360),(92,-318),(104,-290),(80,-300),(72,-262),(52,-290),(36,-244),(16,-284),(-6,-240),(-24,-284),(-52,-250),(-58,-292),(-88,-276),(-80,-318),(-60,-366),(-44,-410),(-34,-444),(-36,-476),(-42,-510),(-36,-538)],n=8)]
    b+=[limb([(24,-532),(70,-514),(108,-552),(84,-592)],[15,12,9.5,7]),limb([(10,-528),(52,-492),(104,-532),(118,-584)],[15,12,9.5,7])]
    b+=[limb([(50,-606),(110,-586),(176,-560)],[4.5,5.5,7]),limb([(50,-608),(116,-606),(186,-600)],[4.5,5.5,7]),ell(86,-598,11,9,.3),ell(120,-592,11,9,.3)]
    b+=[limb([(8,-300),(16,-210),(6,-130),(10,-52)],[27,23,17,10]),cr([(0,-60),(20,-60),(22,-36),(30,-14),(36,0),(24,2),(8,-16),(-2,-38)],n=8)]
    b+=[limb([(-22,-300),(-20,-226),(-46,-172)],[27,23,18]),limb([(-46,-176),(-104,-196),(-168,-206)],[19,16,10]),cr([(-160,-216),(-184,-222),(-212,-244),(-222,-252),(-214,-226),(-190,-200),(-162,-196)],n=8)]
    w=[cr([(-18,-524),(-66,-640),(-112,-748),(-176,-846),(-236,-884),(-268,-858),(-262,-806),(-292,-778),(-280,-732),(-304,-696),(-276,-652),(-272,-618),(-222,-590),(-150,-556),(-80,-520)],n=9),
       cr([(-24,-500),(-110,-510),(-206,-506),(-280,-474),(-304,-420),(-278,-392),(-268,-350),(-226,-344),(-200,-310),(-150,-326),(-100,-372),(-64,-420),(-34,-466)],n=9)]
    w=[np.stack([-10+(p[:,0]+10)*wing,p[:,1]],1) for p in w]
    v=[limb([(-40,-540),(-130,-700),(-222,-842)],[4,3.5,1.5]),limb([(-40,-530),(-160,-640),(-268,-712)],[4,3.5,1.5]),limb([(-42,-494),(-160,-462),(-276,-432)],[4,3.5,1.5]),limb([(-42,-480),(-130,-400),(-206,-342)],[4,3.5,1.5])]
    return w,h+b,v
HAIR=cr([(0,-694),(24,-688),(36,-668),(24,-664),(6,-650),(4,-620),(-4,-590),(-12,-568),(-26,-572),(-46,-575),(-56,-590),(-50,-600),(-58,-616),(-57,-645),(-46,-670),(-24,-687)],n=8)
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
    I=wash(I,[ell(-214,-800,17,24,.5),ell(-236,-716,14,19,.8),ell(-232,-424,20,17,.2),ell(-196,-366,13,12,.3),ell(-150,-690,10,15,.6),ell(-160,-470,10,9)],(196,96,64),8,.5);I=ink(I,[limb([(-60+(p[0]+60)*1,p[1]) for p in q],[1.7,1.3,.5]) for q in ([(-40,-540),(-130,-700),(-222,-842)],[(-40,-530),(-160,-640),(-268,-712)],[(-42,-494),(-160,-462),(-276,-432)],[(-42,-480),(-130,-400),(-206,-342)],[(-70,-590),(-120,-730),(-160,-800)],[(-90,-566),(-190,-610),(-262,-640)],[(-90,-450),(-190,-400),(-254,-376)])],fill=True,col=(120,76,48))
    I=lay(I,[th,sh,ell(-46,-174,17,17),ft],(226,184,152),11,.3);I=lay(I,[leg,foot],SKIN,12,.28)
    I=ink(I,[limb([(-2,-60),(10,-66),(22,-60)],[1.4,1.8,1.4]),limb([(-163,-214),(-169,-206),(-163,-196)],[1.2,1.6,1.2])],fill=True)
    I=lay(I,[armB],(226,184,152),13,.3,w=1.4);I=lay(I,[skirt],(96,150,140),14,.55,.5,1.9)
    I=ink(I,[limb([(-14+q*13,-440),(-22+q*22,-360),(-34+q*30,-290)],[1.0,1.5,.5]) for q in range(-1,4)],fill=True,col=(40,82,80));I=lay(I,[limb([(-35,-448),(31,-446)],[7,7])],(196,86,70),15,.3,w=1.0)
    I=lay(I,[head],SKIN,10,.22,w=1.4);I=lay(I,[skirt*[1,0]+np.minimum(skirt*[0,1],[0,-470])*[1,1]],(96,150,140),14,.2,.5,.1,False) if 0 else I
    I=lay(I,[p1],(150,98,56),16,.4,w=1.1);I=lay(I,[armA],SKIN,17,.28,w=1.4);I=lay(I,[p2],(162,108,62),18,.4,w=1.1);I=lay(I,[h1],SKIN,19,.2,w=1.1);I=lay(I,[h2],SKIN,20,.2,w=1.1)
    I=lay(I,[HAIR],(112,58,34),21,.6,w=1.5);I=ink(I,[limb([(-40+q*14,-676+q*3),(-46+q*12,-630),(-44+q*9,-588)],[.6,1.5,.6]) for q in range(4)],fill=True,col=(56,26,20))
    I=ink(I,[limb([(23,-641),(30,-638),(37,-641)],[.8,1.9,.6]),limb([(22,-655),(30,-660),(38,-656)],[.6,1.4,.5])],fill=True);I=wash(I,[ell(25,-616,9,7)],(232,140,122),22,.0)
    for q in range(5):I=lay(I,[b[6+q],b[1+q]],(222,106,100),23+q,.4,w=1.0)
    M=(mk(w+b)>.5).astype(np.uint8);M=cv2.dilate(M,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(13*S),)*2))        # the scissors left a thin white margin
    d=cv2.distanceTransform(M,cv2.DIST_L2,5)-cv2.distanceTransform(1-M,cv2.DIST_L2,5);d=cv2.GaussianBlur(d,(0,0),2.2)/S;D=((d/RANGE*.5+.5).clip(0,1)*255)
    A=np.dstack([I.clip(0,255),D]).astype(np.uint8);os.makedirs('tex',exist_ok=True);open('tex/fairy.tex','wb').write(struct.pack('<3i',W,H,4)+A.tobytes())
    q=np.where(D[...,None]>127,I,200).clip(0,255).astype(np.uint8);return q
if __name__=='__main__':cv2.imwrite('out/_fairy.png' if os.path.isdir('out') else '_fairy.png',paperfairy()[...,::-1]);print(W,H)

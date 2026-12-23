"""Painted things for episode 3, The chess machine: the turbaned player (body and one arm on a rivet), the maple cabinet front, a ticket, a newspaper.
The player on the table and his shadow come from the same numbers: turk() and arm() here, drawn again by dress3.py."""
import numpy as np,cv2,struct,math,os
from PIL import Image,ImageDraw
import props6 as p6
from props6 import wash,ink,mk,enc
from figs import cr,limb,ell,rot
from tex import font
C=lambda P,n=8:cr(P,n=n)
RIV=np.array([6.,-286.]);TB=(-250,250,-862,10);AB=(-66,336,-364,-104)                 # rivet at his shoulder; the paper each piece was cut from
def turk():
    """feet of the robe at y=0, up is negative, facing right"""
    d={}
    d['robe']=[C([(-205,6),(-224,-90),(-208,-190),(-170,-275),(-114,-326),(-62,-350),(-36,-372),(34,-372),(66,-350),(112,-322),(146,-262),(162,-170),(168,-80),(172,6)])]
    d['fur']=[C([(-66,-374),(-30,-394),(22,-392),(66,-368),(98,-320),(120,-250),(128,-160),(130,6),(70,6),(68,-150),(54,-246),(24,-306),(-20,-330),(-70,-336),(-96,-352)])]
    d['skin']=[C([(76,-566),(82,-548),(84,-534),(89,-525),(83,-514),(81,-507),(92,-492),(108,-474),(117,-461),(112,-451),(98,-448),(87,-445),(88,-436),(91,-428),(85,-421),(88,-413),(82,-405),(85,-394),(77,-380),(58,-371),(38,-366),(26,-352),(24,-332),(-52,-332),(-54,-378),(-70,-420),(-76,-470),(-72,-520),(-60,-566)])]
    d['beard']=[C([(-6,-520),(0,-446),(24,-408),(54,-396),(78,-406),(88,-396),(80,-374),(52,-356),(14,-362),(-20,-400),(-34,-450),(-32,-516)])]
    d['ear']=[ell(-20,-474,13,23,.12)]
    d['stache']=[C([(80,-450),(102,-450),(124,-442),(142,-424),(150,-404),(162,-408),(158,-390),(140,-386),(120,-400),(98,-418),(76,-426)])]
    d['cap']=[C([(-44,-734),(-30,-772),(2,-784),(34,-774),(48,-734)])]
    d['turban']=[C([(-86,-550),(-126,-578),(-143,-630),(-128,-684),(-80,-724),(-16,-743),(50,-737),(100,-707),(128,-658),(125,-606),(102,-566),(72,-552),(0,-560)])]
    d['wrap']=[[(-120,-586),(-40,-640),(60,-690),(108,-694)],[(-140,-630),(-60,-690),(20,-730)],[(-86,-556),(-10,-602),(80,-640),(126,-650)],[(-60,-558),(30,-588),(120,-600)],[(-108,-700),(-60,-640),(-20,-562)],[(-50,-734),(10,-660),(70,-560)],[(30,-740),(78,-680),(112,-600)]]
    d['band']=[limb([(-92,-554),(-10,-566),(60,-562),(94,-552)],[13,16,16,12])]
    d['gem']=[ell(74,-630,17,19)]
    c=cr([(72,-640),(90,-716),(70,-792),(8,-838)],False,14);w=np.interp(np.linspace(0,1,len(c)),[0,.12,.5,.85,1],[4,10,27,22,3]);g=np.gradient(c,axis=0);n=np.stack([-g[:,1],g[:,0]],1);n/=np.hypot(n[:,0],n[:,1])[:,None]
    d['plume']=[np.concatenate([c+n*w[:,None],(c-n*w[:,None])[::-1]])];d['quill']=[c];d['barb']=[np.stack([c[i],c[min(len(c)-1,i+4)]+s*n[min(len(c)-1,i+4)]*w[min(len(c)-1,i+4)]*.96]) for i in range(3,len(c)-3,2) for s in(1,-1)]
    d['fold']=[[(-150,-250),(-168,-140),(-160,0)],[(-100,-300),(-120,-180),(-104,0)],[(-46,-318),(-64,-190),(-46,0)],[(8,-296),(4,-170),(16,0)],[(150,-230),(150,-120),(154,0)]]
    d['frog']=[ell(97,-60-62*i,6.5,6.5) for i in range(4)];return d
def arm():
    """the one part that moves: his arm, at rest. Turn it about RIV"""
    d={}
    d['sleeve']=[limb([(6,-286),(62,-216),(112,-190),(172,-194),(228,-212)],[50,55,50,42,33]),ell(6,-286,50,50)]
    d['cuff']=[C([(214,-250),(238,-254),(254,-234),(254,-198),(242,-178),(220,-178),(208,-210)])]
    d['hand']=[C([(248,-232),(272,-236),(290,-228),(296,-212),(288,-198),(266,-194),(248,-198)]),limb([(284,-226),(312,-216),(320,-182)],[9.5,9,6]),limb([(278,-206),(300,-192),(310,-168)],[8.5,8,5.5]),limb([(268,-200),(286,-180),(300,-164)],[8,7,5])]
    d['fold']=[[(-20,-262),(30,-196),(96,-150)],[(40,-250),(84,-226),(130,-218)],[(120,-160),(160,-168),(206,-186)]];d['rivet']=[ell(*RIV,15,15)];return d
def paper(b,S,col,seed):
    """a fresh sheet with this frame"""
    p6.X0,p6.X1,p6.Y0,p6.Y1=b;p6.S=S;p6.W,p6.H=int((b[1]-b[0])*S),int((b[3]-b[2])*S);I=np.full((p6.H,p6.W,3),col,np.float32);return I*(.965+.06*p6.noise(5,seed)+.03*p6.noise(2,seed+1))[...,None]
def lay(I,base,P,col,seed,edge=.35,grad=0.,w=1.6):a=mk(P)[...,None];I=I*(1-a)+base*a;I=wash(I,P,col,seed,edge,grad);return ink(I,P,w,(38,26,24)) if w else I
strk=lambda P,w=1.6:[limb([tuple(q) for q in p],[.3,w,w,.3]) for p in P]
def trim(I,all_,fn,b,S,m=9):
    """cut round it with a thin margin, and pack color with the cut line"""
    M=(mk(all_)>.5).astype(np.uint8);k=lambda a:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(a*S),)*2);M=cv2.morphologyEx(cv2.dilate(M,k(m)),cv2.MORPH_CLOSE,k(12));D=enc(M,I,fn,b[3]-b[2],S);return np.where(D[...,None]>127,I,60).clip(0,255).astype(np.uint8)
def chip(I,P,n,seed):
    """old paint: rubbed at the edges, a few chips down to the primer"""
    M=mk(P);e=(M-cv2.erode(M,np.ones((9,9),np.uint8))).clip(0,1);q=((p6.noise(16,seed)*.6+p6.noise(6,seed+1)*.4)>.60)*e;r=np.random.RandomState(seed);K=np.zeros_like(M)
    for _ in range(n):x,y=r.randint(0,p6.W),r.randint(0,p6.H);cv2.ellipse(K,(x,y),(r.randint(2,8),r.randint(1,5)),r.randint(0,180),0,360,1.,-1,cv2.LINE_AA)
    a=np.maximum(q*.8,K*M*.75)[...,None];return I*(1-a)+np.array((214,190,150),np.float32)*a
def paintturk():
    S=2.;d=turk();I=paper(TB,S,(232,222,198),1);B=I.copy();ROBE=(34,98,104);FUR=(238,226,200);SK=(206,146,104)
    I=lay(I,B,d['plume'],(238,232,214),3,.35);I=ink(I,strk(d['quill'],1.3)+[limb([tuple(a),tuple((a+b)/2),tuple(b)],[.7,.6,.2]) for a,b in d['barb']],fill=True,col=(120,100,84))
    I=lay(I,B,d['robe'],ROBE,5,.55,.35,2.2);I=ink(I,[limb(p,[1.2,5.,7.]) for p in d['fold']],fill=True,col=(14,52,58))
    for i in range(5):                                                               # gold vines sewn on the robe
        x0=-176+i*42;v=[(x0,-20),(x0+16,-80),(x0-4,-150),(x0+12,-214+abs(i-2)*-9)];I=ink(I,strk([v],1.7),fill=True,col=(214,166,78));I=ink(I,[ell(x0+(18 if q%2 else -10),-46-q*36,8,3.6,(.7 if q%2 else -.7)) for q in range(5)],fill=True,col=(206,154,66))
    I=lay(I,B,d['skin'],SK,7,.38,0.,1.8);I=wash(I,[ell(54,-462,20,15)],(190,92,70),8,.0);I=lay(I,B,d['beard'],(62,38,28),9,.5,0.,0);I=ink(I,strk([[(-22+q*3,-500+q*12),(-18+q*6,-440+q*7),(6+q*9,-392+q*3)] for q in range(6)],1.2),fill=True,col=(28,16,14));I=lay(I,B,d['ear'],(196,132,92),10,.4,0,1.5);I=ink(I,strk([[(-26,-488),(-16,-478),(-20,-462)]],1.3),fill=True)
    I=lay(I,B,[ell(62,-507,15,8.6,.06)],(250,244,228),11,.1,0,1.7);I=ink(I,[ell(68,-506,6.4,7.6)],fill=True,col=(20,14,14));I=ink(I,[ell(70,-509,1.9,2.1)],fill=True,col=(255,250,240));I=ink(I,[limb([(38,-524),(60,-536),(84,-528)],[2.,5.5,2.4])],fill=True,col=(30,18,16));I=ink(I,strk([[(96,-458),(102,-462),(106,-456)],[(44,-500),(54,-494),(70,-494)]],1.3),fill=True)
    I=lay(I,B,d['fur'],FUR,13,.35,.2,1.8);r=np.random.RandomState(4);F=mk(d['fur'])                                                                                                        # ermine: black tails on white fur
    for _ in range(46):
        x,y=r.uniform(-90,124),r.uniform(-388,-6);a,b=int((x-TB[0])*S),int((y-TB[2])*S)
        if F[min(b+8,p6.H-1),a]>.9 and F[max(b-24,0),a]>.9:I=ink(I,[C([(x-3.6,y),(x,y-13),(x+3.6,y),(x,y+4)])],fill=True,col=(34,26,26))
    I=ink(I,strk([[(x,-6-q*29),(x+5,-14-q*29),(x+2,-22-q*29)] for q in range(8) for x in(78,122)],1.1),fill=True,col=(150,130,104))
    I=lay(I,B,d['frog'],(222,172,80),15,.5,0,1.5);I=lay(I,B,d['cap'],(176,44,36),17,.5,0,2.);I=lay(I,B,d['turban'],(244,236,216),18,.45,.3,2.2);I=ink(I,strk(d['wrap'],2.4),fill=True,col=(136,112,92));I=wash(I,[limb([(p[0]+4,p[1]+9) for p in q],[2,13,13,2]) for q in d['wrap'][:4]],(206,190,160),19,.1)
    for q in d['wrap'][:4]:
        c=cr(q,False,10);I=ink(I,[ell(a+0,b-12,2.6,2.6) for a,b in c[3:-2:4]],fill=True,col=(196,142,58))
    I=lay(I,B,d['band'],(196,146,62),21,.5,0,1.8);I=ink(I,[ell(-78+q*17,-558-5*math.sin(q*.35),4.6,4.6) for q in range(10)],fill=True,col=(150,40,34));I=lay(I,B,[ell(74,-630,23,25)],(222,172,80),23,.4,0,1.8);I=lay(I,B,d['gem'],(186,34,34),24,.6,0,1.6);I=ink(I,[ell(68,-638,4.5,5.5)],fill=True,col=(255,214,200))
    I=lay(I,B,d['stache'],(48,28,22),25,.5,0,1.6);I=ink(I,strk([[(88,-440),(118,-430),(142,-404)],[(88,-432),(112,-418),(136,-396)]],1.1),fill=True,col=(128,84,58))
    A=[p for k in('robe','fur','skin','beard','stache','cap','turban','band','plume') for p in d[k]];I=chip(I,A,90,31);return trim(I,A,'tex/turk.tex',TB,S)
def paintarm():
    S=2.6;d=arm();I=paper(AB,S,(232,222,198),51);B=I.copy();I=lay(I,B,d['hand'][3:]+d['hand'][2:3],(188,128,88),52,.4,0,1.5);I=lay(I,B,d['hand'][:1],(208,148,106),53,.35,0,1.6);I=lay(I,B,d['hand'][1:2],(208,148,106),54,.3,0,1.5)
    I=lay(I,B,d['sleeve'][:1]+d['sleeve'][1:],(40,112,116),55,.5,.2,2.);I=ink(I,[limb(p,[1.,4.5,1.]) for p in d['fold']],fill=True,col=(14,56,62));I=ink(I,strk([[(10,-250),(70,-196),(150,-190),(214,-206)]],1.8),fill=True,col=(214,166,78));I=ink(I,[ell(30+q*30,-236+q*9+(10 if q%2 else -12)-max(0,q-3)*12,8,3.6,(.9 if q%2 else -.5)) for q in range(6)],fill=True,col=(206,154,66))
    I=lay(I,B,d['cuff'],(238,226,200),57,.35,0,1.7);I=ink(I,[C([(x-3.4,y),(x,y-12),(x+3.4,y),(x,y+4)]) for x,y in((226,-232),(240,-212),(224,-196),(242,-236))],fill=True,col=(34,26,26))
    I=lay(I,B,[ell(*RIV,20,20)],(150,104,44),58,.5,0,1.8);I=lay(I,B,d['rivet'],(226,178,92),59,.5,0,1.4);I=ink(I,[limb([(RIV[0]-9,RIV[1]+5),(RIV[0]+9,RIV[1]-5)],[1.8,1.8])],fill=True,col=(70,44,22));A=d['sleeve']+d['cuff']+d['hand'];I=chip(I,A,34,61);return trim(I,A,'tex/turkarm.tex',AB,S,8)
def cabinet():
    """curly maple with a dark inlay, a gilt knight on the middle door. Fourth channel: where the gold leaf is"""
    w,h=1960,820;r=np.random.RandomState(6);n=lambda a,b,s:cv2.resize(np.random.RandomState(s).rand(max(2,h//b),max(2,w//a)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC);yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    fl=.5+.5*np.sin(xx*.085+6*n(260,120,1)+3.2*n(90,60,2));gr=n(7,220,3)*.6+n(3,140,4)*.4;b=np.clip(.50+.26*(fl-.5)+.34*(gr-.5)+.20*(n(420,300,5)-.5),0,1)[...,None];I=np.array((122,62,24),np.float32)*(1-b)+np.array((226,150,74),np.float32)*b
    def P(x,y):return int((x+.98)*1000),int((.94-y)*1000)
    D=np.zeros((h,w),np.float32);G=np.zeros((h,w),np.float32)
    for cx,hw in((-.66,.27),(0,.31),(.66,.27)):
        for k,t in((.040,9),(.062,3)):cv2.rectangle(D,P(cx-hw+k,.60+.29-k),P(cx+hw-k,.60-.29+k),1.,t,cv2.LINE_AA)
    for cx in(.66,):                                                                    # a star of light and dark veneer
        for i in range(16):a=i*math.pi/8;R=.135 if i%2==0 else .062;a2=a+math.pi/8;R2=.062 if i%2==0 else .135;q=np.array([P(cx,.60),P(cx+R*math.sin(a),.60+R*math.cos(a)),P(cx+R2*math.sin(a2),.60+R2*math.cos(a2))],np.int32);cv2.fillPoly(D,[q],1. if i%2 else .12,cv2.LINE_AA)
    kn=C([(-62,96),(-58,70),(-34,46),(-24,8),(-40,-4),(-66,14),(-86,10),(-92,-10),(-62,-46),(-46,-78),(-32,-88),(-28,-112),(-8,-92),(28,-78),(56,-40),(66,14),(58,60),(62,96)],10);q=np.array([P(0+p[0]*.00125,.605-p[1]*.00125) for p in kn],np.int32);cv2.fillPoly(G,[q],1.,cv2.LINE_AA);cv2.rectangle(G,P(-.098,.482),P(.098,.462),1.,-1);cv2.circle(G,P(-.050,.665),7,0.,-1,cv2.LINE_AA)
    for i in range(5):a=-.02+.022*i;cv2.line(G,P(.012+a*.5,.70-i*.036),P(.052+a*.4,.685-i*.036),0.,4,cv2.LINE_AA)
    cv2.ellipse(G,P(0,.60),(208,208),0,0,360,1.,6,cv2.LINE_AA)
    for i in range(28):cv2.circle(G,P(-.88+i*.0652,.915),6,1.,-1,cv2.LINE_AA)
    I=I*(1-D[...,None]*.82)+np.array((34,16,10),np.float32)*D[...,None]*.82;wear=np.clip(1.9*(n(40,40,8)*.6+n(9,9,9)*.4)-.42,0,1);G*=np.clip(.45+1.1*wear,0,1);sc=np.zeros((h,w),np.float32)
    for _ in range(34):x,y=r.randint(0,w),r.randint(0,h);cv2.line(sc,(x,y),(x+r.randint(-90,90),y+r.randint(-26,26)),1.,1,cv2.LINE_AA)
    I=I*(1-.35*sc[...,None])+np.array((236,186,120),np.float32)*.35*sc[...,None];A=np.dstack([I.clip(0,255),G*255]).astype(np.uint8);open('tex/cab3.tex','wb').write(struct.pack('<3i',w,h,4)+A.tobytes());return np.where(G[...,None]>.4,np.array((240,190,90),np.float32),I).astype(np.uint8)
def old(w,h,col,seed):
    f=lambda sc,s:cv2.resize(np.random.RandomState(s).rand(max(2,h//sc),max(2,w//sc)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC);yy,xx=np.mgrid[0:h,0:w].astype(np.float32);e=np.minimum(np.minimum(xx,w-xx),np.minimum(yy,h-yy))/min(w,h);I=np.array(col,np.float32)*(.93+.08*f(4,seed)+.06*f(90,seed+1))[...,None];return I*(1-.22*np.exp(-e*16)*f(60,seed+2)*1.6)[...,None]
def ticket():
    w,h=1200,700;I=old(w,h,(236,214,168),71);im=Image.new('L',(w,h),0);d=ImageDraw.Draw(im);f=lambda z:font('TeX Gyre Schola','Bold',z);d.rectangle((34,34,w-34,h-34),outline=255,width=9);d.rectangle((54,54,w-54,h-54),outline=255,width=3)
    for t,y,z in(('THE AUTOMATON',160,92),('CHESS PLAYER',276,106),('Admit One',430,80)):d.text((w/2,y),t,font=f(z),fill=255,anchor='mm')
    d.line((160,356,w-160,356),fill=255,width=5);d.text((w/2,566),'No. 1809',font=f(64),fill=255,anchor='mm');m=np.array(im).astype(np.float32)/255*(.72+.4*cv2.resize(np.random.RandomState(3).rand(90,150).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)).clip(0,1);I=I*(1-m[...,None])+np.array((92,24,22),np.float32)*m[...,None]
    S=I.clip(0,255).astype(np.uint8);d_=np.full((h,w),255,np.uint8);d_[:,:2]=d_[:,-2:]=d_[:2]=d_[-2:]=0
    for y in range(14,h,38):cv2.circle(d_,(w,y),13,0,-1,cv2.LINE_AA)
    open('tex/ticket.tex','wb').write(struct.pack('<3i',w,h,3)+S.tobytes());return S
def news():
    """the front page. The headline and the sentence under it are the ones the Baltimore Gazette printed on June 1, 1827; the rest is only gray lines"""
    w,h=1500,2000;I=old(w,h,(232,218,186),81);im=Image.new('L',(w,h),0);d=ImageDraw.Draw(im);f=lambda z:font('TeX Gyre Schola','Bold',z);r=np.random.RandomState(9)
    d.text((w/2,150),'BALTIMORE GAZETTE',font=f(118),fill=255,anchor='mm');d.line((70,240,w-70,240),fill=255,width=8);d.line((70,256,w-70,256),fill=255,width=3);d.text((w/2,306),'FRIDAY, JUNE 1, 1827',font=f(54),fill=230,anchor='mm');d.line((70,356,w-70,356),fill=255,width=4)
    d.text((w/2,476),'THE CHESS-PLAYER',font=f(122),fill=255,anchor='mm');d.text((w/2,630),'DISCOVERED.',font=f(150),fill=255,anchor='mm');d.line((560,736,940,736),fill=255,width=6)
    for i,t in enumerate(('\u201c...discovered by accident','to be merely the case in which','a human agent has always been','concealed...\u201d')):d.text((w/2,810+i*78),t,font=f(66),fill=240,anchor='mm')
    for c in range(3):
        x=80+c*460;y=1160 if c!=1 else 1160
        while y<h-90:
            if r.rand()<.07:y+=26;d.line((x+110,y,x+310,y),fill=200,width=4);y+=34;continue
            q=x+(34 if r.rand()<.12 else 0);e=x+420-(r.randint(20,220) if r.rand()<.12 else 0)
            while q<e:l=min(e-q,r.randint(16,66));d.line((q,y,q+l,y),fill=int(150+70*r.rand()),width=9);q+=l+11
            y+=24
        if c<2:d.line((x+440,1140,x+440,h-80),fill=200,width=3)
    m=np.array(im).astype(np.float32)/255*(.70+.45*cv2.resize(r.rand(200,150).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)).clip(0,1);I=I*(1-m[...,None])+np.array((40,28,24),np.float32)*m[...,None]
    for x0,v in((int(w*.5),.10),):g=np.exp(-((np.arange(w)-x0)/7.)**2)*v;I*=(1-g)[None,:,None]
    g=np.exp(-((np.arange(h)-h*.52)/7.)**2)*.13;I*=(1-g)[:,None,None];S=I.clip(0,255).astype(np.uint8);open('tex/news3.tex','wb').write(struct.pack('<3i',w,h,3)+S.tobytes());return S
def back():
    """the other side of the page: small advertisements"""
    w,h=1000,1333;I=old(w,h,(222,206,172),91);r=np.random.RandomState(5);m=np.zeros((h,w),np.float32)
    for c in range(4):
        y=60
        while y<h-60:
            if r.rand()<.12:cv2.rectangle(m,(50+c*232,y),(250+c*232,y+22),.8,-1);y+=40;continue
            q=50+c*232;e=q+200-(r.randint(10,90) if r.rand()<.2 else 0)
            while q<e:l=min(e-q,r.randint(8,32));cv2.line(m,(q,y),(q+l,y),.62,5);q+=l+7
            y+=14
        if c<3:cv2.line(m,(266+c*232,50),(266+c*232,h-50),.6,2)
    I=I*(1-m[...,None])+np.array((52,38,32),np.float32)*m[...,None];S=I.clip(0,255).astype(np.uint8);open('tex/newsb.tex','wb').write(struct.pack('<3i',w,h,3)+S.tobytes());return S
if __name__=='__main__':
    os.makedirs('out',exist_ok=True);a=paintturk();b=paintarm();c=cabinet();t=ticket();n=news();back()
    for k,v in dict(turk=a,arm=b,cab=c,ticket=t,news=n).items():cv2.imwrite(f'out/_p3_{k}.png',v[...,::-1])

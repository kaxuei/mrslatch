"""Painted things for episode 4, The rock: the sea map they all stand on. North is up, toward the wall.
The coast is a simple drawing of the real one (Dyrholaey, the black beach Reynisfjara, the hill, Vik). It is not a chart to sail by."""
import numpy as np,cv2,struct,math,os
from PIL import Image,ImageDraw
from props3 import old
from figs import cr
from tex import font
W,H=2016,1350                                                                    # 600 dots to one unit of the table
def map4():
    R=np.random.RandomState(12);I=old(W,H,(226,205,160),44);U=lambda a,b:(a*W,b*H)
    ln=Image.new('L',(W,H),0);d=ImageDraw.Draw(ln);S=lambda n,z,s='Bold':font(n,s,z)
    coast=cr(np.array([U(*p) for p in[(-.03,.118),(.05,.108),(.10,.135),(.135,.205),(.165,.222),(.185,.165),(.23,.128),(.32,.120),(.42,.128),(.52,.140),(.60,.160),(.655,.215),(.69,.268),(.725,.262),(.735,.200),(.78,.150),(.86,.138),(.94,.150),(1.03,.140)]]),False,14)
    land=np.vstack([coast,[[W+60,-60],[-60,-60]]]);m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[land.astype(np.int32)],255,cv2.LINE_AA);dist=cv2.distanceTransform(255-m,cv2.DIST_L2,5)
    lm=m[...,None]/255.;I=I*(1-lm*.34)+np.array((150,142,78),np.float32)*lm*.34;sh=np.exp(-(dist/58.)**2)[...,None]*(1-lm);I=I*(1-sh*.42)+np.array((70,116,128),np.float32)*sh*.42
    d.line([tuple(p) for p in coast],fill=255,width=11,joint='curve')
    for q,wd,v in((17,3,170),(34,3,120),(54,2,80)):                                # the lines old map makers drew around a shore
        c=cv2.findContours((dist<q).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0]
        for k in c:
            P=[tuple(p[0]) for p in k if 3<p[0][0]<W-4 and p[0][1]>6]
            for a,b in zip(P[::3],P[3::3]):
                if abs(a[0]-b[0])+abs(a[1]-b[1])<12:d.line([a,b],fill=v,width=wd)
    for x,y,s in((.03,.052,44),(.27,.050,52),(.40,.062,38),(.56,.058,56),(.665,.118,60),(.83,.056,50),(.93,.066,40)):   # hills
        a,b=U(x,y);d.line([(a-s,b+s*.55),(a-s*.3,b-s*.55),(a+s*.15,b-s*.3),(a+s,b+s*.55)],fill=255,width=6,joint='curve');[d.line([(a-s*.25+i*s*.22,b-s*.35+i*s*.14),(a-s*.45+i*s*.25,b+s*.45)],fill=170,width=3) for i in range(4)]
    f=S('TeX Gyre Chorus',70,'MediumItalic')
    for t,x,y in(('Dyrhólaey',.115,.300),('Reynisfjara',.42,.205),('Vík',.835,.215)):d.text(U(x,y),t,font=f,fill=255,anchor='mm')
    d.text(U(.405,.700),'The South Coast of',font=S('TeX Gyre Chorus',104,'MediumItalic'),fill=255,anchor='mm')
    fi=S('TeX Gyre Schola',170);t='ICELAND';w=[fi.getlength(c)+26 for c in t];x=.405*W-(sum(w)-26)/2
    for c,q in zip(t,w):d.text((x,.822*H),c,font=fi,fill=255,anchor='lm');x+=q
    d.line([U(.17,.905),U(.64,.905)],fill=255,width=4)
    for i in range(8):                                                               # a scale nobody checked
        a=.23+.044*i;d.rectangle((*U(a,.932),*U(a+.044,.950)),fill=255 if i%2 else 0,outline=255,width=3)
    cx,cy=U(.845,.745);red=Image.new('L',(W,H),0);dr=ImageDraw.Draw(red)            # the compass
    for r_,wd in((168,5),(156,2),(92,3)):d.ellipse((cx-r_,cy-r_,cx+r_,cy+r_),outline=255,width=wd)
    for k in range(16):
        a=k*math.pi/8;L=(196,118,150,118)[k%4] if k%4 else 214;w_=.20 if k%4==0 else .15 if k%2==0 else .09;P=lambda r_,b:(cx+r_*math.sin(b),cy-r_*math.cos(b))
        d.polygon([P(L,a),P(L*.30,a+w_*2),(cx,cy)],fill=255);d.line([P(L,a),P(L*.30,a-w_*2),(cx,cy)],fill=255,width=4)
        if k%4==0:dr.polygon([P(L,a),P(L*.30,a-w_*2),(cx,cy)],fill=255)
    d.text((cx,cy-250),'N',font=S('TeX Gyre Schola',74),fill=255,anchor='mm')
    track=cr(np.array([U(*p) for p in[(.985,.50),(.88,.47),(.76,.47),(.64,.475),(.53,.445),(.455,.385)]]),False,60);took=[tuple(p) for p in track[::12]]
    for k in range(120):                                                              # waves, and how deep the water is
        x,y=R.uniform(.04,.97),R.uniform(.33,.985);q=U(x,y)
        if any(math.hypot(q[0]-i,q[1]-j)<125 for i,j in took):continue
        if m[int(min(H-1,q[1])),int(q[0])] or math.hypot(q[0]-cx,q[1]-cy)<300 or (.12<x<.69 and y>.62):continue
        took.append(q)
        if k%3==0:d.text(q,str(R.randint(6,48)),font=S('TeX Gyre Schola',34),fill=200,anchor='mm')
        else:
            z=R.uniform(26,44)
            for j in range(3):d.arc((q[0]+(j-1.5)*z,q[1]-z*.4,q[0]+(j-.5)*z,q[1]+z*.5),190,350,fill=185,width=4)
    for i in range(0,len(track)-10,18):d.line([tuple(track[i]),tuple(track[i+9])],fill=255,width=7)
    M=np.array(ln).astype(np.float32)/255;w8=cv2.resize(R.rand(150,224).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC);M=(M*(.74+.42*w8)).clip(0,1);I=I*(1-M[...,None]*.94)+np.array((44,30,24),np.float32)*M[...,None]*.94
    K=(np.array(red).astype(np.float32)/255*(.7+.35*w8)).clip(0,1)[...,None]*.85;I=I*(1-K)+np.array((142,38,28),np.float32)*K
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    for c,v in((W*.333,1),(W*.667,1)):I*=(1-.24*np.exp(-((xx-c)/3.2)**2)+.10*np.exp(-((xx-c-7)/5)**2))[...,None]          # it was folded for a hundred years
    I*=(1-.24*np.exp(-((yy-H*.5)/3.2)**2)+.10*np.exp(-((yy-H*.5-7)/5)**2))[...,None]
    e=np.minimum(np.minimum(xx,W-xx),np.minimum(yy,H-yy));n=cv2.resize(R.rand(40,60).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC);I*=(1-.40*np.exp(-e/(26+40*n)))[...,None]
    a,b,r_=W*.10,H*.86,104.;g=np.hypot(xx-a,(yy-b));I*=(1-.17*np.exp(-((g-r_)/7)**2)-.05*(g<r_))[...,None]                  # and somebody put a cup on it
    S_=I.clip(0,255).astype(np.uint8);open('tex/map4.tex','wb').write(struct.pack('<3i',W,H,3)+S_.tobytes());return S_
if __name__=='__main__':
    os.makedirs('out',exist_ok=True);cv2.imwrite('out/_p4_map.png',map4()[...,::-1])

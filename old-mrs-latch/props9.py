"""Printed and scratched things for episode 9, The Hidebehind: names scratched into four mugs, a compass dial, a camp map. python3 props9.py"""
import numpy as np,cv2,math
from PIL import Image,ImageDraw
from props5 import F,sheet,done,SC,CH,AD,S as K
from tex import save,track
Z={'O':[[(.5,1),(.12,.8),(.06,.42),(.3,.03),(.68,.02),(.94,.38),(.9,.78),(.55,1.02)]],'L':[[(.12,1),(.15,.0),(.88,.05)]],'E':[[(.86,.98),(.14,.96),(.12,.02),(.9,.0)],[(.12,.5),(.7,.54)]],'P':[[(.14,.0),(.12,1),(.7,.96),(.88,.72),(.62,.48),(.14,.46)]],'T':[[(.04,.95),(.96,.99)],[(.5,.97),(.47,.0)]],'S':[[(.88,.88),(.5,1.02),(.16,.8),(.3,.56),(.72,.44),(.84,.2),(.5,-.02),(.1,.12)]],'A':[[(.04,.0),(.5,1.02),(.95,.0)],[(.22,.36),(.8,.38)]],'M':[[(.06,.0),(.12,1),(.5,.36),(.88,1),(.95,.0)]],'J':[[(.34,.97),(.94,1)],[(.68,.98),(.7,.24),(.44,.0),(.12,.2)]],'I':[[(.5,1),(.5,.0)]]}
def name9(t,seed):
    """a name scratched with a nail: every stroke goes over itself twice"""
    W,H=640,256;a=np.zeros((H,W),np.uint8);r=np.random.RandomState(seed);w=118;g=30;x=(W-len(t)*w-(len(t)-1)*g)/2
    for c in t:
        dy=r.randn()*7;sl=.06*r.randn()
        for S_ in Z[c]:
            for k in range(3):
                P=np.array([(x+u*w*(.55 if c=='I' else 1.)+(w*.2 if c=='I' else 0)+sl*(v-.5)*90,H*.80-v*H*.60+dy) for u,v in S_])+r.randn(len(S_),2)*2.4;cv2.polylines(a,[np.round(P*16).astype(np.int32)],False,255,[9,5,4][k],cv2.LINE_AA,4)
        x+=w+g
    save(f'tex/mug9_{t.lower()}.tex',cv2.GaussianBlur(a,(0,0),.8))
def dial9():
    W=800;c=W*K/2;im=Image.new('RGB',(W*K,W*K),(222,206,166));d=ImageDraw.Draw(im);ink=(34,30,40)
    for i in range(72):
        a=i*math.pi/36;r0=(330 if i%6 else 300)*K;d.line([(c+r0*math.sin(a),c-r0*math.cos(a)),(c+360*K*math.sin(a),c-360*K*math.cos(a))],fill=ink,width=(4 if i%6 else 9)*K)
    for i in range(8):
        a=i*math.pi/4;L=(250 if i%2==0 else 170)*K;b=.20;p=lambda q,l:(c+l*math.sin(q),c-l*math.cos(q))
        for s,col in((-1,ink),(1,(150,128,96))):d.polygon([p(a,L),p(a+s*b*(1 if i%2==0 else 1.3),62*K),(c,c)],fill=col)
    for t,a in zip('NESW',range(4)):q=a*math.pi/2;d.text((c+292*K*math.sin(q),c-292*K*math.cos(q)),t,font=F(SC,'Bold',84),fill=(120,30,24) if t=='N' else ink,anchor='mm')
    d.ellipse([c-374*K,c-374*K,c+374*K,c+374*K],outline=ink,width=6*K);return done(im,W,W,'tex/dial9.tex')
def map9():
    """a camp map, drawn by hand. The last path does not come back"""
    W,H=1200,900;im,d=sheet(W,H,(214,192,146),age=52);ink=(46,36,34);q=lambda P:[v*K for p in P for v in p];r=np.random.RandomState(4)
    d.rectangle([24*K,24*K,(W-24)*K,(H-24)*K],outline=ink,width=5*K);d.text((W*K/2,92*K),'The Big Woods',font=F(CH,'MediumItalic',104),fill=ink,anchor='mm')
    t=np.linspace(0,1,60);riv=[(60+q_*1080,640+90*math.sin(q_*7)-70*q_) for q_ in t];[d.line(q([(x,y+o) for x,y in riv]),fill=(70,84,110),width=4*K,joint='curve') for o in(-9,9)];d.text((250*K,760*K),'Cold River',font=F(CH,'MediumItalic',52),fill=(70,84,110),anchor='mm')
    for i in range(120):
        x,y=80+r.rand()*1040,170+r.rand()*640
        if abs(y-np.interp(x,[p[0] for p in riv],[p[1] for p in riv]))<46 or (abs(x-300)<130 and abs(y-430)<80) or (x<440 and y>700):continue
        s=20+10*r.rand();d.line(q([(x,y+s),(x,y-s)]),fill=ink,width=3*K);[d.line(q([(x-s*.6*k,y-s+s*1.7*k+4),(x,y-s+s*1.2*k-3),(x+s*.6*k,y-s+s*1.7*k+4)]),fill=ink,width=3*K) for k in(.35,.7,1.)]
    d.polygon(q([(256,450),(300,384),(344,450)]),outline=ink,fill=(196,172,126),width=5*K);d.text((300*K,494*K),'Camp',font=F(CH,'MediumItalic',56),fill=ink,anchor='mm')
    P=[(350+u*690,430-150*math.sin(u*3.2)+60*u) for u in np.linspace(0,.92,32)];[d.line(q([P[i],P[i+1]]),fill=(140,34,28),width=8*K) for i in range(0,31,2)];x,y=P[-1];d.line(q([(x+6,y-26),(x+58,y+26)]),fill=(140,34,28),width=10*K);d.line(q([(x+58,y-26),(x+6,y+26)]),fill=(140,34,28),width=10*K)
    return done(im,W,H,'tex/map9.tex')
if __name__=='__main__':[name9(t,i+2) for i,t in enumerate(('OLE','PETE','SAM','JIM'))];dial9();map9()

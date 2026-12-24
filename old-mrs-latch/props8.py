"""Printed and painted things for episode 8, The house. python3 props8.py
The front is ours, built from the known facts: columns, a balcony, painted windows, and a door with no handle, no letterbox and no number."""
import numpy as np,cv2,math
from PIL import Image,ImageDraw
from props5 import F,sheet,done,SC,CH,AD,S as K
from tex import save,track
def front():
    """height map and color of the house front, 1.36 wide and 1.96 high"""
    S=760;W,H=int(1.36*S),int(1.96*S);h=np.full((H,W),.18,np.float32);c=np.zeros((H,W,3),np.float32);c[:]=(.86,.82,.74)
    def R(x0,x1,y0,y1,v,col=None):
        a=slice(max(0,int((1.96-y1)*S)),int((1.96-y0)*S));b=slice(max(0,int((x0+.68)*S)),int((x1+.68)*S));h[a,b]=v
        if col is not None:c[a,b]=col
    def cyl(x,r,y0,y1,base,amp,flute=0):
        a=slice(int((1.96-y1)*S),int((1.96-y0)*S));xs=np.arange(int((x-r+.68)*S),int((x+r+.68)*S));t=((xs/S-.68-x)/r).clip(-1,1);h[a,xs[0]:xs[-1]+1]=base+amp*np.sqrt(1-t*t)
        if flute:c[a,xs[0]:xs[-1]+1]*=(1-.30*(np.cos(np.arcsin(t)*flute)>.45))[None,:,None]
    GR=(.25,.275,.325);BAR=(.64,.63,.60);PAN=(.36,.39,.45)
    for i in range(4):R(-.68,.68,.10+i*.13,.112+i*.13,.155)
    for i in range(4):
        for j in range(6):R(-.60+j*.22+(i%2)*.11,-.592+j*.22+(i%2)*.11,.112+i*.13,.10+(i+1)*.13,.160)
    R(-.68,.68,0,.06,.24,(.55,.52,.47))
    def win(x,y,w,t,ped):
        R(x-w/2-.035,x+w/2+.035,y-.03,y+t+.035,.27);R(x-w/2-.055,x+w/2+.055,y-.045,y-.018,.36);R(x-w/2,x+w/2,y,y+t,.120,GR);q=.012
        for a,b in((0,0),(1,0),(0,1),(1,1)):x0=x-w/2+a*w/2+q;y0=y+b*t/2+q;R(x0,x0+w/2-2*q,y0,y0+t/2-2*q,.120,PAN if (a+b)%2 else GR)                 # flat: the glass is only paint
        R(x-.007,x+.007,y,y+t,.124,BAR);R(x-w/2,x+w/2,y+t*.5-.007,y+t*.5+.007,.124,BAR);R(x-w/2-.06,x+w/2+.06,y+t+.035,y+t+.062,.40)
        if ped:
            for k in range(26):q=k/26;R(x-(w/2+.06)*(1-q),x+(w/2+.06)*(1-q),y+t+.062+q*.052,y+t+.062+q*.052+.004,.36-.05*(q<.75 and q>.12))
    for x in(-.42,0,.42):win(x,.86,.19,.32,1);win(x,1.38,.17,.24,0)
    win(.36,.20,.20,.34,0)
    R(-.68,.68,.665,.70,.52);R(-.68,.68,.64,.665,.40);R(-.68,.68,1.285,1.31,.36);R(-.68,.68,1.70,1.725,.40);R(-.68,.68,1.725,1.76,.55);R(-.68,.68,1.76,1.785,.66);R(-.68,.68,1.785,1.90,.26);R(-.68,.68,1.90,1.925,.40);R(-.68,.68,1.925,1.96,.30)
    for i in range(22):R(-.665+i*.0625,-.640+i*.0625,1.70,1.727,.50)
    for i in range(26):cyl(-.645+i*.0515,.014,.70,.80,.30,.22)
    R(-.68,.68,.80,.822,.54)
    hs=h.copy()
    for x in(-.56,-.08):R(x-.055,x+.055,0,.07,.95);cyl(x,.040,.07,.56,.60,.36,18);R(x-.052,x+.052,.555,.585,.95);R(x-.045,x+.045,.05,.085,.92)
    R(-.64,0,.585,.665,.88);R(-.66,.02,.655,.685,1.0);R(-.64,0,0,.035,.90,(.60,.57,.51));R(-.55,-.09,.035,.07,.66,(.62,.59,.53))
    hd=h.copy();R(-.505,-.135,.07,.585,.02,(.80,.76,.68));R(-.47,-.17,.07,.50,.04,(.026,.036,.032));R(-.46,-.18,.505,.57,.05,GR)
    for i in range(7):R(-.32+.13*math.cos(math.pi*(i+1)/8)-.004,-.32+.13*math.cos(math.pi*(i+1)/8)+.004,.507,.568,.056,BAR)
    for a in(-.445,-.305):
        for b,d in((.10,.13),(.27,.20)):R(a,a+.11,b,b+d,.075);R(a+.012,a+.098,b+.012,b+d-.012,.045)
    r=np.random.RandomState(3);n=cv2.GaussianBlur(r.randn(H,W).astype(np.float32),(0,0),26);n/=n.std();st=cv2.GaussianBlur(r.randn(H,W).astype(np.float32),(37,281),6,None,72);st/=st.std();h2=cv2.GaussianBlur(h,(0,0),8);occ=np.clip((h2-h)*3.2,0,.6);door=(c.sum(2)<.3)
    c*=(1-.09*n.clip(0,2)-.10*st.clip(0,2.2))[...,None];c*=(1-occ)[...,None];y=np.arange(H)[:,None]/H;c*=(1-.30*np.clip((y-.86)/.14,0,1)*(.6+.4*n.clip(-1,1)))[...,None]
    m=cv2.GaussianBlur(r.rand(H//3,W//3).astype(np.float32),(0,0),2.2);m=cv2.resize(m,(W,H),interpolation=cv2.INTER_CUBIC);m=(m-m.mean())/m.std();chip=np.clip((m+.35*n-2.25)*3,0,1)*(~door)*(np.abs(c[...,2]/np.maximum(c[...,0],1e-3)-1.27)>.16);c=c*(1-chip[...,None])+np.array((.50,.36,.27))*chip[...,None]        # stucco gone, brick behind
    ch=np.abs(h-hd)>1e-6;h=np.where(ch,h,hs);h[int((1.96-.07)*S):,int((.68-.64)*S):int(.68*S)]=.18                                              # what the porch adds goes, the door stays
    h=h-.006*chip;h=cv2.GaussianBlur(h.astype(np.float32),(0,0),2.2);save('tex/house8.tex',(h.clip(0,1)*255).astype(np.uint8));save('tex/housec8.tex',(c.clip(0,1)**(1/2.2)*255).astype(np.uint8));return c
def ball():
    W,H=620,380;im,d=sheet(W,H,(218,198,156),age=31);ink=(92,26,20);q=lambda *p:[x*K for x in p]
    d.rectangle(q(18,18,W-18,H-18),outline=ink,width=5*K);d.rectangle(q(30,30,W-30,H-30),outline=ink,width=2*K);track(d,(W*K/2,118*K),'GRAND BALL',F(SC,'Bold',70),3*K,ink);d.line(q(120,142,W-120,142),fill=ink,width=2*K)
    d.text((W*K/2,196*K),'23 Leinster Gardens',font=F(CH,'MediumItalic',54),fill=(50,34,28),anchor='mm');d.text((W*K/2,250*K),'Evening dress',font=F(SC,'Italic',34),fill=(50,34,28),anchor='mm');track(d,(W*K/2,326*K),'TEN GUINEAS',F(SC,'Bold',44),3*K,ink);return done(im,W,H,'tex/ball8.tex')
def card():
    W,H=560,350;im,d=sheet(W,H,(238,230,210),age=12);ink=(40,34,34);d.text((W*K/2,96*K),'At Home',font=F(CH,'MediumItalic',92),fill=ink,anchor='mm');d.text((W*K/2,190*K),'Thursday, 4 o\u2019clock',font=F(SC,'Italic',40),fill=ink,anchor='mm');track(d,(W*K/2,300*K),'R.S.V.P.',F(SC,'Bold',38),5*K,ink);return done(im,W,H,'tex/card8.tex')
def envelope():
    W,H=900,600;im,d=sheet(W,H,(222,204,166),age=44);ink=(34,38,70);q=lambda *p:[x*K for x in p]
    for a,b in(((0,0),(W/2,H*.56)),((W,0),(W/2,H*.56))):d.line(q(*a,*b),fill=(186,166,128),width=3*K)
    for i,t in enumerate(('The Family','23 Leinster Gardens','London W.')):d.text((190*K+i*56*K,(300+i*92)*K),t,font=F(CH,'MediumItalic',76),fill=ink,anchor='lm')
    d.rectangle(q(716,44,850,206),fill=(168,40,34),outline=(236,220,190),width=7*K);d.polygon(q(748,150,742,96,766,118,783,84,800,118,824,96,818,150),fill=(236,214,180));d.rectangle(q(748,158,818,168),fill=(236,214,180))
    for r in(74,58):d.ellipse(q(650-r,128-r,650+r,128+r),outline=(58,50,54),width=4*K)
    d.text((650*K,110*K),'LONDON',font=F(SC,'Bold',22),fill=(58,50,54),anchor='mm');d.text((650*K,146*K),'DEC 27',font=F(SC,'Bold',22),fill=(58,50,54),anchor='mm')
    for i in range(4):x=np.linspace(716,870,40);d.line([v for a in x for v in(a*K,(92+i*26+6*math.sin(a*.09))*K)],fill=(58,50,54),width=4*K)
    return done(im,W,H,'tex/env8.tex')
def pizza():
    W=1000;im,d=sheet(W,W,(206,174,128),age=23);red=(170,34,26);q=lambda *p:[x*K for x in p];c=500
    d.ellipse(q(c-330,c-360,c+330,c+300),outline=red,width=20*K);d.ellipse(q(c-296,c-326,c+296,c+266),fill=red);track(d,(c*K,(c+42)*K),'PIZZA',F(SC,'Bold',150),6*K,(240,214,166))
    for a in range(5):t=-math.pi/2+(a-2)*.42;x,y=c+222*math.cos(t),c-30+222*math.sin(t);d.ellipse(q(x-20,y-20,x+20,y+20),fill=(240,214,166))
    d.polygon(q(c-60,c+100,c+60,c+100,c,c+222),fill=(240,214,166));[d.ellipse(q(c+x-11,c+y-11,c+x+11,c+y+11),fill=red) for x,y in((-20,122),(20,126),(0,160))];track(d,(c*K,940*K),'HOT AND FRESH',F(SC,'Bold',60),10*K,red)
    return done(im,W,W,'tex/pizza8.tex')
def receipt():
    W,H=420,640;im,d=sheet(W,H,(238,236,228),age=8);ink=(44,42,48);f=lambda z,b='Bold':F('TeX Gyre Cursor',b,z);y=70
    for t,z in(('PIZZA',62),('1 LARGE',38),('CHEESE',38),('',20),('DELIVER TO',34),('23 LEINSTER',38),('GARDENS',38),('',20),('NO BELL',34),('NO ANSWER',34)):d.text((W*K/2,y*K),t,font=f(z),fill=ink,anchor='mm') if t else d.line([40*K,y*K,(W-40)*K,y*K],fill=ink,width=3*K);y+=z*1.45
    return done(im,W,H,'tex/slip8.tex')
def plate():
    """the maker's plate on the railway lamp"""
    W,H=600,190;im=Image.new('RGB',(W*K,H*K),(196,150,70));d=ImageDraw.Draw(im);ink=(52,30,14);d.rectangle([10*K,10*K,(W-10)*K,(H-10)*K],outline=ink,width=5*K);track(d,(W*K/2,86*K),'METROPOLITAN',F(SC,'Bold',50),2*K,ink);track(d,(W*K/2,152*K),'RAILWAY',F(SC,'Bold',48),12*K,ink);return done(im,W,H,'tex/lamp8.tex')
def dial8():
    import props5
    t=props5.track;props5.track=lambda d,xy,s,*a:t(d,xy,{'FRENCH':'LONDON','SURREY':''}.get(s,s) or ' ',*a);k=props5.done;props5.done=lambda im,w,h,fn:k(im,w,h,'tex/dial8.tex');props5.dial();props5.track,props5.done=t,k
if __name__=='__main__':front();ball();card();envelope();pizza();receipt();plate();dial8()

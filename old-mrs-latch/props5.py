"""Printed things for episode 5, The crossword spy. python3 props5.py
The grid and the clues are our own. The real five names came up in several puzzles during May and June 1944, not all on one page."""
import numpy as np,math
from PIL import Image,ImageDraw,ImageFilter
from tex import font,save,track
from props import N,WORDS,CELL,OPEN
from props3 import old
S=2;SC='TeX Gyre Schola';CH='TeX Gyre Chorus';AD='TeX Gyre Adventor'
def F(f,st,z):return font(f,st,int(z*S))
def sheet(w,h,col=(226,215,188),seed=4,age=26):
    I=old(w//2,h//2,col,age);I=np.array(col)*.45+I*.55;im=Image.fromarray(I.clip(0,255).astype(np.uint8)).resize((w*S,h*S),Image.BICUBIC);return im,ImageDraw.Draw(im)
def done(im,w,h,fn,rg=2):
    a=np.array(im.resize((w,h),Image.LANCZOS)).astype(float);a*=(.985+.03*np.random.RandomState(rg).rand(h,w,1));save(fn,np.clip(a,0,255));return np.clip(a,0,255).astype(np.uint8)
CLUES=[('ACROSS',['Slow boat, quick temper (5)','What the lamp leaves on a wall (6)','A place in Nebraska, or a beach (5)','He keeps the school bell (4)','Lord over all of it (8)','Left behind by a mouse (6)','Tea, but not for two (3)','Not told (6)']),('DOWN',['State with a salt lake (4)','Sits above the kettle (5)','Bush that children sing round (8)','He holds a fork in the sea (7)','One ear to the ground (8)','Ink on the wrong cuff (4)','Old enough to know (4)'])]
def crossword(k):
    """k: how many of the five names somebody has written in"""
    W,H=1720,1620;im,d=sheet(W,H);ink=(38,32,30);q=lambda *p:[x*S for x in p]
    track(d,(W*S/2,150*S),'CROSSWORD',F(SC,'Bold',128),14*S,ink);d.line(q(90,200,W-90,200),fill=ink,width=7*S);d.line(q(90,216,W-90,216),fill=ink,width=2*S);track(d,(W*S/2,262*S),'MAY 1944',F(SC,'Bold',38),8*S,ink)
    g=100;x0=92;y0=320;d.rectangle(q(x0-8,y0-8,x0+N*g+8,y0+N*g+8),fill=ink);n=1
    for r in range(N):
        for c in range(N):
            if (r,c) in OPEN:
                d.rectangle(q(x0+c*g+3,y0+r*g+3,x0+c*g+g-3,y0+r*g+g-3),fill=(236,227,203))
                if ((r-1,c) not in OPEN and (r+1,c) in OPEN) or ((r,c-1) not in OPEN and (r,c+1) in OPEN):d.text(q(x0+c*g+9,y0+r*g+6),str(n),font=F(SC,'Regular',25),fill=ink);n+=1
    rg=np.random.RandomState(4);pen=(40,46,84);ft=F(AD,'Demi',76)
    seen=set()
    for w,(r,c),(dr,dc) in WORDS[:k]:
        for i,ch in enumerate(w):
            p=(r+dr*i,c+dc*i);t=Image.new('L',(110*S,110*S),0);td=ImageDraw.Draw(t);jx,jy,ja=rg.randint(-4,5),rg.randint(-4,5),rg.randint(-7,8)
            if p in seen:continue
            seen.add(p);td.text((55*S,57*S),ch,font=ft,fill=235,anchor='mm');t=t.rotate(ja,Image.BICUBIC);im.paste(pen,((x0+p[1]*g-5+jx)*S,(y0+p[0]*g-3+jy)*S),t)
    X=x0+N*g+44;f=F(SC,'Regular',25)
    y=352
    for part,L in CLUES:
        d.text(q(X,y-34),part,font=F(SC,'Bold',42),fill=ink);y+=34
        for i,t in enumerate(L):
            d.text(q(X,y),str(i*2+1+(part=='DOWN')),font=F(SC,'Bold',24),fill=ink);l='';R=[]
            for w in t.split():
                if d.textlength(l+w,font=f)>(W-96-X-44)*S:R.append(l);l=''
                l+=w+' '
            for r in R+[l]:d.text(q(X+44,y-1),r.strip(),font=f,fill=(70,62,56));y+=29
            y+=17
        y+=62
    a=done(im,W,H,f'tex/cross{k}.tex');yy,xx=np.mgrid[:H,:W];a=a*(1-.05*np.exp(-((yy-H*.5)/7.)**2)[...,None]-.03*np.exp(-((xx-W*.5)/6.)**2)[...,None]);save(f'tex/cross{k}.tex',np.clip(a,0,255));return a.clip(0,255).astype(np.uint8)
def letterhead():
    W,H=1100,1420;im,d=sheet(W,H,(232,222,196),age=11);ink=(44,40,52);q=lambda *p:[x*S for x in p]
    track(d,(W*S/2,170*S),'STRAND SCHOOL',F(SC,'Bold',84),9*S,ink);d.text((W*S/2,232*S),'Effingham, Surrey',font=F(CH,'MediumItalic',58),fill=ink,anchor='ms');d.line(q(110,268,W-110,268),fill=ink,width=4*S);d.line(q(110,280,W-110,280),fill=ink,width=1*S)
    # a crossword somebody is still drawing by hand. No letter and no signature: we don't write in a real person's name
    rg=np.random.RandomState(6);pen=(44,50,92);x0,y0,g=190,400,72;J=lambda:rg.uniform(-3,3)
    for r in range(11):
        for c in range(10):
            a,b=x0+c*g,y0+r*g
            if (r,c) not in OPEN and r*10+c<78:
                for k in range(9):d.line(q(a+4+k*7+J(),b+4+J(),a+4+k*7+J(),b+g-4+J()),fill=pen,width=7*S)
    for k in range(12):d.line(q(x0+J(),y0+k*g+J(),x0+10*g+J(),y0+k*g+J()),fill=pen,width=4*S)
    for k in range(11):d.line(q(x0+k*g+J(),y0+J(),x0+k*g+J(),y0+11*g+J()),fill=pen,width=4*S)
    for w,y in(('OMAHA',3),('OVERLORD',5)):
        c0=dict((a,b) for a,b,_ in WORDS)[w][1]
        for i,ch in enumerate(w):
            if c0+i<10:d.text(q(x0+(c0+i+.5)*g+J(),y0+(y+.5)*g+J()),ch,font=F(CH,'MediumItalic',74),fill=pen,anchor='mm')
    for k,l in enumerate((520,640,430)):d.line(q(190,1270+k*42,190+l,1266+k*42),fill=pen,width=3*S)
    return done(im,W,H,'tex/head5.tex')
def exbook():
    W,H=1000,1300;im,d=sheet(W,H,(148,62,44),age=31);ink=(38,22,20);q=lambda *p:[x*S for x in p]
    d.rectangle(q(70,70,W-70,H-70),outline=ink,width=7*S);d.rectangle(q(90,90,W-90,H-90),outline=ink,width=2*S);track(d,(W*S/2,270*S),'STRAND SCHOOL',F(SC,'Bold',74),6*S,ink);track(d,(W*S/2,420*S),'EXERCISE',F(SC,'Bold',122),10*S,ink);track(d,(W*S/2,550*S),'BOOK',F(SC,'Bold',122),10*S,ink)
    d.rectangle(q(150,660,W-150,1090),fill=(222,206,170));d.rectangle(q(150,660,W-150,1090),outline=ink,width=4*S)
    for i,(a,b) in enumerate((('Name','R. French'),('Subject','Geography'))):y=815+i*160;d.text(q(180,y),a,font=F(SC,'Italic',42),fill=ink,anchor='ls');d.line(q(350,y+8,W-180,y+8),fill=ink,width=2*S);d.text(q(370,y),b,font=F(CH,'MediumItalic',92),fill=(44,50,92),anchor='ls')
    return done(im,W,H,'tex/exbook5.tex')
def two(fn,W,H,fnc):
    """gold on the left, how deep it is pressed on the right"""
    g=Image.new('L',(W,H),0);h=Image.new('L',(W,H),128);fnc(ImageDraw.Draw(g),ImageDraw.Draw(h));h=np.array(h).astype(float)-np.array(g).astype(float)*.22;h=np.array(Image.fromarray(np.clip(h,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2)));save(fn,np.dstack([np.array(g),h]));return np.array(g)
def bible():
    W,H=1000,1340
    def dr(d,e):
        for k,w in((60,8),(82,3)):e.rectangle([k,k,W-k,H-k],outline=40,width=w)
        d.rectangle([110,110,W-110,H-110],outline=255,width=6);track(d,(W/2,470),'HOLY',font(SC,'Bold',190),22,255);track(d,(W/2,690),'BIBLE',font(SC,'Bold',190),22,255);d.rectangle([W/2-16,800,W/2+16,1060],fill=255);d.rectangle([W/2-86,872,W/2+86,904],fill=255)
    return two('tex/bible5.tex',W,H,dr)
def notebook():
    W,H=1000,1310
    def dr(d,e):
        d.rectangle([90,80,W-90,H-80],outline=255,width=7);track(d,(W/2,270),'NOTES',font(SC,'Bold',170),30,255);d.line([(300,330),(700,330)],fill=255,width=6);d.text((W/2,640),'R. French',font=font(CH,'MediumItalic',196),fill=255,anchor='ms');d.line([(170,690),(W-170,690)],fill=255,width=5);track(d,(W/2,960),'PRIVATE',font(SC,'Bold',118),20,255);[d.line([(210,1010+k*16),(W-210,1004+k*16)],fill=255,width=6) for k in(0,1)]
    return two('tex/note5.tex',W,H,dr)
def matches():
    W,H=900,580;im,d=sheet(W,H,(196,160,74),age=9);ink=(96,20,18);q=lambda *p:[x*S for x in p]
    d.rectangle(q(26,26,W-26,H-26),outline=ink,width=10*S);d.rectangle(q(46,46,W-46,H-46),outline=ink,width=3*S);track(d,(W*S/2,210*S),'LANTERN',F(SC,'Bold',128),10*S,ink);track(d,(W*S/2,500*S),'SAFETY MATCHES',F(SC,'Bold',58),8*S,ink)
    c=W/2;d.polygon(q(c-46,270,c+46,270,c+58,410,c-58,410),outline=ink,fill=(222,196,120));d.rectangle(q(c-64,408,c+64,430),fill=ink);d.rectangle(q(c-34,250,c+34,272),fill=ink);d.ellipse(q(c-20,300,c+20,394),fill=ink);d.arc(q(c-34,214,c+34,282),180,360,fill=ink,width=6*S)
    for x in(170,W-170):
        for k in range(8):a=k*math.pi/4;d.line(q(x+26*math.cos(a),340+26*math.sin(a),x+62*math.cos(a),340+62*math.sin(a)),fill=ink,width=8*S)
    return done(im,W,H,'tex/match5.tex')
def dial():
    W=1000;im,d=sheet(W,W,(234,224,196),age=17);ink=(34,26,24);c=W/2*S
    for r,w in((470,10),(448,3),(300,3)):d.ellipse([c-r*S,c-r*S,c+r*S,c+r*S],outline=ink,width=w*S)
    for k in range(60):
        a=k*math.pi/30;r=(448,(420 if k%5 else 404));d.line([c+r[0]*S*math.sin(a),c-r[0]*S*math.cos(a),c+r[1]*S*math.sin(a),c-r[1]*S*math.cos(a)],fill=ink,width=(4 if k%5 else 12)*S)
    f=F(SC,'Bold',82)
    for k,t in enumerate(('XII','I','II','III','IIII','V','VI','VII','VIII','IX','X','XI')):
        a=k*math.pi/6;q=Image.new('L',(260*S,160*S),0);ImageDraw.Draw(q).text((130*S,80*S),t,font=f,fill=255,anchor='mm');q=q.rotate(-math.degrees(a) if not 90<math.degrees(a)<270 else 180-math.degrees(a),Image.BICUBIC,expand=True);im.paste(ink,(int(c+354*S*math.sin(a)-q.width/2),int(c-354*S*math.cos(a)-q.height/2)),q)
    track(d,(c,c-120*S),'FRENCH',F(SC,'Bold',40),8*S,ink);track(d,(c,c+170*S),'SURREY',F(SC,'Bold',28),6*S,ink);return done(im,W,W,'tex/dial5.tex')
def year(y):
    W,H=1000,860;im,d=sheet(W,H,(236,228,204),age=int(y)%50);ink=(38,32,32);q=lambda *p:[x*S for x in p]
    d.rectangle(q(0,0,W,190),fill=(150,34,26));track(d,(W*S/2,132*S),'JUNE',F(SC,'Bold',112),26*S,(236,224,196));track(d,(W*S/2,640*S),y,F(SC,'Bold',372),-2*S,ink)
    for x in(220,W-220):d.ellipse(q(x-20,28,x+20,68),fill=(60,16,14))
    d.line(q(120,730,W-120,730),fill=ink,width=4*S);return done(im,W,H,f'tex/year{y}.tex')
def bell():
    """engraved round the brass: the first channel is how deep"""
    W,H=1600,300;g=Image.new('L',(W,H),0);d=ImageDraw.Draw(g);track(d,(W/2,190),'STRAND SCHOOL',font(SC,'Bold',128),18,255)
    for y in(34,54,250,270):d.line([(0,y),(W,y)],fill=255,width=6)
    save('tex/bell5.tex',np.array(g));return np.array(g)
if __name__=='__main__':
    import cv2
    A=[crossword(k) for k in range(6)][-1:]+[letterhead(),exbook(),matches(),dial()]+[year(str(y)) for y in(1944,1954,1964,1974,1984)][::4]+[np.dstack([g]*3) for g in(bible(),notebook(),bell())]
    h=560;cv2.imwrite('out/_props5.png',np.hstack([cv2.resize(a,(int(a.shape[1]*h/a.shape[0]),h),interpolation=cv2.INTER_AREA) for a in A])[...,::-1])

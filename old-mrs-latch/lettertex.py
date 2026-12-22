"""The address side of a letter to somebody who does not exist. The stamp has the narrator on it."""
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFilter
from tex import font,save
W,H=1700,1010;rg=np.random.RandomState(11)
base=np.ones((H,W,3),float)*np.array([232,221,194.])
yy,xx=np.mgrid[:H,:W]
# the flap's edges show through from the back
def ridge(x0,y0,x1,y1,s):
    d=((xx-x0)*(y1-y0)-(yy-y0)*(x1-x0))/np.hypot(x1-x0,y1-y0);return np.exp(-(d/5.)**2)*s
base-= (ridge(0,0,W/2,H*.60,9)*(xx<W/2)+ridge(W,0,W/2,H*.60,9)*(xx>=W/2))[...,None]
ink=Image.new('L',(W*2,H*2),0)
def hand(t,x,y,z,sp=0,slant=-.10):
    """each letter wobbles a little, like a hurried clerk"""
    f=font('TeX Gyre Chorus','Regular',z*2);d=ImageDraw.Draw(ink);px=x*2
    for i,c in enumerate(t):
        w=d.textlength(c,font=f)
        if c!=' ':
            g=Image.new('L',(int(w)+z*3,z*5),0);ImageDraw.Draw(g).text((z*1.4,z*3.2),c,font=f,fill=255,anchor='ls');s=1+rg.uniform(-.035,.035);g=g.rotate(rg.uniform(-2.2,2.2),Image.BICUBIC,center=(z*1.4,z*3.2)).resize((int(g.width*s),int(g.height*s)),Image.BICUBIC)
            box=(int(px-z*1.4*s),int(y*2-z*3.2*s+rg.uniform(-5,5)+(i*slant)*4));ink.paste(255,box,g)
        px+=w+sp
    return px/2
e=hand('Currer Bell, Esq.',235,470,205,-2)
hand('Haworth',560,690,165,0);hand('Yorkshire',800,868,150,0)
d=ImageDraw.Draw(ink)
def swash(P,w):
    P=np.array(P,float)*2;t=np.linspace(0,1,1600)[:,None];Q=(1-t)**3*P[0]+3*(1-t)**2*t*P[1]+3*(1-t)*t*t*P[2]+t**3*P[3]
    for k,q in enumerate(Q):r=w*(.35+1.2*np.sin(np.pi*k/1599)**1.5);d.ellipse([q[0]-r,q[1]-r,q[0]+r,q[1]+r],fill=255)
swash([(300,528),(700,560),(1050,500),(1330,520)],4.2);swash([(860,905),(1080,925),(1260,885),(1410,900)],3.6)
I=np.array(ink.resize((W,H),Image.BOX)).astype(float)/255
flow=cv2.GaussianBlur(rg.rand(H//6+1,W//6+1),(0,0),6);flow=cv2.resize((flow-flow.min())/(flow.max()-flow.min()),(W,H));I=np.clip(I*(.72+.42*flow),0,1)[...,None]
base=base*(1-I)+np.array([44,31,30.])*I
# the stamp
sw,sh=212,250;S=Image.new('RGB',(sw*3,sh*3),(166,58,42));q=ImageDraw.Draw(S);cr=(233,214,180)
q.rectangle([24,24,sw*3-24,sh*3-24],outline=cr,width=7);f=font('TeX Gyre Adventor','Bold',66);q.text((sw*1.5,82),'POSTAGE',font=f,fill=cr,anchor='mm');q.text((sw*1.5,sh*3-82),'ONE PENNY',font=font('TeX Gyre Adventor','Bold',60),fill=cr,anchor='mm')
q.ellipse([112,140,sw*3-112,sh*3-140],outline=cr,width=6)
from latch import latch
P,holes=latch();u=1.45;ox,oy=sw*1.5+10,300
M=Image.new('L',S.size,0);m=ImageDraw.Draw(M);tf=lambda s:[tuple(p) for p in (s*u+[ox,oy])]
for s in P:m.polygon(tf(s),fill=255)
for s in holes:m.polygon(tf(s),fill=0)
E=Image.new('L',S.size,0);ImageDraw.Draw(E).ellipse([124,152,sw*3-124,sh*3-152],fill=255);M=Image.fromarray(np.minimum(np.array(M),np.array(E)));S.paste(cr,(0,0),M)
S=np.array(S.resize((sw,sh),Image.LANCZOS)).astype(float);x0,y0=W-sw-86,74
S=S*(.93+.14*cv2.resize(rg.rand(40,36),(sw,sh))[...,None]);base[y0:y0+sh,x0:x0+sw]=S;base[y0+sh:y0+sh+5,x0+4:x0+sw+4]*=.80;base[y0+4:y0+sh+4,x0+sw:x0+sw+5]*=.80
# postmark over the corner of the stamp, thin where the ink ran out
K=Image.new('L',(W*2,H*2),0);k=ImageDraw.Draw(K);cx,cy=(x0-58)*2,(y0+150)*2
for r,wd in((190,11),(128,6)):k.ellipse([cx-r,cy-r,cx+r,cy+r],outline=255,width=wd)
f=font('TeX Gyre Adventor','Bold',46)
for i,c in enumerate('LONDON'):
    a=np.radians(-62+i*25);g=Image.new('L',(120,120),0);ImageDraw.Draw(g).text((60,60),c,font=f,fill=255,anchor='mm');g=g.rotate(-np.degrees(a),Image.BICUBIC);K.paste(255,(int(cx+160*np.sin(a)-60),int(cy-160*np.cos(a)-60)),g)
for i in range(4):
    y=cy-70+i*46;k.line([(cx+190,y),(cx+470,y+10*np.sin(i*2))],fill=255,width=10)
K=np.array(K.resize((W,H),Image.BOX)).astype(float)/255;dry=cv2.resize(cv2.GaussianBlur(rg.rand(H//3,W//3),(0,0),1.6),(W,H));dry=np.clip((dry-.40)*7,0,1);K=(K*dry*.82)[...,None];base=base*(1-K)+np.array([38,32,38.])*K
base=np.clip(base+rg.randn(H,W,1)*1.6,0,255).astype(np.uint8);save('tex/letter.tex',base);cv2.imwrite('out/_letter.png',base[...,::-1])

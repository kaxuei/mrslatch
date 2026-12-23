"""Paint for the repair of episode 2: the band around the porridge bowl, in the Norwegian rosemaling way. GOD JUL means Merry Christmas.
Run once: python3 props2.py"""
import numpy as np,cv2,struct,math
from PIL import Image,ImageDraw
from tex import font
from cast import cr,limb,ell
R=np.random.RandomState
def noise(h,w,s,seed,o=3):
    a=np.zeros((h,w),np.float32);k=1.;t=0
    for i in range(o):g=R(seed+i).rand(max(3,int(h/s)+3),max(3,int(w/s)+3)).astype(np.float32);a+=k*cv2.resize(g,(w,h),interpolation=cv2.INTER_CUBIC);t+=k;k*=.5;s=max(1.3,s/2)
    return a/t
W_,H_=5632,640                                                                  # once around the bowl, foot to rim. The front is in the middle
RED,CREAM,OCHRE,GREEN,DARK=(146,42,34),(232,212,168),(206,148,56),(52,92,78),(58,22,24)
def rose():
    A=Image.new('RGB',(W_,H_),(0,0,0));M=Image.new('L',(W_,H_),0);d,m=ImageDraw.Draw(A),ImageDraw.Draw(M)
    def poly(P,c):
        for x in(-W_,0,W_):q=[(p[0]+x,p[1]) for p in P];d.polygon(q,fill=c);m.polygon(q,fill=255)
    top,bot=96,452;poly([(0,top),(W_,top),(W_,bot),(0,bot)],RED)
    for y,t,c in((top-22,9,CREAM),(top+16,5,OCHRE),(bot-16,5,OCHRE),(bot+20,9,CREAM)):poly([(0,y-t),(W_,y-t),(W_,y+t),(0,y+t)],c)
    for i in range(120):x=(i+.5)*W_/120;poly([tuple(p) for p in ell(x,bot+52,9,13)],CREAM if i%2 else OCHRE)
    S=lambda P,w,c:poly([tuple(p) for p in limb(P,w)],c)
    def scroll(x,y,s,f,c,c2):                                                  # one fat C with a curl, a light edge and three leaves
        g=lambda P:[(x+f*a*s,y+b*s) for a,b in P]
        S(g([(0,40),(40,64),(98,50),(120,0),(90,-44),(44,-34),(40,2),(66,10)]),[2*s,13*s,19*s,20*s,16*s,11*s,8*s,9*s],c);S(g([(8,38),(44,56),(92,42),(108,0),(84,-34)]),[1,3.4*s,4.4*s,4*s,1],c2)
        for a,b,e,h in((120,20,168,-26),(110,44,170,28),(86,60,130,84)):S(g([(a,b),((a+e)/2,(b+h)/2-10),(e,h)]),[3*s,9*s,1],c2 if e==170 else OCHRE)
    def bloom(x,y,r):
        for k in range(8):a=k*math.pi/4;poly([tuple(p) for p in ell(x+r*.62*math.cos(a),y+r*.62*math.sin(a),r*.42,r*.25,a)],CREAM);S([(x+r*.2*math.cos(a),y+r*.2*math.sin(a)),(x+r*.9*math.cos(a),y+r*.9*math.sin(a))],[1.2,3.,.8][:2],RED)
        poly([tuple(p) for p in ell(x,y,r*.30,r*.30)],OCHRE);[poly([tuple(p) for p in ell(x+r*.17*math.cos(k),y+r*.17*math.sin(k),r*.045,r*.045)],DARK) for k in np.linspace(0,6.283,7)[:-1]]
    y0=(top+bot)/2
    for c in(W_/2,0.):
        F=font('TeX Gyre Schola','Bold',226);t='GOD JUL'
        if c==W_/2:
            for dd,col in((d,CREAM),(m,255)):dd.text((c,y0+4),t,font=F,fill=col,anchor='mm')
            w=d.textlength(t,font=F)/2
        else:w=40;bloom(c,y0,120)
        for f in(-1,1):
            x=c+f*(w+128);g=lambda P:[(x+f*a,y0+b) for a,b in P]
            S(g([(40,40),(150,104),(290,70),(400,-10),(520,-70)]),[7,8,7,6,4],GREEN);S(g([(40,-40),(130,-112),(250,-122),(330,-96)]),[6,7,5,2],GREEN)       # stems first, everything grows from them
            for a,b,e,h,q in((150,100,196,142,1),(236,88,250,30,-1),(300,64,372,96,1),(410,-16,470,28,1),(440,-34,430,-98,-1),(190,-122,214,-66,1),(258,-122,316,-148,-1)):S(g([(a,b),((a+e)/2+10*q,(b+h)/2),(e,h)]),[3,14,1],GREEN);S(g([(a,b),((a+e)/2+10*q,(b+h)/2),(e,h)]),[.8,3,.6],OCHRE)
            bloom(x,y0,96);scroll(x+f*74,y0-8,1.10,f,CREAM,OCHRE);bloom(x+f*336,y0-92,50);scroll(x+f*330,y0+40,.92,f,OCHRE,CREAM);bloom(x+f*540,y0-78,62);bloom(x+f*486,y0+44,38)
    I=np.array(A).astype(np.float32);K=np.array(M).astype(np.float32)/255;K=cv2.GaussianBlur(K,(0,0),1.2);I=cv2.GaussianBlur(I,(0,0),.8);n=noise(H_,W_,7,3);b=noise(H_,W_,120,9);u=noise(H_,W_,300,21)
    st=np.abs(np.sin((np.arange(H_)[:,None]+18*b)*.55));I*=(.80+.24*n+.10*b)[...,None]*(1-.05*st[...,None])                                             # brush marks
    wear=np.clip((n*.55+b*.55+.24*u-.80)*7,0,1);sc=np.zeros((H_,W_),np.uint8);r=R(5)
    for _ in range(90):x,y,a,l=r.rand()*W_,r.rand()*H_,r.randn()*.5,30+130*r.rand();cv2.line(sc,(int(x),int(y)),(int(x+l*math.cos(a)),int(y+l*math.sin(a))),255,1+int(r.rand()*2.4),cv2.LINE_AA)
    K=K*(1-wear)*(1-.8*cv2.GaussianBlur(sc.astype(np.float32)/255,(0,0),.8));B=np.dstack([I.clip(0,255),K*255]).astype(np.uint8);open('tex/rose.tex','wb').write(struct.pack('<3i',W_,H_,4)+B.tobytes());return B
def brand(name,fn):
    """a cow's name, burned into the pail"""
    A=Image.new('L',(1240,420),0);ImageDraw.Draw(A).text((620,214),name,font=font('TeX Gyre Schola','Bold',250),fill=255,anchor='mm');I=np.array(A).astype(np.float32)/255;n=noise(420,1240,9,7);b=noise(420,1240,60,8);I=cv2.GaussianBlur(I,(0,0),2.2);E=cv2.GaussianBlur(I,(0,0),12)
    K=np.clip(I*(.72+.55*b)*(n>.26)+.38*E*(1-I),0,1);open(fn,'wb').write(struct.pack('<3i',1240,420,1)+(K*255).astype(np.uint8).tobytes())
if __name__=='__main__':
    brand('DAGROS','tex/cow1.tex');brand('ROSLIN','tex/cow2.tex')
    B=rose();k=B[...,3:]/255.;cv2.imwrite('out/_z.png',cv2.resize((B[...,2::-1]*k+np.float32([40,82,140])*(1-k)).astype(np.uint8)[:,1500:4130],None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA))

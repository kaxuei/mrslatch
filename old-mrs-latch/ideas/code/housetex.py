import numpy as np,cv2,struct,math
from PIL import Image,ImageDraw,ImageFont
S=640;W,H=int(1.36*S),int(1.96*S);h=np.full((H,W),.18,np.float32);c=np.zeros((H,W,3),np.float32);c[:]=(.86,.82,.74)
def R(x0,x1,y0,y1,v,col=None,ad=False):
    a=slice(int((1.96-y1)*S),int((1.96-y0)*S));b=slice(int((x0+.68)*S),int((x1+.68)*S));h[a,b]=h[a,b]+v if ad else v
    if col is not None:c[a,b]=col
def cylv(x,r,y0,y1,base,amp):
    a=slice(int((1.96-y1)*S),int((1.96-y0)*S));xs=np.arange(int((x-r+.68)*S),int((x+r+.68)*S));t=((xs/S-.68-x)/r).clip(-1,1);h[a,xs[0]:xs[-1]+1]=base+amp*np.sqrt(1-t*t)
GR=(.33,.355,.40);DK=(.27,.29,.33)
for i in range(4):R(-.68,.68,.10+i*.13,.112+i*.13,.155)                 # rusticated ground floor
R(-.68,.68,0,.06,.24,(.55,.52,.47))
def win(x,y,w,t,ped):
    R(x-w/2-.035,x+w/2+.035,y-.03,y+t+.035,.27);R(x-w/2-.055,x+w/2+.055,y-.045,y-.018,.36);R(x-w/2,x+w/2,y,y+t,.05,GR)
    R(x-.008,x+.008,y,y+t,.085,(.62,.61,.58));R(x-w/2,x+w/2,y+t*.5-.008,y+t*.5+.008,.10,(.62,.61,.58))
    R(x-w/2-.06,x+w/2+.06,y+t+.035,y+t+.062,.40)
    if ped==1:
        for k in range(24):q=k/24;R(x-(w/2+.06)*(1-q),x+(w/2+.06)*(1-q),y+t+.062+q*.05,y+t+.062+q*.05+.004,.36)
for x in(-.42,0,.42):win(x,.86,.19,.32,1);win(x,1.38,.17,.24,0)
win(.36,.20,.20,.34,0)
R(-.68,.68,.665,.70,.52);R(-.68,.68,.64,.665,.40);R(-.68,.68,1.285,1.31,.36);R(-.68,.68,1.70,1.725,.40);R(-.68,.68,1.725,1.76,.55);R(-.68,.68,1.76,1.785,.66);R(-.68,.68,1.785,1.90,.26);R(-.68,.68,1.90,1.925,.40);R(-.68,.68,1.925,1.96,.30)
for i in range(22):R(-.665+i*.0625,-.640+i*.0625,1.70,1.727,.50)             # dentils
for i in range(26):cylv(-.645+i*.0515,.014,.70,.80,.30,.22)                     # balustrade
R(-.68,.68,.80,.822,.54)
for x in(-.56,-.08):R(x-.055,x+.055,0,.07,.95);cylv(x,.040,.07,.56,.60,.36);R(x-.052,x+.052,.555,.585,.95);R(x-.045,x+.045,.05,.085,.92)       # the porch
R(-.64,0,.585,.665,.88);R(-.66,.02,.655,.685,1.0);R(-.64,0,0,.035,.90,(.60,.57,.51));R(-.55,-.09,.035,.07,.66,(.62,.59,.53))
R(-.505,-.135,.07,.585,.02,(.80,.76,.68));R(-.47,-.17,.07,.50,.04,(.030,.040,.036));R(-.46,-.18,.505,.57,.05,GR)
for a in(-.445,-.305):
    for b,d in((.10,.13),(.27,.20)):R(a,a+.11,b,b+d,.075);R(a+.012,a+.098,b+.012,b+d-.012,.045)
R(-.33,-.31,.24,.26,.13,(.80,.56,.22))
im=Image.new('L',(W,H),0);f=ImageFont.truetype('/usr/share/texmf/fonts/opentype/public/tex-gyre/texgyretermes-bold.otf',34) if __import__('os').path.exists('/usr/share/texmf/fonts/opentype/public/tex-gyre/texgyretermes-bold.otf') else ImageFont.load_default(34);ImageDraw.Draw(im).text(((-.32+.68)*S,(1.96-.465)*S),'23',font=f,fill=255,anchor='mm');m=np.array(im)>120;c[m]=(.80,.56,.22);h[m]=.09
r=np.random.RandomState(3);n=cv2.GaussianBlur(r.randn(H,W).astype(np.float32),(0,0),22);n/=n.std();st=cv2.GaussianBlur(r.randn(H,W).astype(np.float32),(33,241),5,None,60);st/=st.std();h2=cv2.GaussianBlur(h,(0,0),7);occ=np.clip((h2-h)*3.2,0,.6)
c*=(1-.09*n.clip(0,2)-.10*st.clip(0,2.2))[...,None];c*=(1-occ)[...,None];y=np.arange(H)[:,None]/H;c*=(1-.30*np.clip((y-.86)/.14,0,1)*(.6+.4*n.clip(-1,1)))[...,None]
h=cv2.GaussianBlur(h,(0,0),2.2);o=(h.clip(0,1)*255).astype(np.uint8);open('house.tex','wb').write(struct.pack('<3i',W,H,1)+o.tobytes());k=(c.clip(0,1)**(1/2.2)*255).astype(np.uint8);open('housec.tex','wb').write(struct.pack('<3i',W,H,3)+k.tobytes());cv2.imwrite('house.png',np.hstack([cv2.cvtColor(o,cv2.COLOR_GRAY2BGR),k[...,::-1]]))
# a ball ticket
W2,H2=620,380;t=Image.new('RGB',(W2,H2),(214,196,158));d=ImageDraw.Draw(t);F=lambda n,z:ImageFont.truetype(f.path.replace('termes-bold',n),z) if hasattr(f,'path') and isinstance(f.path,str) else ImageFont.load_default(z)
for q in(16,24):d.rectangle((q,q,W2-q,H2-q),outline=(90,40,30),width=3)
d.text((W2//2,92),'GRAND BALL',font=F('termes-bold',62),fill=(80,30,24),anchor='mm');d.text((W2//2,176),'23 Leinster Gardens',font=F('termes-italic',46),fill=(60,40,34),anchor='mm');d.text((W2//2,236),'Evening dress',font=F('termes-italic',36),fill=(60,40,34),anchor='mm');d.text((W2//2,306),'TEN GUINEAS',font=F('termes-bold',42),fill=(80,30,24),anchor='mm')
a=np.array(t).astype(np.float32);nn=cv2.GaussianBlur(r.randn(H2,W2).astype(np.float32),(0,0),14);nn/=nn.std();a*=(1-.05*nn.clip(-1,2))[...,None];open('ticket.tex','wb').write(struct.pack('<3i',W2,H2,3)+a.clip(0,255).astype(np.uint8).tobytes());cv2.imwrite('ticket.png',a[...,::-1])

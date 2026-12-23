import numpy as np,cv2,struct,math
N=900;Hm=np.full((N,N),.10,np.float32);Y,X=np.mgrid[0:N,0:N].astype(np.float32);U=(X/N-.5)*2;V=(.5-Y/N)*2
def put(h,m):global_=None;np.maximum(Hm,np.where(m,h,0),out=Hm)
def over(h,m):Hm[m]=h[m]
def cap(a,b,wa,wb,base,amp,groove=0.,barb=0.):
    a=np.array(a);b=np.array(b);d=b-a;L=np.hypot(*d);t=np.clip(((U-a[0])*d[0]+(V-a[1])*d[1])/L/L,0,1);px=U-a[0]-t*d[0];py=V-a[1]-t*d[1];r=np.hypot(px,py);s=(px*-d[1]+py*d[0])/L;w=wa+(wb-wa)*t;q=np.clip(1-(r/w)**2,0,1);h=base+amp*np.sqrt(q)
    if groove:h-=groove*np.exp(-(s/.006)**2)
    if barb:h-=barb*(.5+.5*np.sin((t*L*150)+np.abs(s)*110))*(np.abs(s)>.008)
    m=r<w;Hm[m]=h[m]
R=np.hypot(U,V)
# border
m=(R>.80)&(R<.975);Hm[m]=(.42+.18*np.sqrt(np.clip(1-((R-.888)/.09)**2,0,1)))[m]
for i in range(64):a=i*2*math.pi/64;cap((.888*math.cos(a),.888*math.sin(a)),(.888*math.cos(a)+.001,.888*math.sin(a)),.030,.030,.52,.30)
def wing(f):
    S=lambda x,y:(f*x,y)
    for row,(n,l0,l1,w,b) in enumerate(((11,.50,.40,.050,.24),(9,.34,.26,.046,.34),(8,.20,.16,.042,.44))):
        for i in range(n):
            q=i/(n-1);an=math.radians(108-150*q+row*4);sx,sy=.15+.24*math.sin(q*2.2)*.55,.30-.36*q+.10*math.sin(q*3);l=l0+(l1-l0)*q
            if row==0:l*=1.0+.10*math.sin(q*3.1)
            cap(S(sx,sy),S(sx+l*math.cos(an)*.98,sy+l*math.sin(an)*.92),w*.7,w,b,.20,.10,.03)
    cap(S(.10,.22),S(.24,.38),.075,.060,.52,.26);cap(S(.24,.38),S(.27,.56),.060,.040,.52,.24)
wing(1);wing(-1)
for i in range(7):q=(i-3)/3;cap((q*.05,-.34),(q*.21,-.70+.05*abs(q)),.040,.052,.30+.03*(3-abs(i-3)),.18,.09,.03)
cap((-.10,-.30),(-.25,-.46),.075,.045,.40,.24);cap((.10,-.30),(.25,-.46),.075,.045,.40,.24)
for f in(1,-1):
    for a in(-150,-100,-60,-20):cap((f*.26,-.47),(f*.26+.075*math.cos(math.radians(a)),-.47+.075*math.sin(math.radians(a))),.020,.010,.55,.18)
cap((-.62,-.36),(-.12,-.52),.012,.012,.34,.16)
for i in range(13):q=i/12;x=-.62+.44*q;y=-.36-.16*q*.9;s=1 if i%2 else -1;cap((x,y),(x-.05,y+s*.085),.020,.012,.36,.20,.05)
for i in range(9):q=(i-4)*.026;cap((.10,-.50+q*.3),(.60,-.40+q*1.6),.008,.008,.40+.01*(i%3),.14);cap((.60,-.40+q*1.6),(.66,-.385+q*1.75),.024,.006,.44,.16)
cap((0,.20),(0,-.28),.175,.120,.46,.24)                               # body
sh=(np.abs(U)<.150*np.where(V>-.10,1,np.sqrt(np.clip(1-((-.10-V)/.24)**2,0,1))))&(V<.15)&(V>-.34)
e=cv2.distanceTransform(sh.astype(np.uint8),cv2.DIST_L2,5)/N*2;h=.70+.16*np.clip(e/.02,0,1)
st=(np.sin(U/.150*math.pi*6.5)>0)&(V<.045);h=np.where(st&(e>.012),h-.10,h);h=np.where((np.abs(V-.045)<.006),h-.12,h);Hm[sh]=h[sh]
cap((0,.22),(-.02,.42),.100,.080,.54,.26);cap((-.02,.44),(-.045,.47),.085,.070,.60,.28);cap((-.09,.465),(-.165,.445),.042,.022,.64,.22);cap((-.165,.445),(-.172,.405),.022,.006,.64,.18)
for i in range(16):a=.7+i*1.9;cap((.0+.055*math.cos(a)*(i%4)/3,.27+.012*i),(.0+.055*math.cos(a)*(i%4)/3,.24+.012*i),.018,.010,.74,.10)
m=np.hypot(U+.068,V-.482)<.013;Hm[m]=.52
for r,n in((0,1),(.052,6),(.100,6)):
    for i in range(n):a=i*2*math.pi/n+(r>.06)*.52;cap((r*math.cos(a),.665+r*math.sin(a)*.8),(r*math.cos(a)+.001,.665+r*math.sin(a)*.8),.017,.017,.34,.26)
Hm=cv2.GaussianBlur(Hm,(0,0),1.6);Hm+=.012*cv2.GaussianBlur(np.random.RandomState(1).randn(N,N).astype(np.float32),(0,0),3)*3
o=(np.clip(Hm,0,1)*255).astype(np.uint8);open('seal.tex','wb').write(struct.pack('<3i',N,N,1)+o.tobytes());cv2.imwrite('seal.png',o)

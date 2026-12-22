import numpy as np,struct,sys,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import subprocess
def font(fam,style,size):
    p=subprocess.run(['fc-match','-f','%{file}',f'{fam}:style={style}'],capture_output=True,text=True).stdout;return ImageFont.truetype(p,size)
def save(fn,arr):
    arr=np.asarray(arr,np.uint8);arr=arr[...,None] if arr.ndim==2 else arr
    open(fn,'wb').write(struct.pack('<3i',arr.shape[1],arr.shape[0],arr.shape[2])+arr.tobytes())
def track(d,xy,t,f,sp,fill,anchor='c'):
    w=sum(d.textlength(c,font=f)+sp for c in t)-sp;x=xy[0]-(w/2 if anchor=='c' else 0)
    for c in t:d.text((x,xy[1]),c,font=f,fill=fill,anchor='ls');x+=d.textlength(c,font=f)+sp
    return w
def cover(fn,ratio,title,name,style):
    W=1100;H=int(W/ratio);g=Image.new('L',(W,H),0);d=ImageDraw.Draw(g);h=Image.new('L',(W,H),128);e=ImageDraw.Draw(h)
    # blind-stamped border pressed into the cloth, gold only where the eye should go
    m=78
    for k,wd in ((0,9),(22,4)):e.rectangle([m+k,m+k,W-m-k,H-m-k],outline=40,width=wd)
    cx=W/2
    if style==0:
        for sx in(0,1):
            for sy in(0,1):
                X=m+60 if sx==0 else W-m-60;Y=m+60 if sy==0 else H-m-60
                for r in(46,32,18):e.ellipse([X-r,Y-r,X+r,Y+r],outline=40,width=6)
    if style==1:
        for i in range(9):
            y=m+34+i*((H-2*m-68)/8)
            for X in(m+12,W-m-12):e.polygon([(X,y-16),(X+11,y),(X,y+16),(X-11,y)],fill=40)
    if style==2:
        for sx in(1,-1):
            for sy in(1,-1):
                X=m+30 if sx==1 else W-m-30;Y=m+30 if sy==1 else H-m-30
                for q in range(5):
                    ang=math.radians(9+q*18);L=118-10*abs(q-2);x1,y1=X+sx*L*math.cos(ang),Y+sy*L*math.sin(ang);e.line([X,Y,x1,y1],fill=40,width=7);e.ellipse([x1-9,y1-9,x1+9,y1+9],fill=40)
    F1=font('Latin Modern Roman Caps','10 Regular',92) if False else font('TeX Gyre Schola','Bold',84)
    F2=font('Latin Modern Roman','10 Bold',225)
    t=title.split('|');y=H*.20
    for l in t:track(d,(cx,y),l,F1,8,255);y+=104
    d.line([(cx-120,y-44),(cx+120,y-44)],fill=255,width=7)
    a,b=name.split(' ')
    def fit(s,mx):
        z=300
        while z>60:
            f=font('Latin Modern Roman','10 Bold',z)
            if sum(d.textlength(c,font=f)+4 for c in s)<mx:return f,z
            z-=4
    f,z=fit(a,W-2*m-110);yy=H*.60;track(d,(cx,yy),a,f,4,255);f2=font('Latin Modern Roman','10 Bold',z);track(d,(cx,yy+z*.92),b,f2,10,255)
    h=np.array(h).astype(float)-np.array(g).astype(float)*.22;h=np.array(Image.fromarray(np.clip(h,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2)))
    save(fn,np.dstack([np.array(g),h]));Image.fromarray(np.array(g)).save(fn+'.png')
def wall(fn,lines,size,x,y,lead,fam='TeX Gyre Adventor',style='Bold',sp=-4.5):
    # 6 x 10 world units, 300 px a unit
    im=Image.new('L',(1800,3000),0);d=ImageDraw.Draw(im);f=font(fam,style,size)
    for i,l in enumerate(lines):track(d,((x+3)*300,(10-y)*300+i*lead),l,f,sp,255,'l')
    save(fn,np.array(im))
if __name__=='__main__':
    cover('tex/currer.tex',1.10/1.66,'JANE|EYRE','CURRER BELL',0)
    cover('tex/ellis.tex',1.16/1.90,'WUTHERING|HEIGHTS','ELLIS BELL',1)
    cover('tex/acton.tex',1.02/1.56,'AGNES|GREY','ACTON BELL',2)
    pass

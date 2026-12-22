"""Printed things: the crossword page and the boy's notebook. The grid is our own; the real names came up over a month of puzzles."""
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from tex import font,save,track
N=11
WORDS=[('UTAH',(0,8),(1,0)),('OMAHA',(3,5),(0,1)),('OVERLORD',(5,2),(0,1)),('MULBERRY',(3,6),(1,0)),('NEPTUNE',(4,4),(1,0))]
CELL={}
for w,(r,c),(dr,dc) in WORDS:
    for i,ch in enumerate(w):
        k=(r+dr*i,c+dc*i);assert CELL.get(k,ch)==ch,(w,k);CELL[k]=ch
OPEN=set(CELL)|{(0,0),(0,1),(0,2),(0,3),(0,4),(1,0),(2,0),(2,1),(2,2),(3,0),(1,2),(10,8),(10,9),(10,10),(10,7),(9,10),(8,10),(8,9),(8,8),(7,10),(9,8),(5,0),(6,0),(7,0),(7,1),(7,2),(5,10),(4,10),(3,10),(2,10),(9,1),(9,2),(10,1),(10,2),(10,0)}
def crossword():
    W=1720;H=1620;S=2;rg=np.random.RandomState(4);im=Image.new('RGB',(W*S,H*S),(226,215,188));d=ImageDraw.Draw(im);ink=(38,32,30);F=lambda f,s,z:font(f,s,z*S)
    track(d,(W*S/2,150*S),'CROSSWORD',F('TeX Gyre Schola','Bold',128),14*S,ink)
    d.line([(90*S,200*S),((W-90)*S,200*S)],fill=ink,width=7*S);d.line([(90*S,216*S),((W-90)*S,216*S)],fill=ink,width=2*S)
    track(d,(W*S/2,262*S),'MAY 1944',F('TeX Gyre Schola','Bold',38),8*S,ink)
    g=100;x0=92;y0=320;d.rectangle([(x0-8)*S,(y0-8)*S,(x0+N*g+8)*S,(y0+N*g+8)*S],fill=ink);num=1
    for r in range(N):
        for c in range(N):
            if (r,c) in OPEN:
                d.rectangle([(x0+c*g+3)*S,(y0+r*g+3)*S,(x0+c*g+g-3)*S,(y0+r*g+g-3)*S],fill=(236,227,203))
                if ((r-1,c) not in OPEN and (r+1,c) in OPEN) or ((r,c-1) not in OPEN and (r,c+1) in OPEN):d.text(((x0+c*g+9)*S,(y0+r*g+6)*S),str(num),font=F('TeX Gyre Schola','Regular',25),fill=ink);num+=1
    pen=(62,66,86)
    for i,ch in enumerate('UTAH'):d.text(((x0+8*g+50+rg.randint(-4,4))*S,(y0+i*g+84+rg.randint(-3,3))*S),ch,font=F('TeX Gyre Chorus','Regular',86),fill=pen,anchor='ms')
    X=x0+N*g+46
    for part,yy in(('ACROSS',352),('DOWN',900)):
        d.text((X*S,yy*S),part,font=F('TeX Gyre Schola','Bold',42),fill=ink);y=yy+66
        for k in range(9):
            d.text((X*S,(y-2)*S),str(k*2+1+(part=='DOWN')),font=F('TeX Gyre Schola','Bold',24),fill=ink)
            for j in range(2 if k%3 else 1):
                x=X+44
                while x<W-96-(120 if j else 0):
                    w=rg.randint(22,64);w=min(w,W-92-x);d.rounded_rectangle([x*S,(y+8)*S,(x+w)*S,(y+17)*S],3*S,fill=(98,88,80));x+=w+11
                y+=25
            y+=20
    a=np.array(im.resize((W,H),Image.LANCZOS)).astype(float);yy,xx=np.mgrid[:H,:W]
    a*=1-.05*np.exp(-((yy-H*.5)/7.)**2)[...,None]-.03*np.exp(-((xx-W*.5)/6.)**2)[...,None];a=a*(.985+.03*np.random.RandomState(2).rand(H,W,1));save('tex/crossword.tex',np.clip(a,0,255));Image.fromarray(np.clip(a,0,255).astype(np.uint8)).resize((W//2,H//2)).save('out/_cw.png')
def notebook():
    W=1000;H=int(W*1.34/1.02);g=Image.new('L',(W,H),0);d=ImageDraw.Draw(g);h=Image.new('L',(W,H),128)
    d.rectangle([130,300,W-130,740],outline=255,width=9);d.rectangle([150,320,W-150,720],outline=255,width=3)
    track(d,(W/2,430),'NAME',font('TeX Gyre Schola','Bold',46),10,255);d.text((W/2,555),'R. French',font=font('TeX Gyre Chorus','Regular',170),fill=255,anchor='ms');d.line([(210,590),(W-210,590)],fill=255,width=4)
    track(d,(W/2,680),'NOTES',font('TeX Gyre Schola','Bold',56),16,255);track(d,(W/2,190),'EXERCISE BOOK',font('TeX Gyre Schola','Bold',74),10,255)
    save('tex/notebook.tex',np.dstack([np.array(g),np.array(h)]))
if __name__=='__main__':crossword();notebook()

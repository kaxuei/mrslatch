"""Episode 5: The crossword spy. Surrey, May 1944."""
from eng import *
import eng
push=eng.push
from mixlib import layout,build,bed
from props import N as GN,CELL,OPEN,WORDS
import sfx2 as fx,sound as sd
L=[('In nineteen forty-four, this crossword looked like a spy.','v5a',4.65,9.03,.15),('It printed the secret names for D-Day.','v5a',10.21,12.74,1.25),('Utah.','v5a',13.60,14.27,.65),('Omaha.','v5a',14.92,15.53,.50),('Overlord.','v5a',16.22,17.02,.50),('Mulberry.','v5a',17.54,18.41,.50),('Neptune.','v5a',18.95,19.74,.50),
('The invasion was five days away.','v5a',20.53,22.77,1.15),('So the spy hunters went to find the man who made it.','v5b',5.19,9.96,1.55),('He was a headmaster.','v5b',12.00,13.49,.95),('He asked them if there was a law against words.','v5b',15.55,18.68,.80),
('They let him go.','vx',29.87,30.66,1.15),('But he let his pupils fill in his puzzles.','v5b',22.89,27.05,1.05),('One of them, Ronald, was fourteen.','vx',19.43,22.74,.75),('He had been listening to the soldiers camped by the school.','vx',24.59,28.10,.70),
('The headmaster read his notebook, and told him to burn it.','v5c',5.59,10.24,1.35),('He made him swear never to tell.','v5c',11.64,14.58,1.15),('Ronald kept that secret for forty years.','v5c',16.41,19.67,1.95),('He was fifty-four when he finally told.','v5c',21.24,23.71,.90),('Now you know too.','v5c',25.68,26.92,1.90)]
V,E=layout(L);SW=(E[0]+.08,E[0]+1.02);DESK=V[8]-.40;UP=V[9]-.12;GO=V[11]+.55;PUP=V[12]-.25;RON=V[13]-.10;SOL=V[14]-.15;STUDY=V[15]-.45;BURN=V[15]+2.95;SWR=V[16]-.10;OLD=V[17]-.45;TELL=V[18]+.55;YOU=E[18]+.35;KEYV=E[18]+1.42;END=round((E[19]+1.8)*24)/24
KK=[V[16]+1.15,V[16]+2.05];FLIPS=[V[17]+1.15,V[17]+2.10]
def pp(who,x,u,dy,f=1,nod=0.,b=0.):return up(place(person(who,0,nod,b),x,u,f),dy)
def kd(w_,x,u,dy,f=1,nod=0.,b=0.):return up(place(small(w_,nod,b),x,u,f),dy)
def mass(y):return [np.array([[-3.4,-.4],[-3.4,y],[3.4,y],[3.4,-.4]])]
def flame(x,y,s,t,k=0):
    w=lambda a:.10*math.sin(t*a+k);return cr([(x-.30*s,y),(x-.36*s+w(11)*s,y+.42*s),(x-.16*s+w(17)*s,y+.70*s),(x-.20*s+w(13)*s,y+1.05*s),(x+w(9)*1.6*s,y+(1.45+.15*math.sin(t*19+k))*s),(x+.14*s+w(15)*s,y+.98*s),(x+.32*s+w(12)*s,y+.72*s),(x+.38*s+w(10)*s,y+.36*s),(x+.28*s,y)],n=6)
def grid(cx,top,c,upto,t,scale=1.):
    """the crossword as a shadow: dark block, thin lines of light, letters dropping in"""
    x0=cx-c*GN/2;D=[R(x0-.07,x0+c*GN+.07,top-c*GN-.07,top+.07)];Li=[];g=.022
    for (r,k) in OPEN:
        x=x0+k*c;y=top-(r+1)*c
        for q in(R(x,x+c,y,y+g),R(x,x+c,y+c-g,y+c),R(x,x+g,y,y+c),R(x+c-g,x+c,y,y+c)):Li.append(q)
    W_l=[]
    for w_,(r,k),(dr,dc) in WORDS:
        if w_ not in upto:continue
        for i,ch in enumerate(w_):
            a=upto[w_]+i*.055
            if t>=a:W_l.append((ch,x0+(k+dc*i+.5)*c,top-(r+dr*i+1)*c+c*.22+(.10*c if t<a+.05 else 0),c*.76))
    return D,Li,W_l
def boat(x,y,s):return [np.array([[x+s*a,y+s*b] for a,b in [(-1,.0),(-.86,-.24),(.84,-.24),(1.0,.05),(.62,.05),(.60,.22),(.30,.22),(.28,.44),(.10,.44),(.09,.70),(.04,.70),(.03,.44),(-.10,.44),(-.12,.20),(-.42,.20),(-.44,.05)]])]
def zoom(D,Li,LW,G,k,dy=0.,dx=0.):
    g=lambda q:(q-[0,G])*k+[dx,G+dy];return [D[0]]+[g(q) for q in D[1:]],[g(q) for q in Li],[(c,x*k+dx,(y-G)*k+G+dy,z*k) for c,x,y,z in LW]
class Cross(Show):
    name='ep5';END=END
    def __init__(s):
        super().__init__();e=lambda z:cards2([],[],z=z);s.k2=s.sprites('dkK','dk',e(LO),prm(-1.2),2,(1420,1620));s.ke=s.sprites('phE','ph',e(HI),prm(-1.2,lr=.05),1,(1240,1540))
    def frame(s,t,t2,seed):
        D=[];Li=[];Wd=[];LW=[];b=br(t2,3.);pl=lambda lx=-1.2:prm(lx,seed=seed);ph=prm(-1.2,lr=.05,seed=seed);MOUTH.clear();ov=[]
        nm={'UTAH':V[2],'OMAHA':V[3],'OVERLORD':V[4],'MULBERRY':V[5],'NEPTUNE':V[6]}
        def lett(cs):                                                         # letters are light too, drawn all at once
            if LW:T=words(LW);a=cs[1][0];cs[1][0]=(*a[:5],np.maximum(a[5],T))
            return cs
        if t<DESK:                                                            # ---- the page
            p=swp(t,SW);lx=s.swing(p,'ppR','ppL','W');e=ss(0,1,p);k=max(abs(math.cos(math.pi*e)),.02) if 0<p<1 else 1.
            if e<.5:
                nd=snap(t2,(0,.04),(1.2,-.10),(2.0,.12),(2.9,-.04),(3.7,.10));x=-.06;f_=1 if t2<2.05 or t2>3.3 else -1;D+=sq(pp('spy',x,.0092,.06,f_,nd,b),k,1,(x,0));D+=sq([cr([(-1.18,-.4),(-1.32,1.4),(-1.20,2.2),(-.80,2.72),(-.2,2.9),(.3,2.9),(.80,2.70),(1.14,2.2),(1.28,1.4),(1.16,-.4)],n=8)],k,1,(0,0))
                Wd=[(lines('In 1944, this','crossword looked','like a spy.',x=0.,y=2.44,s=.285,dy=.355),1. if t<SW[0]-.04 else shut(t,-9,SW[0]+.12))]
            else:
                c=.315;gone=ss(V[7]-.55,V[7]-.05,t2);top=5.30;ud={k_:a-.04 for k_,a in nm.items()}
                dg,lg,lw=grid(0.,top,c,ud,t2)
                D+=sq(dg,k,1,(0,0));Li+=sq(lg,k,1,(0,0));LW=[(ch,x_*k,y_,z_) for ch,x_,y_,z_ in lw] if k>.6 else []
                D+=[R(-1.80,1.80,-.4,1.80)];FL=V[7]-.34
                Wd=[(lines('It printed the secret','names for D-Day.',y=5.02,s=.30,dy=.36),shut(t,V[1]-.02,V[2]-.10)),(lines('The invasion was','five days away.',y=2.26,s=.34,dy=.40),shut(t,V[7]-.02,DESK-.08))]
                if t<V[2]-.10:y0=top-c*3+.008;Li=[q for q in Li if q[:,1].max()<y0]
                if t2>=FL:                                                    # five ships for five days, under their balloons
                    z=(t2-FL)/.30;kk_=max(abs(math.cos(math.pi*z)),.02) if z<1 else 1.
                    if z<.5:D=sq(D,kk_,1,(0,0));Li=sq(Li,kk_,1,(0,0));LW=[(ch,x_*kk_,y_,z_) for ch,x_,y_,z_ in LW] if kk_>.6 else []
                    else:
                        LW=[];Li=[];xs=np.linspace(-3.4,3.4,90);D=[np.vstack([np.stack([xs,2.66+.045*np.sin(xs*4.2+t2*3.)+.02*np.sin(xs*9-t2*4)],1),[[3.4,-.4],[-3.4,-.4]]])]
                        for j in range(5):
                            o=out((t2-FL-.16-.13*j)/.75);bx=-1.84+.92*j+4.6*(1-o)-.05*(t2-FL);by=2.80+.035*math.sin(t2*3+j*1.7);D+=[(q-[bx,by])*[1,1.55]+[bx,by] for q in boat(bx,by,.42)]
                            if j%2==0:gx=bx+.10+.05*math.sin(t2*1.3+j);gy=4.25+.22*(j==2)+.05*math.sin(t2*1.7+j);D+=[ell(gx,gy,.30,.155),np.array([[gx-.24,gy],[gx-.42,gy+.13],[gx-.38,gy],[gx-.42,gy-.13]]),np.array([[gx-.008,gy-.1],[gx+.008,gy-.1],[bx+.012,by+.45],[bx-.012,by+.45]])]
            f=s.draw((round(lx,3),seed,tuple(o for _,o in Wd),len(LW)),lambda:lett_words(cards2(D,Li,[],over=ov,z=LO),LW,Wd),pl(lx));return push(f,1.012+.030*t/DESK,860)
        if t<STUDY:                                                           # ---- the school
            s.use('dk');T0=DESK;G=2.42;D+=mass(G);u=.0060
            if t<PUP:
                lv=ss(GO,GO+.95,t2);st=t2<V[8]+1.7 or lv>0;x1=cv(t2,(T0,-3.6),(V[8]+1.7,-1.55))-2.6*lv;x2=cv(t2,(T0,-2.9),(V[8]+1.7,-.80))-2.6*lv;bob=.05*abs(math.sin(t2*8.5)) if st else 0;lean=snap(t2,(0,.04),(UP+.35,.20),(V[10]+2.4,-.10),(V[10]+3.3,.10),(V[11]+.1,-.05));fc=1 if lv==0 else -1;pair=on(t2,E[10]+.05,V[11]-.05)
                D+=pp('agent1',x1,u,.42+bob,fc,lean*.7,b);D+=pp('agent2',x2,u,.34+.05*abs(math.sin(t2*8.5+1.5)) if st else .34,-1 if pair and fc>0 else fc,lean,1-b)
                r=out((t2-UP)/.32)
                if r>0:
                    tk=on(t2,V[10]+.25,E[10]);MOUTH['head']=.25+.75*abs(math.sin(t2*8.7)) if tk else 0.;nd=snap(t2,(0,0),(UP+.5,-.12),(V[10],-.20),(V[10]+1.2,-.08),(E[10]-.4,-.24),(V[11]+.2,.05),(GO+.3,.14));D+=up(place(headm(nd,b),1.25,u,-1),.40-2.6*(1-r)+(.04*abs(math.sin(t2*8.7)) if tk else 0))
                    if tk or on(t2,E[10],V[11]+.1):a=.35*math.sin(t2*7) if tk else .1;D+=turn([limb([(1.10,2.35),(.72,2.52),(.42,2.90)],[.17,.13,.085]),limb([(.44,2.88),(.38,3.06),(.30,3.26)],[.07,.05,.028])],-a*.35,(1.10,2.35))
                Wd=[(lines('So the spy hunters','went to find',y=2.04,s=.32,dy=.37),shut(t,V[8]-.02,V[8]+2.34)),(lines('the man','who made it.',y=2.04,s=.32,dy=.37),shut(t,V[8]+2.38,V[9]-.12)),(lines('He was a headmaster.',y=1.90,s=.31),shut(t,V[9]-.02,V[10]-.10)),(lines('He asked them if there','was a law against words.',y=2.04,s=.275,dy=.35),shut(t,V[10]-.02,V[11]-.12)),(lines('They let him go.',y=1.90,s=.34),shut(t,V[11]-.02,PUP-.06))]
            elif t<SOL:
                wh=[('pupil2',-1.62,.0047),('boy',-.90,.0044),('ronboy',-.18,.0047),('pupil2',.54,.0043)];one=out((t2-RON)/.40) if t2>RON else 0.
                D+=up(place(headm(snap(t2,(0,.10),(V[12]+2.0,.20),(RON+.2,.05)),b),1.50,.0066,-1),.22-3.*one)
                for i,(w_,x,u_) in enumerate(wh):
                    r=out((t2-PUP-.08*i)/.28);isr=i==2;x_=x+(0. if not isr else .16*one);u2=u_*(1+.42*one) if isr else u_;dy=(1.62-390*u_+1.02) if not isr else (2.64-390*u2)
                    wr=.10*max(0,math.sin(t2*9+i*2.1)) if t2<RON else 0;D+=kd(w_,x_,u2,dy-2.2*(1-r)-(0 if isr else 3.0*one),1,(.16+wr) if t2<RON else snap(t2,(0,.1),(RON+.4,-.08),(V[13]+1.6,.10),(V[13]+2.3,-.04)),b)
                    if t2<RON and r>.9:D+=turn([limb([(x_+.22,2.62),(x_+.40,2.80),(x_+.44,3.02)],[.030,.030,.022])],.35*math.sin(t2*9+i*2.1),(x_+.22,2.62))
                q=int(max(0,(t2-V[12]-.6)/.22))                               # squares filling themselves in along the desk
                Wd=[(lines('But he let his pupils',y=2.04,s=.30),shut(t,V[12]-.02,RON-.06)),(lines('fill in his puzzles.',y=1.68,s=.30),shut(t,V[12]+2.15,RON-.06)),(lines('One of them, Ronald,',y=2.04,s=.31),shut(t,V[13]-.02,SOL-.06)),(lines('was fourteen.',y=1.67,s=.31),shut(t,V[13]+2.10,SOL-.06))]
            else:
                a1=.5+.5*math.sin(t2*14);MOUTH['soldier']=a1*.9;D+=pp('soldier',1.42,.0062,.30,-1,.05*math.sin(t2*3),b);MOUTH['soldier']=(1-a1)*.7;D+=pp('soldier',2.02,.0060,.44,-1,.05*math.sin(t2*3+1),b) if False else []
                D+=kd('ronboy',-1.20,.0060,.36,1,snap(t2,(0,.0),(SOL+.35,.16),(V[14]+1.3,.06),(V[14]+2.4,.20)),b)
                D+=[limb([(-1.15,2.62),(-.70,2.72),(-.82,3.16)],[.14,.11,.07]),cr([(-.92,3.14),(-.76,3.10),(-.66,3.30),(-.70,3.48),(-.84,3.44)],n=5)] # a hand behind his ear
                tr=[('OMAHA',V[14]+.35),('UTAH',V[14]+1.55),('NEPTUNE',V[14]+2.60)]
                for w_,a in tr:                                               # words float over as lit squares and drop into his notebook
                    d=(t2-a)*2.35
                    for i,ch in enumerate(w_):
                        zz=(d-.27*i)/1.55
                        if 0<zz<1:c=.27*min(1,zz*9)*(1 if zz<.88 else max(.05,(1-zz)/.12));xx=.80-1.55*zz;y=3.42+.62*math.sin(math.pi*zz)-.42*zz;D+=[R(xx-c/2-.005,xx+c/2+.005,y-c/2,y+c/2)];LW.append((ch,xx,y-c*.27,c*.80)) if c>.08 else None
                D+=turn([R(-.92,-.26,2.40,2.92)],.10,(-.6,2.4))
                Wd=[(lines('He had been listening',y=2.04,s=.30),shut(t,V[14]-.02,STUDY-.06)),(lines('to the soldiers.',y=1.68,s=.30),0.),(lines('to the soldiers camped',y=1.72,s=.27),shut(t,V[14]+1.28,STUDY-.06)),(lines('by the school.',y=1.42,s=.27),shut(t,V[14]+2.28,STUDY-.06))]
            D,Li,LW=zoom(D,Li,LW,G,1.20,.02,-.22 if PUP<=t<SOL else -.10 if t<PUP else 0.);f=s.draw((seed,tuple(o for _,o in Wd),len(LW)),lambda:lett_words(cards2(D,Li,[],z=LO),LW,Wd),pl());f=push(f,1.012+.030*(t-T0)/(STUDY-T0),860);return s.shake(f,t,[UP+.05],6)
        if t<OLD:                                                             # ---- the notebook
            s.use('dk');T0=STUDY;G=2.42;D+=mass(G);fr=t2>=BURN;u=.0066
            nd=snap(t2,(0,.20),(V[15]+1.1,.26),(V[15]+1.9,-.20),(BURN-.1,.10),(SWR,.16),(SWR+1.2,.05));MOUTH['head']=.9 if on(t2,V[15]+1.9,V[15]+2.6) else (.6*abs(math.sin(t2*9)) if on(t2,SWR+.3,E[16]) else 0.);shk=.03*math.sin(t2*55) if on(t2,V[15]+1.9,V[15]+2.7) else 0.
            D+=up(place(headm(nd,b),-1.28+shk,u),.12);br_=.035*math.sin(t2*31) if on(t2,V[15]+1.9,SWR+1.4) else 0.;bn=snap(t2,(0,.22),(V[15]+2.0,.05),(BURN+.3,.26),(SWR+.35,-.10),(KK[1]+.5,.10));D+=kd('ronboy',1.42+br_,.0056,.50,-1,bn,1-b);kb=(.0056,.50)
            if t2<SWR-.10:
                nb=[R(-.36,.30,2.72,3.60)];y_=0.
                if fr:
                    z=(t2-BURN)/(SWR-.10-BURN);bt=2.72+.88*(1-ss(.15,.95,z));xs=np.linspace(-.36,.30,14);nb=[np.vstack([np.stack([xs,bt+.05*np.sin(xs*31+t2*9)+.03*np.sin(xs*67)],1),[[.30,2.72],[-.36,2.72]]])] if z<.97 else []
                    Li+=[flame(-.22,bt-.10,.44+.16*math.sin(math.pi*min(1,z*1.1)),t2,0),flame(.06,bt-.06,.58+.22*math.sin(math.pi*min(1,z*1.1)),t2,2),flame(.26,bt-.10,.38+.14*math.sin(math.pi*min(1,z*1.1)),t2,4)] if z<.93 else []
                    dk_=[flame(.06,bt-.10,.88+.24*math.sin(math.pi*min(1,z*1.1)),t2,2)] if z<.93 else [];D+=[q+np.array([0,0]) for q in dk_]
                    for j in range(9):zz=((t2-BURN)*.8+j*.11)%1.;D+=[turn([R(-.03,.03,-.02,.02)],zz*9+j,(0,0))[0]+np.array([-.05+.4*math.sin(j*2.3+zz*3),3.3+1.7*zz])] if t2>BURN+.3 else []
                else:Li+=[R(-.26,.20,3.42,3.45)]+[R(-.26,.20-(.10 if j%3==0 else 0),3.32-.11*j,3.345-.11*j) for j in range(5)]
                D+=turn(nb,.05,(0,3)) if not fr else nb;D+=[limb([(-1.10,2.52),(-.66,2.62),(-.34,2.86)],[.20,.15,.09]),limb([(-.36,2.84),(-.26,2.92),(-.18,2.96)],[.08,.07,.04])]
            else:
                hu=out((t2-SWR-.35)/.35);D+=[limb([(1.32,2.62),(.92,2.80),(.90,3.02+.30*hu)],[.14,.11,.07]),cr([(.80,3.00+.30*hu),(.80,3.28+.30*hu),(.86,3.40+.30*hu),(.93,3.42+.30*hu),(1.0,3.36+.30*hu),(1.02,3.00+.30*hu)],n=5)] # his hand goes up
                pt=.25*math.sin(t2*8) if on(t2,SWR+.3,E[16]) else 0;D+=turn([limb([(-1.10,2.52),(-.62,2.66),(-.24,2.98)],[.20,.15,.09]),limb([(-.26,2.96),(-.12,3.08),(.04,3.20)],[.075,.055,.03])],pt*.4,(-1.10,2.52))
                Li+=up(hrt(pop(t,KK[0]),1.42,.0056,-1),.50)+up(hrt(pop(t,KK[1]),-1.28,u),.12)
            Wd=[(lines('The headmaster','read his notebook,',y=2.04,s=.31,dy=.37),shut(t,V[15]-.02,V[15]+2.76)),(lines('and told him','to burn it.',y=2.04,s=.32,dy=.37),shut(t,V[15]+2.80,V[16]-.14)),(lines('He made him swear','never to tell.',y=2.04,s=.31,dy=.37),shut(t,V[16]-.02,OLD-.08))]
            D,Li,_=zoom(D,Li,[],G,1.18,.30,-.04);f=s.draw((seed,tuple(o for _,o in Wd),tuple(pop(t,k) for k in KK)),lambda:cards2(D,Li,Wd,z=LO),pl())
            for (sp,r),k in zip(s.k2,KK):
                if t>=k+.07-4/FPS:dropkey(f,sp,r,t,k+.07)
            return push(f,1.012+.040*(t-T0)/(OLD-T0),860)
        s.use('ph');T0=OLD;G=1.96;D+=mass(G);stg=sum(t2>=a+.17 for a in FLIPS);k=1.                                                    # ---- forty years
        for a in FLIPS:
            if a<=t2<a+.34:k=max(abs(math.cos(math.pi*(t2-a)/.34)),.03)
        w_,u_=[('ronboy',.0058),('ronman',.0070),('ronold',.0070)][stg];dy=[.96,.54,.50][stg];tell=t2>=TELL;MOUTH[w_]=(.35+.65*abs(math.sin(t2*8.3))) if on(t2,TELL,E[18]+.3) else 0.
        nd=snap(t2,(0,.10),(V[17]+.4,.16),(FLIPS[0]+.3,.05),(FLIPS[1]+.3,.16),(V[18],.10),(TELL-.12,-.12),(E[18]+.4,.02),(KEYV+.1,.10));P_=up(place(small(w_,nd,b) if w_=='ronboy' else (oldron(nd,b) if w_=='ronold' else person(w_,0,nd,b)),-.35,u_),dy);D+=sq(P_,k,1,(-.35,0));Li+=sq(up(hrt(1.,-.35,u_),dy),k,1,(-.35,0))
        ca=2*math.pi*np.clip((t2-V[17]+.1)/(E[17]-V[17]+.2),0,1)*4;cx,cy=1.40,4.22                                                        # a clock running fast
        if t2<V[18]-.15:
            D+=[ell(cx,cy,.60,.60)];Li+=[ell(cx,cy,.50,.50)];ov=[limb([(cx,cy),(cx+.40*math.sin(ca),cy+.40*math.cos(ca))],[.035,.018]),limb([(cx,cy),(cx+.26*math.sin(ca/12+.6),cy+.26*math.cos(ca/12+.6))],[.045,.028]),ell(cx,cy,.05,.05)]+[R(-.02,.02,.40,.47)@np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]])+[cx,cy] for a in [j*math.pi/6 for j in range(12)]]
        if t2>=TELL:                                                          # the words finally come out
            for i,(wd,a) in enumerate((('UTAH',0.),('OMAHA',.50),('MULBERRY',1.05),('NEPTUNE',1.85))):
                d=(t2-TELL-a)*2.5
                for j,ch in enumerate(wd):
                    q=d-.29*(len(wd)-1-j)
                    if 0<q<2.9:c=.29*min(1,q*5);x=.16+q;y=3.86+q*(.10,.42,-.06,.30)[i]+.05*math.sin(q*4+i);D+=[R(x-c/2-.005,x+c/2+.005,y-c/2,y+c/2)];LW.append((ch,x,y-c*.27,c*.80)) if c>.08 else None
        u=out((t-YOU)/.8);dz=5.6*(1-u) if t>=YOU else None;kk=pop(t,KEYV)
        Wd=[(lines('Ronald kept that secret',y=1.72,s=.30),shut(t,V[17]-.02,V[18]-.12)),(lines('for forty years.',y=1.34,s=.32),shut(t,V[17]+1.85,V[18]-.12)),(lines('He was fifty-four','when he finally told.',y=1.72,s=.31,dy=.37),shut(t,V[18]-.02,V[19]-.14)),(lines('Now you know too.',y=1.56,s=.37),shut(t,V[19]-.02))]
        def cs():
            c_=lett_words(cards2(D,Li,[],over=ov),LW,Wd)
            if dz is not None:v0,v1=viewer2(LP,kk,dz);c_[0].append(v0);c_[1].append(v1)
            return c_
        f=s.draw((seed,kk,dz,tuple(o for _,o in Wd),len(LW)),cs,ph)
        for sp,r in s.ke:
            if t>=KEYV+.07-4/FPS:dropkey(f,sp,r,t,KEYV+.07)
        return push(f,1.012+.035*(t-T0)/(END-T0),900)
def lett_words(cs,LW,Wd):
    a=cs[1][0];T=a[5]
    if LW:T=np.maximum(T,words(LW))
    for l,k in Wd:
        if k>0:T=np.maximum(T,words(l,k))
    cs[1][0]=(*a[:5],T);return cs
def sounds():
    I=[(1.25,fx.rustle(3,.3),.4),(2.05,sd.whoosh(.3),.3),(SW[0]-.02,sd.swing(.95),.95),((SW[0]+SW[1])/2-.12,fx.flip(7),.75)]
    for n_,(k_,i0) in enumerate((('UTAH',2),('OMAHA',3),('OVERLORD',4),('MULBERRY',5),('NEPTUNE',6))):
        for j in range(len(k_)):I.append((V[i0]-.04+.055*j,fx.pip(n_*2+j),.62))
        I.append((V[i0]-.05,fx.tock(80+n_,.6,.6),.45))
    I+=[(V[7]-.12,fx.thud(.6),.7),(V[7]-.05,fx.grumble(2.2,.6),.35)]
    a=DESK+.05;k=0
    while a<V[8]+1.7:I.append((a,foot2(k),.42));a+=.37;k+=1
    I+=[(V[8]+2.55,knk(),.55),(V[8]+2.78,knk(),.45),(UP,fx.pop_(1.),.7),(UP+.12,fx.handbell(1.),.55),(E[9]+.18,fx.grumble(.45,.9),.5),(E[10]+.15,fx.grumble(.4,1.),.45)]
    a=GO;k=0
    while a<GO+.95:I.append((a,foot2(k+9),.42*(1-.5*(a-GO))));a+=.30;k+=1
    I+=[(PUP+.02+.08*i,fx.pop_(.6),.45) for i in range(4)]+[(V[12]+.35+.55*i,fx.scratch(.42,30+i),.75) for i in range(6)]+[(RON,sd.whoosh(.4),.6),(RON+.25,fx.pop_(.8),.5)]
    I+=[(SOL,fx.murmur(STUDY-SOL-.05,3,1.,.92),.62)]
    for a in(V[14]+.35,V[14]+1.55,V[14]+2.60):I+=[(a+.03+.05*j,fx.pip(j+3,.7),.36) for j in range(4)]+[(a+1.18,fx.tock(90,.6,.9),.5)]
    I+=[(STUDY+.10,fx.rustle(41,.30),.7),(V[15]+1.1,fx.rustle(42,.25),.4),(V[15]+1.92,fx.grumble(.5,1.2),.40),(BURN-.12,fx.bp(np.random.RandomState(2).randn(int(.35*fx.SR)),1500,6500)*np.exp(-np.arange(int(.35*fx.SR))/4200.)*.5,.55),(BURN+.05,fx.fire(SWR-BURN+.1),.70),(SWR+.35,sd.whoosh(.3),.4)]
    for k in KK:I+=[(k-.085,sd.latch(1.),.60),(k+.07,sd.clink(1,1.),.50)]
    a=OLD+.10;k=0;st=.42
    while a<V[18]-.2:I.append((a,fx.clock(1.,1. if k%2 else 1.12),.50));a+=st;st=max(.10,st*.90);k+=1
    I+=[(f_+.05,fx.flip(8+i),.6) for i,f_ in enumerate(FLIPS)]+[(TELL-.02,fx.pop_(.9),.5)]+[(TELL+.10*j,fx.pip(2+(j*5)%12,.8),.40) for j in range(20)]+[(YOU,sd.whoosh(.85),.8),(KEYV-.085,sd.latch(1.2),.9),(KEYV+.07,sd.clink(1,.94),.7)]
    B=bed(END,[(fx.wind(SW[0],.018),0.)]);return build(L,V,I,B,END)
def foot2(k):
    from ep1mix import foot
    return foot(1.,k)
def knk():return fx.knock()
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='sound':
        y,r=sounds();sd.save('out/ep5.wav',y);print('end',END);[print(f'{a:6.2f} {b:6.2f} {q:5.1f} dB  {l[0]}') for a,b,q,l in zip(V,E,r,L)]
    else:main(Cross)

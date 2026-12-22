"""Episode 3: The chess machine. Vienna 1809 to Baltimore 1827."""
from eng import *
import eng
push=eng.push
from mixlib import layout,build,bed
import sfx2 as fx,sound as sd
L=[('This machine beat Napoleon at chess.','v3a',4.28,7.86,.15),('There was a man inside.','v3a',8.81,10.45,1.20),('He sat in the dark, with a candle and a tiny chessboard.','v3a',11.82,16.16,.70),
('They say Napoleon tried to cheat. Three times.','v3a',17.61,21.80,1.25),('The third time, the machine knocked every piece off the board.','v3a',23.43,27.36,.75),
('The inventor knew the trick.','v3b',5.49,7.24,2.05),('So did the next owner.','v3b',8.10,9.42,.50),('So did at least six chess masters.','v3b',10.31,13.22,.50),
('One of them had a cold, and coughed in the middle of a game.','v3b',15.95,19.97,1.35),('After that, the gears got louder.','v3b',22.49,24.91,1.15),
('In America, it was William Schlumberger.','v3c',3.99,6.87,1.95),('One hot day in Baltimore, he climbed out too early.','v3c',7.67,11.94,.95),('Two boys on a roof saw him.','v3c',12.83,14.74,.55),
('The newspaper printed it.','v3c',15.73,17.53,1.25),('Hardly anyone believed it.','v3c',18.47,19.84,.45),('For twelve years, crowds clapped for the machine.','v3c',20.93,25.03,1.45),('They never knew it was him.','v3c',25.93,27.09,1.25),('Now you do.','v3c',28.19,28.86,2.05)]
V,E=layout(L);SW=(E[0]+.06,E[0]+.98);BRD=V[3]-.42;SWEEP=E[4]-.30;ROW=V[5]-.40;AM=V[10]-.40;HOT=V[11]-.30;PAPER=V[13]-.25;END_=V[15]-.40;HIM=V[16]-.10;YOU=E[16]+.35;KEYV=E[16]+1.42;END=round((E[17]+1.8)*24)/24
CH=[V[3]+.75,V[3]+2.75,V[4]+.35];BK=[V[3]+1.62,V[3]+3.55]                      # his three tries, and the machine putting it back
WHO8=['inventor','owner','smith','williams','branwell','schlum','ronold','father'];POP=[V[5]+.30,V[6]+.25]+[V[7]+1.36+.17*i for i in range(6)];SICK=4;COUGH=V[8]+2.12;GEAR=V[9]+1.10
K8=[p+.30 if i<2 else V[7]+1.60+.17*(i-2) for i,p in enumerate(POP)];K2=[V[12]+.55,V[12]+.80]
def clampbox(P,b):return np.stack([np.clip(P[:,0],b[0],b[1]),np.clip(P[:,1],b[2],b[3])],1)
def mass(y):return [np.array([[-3.4,-.4],[-3.4,y],[3.4,y],[3.4,-.4]])]
def pp(who,x,u,dy,f=1,nod=0.,b=0.,half=False):return up(place(person(who,0,nod,b),x,u,f),dy)
def kh(o,x,u,dy,f=1):return up(hrt(o,x,u,f),dy)
class Chess(Show):
    name='ep3';END=END
    def __init__(s):
        super().__init__();e=lambda z:cards2([],[],z=z)
        s.k8=s.sprites('stK','st',e(HI),prm(-1.2,lr=.05),8,(1320,1680));s.k10=s.sprites('chK','chL',e(LO),prm(-1.2),10,(1420,1600));s.ke=s.sprites('stE','st',e(HI),prm(-1.2,lr=.05),1,(1240,1540))
    def frame(s,t,t2,seed):
        D=[];Li=[];Wd=[];b=br(t2,3.);pl=lambda lx=-1.2:prm(lx,seed=seed);ph=prm(-1.2,lr=.05,seed=seed);MOUTH.clear()
        if t<BRD:                                                             # ---- the machine, then what is in it
            p=swp(t,SW);lx=s.swing(p,'chR','chL','C');e=ss(0,1,p);G=2.52+.86*e;sc=.72-.27*e;cx=-1.02+.50*e
            mv_=t2-(V[2]+2.9);step=lambda x:np.floor(x*6)/6
            a1=snap(t2,(0,0),(.9,-.30),(1.35,-.12),(2.2,-.42),(2.7,0),(V[2]+3.05,-.34),(V[2]+3.75,.02),d=.22);b1=snap(t2,(0,.1),(.9,.30),(1.35,-.10),(2.2,.25),(2.7,.10),(V[2]+3.05,.36),(V[2]+3.75,-.05),d=.22);hd=.05*np.sign(math.sin(t2*1.6))
            T_=mv(turk(a1,b1,hd,.3*math.sin(t2*2.)),cx,G-1.35*sc,sc);T_=[q for q in T_];D+=T_;D+=[R(-2.02 if e>0 else -3.4,2.02 if e>0 else 3.4,-.4,G)] if False else [np.array([[-3.4+1.35*e,-.4],[-3.4+1.35*e,G-.10],[-3.4+1.35*e,G],[3.4-1.35*e,G],[3.4-1.35*e,-.4]])]
            if e>.02:D+=[R(-2.16,2.16,G-.05,G+.05)]
            if e<.5:                                                          # Napoleon, sure of himself
                k=max(abs(math.cos(math.pi*e)),.02) if p>0 else 1.;nd=snap(t2,(0,-.06),(1.0,.10),(1.6,.04),(2.3,-.12),(2.9,.12));MOUTH['napoleon']=.5 if on(t2,2.3,2.8) else 0.;N=pp('napoleon',1.30,.0060,.98,-1,nd,b);D+=sq(N,k,1,(1.30,0));D+=[q for j,(kd,x) in enumerate((('king',.10),('pawn',.42),('rook',-.18))) for q in piece(kd,x+.05,G,.62)]
                Wd=[(lines('This machine beat','Napoleon at chess.',y=2.13,s=.32,dy=.37),1. if t<SW[0]-.04 else shut(t,-9,SW[0]+.12))]
            else:
                o=out((t2-SW[1]+.35)/.40);bx=(-1.86,-1.86+1.94*o,1.72,G-.17);dk=ss(V[2]+.15,V[2]+.55,t2);fl=.04*math.sin(t2*11)+.03*math.sin(t2*27)
                cq=ss(V[2]+1.58,V[2]+1.76,t2);ck=(-1.10+.42*cq,2.72-.10*cq);rr=3.4-2.86*dk+(.56+.22*ss(V[2]+2.7,V[2]+3.0,t2)+fl)*cq;lit=clampbox(ell(ck[0],ck[1],rr,rr,0,90),bx);Li=[lit]
                hand=snap(t2,(0,.18),(V[1]+.2,.02),(V[2]+2.2,.12),(V[2]+3.05,-.12),(V[2]+3.75,.16));nd=snap(t2,(0,.05),(V[1]+.35,-.16),(V[1]+1.4,.08),(V[2]+.3,.16),(V[2]+3.0,.05));M_=mv(folded(nd,hand),-.98,1.74,.60)
                cd,fm=candle(.02-.98+.86,2.44,t2,.62);M_+=cd+(fm if t2>V[2]+1.62 else []);tx=.60*.80-.98;M_+=[q for q in piece('pawn',tx+.10,2.47,.30)+piece('king',tx-.02,2.47,.24)] if t2>V[2]+2.7 else [];s.ovl=[clampbox(q,(bx[0]-.02,bx[1]+.02,1.66,bx[3]+.02)) for q in M_]
                Wd=[(lines('There was','a man','inside.',x=1.02,y=2.92,s=.32,dy=.38),shut(t,V[1]-.02,V[2]-.12)),(lines('He sat','in the dark,',x=1.02,y=2.74,s=.30,dy=.37),shut(t,V[2]-.02,V[2]+1.60)),(lines('with','a candle',x=1.02,y=2.74,s=.32,dy=.38),shut(t,V[2]+1.64,V[2]+2.60)),(lines('and a tiny','chessboard.',x=1.02,y=2.74,s=.30,dy=.37),shut(t,V[2]+2.64,BRD-.08))]
            ov=s.ovl if e>=.5 else []
            f=s.draw((round(lx,3),seed,tuple(o for _,o in Wd)),lambda:cards2(D,Li,Wd,over=ov,z=LO),pl(lx));return push(f,1.012+.040*t/BRD,820)
        if t<ROW:                                                             # ---- the game
            hit=t>=SWEEP+.16;s.use('bd1' if hit else 'bd0');T0=BRD;G=1.52;D+=mass(G);q=t2-SWEEP
            base=.05;ix=0.                                                    # the piece he keeps nudging
            for i,c_ in enumerate(CH):
                if t2>=c_:ix=-.52*out((t2-c_)/.42)
                if i<2 and t2>=BK[i]:ix=-.52*(1-out((t2-BK[i])/.30))
            loose=dict(king=(-.40,0),rook=(-.78,0),pawn=(.56,0),knight=(.98,0),pawn2=(-.12,0));px=.62+ix
            aT=snap(t2,(0,.08),(BK[0]-.05,-.10),(BK[0]+.42,.08),(BK[1]-.05,-.10),(BK[1]+.40,.08),(CH[2]+.55,-.62),(SWEEP,.30),(SWEEP+.55,.10),d=.16);bT=snap(t2,(0,.05),(BK[0]-.05,-.12),(BK[0]+.42,.05),(BK[1]-.05,-.12),(BK[1]+.40,.05),(CH[2]+.55,.35),(SWEEP,-.10),(SWEEP+.55,.05),d=.16)
            hd=snap(t2,(0,0),(CH[0]+.45,.14),(BK[0]+.6,0),(CH[1]+.4,.14),(BK[1]+.5,0),(CH[2]+.5,.20),(SWEEP+.5,0));D+=mv(turk(aT,bT,hd,.4*math.sin(t2*2)+(.9 if on(t2,SWEEP,SWEEP+.4) else 0)),-1.58,G-1.02,.74)
            side=any(on(t2,k_+.05,k_+.62) for k_ in BK);sneak=any(on(t2,c_-.30,c_+.50) for c_ in CH);f_=1 if side else -1;nd=.20 if sneak else -.10 if side else snap(t2,(0,0),(V[3]+.3,.08),(SWEEP,-.30),(SWEEP+.9,-.18),(SWEEP+1.6,-.05));MOUTH['napoleon']=1. if on(t2,SWEEP+.02,SWEEP+1.35) else .35 if side and math.sin(t2*20)>0 else 0.
            back=.32*out(q/.25)*(1-ss(.9,1.5,q)) if q>0 else 0.;D+=pp('napoleon',1.52+back-(.10 if sneak else 0),.0062,.02+(.16*math.sin(math.pi*min(1,q/.3)) if q>0 else 0),f_,nd,b)
            if any(on(t2,c_-.18,c_+.62) for c_ in CH) and q<0:D+=[limb([(1.30,2.10),(px+.52,1.98),(px+.14,1.78)],[.17,.12,.07])]
            items=[('king',-.40),('rook',-.78),('knight',.98),('pawn',.28),('pawn',px)]
            for j,(kd,x) in enumerate(items):
                if q<.10+.05*j:D+=piece(kd,x,G,.86)
                else:u=q-.10-.05*j;vx=(1.9+.5*((j*7)%3))*(1 if j%4!=1 else -.7);D+=piece(kd,x+vx*u,G+.12+(3.6+.5*((j*5)%3))*u-5.6*u*u,.86,(7+j)*u*(1 if j%2 else -1))
            Wd=[(lines('They say Napoleon','tried to cheat.',y=1.26,s=.31,dy=.35),shut(t,V[3]-.02,V[3]+2.80)),(lines('Three times.',y=1.10,s=.36),shut(t,V[3]+2.84,V[4]-.10)),(lines('The third time,',y=1.10,s=.34),shut(t,V[4]-.02,V[4]+1.16)),(lines('the machine knocked','every piece off the board.',y=1.26,s=.285,dy=.35),shut(t,V[4]+1.20,ROW-.10))]
            f=s.draw((seed,tuple(o for _,o in Wd)),lambda:cards2(D,Li,Wd),ph);f=push(f,1.012+.03*(t-T0)/(ROW-T0)+.03*ss(SWEEP,SWEEP+.12,t),900);return s.shake(f,t,[SWEEP+.12],15)
        if t<AM:                                                              # ---- everyone who knew
            s.use('st');T0=ROW;G=1.52;D+=mass(G);u=.0043;gr=out((t2-GEAR)/.45) if t2>GEAR else 0.;cq=[COUGH,COUGH+.24,COUGH+1.22,COUGH+1.46,GEAR+.75,GEAR+1.0];co=max([max(0,1-abs(t2-c_-.05)/.13) for c_ in cq])
            for i in range(8):
                r=out((t2-POP[i])/.26)
                if r<=0:continue
                x=-2.10+.548*i;ang=on(t2,COUGH+.34,GEAR+.25) and i!=SICK;f_=(1 if i<SICK else -1) if ang or t2>POP[7]+.6 and i!=SICK and t2>COUGH-.2 else 1;w_=WHO8[i];nd=(.34*co if i==SICK else (-.05 if ang else .05*math.sin(t2*1.3+i)))
                if i==SICK:MOUTH[w_]=co
                D+=pp(w_,x-(.05*co if i==SICK else 0),u,.36-1.7*(1-r)-(.05*co if i==SICK else 0),f_,nd,b);Li+=kh(pop(t,K8[i]),x,u,.36-1.7*(1-r),f_)
            for c_ in cq[:4]:
                z=(t2-c_)/.6
                if 0<z<1:xs=-2.10+.548*SICK+.24;D+=[ell(xs+.10+z*(.30+.12*j),2.62+.06*(j-1)*(1+z*2)-.05*z,.022+.018*z*(j+1)/2,.022+.018*z*(j+1)/2) for j in range(3)]
            if gr>0:
                w_=(t2-GEAR)*2.4
                for gx,gy,r,dr in((-1.55,1.85,.86,1),(.02,2.05,1.05,-1),(1.62,1.86,.88,1)):P_,H_=gear(gx,gy-2.9*(1-gr),r,dr*w_+(.13 if dr<0 else 0));D+=P_;Li=([q for q in Li if q[:,1].mean()>9] if gx<-1 else Li)+H_
            Wd=[(lines('The inventor','knew the trick.',y=1.26,s=.31,dy=.35),shut(t,V[5]-.02,V[6]-.10)),(lines('So did','the next owner.',y=1.26,s=.31,dy=.35),shut(t,V[6]-.02,V[7]-.10)),(lines('So did at least','six chess masters.',y=1.26,s=.31,dy=.35),shut(t,V[7]-.02,V[8]-.16)),
                (lines('One of them','had a cold,',y=1.26,s=.31,dy=.35),shut(t,V[8]-.02,V[8]+2.06)),(lines('and coughed in the','middle of a game.',y=1.26,s=.29,dy=.35),shut(t,V[8]+2.10,V[9]-.10)),(lines('After that, the','gears got louder.',y=1.06 if False else 1.20,s=.31,dy=.35),shut(t,V[9]-.02,AM-.08))]
            if gr>0:D+=mass(G)
            ov=mass(G+.02) if gr>0 else []
            f=s.draw((seed,tuple(o for _,o in Wd),tuple(pop(t,k) for k in K8)),lambda:cards2(D,[q for q in Li if True],Wd,over=ov),ph)
            for (sp,r),k in zip(s.k8,K8):
                if t>=k+.07-4/FPS:dropkey(f,sp,r,t,k+.07)
            jit=1.5*math.sin(t*70) if gr>.5 else 0.;f=push(f,1.012+.03*(t-T0)/(AM-T0),1000);return cv2.warpAffine(f,np.float32([[1,0,jit],[0,1,-jit]]),(f.shape[1],f.shape[0]),borderMode=cv2.BORDER_REPLICATE) if gr>.5 else f
        if t<END_:                                                            # ---- Baltimore
            s.use('chL');T0=AM;G=2.50
            if t<HOT:
                nd=snap(t2,(0,.10),(V[10]+.15,-.05),(V[10]+1.4,.20),(V[10]+2.0,0.));r=out((t2-T0-.08)/.35);x=.0;D+=up(place(bust('schlum',300,80,nd,b),x,.0104),1.02-4.2*(1-r));Li=[q+np.array([x-.02,1.02+1.92-4.2*(1-r)]) for q in [k*np.array([.0104*.80,-.0104*.80]) for k in keyhole(0,0,1.)]] if r>.98 else []
                Wd=[(lines('In America,',y=2.10,s=.30),shut(t,V[10]-.02,HOT-.08)),(lines('it was William','Schlumberger.',y=1.98,s=.27,dy=.32),0.)];Wd=[(lines('In America,',y=2.02,s=.32),shut(t,V[10]-.02,V[10]+1.02)),(lines('it was William','Schlumberger.',y=2.12,s=.245,dy=.31),shut(t,V[10]+1.06,HOT-.08))]
            elif t<PAPER:
                clm=ss(V[11]+2.70,V[11]+3.55,t2);hot=1.;D+=mass(1.0)+[R(-2.10,.42,-.4,2.62)];lid=-1.9*ss(V[11]+2.35,V[11]+2.75,t2);D+=[R(-2.17,.50,2.60,2.70)] if lid>-.02 else turn([R(-2.17,.50,2.60,2.70)],-lid,(-2.13,2.65))
                wob=.03*math.sin(t2*30) if on(t2,V[11]+1.6,V[11]+2.5) else 0.;D=[q+np.array([wob,0]) if q[:,1].max()>2 and q[:,0].max()<1 else q for q in D]
                if clm>0:
                    see=t2>K2[0]-.10;MOUTH['schlum']=.85 if see else .45;hx=-.82;nd=snap(t2,(0,-.18),(V[11]+3.8,.12),(K2[0]-.05,-.12));P_=pp('schlum',hx,.0056,-.10-1.6*(1-clm)+1.02*clm,1,nd,b);D+=P_
                    if not see and clm>.95:w1=.5+.5*math.sin(t2*9);D+=[limb([(hx-.10,2.95),(hx+.46,2.90),(hx+.40-.10*w1,3.62)],[.15,.12,.07]),cr([(hx+.20-.10*w1,3.62),(hx+.52-.10*w1,3.70),(hx+.56-.10*w1,3.98),(hx+.24-.10*w1,3.92)],n=5)]
                    for j in range(3):
                        z=((t2*1.1+j*.33)%1.);D+=[cr([(hx+.32+j*.03,4.10-.9*z+.07),(hx+.35+j*.03,4.10-.9*z-.02),(hx+.32+j*.03,4.10-.9*z-.06),(hx+.29+j*.03,4.10-.9*z-.02)],n=4)] if not see and clm>.95 else []
                su=out((t2-HOT-.05)/.4);Li=[ell(-1.55,5.02+1.4*(1-su),.27,.27)]+[np.array([[-1.55+.33*math.cos(a-.10),5.02+1.4*(1-su)+.33*math.sin(a-.10)],[-1.55+.47*math.cos(a),5.02+1.4*(1-su)+.47*math.sin(a)],[-1.55+.33*math.cos(a+.10),5.02+1.4*(1-su)+.33*math.sin(a+.10)]]) for a in [k*math.pi/5+t2*.4 for k in range(10)]]
                D+=[np.array([[.72,-.4],[.72,2.62],[.62,2.62],[1.50,3.36],[2.42,2.60],[2.32,2.60],[2.32,-.4]]),R(2.0,2.18,2.6,3.40),R(1.96,2.22,3.36,3.44)] # the roof next door
                rb=out((t2-V[12]+.10)/.30)
                if rb>0:
                    MOUTH['ronboy']=MOUTH['pupil2']=1. if t2>K2[0]-.05 else 0.;pt=-.10 if t2>K2[0] else .05
                    for w_,x,dy,k_ in(('ronboy',1.16,1.36,K2[0]),('pupil2',1.72,1.50,K2[1])):D+=up(place(small(w_,pt+.05*math.sin(t2*9+x),b),x,.0046,-1),dy-1.3*(1-rb));Li+=kh(pop(t,k_),x,.0046,dy-1.3*(1-rb),-1)
                Wd=[(lines('One hot day','in Baltimore,',x=-.84,y=2.24,s=.30,dy=.36),shut(t,V[11]-.02,V[11]+2.70)),(lines('he climbed out','too early.',x=-.84,y=2.24,s=.30,dy=.36),shut(t,V[11]+2.74,V[12]-.10)),(lines('Two boys on','a roof saw him.',x=-.84,y=2.24,s=.30,dy=.36),shut(t,V[12]-.02,PAPER-.08))]
            else:
                r=out((t2-PAPER-.02)/.28);lh=t2>=V[14]-.10;D+=mass(1.4)
                if not lh:
                    a=.05*math.sin(t2*3)-.04;S_=[R(-1.55,1.55,1.75,4.55)];D+=turn(sq(S_,max(r,.03),1,(0,3)),a,(0,3));Q_=[R(-1.32,1.32,4.28,4.33),R(-1.32,1.32,4.20,4.215)]
                    for cy_ in range(6):
                        for cx_,w_ in((-1.32,.80),(-.40,.80),(.52,.80)):Q_.append(R(cx_,cx_+w_*(1 if cy_%3 else .8),2.86-.15*cy_,2.92-.15*cy_))
                    Li+=turn(sq(Q_,max(r,.03),1,(0,3)),a,(0,3));Wd=[(lines('The newspaper','printed it.',y=3.72,s=.36,dy=.43),shut(t,V[13]-.02,V[14]-.12))]
                else:
                    D+=mass(2.10)
                    for i,w_ in enumerate(('agent1','inventor','owner','mary','williams')):r2=out((t2-V[14]+.10-.05*i)/.25);MOUTH[w_]=max(0,math.sin(t2*15+i*2))*.9 if i!=2 else 0;D+=pp(w_,-1.86+.93*i,.0056,.62-2.2*(1-r2)+.05*abs(math.sin(t2*7.5+i)),(1 if i%2 else -1),-.10+.12*math.sin(t2*7.5+i*1.7),b)
                    Wd=[(lines('Hardly anyone','believed it.',y=2.06,s=.32,dy=.37),shut(t,V[14]-.02,END_-.08))]
            f=s.draw((seed,tuple(o for _,o in Wd),tuple(pop(t,k) for k in K2)),lambda:cards2(D,Li,Wd,z=LO),pl())
            for i,(sp,r) in enumerate(s.k10):
                k=-9 if i<8 else K2[i-8]+.07
                if t>=k-4/FPS:dropkey(f,sp,r,t,k)
            return push(f,1.012+.035*(t-T0)/(END_-T0),880)
        s.use('st');T0=END_;G=1.52;e=ss(0,1,(t2-HIM)/.50);k=max(abs(math.cos(math.pi*e)),.02) if 0<e<1 else 1.;D+=mass(G)                 # ---- the applause
        u=out((t-YOU)/.8);dz=5.6*(1-u) if t>=YOU else None
        if e<.5:bow=.0 if t2<V[15]+2.2 else .10*(math.sin((t2-V[15])*4.2)>.2);F_=mv(turk(snap(t2,(0,.05),(V[15]+1.9,-.45),(V[15]+3.0,-.30),(V[15]+3.4,-.50)),.35,bow+.04*np.sign(math.sin(t2*2)),.5*math.sin(t2*3)),0.,G-.98,.80);D+=sq(F_,k,1,(0,0))
        else:
            look=snap(t2,(0,.26),(V[16]+1.0,.32),(KEYV+.05,-.12),(V[17]+.35,.0));F_=pp('schlum',0.,.0068,-.04,1,look,b);D+=sq(F_,k,1,(0,0));Li+=sq(kh(1.,0.,.0068,-.04),k,1,(0,0));D+=[limb([(-.10,2.02),(.62,1.90),(.94,2.16)],[.17,.13,.08])];cd,fm=candle(.98,2.22,t2,.78);D+=cd+fm
        cr_=1-ss(HIM-.10,HIM+.35,t2)
        if cr_>0:
            for i,(w_,x,u_,d_) in enumerate((('ronboy',-1.18,.0040,.60),('mary',-1.62,.0044,.46),('owner',-2.10,.0044,.34),('girl1',1.22,.0040,.58),('smith',1.68,.0042,.46),('williams',2.14,.0044,.34))):
                f_=1 if x<0 else -1;c_=abs(math.sin(t2*(9+i%3)+i*1.9));dy=d_+.06*abs(math.sin(t2*6+i))-(1-cr_)*1.8-(1-out((t2-T0-.04*i)/.3))*1.6;MOUTH[w_]=.7 if (i+int(t2*2))%3==0 else 0.
                D+=pp(w_,x,u_,dy,f_,-.06+.05*math.sin(t2*6+i),b)
            for j,(x,h_) in enumerate(((-1.60,.30),(1.70,.55),(-1.14,1.25),(1.24,1.55),(-2.0,2.2),(2.05,2.5))): # hats in the air
                z=(t2-V[15]-1.75-h_)/1.05
                if 0<z<1:y=G+1.15+5.6*z-5.6*z*z;D+=mv(turn([R(-.20,.20,-.03,.02),R(-.125,.125,0,.24)] if j%2 else [ell(0,.03,.17,.10),R(-.17,.27,-.02,.02)],(z*5.5)*(1 if x<0 else -1),(0,.08)),x+(.25*z if x<0 else -.25*z),y)
            for j in range(4):
                z=((t2-V[15]-2.1)*.75+j*.27)%1.
                if t2>V[15]+2.1:x=(-1.9 if j%2 else 1.9)*(1-z)+(-.5+.33*j)*z;y=G+.4+2.7*z-2.3*z*z;D+=mv(turn([limb([(-.18,0),(.10,0)],[.018,.018]),ell(.17,0,.075,.075),ell(.22,.05,.06,.06),ell(.22,-.05,.06,.06),ell(.27,0,.06,.06),ell(-.04,.05,.055,.025,.5)],z*7+j,(0,0)),x,y)
        Wd=[(lines('For twelve years,',y=1.10,s=.33),shut(t,V[15]-.02,V[15]+1.92)),(lines('crowds clapped','for the machine.',y=1.26,s=.31,dy=.35),shut(t,V[15]+1.96,V[16]-.14)),(lines('They never knew','it was him.',y=1.26,s=.31,dy=.35),shut(t,V[16]-.02,V[17]-.14)),(lines('Now you do.',y=1.10,s=.36),shut(t,V[17]-.02))];kk=pop(t,KEYV)
        def cs():
            a,q_=cards2(D,Li,Wd)
            if dz is not None:v0,v1=viewer2(LP,kk,dz);a.append(v0);q_.append(v1)
            return a,q_
        f=s.draw((seed,kk,dz,tuple(o for _,o in Wd)),cs,ph)
        for sp,r in s.ke:
            if t>=KEYV+.07-4/FPS:dropkey(f,sp,r,t,KEYV+.07)
        return push(f,1.012+.035*(t-T0)/(END-T0),900)
def sounds():
    I=[(.9,fx.tock(2,.8),.6),(1.35,sd.creak(.4,60,.4),.3),(2.2,fx.tock(4,.9),.6),(SW[0]-.02,sd.swing(.92),.95),(SW[1]-.35,sd.creak(.5,110,.8),.65),(V[1]+.35,fx.tock(8,.5,.7),.4),(V[2]+1.60,fx.bp(np.random.RandomState(2).randn(int(.3*fx.SR)),1500,6000)*np.exp(-np.arange(int(.3*fx.SR))/3000.)*.4,.7),(V[2]+3.08,fx.tock(11,.8,1.6),.65),(V[2]+3.10,fx.gears(.55,14,.5),.5),(V[2]+3.78,fx.tock(12,1.),.55)]
    for i,c_ in enumerate(CH):I+=[(c_+.02,fx.rustle(20+i,.30),.5),(c_+.36,fx.tock(30+i,.6,1.1),.5)]
    for i,k in enumerate(BK):I+=[(k-.05,fx.gears(.38,18,.5),.5),(k+.22,fx.tock(40+i,1.,.8),.75)]
    I+=[(CH[2]+.55,fx.gears(1.6,12,.6,True),.42),(SWEEP-.02,sd.whoosh(.35),1.1),(SWEEP+.10,fx.clatter(34,1.2),.95),(SWEEP+.14,fx.thud(.7),.7)]
    for i,k in enumerate(K8):I+=[(POP[i]-.02,fx.pop_(.5),.35),(k-.085,sd.latch(),.52 if i<2 else .30),(k+.07,sd.clink(1,1+.02*i),.50 if i<2 else .42)]
    for j,c_ in enumerate((COUGH,COUGH+1.22)):I.append((c_-.03,fx.cough(j+1),1.0))
    I+=[(GEAR-.05,fx.gears(AM-GEAR+.05,11,1.,True),1.),(GEAR+.72,fx.cough(3),.25)]
    I+=[(AM+.05,sd.whoosh(.45),.5),(V[10]+1.95,fx.tock(7,.4,.6),.3),(V[11]+1.38,fx.tock(50,.7,.7),.38),(V[11]+1.62,fx.tock(51,.8,.7),.38),(V[11]+2.36,sd.creak(.40,95,1.),.40),(E[11]+.08,fx.grumble(.45,1.),.5),(V[12]-.08,fx.rustle(9,.25),.6)]
    for k in K2:I+=[(k-.085,sd.latch(),.6),(k+.07,sd.clink(1,1.05),.5)]
    I+=[(PAPER,fx.rustle(33,.40),1.),(PAPER+.18,fx.rustle(34,.25),.7),(V[14]-.08,fx.rustle(35,.3),.6),(V[14]+.05,fx.murmur(END_-V[14]-.1,5,1.,1.2),.75)]
    I+=[(HIM-.02,fx.flip(6),.75),(YOU,sd.whoosh(.85),.8),(KEYV-.085,sd.latch(1.2),.9),(KEYV+.07,sd.clink(1,.94),.7)]
    B=bed(END,[(fx.clap(HIM-END_+.25,30,1.15),END_-.05)]);return build(L,V,I,B,END)
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='sound':
        y,r=sounds();sd.save('out/ep3.wav',y);print('end',END);[print(f'{a:6.2f} {b:6.2f} {q:5.1f} dB  {l[0]}') for a,b,q,l in zip(V,E,r,L)]
    else:main(Chess)

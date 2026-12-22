"""Episode 2: The butter. Norway, Christmas Eve, told from the gnome's side."""
from eng import *
import eng
push=eng.push
from mixlib import layout,build,bed
import sfx2 as fx,sound as sd
#     words, recording, from, to, silence before
L=[('This bowl of porridge killed a cow.','v2a',4.78,7.27,.15),('Well.','v2a',8.35,8.54,1.12),('He did.','v2a',9.11,9.92,.36),
('He guards the farm.','v2a',13.04,14.19,.80),('All year.','v2a',14.70,15.63,.42),('For free.','v2a',15.94,16.47,.42),('He only asks for one thing.','v2a',17.34,19.53,.95),
('Porridge on Christmas Eve,','v2a',20.55,22.28,.62),('with butter on top.','v2a',22.87,24.09,.34),
('This year, there was no butter.','v2b',4.75,6.91,1.75),('So he marched out to the barn, and he killed their best cow.','v2b',8.88,13.07,2.75),
('Then he went back.','v2b',14.06,14.80,2.05),('He was still hungry.','v2b',15.73,16.79,.50),('He ate, and he ate, all the way down.','v2b',18.14,21.45,.90),
('And at the bottom of the bowl,','v2b',22.53,23.86,.85),('there was the butter.','v2b',24.94,25.88,.95),
("He walked through the snow to the neighbor's farm,",'vx',4.80,7.93,3.10),('and he took their best cow.','vx',8.49,10.32,.40),
('He put her in the empty stall.','vx',12.04,14.30,1.35),('He never said a word.','vx',15.91,17.63,1.00),
('So, rule one.','v2c',21.96,23.22,1.85),('Butter goes on top.','v2c',23.90,25.99,.45),('Merry Christmas.','v2c',29.45,30.57,1.65)]
V,E=layout(L);SW=(E[0]+.08,E[0]+.96);BARN=V[10]-.35;KILL=E[10]+.16;BACK=V[11]-.30;DIG=V[15]-.02;SNOW=V[16]-.35;STALL=V[18]-.30;TOP_=V[20]-.45;YOU=E[21]+.30;END=round((E[22]+1.6)*24)/24
RAGE=E[9]+.75;HM=E[19]+.25
MASS=lambda y=1.50,x0=-3.3,x1=3.3:[cr([(x0,y-.05),(x0*.5,y+.03),(0,y),(x1*.5,y+.04),(x1,y-.04),(x1,-.4),(x0,-.4)],n=4) if False else np.array([[x0,-.4],[x0,y-.03],[x0*.6,y+.03],[x0*.2,y-.01],[x1*.25,y+.02],[x1*.7,y-.02],[x1,y+.02],[x1,-.4]])]
def hill(y=1.55,s=0):
    x=np.linspace(-3.4,3.4,60);return [np.vstack([np.stack([x,y+.10*np.sin(x*1.1+s)+.05*np.sin(x*2.7+s*2)],1),[[3.4,-.4],[-3.4,-.4]]])]
def flakes(t,n=34,seed=3):
    r=np.random.RandomState(seed);o=[]
    for i in range(n):x0,v,p,z=r.uniform(-3,3),r.uniform(.5,1.0),r.uniform(0,7),r.uniform(.022,.050);y=6.6-((t*v+p)%6.8);o.append(ell(x0+.16*math.sin(t*1.3+i),y,z,z,0,10))
    return o
def bowl(x,y,s=1.,butter=0,t=0.):
    """the bowl's own shadow"""
    P=[cr([(-.66,.62),(-.64,.36),(-.44,.10),(-.22,.0),(.22,.0),(.44,.10),(.64,.36),(.66,.62)],n=6),limb([(-.70,.62),(0,.60),(.70,.62)],[.045,.05,.045])];P[0]=np.vstack([P[0]])
    if butter:P+=[np.array([[-.26,.60],[-.24,.92],[.22,.95],[.27,.62]]),cr([(-.42,.60),(-.30,.74),(.0,.70),(.34,.73),(.46,.60)],n=5)]
    for k in(-.32,.02,.34) if t else ():P.append(limb([(k,1.02+.0*k),(k+.08*math.sin(t*3+k*9),1.20),(k-.08*math.sin(t*3+k*9+1),1.40),(k+.06*math.sin(t*3+k*9+2),1.58)],[.012,.030,.026,.006]))
    return mv(P,x,y,s)
def house(x,y,s=1.,f=1,lit=1):
    P=[R(-.72,.72,0,.98),np.array([[-.92,.92],[-.0,1.62],[.92,.92]]),R(.30,.50,1.1,1.62)];Q=[R(-.46,-.16,.36,.70),R(.14,.44,.36,.70)] if lit else [];q=mv(P,x,y,s,f),mv(Q,x,y,s,f);return q
def barnbox(y=1.55,door_=1.):
    """posts, a beam and hay: we are inside the barn"""
    P=[R(-2.45,-2.22,0,6.8),R(2.10,2.34,0,6.8),R(-3.3,3.3,4.72,4.94),np.array([[-2.3,3.95],[-1.45,4.8],[-1.65,4.8],[-2.3,4.18]]),np.array([[2.2,3.95],[1.35,4.8],[1.55,4.8],[2.2,4.18]])]
    r=np.random.RandomState(4)
    for i in range(26):x=r.uniform(-2.3,2.3);P.append(limb([(x,y-.05),(x+r.uniform(-.1,.1),y+r.uniform(.06,.17))],[.018,.004]))
    return P
class Butter(Show):
    name='ep2';END=END
    def buf(s,n):
        """the bowl shades its own butter, so give the hidden butter some light"""
        new=n not in s.bufs;A=super().buf(n)
        if n=='b2' and new:
            al=A['AL'].reshape(h,w,3);q=np.zeros((h,w),np.float32);y0,y1,x0,x1=1000,1300,280,820;c=al[y0:y1,x0:x1];q[y0:y1,x0:x1]=np.exp(-((c-[.94,.645,.11])**2).sum(2)/.012);q=cv2.GaussianBlur(q,(0,0),.7)[...,None]
            nl=np.clip(A['NR'].reshape(h,w,3)@np.float32([-.38,.80,.46]),0,1)[...,None];F=A['F'].reshape(h,w,3);F[:]=F*(1+.30*q)+al*q*(.20+1.05*nl)
            g=cv2.GaussianBlur(q[...,0],(0,0),30)[...,None];F+=al*g*.18*(1-q)*np.float32([1.,.85,.4])
        return A
    def frame(s,t,t2,seed):
        pr=lambda lx=-1.2:prm(lx,lr=.05,seed=seed,**BLUE);v=lambda i:V[i];Wd=[];D=[];Li=[];ov=[];vw=None;dz=None;cam=1.;cy=900;b=br(t2,3.)
        bl=lambda *k:0. if any(a<=t2<a+.10 for a in k) else 1.
        N=lambda x,y,sc,**k:(lambda q:(mv(q[0],x,y,sc),mv(q[1],x,y,sc)))(nisse(t2,**k))
        if t<BARN:                                                            # ---- the bowl, before
            p=swp(t,SW);lx=s.swing(p,'b0R','b0L','B') if t<SW[1] else (s.use('b0L'),-1.2)[1]
            e=ss(0,1,p)
            if e<.5:
                mo=cv(t2,(0,0),(1.65,0),(1.8,1),(2.3,1),(2.5,0));c,l=cow(t2,.5+.5*math.sin(t2*7),.5*math.sin(t2*2.2),cv(t2,(0,0),(1.6,0),(1.8,-.16),(2.5,-.16),(2.7,0)),0,moo=mo);k=max(abs(math.cos(math.pi*e)),.02) if p>0 else 1.
                q=sq(mv(c,-.18,.14,.92),k,1,(-.1,0));D=q;Li=sq(mv(l,-.18,.14,.92),k,1,(-.1,0));Wd=[(lines('This bowl','of porridge','killed a cow.',x=-.42,y=2.10,dy=.36,s=.325),1. if t<SW[0]-.04 else shut(t,-9,SW[0]+.12))]
            else:
                k=max(abs(math.cos(math.pi*e)),.02) if p<1 else 1.;grow=1.;kind='round';per=.75;nod=0.;mo=0.;th=None;ar=0.;eo=1.;look=0.;shk=0.;puff=0.;bel=0.;x=-.15;f=1;D+=MASS()
                if t<V[3]-.12:                                              # Well. He did.
                    look=cv(t2,(0,0),(V[1]-.1,0),(V[1],-.5),(V[2]-.05,-.5),(V[2]+.05,.35));nod=snap(t2,(0,0),(V[1]-.05,.14),(V[2],-.10));per=snap(t2,(0,.85),(V[1],.45),(V[2],.95));eo=bl(V[1]+.30)
                    Wd=[(lines('Well.',y=1.18,s=.42),shut(t,V[1]-.02,V[2]-.08)),(lines('He did.',y=1.18,s=.42),shut(t,V[2]-.02,V[3]-.16))]
                elif t<V[6]-.30:                                            # guards the farm
                    h1=house(-1.62,1.46,.85);D+=h1[0];Li+=h1[1];st=t2*9.;x=cv(t2,(V[3]-.1,-.80),(V[4]-.15,.80));walk=t2<V[4]-.15;th='lantern' if t2<V[4]-.08 else 'fork';ar=.10*math.sin(t2*9) if walk else snap(t2,(0,0),(V[4],.10),(V[4]+.25,0));per=.7+.10*math.sin(t2*9) if walk else .85
                    if t2>=V[5]-.05:th=None;ar=.55;nod=-.05;kind='sad' if t2>V[5]+.3 else 'round';per=.45;look=-.3
                    s_=st if walk else 0.;nis=N(x+.1,1.46,.75,perk=per,kind=kind,armv=ar,thing=th,nod=nod,step=s_,look=look);D+=nis[0];Li+=nis[1]
                    Wd=[(lines('He guards the farm.',y=1.16,s=.33),shut(t,V[3]-.02,V[4]-.10)),(lines('All year.',y=1.16,s=.38),shut(t,V[4]-.02,V[5]-.08)),(lines('For free.',y=1.16,s=.38),shut(t,V[5]-.02,V[6]-.34))]
                elif t<V[9]-.95:                                            # one thing
                    th='finger';ar=snap(t2,(0,.5),(V[6]-.05,-.16),(V[7]-.15,.0));bw=t2>=V[7]-.08;per=snap(t2,(0,.5),(V[6]-.1,1.05),(V[7],.85),(V[8],1.25));kind='happy' if t2>=V[7]+.2 else 'round';nod=snap(t2,(0,0),(V[6],-.08),(V[7],.08),(V[8],-.12))
                    x=-.55;st_=out((t2-V[7])/.30);bt=t2>=V[8]-.04
                    if bw:th=None;ar=.10;D+=bowl(.92,1.86+(1-st_)*2.6 if st_<1 else 1.86+.05*math.sin(t2*5),.82,0,t2);D+=[limb([(.20,2.46),(.62,2.36)],[.10,.09])]
                    if bt:q=out((t2-V[8]+.04)/.22);D+=mv([np.array([[-.30,.0],[-.28,.44],[.26,.47],[.31,.0]])],.92,2.36+(1-q)*2.6,1.)
                    star=out((t2-V[7])/.3)*(1+.12*math.sin(t2*8));D+=flakes(t2) if t2>=V[7] else []
                    nis=N(x,1.46,.75,perk=per,kind=kind,armv=ar,thing=th,nod=nod,sway=.05*math.sin(t2*6) if bw else 0);D+=nis[0];Li+=nis[1]
                    Wd=[(lines('He only asks','for one thing.',y=1.30,s=.33,dy=.36),shut(t,V[6]-.02,V[7]-.12)),(lines('Porridge on','Christmas Eve,',y=1.30,s=.33,dy=.36),shut(t,V[7]-.02,V[8]-.08)),(lines('with butter','on top.',y=1.30,s=.33,dy=.36),shut(t,V[8]-.02,V[9]-1.0))]
                else:                                                       # no butter
                    T0=V[9]-.95;a0=RAGE;D+=bowl(1.02,1.46,.86,0,t2) if True else [];x=-.62
                    nod=snap(t2,(0,0),(T0+.15,.30),(T0+.62,-.05),(V[9]+.05,.34),(E[9]-.25,-.04),(a0,-.16));kind='wide' if E[9]-.75<t2<a0 else 'angry' if t2>=a0 else 'round';eo=bl(E[9]-.05,E[9]+.22)
                    per=cv(t2,(T0,.95),(V[9]+1.0,.95),(E[9]+.1,.0),(a0-.05,-.05),(a0+.10,1.35),(BARN,1.35));look=cv(t2,(T0,.3),(E[9]-.3,.3),(E[9]-.2,-.25),(a0-.1,-.25),(a0,.4))
                    if t2>=a0:q=(t2-a0)/(BARN-a0);shk=.035*math.sin(t2*61)*(1+q);grow=1+.20*ss(0,1,q);puff=(t2*1.7)%1.+.12;mo=.4+.6*(math.sin(t2*17)>0)
                    ar=snap(t2,(0,.3),(a0+.15,-.55),(a0+.7,-.75));nis=N(x+shk,1.46,.75*grow,perk=per,kind=kind,eo=eo,mouth=mo,armv=ar,thing='finger' if t2>=a0+.15 else None,nod=nod,look=look,puff=puff);D+=nis[0];Li+=nis[1]
                    Wd=[(lines('This year, there','was no butter.',y=1.30,s=.33,dy=.36),shut(t,V[9]-.02,BARN-.10))]
                if t<V[3]-.12:nis=N(x,1.46,.75,perk=per,kind=kind,eo=eo,nod=nod,look=look);D+=nis[0];Li+=nis[1]
                if k<1:D=sq(D[1:],k,1,(-.1,0))+D[:1];Li=sq(Li,k,1,(-.1,0))
                cam=1+.05*ss(V[9]-.4,RAGE,t)+.05*ss(RAGE,BARN,t);cy=820
            z=1.012+.020*t/BARN
            f=s.draw((round(lx,3),seed,tuple(o for _,o in Wd)),lambda:cards2(D,Li,Wd),pr(lx));f=push(f,z*cam,cy)
            return s.shake(f,t,[RAGE],9) if t>RAGE-.1 else f
        if t<BACK:                                                            # ---- the barn
            s.use('bell');T0=BARN;y=1.46;D+=MASS()+barnbox(1.45);fall=t2-KILL;a=0. if fall<0 else -math.pi/2*min(1.,(fall/.34)**2) if fall<.34 else -math.pi/2-(-.10*math.sin(min(1,(fall-.34)/.22)*math.pi))
            mo=1. if on(t2,V[10]+.55,V[10]+1.15) else 0.;cw=.5+.5*math.sin(t2*7) if fall<0 else 0.;kn=cv(t2,(T0,0),(V[10]+1.9,0),(V[10]+2.1,-.20),(KILL,-.20));bx,by=.66,y
            c,l=cow(t2,cw,.4*math.sin(t2*2.4) if fall<0 else 0.,kn,0,moo=max(mo,1. if KILL-.10<t2<KILL+.2 else 0.),flat=fall>.30);c=mv(c,bx,by,.74,-1);l=mv(l,bx,by,.74,-1)
            if fall>=0:                                                   # up, over, and flat on her back
                q=min(1.,fall/.40);o=(bx-.05,by+1.1);a=-math.pi*q*q*(3-2*q);c=turn(c,a,o);l=turn(l,a,o);lo=min(p[:,1].min() for p in c);up_=.30*math.sin(math.pi*q)+(.10*abs(math.sin((fall-.40)*9))*math.exp(-(fall-.40)*5) if fall>.40 else 0);c=mv(c,-.22*q,by-.02-lo+up_);l=mv(l,-.22*q,by-.02-lo+up_)
            D+=c;Li+=l
            x=cv(t2,(T0,-3.0),(V[10]+1.75,-1.62),(KILL-.30,-1.62),(KILL-.05,-1.44),(KILL+.9,-1.44),(BACK-.35,-1.58));wk=t2<V[10]+1.75;hit=snap(t2,(0,-.35),(V[10]+2.0,-1.05),(KILL-.08,.35),(KILL+.95,.10),d=.12)
            kd='angry' if t2<KILL+.55 else 'wide' if t2<KILL+1.05 else 'round';per=1.25+.08*math.sin(t2*10) if wk else snap(t2,(0,1.25),(KILL,1.35),(KILL+.6,.75));nis=N(x,y,.74,perk=per,kind=kd,armv=hit,thing='spoon',step=t2*11 if wk else 0,mouth=.6 if on(t2,KILL-.1,KILL+.15) else 0,nod=snap(t2,(0,.08),(KILL+.5,-.04),(KILL+1.1,.06)),look=-.3 if t2>KILL+1.05 else 0);D+=nis[0];Li+=nis[1]
            Wd=[(lines('So he marched out','to the barn,',y=1.29,s=.285,dy=.305),shut(t,V[10]-.02,V[10]+2.36)),(lines('and he killed','their best cow.',y=1.29,s=.285,dy=.305),shut(t,V[10]+2.40,BACK-.08))]
            f=s.draw((seed,tuple(o for _,o in Wd)),lambda:cards2(D,Li,Wd),pr());f=push(f,1.02+.03*(t-T0)/(BACK-T0),880);return s.shake(f,t,[KILL+.40],16)
        if t<SNOW:                                                            # ---- back to the bowl
            T0=BACK;dug=t>=DIG;s.use('b2' if dug else 'b1');D+=MASS();eat=V[13]-.05<=t2<V[14]-.15;cyc=(t2-V[13])*1.9
            if not dug:
                D+=bowl(1.02,1.46,.86,0,0);x=-.60;ar=-.10 if not eat else -.10+.55*(.5+.5*math.cos(cyc*2*math.pi));mo=1. if eat and (cyc%1)>.42 and (cyc%1)<.72 else 0.;bel=cv(t2,(V[13],0),(V[14],1));nod=(.18*(math.cos(cyc*2*math.pi)>0) if eat else snap(t2,(0,.0),(V[12],.18),(V[14]-.1,.30),(V[14]+.5,.42)));kd='happy' if eat else 'round';per=.65+.12*math.sin(cyc*2*math.pi) if eat else snap(t2,(0,.60),(V[12],.75),(V[14],.85));look=.3
                eo=1.
            else:
                q=t2-DIG;D+=bowl(1.02,1.46,.86,0,0);x=-.60;ar=snap(t2,(0,-.10),(E[15]+.35,.95));mo=.35 if on(t2,DIG+.05,DIG+1.6) else 0.;bel=1.;nod=snap(t2,(0,.42),(DIG+.02,.10),(E[15]+.9,.26),(E[15]+1.8,.34));kd='wide' if t2<E[15]+.95 else 'sad';per=cv(t2,(DIG,1.0),(DIG+.10,1.35),(E[15]+.3,1.25),(E[15]+1.5,-.05),(99,-.05));look=cv(t2,(DIG,.4),(E[15]+.9,.4),(E[15]+1.1,-.3),(E[15]+1.9,-.3),(E[15]+2.1,.4));eo=bl(DIG+.42,DIG+.68,E[15]+1.2)
            drop=t2>=E[15]+.35;nis=N(x,1.46,.75,perk=per,kind=kd,eo=eo,mouth=mo,armv=ar,thing=None if drop else 'spoon',nod=nod,look=look,belly=bel);D+=nis[0];Li+=nis[1]
            if drop:
                q=min(1.,(t2-E[15]-.35)/.32);D+=mv(turn([limb([(-.5,0),(.5,0)],[.045,.04]),ell(.62,0,.22,.14)],-1.2-3.4*q,(0,0)),.62+.5*q,3.0-1.32*q**2)
                if t2>E[15]+1.55:k=(t2-E[15]-1.55)/.7;D+=[cr([(-.30+.0,0),(-.0,.0),(0,0)],n=2)] if False else mv([cr([(0,.12),(.06,-.02),(0,-.08),(-.06,-.02)],n=5)],.10,3.52-1.9*min(1,k)**2) if k<1 else []
            Wd=[(lines('Then he went back.',y=1.16,s=.31),shut(t,V[11]-.02,V[12]-.08)),(lines('He was still hungry.',y=1.16,s=.31),shut(t,V[12]-.02,V[13]-.12)),(lines('He ate, and he ate,',y=1.28,s=.31),shut(t,V[13]-.02,V[14]-.12)),(lines('all the way down.',y=.93,s=.31),shut(t,V[13]+2.34,V[14]-.12)),
                (lines('And at the bottom','of the bowl,',y=1.28,s=.31,dy=.35),shut(t,V[14]-.02,DIG-.02)),(lines('there was','the butter.',y=1.28,s=.33,dy=.36),shut(t,V[15]-.02,SNOW-.12))]
            f=s.draw((seed,tuple(o for _,o in Wd),dug),lambda:cards2(D,Li,Wd),pr());return push(f,1.02+.03*(t-T0)/(DIG-T0) if not dug else 1.055+.10*ss(DIG-.01,DIG+.12,t)+.035*(t-DIG)/(SNOW-DIG),1080 if dug else 900)
        if t<STALL:                                                           # ---- through the snow
            s.use('bell');T0=SNOW;sc=t2*.55;D+=hill(1.68,sc)+flakes(t2,54,8);h1=house(cv(t2,(T0,2.2),(E[16]+.2,-1.75)),1.66,.74);D+=h1[0];Li+=h1[1];tk=t2>=V[17]-.12;x=cv(t2,(T0,-1.9),(E[16],-.35),(V[17]-.1,-.35),(STALL,1.10));wk=t2<E[16]+.05 or tk;q=N(x+(.12 if tk else 0),1.70+.05*abs(math.sin(t2*8)),.72,perk=.10+.12*math.sin(t2*8) if not tk else .75,kind='sad' if not tk else 'round',step=t2*8 if wk else 0,nod=.18 if not tk else .02,armv=.25,look=0 if not tk else -.35*(math.sin(t2*3)>0),eo=bl(E[16]+.15));D+=q[0];Li+=q[1]
            if tk:cx=x-1.95-(1-out((t2-V[17]+.12)/.5))*1.6;c,l=cow(t2,.5+.5*math.sin(t2*6),.4*math.sin(t2*3),.05,t2*8);D+=mv(c,cx,1.68,.60);Li+=mv(l,cx,1.68,.60);D+=[limb([(x+.25,2.64),(x-.35,2.50),(cx+.92,2.98)],[.025,.025,.025])]
            Wd=[(lines('He walked through the snow','to the neighbor\u2019s farm,',y=1.30,s=.255,dy=.29),shut(t,V[16]-.02,V[17]-.10)),(lines('and he took','their best cow.',y=1.30,s=.285,dy=.305),shut(t,V[17]-.02,STALL-.08))]
            f=s.draw((seed,tuple(o for _,o in Wd)),lambda:cards2(D,Li,Wd),pr());return push(f,1.02+.02*(t-T0)/(STALL-T0),880)
        if t<TOP_:                                                            # ---- the empty stall
            s.use('bell');T0=STALL;D+=MASS()+barnbox(1.45);cx=cv(t2,(T0,-2.6),(V[18]+1.6,.30));wk=t2<V[18]+1.6;mo=1. if on(t2,HM,HM+.55) else 0.;c,l=cow(t2,.5+.5*math.sin(t2*6) if t2<HM-.2 else 0,.4*math.sin(t2*3),snap(t2,(0,0),(HM,-.18),(HM+.62,.05)),t2*8 if wk else 0,moo=mo);D+=mv(c,cx+.15,1.46,.66);Li+=mv(l,cx+.15,1.46,.66)
            x=cv(t2,(T0,-3.6),(V[18]+1.6,-1.62),(V[19]-.2,-1.62));sh=t2>=HM+.10;q=N(x,1.46,.74,perk=snap(t2,(0,.55),(V[19],.35),(HM+.05,1.3),(HM+.7,.6)),kind='wide' if on(t2,HM+.02,HM+.6) else 'round',step=t2*8 if wk else 0,armv=snap(t2,(0,.5 if not wk else -.2),(V[18]+1.7,.2),(HM+.12,-.50),(HM+.95,-.35)),thing='finger' if sh else None,nod=snap(t2,(0,0),(V[19],-.04),(HM+.08,.06)),look=(-.4 if math.sin(t2*4.2)>0 else .4) if t2>V[19]-.1 and not sh else .2,eo=bl(V[19]+.9));D+=q[0];Li+=q[1]
            Wd=[(lines('He put her in','the empty stall.',y=1.29,s=.285,dy=.305),shut(t,V[18]-.02,V[19]-.12)),(lines('He never','said a word.',y=1.29,s=.30,dy=.31),shut(t,V[19]-.02,TOP_-.10))]
            f=s.draw((seed,tuple(o for _,o in Wd)),lambda:cards2(D,Li,Wd),pr());return push(f,1.02+.025*(t-T0)/(TOP_-T0),880)
        s.use('b3');T0=TOP_;D+=MASS();u=out((t-YOU)/.8);dz=5.6*(1-u)+1.30 if t>=YOU else None                              # ---- rule one
        ju=.10*abs(math.sin(t2*7)) if t2>V[21]-.05 else 0.;D+=bowl(1.02,1.46,.86,1,t2);q=N(-.60,1.46+ju,.75,perk=snap(t2,(0,.55),(V[20],.95),(V[21],1.15))+.08*math.sin(t2*7),kind='round' if t2<V[21]+.2 else 'happy',thing='spoon' if t2>V[21]-.1 else 'finger',armv=snap(t2,(0,.4),(V[20]-.05,-.20),(V[21],-.05))+(.22*math.sin(t2*7) if t2>V[21]+.3 else 0),nod=snap(t2,(0,0),(V[20],-.08),(V[21],.12),(V[21]+1.0,-.06)),look=cv(t2,(T0,-.3),(V[21]-.1,-.3),(V[21],.4)),eo=bl(V[20]+.7));D+=q[0]+flakes(t2,30,5);Li+=q[1]
        Wd=[(lines('So, rule one.',y=1.28,s=.33),shut(t,V[20]-.02,V[22]-.14)),(lines('Butter goes on top.',y=.92,s=.31),shut(t,V[21]-.02,V[22]-.14)),(lines('Merry Christmas.',y=1.16,s=.36),shut(t,V[22]-.02))]
        def cs():
            a,q_=cards2(D,Li,Wd)
            if dz is not None:v0,v1=viewer2(LP,0.,dz,'hat');a.append(v0);q_.append(v1)
            return a,q_
        f=s.draw((seed,dz,tuple(o for _,o in Wd)),cs,pr());return push(f,1.02+.03*(t-T0)/(END-T0),900)
def sounds():
    I=[(1.72,fx.moo(.75,1.05),.55),(SW[0]-.02,sd.swing(.92),.95),((SW[0]+SW[1])/2-.12,fx.flip(4),.75),(V[1]-.05,fx.grumble(.35),.30),(V[2]+.62,fx.pop_(.6),.5)]
    a=V[3]-.1;k=0
    while a<V[4]-.2:I.append((a,fx.crunch(k,1),.55));a+=.349;k+=1
    I+=[(V[4]-.08,fx.tock(5,1,.6),.7),(V[5]-.02,fx.pop_(.6),.35),(V[6]-.05,fx.pop_(1),.5),(V[7]-.02,sd.whoosh(.4),.5),(V[7]+.30,fx.tock(9,1,.8),.6),(V[8]+.18,fx.pop_(1.2),.8),(V[8]+.35,fx.jingle(.7),.6)]
    I+=[(V[9]-.62,fx.grumble(.40),.35),(E[9]+.02,sd.creak(.55,60,.4),.35),(RAGE-.02,fx.thud(.6),.8),(RAGE+.05,fx.steam(BARN-RAGE-.08),1.),(RAGE+.18,fx.grumble(1.1,1.2),.95)]
    a=BARN+.05;k=0
    while a<V[10]+1.72:I.append((a,fx.crunch(20+k,1.2),.80));a+=.286;k+=1
    I+=[(V[10]+.55,fx.moo(.60,1.08),.30),(KILL-.10,sd.whoosh(.25),.9),(KILL-.02,fx.tock(3,1.4,.5),1.),(KILL,fx.moo(.38,1.45),.8),(KILL+.40,fx.thud(1.3),1.15),(KILL+.42,fx.clonk(1.),.85),(KILL+.62,fx.clonk(.4,1.03),.5),(KILL+.90,fx.clonk(.2,1.05),.35)]
    I+=[(V[12]-.05,fx.grumble(.7,.8),.6)];cyc=0
    while V[13]+cyc/1.9<V[14]-.2:a=V[13]+cyc/1.9;I+=[(a+.02,fx.tock(60+cyc,.5,.9),.55),(a+.24,fx.slurp(cyc),.75),(a+.40,fx.gulp(),.45)];cyc+=1
    I+=[(DIG+.42-.30,fx.pop_(.4),.0),(E[15]+.64,fx.spoon(),.85),(E[15]+1.05,sd.creak(.7,52,.4),.35),(E[15]+2.22,fx.gulp(),.25)]
    a=SNOW+.05;k=0
    while a<STALL-.1:
        if a<E[16]+.05 or a>V[17]-.1:I.append((a,fx.crunch(40+k,1),.62))
        a+=.393;k+=1
    I+=[(V[17]-.10,fx.clonk(.35),.45),(V[17]+.9,fx.clonk(.25,1.02),.35),(E[17]+.25,fx.moo(.6,1.12),.45),(STALL+.02,sd.creak(.6,80,.5),.55)]
    a=STALL+.1;k=0
    while a<V[18]+1.6:I.append((a,fx.crunch(70+k,.7),.40));a+=.393;k+=1
    I+=[(HM,fx.moo(.65,1.10),.80),(HM+.52,fx.bp(np.random.RandomState(3).randn(int(.55*fx.SR)),2600,8500)*np.hanning(int(.55*fx.SR))*.16,.9)]
    I+=[(TOP_+.02,fx.pop_(.9),.6),(V[21]+1.0,fx.tock(4,.7,1.1),.5),(YOU,sd.whoosh(.85),.85),(V[22]-.10,fx.jingle(2.2),1.0)]
    B=bed(END,[(fx.wind(STALL-SNOW+.4,.060),SNOW-.2),(fx.wind(BARN-V[7]+.0,.016),V[7]),(fx.wind(END-TOP_,.016),TOP_)]);return build(L,V,I,B,END)
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='sound':
        y,r=sounds();sd.save('out/ep2.wav',y);print('end',END);[print(f'{a:6.2f} {b:6.2f} {q:5.1f} dB  {l[0]}') for a,b,q,l in zip(V,E,r,L)]
    else:main(Butter)

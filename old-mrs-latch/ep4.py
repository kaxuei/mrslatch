"""Episode 4: The rock. Two trolls, one ship, not enough night."""
from eng import *
import eng
push=eng.push
from mixlib import layout,build,bed
import sfx2 as fx,sound as sd
L=[('These two rocks were almost home.','v4a2',5.50,8.48,.15),('They were trolls.','v4a',7.07,8.23,1.30),('Husband and wife.','v4a2',11.49,13.07,.45),
('Trolls only walk at night.','v4a',10.53,12.55,1.05),('One touch of sunlight, and they turn to stone.','v4a2',19.50,22.66,.55),
('One night, they saw a ship.','v4a2',24.65,26.71,1.75),('A big one, with three masts.','v4a2',28.20,30.39,.55),('She said it was too heavy.','v4b',4.04,5.99,.95),('He said, just one ship.','v4b',7.11,9.31,.50),
('So they waded out, and they pulled.','v4b',10.14,13.45,.85),('All night long, they pulled.','v4b',14.35,16.44,1.35),('Then the sky turned pink.','v4b',17.46,19.02,1.45),('She said, leave it.','v4b',19.70,20.70,.55),('He said, we\u2019re almost home.','v4b',21.57,23.51,.55),
('She could have run.','v4b',24.36,25.34,1.10),('She stayed.','v4b',26.34,27.13,.95),('They\u2019re still standing there, off the south coast of Iceland,','v4c',4.30,9.11,3.35),('with the ship between them.','v4c',9.92,11.58,.40),
('So, rule one.','v4c',15.08,17.48,1.15),('Steal smaller ships.','v4c',18.70,20.73,.45)]
V,E=layout(L);SW=(E[0]+.10,E[0]+1.06);SEA=V[5]-.45;HAUL=V[10]-.40;SUN=E[15]+.85;HIT=SUN+1.02;YOU=E[19]+.10;END=round((E[19]+2.4)*24)/24
FLASH=V[4]+1.72;G=2.42;HV=[V[10]+.10,V[10]+1.05,V[10]+2.00,V[11]+1.75,V[13]+.35]
def ground(y=G):return [np.array([[-3.4,-.4],[-3.4,y-.04],[-2.2,y+.03],[-1.0,y-.02],[.2,y+.02],[1.3,y-.02],[2.4,y+.03],[3.4,y],[3.4,-.4]])]
def shipstone(x,y,s):return [np.array([[x+s*a,y+s*b] for a,b in [(-1.0,-.1),(-.92,.42),(-.70,.52),(-.60,1.36),(-.55,1.62),(-.49,1.30),(-.42,.60),(-.14,.64),(-.05,1.9),(.02,2.42),(.09,1.86),(.14,.62),(.40,.58),(.48,1.30),(.55,1.70),(.61,1.26),(.68,.50),(.90,.40),(1.0,-.1)]])]
def sun(x,y,r,t,rays=1.):
    P=[ell(x,y,r,r)]
    for k in range(10):a=k*math.pi/5+t*.35;c,s=math.cos(a),math.sin(a);l=r*(1.62+.10*math.sin(t*6+k))*rays;P.append(np.array([[x+r*1.18*math.cos(a-.10),y+r*1.18*math.sin(a-.10)],[x+l*c,y+l*s],[x+r*1.18*math.cos(a+.10),y+r*1.18*math.sin(a+.10)]]))
    return P
def moon(x,y,r):
    a=np.linspace(.5*math.pi,1.5*math.pi,30);return [np.vstack([np.stack([x+r*np.cos(a),y+r*np.sin(a)],1),np.stack([x+r*.42*np.cos(a[::-1]),y+r*np.sin(a[::-1])],1)])]
def sea_(t,y,am=.06):
    x=np.linspace(-3.4,3.4,150);q=y+am*np.sin(x*2.9+t*1.6)+am*.5*np.sin(x*6.3-t*2.2)+am*.8*np.maximum(0,np.sin(x*2.9+t*1.6))**6;return [np.vstack([np.stack([x,q],1),[[3.4,-.4],[-3.4,-.4]]])]
class Rock(Show):
    name='ep4';END=END
    def frame(s,t,t2,seed):
        D=[];Li=[];Wd=[];dz=None;z=LO;pn=lambda lx=-1.2,d=None:prm(lx,d,seed=seed,**BLUE);S=.62
        bl=lambda *k:0. if any(a<=t2<a+.10 for a in k) else 1.
        M=lambda q,x,y,sc,f=1:(mv(q[0],x,y,sc,f),mv(q[1],x,y,sc,f))
        def add(q):
            for a in q[0]:D.append(a)
            for a in q[1]:Li.append(a)
        if t<SEA:                                                             # ---- rocks, then who they are
            p=swp(t,SW);lx=s.swing(p,'rkR','rkL','R');e=ss(0,1,p);D+=ground();k=max(abs(math.cos(math.pi*e)),.03) if 0<p<1 else 1.;fl=on(t2,FLASH,FLASH+.62)
            if e<.5 or fl:
                a=stone(3,-1.22,1.10*k,2.72,G-.05)+stone(8,1.28,1.02*k,2.36,G-.05);D+=a
            else:
                kd='wide' if on(t2,V[4]-.05,FLASH) or on(t2,FLASH+.6,FLASH+1.2) else 'happy' if on(t2,V[2]+.25,E[2]+.55) else 'round';up=on(t2,V[3]-.1,V[4]-.1)
                l1=snap(t2,(0,0),(V[1],-.05),(V[2]-.05,.06),(V[3],-.13),(V[4]-.05,.10),(FLASH+.6,.04));l2=snap(t2,(0,0),(V[1]+.12,-.05),(V[2]+.05,.05),(V[3]+.10,-.13),(V[4]+.02,.12),(FLASH+.6,.05))
                a1=.08*math.sin(t2*2.);a2=snap(t2,(0,0),(V[2]+.10,-.62),(V[2]+.62,-.42),(V[2]+.95,-.62),(V[3],-.05),(V[4],-.80),(FLASH+.7,0));sh=.02*math.sin(t2*50) if t2>FLASH+.6 else 0
                add(M(him(l1,a1,kd,bl(V[1]+.35,V[2]+.12)),-1.50+sh,G-.02,S*k if False else S,-1));add(M(her(l2,a2,kd,bl(V[1]+.62,V[3]+.7),braid=math.sin(t2*2.)*.5),1.42-sh,G-.02,S))
                if k<1:
                    n=len(him()[0]);D[1:]=[sq([q],k,1,(-1.2,0) if q[:,0].mean()<0 else (1.3,0))[0] for q in D[1:]];Li[:]=[sq([q],k,1,(-1.2,0) if q[:,0].mean()<0 else (1.3,0))[0] for q in Li]
            if t2>=V[3]-.10 and t2<V[4]-.06:Li+=moon(.18,5.00-(1-out((t2-V[3]+.1)/.35))*-1.2,.30)
            if t2>=V[4]-.04 and t2<FLASH+.62:q=out((t2-V[4]+.04)/.35);Li+=sun(.06,5.02+(1-q)*1.3,.27,t2)
            Wd=[(lines('These two rocks','were almost home.',y=2.04,s=.33,dy=.38),1. if t<SW[0]-.04 else shut(t,-9,SW[0]+.12)),(lines('They were trolls.',y=1.92,s=.36),shut(t,V[1]-.02,V[2]-.08)),(lines('Husband and wife.',y=1.92,s=.36),shut(t,V[2]-.02,V[3]-.14)),(lines('Trolls only','walk at night.',y=2.04,s=.33,dy=.38),shut(t,V[3]-.02,V[4]-.08)),
                (lines('One touch','of sunlight,',y=2.04,s=.33,dy=.38),shut(t,V[4]-.02,V[4]+1.56)),(lines('and they turn','to stone.',y=2.04,s=.33,dy=.38),shut(t,V[4]+1.60,SEA-.08))]
            f=s.draw((round(lx,3),tuple(o for _,o in Wd),seed),lambda:cards2(D,Li,Wd,z=LO),pn(lx));f=push(f,1.012+.026*t/SEA,860);return s.shake(f,t,[FLASH],10)
        if t<HAUL:                                                            # ---- the ship
            s.use('tsh');T0=SEA;w0=1.50;sx=.16+.05*math.sin(t2*.9);sc=cv(t2,(T0,.15),(V[6]-.1,.27),(V[6]+.9,.50),(E[6]+.35,.50),(V[7]+.35,.37),(99,.37));pull=V[9]+2.10;tl=0. if t2<pull else .10*math.sin((t2-pull)*7)*math.exp(-(t2-pull)*1.2)+.05;sp,_=ship2(t2-T0);D+=mv(turn(sp,tl,(0,.4)),sx-(.0 if t2<pull else .10*out((t2-pull)/.4)),w0-.20,sc)
            rise=cv(t2,(T0+.2,-2.4),(T0+.7,-1.62),(V[7]-.25,-1.62),(V[7]+.05,-.92),(V[9]-.05,-.92),(V[9]+.9,-.35),(pull,-.35));no=.09*math.sin((t2-V[7])*13) if on(t2,V[7]+.1,E[7]) else 0.;pl=.07*math.sin((t2-V[8])*8) if on(t2,V[8],E[8]) else 0
            k1='wide' if t2<V[7] else 'round' if t2<V[8]-.05 else 'sad' if t2<E[8]+.3 else 'angry' if t2>pull-.1 else 'round';k2='wide' if on(t2,T0,V[6]+.8) else 'angry' if on(t2,V[7]-.05,E[7]+.2) else 'round' if t2<pull else 'angry'
            m1=.5+.5*math.sin(t2*19) if on(t2,V[8]+.62,E[8]) else 0.;m2=.5+.5*math.sin(t2*17) if on(t2,V[7]+.35,E[7]) else 0.
            in_=cv(t2,(T0,-.22),(V[7]-.2,-.22),(V[7]+.2,0),(V[9],0),(pull-.1,.34));a1=snap(t2,(0,.2),(V[8],-.95),(V[8]+.55,-.75),(V[8]+1.1,-.98),(V[9]+.6,-.35),(pull,-.55));a2=snap(t2,(0,.2),(V[7],-.55),(V[9]+.6,-.20),(pull,-.42))
            q=him(-.05+pl+(.10 if t2>pull else 0),a1,k1,bl(V[6]+.9,V[9]+.3),mouth=m1,look=-.1);add(M(q,-1.86+in_,w0+rise,.51,-1));q=her(no+(.08 if t2>pull else 0),a2,k2,bl(V[6]+.4,V[8]+.5),mouth=m2,braid=.6*math.sin(t2*2.3));add(M(q,2.00-in_,w0+rise+.06,.51))
            D+=sea_(t2,w0,.055);Li=[np.array(q) for q in Li];ov=sea_(t2,w0,.055)
            Li+=moon(-1.05,4.30,.26) if t2<V[7] else []
            Wd=[(lines('One night,','they saw a ship.',y=1.24,s=.31,dy=.35),shut(t,V[5]-.02,V[6]-.10)),(lines('A big one,','with three masts.',y=1.24,s=.31,dy=.35),shut(t,V[6]-.02,V[7]-.12)),(lines('She said it was','too heavy.',y=1.24,s=.31,dy=.35),shut(t,V[7]-.02,V[8]-.10)),
                (lines('He said,','just one ship.',y=1.24,s=.31,dy=.35),shut(t,V[8]-.02,V[9]-.12)),(lines('So they','waded out,',y=1.24,s=.31,dy=.35),shut(t,V[9]-.02,V[9]+2.06)),(lines('and they pulled.',y=1.08,s=.33),shut(t,V[9]+2.10,HAUL-.08))]
            pr=prm(-1.2,lr=.05,seed=seed,**BLUE);f=s.draw((tuple(o for _,o in Wd),seed),lambda:cards2(D,Li,Wd,over=ov),pr);f=push(f,1.012+.03*(t-T0)/(HAUL-T0),900);return s.shake(f,t,[pull],9)
        s.use('rkL');T0=HAUL                                                  # ---- all night, and then morning
        if t<SUN+2.0:
            go=sum(out((t2-h_)/.45) for h_ in HV);ph=[max(0,1-abs(t2-h_-.13)/.36) for h_ in HV];hv=max(ph);x0=.40-.07*go;edge=float(np.interp(t,[0,V[11]-.9,E[11]+.2,V[14],SUN,SUN+1.5],[3.9,3.9,2.30,1.98,1.86,-4.4]))
            pan=t2>=V[12]-.1;kh='angry' if hv>.25 else 'sad' if on(t2,V[13]-.1,V[14]+.6) else 'wide' if on(t2,V[11]+.7,V[12]+.3) else 'round'
            m1=.5+.5*math.sin(t2*17) if on(t2,V[13]+.72,E[13]) else (.7 if hv>.6 else 0.);m2=.5+.5*math.sin(t2*19) if on(t2,V[12]+.45,E[12]) else (.6 if hv>.7 else 0.)
            away=cv(t2,(T0,0),(V[14]-.35,0),(V[14]+.55,.46),(V[15]-.25,.46),(V[15]+.40,0),(99,0));D+=ground();s1=.56
            q=him(-.06*hv+(-.10 if on(t2,V[11]+.7,V[12]) else 0)+(.07 if on(t2,V[13]-.1,V[14]) else 0),.10*hv-.04,kh,bl(V[10]+.7,V[13]+1.2,V[15]+.55),mouth=m1);add(M(q,-.84+x0*.8,G-.02+.03*hv,s1))
            D+=mv(turn(figs.ship(.07),-.05*hv,(1.42,.1)),-.80+x0*.9,G-.02+.02*hv,.60)
            rp=np.array([-.84+x0*.8,G]);D+=[limb([(rp[0]+.10,G+2.02),(rp[0]+.52,G+1.30-.05*(1-hv)),(rp[0]+.86,G+.70)],[.022]*3)]
            kw='angry' if hv>.25 and t2<V[11] else 'wide' if on(t2,V[11]+.4,V[14]) else 'sad' if on(t2,V[14]-.1,V[15]+.1) else 'round';q=her((.10*hv if away<.05 else 0)+(-.10 if on(t2,V[11]+.4,V[12]) else 0)+(.10*math.sin(t2*12) if on(t2,V[12]+.1,E[12]) else 0),(-.10-.25*hv) if away<.05 else .35,kw,bl(V[10]+1.3,V[14]+.8,V[15]+.7),mouth=m2,braid=.7*math.sin(t2*2.6)+.8*hv);add(M(q,1.66+x0*.6+away,G-.02+.02*hv,s1))
            mt=(t2-T0)/(V[11]-T0)
            if t2<V[11]+.1:Li+=moon(.30,5.12-.95*mt,.24)
            Wd=[(lines('All night long,','they pulled.',y=2.04,s=.33,dy=.38),shut(t,V[10]-.02,V[11]-.12)),(lines('Then the sky','turned pink.',y=2.04,s=.33,dy=.38),shut(t,V[11]-.02,V[12]-.10)),(lines('She said, leave it.',y=1.90,s=.34),shut(t,V[12]-.02,V[13]-.10)),(lines('He said, we\u2019re','almost home.',y=2.04,s=.33,dy=.38),shut(t,V[13]-.02,V[14]-.12)),
                (lines('She could have run.',y=1.90,s=.33),shut(t,V[14]-.02,V[15]-.12)),(lines('She stayed.',y=1.90,s=.38),shut(t,V[15]-.02,SUN+.35))]
            nA=(seed,tuple(o for _,o in Wd),round(edge,3) if t<SUN else 0)
            if t<SUN:
                f=s.draw(nA,lambda:cards2(D,Li,Wd,z=LO),pn(-1.2,(edge,.05,4.6,.80,.20)));f=push(f,1.012+.045*(t-T0)/(SUN-T0),850);return s.shake(f,t,[h_+.12 for h_ in HV],5)
        D2=ground()+stone(3,-1.52,.92,2.66,G-.05)+shipstone(.02,G-.04,.92)+stone(8,1.56,.86,2.30,G-.05);B0=SUN+1.6
        if t2>B0:
            for i,(vx,y,ph,sz) in enumerate(((-.42,4.9,0,.26),(-.36,5.15,1.3,.20),(.30,4.7,2.6,.23))):D2+=bird(((2.9 if vx<0 else -2.9)+vx*(t2-B0-i*.8)),y+.08*math.sin(t2*1.5+i),t2*9+ph,sz*2.2)
        gl=V[17]+.35
        if t2>gl:q=out((t2-gl)/.7);pk=on(t2,V[18]-.35,V[18]+.05) or on(t2,V[19]-.1,V[19]+.2);D2+=(gull(-1.46+(1-q)*2.4,G+2.56+(1-q)*1.0,.62,-1 if t2<V[19]+.9 else 1) if q>=.98 else bird(-1.46+(1-q)*2.4,G+2.80+(1-q)*1.0,t2*12,.62))
        W2_=[(lines('They\u2019re still','standing there,',y=2.04,s=.33,dy=.38),shut(t,V[16]-.02,V[16]+2.46)),(lines('off the south coast','of Iceland,',y=2.04,s=.33,dy=.38),shut(t,V[16]+2.50,V[17]-.08)),(lines('with the ship','between them.',y=2.04,s=.33,dy=.38),shut(t,V[17]-.02,V[18]-.14)),(lines('So, rule one.',y=2.06,s=.34),shut(t,V[18]-.02)),(lines('Steal smaller ships.',y=1.68,s=.33),shut(t,V[19]-.02))]
        u=out((t-YOU)/.9);dz=5.6*(1-u)+2.75 if t>=YOU else None;pb=pn(-1.2,(-99,.05,4.6,.80,.20))
        def cs():
            a,q_=cards2(D2,[],W2_,z=LO)
            if dz is not None:v0,v1=viewer2(LP,0.,dz,'horns',zc=7.2);a.append(v0);q_.append(v1)
            return a,q_
        if t<SUN+2.0:                                                         # the light sweeps in from the right and everything behind it is stone
            if eng.PREV:return shade(cs(),pb,eng.w,eng.h) if edge<-1 else shade(cards2(D,Li,Wd,z=LO),pn(-1.2,(edge,.05,4.6,.80,.20)),eng.w,eng.h)
            k=(nA,round(edge,2))
            if k!=getattr(s,'lk',None):
                s.fA=shade(cards2(D,Li,Wd,z=LO),pn(-1.2,(edge,.05,4.6,.80,.20)),w,h);s.fB=shade(cs(),pb,w,h);s.lk=k
            if not hasattr(s,'Ew'):
                ps=arr(3,4).reshape(h,w,4).copy();po=arr(4,4).reshape(h,w,4).copy();P=np.where((ps[...,3:]>po[...,3:]),ps,po)[...,:3];s.Ew=P[...,0]+P[...,1]*.10+P[...,2]*.16
            m=np.clip((s.Ew-edge)/.05+.5,0,1);m=(m*m*(3-2*m)*255).astype(np.uint8);m=cv2.merge([m,m,m]);f=cv2.add(cv2.multiply(s.fA,255-m,scale=1/255),cv2.multiply(s.fB,m,scale=1/255));f=push(f,1.057,850);return s.shake(f,t,[HIT-.45,HIT-.05,HIT+.30],12)
        f=s.draw((seed,dz,tuple(o for _,o in W2_)),cs,pb);return push(f,1.057-.030*ss(SUN+2.0,V[17],t),850)
def sounds():
    I=[(SW[0]-.02,sd.swing(1.),.95),((SW[0]+SW[1])/2-.12,fx.flip(5),.75),(V[1]-.30,fx.grumble(.5,.8),.55),(V[2]+.10,fx.tock(5,.6,.6),.4),(V[2]+.62,fx.grumble(.45,.6),.40),(V[3]-.08,fx.pop_(.7),.5),(V[4]-.03,fx.pop_(1),.7),(FLASH-.01,sd.crack(),.62),(FLASH+.62,fx.grumble(.5,1.1),.7)]
    p=V[9]+2.10;I+=[(V[6]-.05,sd.creak(.7,70,.5),.45),(V[7]-.20,sd.whoosh(.5),.5),(V[8]+.0,fx.grumble(.35,.5),.35),(V[9]+.25,sd.whoosh(.8),.7),(p-.02,sd.step(1.),.6),(p+.02,sd.creak(.8,80,1.),.45)]
    for i,h_ in enumerate(HV):I+=[(h_+.03,sd.step(1),.62),(h_+.10,sd.creak(.60,86+6*i),.38),(h_+.05,fx.grumble(.40,1.),.30)]
    I+=[(V[11]-.15,sd.whoosh(1.2),.35),(V[14]+.0,foot_(1),.45),(V[14]+.30,foot_(2),.40),(V[15]-.10,foot_(3),.45),(V[15]+.18,foot_(4),.5),(SUN-.05,sd.whoosh(1.2),.65),(HIT-.48,sd.crack(),.80),(HIT-.05,sd.crack(),1.0),(HIT+.30,fx.thud(1.1),.8)]
    I+=[(HIT+1.35,fx.gullcry(),.75),(V[17]+1.0,fx.gullcry(.8),.55),(V[18]-.75,fx.gullcry(1.),.6),(E[19]+1.15,fx.gullcry(1.1),.85),(YOU,sd.whoosh(.9),.75),(V[17]+.95,fx.tock(8,.4,1.4),.5)]
    B=bed(END,[(sd.sea(HAUL-SEA+.3,.13)*np.clip(np.arange(int((HAUL-SEA+.3)*fx.SR))/fx.SR/.3,0,1),SEA-.1),(sd.sea(SUN-HAUL,.055),HAUL),(sd.sea(END-SUN-1.2,.080)*np.clip(np.arange(int((END-SUN-1.2)*fx.SR))/fx.SR/.8,0,1),SUN+1.2),(fx.wind(SEA-.2,.018),.1)]);return build(L,V,I,B,END)
def foot_(k):return sd.step(.55)
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='sound':
        y,r=sounds();sd.save('out/ep4.wav',y);print('end',END,'sun',SUN);[print(f'{a:6.2f} {b:6.2f} {q:5.1f} dB  {l[0]}') for a,b,q,l in zip(V,E,r,L)]
    else:main(Rock)

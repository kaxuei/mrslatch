import sys;sys.path.insert(0,'.');from lib import *
import os
s=reset(spp=int(os.environ.get('SPP',72)));world((.80,.90,1),.55);sun((50,0,-34),4.2,1.2);area((3.5,-5,5),(0,1,1),4,220,(1,.95,.9))
SCH='/root/.local/share/fonts/texgyreschola-bold.otf'
box(mat('wl',(1,.60,.02),.75,bump=.08,scale=40),(0,4.6,3),(24,.2,16),0)
ct=mat('ct',(.03,.50,.52),.25,coat=.5);box(ct,(0,-1.9,-.12),(16,5.6,.24),.06)
# the cat behind the counter
fur=mat('fur',(.010,.010,.014),.42);hx,hy,hz=-.52,2.15,.86
E=[(hx,hy,hz,1.0),(hx-.30,hy-.05,hz-.05,.86),(hx+.30,hy-.05,hz-.05,.86),(hx,hy-.45,hz-.40,.52)]
h=blob(E,fur,.06);hair(h,16000,.13,(0,0,-.03),.03,5)
pink=mat('pk',(.85,.30,.36),.6,sss=.3)
for q in(-1,1):
    ear=blob([(hx+q*(.62+.10*t),hy+.05,hz+.62+.62*t,.40*(1-t)+.05) for t in[i/7 for i in range(8)]],fur,.045);hair(ear,3500,.10,(0,0,.02),.02,5)
    e=add('cone',pink,radius1=.21,depth=.52,vertices=32,location=(hx+q*.72,hy-.42,hz+1.02),rotation=(.10,q*.12,0));e.scale=(1,.40,1)
    # the eyes: huge, on the egg
    ex,ez=hx+q*.47,hz+.22;ok,hit,nn,ii=h.ray_cast(V((ex,-9,ez)),V((0,1,0)));ey=hit.y+.10;eye=add('uv_sphere',mat('eye',(.42,.85,.06),.12,coat=1,sss=.2),radius=.36,location=(ex,ey,ez),segments=64,ring_count=32);smooth(eye)
    d=(V((.62,-.55,.55))-V((ex,ey,ez))).normalized();c=V((ex,ey,ez))+d*.165
    p=add('uv_sphere',mat('pu',(.002,.002,.003),.05,coat=1),radius=.262,location=c,segments=48,ring_count=24);smooth(p)
    g=add('uv_sphere',mat('gl',(1,1,1),.3),radius=.06,location=c+V((-.09,-.235,.13)));smooth(g)
    for k in(-1,0,1):wire(mat('wh',(.92,.92,.92),.4),[(hx+q*.50,hy-1.25,hz-.30+k*.05),(hx+q*1.0,hy-1.35,hz-.24+k*.13),(hx+q*1.55,hy-1.2,hz-.30+k*.22)],.009)
ok,hit,nn,ii=h.ray_cast(V((hx,-9,hz-.16)),V((0,1,0)));no=add('uv_sphere',mat('nose',(.90,.30,.36),.35,sss=.2),radius=.10,location=(hx,hit.y-.03,hz-.16));no.scale=(1.25,.7,.8);smooth(no)
# one white paw, already on the counter
sock=mat('sock',(1,.98,.95),.7,sss=.1)
arm=blob([(-.02+.18*t,1.25-1.05*t,.30+.26*math.sin(t*2.6),.27-.02*t) for t in[i/9 for i in range(10)]],fur,.045);hair(arm,5000,.09,(0,-.02,-.02),.02,5)
px,py=.16,-.18
pw=blob([(px,py+.10,.30,.31),(px,py-.10,.25,.29)]+[(px+k*.165,py-.38+.05*abs(k),.16,.142) for k in(-1.5,-.5,.5,1.5)],sock,.024);hair(pw,5000,.022,(0,-.01,-.01),.012,4)
for k in(-1.5,-.5,.5,1.5):
    q=add('cone',mat('cw',(.98,.90,.86),.2,coat=1),radius1=.022,depth=.11,location=(px+k*.165,py-.56+.05*abs(k),.10),rotation=(1.95,0,0))
# the egg, with a face somebody drew on with a marker
em=mat('egg',(.86,.50,.28),.40,bump=.06,scale=70,sss=.15);K=1.28;EX,EY,EZ=.92,-.62,.57
pr=[]
for i in range(49):
    t=math.pi*i/48;zz=-math.cos(t);pr.append((max(1e-4,.29*math.sin(t)*(1-.13*zz))*K,.39*zz*K))
eg=lathe(em,pr,(0,0,0),96,1)
def on(a,zz):
    r=.29*math.sqrt(1-zz*zz)*(1-.13*zz)*K;return V((r*math.sin(a),-r*math.cos(a),.39*zz*K))
ink=mat('ink',(.015,.012,.02),.35);F=[eg]
for q in(-1,1):
    c=on(q*.34,.20);o=add('uv_sphere',ink,radius=.040,location=c);o.scale=(1,.4,1.3);o.rotation_euler=(0,0,q*.34);F.append(smooth(o))
    F.append(wire(ink,[tuple(on(q*(.20+.09*j),.50-.050*j)*1.004) for j in range(4)],.0115))
F.append(wire(ink,[tuple(on(-.17+.085*j,-.09+(.035 if j%2 else -.015))*1.004) for j in range(5)],.0115))
grp(F,(EX,EY,EZ),(0,.10,-.10))
cap=mat('cap',(.85,.04,.05),.25,.3,coat=1);lathe(cap,[(0,.01),(.27,.01),(.30,.03),(.31,.13),(.285,.135),(.27,.05),(0,.04)],(EX,EY,0))
# what you may use
box(mat('sp',(.98,.30,.52),.85,bump=.9,scale=14,sss=.25),(-1.02,-2.35,.19),(.86,.58,.36),.06,(0,0,.30));box(mat('sg',(.06,.50,.16),.95,bump=.7,scale=70),(-1.02,-2.35,.405),(.86,.58,.07),.025,(0,0,.30))
B=balloon(mat('bl',(.90,.02,.06),.10,coat=1,sss=.2),.70);B.location=(.02,-2.85,.34);B.rotation_euler=(0,-1.22,.25)
sv=mat('fk',(.86,.87,.90),.13,1)
grp(fork(sv),(.98,-2.72,.03),(0,0,.30));grp(fork(sv),(1.24,-2.55,.03),(0,0,.44))
# the tear-off calendar counts the days
pp=mat('pp',(.95,.93,.88),.8);rd=mat('rd',(.75,.03,.04),.6);X,Y,Z=1.22,4.42,3.35
box(pp,(X,Y,Z),(1.45,.10,1.75),.01);box(rd,(X,Y-.02,Z+.72),(1.45,.12,.36),.01);words('DAY',pp,(X,Y-.09,Z+.71),.30,font=SCH);words('4',ink,(X,Y-.06,Z-.13),1.35,font=SCH)
wire(ink,[(X-.72,Y-.055,Z-.80),(X,Y-.055,Z-.80),(X+.72,Y-.055,Z-.80)],.004)
cam((.12,-10.2,2.75),(.08,.2,1.22),50,5.6,(EX,EY,.6));
if os.environ.get('BORDER'):
    r=s.render;r.use_border=True;r.use_crop_to_border=True;r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=.10,.80,.28,.66
shot(sys.argv[-1])

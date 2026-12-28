import sys;sys.path.insert(0,'.');from lib import *
import os
s=reset(spp=int(os.environ.get('SPP',128)));world((.55,.75,.95),.5);sun((50,0,-32),3.2,1.5)
door=mat('dr',(.03,.22,.20),.45,bump=.15,scale=6,stretch=(8,1,1),coat=.3);box(door,(0,1.3,0),(12,.3,16),0)
br=mat('br',(.90,.58,.20),.25,1,bump=.05,scale=30);st=mat('st',(.80,.82,.86),.15,1)
W,H,D=1.55,1.55,.62
box(br,(0,.95,0),(2*W+.2,.12,2*H+.2),.05);box(br,(0,.42,H+.05),(2*W+.2,1.1,.16),.05);box(br,(0,.42,-H-.05),(2*W+.2,1.1,.16),.05)
for sx in(-1,1):box(br,(sx*(W+.05),.42,0),(.16,1.1,2*H+.2),.05)
# the front, open like a door, on the left
box(br,(-W-.62,-.72,0),(1.45,.13,2*H+.2),.05,(0,0,math.radians(62)))
cu=bpy.data.curves.new('sh','CURVE');cu.dimensions='3D';cu.bevel_depth=.17;cu.bevel_resolution=8;sp=cu.splines.new('NURBS');P=[(-1,.5,1.6),(-1,.5,2.3),(-1,.5,3.1),(0,.5,3.55),(1,.5,3.1),(1,.5,2.3),(1,.5,1.6)];sp.points.add(len(P)-1)
for p,c in zip(sp.points,P):p.co=(*c,1)
sp.use_endpoint_u=True;o=link(bpy.data.objects.new('sh',cu));cu.materials.append(st)
# the room: two floors
wp=mat('wp',(.93,.55,.42),.9);box(wp,(0,.86,0),(2*W,.05,2*H),0);fl=mat('fl',(.45,.24,.10),.45,bump=.1,scale=8,col2=(.33,.17,.07),stretch=(1,9,1),coat=.3)
box(fl,(0,.42,-H+.06),(2*W,.95,.08),0);box(fl,(.28,.42,.10),(2*W-.56,.95,.08),.01)
wd=mat('wd',(.55,.30,.13),.5,bump=.08,scale=12,stretch=(1,6,1));wh=mat('wh',(.95,.93,.88),.8,sss=.2);rd=mat('rd',(.80,.06,.08),.7);bl=mat('bl',(.08,.22,.60),.75);ye=mat('ye',(1,.75,.1),.5)
for sx in(-1.42,-1.14):box(wd,(sx,.30,-.62),(.05,.06,1.75),.01,(0,.0,0))
for i in range(8):box(wd,(-1.28,.30,-1.36+i*.2),(.26,.05,.04),.01)
# upstairs: bed
box(wd,(.72,.45,.24),(1.45,.72,.14),.03);box(wd,(1.42,.45,.45),(.07,.72,.55),.03);box(wh,(.70,.45,.36),(1.36,.66,.13),.06);box(bl,(.42,.43,.44),(.80,.70,.10),.05);box(wh,(1.18,.45,.47),(.30,.46,.12),.055)
# clocks: nine of them, all over the wall
fc=mat('fc',(.98,.97,.92),.4);bk=mat('bk',(.03,.03,.03),.5);random.seed(5);cc=[rd,ye,bl,st,br]
for i,(x,z,r) in enumerate(((-.62,1.12,.17),(-.18,1.24,.13),(.22,1.02,.15),(.62,1.22,.12),(1.0,1.03,.14),(1.34,1.25,.10),(-.30,.80,.12),(-.72,.66,.12),(.60,.86,.08))):
    a=add('cylinder',cc[i%5],radius=r,depth=.07,location=(x,.80,z),rotation=(1.5708,0,0),vertices=48);b=add('cylinder',fc,radius=r*.82,depth=.075,location=(x,.795,z),rotation=(1.5708,0,0),vertices=48)
    for L,w in((.62,.05),(.42,.07)):
        t=random.uniform(0,6.28);box(bk,(x+r*L*.4*math.sin(t),.752,z+r*L*.4*math.cos(t)),(r*w*1.6,.01,r*L),0,(0,t,0))
# downstairs: armchair, tv crate, trophy, one slipper, lamp
box(rd,(.55,.52,-1.17),(.72,.55,.26),.09);box(rd,(.55,.76,-.88),(.72,.16,.62),.07)
for sx in(-.36,.36):box(rd,(.55+sx,.50,-1.02),(.15,.56,.40),.07)
box(ye,(.55,.64,-.90),(.34,.12,.30),.05,(-.25,0,.3))
box(wd,(-.62,.62,-1.20),(.62,.36,.42),.02);gd=mat('gd',(1,.72,.2),.1,1);lathe(gd,[(0,0),(.09,0),(.09,.03),(.025,.07),(.03,.13),(.12,.20),(.14,.33),(.12,.33),(.10,.2),(0,.16)],(-.72,.58,-.99))
box(rd,(-.45,.62,-.97),(.20,.15,.035),.008);box(bl,(-.44,.62,-.935),(.18,.14,.035),.008,(0,0,.2))
lathe(wd,[(0,0),(.13,0),(.13,.03),(.02,.05),(.018,.72),(0,.72)],(1.28,.62,-1.45));lathe(mat('ls',(1,.86,.55),.8,sss=1),[(.20,.0),(.11,.24)],(1.28,.62,-.82))
box(rd,(-.05,.10,-1.42),(.13,.27,.05),.024,(0,0,.5));box(wh,(.30,.12,-1.455),(1.0,.5,.012),.005)
for loc,p in(((1.28,.55,-.72),14),((-.1,.2,-.2),7),((.2,.2,1.35),16)):
    l=bpy.data.lights.new('b','POINT');l.energy=p;l.color=(1,.72,.40);l.shadow_soft_size=.08;q=link(bpy.data.objects.new('b',l));q.location=loc
cam((.9,-10.2,1.6),(-.12,.4,.72),50);shot(sys.argv[-1])

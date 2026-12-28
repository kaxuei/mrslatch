import sys;sys.path.insert(0,'.');from lib import *
import os
s=reset(spp=int(os.environ.get('SPP',72)));world((.75,.88,1),.7);sun((46,0,-40),4.6,1);area((4,-5,5),(0,0,1),3,120)
# tiles
wt=mat('wt',(.93,.95,.96),.12,coat=1);gt=mat('gt',(.98,.42,.08),.8);box(gt,(0,4.55,3),(20,.1,14),0)
for i in range(-5,6):
    for j in range(-1,8):box(wt,(i*.98+(.49 if j%2 else 0),4.45,j*.60),(.93,.10,.55),.03)
# the sink: a bright basin with water
bs=mat('bs',(.96,.97,.98),.15,coat=1);box(bs,(0,3.6,.10),(12,1.5,.7),.12);box(bs,(0,-4.4,.1),(12,1.2,.7),.12)
wa=mat('wa',(.02,.42,.72),.03,coat=1);n=wa.node_tree;p=next(x for x in n.nodes if x.type=='BSDF_PRINCIPLED');p.inputs['Transmission Weight'].default_value=.45;p.inputs['IOR'].default_value=1.33
g=add('grid',wa,x_subdivisions=260,y_subdivisions=260,size=12,location=(0,-.3,0))
def wv(x,y):
    r=math.hypot(x-.05,(y+.6));return .035*math.sin(3.1*x+1.7*y)+.022*math.sin(5.3*y-2.2*x)+.055*math.exp(-abs(r-1.55)*2.2)*math.cos(9*r)*math.exp(-.18*r)
for v in g.data.vertices:x,y=v.co.x,v.co.y-.3;v.co.z=wv(x,y)
smooth(g)
# the teapot, now a boat
rd=mat('rd',(.86,.03,.05),.12,coat=1);wd=mat('wd',(.97,.95,.90),.2,coat=1);bk=mat('bk',(.02,.02,.03),.3,coat=1);T=[]
T.append(lathe(rd,[(0,.02),(.42,.02),(.50,.05),(.80,.30),(.90,.62),(.82,.94),(.56,1.17),(.44,1.22),(.42,1.19)],(0,0,0),128,2))
T.append(lathe(rd,[(.46,1.20),(.45,1.24),(.28,1.36),(.10,1.42),(.05,1.44),(.05,1.47),(.12,1.53),(.13,1.60),(.07,1.67),(1e-4,1.68)],(0,0,0),96,2))
sp=wire(rd,[(.70,0,.40),(1.02,0,.46),(1.18,0,.76),(1.30,0,1.10),(1.48,0,1.20)],.13);T.append(sp)
T.append(wire(bk,[(-.74,0,.98),(-1.10,0,1.14),(-1.42,0,.92),(-1.36,0,.52),(-1.05,0,.34),(-.80,0,.40)],.075))
PRF=[(.62,.17),(.80,.30),(.89,.46),(.905,.62),(.88,.80),(.80,.96),(.66,1.09)]
def rr(z):
    for (r0,z0),(r1,z1) in zip(PRF,PRF[1:]):
        if z<=z1:return r0+(r1-r0)*(z-z0)/(z1-z0)
for j,z in enumerate((.34,.62,.90)):
    for i in range(10):
        a=2*math.pi*(i+.5*(j%2))/10;r=rr(z);d=add('uv_sphere',wd,radius=.088,location=(r*math.cos(a),r*math.sin(a),z));sl=(.62-z)*1.4
        d.scale=(.25,1,1);d.rotation_euler=(0,sl,a);smooth(d);T.append(d)
# two sponges keep it up, forks are the paddles, a balloon for the wind
pk=mat('pk',(1,.78,.05),.85,bump=.9,scale=14,sss=.25);gn=mat('gn',(.05,.45,.15),.95,bump=.7,scale=70)
for y in(-.72,.72):T+=[box(pk,(0,y,.02),(1.9,.56,.34),.06),box(gn,(0,y,.21),(1.9,.56,.06),.025)]
sv=mat('fk',(.86,.87,.90),.13,1)
W=link(bpy.data.objects.new('wheel',None))
for k in range(8):
    A=k*math.pi/4+.2;G=grp(fork(sv),(.47*math.cos(A),0,.47*math.sin(A)),(0,0,0),.72);G.rotation_euler=(math.pi/2,-(A-math.pi/2),0);G.parent=W
hb=add('cylinder',bk,radius=.15,depth=.16,vertices=48);hb.rotation_euler=(math.pi/2,0,0);smooth(hb);hb.parent=W
W.location=(.05,-1.14,.42);T.append(W)
st=mat('st',(.95,.92,.85),.8);T.append(wire(st,[(0,0,1.62),(-.15,.05,2.1),(-.42,.05,2.60),(-.50,.05,3.05)],.012))
B=balloon(mat('bl',(1,.36,.02),.10,coat=1,sss=.2),1.18);B.location=(-.62,.05,3.80);B.rotation_euler=(0,-.16,0);T.append(B)
grp(T,(-.08,-.6,.02),(math.radians(4),math.radians(-6),math.radians(-16)))
# steam
sm=mat('sm',(1,1,1),1,sss=1)
for i in range(9):
    t=i/8;o=add('ico_sphere',sm,subdivisions=5,radius=.07+.16*t,location=(1.42+.55*t,-1.05-.18*t,1.30+.95*t+.06*math.sin(i*2)));smooth(o);d=o.modifiers.new('d','DISPLACE');q=bpy.data.textures.new('s%d'%i,'CLOUDS');q.noise_scale=.12;d.texture=q;d.strength=.08
# the far shore: a saucer with a biscuit
cam((.10,-10.4,3.5),(.06,-.2,1.75),47);shot(sys.argv[-1])

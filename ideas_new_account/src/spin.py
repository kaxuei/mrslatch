# the shadow of a turning cat on a pillowcase, sun straight behind it: parallel light keeps no depth, so both directions are true
import sys;sys.path.insert(0,'.');from lib import *
import os
s=reset(spp=int(os.environ.get('SPP',64)));world((.75,.80,1),.16)
wn=bpy.context.scene.world.node_tree;bg0=next(x for x in wn.nodes if x.type=='BACKGROUND');bg1=wn.nodes.new('ShaderNodeBackground');lp=wn.nodes.new('ShaderNodeLightPath');mxw=wn.nodes.new('ShaderNodeMixShader');ow=next(x for x in wn.nodes if x.type=='OUTPUT_WORLD')
tc=wn.nodes.new('ShaderNodeTexCoord');sp_=wn.nodes.new('ShaderNodeSeparateXYZ');rm=wn.nodes.new('ShaderNodeValToRGB');wn.links.new(tc.outputs['Generated'],sp_.inputs[0]);wn.links.new(sp_.outputs[2],rm.inputs[0])
rm.color_ramp.elements[0].position=.0;rm.color_ramp.elements[0].color=(1,.42,.03,1);rm.color_ramp.elements[1].position=.38;rm.color_ramp.elements[1].color=(1,.16,.10,1)
wn.links.new(rm.outputs[0],bg1.inputs[0]);bg1.inputs[1].default_value=1.0;wn.links.new(lp.outputs['Is Camera Ray'],mxw.inputs[0]);wn.links.new(bg0.outputs[0],mxw.inputs[1]);wn.links.new(bg1.outputs[0],mxw.inputs[2]);wn.links.new(mxw.outputs[0],ow.inputs[0])
box(mat('wl',(1,.60,.02),.75),(0,9,3),(40,.2,30),0)
ct=mat('ct',(.03,.50,.52),.25,coat=.5);box(ct,(0,-1.9,-.12),(16,9,.24),.06)
# the pillowcase: thin cloth that lets light through
m=bpy.data.materials.new('cl');m.use_nodes=True;n=m.node_tree;b=next(x for x in n.nodes if x.type=='BSDF_PRINCIPLED');out=next(x for x in n.nodes if x.type=='OUTPUT_MATERIAL')
df=n.nodes.new('ShaderNodeBsdfDiffuse');tr=n.nodes.new('ShaderNodeBsdfTranslucent');mx=n.nodes.new('ShaderNodeMixShader');mx.inputs[0].default_value=.62
for q in(df,tr):q.inputs[0].default_value=(1,.95,.86,1)
n.links.new(df.outputs[0],mx.inputs[1]);n.links.new(tr.outputs[0],mx.inputs[2]);n.links.new(mx.outputs[0],out.inputs[0])
g=add('grid',m,x_subdivisions=160,y_subdivisions=160,size=1,location=(0,0,0));W,H,ZT=3.55,4.55,4.95
for v in g.data.vertices:
    x,z=v.co.x*W,v.co.y;t=.5-z
    v.co=V((x*(1-.03*math.sin(t*3)),.035*math.sin(x*5.2)*(1-t*.6)+.02*math.sin(x*11+1)*(1-t),ZT-t*H-.10*(1-(2*x/W)**2)*(1-t)))
smooth(g)
rp=mat('rp',(.85,.80,.70),.8);wire(rp,[(-6,0,5.25),(-1.7,0,5.0),(0,0,4.93),(1.7,0,5.0),(6,0,5.25)],.022)
for x in(-1.5,1.5):
    for q,k in((mat('pg',(.90,.05,.10),.4,coat=.6),-1),):box(q,(x,-.06,4.95),(.12,.10,.50),.02);box(q,(x,.06,4.95),(.12,.10,.50),.02)
# the cat, sitting, one paw out, tail out: the parts that show the turn
fur=mat('fur',(.01,.01,.014),.5);E=[]
def seg(a,b,r0,r1,k=7):
    for i in range(k):
        t=i/(k-1);E.append(tuple(a[j]+(b[j]-a[j])*t for j in range(3))+(r0+(r1-r0)*t,))
seg((-.18,0,.38),(.10,0,1.15),.46,.33);E.append((-.30,0,.30,.42));seg((.12,0,1.15),(.24,0,1.55),.26,.24,4)
E+=[(.34,0,1.86,.37),(.56,0,1.77,.20),(.64,0,1.74,.13)]
for q in(-1,1):seg((.26,q*.20,2.08),(.20,q*.29,2.40),.14,.035,6);seg((.16,q*.16,.95),(.28,q*.17,.10),.15,.10,6) if q<0 else seg((.20,q*.18,1.10),(.98,q*.24,1.42),.15,.11,8)
E.append((1.05,.24,1.45,.125));seg((.30,-.17,.08),(.44,-.17,.06),.10,.09,3)
P=[(-.60,0,.14),(-.98,.05,.16),(-1.24,.08,.42),(-1.26,.08,.80),(-1.06,.06,1.04),(-.88,.04,.98)]
for a,b2 in zip(P,P[1:]):seg(a,b2,.105,.095,5)
E=[(x*1.13,y*1.13,z*1.13,r*1.13) for x,y,z,r in E];c=blob(E,fur,.05);c.location=(-.05,2.4,.42)
tt=lathe(mat('tt',(.7,.1,.1),.4),[(0,.0),(1.15,0),(1.15,.10),(.16,.14),(.16,.30),(.95,.32),(.95,.42),(0,.42)],(-.05,2.4,0))
c.rotation_euler=(0,0,math.radians(float(os.environ.get('A',25))))
sun((-90+2,0,0),0,.1)
l=bpy.data.lights.new('s2','SUN');l.energy=11;l.angle=math.radians(.5);l.color=(1,.90,.72);o=link(bpy.data.objects.new('s2',l));o.rotation_euler=(V((0,-1,-.0001))).to_track_quat('-Z','Y').to_euler()
bpy.data.objects.remove(bpy.data.objects[[x.name for x in bpy.data.objects if x.type=='MESH' and x.dimensions.x>39][0]])   # no wall between the sun and the cloth
area((-3,-6,6),(0,-1,1),4,40)
cam((0,-10.2,2.6),(0,0,2.62),47)
if os.environ.get('N'):
    N=int(os.environ['N']);a,b_=int(os.environ['F0']),int(os.environ['F1'])
    for i in range(a,b_):c.rotation_euler=(0,0,2*math.pi*i/N);shot(sys.argv[-1]+'%03d.png'%i)
else:shot(sys.argv[-1])

import bpy,bmesh,math,random,sys,time
from mathutils import Vector as V
C=bpy.context
def reset(w=432,h=768,spp=96,expo=0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=spp;s.cycles.use_denoising=True
    s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.03;s.cycles.max_bounces=8;s.cycles.transmission_bounces=8
    import os;k=float(os.environ.get('K',1));w=int(w*k);h=int(h*k);s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.view_settings.exposure=expo
    try:s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Punchy'
    except Exception as e:print(e)
    return s
def link(o):bpy.context.scene.collection.objects.link(o);return o
def mat(name,col,rough=.5,metal=0,trans=0,ior=1.45,bump=0,scale=40,coat=0,sss=0,col2=None,cs=6,stretch=None):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree;b=next(x for x in n.nodes if x.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    b.inputs['Transmission Weight'].default_value=trans;b.inputs['IOR'].default_value=ior;b.inputs['Coat Weight'].default_value=coat;b.inputs['Subsurface Weight'].default_value=sss
    if bump or col2:
        tc=n.nodes.new('ShaderNodeTexCoord');mp=n.nodes.new('ShaderNodeMapping');n.links.new(tc.outputs['Object'],mp.inputs[0])
        if stretch:mp.inputs['Scale'].default_value=stretch
    if col2:
        t=n.nodes.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=cs;t.inputs['Detail'].default_value=8;n.links.new(mp.outputs[0],t.inputs['Vector'])
        r=n.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.35;r.color_ramp.elements[1].position=.65;r.color_ramp.elements[0].color=(*col,1);r.color_ramp.elements[1].color=(*col2,1)
        n.links.new(t.outputs[0],r.inputs[0]);n.links.new(r.outputs[0],b.inputs['Base Color'])
    if bump:
        t=n.nodes.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=6;n.links.new(mp.outputs[0],t.inputs['Vector'])
        u=n.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=bump;u.inputs['Distance'].default_value=.02;n.links.new(t.outputs[0],u.inputs['Height']);n.links.new(u.outputs[0],b.inputs['Normal'])
    return m
def smooth(o,lv=0):
    for p in o.data.polygons:p.use_smooth=True
    if lv:q=o.modifiers.new('s','SUBSURF');q.levels=lv;q.render_levels=lv
    return o
def add(kind,m=None,**k):
    getattr(bpy.ops.mesh,'primitive_%s_add'%kind)(**k);o=bpy.context.object
    if m:o.data.materials.append(m)
    return o
def box(m,loc,size,bev=.01,rot=(0,0,0),seg=4):
    o=add('cube',m,size=1,location=loc,rotation=rot);o.scale=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bev:b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=seg;smooth(o)
    return o
def lathe(m,prof,loc=(0,0,0),n=96,sub=1):
    me=bpy.data.meshes.new('l');v=[];f=[]
    for r,z in prof:
        for i in range(n):a=2*math.pi*i/n;v.append((r*math.cos(a),r*math.sin(a),z))
    for j in range(len(prof)-1):
        for i in range(n):f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    me.from_pydata(v,[],f);me.update();o=link(bpy.data.objects.new('l',me));o.location=loc;me.materials.append(m);smooth(o,sub);return o
def sun(rot,power=4,angle=.6,col=(1,.93,.82)):
    l=bpy.data.lights.new('sun','SUN');l.energy=power;l.angle=math.radians(angle);l.color=col;o=link(bpy.data.objects.new('sun',l));o.rotation_euler=[math.radians(a) for a in rot];return o
def area(loc,to,size,power,col=(1,1,1)):
    l=bpy.data.lights.new('a','AREA');l.energy=power;l.size=size;l.color=col;o=link(bpy.data.objects.new('a',l));o.location=loc;o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler();return o
def world(col,s=1):
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;b=next(x for x in w.node_tree.nodes if x.type=='BACKGROUND');b.inputs[0].default_value=(*col,1);b.inputs[1].default_value=s
def cam(loc,to,lens=50,f=0,focus=None):
    c=bpy.data.cameras.new('c');c.lens=lens;c.sensor_fit='VERTICAL';c.sensor_height=36;o=link(bpy.data.objects.new('c',c));o.location=loc;o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler();bpy.context.scene.camera=o
    if f:c.dof.use_dof=True;c.dof.aperture_fstop=f;c.dof.focus_distance=(V(focus or to)-V(loc)).length
    return o
def shot(path):
    s=bpy.context.scene;s.render.filepath=path;t=time.time();bpy.ops.render.render(write_still=True);print(path,round(time.time()-t,1),'s',flush=True)

def flat(m,P,y,cut=()):
    """a flat shape standing parallel to the wall. P in x,z"""
    cu=bpy.data.curves.new('f','CURVE');cu.dimensions='2D';cu.fill_mode='BOTH';cu.extrude=.01
    for Q in (P,)+tuple(cut):
        sp=cu.splines.new('POLY');sp.points.add(len(Q)-1);sp.use_cyclic_u=True
        for p,(x,z) in zip(sp.points,Q):p.co=(x,z,0,1)
    o=link(bpy.data.objects.new('f',cu));o.rotation_euler=(math.pi/2,0,0);o.location=(0,y,0);cu.materials.append(m);return o
def blob(E,m,res=.045):
    mb=bpy.data.metaballs.new('p');mb.resolution=res;mb.render_resolution=res;po=link(bpy.data.objects.new('p',mb))
    for x,y,z,r in E:e=mb.elements.new();e.co=(x,y,z);e.radius=r*1.75
    bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(po.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(po)
    o=link(bpy.data.objects.new('b',me));me.materials.clear();me.materials.append(m);smooth(o);return o
def hair(o,n,L,align=(0,0,-.02),rough=.02,kids=6):
    o.modifiers.new('h','PARTICLE_SYSTEM');p=o.particle_systems[0].settings;p.type='HAIR';p.count=n;p.hair_length=L;p.child_type='INTERPOLATED';p.rendered_child_count=kids;p.root_radius=.6;p.tip_radius=.05;p.radius_scale=.006;p.roughness_1=rough;p.normal_factor=.02;p.object_align_factor=align
def wire(m,P,r,cyc=False,order='NURBS'):
    cu=bpy.data.curves.new('w','CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=6;sp=cu.splines.new(order);sp.points.add(len(P)-1)
    for p,c in zip(sp.points,P):p.co=(*c,1)
    if order=='NURBS':sp.use_endpoint_u=True;sp.order_u=min(4,len(P))
    sp.use_cyclic_u=cyc;cu.use_fill_caps=True;o=link(bpy.data.objects.new('w',cu));cu.materials.append(m);return o
def words(t,m,loc,size,rot=(math.pi/2,0,0),font=None,ext=.004):
    cu=bpy.data.curves.new('t','FONT');cu.body=t;cu.size=size;cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=ext
    if font:cu.font=bpy.data.fonts.load(font)
    o=link(bpy.data.objects.new('t',cu));o.location=loc;o.rotation_euler=rot;cu.materials.append(m);return o
def grp(objs,loc,rot=(0,0,0),k=1):
    P=link(bpy.data.objects.new('e',None))
    for o in objs:o.parent=P
    P.location=loc;P.rotation_euler=rot;P.scale=(k,k,k);return P
def fork(m):return [box(m,(0,-.35,0),(.075,.85,.03),.012),box(m,(0,.13,0),(.20,.16,.03),.012)]+[box(m,(-.078+.052*i,.33,0),(.026,.30,.025),.008) for i in range(4)]
def balloon(m,k=1.):return lathe(m,[(r*k,z*k) for r,z in ((1e-4,-.66),(.05,-.62),(.03,-.57),(.16,-.45),(.36,-.18),(.47,.12),(.44,.38),(.28,.58),(.10,.66),(1e-4,.67))],(0,0,0),96,2)

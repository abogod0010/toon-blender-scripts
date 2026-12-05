# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 the Toon Studio authors. Free software under the GNU GPL v3 or later, see LICENSE.
# Blender (headless) : builds a stylized 3D character from a spec JSON and renders a still.
# run: blender -b -P char3d.py -- spec=FILE angle=DEG out=PNG spp=24 w=640 h=640
import bpy, json, math, sys
args=dict(a.split('=',1) for a in sys.argv[sys.argv.index('--')+1:])
sp=json.load(open(args['spec'])); ang=float(args.get('angle',0))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'
if args.get('device')=='GPU':
    try:
        pr=bpy.context.preferences.addons['cycles'].preferences
        for ct in ('OPTIX','CUDA','HIP','METAL','ONEAPI'):
            try: pr.compute_device_type=ct; pr.get_devices(); 
            except Exception: continue
            if any(d.type!='CPU' for d in pr.devices):
                for d in pr.devices: d.use=d.type!='CPU'
                cy.device='GPU'; break
    except Exception: pass
cy.samples=int(args.get('spp',24)); cy.use_denoising=True; cy.max_bounces=3; cy.diffuse_bounces=1; cy.glossy_bounces=1
sc.render.resolution_x=int(args.get('w',640)); sc.render.resolution_y=int(args.get('h',640))
sc.view_settings.view_transform='AgX'
def rgb(h):
    h=h.lstrip('#'); 
    if len(h)==3: h=''.join(c*2 for c in h)
    f=lambda i:(int(h[i:i+2],16)/255)**2.2
    return (f(0),f(2),f(4),1)
def mat(h,r=0.6,sss=0):
    m=bpy.data.materials.new('m'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=rgb(h); b.inputs['Roughness'].default_value=r
    if sss: b.inputs['Subsurface Weight'].default_value=sss
    return m
ALL=[]
def shape(op,loc,scl,m,rot=(0,0,0),**k):
    op(location=loc,rotation=rot,**k); o=bpy.context.object; o.scale=scl; o.data.materials.append(m); bpy.ops.object.shade_smooth(); ALL.append(o); return o
sph=bpy.ops.mesh.primitive_uv_sphere_add; cyl=bpy.ops.mesh.primitive_cylinder_add; cone=bpy.ops.mesh.primitive_cone_add; tor=bpy.ops.mesh.primitive_torus_add
age=sp['age']; k={'child':0.72,'young':0.95,'adult':1.0,'elder':0.93}[age]; hk={'child':1.25,'young':1,'adult':1,'elder':1}[age]
bw={'slim':0.85,'normal':1.0,'round':1.3,'strong':1.15}[sp['build']]
skin=mat(sp['skin'],0.55,0.12); oc=sp['outfit']['color']; robe=mat(oc,0.8); acc=mat(sp['outfit']['accent'],0.4)
hair=mat(sp['hair']['color'],0.9); beard=mat(sp['beard']['color'],0.9); hat=mat(sp['hat']['color'],0.8)
white=mat('#fbfbf6',0.2); pup=mat(sp['eyes'],0.2); mouthm=mat('#4a0c18',0.5); pants=mat('#2b3045',0.8); shoe=mat('#3a2a22',0.7)
S=k*float(sp.get('height',1.0)); style=sp['outfit']['style']
# body (z up, feet at 0). unit ~ 1 = 100px of the 2D version
if style in('robe','dress'):
    shape(cone,(0,0,0.85*S),(1,1,1),robe,radius1=(1.0 if style=='robe' else 1.2)*bw*S,radius2=(0.55 if style=='robe' else 0.42)*bw*S,depth=1.7*S,vertices=48)
    shape(tor,(0,0,0.8*S),(1,1,1),acc,major_radius=0.82*bw*S,minor_radius=0.07*S)
else:
    for sx in(-1,1):
        shape(cyl,(sx*0.22*bw*S,0,0.45*S),(1,1,1),pants,radius=0.17*S,depth=0.9*S)
        shape(sph,(sx*0.22*bw*S,-0.08*S,0.08*S),(0.2*S,0.3*S,0.12*S),shoe)
    shape(cyl,(0,0,1.28*S),(1,0.75,1),robe,radius=0.62*bw*S,depth=0.9*S,vertices=48)
    shape(sph,(0,0,1.73*S),(0.62*bw*S,0.46*S,0.14*S),robe)
    if style=='suit': shape(bpy.ops.mesh.primitive_cube_add,(0,-0.36*S,1.35*S),(0.05*S,0.02*S,0.35*S),acc)
# arms (hang down, slightly out)
for sx in(-1,1):
    ax=(0.6*bw+0.17)*S
    shape(cyl,(sx*ax,0,1.2*S),(1,1,1),robe,rot=(0,-sx*0.12,0),radius=0.13*S,depth=0.9*S)
    shape(sph,(sx*(ax+0.1*S),0,0.72*S),(0.14*S,0.14*S,0.14*S),skin)
    shape(sph,(sx*ax,0,1.62*S),(0.17*S,0.17*S,0.17*S),robe)
# head
HEAD0=len(ALL)
FC=sp.get('face') or {}
fw=FC.get('w',1.0); fhh=FC.get('h',1.0); eyes_s=FC.get('eye',1.0); gap=FC.get('gap',1.0); nsz=FC.get('nose',1.0); nlen=FC.get('nlen',1.0)
bth=FC.get('brow',1.0); bang=FC.get('bang',0.0); blift=FC.get('blift',0.0); mw=FC.get('mouth',1.0); smile=FC.get('smile',0.0); esz=FC.get('ear',1.0); jaw=FC.get('jaw',0.0)
hs=0.62*hk*fw; hz=(2.08 if style in('robe','dress') else 2.1)*S+(0.12*S if hk>1 else 0)
shape(sph,(0,0,hz),(hs*S,0.55*hk*S,0.66*hk*fhh*S),skin,segments=48,ring_count=32)
if jaw: shape(sph,(0,-0.18*hk*S,hz-0.36*hk*fhh*S),(hs*S*(0.5+jaw*0.4),0.4*hk*S,0.3*hk*S*(0.6+jaw*0.5)),skin)
for sx in(-1,1): shape(sph,(sx*hs*S*0.97,0,hz),(0.1*S*esz,0.08*S*esz,0.14*S*esz),skin)
shape(sph,(0,-0.55*hk*S,hz-0.12*S),(0.11*S*nsz,0.12*S*nsz*nlen,0.13*S*nsz),skin)
if FC.get('cheeks'):
    for sx in(-1,1): shape(sph,(sx*0.3*hk*S*fw,-0.42*hk*S,hz-0.12*S),(0.14*S,0.1*S,0.12*S),skin)
if FC.get('freckles'):
    fm=mat('#9a5a3a',0.8)
    for sx in(-1,1):
        for dx,dz in((0.27,-0.05),(0.33,-0.03),(0.30,-0.1)): shape(sph,(sx*dx*hk*S*fw,-0.5*hk*S,hz+dz*S),(0.018*S,0.01*S,0.018*S),fm)
for sx in(-1,1):
    ex=sx*0.22*hk*S*gap
    shape(sph,(ex,-0.47*hk*S,hz+0.07*S),(0.12*S*eyes_s,0.08*S,0.14*S*eyes_s),white)
    shape(sph,(ex,-0.54*hk*S,hz+0.07*S),(0.065*S*eyes_s,0.03*S,0.08*S*eyes_s),pup)
    shape(bpy.ops.mesh.primitive_cube_add,(ex,-0.5*hk*S,hz+(0.27+blift)*S),(0.13*S*(1.0+0.1*bth),0.03*S,0.03*S*bth),hair if sp['hair']['style']!='none' else skin,rot=(0,sx*(0.15+bang),0))
mouth=shape(sph,(0,-0.55*hk*S,hz-(0.25-0.02*smile)*S),(0.13*S*mw,0.04*S,0.045*S*(1+smile*0.6)),mouthm)
# hair
hst=sp['hair']['style']
if hst in('short','long','curly') and sp['hat']['style']=='none':
    shape(sph,(0,0.06*S,hz+0.1*S),(hs*S*1.04,0.56*hk*S,0.62*hk*S),hair)
    shape(sph,(0,-0.02*S,hz+0.28*S),(hs*S*1.02,0.58*hk*S,0.5*hk*S),hair)
if hst=='long' and sp['hat']['style']=='none': shape(sph,(0,0.3*S,hz-0.5*S),(hs*S*1.05,0.3*S,0.8*S),hair)
if sp['hat']['style']=='none':
    if hst=='bun': shape(sph,(0,0.06*S,hz+0.1*S),(hs*S*1.04,0.56*hk*S,0.62*hk*S),hair); shape(sph,(0,0.1*S,hz+0.62*hk*S),(0.2*S,0.2*S,0.2*S),hair)
    elif hst=='ponytail': shape(sph,(0,0.06*S,hz+0.1*S),(hs*S*1.04,0.56*hk*S,0.62*hk*S),hair); shape(cyl,(0,0.62*hk*S,hz-0.1*S),(1,1,1),hair,rot=(0.4,0,0),radius=0.1*S,depth=0.8*S)
    elif hst=='afro':
        shape(sph,(0,0.1*S,hz+0.34*hk*S),(hs*S*1.35,0.62*hk*S,0.62*hk*S),hair)
        for i in range(9):
            a=math.radians(-20+i*(220/8)); shape(sph,(math.sin(a)*hs*S*1.02*(1 if i%2 else 0.92),0.08*S+abs(math.cos(a))*0.3*S*(i%2+1)*0.5+0.08*S,hz+0.12*S+(0.22*S if i%2 else 0.05*S)),(0.26*S,0.26*S,0.26*S),hair)
    elif hst=='mohawk':
        for i in range(5): shape(cone,(0,(0.25-i*0.12)*S,hz+0.62*hk*S-i*0.04*S),(1,1,1),hair,radius1=0.11*S,depth=0.32*S)
    elif hst=='sidepart': shape(sph,(0.08*S,0.04*S,hz+0.12*S),(hs*S*1.06,0.58*hk*S,0.66*hk*S),hair); shape(sph,(-0.28*S,-0.3*S,hz+0.5*hk*S),(0.32*S,0.3*S,0.14*S),hair)
    elif hst=='braid':
        shape(sph,(0,0.06*S,hz+0.1*S),(hs*S*1.04,0.56*hk*S,0.62*hk*S),hair)
        for i in range(4): shape(sph,(0,0.55*hk*S,hz-0.15*S-i*0.22*S),(0.13*S,0.13*S,0.13*S),hair)
    elif hst=='crew': shape(sph,(0,0.04*S,hz+0.2*S),(hs*S*1.02,0.55*hk*S,0.58*hk*S),hair)
AC=sp.get('acc') or []
if 'earrings' in AC:
    for sx in(-1,1): shape(sph,(sx*hs*S*1.02,0,hz-0.2*S),(0.04*S,0.04*S,0.06*S),mat('#d9a62b',0.2))
if 'headband' in AC: shape(tor,(0,0,hz+0.32*S),(1,1,1),acc,major_radius=hs*S*0.98,minor_radius=0.04*S)
if 'scarf' in AC:
    sct=shape(tor,(0,-0.02*S,1.74*S),(1,0.78,1),acc,major_radius=0.46*bw*S+0.06*S,minor_radius=0.09*S); shape(sph,(0.2*S,-0.4*S*bw,1.55*S),(0.1*S,0.08*S,0.26*S),acc)
if 'bowtie' in AC:
    for sx in(-1,1): shape(cone,(sx*0.09*S,-0.43*S*bw,1.66*S),(1,1,1),acc,rot=(0,sx*1.57,0),radius1=0.08*S,depth=0.13*S)
    shape(sph,(0,-0.43*S*bw,1.66*S),(0.04*S,0.04*S,0.04*S),acc)
if 'backpack' in AC: shape(sph,(0,0.42*S,1.3*S),(0.4*S*bw,0.2*S,0.45*S),acc)
if 'necklace' in AC:
    gold=mat('#d9a62b',0.2); rx=(0.5 if style in('robe','dress') else 0.6)*bw; ry=(0.5 if style in('robe','dress') else 0.45)*bw
    for i in range(15):
        t=-1+i/7.0; x=t*0.3*bw; z=1.66-0.2*(1-t*t); yy=-ry*math.sqrt(max(0.05,1-(x/rx)**2))-0.012*S
        shape(sph,(x,yy,z*S),(0.04*S,0.04*S,0.04*S),gold)
    shape(sph,(0,-ry*0.97-0.02*S,1.44*S),(0.07*S,0.05*S,0.09*S),acc)
# beard / mustache
if sp['beard']['style']=='full': shape(sph,(0,-0.13*S,hz-0.42*S),(0.52*S*hk,0.45*S,0.62*S),beard)
elif sp['beard']['style']=='short': shape(sph,(0,-0.1*S,hz-0.34*S),(0.5*S*hk,0.42*S,0.4*S),beard)
if sp['mustache'] or sp['beard']['style']!='none':
    for sx in(-1,1): shape(sph,(sx*0.11*S,-0.57*hk*S,hz-0.15*S),(0.17*S,0.06*S,0.06*S),beard,rot=(0,sx*0.3,0))
# hat
h=sp['hat']['style']
if h=='turban':
    shape(sph,(0,0,hz+0.3*S),(hs*S*1.12,0.6*hk*S,0.42*S),hat); shape(sph,(0,0,hz+0.46*S),(hs*S*0.95,0.52*S,0.32*S),hat)
    shape(sph,(0.25*S,-0.5*S,hz+0.42*S),(0.12*S,0.06*S,0.12*S),acc)
elif h=='cap':
    shape(sph,(0,0,hz+0.36*S),(hs*S*1.08,0.6*hk*S,0.42*S),hat); shape(sph,(0,-0.5*S,hz+0.3*S),(0.4*S,0.35*S,0.04*S),hat)
elif h=='hat':
    shape(cyl,(0,0,hz+0.36*S),(1,1,1),hat,radius=hs*S*1.3,depth=0.05*S); shape(cyl,(0,0,hz+0.58*S),(1,1,1),hat,radius=hs*S*0.72,depth=0.42*S); shape(cyl,(0,0,hz+0.5*S),(1,1,1),acc,radius=hs*S*0.735,depth=0.08*S)
elif h=='crown':
    shape(cyl,(0,0,hz+0.5*S),(1,1,1),hat,radius=hs*S*0.78,depth=0.18*S)
    for i in range(5):
        a=i*2*math.pi/5; shape(cone,(math.cos(a)*hs*S*0.7,math.sin(a)*hs*S*0.7*0.9,hz+0.68*S),(1,1,1),hat,radius1=0.09*S,depth=0.22*S)
elif h=='chef':
    shape(cyl,(0,0,hz+0.5*S),(1,1,1),hat,radius=hs*S*0.8,depth=0.22*S)
    for dx in(-0.38,0,0.38): shape(sph,(dx*S,0,hz+0.78*S),(0.34*S,0.34*S,0.3*S),hat)
elif h=='hijab':
    shape(sph,(0,0.1*S,hz+0.02*S),(hs*S*1.13,0.64*hk*S,0.74*hk*S),hat)
if sp['glasses']:
    gm=mat('#222222',0.3)
    for sx in(-1,1): shape(tor,(sx*0.22*hk*S,-0.55*hk*S,hz+0.07*S),(1,1,1),gm,rot=(math.pi/2,0,0),major_radius=0.15*S,minor_radius=0.014*S)
HEAD1=len(ALL)
# feet peeking out under long clothes
if style in('robe','dress'):
    for sx in(-1,1): shape(sph,(sx*0.3*S,-0.62*bw*S,0.07*S),(0.2*S,0.3*S,0.11*S),shoe)
# stage
shape(bpy.ops.mesh.primitive_plane_add,(0,0,0),(8,8,1),mat('#3a3550',0.9))
bg=bpy.data.worlds.new('w'); sc.world=bg; bg.use_nodes=True; bg.node_tree.nodes['Background'].inputs[0].default_value=(0.07,0.07,0.14,1); bg.node_tree.nodes['Background'].inputs[1].default_value=0.6
# ---- toon outlines (inverted hull, Cycles-safe via backfacing shader)
om=bpy.data.materials.new('outline'); om.use_nodes=True; nt=om.node_tree
for _n in list(nt.nodes): nt.nodes.remove(_n)
geo=nt.nodes.new('ShaderNodeNewGeometry'); em=nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value=(0.02,0.02,0.04,1)
tr=nt.nodes.new('ShaderNodeBsdfTransparent'); mx=nt.nodes.new('ShaderNodeMixShader'); out=nt.nodes.new('ShaderNodeOutputMaterial')
nt.links.new(geo.outputs['Backfacing'],mx.inputs[0]); nt.links.new(em.outputs[0],mx.inputs[2]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(mx.outputs[0],out.inputs[0])
HULLS={}
if args.get('outline','0')=='1':
    for o in list(ALL):
        if min(o.dimensions)<0.13: continue
        h=o.copy(); h.data=o.data.copy(); h.data.materials.clear(); h.data.materials.append(om); bpy.context.collection.objects.link(h)
        md=h.modifiers.new('ol','SOLIDIFY'); md.thickness=0.024; md.offset=1; md.use_flip_normals=True; md.use_rim=False
        h.visible_shadow=False; HULLS[o]=h
cy.transparent_max_bounces=6
def light(t,loc,e,sz,col=(1,1,1)):
    bpy.ops.object.light_add(type='AREA',location=loc); l=bpy.context.object; l.data.energy=e; l.data.size=sz; l.data.color=col
    d=(l.location*-1+__import__('mathutils').Vector((0,0,1.2))); l.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
light('key',(-2.5,-3.5,3.5),600,2.5,(1,0.93,0.85)); light('fill',(3,-3,1.5),150,3,(0.7,0.8,1)); light('rim',(1.5,3.5,3),500,2,(1,0.8,0.9))
cam_d=6.2; a=math.radians(ang)
bpy.ops.object.camera_add(location=(math.sin(a)*cam_d,-math.cos(a)*cam_d,1.6)); cam=bpy.context.object; cam.data.lens=45; sc.camera=cam
cam.rotation_euler=(__import__('mathutils').Vector((0,0,1.25*S+0.2))-cam.location).to_track_quat('-Z','Y').to_euler()
import mathutils
bpy.ops.object.empty_add(location=(0,0,hz-0.3*S)); HC=bpy.context.object
for o in ALL[HEAD0:HEAD1]:
    for q in ([o]+([HULLS[o]] if o in HULLS else [])):
        mw=q.matrix_world.copy(); q.parent=HC; q.matrix_parent_inverse=HC.matrix_world.inverted()
if args.get('anim')=='1':
    fps=int(args.get('fps',24)); dur=float(args.get('dur',9)); NF=int(dur*fps); sc.frame_start=1; sc.frame_end=NF; sc.render.fps=fps
    cues=json.load(open(args['cues']))['mouthCues'] if args.get('cues') else []
    VIS={'A':(26,1.5),'B':(24,5),'C':(26,13),'D':(30,24),'E':(17,14),'F':(11,9),'G':(24,6),'H':(24,12),'X':(26,1.5)}
    F=lambda t:1+int(round(t*fps))
    for c in cues:
        rx,ry=VIS[c['value']]
        for tt in (c['start'],max(c['start'],c['end']-0.04)):
            mouth.scale=(0.13*S*rx/26*0.9+0.02,0.04*S,0.02*S+0.1*S*ry/24); mouth.keyframe_insert('scale',frame=F(tt))
    for k in mouth.animation_data.action.fcurves if mouth.animation_data else []:
        for p in k.keyframe_points: p.interpolation='LINEAR'
    import math as m
    t=0
    while t<=dur:
        HC.rotation_euler=(m.radians(2.5*m.sin(t*2.1)),m.radians(3*m.sin(t*0.9)),m.radians(2*m.sin(t*1.3))); HC.keyframe_insert('rotation_euler',frame=F(t))
        HC.location.z=hz-0.3*S+0.012*m.sin(t*2.2); HC.keyframe_insert('location',index=2,frame=F(t)); t+=0.1
    # camera: orbit + push-in
    tgt=mathutils.Vector((0,0,1.25*S+0.2)); keys=[(0,-28,10.5,2.2),(dur*0.35,-8,8.6,2.1),(dur*0.6,10,6.4,2.1),(dur*0.85,24,8.0,2.1),(dur,28,9.5,2.2)]
    for tt,deg,d,z in keys:
        a_=m.radians(deg); cam.location=(m.sin(a_)*d,-m.cos(a_)*d,z); cam.rotation_euler=(tgt-cam.location).to_track_quat('-Z','Y').to_euler()
        cam.keyframe_insert('location',frame=F(tt)); cam.keyframe_insert('rotation_euler',frame=F(tt))
    for fc in cam.animation_data.action.fcurves:
        for p in fc.keyframe_points: p.interpolation='BEZIER'
    sc.render.image_settings.file_format='PNG'; sc.render.use_overwrite=False; sc.render.use_placeholder=True
    sc.frame_step=int(args.get('step',1)); sc.render.filepath=args['out']
    bpy.ops.render.render(animation=True); sys.exit(0)
sc.render.filepath=args['out']; bpy.ops.render.render(write_still=True)

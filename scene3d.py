# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 the Toon Studio authors. Free software under the GNU GPL v3 or later, see LICENSE.
# Blender (headless): builds a full 3D scene from a scene JSON (set, several characters, props, actions, camera shots)
# and renders frames.  run: blender -b -P scene3d.py -- scene=FILE out=/dir/f_ w=480 h=270 spp=8 step=2 fps=24 [engine=CYCLES|EEVEE] [device=GPU]
import bpy, json, math, sys, mathutils
args=dict(a.split('=',1) for a in sys.argv[sys.argv.index('--')+1:])
HERE=args.get('here','.')
SC=json.load(open(args['scene']))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
fps=int(args.get('fps',24)); dur=float(SC.get('dur',4)); NF=max(2,int(dur*fps)); sc.frame_start=1; sc.frame_end=NF; sc.render.fps=fps
F=lambda t:1+int(round(t*fps))
if args.get('engine')=='EEVEE': sc.render.engine='BLENDER_EEVEE_NEXT'
else:
    sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'
    if args.get('device')=='GPU':
        try:
            pr=bpy.context.preferences.addons['cycles'].preferences
            for ct in ('OPTIX','CUDA','HIP','METAL','ONEAPI'):
                try: pr.compute_device_type=ct; pr.get_devices()
                except Exception: continue
                if any(d.type!='CPU' for d in pr.devices):
                    for d in pr.devices: d.use=d.type!='CPU'
                    cy.device='GPU'; break
        except Exception: pass
    cy.samples=int(args.get('spp',8)); cy.use_denoising=True; cy.max_bounces=3; cy.diffuse_bounces=1; cy.glossy_bounces=1
sc.render.resolution_x=int(args.get('w',480)); sc.render.resolution_y=int(args.get('h',270)); sc.view_settings.view_transform='AgX'
# ---- shared helpers (same palette code as char3d.py)
LOOK=SC.get('look') or {}
def rgb(h):
    h=h.lstrip('#')
    if len(h)==3: h=''.join(c*2 for c in h)
    v=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    if LOOK.get('sat'):
        import colorsys; a,b,c_=colorsys.rgb_to_hsv(*v); v=list(colorsys.hsv_to_rgb(a,min(1,b*LOOK['sat']),c_))
    f=lambda x:x**2.2
    return (f(v[0]),f(v[1]),f(v[2]),1)
def mat(h,r=0.6,sss=0,emit=0):
    m=bpy.data.materials.new('m'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=rgb(h); b.inputs['Roughness'].default_value=r
    if sss: b.inputs['Subsurface Weight'].default_value=sss
    if emit: b.inputs['Emission Color'].default_value=rgb(h); b.inputs['Emission Strength'].default_value=emit
    if args.get('flat'): b.inputs['Base Color'].default_value=(0,0,0,1); b.inputs['Emission Color'].default_value=rgb(h); b.inputs['Emission Strength'].default_value=1.0; b.inputs['Roughness'].default_value=1.0
    return m
sph=bpy.ops.mesh.primitive_uv_sphere_add; cyl=bpy.ops.mesh.primitive_cylinder_add; cone=bpy.ops.mesh.primitive_cone_add; tor=bpy.ops.mesh.primitive_torus_add; cube=bpy.ops.mesh.primitive_cube_add
def mk(op,loc,scl,m,rot=(0,0,0),parent=None,store=None,**k):
    op(location=loc,rotation=rot,**k); o=bpy.context.object; o.scale=scl; o.data.materials.append(m); bpy.ops.object.shade_smooth()
    if parent: o.parent=parent
    if store is not None: store.append(o)
    return o
def empty(loc=(0,0,0),parent=None):
    bpy.ops.object.empty_add(location=loc); e=bpy.context.object
    if parent: e.parent=parent
    return e
def key(o,path,t,idx=-1):
    o.keyframe_insert(path,index=idx,frame=F(t))
def lin(o):
    if o.animation_data and o.animation_data.action:
        for fc in o.animation_data.action.fcurves:
            for p in fc.keyframe_points: p.interpolation='LINEAR'
# ---- the set (backdrop built from primitives, one builder per setting)
SET=SC.get('setting','night_city')
THEME={'studio':dict(sky=(0.66,0.64,0.78),ground='#cfcbe0',amb=1.0),'night_city':dict(sky=(0.05,0.05,0.13),ground='#2c2a40',amb=0.5),'desert':dict(sky=(0.75,0.62,0.45),ground='#d9a65a',amb=1.1),
       'sea':dict(sky=(0.42,0.65,0.85),ground='#2f78b0',amb=1.0),'room':dict(sky=(0.35,0.32,0.4),ground='#b08a60',amb=0.9),'forest':dict(sky=(0.45,0.7,0.85),ground='#3f8a4a',amb=1.0),'farm':dict(sky=(0.55,0.72,0.9),ground='#6fa04a',amb=0.35)}[SET if SET in('studio','night_city','desert','sea','room','forest','farm') else 'night_city']
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bgn=w.node_tree.nodes['Background']; bgn.inputs[0].default_value=THEME['sky']+(1,); bgn.inputs[1].default_value=THEME['amb']
_gp=mk(bpy.ops.mesh.primitive_plane_add,(0,0,0),(40,40,1),mat(THEME['ground'],0.9))
if args.get('alpha'):
    try: _gp.is_shadow_catcher=True
    except Exception as e: print('no shadow catcher',e)
import random; rnd=random.Random(7)
if SET=='night_city':
    for i in range(16):
        x=-18+i*2.4; h=rnd.uniform(3,9); mk(cube,(x,9+rnd.uniform(0,3),h/2),(1.0,1.0,h/2),mat(rnd.choice(['#23244a','#2c2f5c','#1c1d3c']),0.8))
        for j in range(int(h)):
            if rnd.random()<0.5: mk(cube,(x+rnd.uniform(-.5,.5),8.0,0.8+j*1.0),(0.14,0.02,0.18),mat('#ffd36a',0.3,emit=3))
    mk(sph,(6,14,9),(1.2,1.2,1.2),mat('#f6ecc9',0.4,emit=2))
elif SET=='desert':
    for i in range(7): mk(sph,(-14+i*5,10+rnd.uniform(0,4),0),(4.5,3,rnd.uniform(1.2,2.4)),mat('#e0b36a',0.95))
    mk(sph,(5,16,6),(1.6,1.6,1.6),mat('#fff1b0',0.4,emit=3))
elif SET=='sea':
    mk(sph,(-6,15,0.5),(1.8,1.8,1.8),mat('#fff1b0',0.4,emit=3)); mk(bpy.ops.mesh.primitive_plane_add,(0,-8,0.02),(40,5,1),mat('#e8d4a0',0.95))
    for i in range(5): mk(cube,(-10+i*5,9,0.15),(2.0,0.05,0.04),mat('#ffffff',0.3,emit=0.6))
elif SET=='room':
    mk(cube,(0,5,2.5),(8,0.1,2.5),mat('#cfc3b4',0.9)); mk(cube,(-6,0,2.5),(0.1,6,2.5),mat('#c4b8a8',0.9)); mk(cube,(2.5,4.85,2.2),(1.2,0.04,0.9),mat('#9ad0f0',0.2,emit=1.5))
    mk(cube,(-4,3.5,0.5),(1.4,0.7,0.5),mat('#7a4cc2',0.8))
elif SET=='forest':
    for i in range(14):
        x=-16+i*2.5+rnd.uniform(-.6,.6); y=6+rnd.uniform(0,6); hh=rnd.uniform(2,3.4)
        mk(cyl,(x,y,hh/2),(1,1,1),mat('#6a4528',0.9),radius=0.25,depth=hh); mk(sph,(x,y,hh+0.6),(1.2,1.2,1.4),mat(rnd.choice(['#2e7a3a','#3a9048','#286a34']),0.9))
elif SET=='farm':
    mk(cube,(-4.2,7.5,1.4),(3.0,2.0,1.4),mat('#cfc0a6',0.95))
    mk(cone,(-4.2,7.5,3.4),(1,1,1),mat('#8a6a3a',0.95),radius1=4.4,depth=2.2,vertices=4,rot=(0,0,math.pi/4))
    mk(cube,(-4.2,5.4,0.9),(0.55,0.06,0.9),mat('#5a3a22',0.9))
    mk(cube,(-2.4,5.45,1.6),(0.5,0.04,0.4),mat('#3a3a48',0.5))
    for i in range(9):
        x=-9.5+i*2.4
        mk(cyl,(x,2.6,0.55),(1,1,1),mat('#6a4a2a',0.9),radius=0.07,depth=1.1)
    for z in (0.55,0.95):
        mk(cube,(0,2.6,z),(9.7,0.04,0.04),mat('#7a5a32',0.9))
    for i in range(4):
        mk(cyl,(-6+i*4.2,10.5,0.75),(1,1,1),mat('#c9a95e',0.95),radius=1.0,depth=1.5)
        mk(cone,(-6+i*4.2,10.5,1.75),(1,1,1),mat('#d9bb72',0.95),radius1=1.15,depth=0.9)
    for r in range(5):
        for i in range(22):
            mk(cyl,(-8+i*0.8+r*0.12,4.0+r*0.75,0.34),(1,1,1),mat(rnd.choice(['#c9b24a','#d8c25a','#bfa63e']),0.9),radius=0.03,depth=0.68)
    mk(cube,(6.5,5.0,0.55),(1.3,0.7,0.12),mat('#7a5a32',0.9))
    for sx in (-1,1):
        mk(cyl,(6.5+sx*0.9,5.0,0.3),(1,1,1),mat('#5a3a22',0.9),radius=0.28,depth=0.06,rot=(0,math.pi/2,0))
    for i in range(5):
        mk(cyl,(-12+i*6.5,13.5,0.6),(1,1,1),mat('#6a4528',0.9),radius=0.16,depth=1.2)
        mk(sph,(-12+i*6.5,13.5,2.1),(1.5,1.5,1.7),mat('#2e7a3a',0.9))

# ---- props from primitives (units: metres). kind -> builder(par, col)
def P_(par,op,loc,scl,col,r=0.7,**k): return mk(op,loc,scl,mat(col,r),parent=par,**k)
def sh(c,f):
    h=c.lstrip('#'); v=[int(h[i:i+2],16) for i in (0,2,4)]; return '#%02x%02x%02x'%tuple(max(0,min(255,int(x*f))) for x in v)
def b_tree(p,c): P_(p,cyl,(0,0,0.6),(1,1,1),'#7a4a2a',radius=0.18,depth=1.2); P_(p,sph,(0,0,1.7),(1.1,1.1,1.1),c); P_(p,sph,(0.5,0,1.4),(0.7,0.7,0.7),sh(c,.8))
def b_palm(p,c):
    P_(p,cyl,(0.1,0,1.2),(1,1,1),'#8a5a30',radius=0.14,depth=2.4,rot=(0,0.08,0))
    for a in range(6): P_(p,cone,(0.25+math.cos(a)*0.5,math.sin(a)*0.5,2.5),(1,1,1),c,radius1=0.18,depth=1.1,rot=(math.sin(a)*1.2,-math.cos(a)*1.2,0))
def b_house(p,c): P_(p,cube,(0,0,0.8),(1.3,1.0,0.8),c); P_(p,cone,(0,0,2.0),(1,1,1),'#a83a2a',radius1=1.7,depth=1.0,vertices=4,rot=(0,0,math.pi/4)); P_(p,cube,(0,-1.0,0.5),(0.25,0.03,0.5),'#5a3a22')
def b_car(p,c):
    P_(p,cube,(0,0,0.45),(1.2,0.55,0.25),c); P_(p,cube,(-0.1,0,0.82),(0.65,0.5,0.22),sh(c,1.1))
    for x in(-0.75,0.75):
        for y in(-0.55,0.55): P_(p,cyl,(x,y,0.25),(1,1,1),'#1a1a22',radius=0.25,depth=0.18,rot=(math.pi/2,0,0))
def b_ball(p,c): P_(p,sph,(0,0,0.4),(0.4,0.4,0.4),c,0.3)
def b_chair(p,c):
    P_(p,cube,(0,0,0.5),(0.35,0.35,0.05),c)
    for x in(-.3,.3):
        for y in(-.3,.3): P_(p,cyl,(x,y,0.25),(1,1,1),c,radius=0.04,depth=0.5)
    P_(p,cube,(0,0.32,0.9),(0.35,0.04,0.4),c)
def b_table(p,c):
    P_(p,cube,(0,0,0.75),(0.8,0.5,0.04),c)
    for x in(-.7,.7):
        for y in(-.4,.4): P_(p,cyl,(x,y,0.37),(1,1,1),c,radius=0.05,depth=0.75)
def b_cloud(p,c):
    for x,s in((-0.6,0.5),(0,0.75),(0.7,0.5)): P_(p,sph,(x,0,3.5),(s*1.3,s,s*0.8),c,0.9)
def b_star(p,c): P_(p,sph,(0,0,2.8),(0.45,0.15,0.45),c,0.3); P_(p,cone,(0,0,2.8),(1,1,1),c,radius1=0.5,depth=1.2,vertices=5)
def b_flower(p,c):
    P_(p,cyl,(0,0,0.3),(1,1,1),'#2e9a5a',radius=0.03,depth=0.6)
    for a in range(6): P_(p,sph,(math.cos(a*1.047)*0.15,0,0.65+math.sin(a*1.047)*0.15),(0.1,0.05,0.1),c)
    P_(p,sph,(0,-0.02,0.65),(0.08,0.06,0.08),'#f0c93a')
def b_book(p,c): P_(p,cube,(0,0,0.1),(0.3,0.22,0.05),c); P_(p,cube,(0,0,0.16),(0.28,0.2,0.04),'#f1eee6')
def b_lamp(p,c): P_(p,cyl,(0,0,0.9),(1,1,1),'#444',radius=0.04,depth=1.8); P_(p,cone,(0,0,1.9),(1,1,1),c,radius1=0.4,radius2=0.15,depth=0.4); P_(p,sph,(0,0,1.75),(0.12,0.12,0.12),'#fff3b0',0.2)
def b_balloon(p,c): P_(p,sph,(0,0,2.2),(0.4,0.4,0.5),c,0.2); P_(p,cyl,(0,0,1.0),(1,1,1),'#ddd',radius=0.01,depth=1.4)
def b_rocket(p,c):
    P_(p,cyl,(0,0,1.0),(1,1,1),'#f1eee6',radius=0.32,depth=2.0); P_(p,cone,(0,0,2.3),(1,1,1),c,radius1=0.32,depth=0.7)
    for a in(0,2.1,4.2): P_(p,cube,(math.cos(a)*0.4,math.sin(a)*0.4,0.3),(0.04,0.2,0.3),c,rot=(0,0,a))
    P_(p,sph,(0,-0.3,1.4),(0.14,0.06,0.14),'#7ad0ff',0.1)
def b_bird(p,c): P_(p,sph,(0,0,2.6),(0.25,0.15,0.2),c); P_(p,sph,(0,-0.18,2.7),(0.1,0.1,0.1),c); P_(p,cone,(0,-0.3,2.7),(1,1,1),'#f0a030',radius1=0.05,depth=0.14,rot=(math.pi/2,0,0))
def b_fish(p,c): P_(p,sph,(0,0,0.6),(0.4,0.14,0.2),c); P_(p,cone,(0.4,0,0.6),(1,1,1),c,radius1=0.18,depth=0.3,rot=(0,math.pi/2,0))
def b_sword(p,c): P_(p,cube,(0,0,0.8),(0.05,0.015,0.7),'#cfd3dc',0.2); P_(p,cube,(0,0,0.1),(0.2,0.04,0.03),c); P_(p,cyl,(0,0,-0.1),(1,1,1),'#5a3a22',radius=0.03,depth=0.3)
def b_cat(p,c):
    P_(p,sph,(0,0,0.35),(0.3,0.4,0.28),c); P_(p,sph,(0,-0.35,0.65),(0.2,0.18,0.18),c)
    for x in(-.12,.12): P_(p,cone,(x,-0.35,0.88),(1,1,1),c,radius1=0.07,depth=0.14)
    P_(p,cyl,(0,0.45,0.45),(1,1,1),c,radius=0.04,depth=0.5,rot=(0.9,0,0))
def b_mountain(p,c): P_(p,cone,(0,0,1.6),(1,1,1),c,radius1=2.2,depth=3.2); P_(p,cone,(0,0,2.6),(1,1,1),'#f1eee6',radius1=0.8,depth=1.2)
def b_fence(p,c):
    for x in range(-4,5): P_(p,cube,(x*0.3,0,0.4),(0.05,0.03,0.4),c)
    P_(p,cube,(0,0,0.55),(1.25,0.02,0.04),sh(c,.8)); P_(p,cube,(0,0,0.25),(1.25,0.02,0.04),sh(c,.8))
def b_sun(p,c): mk(sph,(0,0,5),(0.9,0.9,0.9),mat(c,0.3,emit=4),parent=p)
def b_tv(p,c): P_(p,cube,(0,0,0.8),(0.7,0.05,0.45),'#22222a'); P_(p,cube,(0,-0.06,0.8),(0.62,0.01,0.38),c,0.2); P_(p,cube,(0,0,0.3),(0.3,0.15,0.04),'#22222a')
def b_lantern(p,c): P_(p,cyl,(0,0,1.0),(1,1,1),c,radius=0.2,depth=0.5); P_(p,cyl,(0,0,1.3),(1,1,1),'#555',radius=0.22,depth=0.06); P_(p,cyl,(0,0,0.7),(1,1,1),'#555',radius=0.22,depth=0.06)
BUILD={k[2:]:v for k,v in dict(globals()).items() if k.startswith('b_') and callable(v)}
exec(open(HERE+'/kits3d.py',encoding='utf-8').read())
PROPPOS={}
for pr in SC.get('props',[]):
    e=empty((pr['x'],pr['y'],0)); _sp=pr.get('spec') or {}; _k=pr.get('scale',1)*_sp.get('scl',1); e.scale=(_k*_sp.get('sx',1),_k*_sp.get('sy',1),_k*_sp.get('sz',1))
    (_mkbuilder(pr['spec']) if pr.get('spec') else (BUILD.get(pr['kind']) or b_ball))(e,pr.get('color') or '#c08040'); PROPPOS[pr['kind']]=(pr['x'],pr['y'])
    # blade_visible: per-frame visibility for a weapon that has no scabbard (draw / sheathe). It is an
    # animation channel, not a setting: the keys are STEPPED, because a blade appears on a frame.
    # Hiding the blade does not touch the hand pose; the clip keeps the hand closed, so the draw reads.
    _bv = pr.get('blade_visible')
    if _bv:
        # Hide the prop's meshes, not only its parent empty. Blender does not propagate a parent's
        # hide_render to its children at render time, so keying the empty alone leaves the blade on
        # screen in every frame. Found 5 Dec 2026 by rendering the pair: the empty was hidden and the
        # blade was still there. The probe could not see it because it only reads objects that carry a
        # hide_render fcurve.
        _tg=[e]; _i=0
        while _i<len(_tg):
            _tg += [o for o in bpy.data.objects if o.parent is _tg[_i]]; _i+=1
        for _f, _vis in _bv:
            for _o in _tg:
                _o.hide_render = not bool(_vis); _o.hide_viewport = not bool(_vis)
                _o.keyframe_insert('hide_render', frame=int(_f)); _o.keyframe_insert('hide_viewport', frame=int(_f))
        for _o in _tg:
            if _o.animation_data and _o.animation_data.action:
                for _fc in _o.animation_data.action.fcurves:
                    if _fc.data_path in ('hide_render','hide_viewport'):
                        for _kp in _fc.keyframe_points: _kp.interpolation = 'CONSTANT'
        _bv0 = bool(_bv[0][1])
        for _o in _tg:
            _o.hide_render = not _bv0; _o.hide_viewport = not _bv0
# ---- characters: run the same builder code as char3d.py (one exec per character)
src=open(HERE+'/char3d.py',encoding='utf-8').read()
a0=src.index('def rgb(h):'); a1=src.index('# stage')
CODE=src[a0:a1].replace('# arms (hang down','ARM0=len(ALL)\n# arms (hang down').replace('# head\nHEAD0','ARM1=len(ALL)\n# head\nHEAD0')
def build_panda():
    ALL=[]
    def add(op,loc,scl,col,r=0.85,**k):
        o=mk(op,loc,scl,mat(col,r),**k); ALL.append(o); return o
    add(sph,(0,0,0.95),(0.52,0.42,0.62),'#f4f4f4')
    add(sph,(0,-0.10,0.88),(0.40,0.34,0.46),'#fbfbfb')
    add(cyl,(0,0,1.10),(1,1,1),'#6b4fa0',radius=0.50,depth=0.42)
    for sx in (-1,1):
        add(cyl,(sx*0.20,0,0.34),(1,1,1),'#1e1e22',radius=0.14,depth=0.58)
        add(sph,(sx*0.20,-0.06,0.07),(0.18,0.25,0.10),'#1e1e22')
    for sx in (-1,1): add(sph,(sx*0.44,0,1.38),(0.155,0.145,0.145),'#1e1e22')
    ARM0=len(ALL); HANDS=[]
    for sx in (-1,1):
        add(cyl,(sx*0.46,0,1.20),(1,1,1),'#1e1e22',radius=0.125,depth=0.44,rot=(0,sx*0.06,0))
        add(cyl,(sx*0.49,0,0.90),(1,1,1),'#1e1e22',radius=0.105,depth=0.38)
        h=add(sph,(sx*0.51,0,0.68),(0.130,0.110,0.140),'#1e1e22')
        add(sph,(sx*0.43,-0.02,0.70),(0.052,0.048,0.066),'#1e1e22')
        HANDS.append(h)
    ARM1=len(ALL); HEAD0=len(ALL)
    add(sph,(0,0,1.72),(0.37,0.35,0.35),'#f4f4f4')
    for sx in (-1,1): add(sph,(sx*0.29,0.02,1.99),(0.13,0.10,0.13),'#1e1e22')
    for sx in (-1,1): add(sph,(sx*0.145,-0.27,1.79),(0.115,0.07,0.135),'#1e1e22')
    LIDS=[]; BROWS=[]
    for sx in (-1,1):
        add(sph,(sx*0.145,-0.325,1.80),(0.060,0.045,0.060),'#ffffff')
        add(sph,(sx*0.145,-0.360,1.80),(0.030,0.026,0.030),'#141414')
        LIDS.append(add(sph,(sx*0.145,-0.350,1.905),(0.070,0.050,0.045),'#1e1e22'))
        BROWS.append(add(cube,(sx*0.150,-0.330,1.905),(0.075,0.02,0.016),'#1e1e22'))
    add(sph,(0,-0.33,1.63),(0.17,0.13,0.115),'#fbfbfb')
    add(sph,(0,-0.42,1.67),(0.055,0.045,0.038),'#1e1e22')
    mouth=add(sph,(0,-0.40,1.56),(0.075,0.03,0.032),'#7a3232')
    add(cyl,(0,0,2.02),(1,1,1),'#d9b464',radius=0.44,depth=0.03)
    add(cyl,(0,0,2.11),(1,1,1),'#d9b464',radius=0.21,depth=0.17)
    HEAD1=len(ALL)
    tools={}
    def tpart(op,loc,scl,col,**k):
        o=mk(op,loc,scl,mat(col,0.8),**k); o.hide_render=True; return o
    tools['hoe']=[tpart(cyl,(0,0,0),(1,1,1),'#7a5a32',radius=0.035,depth=1.1), tpart(cube,(0,-0.10,-0.5),(0.16,0.03,0.12),'#8a8a92')]
    tools['can']=[tpart(cyl,(0,0,0),(1,1,1),'#5a7a8a',radius=0.16,depth=0.30), tpart(cone,(0.16,-0.02,0.10),(1,1,1),'#5a7a8a',radius1=0.05,depth=0.34,rot=(0,1.1,0))]
    tools['basket']=[tpart(cyl,(0,0,-0.16),(1,1,1),'#c9a95e',radius=0.16,depth=0.22)]+[tpart(sph,(math.cos(a*2.1)*0.09,math.sin(a*2.1)*0.09,-0.05),(0.07,0.07,0.07),'#d8c25a') for a in range(3)]
    return {'ALL':ALL,'S':1.0,'bw':0.52,'hz':2.05,'mouth':mouth,'ARM0':ARM0,'ARM1':ARM1,'HEAD0':HEAD0,'HEAD1':HEAD1,'hands':HANDS,'tools':tools,'lids':LIDS,'brows':BROWS}


# ---- rigged characters (glTF with an armature and named clips), e.g. the CC0 KayKit knight.  scene JSON: {"id":"k","rig":{"glb":"/path/Knight.glb","show":["1H_Sword"]},"x":0,"y":0,"face":0}
RIG_HIDE=('1H_Sword','1H_Sword_Offhand','2H_Sword','Badge_Shield','Icosphere','Rectangle_Shield','Round_Shield','Spike_Shield')
RIG_CLIP={'idle':'Idle_Rig','talk':'Idle_Rig','walk':'Walking_A_Rig','run':'Running_A_Rig','jump':'Jump_Full_Short_Rig','dance':'Cheer_Rig','wave':'Cheer_Rig','react':'Hit_A_Rig','teach':'Interact_Rig','sow':'Use_Item_Rig','hoe':'Use_Item_Rig','water':'Use_Item_Rig'}
def rig_natural_speed(arm,act,fps):
    """metres per second a clip travels: mean speed of the planted foot, measured on the posed bones (so a walk can be matched to the distance it covers)"""
    ad=arm.animation_data_create(); ad.action=act; f0,f1=int(act.frame_range[0]),int(act.frame_range[1]); feet=[b for b in arm.pose.bones if b.name.lower() in ('foot.l','foot.r','foot_l','foot_r','footl','footr')] or [b for b in arm.pose.bones if 'foot' in b.name.lower() and 'control' not in b.name.lower() and 'ik' not in b.name.lower()]
    if not feet or f1<=f0: ad.action=None; return None
    tr={b.name:[] for b in feet}
    for f in range(f0,f1+1):
        sc.frame_set(f)
        for b in feet: tr[b.name].append((arm.matrix_world@b.matrix).translation.copy())
    ad.action=None; vs=[]
    for n,pts in tr.items():
        zmin=min(p.z for p in pts); st=[abs(b.y-a.y)*fps for a,b in zip(pts,pts[1:]) if a.z<zmin+0.02 and b.z<zmin+0.02]   # planted-foot speed
        if st: vs.append(sum(st)/len(st))
    return (sum(vs)/len(vs)) if vs else None
def rig_preflight(arm,act):
    """facts about a clip, printed and written by probe: frames, loop seam (largest bone jump between first and last pose), lowest-foot height range over the cycle, root travel"""
    ad=arm.animation_data_create(); ad.action=act; f0,f1=int(act.frame_range[0]),int(act.frame_range[1]); feet=[b for b in arm.pose.bones if 'foot' in b.name.lower() and 'control' not in b.name.lower() and 'ik' not in b.name.lower()]
    P={}; low=[]
    for f in range(f0,f1+1):
        sc.frame_set(f); P[f]=[(arm.matrix_world@b.matrix).translation.copy() for b in arm.pose.bones]
        if feet: low.append(min((arm.matrix_world@b.matrix).translation.z for b in feet))
    seam=max(((x-y).length for x,y in zip(P[f0],P[f1]))) if f1>f0 else 0.0
    hips=[b for b in arm.pose.bones if b.name.lower() in ('hips','root','pelvis')]
    ad.action=None
    return {'frames':f1-f0+1,'seam_max_m':round(seam,4),'low_foot_z_min_m':round(min(low),4) if low else None,'low_foot_z_max_m':round(max(low),4) if low else None}
def build_rigged(ch):
    cfg=ch['rig']; before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=cfg['glb']); new=[o for o in bpy.data.objects if o not in before]
    arm=[o for o in new if o.type=='ARMATURE'][0]; show=set(cfg.get('show') or [])
    for o in new:
        if o.name in RIG_HIDE and o.name not in show: o.hide_render=True; o.hide_viewport=True
    root=empty((0,0,0)); arm.parent=root
    acts={a.name:a for a in bpy.data.actions}; cmap=dict(RIG_CLIP); cmap.update(cfg.get('clips') or {})   # rig.clips maps walk/run/idle/... to this file's own action names
    for o in new:
        if o.animation_data and o.animation_data.action and o.type!='ARMATURE': pass
    ad=arm.animation_data_create(); ad.action=None
    nat={}
    for k in ('walk','run'):
        a=acts.get(cmap.get(k)); nat[k]=rig_natural_speed(arm,a,fps) if a else None
    zs=[(o.matrix_world@mathutils.Vector(v)).z for o in new if o.type=='MESH' and not o.hide_render for v in o.bound_box]
    H=max(zs) if zs else 1.8
    root.location=(ch['x'],ch['y'],0); root.rotation_euler=(0,0,math.radians(ch.get('face',0)))
    mouth=empty((0,0,0),root); mouth.scale=(0.1,0.1,0.1)
    c=dict(root=root,arms=[empty((0,0,0),root),empty((0,0,0),root)],head=empty((0,0,0),root),mouth=mouth,S=1.0,hz=H,x=ch['x'],y=ch['y'],face=math.radians(ch.get('face',0)),mouth0=tuple(mouth.scale),tools={},lids=[],brows=[],rig=dict(arm=arm,acts=acts,nat=nat,tracks=0,map=cmap,pre={n:rig_preflight(arm,a) for n,a in acts.items()}))
    base=acts.get(cmap.get('idle'))
    if base: rig_strip(c,base,0.0,dur,1.0,'idle',base_track=True)
    return c
def rig_strip(c,act,t0,t1,rate,name,base_track=False):
    """play `act` over [t0,t1] seconds, looping, at `rate` x its natural speed (own NLA track, 4-frame blends)"""
    R=c['rig']; ad=R['arm'].animation_data; tr=ad.nla_tracks.new(); tr.name=name
    n=max(1.0,act.frame_range[1]-act.frame_range[0]); st=F(t0); en=max(st+2,F(t1)); sc_=1.0/max(0.05,rate)
    stp=tr.strips.new(name,st,act); stp.scale=sc_; stp.repeat=max(1.0,(en-st)/(n*sc_)); stp.frame_end=en
    if not base_track: stp.blend_in=min(4,(en-st)//3); stp.blend_out=min(4,(en-st)//3)
    stp.extrapolation='HOLD_FORWARD' if base_track else 'NOTHING'
    R['tracks']+=1; return stp
def rig_action(c,ac):
    ty=ac['type']; t0=float(ac['t0']); t1=min(dur,float(ac['t1'])); r=c['root']; R=c['rig']
    if ty in('walk','run'):
        tx,ty_=ac['to'] if ac.get('to') else (c['x'],c['y']); sx_,sy_=c['x'],c['y']; D=math.hypot(tx-sx_,ty_-sy_)
        ang=math.atan2(tx-sx_,-(ty_-sy_)) if D>0.01 else c['face']
        r.location=(sx_,sy_,0); r.rotation_euler=(0,0,c['face']); key(r,'location',t0); key(r,'rotation_euler',t0)
        r.rotation_euler=(0,0,ang); key(r,'rotation_euler',min(t0+0.3,t1)); r.location=(tx,ty_,0); key(r,'location',t1); lin(r)
        act=R['acts'].get(R['map'].get(ty)); v0=R['nat'].get(ty); v=D/max(0.01,t1-t0)
        rate=1.0 if not v0 or D<0.01 else min(2.5,max(0.4,v/v0))
        if v0 and D>=0.01 and abs(rate-v/v0)>1e-6: print('rig: speed',round(v,2),'m/s is outside what the %s clip can match (natural %.2f); feet will slide'%(ty,v0))
        if act: rig_strip(c,act,t0,t1,rate,'%s_%d'%(ty,R['tracks']))
        c['x'],c['y'],c['face']=tx,ty_,ang; return
    if ty=='turn':
        r.rotation_euler=(0,0,c['face']); key(r,'rotation_euler',t0); c['face']=math.radians(ac.get('deg',180)); r.rotation_euler=(0,0,c['face']); key(r,'rotation_euler',t1); return
    act=R['acts'].get(R['map'].get(ty) or R['map'].get('idle'))
    if act: rig_strip(c,act,t0,t1,float(ac.get('speed',1.0)),'%s_%d'%(ty,R['tracks']))
CH={}
for ch in SC.get('chars',[]):
    if ch.get('rig'): CH[ch['id']]=build_rigged(ch); continue
    if (ch.get('spec') or {}).get('animal')=='panda':
        ns=build_panda()
    else:
        ns={'bpy':bpy,'math':math,'sp':ch['spec']}; exec(CODE,ns)
    objs=ns['ALL']; S=ns['S']; bw=ns['bw']; hz=ns['hz']
    root=empty((0,0,0)); 
    arms=[]; ax=(0.6*bw+0.17)*S
    for si,sx in enumerate((-1,1)):
        pv=empty((sx*ax,0,1.62*S))
        for o in objs[ns['ARM0']+si*3:ns['ARM0']+si*3+3]:
            o.parent=pv; o.matrix_parent_inverse=pv.matrix_world.inverted()
        pv.parent=root; pv.matrix_parent_inverse=root.matrix_world.inverted(); arms.append(pv)
    hc=empty((0,0,hz-0.3*S))
    head=objs[ns['HEAD0']:ns['HEAD1']]; arm_set={o for o in objs[ns['ARM0']:ns['ARM1']]}
    for o in head: o.parent=hc; o.matrix_parent_inverse=hc.matrix_world.inverted()
    hc.parent=root; hc.matrix_parent_inverse=root.matrix_world.inverted()
    for o in objs:
        if o.parent is None: o.parent=root; o.matrix_parent_inverse=root.matrix_world.inverted()
    root.location=(ch['x'],ch['y'],0); root.rotation_euler=(0,0,math.radians(ch.get('face',0)))
    tools={}
    for tn,parts in (ns.get('tools') or {}).items():
        hnd=arms[1]
        for o in parts:
            o.parent=hnd; o.hide_render=True
        tools[tn]=dict(kids=parts)
    CH[ch['id']]=dict(root=root,arms=arms,head=hc,mouth=ns['mouth'],S=S,hz=hz,x=ch['x'],y=ch['y'],face=math.radians(ch.get('face',0)),mouth0=tuple(ns['mouth'].scale),tools=tools,lids=ns.get('lids') or [],brows=ns.get('brows') or [])
# ---- lights
def light(loc,e,sz,col=(1,1,1)):
    bpy.ops.object.light_add(type='AREA',location=loc); l=bpy.context.object; l.data.energy=e; l.data.size=sz; l.data.color=col
    l.rotation_euler=(mathutils.Vector((0,0,1.2))-l.location).to_track_quat('-Z','Y').to_euler()
night=SET=='night_city'
KM=LOOK.get('key',1.0); FM=LOOK.get('fill',1.0)
light((-3.5,-4.5,5.5),(420 if night else 1500)*KM,2.2,(1,0.88,0.72)); light((5,-4,2),90*FM,4,(0.7,0.8,1)); light((2,5,4),320*FM,3,(1,0.82,0.86)); light((-5,4,3.5),300*FM,2.0,(0.68,0.8,1))
if args.get('flat'): sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'
if 'exposure' in LOOK: sc.view_settings.exposure=LOOK['exposure']
if LOOK.get('falloff'):
    # key light with falloff: warm spot (inverse-square), soft cone edge; area key and fill reduced so the falloff shows
    for o in [o for o in bpy.data.objects if o.type=='LIGHT']: o.data.energy*=0.25
    bpy.ops.object.light_add(type='SPOT',location=(-4.2,-5.5,6.0)); k=bpy.context.object; k.data.energy=LOOK.get('spot_w',9000)*KM; k.data.spot_size=math.radians(LOOK.get('cone',48)); k.data.spot_blend=0.7; k.data.shadow_soft_size=0.5; k.data.color=(1.0,0.82,0.62)
    ctr=mathutils.Vector((-1.5,0.0,1.2)); k.rotation_euler=(ctr-k.location).to_track_quat('-Z','Y').to_euler()
if args.get('volume'):
    # volumetric light shafts (Cycles volume scatter in a box around the set). medium/high tier only: slow on CPU.
    bpy.ops.mesh.primitive_cube_add(location=(0,0,4),scale=(14,14,4)); vb=bpy.context.object; vm=bpy.data.materials.new('vol'); vm.use_nodes=True
    nt=vm.node_tree; [nt.nodes.remove(n) for n in list(nt.nodes)]; o_=nt.nodes.new('ShaderNodeOutputMaterial'); pv=nt.nodes.new('ShaderNodeVolumeScatter'); pv.inputs['Density'].default_value=float(args['volume']); pv.inputs['Anisotropy'].default_value=0.5
    nt.links.new(pv.outputs[0],o_.inputs['Volume']); vb.data.materials.append(vm); vb.display_type='WIRE'
    sc.cycles.volume_bounces=1 if hasattr(sc.cycles,'volume_bounces') else 0

# ---- actions / animation
for cid,c in CH.items():
    key(c['root'],'location',0); key(c['root'],'rotation_euler',0)
    for a in c['arms']: key(a,'rotation_euler',0)
    t=0.0
    while t<=dur: c['head'].rotation_euler=(math.radians(2.5*math.sin(t*2.1)),math.radians(3*math.sin(t*0.9)),math.radians(2*math.sin(t*1.3))); key(c['head'],'rotation_euler',t); t+=0.15
    for lid in c.get('lids') or []:
        z0=lid.location.z; key(lid,'location',0); b=1.1
        while b<dur:
            lid.location.z=z0; key(lid,'location',b)
            lid.location.z=z0-0.105; key(lid,'location',b+0.05)
            lid.location.z=z0; key(lid,'location',b+0.12)
            b+=2.2
for ac in SC.get('actions',[]):
    c=CH.get(ac['who'])
    if not c: continue
    t0=float(ac['t0']); t1=min(dur,float(ac['t1'])); ty=ac['type']; r=c['root']
    pos=lambda: tuple(r.location)
    if c.get('rig'): rig_action(c,ac); continue
    if ty=='walk':
        tx,ty_=ac['to']; sx_,sy_=c['x'],c['y']; ang=math.atan2(tx-sx_,-(ty_-sy_)) if (abs(tx-sx_)+abs(ty_-sy_))>0.01 else c['face']
        r.location=(sx_,sy_,0); r.rotation_euler=(0,0,c['face']); key(r,'location',t0); key(r,'rotation_euler',t0)
        r.rotation_euler=(0,0,ang); key(r,'rotation_euler',min(t0+0.3,t1))
        n=max(2,int((t1-t0)*4))
        for i in range(1,n+1):
            u=i/n; r.location=(sx_+(tx-sx_)*u,sy_+(ty_-sy_)*u,0.07*abs(math.sin(u*(t1-t0)*math.pi*2.2))); key(r,'location',t0+(t1-t0)*u)
            sw=0.6*math.sin(u*(t1-t0)*math.pi*4.4)
            for si,a in enumerate(c['arms']): a.rotation_euler=((sw if si else -sw),0,0); key(a,'rotation_euler',t0+(t1-t0)*u)
        r.rotation_euler=(0,0,ang); key(r,'rotation_euler',t1)
        for a in c['arms']: a.rotation_euler=(0,0,0); key(a,'rotation_euler',min(dur,t1+0.25))
        c['x'],c['y'],c['face']=tx,ty_,ang
    elif ty=='wave':
        a=c['arms'][1]; a.rotation_euler=(0,0,0); key(a,'rotation_euler',t0)
        n=max(2,int((t1-t0)*3)); 
        for i in range(n+1):
            a.rotation_euler=(0,-2.4,0.35*(1 if i%2 else -1)*0.7); key(a,'rotation_euler',t0+0.3+(t1-t0-0.3)*i/n)
        a.rotation_euler=(0,0,0); key(a,'rotation_euler',min(dur,t1+0.3))
    elif ty=='jump':
        r.location=(c['x'],c['y'],0); key(r,'location',t0); 
        for i in range(1,9): u=i/8; r.location=(c['x'],c['y'],1.1*4*u*(1-u)); key(r,'location',t0+(t1-t0)*u)
        for a in c['arms']: a.rotation_euler=(0,0,0); key(a,'rotation_euler',t0)
        for si,a in enumerate(c['arms']): a.rotation_euler=(0,(2.3 if si else -2.3),0); key(a,'rotation_euler',(t0+t1)/2)
        for a in c['arms']: a.rotation_euler=(0,0,0); key(a,'rotation_euler',t1)
    elif ty=='dance':
        n=max(4,int((t1-t0)*4))
        for i in range(n+1):
            u=i/n; s=math.sin(u*(t1-t0)*math.pi*2.2)
            r.rotation_euler=(0,0,c['face']+0.35*s); r.location=(c['x'],c['y'],0.12*abs(s)); key(r,'rotation_euler',t0+(t1-t0)*u); key(r,'location',t0+(t1-t0)*u)
            for si,a in enumerate(c['arms']): a.rotation_euler=(0,(1.6 if si else -1.6)*(0.4+0.6*abs(s)),0); key(a,'rotation_euler',t0+(t1-t0)*u)
        r.rotation_euler=(0,0,c['face']); r.location=(c['x'],c['y'],0); key(r,'rotation_euler',min(dur,t1+0.2)); key(r,'location',min(dur,t1+0.2))
        for a in c['arms']: a.rotation_euler=(0,0,0); key(a,'rotation_euler',min(dur,t1+0.2))
    elif ty=='sow':
        for tn,td in (c.get('tools') or {}).items():
            vis=(tn=='basket')
            for o in td['kids']:
                o.hide_render=not vis; key(o,'hide_render',t0)
                if vis: key(o,'hide_render',min(dur,t1+0.3))
        r.rotation_euler=(0,0,c['face']); key(r,'rotation_euler',t0)
        a=c['arms'][1]; n=max(4,int((t1-t0)*3))
        for i in range(n+1):
            u=i/n; sw=math.sin(u*math.pi*2.0)
            a.rotation_euler=(0.5*sw,-1.2-0.7*sw,0); key(a,'rotation_euler',t0+(t1-t0)*u)
            r.location=(c['x'],c['y'],-0.04*abs(sw)); key(r,'location',t0+(t1-t0)*u)
        a.rotation_euler=(0,0,0); key(a,'rotation_euler',min(dur,t1+0.2)); r.location=(c['x'],c['y'],0); key(r,'location',min(dur,t1+0.2))
    elif ty=='hoe':
        for tn,td in (c.get('tools') or {}).items():
            vis=(tn=='hoe')
            for o in td['kids']:
                o.hide_render=not vis; key(o,'hide_render',t0)
                if vis: key(o,'hide_render',min(dur,t1+0.3))
        a=c['arms'][1]; b=c['arms'][0]
        for i in range(9):
            u=i/8; lift=math.sin(u*math.pi)
            a.rotation_euler=(-0.4*lift,-2.2*lift,0); b.rotation_euler=(-0.3*lift,-1.6*lift,0)
            key(a,'rotation_euler',t0+(t1-t0)*u); key(b,'rotation_euler',t0+(t1-t0)*u)
            r.rotation_euler=(0,0,c['face']+0.12*math.sin(u*math.pi*2)); key(r,'rotation_euler',t0+(t1-t0)*u)
        for x in (a,b): x.rotation_euler=(0,0,0); key(x,'rotation_euler',min(dur,t1+0.25))
        r.rotation_euler=(0,0,c['face']); key(r,'rotation_euler',min(dur,t1+0.25))
        r.scale=(1,1,1); key(r,'scale',t0)
        r.scale=(0.94,0.94,1.10); key(r,'scale',t0+(t1-t0)*0.45)
        r.scale=(1.08,1.08,0.90); key(r,'scale',t0+(t1-t0)*0.62)
        r.scale=(1,1,1); key(r,'scale',min(dur,t1+0.2))
    elif ty=='water':
        for tn,td in (c.get('tools') or {}).items():
            vis=(tn=='can')
            for o in td['kids']:
                o.hide_render=not vis; key(o,'hide_render',t0)
                if vis: key(o,'hide_render',min(dur,t1+0.3))
        a=c['arms'][1]; a.rotation_euler=(0,-1.15,0); key(a,'rotation_euler',t0)
        n=max(4,int((t1-t0)*2))
        for i in range(n+1):
            u=i/n; a.rotation_euler=(0,-1.15-0.35*math.sin(u*math.pi*1.5),0); key(a,'rotation_euler',t0+(t1-t0)*u)
        a.rotation_euler=(0,0,0); key(a,'rotation_euler',min(dur,t1+0.25))
    elif ty=='teach':
        a,b=c['arms'][1],c['arms'][0]; n=max(4,int((t1-t0)*2))
        for i in range(n+1):
            u=i/n; op=0.9+0.25*math.sin(u*math.pi*1.4)
            a.rotation_euler=(0,-op,0); b.rotation_euler=(0,op,0)
            key(a,'rotation_euler',t0+(t1-t0)*u); key(b,'rotation_euler',t0+(t1-t0)*u)
            c['head'].rotation_euler=(math.radians(6*math.sin(u*math.pi*2)),0,0); key(c['head'],'rotation_euler',t0+(t1-t0)*u)
        for x in (a,b): x.rotation_euler=(0,0,0); key(x,'rotation_euler',min(dur,t1+0.2))
    elif ty=='react':
        a,b=c['arms'][1],c['arms'][0]; n=max(3,int((t1-t0)*3))
        for i in range(n+1):
            u=i/n; h=abs(math.sin(u*math.pi*2))
            a.rotation_euler=(0,-2.0*h,0); b.rotation_euler=(0,2.0*h,0)
            r.location=(c['x'],c['y'],0.10*h); key(r,'location',t0+(t1-t0)*u)
            key(a,'rotation_euler',t0+(t1-t0)*u); key(b,'rotation_euler',t0+(t1-t0)*u)
        for x in (a,b): x.rotation_euler=(0,0,0); key(x,'rotation_euler',min(dur,t1+0.2))
        r.location=(c['x'],c['y'],0); key(r,'location',min(dur,t1+0.2))
    elif ty=='turn':
        r.rotation_euler=(0,0,c['face']); key(r,'rotation_euler',t0); c['face']=math.radians(ac.get('deg',180)); r.rotation_euler=(0,0,c['face']); key(r,'rotation_euler',t1)
    elif ty=='talk':
        m=c['mouth']; cues=ac.get('cues')
        if cues:
            VIS={'A':(26,1.5),'B':(24,5),'C':(26,13),'D':(30,24),'E':(17,14),'F':(11,9),'G':(24,6),'H':(24,12),'X':(26,1.5)}; S=c['S']
            for q in cues:
                rx,ry=VIS[q['value']]
                for tt in (q['start']+t0,max(q['start'],q['end']-0.04)+t0): m.scale=(0.13*S*rx/26*0.9+0.02,0.04*S,0.02*S+0.1*S*ry/24); key(m,'scale',tt)
        else:
            S=c['S']; t=t0
            while t<t1: m.scale=(0.13*S,0.04*S,0.02*S+0.1*S*(0.5+0.5*math.sin(t*22))*0.6); key(m,'scale',t); t+=0.08
        m.scale=c['mouth0']; key(m,'scale',min(dur,t1+0.1))
for o in list(bpy.data.objects):
    lin(o)
# ---- camera shots
bpy.ops.object.camera_add(location=(0,-8,2)); cam=bpy.context.object; cam.data.lens=42; sc.camera=cam
cam.data.dof.use_dof=True; cam.data.dof.focus_distance=6.0; cam.data.dof.aperture_fstop=1.8
def centre():
    xs=[c['x'] for c in CH.values()] or [0]; ys=[c['y'] for c in CH.values()] or [0]; return (sum(xs)/len(xs),sum(ys)/len(ys))
def aim(loc,tgt,roll=0.0):
    cam.location=loc
    q=(mathutils.Vector(tgt)-mathutils.Vector(loc)).to_track_quat('-Z','Y')
    if roll: q=q @ mathutils.Quaternion((0,0,1),roll)
    cam.rotation_euler=q.to_euler()
def pose(kind,tgt_id,u,move):
    c=CH.get(tgt_id) if tgt_id else None; cx,cy=(c['x'],c['y']) if c else centre(); S=c['S'] if c else 1.0
    spread=(max([abs(k['x']-cx) for k in CH.values()]+[0])*1.0); head=1.75*S
    lens=42.0; roll=0.0
    if kind=='close': d,z,tz,lens=4.2,1.9*S,1.85*S,50.0
    elif kind=='xclose': d,z,tz,lens=2.9,head,head,85.0
    elif kind=='medium': d,z,tz=6.1+spread*0.8,1.75,1.35
    elif kind=='low': d,z,tz=10.6+spread,0.7,1.45
    elif kind=='high': d,z,tz=8.2+spread,5.2,1.15
    elif kind=='top': d,z,tz=6.5,5.5,0.6
    elif kind=='dutch': d,z,tz=7.4+spread*0.9,1.8,1.3; roll=math.radians(14)
    elif kind=='ots': d,z,tz,lens=4.8,1.85*S,1.72*S,45.0
    elif kind=='pov': d,z,tz=0.0,head,head
    else: d,z,tz=11.5+spread*1.3,2.8,1.2
    ang=0.0
    if move=='orbit': ang=math.radians(-28+56*u)
    elif move=='pan': ang=math.radians(-12+24*u)
    elif move=='track': ang=math.radians(-16+32*u)
    if move in('push','dolly'): d*=1.0-0.28*u
    elif move=='pull': d*=0.78+0.28*u
    elif move=='crane': z=z+3.2*u
    elif move=='tilt': tz=tz+2.2*u; z=z+0.3*u
    elif move=='zoom': lens*=1.0+0.45*u
    elif move=='handheld': ang=ang+math.radians(2.0*math.sin(u*18)); z=z+0.06*math.sin(u*23); roll=roll+math.radians(1.2*math.sin(u*15))
    if kind=='pov': return (cx,cy-1.30,1.55*S),(cx,cy-9.0,1.40*S),26.0,roll
    if kind=='ots':
        o=[k for k in CH.values() if k is not c]
        if o:
            ox,oy=o[0]['x'],o[0]['y']; vx,vy=cx-ox,cy-oy; L=max(0.01,math.hypot(vx,vy)); ux,uy=vx/L,vy/L
            px,py=ox-5.0*ux+1.15*(-uy),oy-5.0*uy+1.15*(ux)
            return (px,py,1.9),(cx,cy,1.62*S),50.0,roll
        return (cx+0.9,cy-d,z),(cx,cy,tz),lens,roll
    return (cx+math.sin(ang)*d,cy-math.cos(ang)*d,z),(cx,cy,tz),lens,roll
shots=SC.get('shots') or [{'t0':0,'t1':dur,'kind':'wide','move':'push'}]
def char_at(cid,f):
    sc.frame_set(int(round(F(f)))); m=CH[cid]['root'].matrix_world.translation; return (m.x,m.y,m.z)
for sh_ in shots:
    t0=float(sh_['t0']); t1=min(dur,float(sh_['t1'])); mv=sh_.get('move','static'); tid=sh_.get('target')
    follow=mv in('track','follow','dolly') and tid in CH
    if follow:
        n=6
        for i in range(n+1):
            u=i/n; tt=t0+(t1-t0)*u; px,py,pz=char_at(tid,tt); S_=CH[tid]['S']
            if mv=='track': loc=(px+2.4,py-3.4,1.95)
            elif mv=='follow': loc=(px,py-3.6,1.75)
            else: loc=(px+0.35,py-(6.6-2.6*u),1.7)
            aim(loc,(px,py,pz+1.45*S_),0.0); key(cam,'location',tt); key(cam,'rotation_euler',tt); key(cam.data,'lens',tt)
    else:
        for u,tt in ((0.0,t0),(1.0,max(t0+1/fps,t1-1/fps))):
            l_,t_,lens,roll=pose(sh_.get('kind','wide'),tid,u,mv); aim(l_,t_,roll); key(cam,'location',tt); key(cam,'rotation_euler',tt); key(cam.data,'lens',tt)
for fc in (cam.animation_data.action.fcurves if cam.animation_data else []):
    for p in fc.keyframe_points: p.interpolation='LINEAR'
# first-person hands, parented to the camera, visible only during POV shots
hm=bpy.data.materials.new('hands'); hm.use_nodes=True
pb=hm.node_tree.nodes.get('Principled BSDF'); pb.inputs['Base Color'].default_value=(0.85,0.68,0.55,1)
HANDS=[]
for sgn in(-1,1):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.075,location=(sgn*0.26,-0.20,-0.52))
    h=bpy.context.object; h.scale=(1.0,1.6,2.4); h.parent=cam; h.data.materials.append(hm); HANDS.append(h)
pov=[(float(x['t0']),min(dur,float(x['t1']))) for x in shots if x.get('kind')=='pov']
for h in HANDS:
    h.hide_render=True; key(h,'hide_render',0)
    for a,b in pov:
        key(h,'hide_render',max(0,a-0.02)); h.hide_render=False; key(h,'hide_render',a); key(h,'hide_render',b)
        h.hide_render=True; key(h,'hide_render',min(dur,b+0.02))
TH=SC.get('thumb')
if TH:
    if cam.animation_data: cam.animation_data_clear()
    cam.data.dof.use_dof=False; cam.data.lens=TH.get('lens',60)
    if TH.get('ortho'): cam.data.type='ORTHO'; cam.data.ortho_scale=TH['ortho']
    if TH.get('auto'):
        dg=bpy.context.evaluated_depsgraph_get(); pts=[]
        for o in bpy.data.objects:
            if o.type=='MESH' and o.parent is not None and o.parent.type=='EMPTY' and o.parent.name!='' and o.dimensions.length<30:
                for v in o.bound_box: pts.append(o.matrix_world@mathutils.Vector(v))
        pts=[p for p in pts if abs(p.x)<20 and abs(p.y)<20]
        lo=mathutils.Vector((min(p.x for p in pts),min(p.y for p in pts),min(p.z for p in pts))); hi=mathutils.Vector((max(p.x for p in pts),max(p.y for p in pts),max(p.z for p in pts)))
        c0=(lo+hi)/2; rad=max((hi-lo).length/2,0.3); d=rad*3.0*(35.0/cam.data.lens if cam.data.lens<35 else 1)*(cam.data.lens/50.0)
        aim((c0.x+d*0.45,c0.y-d*0.9,c0.z+d*0.25),(c0.x,c0.y,c0.z))
    else: aim(tuple(TH['loc']),tuple(TH['tgt']))
    for h in HANDS: h.hide_render=True
try:
    if not (args.get('outline') or (LOOK.get('outline') and args.get('look_outline'))): raise RuntimeError('outline off for this tier')
    sc.render.use_freestyle=True; vl=sc.view_layers[0]; vl.use_freestyle=True
    fs=vl.freestyle_settings; ls=fs.linesets[0] if fs.linesets else fs.linesets.new('LineSet')
    st=ls.linestyle or bpy.data.linestyles.new('ToonLine'); ls.linestyle=st
    st.color=(0.06,0.05,0.07); st.thickness=3.2 if args.get('flat') else 1.7
except Exception as e:
    sc.render.use_freestyle=False; print('freestyle off',e)
sc.render.film_transparent=bool(args.get('alpha'))
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA' if args.get('alpha') else 'RGB'; sc.render.use_overwrite=False; sc.render.use_placeholder=True
sc.frame_step=int(args.get('step',1)); sc.render.filepath=args['out']
if args.get('probe'):
    # measurement mode (no render): world positions of every foot bone and the root, per frame, for tests
    out={}
    for cid,c in CH.items():
        if not c.get('rig'): continue
        arm=c['rig']['arm']; feet=[b for b in arm.pose.bones if b.name.lower() in ('foot.l','foot.r','foot_l','foot_r','footl','footr')] or [b for b in arm.pose.bones if 'foot' in b.name.lower() and 'control' not in b.name.lower() and 'ik' not in b.name.lower()]; rows=[]
        for f in range(sc.frame_start,sc.frame_end+1):
            sc.frame_set(f); rows.append({'f':f,'root':list(c['root'].matrix_world.translation),'feet':{b.name:list((arm.matrix_world@b.matrix).translation) for b in feet}})
        out[cid]={'fps':fps,'rows':rows,'natural':c['rig']['nat'],'preflight':c['rig']['pre'],'map':c['rig']['map']}
    json.dump(out,open(args['probe'],'w')); sys.exit(0)
if args.get('bladeprobe'):
    # blade_visible probe, no render: hide_render per frame for every animated prop, the keyframe
    # interpolation, and the character's evaluated vertex coordinates at the last frame, so that
    # "hiding the blade does not touch the pose" is a number and not an opinion.
    import json as _j
    _props=[o for o in bpy.data.objects if o.animation_data and o.animation_data.action
            and any(fc.data_path=='hide_render' for fc in o.animation_data.action.fcurves)]
    _interp=set()
    for o in _props:
        for fc in o.animation_data.action.fcurves:
            if fc.data_path=='hide_render':
                for kp in fc.keyframe_points: _interp.add(kp.interpolation)
    _rows=[]
    for f in range(sc.frame_start, sc.frame_end+1):
        sc.frame_set(f)
        _rows.append({'f': f, 'hidden': {o.name: bool(o.hide_render) for o in _props}})
    sc.frame_set(sc.frame_end)
    _d=bpy.context.evaluated_depsgraph_get(); _verts={}
    for o in bpy.data.objects:
        if o.type=='MESH':
            e=o.evaluated_get(_d); m=e.to_mesh()
            _verts[o.name]=[[round(float(c),6) for c in v.co] for v in m.vertices]
            e.to_mesh_clear()
    _j.dump({'frames': _rows, 'interp': sorted(_interp), 'props': [o.name for o in _props],
             'verts_last_frame': _verts}, open(args['bladeprobe'],'w'))
    print('BLADE PROBE written:', args['bladeprobe'], 'props', [o.name for o in _props], 'interp', sorted(_interp))
    sys.exit(0)
if args.get('still'): sc.frame_set(F(float(args['still']))); sc.render.filepath=args['out']; bpy.ops.render.render(write_still=True)
else: bpy.ops.render.render(animation=True)

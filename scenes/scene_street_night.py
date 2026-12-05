#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 the Toon Studio authors. Free software under the GNU GPL v3 or later, see LICENSE.
"""V2 hero frame: same street, cinematic treatment.
Upgrades vs v1: PBR ground textures (ambientCG CC0), golden-hour key + cool rim,
mist-based aerial perspective, 50mm low camera with foreground occlusion,
roughness variation on flat materials, background characters, compositor post
(bloom, grade, vignette). Usage:
blender -b --python scene_street_v2.py -- <res_x> <res_y> <samples> <out.png>
"""
import bpy, sys, math, os, random
import os as _os
_A = _os.environ.get("TOON_ASSETS", "/tmp")  # folder holding the CC0 packs, see README
from mathutils import Vector

argv = sys.argv[sys.argv.index("--")+1:]
RES_X, RES_Y, SAMPLES, OUT = int(argv[0]), int(argv[1]), int(argv[2]), argv[3]
random.seed(7)

CITY = _A + "/KayKit-City-Builder-Bits-1.0/KayKit-City-Builder-Bits-1.0-main/addons/kaykit_city_builder_bits/Assets/gltf/"
CHAR = _A + "/KayKit-Character-Pack-Adventures-1.0/KayKit-Character-Pack-Adventures-1.0-main/addons/kaykit_character_pack_adventures/Characters/gltf/"
Q = _A + "/quaternius/"
ACG = "/tmp/acg/"
HDRI = _A + "/puresky_1k.hdr"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def import_asset(path):
    bo, ba = set(bpy.data.objects), set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in bo]
    newa = [a for a in bpy.data.actions if a not in ba]
    root = bpy.data.objects.new(os.path.basename(path).split('.')[0] + "_root", None)
    bpy.context.collection.objects.link(root)
    for o in new:
        if o.parent is None or o.parent not in new:
            o.parent = root
    return root, new, newa

def place(root, x, y, z=0.0, rot=0.0, scale=1.0):
    root.location = (x, y, z); root.rotation_euler = (0, 0, math.radians(rot))
    root.scale = (scale, scale, scale); return root

def world_bbox(objs):
    pts = [(o.matrix_world @ Vector(c)) for o in objs if o.type=='MESH' for c in o.bound_box]
    return (min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts),
            max(p.y for p in pts), min(p.z for p in pts), max(p.z for p in pts))

def norm_scale(objs, want):
    bpy.context.view_layer.update()
    z0, z1 = world_bbox(objs)[4], world_bbox(objs)[5]
    h = z1 - z0
    return want / h if h > 0 else 1.0

def set_action(newa, suffix, objs):
    rig = [o for o in objs if o.type == 'ARMATURE']
    if not rig: return None
    act = next((a for a in newa if a.name.endswith(suffix)), None) or next((a for a in newa if suffix in a.name), None)
    if act is None: return None
    if rig[0].animation_data is None: rig[0].animation_data_create()
    rig[0].animation_data.action = act
    return rig[0]

T = 2.0

# ---------- road tiles (stylized, kept) ----------
for i, name in enumerate(["road_straight","road_straight","road_straight_crossing","road_straight","road_straight"]):
    place(import_asset(CITY + name + ".gltf")[0], (i-2)*T, 0)

# ---------- PBR ground (ambientCG CC0) ----------
def pbr_ground(prefix, size, uv_scale):
    bpy.ops.mesh.primitive_plane_add(size=size)
    g = bpy.context.object
    m = bpy.data.materials.new(prefix); m.use_nodes = True
    nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.95
    def img(name, non_color=False):
        p = os.path.join(ACG, prefix, name)
        if not os.path.exists(p): return None
        im = bpy.data.images.load(p)
        if non_color: im.colorspace_settings.name = 'Non-Color'
        return im
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img(f"{prefix}_1K-JPG_Color.jpg")
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    rough = nt.nodes.new("ShaderNodeTexImage"); rough.image = img(f"{prefix}_1K-JPG_Roughness.jpg", True)
    if rough.image: nt.links.new(rough.outputs["Color"], bsdf.inputs["Roughness"])
    nrm = nt.nodes.new("ShaderNodeTexImage"); nrm.image = img(f"{prefix}_1K-JPG_NormalGL.jpg", True)
    if nrm.image:
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 0.7
        nt.links.new(nrm.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    mapping = nt.nodes.new("ShaderNodeMapping"); uv = nt.nodes.new("ShaderNodeTexCoord")
    mapping.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
    nt.links.new(uv.outputs["Generated"], mapping.inputs["Vector"])
    for t in (tex, rough, nrm):
        if t.image: nt.links.new(mapping.outputs["Vector"], t.inputs["Vector"])
    g.data.materials.append(m)
    return g

grass = pbr_ground("Grass004", 200, 18)
grass.location.z = -0.03
# sidewalk aprons in paving stones
for x in (-3*T, -T, T, 3*T):
    sw = pbr_ground("PavingStones128", 2*T + 0.1, 6)
    sw.location = (x, 1.55*T, 0.001)
    sw.scale.y = 0.55

# ---------- buildings (background population) ----------
bx = -3.6*T
for name in ["building_A","building_B","building_D","building_F","building_H"]:
    root, objs, _ = import_asset(CITY + name + ".gltf")
    place(root, 0, 0, 0, 0)
    x0, x1 = world_bbox(objs)[0], world_bbox(objs)[1]
    w = x1 - x0
    root.location.x = bx + w/2; root.location.y = 2.35*T
    bx += w + 0.3*T

# roughness variation on all flat materials (wear)
for m in bpy.data.materials:
    if m.use_nodes:
        b = m.node_tree.nodes.get("Principled BSDF")
        if b and not b.inputs["Base Color"].is_linked:
            b.inputs["Roughness"].default_value = min(0.95, max(0.35, b.inputs["Roughness"].default_value + random.uniform(-0.15, 0.25)))

# ---------- cars & props (denser) ----------
place(import_asset(CITY + "car_taxi.gltf")[0], 1.7*T, -0.45*T, 0, 3)
place(import_asset(CITY + "car_sedan.gltf")[0], -2.4*T, 0.5*T, 0, 182)
place(import_asset(CITY + "car_hatchback.gltf")[0], 2.45*T, 0.52*T, 0, 178)
place(import_asset(CITY + "car_police.gltf")[0], -3.6*T, -0.5*T, 0, 357)
place(import_asset(CITY + "streetlight.gltf")[0], -1.55*T, -0.98*T, 0, 0)
place(import_asset(CITY + "streetlight.gltf")[0], 0.5*T, 0.98*T, 0, 180)
place(import_asset(CITY + "streetlight.gltf")[0], 2.5*T, -0.98*T, 0, 0)
place(import_asset(CITY + "bench.gltf")[0], 1.5*T, 1.25*T, 0, 180)
place(import_asset(CITY + "trash_A.gltf")[0], 1.15*T, 1.2*T, 0, 20)
place(import_asset(CITY + "firehydrant.gltf")[0], -0.35*T, -1.1*T, 0, 0)
place(import_asset(CITY + "trafficlight_A.gltf")[0], -1.62*T, 1.15*T, 0, 180)
place(import_asset(CITY + "dumpster.gltf")[0], -4.9*T, 1.25*T, 0, 95)
place(import_asset(CITY + "bush.gltf")[0], -3.3*T, 1.2*T, 0, 0)
place(import_asset(CITY + "bush.gltf")[0], 3.1*T, 1.2*T, 0, 40)
place(import_asset(CITY + "box_A.gltf")[0], 0.9*T, 1.25*T, 0, 15)
place(import_asset(CITY + "box_B.gltf")[0], 0.65*T, 1.3*T, 0, 40)

# trees behind buildings
for f, x, y, h in [("CommonTree_1.glb", -5.5*T, 3.6*T, 6.5), ("CommonTree_3.glb", 4.8*T, 3.8*T, 5.5),
                   ("BirchTree_2.glb", 1.2*T, 4.2*T, 5.8)]:
    r, o, _ = import_asset(Q + f)
    place(r, x, y, 0, (x*37) % 360, norm_scale(o, h))

# ---------- hero + background characters ----------
HIDE_W = {"1H_Sword_Offhand","2H_Sword","Badge_Shield","Rectangle_Shield","Round_Shield","Spike_Shield","Icosphere"}
def add_char(name, x, y, rot, action, frame, h=1.7, hide=None):
    r, o, a = import_asset(CHAR + name + ".glb")
    if hide:
        for ob in o:
            if ob.name.split('.')[0] in hide:
                ob.hide_render = True; ob.hide_viewport = True
    s = norm_scale(o, h)
    rig = set_action(a, action, o)
    place(r, x, y, 0, rot, s)
    scene.frame_set(frame)
    return r, rig

kr, krig = add_char("Knight", -0.15*T, 0.15*T, 25, "Walking_A", 26, 1.7, HIDE_W)
add_char("Rogue", 1.9*T, 1.35*T, 265, "Walking_A", 40, 1.65, HIDE_W)
add_char("Barbarian", -1.9*T, 1.4*T, 80, "Idle", 30, 1.8, HIDE_W)
add_char("Mage", 2.6*T, 1.3*T, 230, "Idle", 55, 1.65, None)
dr, dog_objs, dog_a = import_asset(Q + "ShibaInu.glb")
for ob in dog_objs:
    if ob.name.split('.')[0] == 'Icosphere':
        ob.hide_render = True; ob.hide_viewport = True
s = norm_scale(dog_objs, 0.55)
set_action(dog_a, "Idle_2", dog_objs)
place(dr, 0.62*T, -0.1*T, 0, 300, s)
scene.frame_set(26)

# ---------- foreground occlusion: out-of-focus bush near lens ----------
r, o, _ = import_asset(Q + "BushBerries_1.glb")
place(r, 1.8*T, -2.1*T, 0, 70, norm_scale(o, 1.0))

# ---------- lighting: golden-hour key + cool rim ----------
world = bpy.data.worlds.new("W"); scene.world = world
world.use_nodes = True
nt = world.node_tree
env = nt.nodes.new("ShaderNodeTexEnvironment")
env.image = bpy.data.images.load(HDRI)
nt.links.new(env.outputs["Color"], nt.nodes["Background"].inputs["Color"])
nt.nodes["Background"].inputs["Strength"].default_value = 0.05

sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN'))
sun.data.energy = 0.6; sun.data.color = (0.45, 0.55, 1.0); sun.data.angle = math.radians(4)
sun.rotation_euler = (math.radians(22), 0, math.radians(-35))
bpy.context.collection.objects.link(sun)

rim = bpy.data.objects.new("Rim", bpy.data.lights.new("Rim", 'SUN'))
rim.data.energy = 0.8; rim.data.color = (0.2, 0.9, 1.0); rim.data.angle = math.radians(10)
rim.rotation_euler = (math.radians(40), 0, math.radians(-120))
bpy.context.collection.objects.link(rim)


def neon(loc, col, power, size):
    L = bpy.data.objects.new("Neon", bpy.data.lights.new("Neon", 'AREA'))
    L.data.energy = power; L.data.color = col; L.data.size = size
    L.location = loc; L.rotation_euler = (math.radians(70), 0, math.radians(random.uniform(-40,40)))
    bpy.context.collection.objects.link(L)
neon((-2.2*T,-1.0*T,1.2*T),(1.0,0.1,0.55),220*T*T,1.5*T)
neon((2.6*T,-0.2*T,1.0*T),(0.1,0.8,1.0),220*T*T,1.5*T)
neon((0.2*T,1.8*T,1.6*T),(1.0,0.45,0.08),450*T*T,1.2*T)
neon((1.2*T,-2.4*T,0.5*T),(0.6,0.2,1.0),250*T*T,1.0*T)
# wet ground
for o in bpy.data.objects:
    if o.type=='MESH':
        for sl in o.material_slots:
            m=sl.material
            if m and m.use_nodes and ('Asphalt' in m.name or 'Paving' in m.name or 'asphalt' in m.name.lower()):
                for b in m.node_tree.nodes:
                    if b.type=='BSDF_PRINCIPLED':
                        for l in list(m.node_tree.links):
                            if l.to_socket==b.inputs["Roughness"]: m.node_tree.links.remove(l)
                        b.inputs["Roughness"].default_value=0.1

# ---------- mist for aerial perspective ----------
scene.world.mist_settings.use_mist = True
scene.world.mist_settings.start = 8
scene.world.mist_settings.depth = 30
scene.world.mist_settings.falloff = 'QUADRATIC'
vl = bpy.context.view_layer
vl.use_pass_mist = True

# ---------- camera: 50mm, low, thirds ----------
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
bpy.context.collection.objects.link(cam)
scene.camera = cam
cam.data.lens = 50
cam.data.sensor_width = 36
cam.data.dof.use_dof = True
cam.data.dof.focus_object = krig
cam.data.dof.aperture_fstop = 3.2
cam.location = (1.9*T, -3.6*T, 0.62*T)
target = Vector((-0.15*T, 0.3*T, 0.42*T))
d = target - cam.location
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

# ---------- render ----------
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
scene.cycles.denoiser = 'OPENIMAGEDENOISE'
scene.render.resolution_x = RES_X
scene.render.resolution_y = RES_Y
scene.render.filepath = OUT
scene.render.image_settings.file_format = 'PNG'
scene.view_settings.look = 'AgX - Medium High Contrast'

# ---------- compositor post: bloom, grade, vignette, aerial ----------
scene.use_nodes = True
cn = scene.node_tree
for n in list(cn.nodes): cn.nodes.remove(n)
rl = cn.nodes.new("CompositorNodeRLayers")
glare = cn.nodes.new("CompositorNodeGlare"); glare.glare_type = 'FOG_GLOW'
glare.quality = 'HIGH'; glare.threshold = 0.7; glare.size = 8
cn.links.new(rl.outputs["Image"], glare.inputs["Image"])
# grade with RGB curves: gentle S and warm highlights
cur = cn.nodes.new("CompositorNodeCurveRGB")
cn.links.new(glare.outputs["Image"], cur.inputs["Image"])
cc = cur.mapping.curves[3]
cc.points.new(0.25, 0.22); cc.points.new(0.75, 0.79)
cur.mapping.update()
# aerial perspective from mist pass
mix = cn.nodes.new("CompositorNodeMixRGB"); mix.blend_type = 'MIX'
mix.inputs[2].default_value = (0.03, 0.06, 0.14, 1.0)
cn.links.new(cur.outputs["Image"], mix.inputs[1])
cn.links.new(rl.outputs["Mist"], mix.inputs[0])
# vignette
ell = cn.nodes.new("CompositorNodeEllipseMask"); ell.width = 0.85; ell.height = 0.85
blur = cn.nodes.new("CompositorNodeBlur"); blur.size_x = 180; blur.size_y = 180
cn.links.new(ell.outputs["Mask"], blur.inputs["Image"])
vmix = cn.nodes.new("CompositorNodeMixRGB"); vmix.blend_type = 'MULTIPLY'
vmix.inputs[0].default_value = 0.32
cn.links.new(mix.outputs["Image"], vmix.inputs[1])
cn.links.new(blur.outputs["Image"], vmix.inputs[2])
comp = cn.nodes.new("CompositorNodeComposite")
cn.links.new(vmix.outputs["Image"], comp.inputs["Image"])

bpy.ops.render.render(write_still=True)
print("RENDER DONE:", OUT)

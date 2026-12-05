#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 the Toon Studio authors. Free software under the GNU GPL v3 or later, see LICENSE.
"""Park scene: KayKit people + optional user-supplied Quaternius animals (skipped if absent). Cartoon film still.
Usage: blender -b --python scene_park.py -- <res_x> <res_y> <samples> <out.png>
"""
import bpy, sys, math, os
import os as _os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import assetmap as AM
CITY, CHAR, HDRI = AM.CITY, AM.CHAR, AM.HDRI
from mathutils import Vector

argv = sys.argv[sys.argv.index("--")+1:]
RES_X, RES_Y, SAMPLES, OUT = int(argv[0]), int(argv[1]), int(argv[2]), argv[3]


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def import_asset(path):
    before_o = set(bpy.data.objects)
    before_a = set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before_o]
    newa = [a for a in bpy.data.actions if a not in before_a]
    root = bpy.data.objects.new(os.path.basename(path).split('.')[0] + "_root", None)
    bpy.context.collection.objects.link(root)
    for o in new:
        if o.parent is None or o.parent not in new:
            o.parent = root
    return root, new, newa

def place(root, x, y, z=0.0, rot=0.0, scale=1.0):
    root.location = (x, y, z)
    root.rotation_euler = (0, 0, math.radians(rot))
    root.scale = (scale, scale, scale)
    return root

def world_bbox(objs):
    pts = [(o.matrix_world @ Vector(c)) for o in objs if o.type=='MESH' for c in o.bound_box]
    return (min(p.x for p in pts), max(p.x for p in pts),
            min(p.y for p in pts), max(p.y for p in pts),
            min(p.z for p in pts), max(p.z for p in pts))

def norm_scale(objs, want_height):
    bpy.context.view_layer.update()
    z0, z1 = world_bbox(objs)[4], world_bbox(objs)[5]
    h = z1 - z0
    return want_height / h if h > 0 else 1.0

def set_action(newa, suffix, objs):
    rig = [o for o in objs if o.type == 'ARMATURE']
    if not rig: return
    act = next((a for a in newa if a.name.endswith(suffix)), None)
    if act is None: act = next((a for a in newa if suffix in a.name), None)
    if act is None: return
    if rig[0].animation_data is None: rig[0].animation_data_create()
    rig[0].animation_data.action = act

# ---------- ground ----------
# A real surface, not a colour: the pinned Poly Haven leafy-grass material (scanned ground does not clash with stylised geometry),
# varied at two scales by a noise ramp, with ambient occlusion darkening where objects meet it.
bpy.ops.mesh.primitive_plane_add(size=200)
ground = bpy.context.object
gmat = bpy.data.materials.new("grass")
gmat.use_nodes = True
nt = gmat.node_tree
bsdf = nt.nodes["Principled BSDF"]
TEX = os.path.join(AM.A, "tex", "Grass004", "Grass004_1K-JPG_%s.jpg")
tc = nt.nodes.new("ShaderNodeTexCoord")
mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.35, 0.35, 0.35)
nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
img = nt.nodes.new("ShaderNodeTexImage")
try: img.image = bpy.data.images.load(TEX % "Color")
except Exception: img.image = None
nt.links.new(mp.outputs["Vector"], img.inputs["Vector"])
# broad tonal variation: two greens over the whole park, so the ground is never one value
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.05; nz.inputs["Detail"].default_value = 3.0
ramp = nt.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].position = 0.36; ramp.color_ramp.elements[0].color = (0.13, 0.20, 0.08, 1)
ramp.color_ramp.elements[1].position = 0.66; ramp.color_ramp.elements[1].color = (0.40, 0.52, 0.24, 1)
nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
mix = nt.nodes.new("ShaderNodeMixRGB"); mix.blend_type = "MIX"; mix.inputs["Fac"].default_value = 0.45
if img.image is not None: nt.links.new(img.outputs["Color"], mix.inputs["Color1"])
else: mix.inputs["Color1"].default_value = (0.30, 0.42, 0.20, 1)
nt.links.new(ramp.outputs["Color"], mix.inputs["Color2"])
ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = 0.45
aom = nt.nodes.new("ShaderNodeMixRGB"); aom.blend_type = "MULTIPLY"; aom.inputs["Fac"].default_value = 1.0
nt.links.new(mix.outputs["Color"], aom.inputs["Color1"]); nt.links.new(ao.outputs["Color"], aom.inputs["Color2"])
nt.links.new(aom.outputs["Color"], bsdf.inputs["Base Color"])
nrm = nt.nodes.new("ShaderNodeTexImage")
try: nrm.image = bpy.data.images.load(TEX % "NormalGL")
except Exception: nrm.image = None
if nrm.image is not None:
    nmap = nt.nodes.new("ShaderNodeNormalMap"); nmap.inputs["Strength"].default_value = 0.8
    nt.links.new(mp.outputs["Vector"], nrm.inputs["Vector"])
    nt.links.new(nrm.outputs["Color"], nmap.inputs["Color"]); nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
rgh = nt.nodes.new("ShaderNodeTexImage")
try: rgh.image = bpy.data.images.load(TEX % "Roughness")
except Exception: rgh.image = None
if rgh.image is not None:
    nt.links.new(mp.outputs["Vector"], rgh.inputs["Vector"]); nt.links.new(rgh.outputs["Color"], bsdf.inputs["Roughness"])
else:
    bsdf.inputs["Roughness"].default_value = 0.95
ground.data.materials.append(gmat)

# ---------- trees, bushes, grass (KayKit Forest, stylised) ----------
trees = [("Tree_1_A", -6, 4, 5.2), ("Tree_3_A", 6.5, 5, 4.6),
         ("Tree_2_A", -9, -2, 4.4), ("Tree_1_B", 9, -1, 5.6),
         ("Tree_4_A", -3, 7.5, 4.0), ("Tree_2_B", 3.5, 8, 4.8)]
for f, x, y, h in trees:
    r, o, _ = import_asset(AM.forest(f))
    s = norm_scale(o, h)
    place(r, x, y, 0, (x*37) % 360, s)
for f, x, y, h in [("Bush_1_A", 3.4, 1.0, 0.5), ("Bush_3_A", -1.5, 1.5, 0.35),
                   ("Bush_1_A", 1.0, 2.6, 0.3), ("Grass_1_C", -0.5, 2.0, 0.3),
                   ("Grass_2_C", 1.8, -0.5, 0.28), ("Grass_1_A", -2.0, -0.8, 0.32),
                   ("Bush_2_A", -4.5, 1.0, 0.6)]:
    r, o, _ = import_asset(AM.forest(f))
    s = norm_scale(o, h)
    place(r, x, y, 0, (x*53) % 360, s)
# ---------- rocks (Poly Haven, scanned; ground and stone do not clash with stylised geometry) ----------
for f, x, y, h in [("Rock_1.glb", -2.6, 2.2, 0.45), ("Rock_2.glb", 3.2, 3.0, 0.35)]:
    r, o, _ = import_asset(AM.nat(f))
    s = norm_scale(o, h)
    place(r, x, y, 0, (x*53) % 360, s)

# ---------- park furniture ----------
r, o, _ = import_asset(CITY + "bench.gltf"); place(r, 3.6, 0.4, 0, 205)
r, o, _ = import_asset(CITY + "streetlight.gltf"); place(r, 4.6, 1.6, 0, 0)

# ---------- people (KayKit, scaled to 1.7) ----------
def add_character(name, x, y, rot, action, frame, hide=None):
    r, o, a = import_asset(CHAR + name + ".glb")
    if hide:
        for ob in o:
            if ob.name.split('.')[0] in hide:
                ob.hide_render = True; ob.hide_viewport = True
    s = norm_scale(o, 1.7)
    set_action(a, action, o)
    place(r, x, y, 0, rot, s)
    scene.frame_set(frame)
    return r, o

HIDE_W = {"1H_Sword_Offhand","2H_Sword","Badge_Shield","Rectangle_Shield","Round_Shield","Spike_Shield","Icosphere"}
kr, ko = add_character("Knight", -0.6, 0.0, 100, "Interact", 12, HIDE_W)
mr, mo = add_character("Mage", 1.7, 1.6, 240, "Cheer", 20, None)

# ---------- animals (Quaternius) ----------
def add_animal(fname, want_h, x, y, rot, action, frame):
    if not AM.animal(fname): return None
    r, o, a = import_asset(AM.animal(fname))
    for ob in o:
        if ob.name.split('.')[0] == 'Icosphere':
            ob.hide_render = True; ob.hide_viewport = True
    s = norm_scale(o, want_h)
    set_action(a, action, o)
    place(r, x, y, 0, rot, s)
    scene.frame_set(frame)
    return r

add_animal("ShibaInu.glb", 0.55, 0.5, -0.4, 285, "Idle_2", 30)
add_animal("Fox.glb", 0.5, 2.6, 2.2, 210, "Walk", 8)
add_animal("Horse_White.glb", 1.9, -4.2, 3.4, 150, "Eating", 25)
add_animal("Deer.glb", 1.5, 5.4, 4.4, 200, "Idle", 40)
add_animal("Cow.glb", 1.5, -7.5, 5.5, 120, "Eating", 15)

# ---------- lighting ----------
world = bpy.data.worlds.new("W"); scene.world = world
world.use_nodes = True
nt = world.node_tree
env = nt.nodes.new("ShaderNodeTexEnvironment")
env.image = bpy.data.images.load(HDRI)
nt.links.new(env.outputs["Color"], nt.nodes["Background"].inputs["Color"])
nt.nodes["Background"].inputs["Strength"].default_value = 0.5

sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN'))
sun.data.energy = 4.0
sun.data.color = (1.0, 0.9, 0.75)
sun.data.angle = math.radians(6)
sun.rotation_euler = (math.radians(35), 0, math.radians(-25))
bpy.context.collection.objects.link(sun)

# ---------- camera ----------
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
bpy.context.collection.objects.link(cam)
scene.camera = cam
cam.data.lens = 38
cam.data.dof.use_dof = True
dog_rig = [o for o in bpy.data.objects if o.name.startswith("ShibaInu")]
cam.data.dof.focus_object = [o for o in ko if o.type == 'ARMATURE'][0]
cam.data.dof.aperture_fstop = 5.6
cam.location = (0.3, -4.4, 1.35)
target = Vector((0.3, 1.0, 0.7))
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

bpy.ops.render.render(write_still=True)
print("RENDER DONE:", OUT)

#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 the Toon Studio authors. Free software under the GNU GPL v3 or later, see LICENSE.
"""Headless Blender scene builder: KayKit CC0 street scene test frame.
Usage: blender -b --python scene_street.py -- <res_x> <res_y> <samples> <out.png>
"""
import bpy, sys, math, os
import os as _os
_A = _os.environ.get("TOON_ASSETS", "/tmp")  # folder holding the CC0 packs, see README
from mathutils import Vector

argv = sys.argv[sys.argv.index("--")+1:]
RES_X, RES_Y, SAMPLES, OUT = int(argv[0]), int(argv[1]), int(argv[2]), argv[3]

CITY = _A + "/KayKit-City-Builder-Bits-1.0/KayKit-City-Builder-Bits-1.0-main/addons/kaykit_city_builder_bits/Assets/gltf/"
KNIGHT = "/tmp/KayKit-Character-Pack-Adventures-1.0/KayKit-Character-Pack-Adventures-1.0-main/addons/kaykit_character_pack_adventures/Characters/gltf/Knight.glb"
HDRI = _A + "/puresky_1k.hdr"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def import_asset(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    # group under an empty
    root = bpy.data.objects.new(os.path.basename(path).split('.')[0] + "_root", None)
    bpy.context.collection.objects.link(root)
    for o in new:
        if o.parent is None or o.parent not in new:
            o.parent = root
    return root, new

def place(root, x, y, z=0.0, rot=0.0, scale=1.0):
    root.location = (x, y, z)
    root.rotation_euler = (0, 0, math.radians(rot))
    root.scale = (scale, scale, scale)
    return root

# ---------- measure road tile size ----------
r, objs = import_asset(CITY + "road_straight.gltf")
minx = min((o.matrix_world @ Vector(c))[0] for o in objs if o.type=='MESH' for c in o.bound_box)
maxx = max((o.matrix_world @ Vector(c))[0] for o in objs if o.type=='MESH' for c in o.bound_box)
TILE = maxx - minx
bpy.data.objects.remove(r, do_unlink=True)
for o in objs:
    if o.name in bpy.data.objects: bpy.data.objects.remove(o, do_unlink=True)
print("TILE SIZE:", TILE)
T = TILE

# ---------- road: crosswalk in the middle ----------
for i, name in enumerate(["road_straight","road_straight","road_straight_crossing","road_straight","road_straight"]):
    place(import_asset(CITY + name + ".gltf")[0], (i-2)*T, 0)

def world_bbox(objs):
    pts = [(o.matrix_world @ Vector(c)) for o in objs if o.type=='MESH' for c in o.bound_box]
    return (min(p.x for p in pts), max(p.x for p in pts),
            min(p.y for p in pts), max(p.y for p in pts),
            min(p.z for p in pts), max(p.z for p in pts))

# ---------- ground plane ----------
bpy.ops.mesh.primitive_plane_add(size=200)
ground = bpy.context.object
gmat = bpy.data.materials.new("ground"); gmat.diffuse_color = (0.42, 0.55, 0.38, 1)
gmat.use_nodes = True
bsdf = gmat.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.42, 0.55, 0.38, 1)
bsdf.inputs["Roughness"].default_value = 0.9
ground.data.materials.append(gmat)
ground.location.z = -0.02

# ---------- buildings along the far side, spaced by measured width ----------
bx = -3.4*T
by = 2.2*T
for name in ["building_A","building_B","building_D","building_F","building_H"]:
    root, objs = import_asset(CITY + name + ".gltf")
    place(root, 0, 0, 0, 0)
    x0, x1, y0, y1, z0, z1 = world_bbox(objs)
    w = x1 - x0
    root.location.x = bx + w/2
    root.location.y = by
    bx += w + 0.35*T

# ---------- cars ----------
place(import_asset(CITY + "car_taxi.gltf")[0], 1.7*T, -0.45*T, 0, 3)
place(import_asset(CITY + "car_sedan.gltf")[0], -2.4*T, 0.5*T, 0, 182)
place(import_asset(CITY + "car_hatchback.gltf")[0], 2.4*T, 0.52*T, 0, 178)

# ---------- props ----------
place(import_asset(CITY + "streetlight.gltf")[0], -1.55*T, -0.98*T, 0, 0)
place(import_asset(CITY + "streetlight.gltf")[0], 0.5*T, 0.98*T, 0, 180)
place(import_asset(CITY + "streetlight.gltf")[0], 2.5*T, -0.98*T, 0, 0)
place(import_asset(CITY + "bench.gltf")[0], 1.5*T, 1.15*T, 0, 180)
place(import_asset(CITY + "firehydrant.gltf")[0], -0.35*T, -1.05*T, 0, 0)
place(import_asset(CITY + "trash_A.gltf")[0], 1.15*T, 1.1*T, 0, 20)
place(import_asset(CITY + "bush.gltf")[0], -3.3*T, 1.1*T, 0, 0)
place(import_asset(CITY + "bush.gltf")[0], 3.1*T, 1.1*T, 0, 40)
place(import_asset(CITY + "bush.gltf")[0], 0.15*T, 1.12*T, 0, 70)
place(import_asset(CITY + "dumpster.gltf")[0], -4.6*T, 1.15*T, 0, 95)
place(import_asset(CITY + "trafficlight_A.gltf")[0], -1.62*T, 1.05*T, 0, 180)

# ---------- hero: KayKit Knight walking the crosswalk ----------
kroot, kobjs = import_asset(KNIGHT)
HIDE = {"1H_Sword_Offhand","2H_Sword","Badge_Shield","Rectangle_Shield","Round_Shield","Spike_Shield","Icosphere"}
for o in kobjs:
    if o.name.split('.')[0] in HIDE:
        o.hide_render = True; o.hide_viewport = True
rig = [o for o in kobjs if o.type=='ARMATURE'][0]
act = bpy.data.actions.get("Walking_A")
if rig.animation_data is None: rig.animation_data_create()
rig.animation_data.action = act
place(kroot, 0, 0, 0, 0)
bpy.context.view_layer.update()
kx0, kx1, ky0, ky1, kz0, kz1 = world_bbox([o for o in kobjs if o.type=='MESH'])
kheight = kz1 - kz0
SCALE_K = 1.7 / kheight  # hero height ~1.7 in city units
place(kroot, 0.05*T, 0.25*T, 0, 12, SCALE_K)  # walking the crosswalk toward camera side
scene.frame_set(26)  # mid-stride

# ---------- second character: Mage idling on the sidewalk ----------
MAGE = "/tmp/KayKit-Character-Pack-Adventures-1.0/KayKit-Character-Pack-Adventures-1.0-main/addons/kaykit_character_pack_adventures/Characters/gltf/Mage.glb"
mroot, mobjs = import_asset(MAGE)
mrig = [o for o in mobjs if o.type=='ARMATURE'][0]
mact = bpy.data.actions.get("Idle.001") or bpy.data.actions.get("Idle")
if mrig.animation_data is None: mrig.animation_data_create()
mrig.animation_data.action = mact
place(mroot, 0, 0, 0, 0)
bpy.context.view_layer.update()
mz1 = world_bbox([o for o in mobjs if o.type=='MESH'])[5]
mz0 = world_bbox([o for o in mobjs if o.type=='MESH'])[4]
place(mroot, 1.45*T, 1.25*T, 0, 200, SCALE_K)
scene.frame_set(60)

# ---------- lighting ----------
world = bpy.data.worlds.new("W"); scene.world = world
world.use_nodes = True
nt = world.node_tree
env = nt.nodes.new("ShaderNodeTexEnvironment")
env.image = bpy.data.images.load(HDRI)
nt.links.new(env.outputs["Color"], nt.nodes["Background"].inputs["Color"])
nt.nodes["Background"].inputs["Strength"].default_value = 0.45

sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN'))
sun.data.energy = 4.0
sun.data.color = (1.0, 0.92, 0.78)
sun.data.angle = math.radians(6)
sun.rotation_euler = (math.radians(33), 0, math.radians(40))
bpy.context.collection.objects.link(sun)

# ---------- camera ----------
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
bpy.context.collection.objects.link(cam)
scene.camera = cam
cam.data.lens = 35
cam.data.dof.use_dof = True
cam.data.dof.focus_object = rig
cam.data.dof.aperture_fstop = 8.0
cam.location = (-0.95*T, -3.4*T, 0.85*T)
target = Vector((0.3*T, 0.8*T, 0.6*T))
d = target - cam.location
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

# ---------- render settings ----------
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
scene.render.film_transparent = False

bpy.ops.render.render(write_still=True)
print("RENDER DONE:", OUT)

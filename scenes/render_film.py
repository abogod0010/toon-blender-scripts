#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 the Toon Studio authors. Free software under the GNU GPL v3 or later, see LICENSE.
"""Short film renderer: 3 shots, chunked. Renders scene-fps 24, frame step 2
(effective 12 fps output). Usage:
blender -b --python render_film.py -- <shot 1|2|3> <start> <end> <outdir>
"""
import bpy, sys, math, os
import os as _os
_A = _os.environ.get("TOON_ASSETS", "/tmp")  # folder holding the CC0 packs, see README
from mathutils import Vector

argv = sys.argv[sys.argv.index("--")+1:]
SHOT, F0, F1, OUTDIR = int(argv[0]), int(argv[1]), int(argv[2]), argv[3]
os.makedirs(OUTDIR, exist_ok=True)

CITY = _A + "/KayKit-City-Builder-Bits-1.0/KayKit-City-Builder-Bits-1.0-main/addons/kaykit_city_builder_bits/Assets/gltf/"
CHAR = _A + "/KayKit-Character-Pack-Adventures-1.0/KayKit-Character-Pack-Adventures-1.0-main/addons/kaykit_character_pack_adventures/Characters/gltf/"
Q = _A + "/quaternius/"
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

def set_action(newa, suffix, objs, loop=True):
    rig = [o for o in objs if o.type == 'ARMATURE']
    if not rig: return None
    act = next((a for a in newa if a.name.endswith(suffix)), None) or next((a for a in newa if suffix in a.name), None)
    if act is None: return None
    if rig[0].animation_data is None: rig[0].animation_data_create()
    rig[0].animation_data.action = act
    if loop:
        for fc in act.fcurves:
            if not any(m.type == 'CYCLES' for m in fc.modifiers):
                fc.modifiers.new('CYCLES')
    return rig[0]

def key_linear(obj, data_path, frame, value):
    obj.location = value if data_path == 'location' else obj.location
    obj.keyframe_insert(data_path=data_path, frame=frame)
    ad = obj.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'

def add_lights(sun_rot=(33, 0, 40), energy=4.0, color=(1.0, 0.92, 0.78), world_str=0.45):
    world = bpy.data.worlds.new("W"); scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(HDRI)
    nt.links.new(env.outputs["Color"], nt.nodes["Background"].inputs["Color"])
    nt.nodes["Background"].inputs["Strength"].default_value = world_str
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN'))
    sun.data.energy = energy; sun.data.color = color; sun.data.angle = math.radians(6)
    sun.rotation_euler = tuple(math.radians(a) for a in sun_rot)
    bpy.context.collection.objects.link(sun)

def add_camera(loc, target, lens=35, focus=None, fstop=8.0):
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    bpy.context.collection.objects.link(cam)
    scene.camera = cam
    cam.data.lens = lens
    cam.data.dof.use_dof = True
    if focus: cam.data.dof.focus_object = focus
    cam.data.dof.aperture_fstop = fstop
    cam.location = loc
    d = Vector(target) - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return cam

def ground_plane(color):
    bpy.ops.mesh.primitive_plane_add(size=200)
    g = bpy.context.object
    m = bpy.data.materials.new("ground"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = color; b.inputs["Roughness"].default_value = 0.95
    g.data.materials.append(m); g.location.z = -0.02
    return g

HIDE_W = {"1H_Sword_Offhand","2H_Sword","Badge_Shield","Rectangle_Shield","Round_Shield","Spike_Shield","Icosphere"}
T = 2.0

# ================= SHOT 1: CITY (frames 1-96 at 24fps => 4s) =================
def build_shot1():
    for i, name in enumerate(["road_straight","road_straight","road_straight_crossing","road_straight","road_straight"]):
        place(import_asset(CITY + name + ".gltf")[0], (i-2)*T, 0)
    ground_plane((0.42, 0.55, 0.38, 1))
    bx = -3.4*T
    for name in ["building_A","building_B","building_D","building_F","building_H"]:
        root, objs, _ = import_asset(CITY + name + ".gltf")
        place(root, 0, 0, 0, 0)
        x0, x1 = world_bbox(objs)[0], world_bbox(objs)[1]
        w = x1 - x0
        root.location.x = bx + w/2; root.location.y = 2.2*T
        bx += w + 0.35*T
    place(import_asset(CITY + "car_taxi.gltf")[0], 1.7*T, -0.45*T, 0, 3)
    place(import_asset(CITY + "car_sedan.gltf")[0], -2.4*T, 0.5*T, 0, 182)
    place(import_asset(CITY + "streetlight.gltf")[0], -1.55*T, -0.98*T, 0, 0)
    place(import_asset(CITY + "streetlight.gltf")[0], 0.5*T, 0.98*T, 0, 180)
    place(import_asset(CITY + "firehydrant.gltf")[0], -0.35*T, -1.05*T, 0, 0)
    place(import_asset(CITY + "trafficlight_A.gltf")[0], -1.62*T, 1.05*T, 0, 180)
    # knight walking toward camera along the crosswalk
    r, o, a = import_asset(CHAR + "Knight.glb")
    for ob in o:
        if ob.name.split('.')[0] in HIDE_W:
            ob.hide_render = True; ob.hide_viewport = True
    s = norm_scale(o, 1.7)
    rig = set_action(a, "Walking_A", o)
    place(r, 0.05*T, 2.6, 0, 8, s)
    r.keyframe_insert(data_path='location', frame=1)
    r.location.y = -1.9
    r.keyframe_insert(data_path='location', frame=97)
    for fc in r.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    add_lights()
    cam = add_camera((-1.9, -6.9, 1.8), (0.1, 0.8, 0.7), 35, rig, 8.0)
    cam.keyframe_insert(data_path='location', frame=1)
    cam.location = (-1.5, -5.7, 1.6)
    cam.keyframe_insert(data_path='location', frame=97)
    cam.keyframe_insert(data_path='rotation_euler', frame=1)
    d2 = Vector((0.1, 1.2, 0.75)) - cam.location
    cam.rotation_euler = d2.to_track_quat('-Z', 'Y').to_euler()
    cam.keyframe_insert(data_path='rotation_euler', frame=97)
    for fc in cam.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

# ================= SHOT 2: MEETING (park close) =================
def build_park_base():
    ground_plane((0.34, 0.52, 0.24, 1))
    for f, x, y, h in [("CommonTree_1.glb", -6, 4, 5.2), ("CommonTree_3.glb", 6.5, 5, 4.6),
                       ("BirchTree_2.glb", -9, -2, 4.4), ("CommonTree_1.glb", 9, -1, 5.6),
                       ("CommonTree_3.glb", -3, 7.5, 4.0), ("BirchTree_2.glb", 3.5, 8, 4.8)]:
        r, o, _ = import_asset(Q + f)
        place(r, x, y, 0, (x*37) % 360, norm_scale(o, h))
    for f, x, y, h in [("Rock_1.glb", -2.6, 2.2, 0.45), ("Rock_2.glb", 3.2, 3.0, 0.35),
                       ("BushBerries_1.glb", 3.4, 1.0, 0.5), ("Flowers.glb", -1.5, 1.5, 0.35),
                       ("Flowers.glb", 1.0, 2.6, 0.3), ("Grass.glb", -0.5, 2.0, 0.3),
                       ("Grass.glb", 1.8, -0.5, 0.28), ("Grass.glb", -2.0, -0.8, 0.32),
                       ("BushBerries_1.glb", -4.5, 1.0, 0.6)]:
        r, o, _ = import_asset(Q + f)
        place(r, x, y, 0, (x*53) % 360, norm_scale(o, h))
    place(import_asset(CITY + "bench.gltf")[0], 3.6, 0.4, 0, 205)
    place(import_asset(CITY + "streetlight.gltf")[0], 4.6, 1.6, 0, 0)

def add_knight(x, y, rot, action):
    r, o, a = import_asset(CHAR + "Knight.glb")
    for ob in o:
        if ob.name.split('.')[0] in HIDE_W:
            ob.hide_render = True; ob.hide_viewport = True
    s = norm_scale(o, 1.7)
    rig = set_action(a, action, o)
    place(r, x, y, 0, rot, s)
    return r, rig

def add_animal(fname, want_h, x, y, rot, action):
    r, o, a = import_asset(Q + fname)
    for ob in o:
        if ob.name.split('.')[0] == 'Icosphere':
            ob.hide_render = True; ob.hide_viewport = True
    s = norm_scale(o, want_h)
    rig = set_action(a, action, o)
    place(r, x, y, 0, rot, s)
    return r, rig

def build_shot2():
    build_park_base()
    kr, krig = add_knight(-0.6, 0.0, 100, "Interact")
    add_animal("ShibaInu.glb", 0.55, 0.5, -0.4, 285, "Idle_2")
    add_lights(sun_rot=(35, 0, -25), color=(1.0, 0.9, 0.75), world_str=0.5)
    cam = add_camera((0.3, -4.4, 1.35), (0.3, 1.0, 0.7), 38, krig, 5.6)
    cam.keyframe_insert(data_path='location', frame=1)
    cam.location = (0.15, -3.2, 1.15)
    cam.keyframe_insert(data_path='location', frame=97)
    cam.keyframe_insert(data_path='rotation_euler', frame=1)
    d2 = Vector((0.1, 0.2, 0.55)) - cam.location
    cam.rotation_euler = d2.to_track_quat('-Z', 'Y').to_euler()
    cam.keyframe_insert(data_path='rotation_euler', frame=97)
    for fc in cam.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

# ================= SHOT 3: FRIENDS (park wide, pan) =================
def build_shot3():
    build_park_base()
    mr, mrig = add_animal("ShibaInu.glb", 0.55, -1.2, 1.4, 60, "Gallop")  # dog runs past
    add_animal("Fox.glb", 0.5, 2.6, 2.2, 210, "Walk")
    add_animal("Horse_White.glb", 1.9, -4.2, 3.4, 150, "Eating")
    add_animal("Deer.glb", 1.5, 5.4, 4.4, 200, "Idle")
    add_animal("Cow.glb", 1.5, -7.5, 5.5, 120, "Eating")
    r, o, a = import_asset(CHAR + "Mage.glb")
    s = norm_scale(o, 1.7)
    rig = set_action(a, "Cheer", o)
    place(r, 1.7, 1.6, 0, 240, s)
    add_knight(-2.2, 0.6, 70, "Walking_A")
    add_lights(sun_rot=(35, 0, -25), color=(1.0, 0.9, 0.75), world_str=0.5)
    cam = add_camera((-2.6, -4.6, 1.9), (0.8, 2.0, 0.9), 32, None, 9.0)
    cam.keyframe_insert(data_path='location', frame=1)
    cam.keyframe_insert(data_path='rotation_euler', frame=1)
    cam.location = (2.4, -4.6, 1.7)
    d2 = Vector((0.2, 2.2, 0.9)) - cam.location
    cam.rotation_euler = d2.to_track_quat('-Z', 'Y').to_euler()
    cam.keyframe_insert(data_path='location', frame=97)
    cam.keyframe_insert(data_path='rotation_euler', frame=97)
    for fc in cam.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

{1: build_shot1, 2: build_shot2, 3: build_shot3}[SHOT]()

scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 8
scene.cycles.use_denoising = True
scene.cycles.denoiser = 'OPENIMAGEDENOISE'
scene.render.resolution_x = 640
scene.render.resolution_y = 360
scene.render.image_settings.file_format = 'PNG'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.render.fps = 24
scene.frame_start = F0
scene.frame_end = F1
scene.frame_step = 2
scene.render.filepath = os.path.join(OUTDIR, "shot%d_" % SHOT)
scene.render.use_file_extension = True
bpy.ops.render.render(animation=True)
print("SHOT DONE", SHOT, F0, F1)

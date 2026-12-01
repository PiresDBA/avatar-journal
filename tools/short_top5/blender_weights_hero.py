"""Blender 5.x — hero 3D 'open weights' (monolito de tensor) para o HyperFrames.

Renderiza 976x470 (mesma area do canvas #mech), 30 fps, 180 frames (6 s),
fundo #0B0E14 (igual ao do projeto) para compositar por cima/behind sem costura.

Uso:  "D:\Blender\blender.exe" -b -P tools/short_top5/blender_weights_hero.py
Saida: output/2026-11-29/short_top5_semana/blender/weights_hero/frame_####.png
"""

import math
import os
import random

import bpy
from mathutils import Vector

OUT_DIR = r"D:\Utilitarios\avatar-journal\output\2026-11-29\short_top5_semana\blender\weights_hero"
RES_X, RES_Y = 976, 470
FPS = 30
FRAMES = 180
BG = (0.043, 0.055, 0.078)  # #0B0E14
SEED = 20261129

random.seed(SEED)
os.makedirs(OUT_DIR, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

engine_ok = False
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "BLENDER_WORKBENCH"):
    try:
        scene.render.engine = eng
        engine_ok = True
        break
    except TypeError:
        continue
if not engine_ok:
    raise RuntimeError("nenhum motor de render disponivel")

scene.render.resolution_x = RES_X
scene.render.resolution_y = RES_Y
scene.render.resolution_percentage = 100
scene.render.fps = FPS
scene.frame_start = 1
scene.frame_end = FRAMES
scene.render.film_transparent = False
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = os.path.join(OUT_DIR, "frame_")

ee = getattr(scene, "eevee", None)
if ee is not None:
    for attr, val in (
        ("taa_render_samples", 48),
        ("use_raytracing", True),
        ("use_shadows", True),
        ("use_bloom", False),
    ):
        if hasattr(ee, attr):
            try:
                setattr(ee, attr, val)
            except Exception:
                pass

# ---------------------------------------------------------------- world / floor
world = bpy.data.worlds.new("W")
scene.world = world
world.use_nodes = True
bg_node = world.node_tree.nodes["Background"]
bg_node.inputs[0].default_value = (*BG, 1.0)
bg_node.inputs[1].default_value = 1.0

floor_mat = bpy.data.materials.new("floor")
floor_mat.use_nodes = True
bsdf = floor_mat.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.010, 0.013, 0.020, 1.0)
bsdf.inputs["Roughness"].default_value = 0.62
if "Metallic" in bsdf.inputs:
    bsdf.inputs["Metallic"].default_value = 0.15
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
floor = bpy.context.active_object
floor.data.materials.append(floor_mat)

# ---------------------------------------------------------------- materials
def make_mat(name, color, metallic, roughness, emission=None, emission_strength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = roughness
    if emission is not None:
        if "Emission Color" in b.inputs:
            b.inputs["Emission Color"].default_value = (*emission, 1.0)
            b.inputs["Emission Strength"].default_value = emission_strength
        elif "Emission" in b.inputs:
            b.inputs["Emission"].default_value = (*emission, 1.0)
            if "Emission Strength" in b.inputs:
                b.inputs["Emission Strength"].default_value = emission_strength
    return m


mat_body = make_mat("body", (0.055, 0.075, 0.115), 0.85, 0.30)
mat_body2 = make_mat("body2", (0.09, 0.13, 0.20), 0.9, 0.22)
mat_amber = make_mat("amber", (0.96, 0.62, 0.05), 0.35, 0.25, emission=(1.0, 0.72, 0.22), emission_strength=2.2)
mat_cyan = make_mat("cyan", (0.10, 0.55, 0.85), 0.35, 0.25, emission=(0.22, 0.74, 1.0), emission_strength=2.6)

# ---------------------------------------------------------------- tensor
LAYERS = 9
GX, GZ = 13, 3
PITCH = 0.80
LAYER_PITCH = 0.50
cube = bpy.ops.mesh.primitive_cube_add(size=1.0)
cube_mesh = bpy.context.active_object.data

blocks = []
emissive_blocks = []
for layer in range(LAYERS):
    for ix in range(GX):
        for iz in range(GZ):
            # "sparse tensor": a minoria das celulas fica deslocada
            sparse = random.random()
            if sparse < 0.16:
                dy = random.uniform(0.1, 0.34)
                dx = random.uniform(-0.09, 0.09)
                dz = random.uniform(-0.09, 0.09)
            else:
                dy = dx = dz = 0.0
            x = (ix - (GX - 1) / 2) * PITCH + dx
            z = (iz - (GZ - 1) / 2) * PITCH + dz
            y = layer * LAYER_PITCH + dy
            ob = bpy.data.objects.new(f"blk_{layer}_{ix}_{iz}", cube_mesh)
            scene.collection.objects.link(ob)
            ob.scale = (0.62, 0.22, 0.62)
            ob.location = (x, y, z)
            roll = random.random()
            if roll < 0.09:
                emissive_blocks.append((ob, mat_amber if roll < 0.05 else mat_cyan))
            blocks.append(ob)

# corpo: 1 slot no mesh; override por objeto (OBJECT link) para os emissivos
cube_mesh.materials.append(mat_body)
for ob in blocks:
    for slot in ob.material_slots:
        slot.link = "OBJECT"
    ob.material_slots[0].material = mat_body2 if random.random() < 0.34 else mat_body
for ob, mat in emissive_blocks:
    ob.material_slots[0].material = mat

# ---------------------------------------------------------------- lights
def add_light(name, kind, loc, energy, color, size=4.0, rot=(0, 0, 0)):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = color
    if kind == "AREA":
        ld.size = size
    if kind == "POINT":
        ld.shadow_soft_size = size
    ob = bpy.data.objects.new(name, ld)
    scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    return ob


key = add_light("key", "AREA", (6.5, 9.0, 7.5), 1100, (1.0, 0.90, 0.76), size=7.0)
key.rotation_euler = (Vector((0, 2.6, 0)) - key.location).to_track_quat("-Z", "Y").to_euler()

rim = add_light("rim", "AREA", (-7.0, 5.2, -6.2), 1600, (0.22, 0.72, 1.0), size=5.0)
rim.rotation_euler = (Vector((0, 2.6, 0)) - rim.location).to_track_quat("-Z", "Y").to_euler()

fill = add_light("fill", "AREA", (-6.0, 1.2, 7.0), 320, (0.62, 0.72, 1.0), size=8.0)
fill.rotation_euler = (Vector((0, 2.4, 0)) - fill.location).to_track_quat("-Z", "Y").to_euler()

top = add_light("top", "POINT", (0.0, 9.0, 2.0), 520, (1.0, 0.95, 0.85), size=2.5)

# ---------------------------------------------------------------- camera rig
rig = bpy.data.objects.new("rig", None)
scene.collection.objects.link(rig)

cam_data = bpy.data.cameras.new("cam")
cam_data.lens = 42
cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam)
cam.parent = rig
scene.camera = cam

cam.location = (2.8, 3.7, 19.0)
rig.rotation_euler = (0, 0, 0)

target = bpy.data.objects.new("target", None)
scene.collection.objects.link(target)
target.location = (-0.5, 2.1, 0.0)
con = cam.constraints.new("TRACK_TO")
con.target = target
con.track_axis = "TRACK_NEGATIVE_Z"
con.up_axis = "UP_Y"

# animacao determinista: orbita +-16 graus + descida de camera + pulsos de emissivo
for frame in range(1, FRAMES + 1):
    t = (frame - 1) / FRAMES
    # arco de camera direto (sem rotacionar o rig: a parede fica sempre na horizontal)
    rig.rotation_euler = (0, 0, 0)
    cam.location = (3.0 - 2.2 * t, 3.7 + 0.45 * math.sin(t * math.pi), 19.0 - 1.8 * t)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "weights_hero.blend"))
bpy.ops.render.render(animation=True)
print("[blender] frames renderizados em", OUT_DIR)

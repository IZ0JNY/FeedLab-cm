# Blender (bpy, pip install bpy) script: photorealistic render of the splash feed. cm-FeedLab (aluminium Chaparral 3.4 GHz):
# for example: STL=chaparral.stl SIZE=0.30 COLOR=0.86,0.875,0.89 ROUGH=0.24 TILT=28 SPIN=20 LIFT=0.17 TGTZ=auto CAM=1.0,-2.2,1.15 LENS=125 python render_feed.py 128 1600 1120 out.png
import bpy, math, sys, mathutils
out = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.wm.stl_import(filepath=__import__("os").environ.get("STL","feed47.stl"))
ob = bpy.context.selected_objects[0]
import os
_dims = max(ob.dimensions)
_k = float(os.environ.get("SIZE", "0")) / _dims if os.environ.get("SIZE") else 0.01
ob.scale = (_k,)*3
bpy.ops.object.transform_apply(scale=True)
bpy.ops.object.shade_auto_smooth(angle=math.radians(35))
ob.location = (0, 0, float(__import__("os").environ.get("LIFT","0.16")))
ob.rotation_euler = (math.radians(float(__import__("os").environ.get("TILT","-28"))), 0, math.radians(float(__import__("os").environ.get("SPIN","25"))))
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.remove_doubles(threshold=1e-6); bpy.ops.mesh.tris_convert_to_quads(face_threshold=math.radians(5), shape_threshold=math.radians(5))
bpy.ops.mesh.dissolve_limited(angle_limit=math.radians(1)); bpy.ops.object.mode_set(mode="OBJECT")
bv = ob.modifiers.new("bev", "BEVEL"); bv.width = 0.0012; bv.segments = 3; bv.limit_method = "ANGLE"
bv.angle_limit = math.radians(40); bv.harden_normals = True
m = bpy.data.materials.new("Gold"); m.use_nodes = True
b = m.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = tuple(float(x) for x in os.environ.get("COLOR","1.0,0.76,0.33").split(","))+(1,)
b.inputs["Metallic"].default_value = 1.0
b.inputs["Roughness"].default_value = float(os.environ.get("ROUGH","0.16"))
try:
    b.inputs["Specular Tint"].default_value = (1.0, 0.85, 0.55, 1)
except Exception: pass
# subtle anisotropic lathe marks
try:
    b.inputs["Anisotropic"].default_value = 0.35
except Exception: pass
ob.data.materials.append(m)
# shadow catcher floor
bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, 0))
fl = bpy.context.object; fl.is_shadow_catcher = True; fl.visible_glossy = False
# lights
def area(name, loc, energy, size, color=(1,1,1)):
    l = bpy.data.lights.new(name, "AREA"); l.energy = energy; l.size = size; l.color = color
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    d = mathutils.Vector((0, 0, 0.08)) - o.location
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
area("key", (-0.9, -0.9, 1.3), 260, 0.9)
area("fill", (1.2, -0.5, 0.6), 70, 1.5, (0.85, 0.9, 1.0))
area("rim", (0.4, 1.2, 0.9), 220, 0.6)
area("top", (0, 0, 1.8), 30, 1.2)
# world: soft studio gradient (reflections) but camera sees transparent
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
nt = w.node_tree; bg = nt.nodes["Background"]
tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
ramp = nt.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].position = 0.45; ramp.color_ramp.elements[0].color = (0.015, 0.015, 0.02, 1)
ramp.color_ramp.elements[1].position = 0.98; ramp.color_ramp.elements[1].color = (0.25, 0.25, 0.28, 1)
nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], ramp.inputs[0])
nt.links.new(ramp.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 0.6
# softboxes: seen only in reflections
def box(loc, sx, sy, k):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc); p = bpy.context.object; p.scale = (sx, sy, 1)
    d = mathutils.Vector((0, 0, 0.07)) - p.location; p.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    mm = bpy.data.materials.new("E"); mm.use_nodes = True; n = mm.node_tree.nodes
    pb = n["Principled BSDF"]; pb.inputs["Emission Color"].default_value = (1, 1, 1, 1)
    pb.inputs["Emission Strength"].default_value = k; pb.inputs["Base Color"].default_value = (0, 0, 0, 1)
    p.data.materials.append(mm); p.visible_camera = False; p.visible_shadow = False
box((-1.6, -0.6, 0.9), 0.35, 2.2, 6)
box((1.7, 0.3, 0.7), 0.3, 2.0, 3)
box((0.0, 1.8, 1.2), 2.4, 0.35, 5)
box((0.0, 0.0, 2.2), 1.2, 1.2, 0.7)
box((0.6, -2.0, 0.15), 2.6, 0.25, 8)
# camera
cam = bpy.data.cameras.new("C"); cam.lens = float(__import__("os").environ.get("LENS","85"))
co = bpy.data.objects.new("C", cam); sc.collection.objects.link(co); sc.camera = co
co.location = tuple(float(x) for x in __import__("os").environ.get("CAM","0.9,-2.1,0.75").split(","))
bpy.context.view_layer.update()
_zs = [(ob.matrix_world @ mathutils.Vector(c)).z for c in ob.bound_box]
tgt = mathutils.Vector((0, 0, (min(_zs) + max(_zs)) / 2 if os.environ.get("TGTZ") == "auto" else float(os.environ.get("TGTZ", "0.17"))))
co.rotation_euler = (tgt - co.location).to_track_quat('-Z', 'Y').to_euler()
cam.dof.use_dof = True; cam.dof.focus_distance = (tgt - co.location).length; cam.dof.aperture_fstop = 5.6
r = sc.render; r.engine = "CYCLES"; r.film_transparent = True
r.resolution_x, r.resolution_y = int(sys.argv[-3]), int(sys.argv[-2]); r.resolution_percentage = 100
sc.cycles.samples = int(sys.argv[-4]); sc.cycles.use_denoising = True; sc.cycles.device = "CPU"
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"; r.filepath = out
bpy.ops.render.render(write_still=True)

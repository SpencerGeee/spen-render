"""The hen: a scan by Thunk3D-Nancy ("Hen", Sketchfab, CC BY 4.0), thinned for use in a flock.
python farm_hen.py -> out/hen-hi.glb, out/hen-lo.glb, out/hen.png"""
import bpy, math, urllib.request
from pathlib import Path
from mathutils import Vector
import numpy as np
O = Path(__file__).parent / "out"; O.mkdir(exist_ok=True); f = O.parent / "cache/hen.glb"; f.parent.mkdir(exist_ok=True)
if not f.exists(): urllib.request.urlretrieve("https://huggingface.co/datasets/allenai/objaverse/resolve/main/glbs/000-131/a8abd4ab2a6943bfa4ac1e01caa109ef.glb", f)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(f)); ob = [o for o in bpy.data.objects if o.type == "MESH"]
for o in ob: o.select_set(True)
bpy.context.view_layer.objects.active = ob[0]
if len(ob) > 1: bpy.ops.object.join()
h = bpy.context.object; h.parent = None; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
P = np.array([v.co for v in h.data.vertices]) if len(h.data.vertices) < 3e6 else np.zeros((1, 3)); lo, hi = P.min(0), P.max(0); print("BOX", lo, hi, "FACES", len(h.data.polygons), "UV", [u.name for u in h.data.uv_layers], "COL", [c.name for c in h.data.color_attributes], "MAT", [(m.name, [n.type for n in m.node_tree.nodes]) for m in h.data.materials], "IMG", [(i.name, i.size[:]) for i in bpy.data.images])
k = .42 / (hi[2] - lo[2]); h.location = [-(lo[0] + hi[0]) / 2 * k, -(lo[1] + hi[1]) / 2 * k, -lo[2] * k]; h.scale = (k,) * 3; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
Z = np.array([v.co for v in h.data.vertices]); [print("SLICE", round(z, 3), len(q), (q.min(0).round(3), q.max(0).round(3)) if len(q) else "") for z in np.arange(0, .42, .03) for q in [Z[(Z[:, 2] >= z) & (Z[:, 2] < z + .03)]]]
n = len(h.data.polygons)
def thin(faces, name):
    m = h.modifiers.new("d", "DECIMATE"); m.ratio = min(1, faces / len(h.data.polygons)); bpy.ops.object.modifier_apply(modifier="d"); [setattr(p, "use_smooth", True) for p in h.data.polygons]; bpy.ops.export_scene.gltf(filepath=str(O / f"{name}.glb"), export_format="GLB", use_selection=True, export_image_format="JPEG", export_image_quality=88, export_vertex_color="ACTIVE"); print(name, len(h.data.polygons))
s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.samples = 24; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = 560, 560; s.view_settings.view_transform = "AgX"
w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.7, .8, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .7
su = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); su.data.energy = 4; su.rotation_euler = (.9, .2, .6); s.collection.objects.link(su); cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 70; cam.data.clip_start = .01
def pic(name):
    for i in range(4):
        a = i * math.pi / 2; c = Vector((0, 0, .21)); cam.location = c + Vector((math.sin(a), -math.cos(a), .25)) * 1.25; cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler(); s.render.filepath = str(O / f"{name}-{i}.png"); bpy.ops.render.render(write_still=True)
thin(60000, "hen-hi"); pic("hi"); thin(9000, "hen-lo"); pic("lo")
from PIL import Image
W = Image.new("RGB", (2240, 1120)); [W.paste(Image.open(O / f"{n}-{i}.png").convert("RGB"), (560 * i, 560 * j)) for j, n in enumerate(("hi", "lo")) for i in range(4)]; W.save(O / "hen.png")
import os
os._exit(0)

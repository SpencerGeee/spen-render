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
import bmesh
from mathutils import Matrix
h.data.transform(Matrix(((0, 0, 1, 0), (0, -1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1))))  # The scan lies on its tail: stand it up, beak to +X.
bm = bmesh.new(); bm.from_mesh(h.data); print("VERTS", len(bm.verts)); size = max(h.dimensions); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=size * 1e-5); print("JOINED", len(bm.verts)); bm.to_mesh(h.data); bm.free()
n = len(h.data.vertices); P = np.empty(n * 3, "f4"); h.data.vertices.foreach_get("co", P); P = P.reshape(-1, 3); lo, hi = P.min(0), P.max(0); k = .44 / (hi[2] - lo[2]); P = (P - [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]) * k; h.data.vertices.foreach_set("co", P.astype("f4").ravel()); h.data.update()
ca = h.data.color_attributes[0]; print("COLOUR", ca.domain, ca.data_type, n)
def colours():
    q = h.data.color_attributes[0]; C = np.empty(len(q.data) * 4, "f4"); q.data.foreach_get("color", C); return C.reshape(-1, 4)
C = colours(); L = np.empty(len(h.data.loops), "i4"); h.data.loops.foreach_get("vertex_index", L); V = np.zeros((n, 3))
if ca.domain == "CORNER": V[L] = C[:, :3]
else: V = C[:, :3]
z = P[:, 2]; green = (V[:, 1] > V[:, 0] * 1.02); [print("AT", round(t, 2), int(((z >= t) & (z < t + .02)).sum()), "green", round(float(green[(z >= t) & (z < t + .02)].mean() if ((z >= t) & (z < t + .02)).any() else 0), 2), "rgb", V[(z >= t) & (z < t + .02)].mean(0).round(2) if ((z >= t) & (z < t + .02)).any() else "") for t in np.arange(0, .44, .02)]
off = (z < .05) | (green & (z < .2)); bm = bmesh.new(); bm.from_mesh(h.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(off)[0]], context="VERTS")
seen, big = set(), []
for v in bm.verts:
    if v in seen: continue
    isle, todo = [v], [v]; seen.add(v)
    while todo:
        for e in todo.pop().link_edges:
            for w in e.verts:
                if w not in seen: seen.add(w); isle.append(w); todo.append(w)
    big.append(isle)
big.sort(key=len, reverse=True); print("ISLES", [len(x) for x in big[:8]], len(big)); bmesh.ops.delete(bm, geom=[v for x in big[1:] if len(x) < len(big[0]) * .004 for v in x], context="VERTS"); bm.to_mesh(h.data); bm.free()
# The scan's colours were stored already brightened: bring them back.
q = h.data.color_attributes[0]; C = colours(); C[:, :3] = np.clip(C[:, :3], 0, 1) ** 2.2; q.data.foreach_set("color", C.ravel()); h.data.update()
m = h.data.materials[0]; m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .72 if "Principled BSDF" in m.node_tree.nodes else .7
def thin(faces, name):
    m = h.modifiers.new("d", "DECIMATE"); m.ratio = min(1, faces / len(h.data.polygons)); bpy.ops.object.modifier_apply(modifier="d"); [setattr(p, "use_smooth", True) for p in h.data.polygons]; bpy.ops.export_scene.gltf(filepath=str(O / f"{name}.glb"), export_format="GLB", use_selection=True, export_image_format="JPEG", export_image_quality=88, export_vertex_color="ACTIVE"); print(name, len(h.data.polygons))
s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.samples = 24; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = 560, 560; s.view_settings.view_transform = "AgX"
w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.7, .8, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .7
su = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); su.data.energy = 4; su.rotation_euler = (.9, .2, .6); s.collection.objects.link(su); cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 70; cam.data.clip_start = .01
def pic(name):
    for i in range(4):
        a = i * math.pi / 2; c = Vector((0, 0, .21)); cam.location = c + Vector((math.sin(a), -math.cos(a), .25)) * 1.25; cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler(); s.render.filepath = str(O / f"{name}-{i}.png"); bpy.ops.render.render(write_still=True)
thin(60000, "hen-hi"); pic("hi"); thin(8000, "hen-lo"); pic("lo")
from PIL import Image
W = Image.new("RGB", (2240, 1120)); [W.paste(Image.open(O / f"{n}-{i}.png").convert("RGB"), (560 * i, 560 * j)) for j, n in enumerate(("hi", "lo")) for i in range(4)]; W.save(O / "hen.png")
import os
os._exit(0)

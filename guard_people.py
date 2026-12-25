"""Rocketbox people (Microsoft, MIT licence) as small GLB files with idle, walk and phone movements.
python guard_people.py NAME   -> out/NAME.glb and out/NAME.png (three poses)"""
import bpy, bmesh, math, os, re, subprocess, sys, time, urllib.request, urllib.parse
from pathlib import Path
from PIL import Image, ImageFilter
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from guard_cast import CAST
RAW = "https://raw.githubusercontent.com/microsoft/Microsoft-Rocketbox/HEAD/"
ROOT = Path(__file__).parent; C = ROOT / "cache/rb"; O = ROOT / "out"; O.mkdir(exist_ok=True)
name = sys.argv[1]; who = CAST[name]
def fetch(u, f):
    for i in range(9):
        try: t = f.with_suffix(".part"); urllib.request.urlretrieve(u, t); t.rename(f); return
        except Exception as e: print("again", e); time.sleep(4 + i * 6)
    raise SystemExit("could not fetch " + u)
def grab(p):
    f = C / p.replace(" ", "_")
    if not f.exists(): f.parent.mkdir(parents=True, exist_ok=True); fetch(RAW + urllib.parse.quote(p), f)
    return f
paths = (ROOT / "guard_rocketbox.txt").read_text(encoding="utf8").split()
from mathutils import Matrix, Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
def load(f):
    before, acts = set(bpy.data.objects), set(bpy.data.actions); bpy.ops.import_scene.fbx(filepath=str(f), use_anim=True, automatic_bone_orientation=False)
    return [o for o in bpy.data.objects if o not in before], [a for a in bpy.data.actions if a not in acts]
tex = {}
def avatar(av):
    tex.update({p.split("/")[-1].rsplit(".", 1)[0].lower(): p for p in paths if f"/{av}/Textures/" in p}); objs, junk = load(grab(next(p for p in paths if p.endswith(f"/{av}/Export/{av}.fbx"))))
    for a in junk: bpy.data.actions.remove(a)
    return next(o for o in objs if o.type == "ARMATURE"), [o for o in objs if o.type == "MESH"]
part = lambda m: m.name.split(".")[0].lower().split("_", 1)[1]
def strip(o, test):
    """Leave out the faces whose part name passes the test."""
    bm = bmesh.new(); bm.from_mesh(o.data); bad = [f for f in bm.faces if test(part(o.material_slots[f.material_index].material))]; bmesh.ops.delete(bm, geom=bad, context="FACES"); bm.to_mesh(o.data); bm.free()
arm, mesh = avatar(who["avatar"]); arm.data.pose_position = "POSE"; drop = who.get("drop", ())
def bare(o):
    """Take the old head off but leave the cap: the cap is its own loose piece above the brow."""
    bm = bmesh.new(); bm.from_mesh(o.data); left = {f for f in bm.faces if part(o.material_slots[f.material_index].material) == "head"}; W = o.matrix_world; off = []
    while left:
        f = left.pop(); isle, todo = [f], [f]
        while todo:
            for e in todo.pop().edges:
                for q in e.link_faces:
                    if q in left: left.discard(q); isle.append(q); todo.append(q)
        z = [(W @ v.co).z for q in isle for v in q.verts]; x = [(W @ v.co).x for q in isle for v in q.verts]; cap = min(z) > who.get("cap", 9) and max(x) - min(x) > .12; print("ISLE", len(isle), round(min(z), 3), round(max(z), 3), round(max(x) - min(x), 3), "cap" if cap else "")
        if not cap: off += isle
    bmesh.ops.delete(bm, geom=off, context="FACES"); bm.to_mesh(o.data); bm.free()
def smooth_cap(o):
    """The cap is made of few flat pieces: cut them finer and round them off."""
    bm = bmesh.new(); bm.from_mesh(o.data); W = o.matrix_world; e = [e for e in bm.edges if min((W @ v.co).z for v in e.verts) > who["cap"] and any(part(o.material_slots[f.material_index].material) == "head" for f in e.link_faces)]; print("CAP EDGES", len(e)); bmesh.ops.subdivide_edges(bm, edges=e, cuts=2, smooth=1., use_grid_fill=True, use_smooth_even=True); bm.to_mesh(o.data); bm.free()
    for p in o.data.polygons: p.use_smooth = True
fine = who.get("fine", 1)
for o in mesh:
    strip(o, lambda p: p in drop)
    if who.get("head"): bare(o)
    if who.get("round"): smooth_cap(o)
if who.get("head"):
    a2, m2 = avatar(who["head"]); h = "Bip01 Head"; d = arm.matrix_world @ arm.data.bones[h].head_local - a2.matrix_world @ a2.data.bones[h].head_local; print("HEAD MOVES", d[:])
    for o in m2:
        strip(o, lambda p: p != "head"); W = o.matrix_world.copy(); o.parent = None; o.matrix_world = Matrix.Translation(d) @ W; bpy.context.view_layer.update(); o.data.transform(mesh[0].matrix_world.inverted() @ o.matrix_world); o.matrix_world = mesh[0].matrix_world
        for x in o.modifiers:
            if x.type == "ARMATURE": x.object = arm
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in m2 + mesh]; bpy.context.view_layer.objects.active = mesh[0]; bpy.ops.object.join(); bpy.data.objects.remove(a2)
bpy.context.view_layer.objects.active = mesh[0]; bpy.ops.object.select_all(action="DESELECT"); mesh[0].select_set(True); bpy.ops.object.material_slot_remove_unused()
print("PARTS", [s.material.name for s in mesh[0].material_slots], "TEXTURES", sorted(k for k in tex if "color" in k))
def skin(im):
    """Turn the light skin in a picture into deep brown skin, and leave cloth alone."""
    v = np.asarray(im.convert("RGB"), float) / 255; r, g, b = v[..., 0], v[..., 1], v[..., 2]; hi, lo = v.max(-1), v.min(-1); s = (hi - lo) / (hi + 1e-6); step = lambda x, a, c: np.clip((x - a) / (c - a), 0, 1); k = step(r - g, .03, .08) * step(g - b, -.02, .02) * step(s, .16, .26) * step(hi, .3, .42)
    k = np.asarray(Image.fromarray((k * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.2)), float) / 255; mean = (v * k[..., None]).sum((0, 1)) / (k.sum() + 1e-6); print("SKIN", mean.round(2), round(float(k.mean()), 3)); new = np.array([.40, .265, .20]) * (np.clip(v, .01, 1) / mean) ** 1.15; out = v * (1 - k[..., None]) + np.clip(new, 0, 1) * k[..., None]
    return Image.fromarray((out * 255).astype("uint8"))
def image(key, size, fix=None):
    im = Image.open(grab(tex[key])); im = im.convert("RGBA" if im.mode == "RGBA" and "opacity" in key else "RGB").resize((size, size * im.height // im.width), Image.LANCZOS); im = fix(im) if fix else im
    f = O / "tex" / f"{name}_{key}.png"; f.parent.mkdir(exist_ok=True); im.save(f); return bpy.data.images.load(str(f))
for sl in mesh[0].material_slots:
    m = sl.material; p = part(m); key = m.name.split(".")[0].lower() + "_color"
    if key not in tex: print("NO TEXTURE", key); continue
    size = int((1024 if p in ("body", "head") else 512) * (fine if p == "body" or fine < 1 else 1)); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); b, o = n.new("ShaderNodeBsdfPrincipled"), n.new("ShaderNodeOutputMaterial"); l.new(b.outputs[0], o.inputs[0]); m.name = p
    t = n.new("ShaderNodeTexImage"); t.image = image(key, size, skin if p in who.get("skin", ()) else None); l.new(t.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = {"head": .5, "body": .82, "equipment": .42}.get(p, .6); b.inputs["Metallic"].default_value = 0
    if p == "opacity": l.new(t.outputs[1], b.inputs["Alpha"])
    sk = key.replace("color", "specular")
    if sk in tex and fine >= 1:
        sp = np.asarray(Image.open(grab(tex[sk])).convert("L").resize((size // 2,) * 2, Image.LANCZOS), float) / 255; lum = np.asarray(Image.open(grab(tex[key])).convert("L").resize((size // 2,) * 2, Image.LANCZOS), float) / 255; print("GLOSS", p, sp.mean().round(3)); ro = np.clip(({"head": .72, "body": .92}.get(p, .7)) - sp * .55, .3, 1)
        if p == "head": ro = np.where(lum < .16, np.maximum(ro, .8), ro)
        f = O / "tex" / f"{name}_{p}_gloss.png"; Image.fromarray(np.stack([ro * 0 + 255, ro * 255, ro * 0], -1).astype("uint8")).save(f); q, sep = n.new("ShaderNodeTexImage"), n.new("ShaderNodeSeparateColor"); q.image = bpy.data.images.load(str(f)); q.image.colorspace_settings.name = "Non-Color"; l.new(q.outputs[0], sep.inputs[0]); l.new(sep.outputs[1], b.inputs["Roughness"])
    nk = key.replace("color", "normal")
    if nk in tex and fine >= 1: q, nm = n.new("ShaderNodeTexImage"), n.new("ShaderNodeNormalMap"); q.image = image(nk, 1024 if fine > 1 and p == "body" else size // 2); q.image.colorspace_settings.name = "Non-Color"; l.new(q.outputs[0], nm.inputs["Color"]); l.new(nm.outputs[0], b.inputs["Normal"])
# Movements. The clips stand in another rest pose, so copy where each bone really points, and keep our own bone lengths.
s = bpy.context.scene; s.render.fps = 30; arm.animation_data_create(); keep = []; order = [b.name for b in arm.data.bones]; R = {b.name: b.matrix_local.copy() for b in arm.data.bones}; up = {b.name: b.parent.name if b.parent else None for b in arm.data.bones}
for pb in arm.pose.bones: pb.rotation_mode = "QUATERNION"
for label, clip, length in who["clips"]:
    p = next((p for p in paths if p.endswith(f"/{clip}.max.fbx")), None)
    if not p: print("NO CLIP", clip); continue
    ob, ac = load(grab(p)); src = next(o for o in ob if o.type == "ARMATURE"); f0, f1 = src.animation_data.action.frame_range if src.animation_data and src.animation_data.action else ac[0].frame_range; f1 = min(f1, f0 + length); frames = [f0 + i for i in range(0, int(f1 - f0) + 1, 2)]; pose = []
    for f in frames: s.frame_set(int(f)); G = arm.matrix_world.inverted() @ src.matrix_world; pose.append({b.name: G @ b.matrix for b in src.pose.bones})
    root = order[0]; lost = [n for n in order if n not in pose[0]]; print("CLIP", label, clip, f0, f1, "missing", lost[:6]); a = bpy.data.actions.new(label); a.use_fake_user = True; arm.animation_data.action = a; keep.append(a); n = len(frames) - 1
    p0, p1 = pose[0][root].translation.copy(), pose[-1][root].translation.copy(); go = (p1 - p0) if label == "walk" else Vector((0, 0, 0)); axis = max(range(3), key=lambda i: R["Bip01 Head"].translation[i] if "Bip01 Head" in R else 0); go[axis] = 0; mean = sum((q[root].translation - go * (i / n) for i, q in enumerate(pose)), Vector()) / (n + 1); mean[axis] = 0; print("  STRIDE", (go.length * arm.scale.x), "m in", (f1 - f0) / 30, "s")
    for i, q in enumerate(pose):
        M = {}
        for nme in order:
            pa = up[nme]; rl = R[pa].inverted() @ R[nme] if pa else R[nme]; base = M[pa] @ rl if pa else rl; rot = q[nme].to_quaternion() if nme in q else base.to_quaternion(); loc = base.translation
            if nme == root: loc = q[root].translation - go * (i / n) - mean
            M[nme] = Matrix.LocRotScale(loc, rot, None); bs = base.inverted() @ M[nme]; pb = arm.pose.bones[nme]; pb.rotation_quaternion = bs.to_quaternion(); pb.keyframe_insert("rotation_quaternion", frame=i * 2)
            if nme == root: pb.location = bs.translation; pb.keyframe_insert("location", frame=i * 2)
    for o in ob: bpy.data.objects.remove(o)
    for x in ac: bpy.data.actions.remove(x)
def pose(a, fr):
    arm.animation_data.action = a
    if hasattr(arm.animation_data, "action_slot") and a.slots: arm.animation_data.action_slot = a.slots[0]
    s.frame_set(int(fr))
# Look at three poses, then write the file.
s.render.engine = "CYCLES"; s.cycles.samples = 24; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = 420, 900; s.view_settings.view_transform = "AgX"
w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.7, .8, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .7
su = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); su.data.energy = 4; su.data.angle = .05; su.rotation_euler = (.9, .2, .6); s.collection.objects.link(su); cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 60
shots = []
for i, a in enumerate(keep):
    r = a.frame_range; pose(a, r[0] + (r[1] - r[0]) * .45); dg = bpy.context.evaluated_depsgraph_get(); pts = [o.evaluated_get(dg).matrix_world @ v.co for o in mesh for v in o.evaluated_get(dg).data.vertices]; P = np.array(pts); lo, hi = P.min(0), P.max(0); mid = (lo + hi) / 2; print("BOX", a.name, lo.round(2), hi.round(2))
    ang = [-.5, .5, -.3, .3][i % 4]; cam.location = (mid[0] + math.sin(ang) * 4.6, mid[1] - math.cos(ang) * 4.6, 1.3); cam.rotation_euler = (Vector((mid[0], mid[1], .95)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    s.render.filepath = str(O / f"{name}-{i}.png"); bpy.ops.render.render(write_still=True); shots.append(s.render.filepath)
W = Image.new("RGB", (420 * len(shots), 900)); [W.paste(Image.open(f), (420 * i, 0)) for i, f in enumerate(shots)]; W.save(O / f"{name}.jpg", quality=88); [os.remove(f) for f in shots]
for x in list(arm.animation_data.nla_tracks): arm.animation_data.nla_tracks.remove(x)
arm.animation_data.action = None
for a in keep:
    t = arm.animation_data.nla_tracks.new(); t.name = a.name; st = t.strips.new(a.name, 0, a)
    if hasattr(st, "action_slot") and a.slots: st.action_slot = a.slots[0]
for o in list(bpy.data.objects):
    if o not in mesh and o is not arm: bpy.data.objects.remove(o)
raw = O / f"{name}-raw.glb"; bpy.ops.export_scene.gltf(filepath=str(raw), export_format="GLB", export_animation_mode="NLA_TRACKS", export_image_format="WEBP", export_image_quality=82, export_yup=True, export_skins=True, export_morph=False, export_force_sampling=True, export_frame_step=2, export_optimize_animation_size=True)
print(subprocess.run(["npx", "-y", "gltfpack@0.24", "-i", str(raw), "-o", str(O / f"{name}.glb"), "-cc", "-kn", "-km", "-af", "20", "-at", "14", "-ar", "12"] + (["-si", str(who["thin"])] if "thin" in who else []), capture_output=True, text=True))
print("SIZE", raw.stat().st_size, (O / f"{name}.glb").stat().st_size); raw.unlink()

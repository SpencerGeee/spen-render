"""Shared film kit: free Poly Haven skies and materials, Sculta models, Blender's Cycles for light.
Run a scene:  python scene.py --size 640x360 --spp 32 --frames 0,24,59 --out out/x
"""
import argparse, json, math, os, subprocess, sys, urllib.request
from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).parent
CACHE = ROOT / "cache"
UA = {"User-Agent": "asset-client"}
sys.stdout.reconfigure(line_buffering=True)
R = math.radians


def args():
    p = argparse.ArgumentParser()
    p.add_argument("--size", default="640x360"); p.add_argument("--spp", type=int, default=32)
    p.add_argument("--frames", default="0"); p.add_argument("--out", default="out/test"); p.add_argument("--shot", default="hero")
    return p.parse_args()


def grab(url, name):
    f = CACHE / name
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True); t = f.with_suffix(f.suffix + ".part")
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r, open(t, "wb") as o:
            while b := r.read(1 << 20): o.write(b)
        t.rename(f)
    return str(f)


def files(id):
    return json.load(open(grab(f"https://api.polyhaven.com/files/{id}", f"files/{id}.json"), encoding="utf8"))


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = "CYCLES"
    c = s.cycles; c.device = "CPU"; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.use_adaptive_sampling = True; c.adaptive_threshold = .02
    c.max_bounces = 14; c.transmission_bounces = 14; c.glossy_bounces = 6; c.diffuse_bounces = 4; c.transparent_max_bounces = 12
    c.caustics_refractive = True; c.blur_glossy = .6; c.sample_clamp_indirect = 8
    s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"
    return s


def sky(id, res="2k", strength=1.0, turn=0.0, tint=None):
    w = bpy.data.worlds.new("sky"); bpy.context.scene.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links
    e = n.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(grab(files(id)["hdri"][res]["hdr"]["url"], f"hdri/{id}_{res}.hdr"))
    m, c = n.new("ShaderNodeMapping"), n.new("ShaderNodeTexCoord"); m.inputs["Rotation"].default_value[2] = R(turn)
    l.new(c.outputs["Generated"], m.inputs["Vector"]); l.new(m.outputs[0], e.inputs[0]); b = n["Background"]; out = e.outputs[0]
    if tint:
        x = n.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; l.new(out, x.inputs[6]); x.inputs[7].default_value = (*tint, 1); out = x.outputs[2]
    l.new(out, b.inputs[0]); b.inputs[1].default_value = strength; return b


def mat(name, color=(.8, .8, .8), rough=.5, metal=0.0, **k):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    for a, v in k.items(): b.inputs[a.replace("_", " ")].default_value = v
    return m


def pbr(id, scale=1.0, res="2k", tint=None, rough=None, bump=1.0, metal=0.0):
    """A scanned surface, laid by object position so any shape can wear it."""
    f = files(id); m = bpy.data.materials.new(id); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n["Principled BSDF"]
    c, mp = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale,) * 3; l.new(c.outputs["Object"], mp.inputs[0])

    def img(key, data=True):
        t = n.new("ShaderNodeTexImage"); u = f[key][res]["jpg"]["url"]; t.image = bpy.data.images.load(grab(u, f"tex/{id}_{key}_{res}.jpg")); t.projection = "BOX"; t.projection_blend = .2
        if data: t.image.colorspace_settings.name = "Non-Color"
        l.new(mp.outputs[0], t.inputs[0]); return t.outputs[0]
    col = img("Diffuse", False)
    if tint:
        x = n.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; l.new(col, x.inputs[6]); x.inputs[7].default_value = (*tint, 1); col = x.outputs[2]
    l.new(col, b.inputs["Base Color"]); b.inputs["Metallic"].default_value = metal
    if rough is None: l.new(img("Rough"), b.inputs["Roughness"])
    else: b.inputs["Roughness"].default_value = rough
    if bump:
        nm = n.new("ShaderNodeNormalMap"); nm.inputs[0].default_value = bump; l.new(img("nor_gl"), nm.inputs[1]); l.new(nm.outputs[0], b.inputs["Normal"])
    return m


def asset(id, res="1k"):
    """A scanned Poly Haven model as a collection that can be placed many times."""
    g = files(id)["gltf"][res]["gltf"]; d = f"models/{id}_{res}"; main = grab(g["url"], f"{d}/{id}.gltf")
    for p, x in g["include"].items(): grab(x["url"], f"{d}/{p}")
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=main); c = bpy.data.collections.new(id)
    for o in [o for o in bpy.data.objects if o not in old]:
        for k in list(o.users_collection): k.objects.unlink(o)
        c.objects.link(o)
    return c


def put(col, at, turn=0.0, size=1.0, tilt=0.0):
    o = bpy.data.objects.new(col.name, None); o.instance_type = "COLLECTION"; o.instance_collection = col; o.location = at; o.rotation_euler = (R(tilt), 0, R(turn)); o.scale = (size,) * 3; bpy.context.collection.objects.link(o); return o


def box(x0, y0, z0, x1, y1, z1, material, name="box"):
    """Origin sits at its base, so it can grow upward."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; X, Y, Z = (x1 - x0) / 2, (y1 - y0) / 2, z1 - z0
    v = [(a * X, b * Y, c * Z) for a in (-1, 1) for b in (-1, 1) for c in (0, 1)]; o = mesh(name, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], material, 0); o.location = (cx, cy, z0); return o


def skin(m, color):
    """Keep a scan's relief, replace its colour."""
    b = m.node_tree.nodes["Principled BSDF"]; m.node_tree.links.remove(b.inputs["Base Color"].links[0]); b.inputs["Base Color"].default_value = (*color, 1); return m


def sculta(name, script, material=None, smooth=30):
    """Model in Sculta, bring the result in. Returns the parts by name."""
    exe = os.environ.get("SCULTA", "sculta"); d = CACHE / "sculta"; d.mkdir(parents=True, exist_ok=True); src, out = d / f"{name}.sculta", d / f"{name}.glb"
    if not out.exists() or not src.exists() or src.read_text() != script:
        src.write_text(script); r = subprocess.run([exe, "eval", "--strict", "--scene", "--out", str(out), str(src)], capture_output=True, text=True)
        if r.returncode: src.unlink(); sys.exit(f"{name}: {r.stdout[-900:]}{r.stderr[-900:]}")
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(out)); new = [o for o in bpy.data.objects if o not in old and o.type == "MESH"]
    for o in new:
        if material: o.data.materials.clear(); o.data.materials.append(material)
        if smooth: soft(o, smooth)
    return {o.name.split(".")[0]: o for o in new}


def soft(o, angle=30):
    for p in o.data.polygons: p.use_smooth = True
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=R(angle)); o.select_set(False)


def lathe(name, pts, material, segs=192):
    """Turned shape from (radius, height) points."""
    v, f, n = [], [], len(pts)
    for i in range(segs):
        a = 2 * math.pi * i / segs; v += [(r * math.cos(a), r * math.sin(a), z) for r, z in pts]
    for i in range(segs):
        j = (i + 1) % segs
        for k in range(n - 1): f.append((i * n + k, j * n + k, j * n + k + 1, i * n + k + 1))
    return mesh(name, v, f, material)


def mesh(name, v, f, material=None, smooth=40):
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.validate(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    import bmesh
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-6); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
    if material: me.materials.append(material)
    if smooth: soft(o, smooth)
    return o


def plane(size, material, at=(0, 0, 0)):
    s = size / 2; return mesh("plane", [(at[0] - s, at[1] - s, at[2]), (at[0] + s, at[1] - s, at[2]), (at[0] + s, at[1] + s, at[2]), (at[0] - s, at[1] + s, at[2])], [(0, 1, 2, 3)], material, 0)


def lamp(at, aim, size, power, color=(1, 1, 1), size_y=None, seen=False):
    d = bpy.data.lights.new("lamp", "AREA"); d.energy = power; d.color = color; d.size = size
    if size_y: d.shape = "RECTANGLE"; d.size_y = size_y
    o = bpy.data.objects.new("lamp", d); bpy.context.collection.objects.link(o); look(o, at, aim); o.visible_camera = seen; return o


def halo(at, aim, size, color, power, sharp=1.6):
    """A backdrop that glows from its middle and fades to nothing, so no edge shows through glass."""
    m = bpy.data.materials.new("halo"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear()
    c, g, p, e, t, x, o_ = [n.new("ShaderNode" + k) for k in ("TexCoord", "TexGradient", "Math", "Emission", "BsdfTransparent", "MixShader", "OutputMaterial")]; g.gradient_type = "SPHERICAL"; p.operation = "POWER"; p.inputs[1].default_value = sharp
    e.inputs[0].default_value = (*color, 1); e.inputs[1].default_value = power; l.new(c.outputs["Object"], g.inputs[0]); l.new(g.outputs[1], p.inputs[0]); l.new(p.outputs[0], x.inputs[0]); l.new(t.outputs[0], x.inputs[1]); l.new(e.outputs[0], x.inputs[2]); l.new(x.outputs[0], o_.inputs[0])
    o = mesh("halo", [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [(0, 1, 2, 3)], m, 0); look(o, at, aim); o.scale = (size, size, 1); return o


def look(o, at, aim, roll=0.0):
    o.location = at; q = (Vector(aim) - Vector(at)).to_track_quat("-Z", "Y"); o.rotation_euler = q.to_euler()
    if roll: o.rotation_euler.rotate_axis("Z", R(roll))


def camera(lens=70, fstop=2.8):
    d = bpy.data.cameras.new("cam"); o = bpy.data.objects.new("cam", d); bpy.context.collection.objects.link(o); bpy.context.scene.camera = o
    d.lens = lens; d.dof.use_dof = True; d.dof.aperture_fstop = fstop; d.dof.aperture_blades = 9; d.clip_start = .001; return o


def mix(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b)) if isinstance(a, (tuple, list)) else a + (b - a) * t


def ease(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)


def keys(t, ks):
    """Value at t from [(t, value), ...], eased between them."""
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if t <= b: return mix(x, y, ease((t - a) / (b - a)))
    return ks[-1][1]


def frame(a, cam, at, aim, side, zoom, lens, up=.3):
    """Wide: the subject sits to one side, words on the other. Tall (phones): centred, lower half, words above."""
    w, h = map(int, a.size.split("x")); tall = h > w; cam.data.sensor_fit = "HORIZONTAL"; cam.data.lens = lens * (zoom if tall else 1); cam.data.shift_y = up if tall else 0
    side = Vector((0, 0, 0)) if tall else side; look(cam, Vector(at) + side, Vector(aim) + side)


def still(a, pose, shots):
    """One picture. Each shot: (moment in the film, camera, aim, lens, f-stop, sideways shift). Tall pictures drop the shift and step back."""
    t, at, aim, lens, stop, shift = shots[a.shot]; w, h = map(int, a.size.split("x")); cam = bpy.context.scene.camera; pose(t); at, aim = Vector(at), Vector(aim)
    if h > w: shift = 0; at = aim + (at - aim) * 1.25
    side = (aim - at).cross(Vector((0, 0, 1))).normalized() * shift; cam.data.lens = lens * (1.45 if h > w else 1); cam.data.shift_y = 0; cam.data.sensor_fit = "HORIZONTAL"; look(cam, at + side, aim + side); cam.data.dof.aperture_fstop = stop; cam.data.dof.focus_distance = (aim - at).length
    a.frames = "0"; a.shot += "-tall" if h > w else "-wide"; render(a, lambda _: None, 1)


def render(a, pose, total):
    s = bpy.context.scene; w, h = map(int, a.size.split("x")); s.render.resolution_x, s.render.resolution_y = w, h; s.render.resolution_percentage = 100; s.cycles.samples = a.spp
    s.render.image_settings.file_format = "PNG"; s.render.use_persistent_data = True
    import time
    if h > w and a.shot == "hero": a.shot = "tall"
    for f in (range(total) if a.frames == "all" else map(int, a.frames.split(","))):
        o = Path(a.out).resolve() / f"{a.shot}-{f:03d}.png"
        if a.frames == "all" and o.exists(): continue
        t = time.time(); pose(f / max(1, total - 1)); s.render.filepath = str(o); bpy.ops.render.render(write_still=True); print(f"FRAME {o.name} {time.time() - t:.0f}s", flush=True)
    os._exit(0)  # bpy can crash while closing; the frames are already on disk

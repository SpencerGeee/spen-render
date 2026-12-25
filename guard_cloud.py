"""A sea of clouds seen from above, as one round picture: straight down in the middle, the horizon at the edge.
python guard_cloud.py sky|sun SPP SIZE  ->  out/cloud-KIND.npy. The sun comes from the right, low."""
import math, pathlib, sys
import numpy as np, bpy
from mathutils import Vector
kind, spp, size = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); O = pathlib.Path("out"); O.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = "CYCLES"; c = s.cycles; c.device = "CPU"; c.samples = spp; c.use_denoising = True; c.volume_bounces = 8; c.max_bounces = 8; c.volume_step_rate = .6; c.volume_max_steps = 512
for k in ("volume_biased",):  # newer versions march without steps unless told
    if hasattr(c, k): setattr(c, k, True)
w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = 1. if kind == "sky" else 0.
TOP, R = 95., 6000.
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, TOP / 2 - 60)); o = bpy.context.object; o.scale = (R * 2, R * 2, TOP + 120)
m = bpy.data.materials.new("c"); m.use_nodes = True; t = m.node_tree; N = t.nodes; N.clear(); L = t.links.new
def node(kind, **k):
    n = N.new("ShaderNode" + kind)
    for a, b in k.items(): setattr(n, a, b)
    return n
def math2(op, a, b, clamp=False):
    n = node("Math", operation=op, use_clamp=clamp)
    for i, v in enumerate((a, b)):
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: L(v, n.inputs[i])
    return n.outputs[0]
geo = node("NewGeometry").outputs["Position"]; sep = node("SeparateXYZ"); L(geo, sep.inputs[0])
warp = node("TexNoise"); warp.inputs["Scale"].default_value = .006; warp.inputs["Detail"].default_value = 2; L(geo, warp.inputs["Vector"]); wv = node("VectorMath", operation="MULTIPLY_ADD"); L(warp.outputs["Color"], wv.inputs[0]); wv.inputs[1].default_value = (90, 90, 40); L(geo, wv.inputs[2])
def puff(scale, up=1., smooth=.35):
    v = node("TexVoronoi", feature="SMOOTH_F1"); v.inputs["Scale"].default_value = scale; v.inputs["Smoothness"].default_value = smooth; L(wv.outputs[0], v.inputs["Vector"]); d = math2("MULTIPLY", v.outputs["Distance"], 1.25); return math2("SUBTRACT", 1., math2("MULTIPLY", d, d))
big = node("TexNoise"); big.inputs["Scale"].default_value = .0022; big.inputs["Detail"].default_value = 1; L(geo, big.inputs["Vector"])
h = math2("MULTIPLY", math2("SUBTRACT", big.outputs["Fac"], .5), 150.)
for sc, am in ((.0085, 52.), (.021, 24.), (.055, 10.), (.14, 3.6)): h = math2("ADD", h, math2("MULTIPLY", puff(sc), am))
den = math2("MULTIPLY", math2("SUBTRACT", math2("SUBTRACT", h, 42.), sep.outputs["Z"]), .16, True)
v = node("VolumePrincipled"); v.inputs["Color"].default_value = (.985, .988, .992, 1); v.inputs["Anisotropy"].default_value = .25; L(math2("MULTIPLY", den, .14), v.inputs["Density"]); out = node("OutputMaterial"); L(v.outputs[0], out.inputs["Volume"]); o.data.materials.append(m)
if hasattr(m, "volume_intersection_method"): m.volume_intersection_method = "FAST"
if kind == "sun": l = bpy.data.lights.new("s", "SUN"); l.energy = math.pi; l.angle = .03; q = bpy.data.objects.new("s", l); s.collection.objects.link(q); q.rotation_euler = Vector((1., -.18, math.tan(math.radians(17)))).to_track_quat("Z", "Y").to_euler()
cd = bpy.data.cameras.new("c"); cd.type = "PANO"; cam = bpy.data.objects.new("c", cd); s.collection.objects.link(cam); s.camera = cam; cam.location = (0, 0, 400); cd.clip_end = 20000
host = cd if hasattr(cd, "panorama_type") else cd.cycles; host.panorama_type = "FISHEYE_EQUIDISTANT"; host.fisheye_fov = math.pi
s.render.resolution_x = s.render.resolution_y = size; s.render.image_settings.file_format = "OPEN_EXR"; s.view_settings.view_transform = "Standard"; s.render.filepath = str((O / "c.exr").resolve()); bpy.ops.render.render(write_still=True)
im = bpy.data.images.load(s.render.filepath); a = np.empty(size * size * 4, "f"); im.pixels.foreach_get(a); a = a.reshape(size, size, 4)[::-1, :, :3].mean(-1); np.save(O / f"cloud-{kind}.npy", a.astype("f2")); (O / "c.exr").unlink()
from PIL import Image
Image.fromarray((np.clip(a / np.percentile(a, 99), 0, 1) ** .45 * 255).astype("uint8")).resize((1024, 1024)).save(O / f"cloud-{kind}.jpg"); print("ok", a.mean(), np.percentile(a, [1, 50, 99]))

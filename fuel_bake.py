"""Bakes light for a model: "L_" meshes into one picture (second UV set), "V_" meshes per vertex. --shot day_sky | day_sun | night. --frames "a,b" is only a seed.
Every value is stored as sqrt(v / 4). Vertex values fill a 1024-wide picture in mesh-name order; vpos.png repeats the positions as a check of the order."""
import bpy, numpy as np, math, os
from mathutils import Vector
from kit import args, reset
A = args(); os.makedirs(A.out, exist_ok=True); s = reset(); s.cycles.use_denoising = False; s.cycles.use_adaptive_sampling = False; s.cycles.samples = A.spp; s.cycles.seed = int(A.frames.split(",")[0]); s.cycles.diffuse_bounces = 5; s.cycles.max_bounces = 6; s.cycles.sample_clamp_indirect = 6; s.cycles.caustics_refractive = False
SIZE = int(A.size.split("x")[0]); D = "fuel_assets/"; TAG = f"{A.shot}-{s.cycles.seed}"
bpy.ops.import_scene.gltf(filepath=os.path.abspath(D + "station.glb"), merge_vertices=False)
TINT = dict(V_earth=(.24, .1, .06), V_soil=(.2, .1, .06), L_concrete=(.36, .33, .29), L_chamber=(.36, .34, .3), L_gravel=(.32, .23, .15), L_gravelcut=(.3, .2, .12), L_asphalt=(.12, .12, .13), L_ground=(.24, .13, .08), V_slab=(.4, .37, .32), V_stone=(.3, .27, .23), L_roof=(.6, .6, .6), L_plaster=(.95, .95, .95))
meshes = sorted([o for o in bpy.data.objects if o.type == "MESH"], key=lambda o: o.name); hide = [o for o in meshes if o.name.startswith("V_glass")]
for o in hide: bpy.data.objects.remove(o, do_unlink=True)
meshes = [o for o in meshes if o not in hide]; night = A.shot == "night"
img = bpy.data.images.new("light", SIZE, SIZE, float_buffer=True, alpha=False); img.colorspace_settings.name = "Non-Color"
for o in meshes:
    me = o.data; m = bpy.data.materials.new(o.name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); out = t.nodes.new("ShaderNodeOutputMaterial"); b = t.nodes.new("ShaderNodeBsdfDiffuse"); c = t.nodes.new("ShaderNodeVertexColor"); c.layer_name = me.color_attributes[0].name; x = t.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; x.inputs[7].default_value = (*TINT.get(o.name, (.9, .9, .9)), 1); t.links.new(c.outputs[0], x.inputs[6]); t.links.new(x.outputs[2], b.inputs[0]); t.links.new(b.outputs[0], out.inputs[0])
    n = t.nodes.new("ShaderNodeTexImage"); n.image = img; t.nodes.active = n; me.materials.clear(); me.materials.append(m)
    if o.name[0] == "L": me.uv_layers.active_index = 1; me.uv_layers[1].active_render = True
    a = me.color_attributes.new("bake", "FLOAT_COLOR", "POINT"); me.color_attributes.active_color = a
# Sky: the same picture the page uses, turned the same way.
w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0, 0, 0, 1)
if A.shot == "day_sky":
    p = bpy.data.images.load(os.path.abspath(D + "sky-day.webp")); p.colorspace_settings.name = "Non-Color"; pw, ph = p.size; src = np.array(p.pixels[:], np.float32).reshape(ph, pw, 4)[::-1, :, :3]; src = src * src * 4
    W, H = 1024, 512; u, v = np.meshgrid((np.arange(W) + .5) / W, (np.arange(H) + .5) / H); el = (v - .5) * math.pi; az = (u - .5) * 2 * math.pi; dx, dy = -np.cos(el) * np.cos(az), np.cos(el) * np.sin(az)
    # Blender (x, y, z) is the page's (x, z, -y).
    su = ((np.arctan2(-dy, dx) + 2.0) / (2 * math.pi) + .5) % 1; sv = np.clip((np.degrees(el) + 5.6) / 95.6, .004, .996); px = src[np.clip(((1 - sv) * ph).astype(int), 0, ph - 1), (su * pw).astype(int) % pw]; px[el < 0] = (.3, .2, .15)
    e = bpy.data.images.new("sky", W, H, float_buffer=True); e.colorspace_settings.name = "Non-Color"; e.pixels[:] = np.dstack([px, np.ones((H, W), np.float32)]).astype(np.float32).ravel(); e.update(); n = w.node_tree.nodes.new("ShaderNodeTexEnvironment"); n.image = e; w.node_tree.links.new(n.outputs[0], bg.inputs[0])
if A.shot == "day_sun":
    el, az = .66, 2.565; d = Vector((math.cos(az) * math.cos(el), -math.sin(az) * math.cos(el), math.sin(el))); l = bpy.data.lights.new("sun", "SUN"); l.energy = 4.6; l.color = (1, .79, .55); l.angle = .01; o = bpy.data.objects.new("sun", l); o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); s.collection.objects.link(o)
if night or A.shot == "day_sky":
    def area(x, y, z, w_, h_, watts, col, face=(0, 0, -1), spread=math.pi):
        l = bpy.data.lights.new("a", "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y, l.energy, l.color, l.spread = w_, h_, watts, col, spread; o = bpy.data.objects.new("a", l); o.location = (x, -z, y); o.rotation_euler = Vector(face).to_track_quat("-Z", "Y").to_euler(); s.collection.objects.link(o)
    WARM, WHITE = (1, .74, .45), (1, .86, .68)
    # The lamps in the tank rooms and the shop burn all day.
    for x, y, L in ((-5.5, -5.3, 10.5), (10.4, -5.3, 8.4)): area(x, y + 2.8, 5.75, L, .12, 150, WARM); area(x, y + 2.8, 1, L, .2, 60, WARM)
    for x in (13.8, 16.3, 18.8, 21.3): area(x, 3.1, -8.6, 1.4, .3, 70, WHITE)
if night:
    for x in (-5.5, -1.2, 4.2, 8.5):
        for z in (-2.7, 2.7): area(x, 5.02, -5.2 + z, 1.36, .58, 210, WHITE)
    for i in range(8): area(-33 + i * 9.4, 7.0, -17.2, .5, .2, 260, WARM)
    area(17.4, 3.1, -5.5, 8.6, .15, 70, WARM)
    area(14.8, 5.2, 4.75, 3, 4.6, 26, (1, .42, .4), (0, -1, 0)); area(1.5, 5, -.4, 17, .06, 40, WARM)
    for z0, z1 in ((-26.6, -26.6),):
        for x in (-23.5, -5, 14.5, 33.2): area(x, 2.7, z0, 4.5, .1, 40, WARM)
def bake(objs, target, direct):
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active = objs[0]; bk = s.render.bake; bk.use_pass_direct, bk.use_pass_indirect, bk.use_pass_color, bk.margin, bk.margin_type, bk.target = direct, True, False, 6, "EXTEND", target
    bpy.ops.object.bake(type="DIFFUSE", use_clear=True)
def save(name, a):
    h, w_, _ = a.shape; i = bpy.data.images.new(name, w_, h, alpha=False); i.colorspace_settings.name = "Non-Color"; i.pixels[:] = np.dstack([a[::-1], np.ones((h, w_), np.float32)]).astype(np.float32).ravel(); i.filepath_raw = os.path.abspath(f"{A.out}/{name}.png"); i.file_format = "PNG"; i.save()
def rows(a): n = len(a); h = -(-n // 1024); o = np.zeros((h * 1024, 3), np.float32); o[:n] = a; return o.reshape(h, 1024, 3)
V, L = [o for o in meshes if o.name[0] == "V"], [o for o in meshes if o.name[0] == "L"]; direct = A.shot != "day_sun"
bake(V, "VERTEX_COLORS", direct); val, pos = [], []
for o in V:
    n = len(o.data.vertices); a = np.empty(n * 4, np.float32); o.data.color_attributes["bake"].data.foreach_get("color", a); val.append(a.reshape(-1, 4)[:, :3]); q = np.empty(n * 3, np.float32); o.data.vertices.foreach_get("co", q); pos.append(q.reshape(-1, 3)); print("VERT", o.name, n)
save(f"v-{TAG}", rows(np.sqrt(np.clip(np.concatenate(val) / 4, 0, 1)))); save(f"vpos-{TAG}", rows(np.concatenate(pos) / 100 + .5))
if SIZE > 8:
    bake(L, "IMAGE_TEXTURES", direct); a = np.array(img.pixels[:], np.float32).reshape(SIZE, SIZE, 4)[::-1, :, :3]; save(f"l-{TAG}", np.sqrt(np.clip(a / 4, 0, 1))); print("MEAN", a.mean((0, 1)), "MAX", a.max())

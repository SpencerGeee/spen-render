"""Light for the round city.  python guard_bake.py sky|lamps ground|points [samples]
sky = an even white sky with every bounce; lamps = every street and shop light at night. The page mixes them by the hour."""
import bpy, math, sys, time
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from guard_city import city
kind, what = sys.argv[1:3]; spp = int(sys.argv[3]) if len(sys.argv) > 3 else 256; OUT = Path("out"); OUT.mkdir(exist_ok=True); t0 = time.time()
HALF, SIZE = 46.4, 2048
g, k = city(); G, C = g.done(), k.done(); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = spp; s.cycles.use_denoising = False; s.cycles.diffuse_bounces = 4; s.cycles.max_bounces = 5; s.cycles.sample_clamp_indirect = 4; s.cycles.use_adaptive_sampling = False; s.cycles.caustics_reflective = False
yz = lambda p: np.c_[p[:, 0], -p[:, 2], p[:, 1]]
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def mesh(name, P, tri, col=None, mat=None):
    m = bpy.data.meshes.new(name); m.vertices.add(len(P)); m.vertices.foreach_set("co", yz(P).astype("f").ravel()); n = len(tri); m.loops.add(n * 3); m.loops.foreach_set("vertex_index", tri.astype("i").ravel()); m.polygons.add(n); m.polygons.foreach_set("loop_start", np.arange(n, dtype="i") * 3); m.update(calc_edges=True)
    if col is not None: a = m.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.c_[col, np.ones(len(col))].astype("f").ravel())
    o = bpy.data.objects.new(name, m); s.collection.objects.link(o); o.data.materials.append(mat); return o


def material(name, attr=True, value=.8, rough=.8):
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = next((x for x in n if x.type == "BSDF_PRINCIPLED"), None)
    if not b: b, o = n.new("ShaderNodeBsdfPrincipled"), n.new("ShaderNodeOutputMaterial"); l.new(b.outputs[0], o.inputs[0])
    b.inputs["Roughness"].default_value = rough; b.inputs["Base Color"].default_value = (value,) * 3 + (1,)
    if attr: c = n.new("ShaderNodeVertexColor"); c.layer_name = "Col"; l.new(c.outputs[0], b.inputs["Base Color"])
    return m


solid = material("solid"); dark = material("glass", False, .05, .1); leaf = material("leaf", False, .07)
for nm, d in (("ground", G), ("city", C)): mesh(nm, d["P"], d["I"], lin(d["A"][:, :3] / 255), solid)
W = np.concatenate([w[0] for w in k.wins]); mesh("wins", W, (np.arange(len(k.wins))[:, None] * 4 + [0, 1, 2, 0, 2, 3]).reshape(-1, 3), None, dark)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1); ico = bpy.context.object.data; bpy.data.objects.remove(bpy.context.object); ico.materials.append(leaf)


def ball(x, y, z, r, h):
    o = bpy.data.objects.new("leaf", ico); o.location = (x, -z, y); o.scale = (r, r, h); s.collection.objects.link(o)


for x, y, z, _, q in k.pins["tree"]:
    for a in range(5): t = a * 1.256; ball(x + math.sin(t) * 1.15 * q, y + (3.6 + .5 * (a % 2)) * q, z + math.cos(t) * 1.15 * q, .95 * q, .85 * q)
    ball(x, y + 4.7 * q, z, 1.1 * q, .8 * q)
for x, y, z, _, q in k.pins["palm"]: ball(x, y + 6.4 * q, z, 1.3 * q, .5 * q)
for x, y, z, _, q in k.pins["bush"]: ball(x, y + .3 * q, z, .5 * q, .4 * q)
w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; n = w.node_tree.nodes; bg = next((x for x in n if x.type == "BACKGROUND"), None)
if not bg: bg, o = n.new("ShaderNodeBackground"), n.new("ShaderNodeOutputWorld"); w.node_tree.links.new(bg.outputs[0], o.inputs[0])
bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = 1. if kind == "sky" else 0.
if kind == "lamps":
    for i, (x, y, z, p, c, size, down, spread) in enumerate(k.lights):
        L = bpy.data.lights.new(f"l{i}", "SPOT" if down else "POINT"); L.energy = p; L.color = lin(np.array([(c >> 16) & 255, (c >> 8) & 255, c & 255]) / 255); L.shadow_soft_size = size
        if down: L.spot_size = math.radians(spread); L.spot_blend = 1.
        o = bpy.data.objects.new(f"l{i}", L); o.location = (x, -z, y - .06); s.collection.objects.link(o)
white = material("white", False); nt = white.node_tree


def bake(o, target):
    for a in ("visible_camera", "visible_diffuse", "visible_glossy", "visible_transmission", "visible_shadow", "visible_volume_scatter"): setattr(o, a, False)
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, target=target, margin=6)


print("ready", round(time.time() - t0))
if what == "ground":
    n = 1100; q = np.linspace(-HALF, HALF, n); X, Z = np.meshgrid(q, q); r = np.hypot(X, Z); a = np.arctan2(X, Z); away = np.abs(r * np.sin((a % (math.pi / 2)) - math.pi / 4))
    Y = np.where((r < 8.4) | (r > 37.3), .2, np.where((r > 11.6) & (r < 29.15) & (away > 2.7), .186, .0)) + .008; P = np.c_[X.ravel(), Y.ravel(), Z.ravel()]; i = np.arange(n * n).reshape(n, n)
    a, b, c, d = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel(); tri = np.r_[np.c_[a, b, c], np.c_[a, c, d]]; o = mesh("bake", P, tri, None, white)
    uv = o.data.uv_layers.new(name="uv"); v = tri.ravel(); uv.data.foreach_set("uv", np.c_[(P[v, 0] + HALF) / (2 * HALF), (P[v, 2] + HALF) / (2 * HALF)].astype("f").ravel()); im = bpy.data.images.new("b", SIZE, SIZE, float_buffer=True)
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = im; nt.nodes.active = t; bake(o, "IMAGE_TEXTURES"); px = np.empty(SIZE * SIZE * 4, "f"); im.pixels.foreach_get(px); px = px.reshape(SIZE, SIZE, 4)[..., :3]; np.save(OUT / f"{kind}-ground.npy", px.astype("float16")); print("ground mean", px.mean((0, 1)), "p95", np.percentile(px, 95, (0, 1)))
else:
    S, N = C["S"], C["N"]; wc = np.array([w[0].mean(0) + w[1] * .12 for w in k.wins]); wn = np.array([w[1] for w in k.wins]); S, N = np.r_[S, wc], np.r_[N, wn]
    up = np.where(np.abs(N[:, 1:2]) > .9, [[1., 0, 0]], [[0, 1., 0]]); T = np.cross(up, N); T /= np.linalg.norm(T, axis=1)[:, None]; B = np.cross(N, T); e = .004
    P = np.stack([S + T * e, S - T * e * .5 + B * e * .87, S - T * e * .5 - B * e * .87], 1).reshape(-1, 3); o = mesh("bake", P, np.arange(len(P)).reshape(-1, 3), None, white)
    at = o.data.color_attributes.new("Bake", "FLOAT_COLOR", "CORNER"); o.data.color_attributes.active_color = at; bake(o, "VERTEX_COLORS"); px = np.empty(len(P) * 4, "f"); o.data.color_attributes["Bake"].data.foreach_get("color", px)
    v = px.reshape(-1, 3, 4)[..., :3].mean(1); np.save(OUT / f"{kind}-points.npy", v.astype("float16")); print("points", v.shape, "mean", v.mean(0), "p95", np.percentile(v, 95, 0), "zero", float((v.sum(1) < 1e-3).mean()))
print("DONE", kind, what, round(time.time() - t0), "s")

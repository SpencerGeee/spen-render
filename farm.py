"""Spenfarm's film: one morning to lamp time on a layer farm in Ghana. One world, one camera, six resting places and the moves between them.
python farm.py --shot film --size 1280x720 --spp 40 --frames 0,1,2 --out out
Frames 0..1000: each stage i has a resting loop (LOOP frames) then a move (MOVE frames) to the next. 24 a second. 1 unit = 1 m."""
import random
from kit import *
LOOP, MOVE, N = 60, 48, 6; TOTAL = N * LOOP + (N - 1) * MOVE
a = args(); s = reset(); s.view_settings.look = "AgX - Medium High Contrast"; s.cycles.max_bounces = 7; s.cycles.transparent_max_bounces = 10; s.cycles.adaptive_threshold = .035; rnd = random.Random(7)
s.render.use_motion_blur = True; s.render.motion_blur_shutter = .45

# ---------- Light. Two skies, one for dawn and day, one for dusk, mixed by the hour.
w = bpy.data.worlds.new("sky"); s.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links; co, mp = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping"); l.new(co.outputs["Generated"], mp.inputs[0]); mp.inputs["Rotation"].default_value[2] = R(0)
def dome(id):
    e = n.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(grab(files(id)["hdri"]["4k"]["hdr"]["url"], f"hdri/{id}_4k.hdr")); l.new(mp.outputs[0], e.inputs[0]); return e.outputs[0]
blend = n.new("ShaderNodeMix"); blend.data_type = "RGBA"; l.new(dome("qwantani_sunrise_puresky"), blend.inputs[6]); l.new(dome("qwantani_dusk_2_puresky"), blend.inputs[7]); tint = n.new("ShaderNodeMix"); tint.data_type = "RGBA"; tint.blend_type = "MULTIPLY"; tint.inputs[0].default_value = 1; l.new(blend.outputs[2], tint.inputs[6]); l.new(tint.outputs[2], n["Background"].inputs[0]); bg = n["Background"]
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); bpy.context.collection.objects.link(sun); sun.data.angle = .02

# ---------- Surfaces
earth, litter, wall, roof, rust, post, conc = pbr("red_laterite_soil_stones", .22, "2k", (1, .74, .46)), pbr("wood_chips", .9, "2k", (2.6, 2.0, 1.35)), pbr("white_plaster_rough_01", .5, "2k", (1, .97, .9)), pbr("corrugated_iron", .45, "2k", (.8, .82, .84), None, .8), pbr("rusty_corrugated_iron", .45, "2k"), pbr("weathered_planks", .8, "2k", (1, .86, .7)), pbr("dirty_concrete", .4, "2k", (.82, .8, .77))
def plastic(name, c): return mat(name, c, .32, 0, Subsurface_Weight=.12, Coat_Weight=.15)
red, blue, yellow = plastic("red", (.62, .02, .02)), plastic("blue", (.02, .12, .5)), plastic("yellow", (.85, .5, .03)); steel = mat("steel", (.55, .56, .58), .3, 1); pulp = mat("pulp", (.36, .33, .31), .95)
def shellmat(c):
    m = mat("shell", c, .42, 0, Subsurface_Weight=.25, Subsurface_Radius=(.012, .006, .004)); nn, ll = m.node_tree.nodes, m.node_tree.links; b = nn["Principled BSDF"]; t, r, o, x, h = nn.new("ShaderNodeTexNoise"), nn.new("ShaderNodeValToRGB"), nn.new("ShaderNodeObjectInfo"), nn.new("ShaderNodeMix"), nn.new("ShaderNodeHueSaturation")
    t.inputs["Scale"].default_value = 240; r.color_ramp.elements[0].position = .33; r.color_ramp.elements[1].position = .42; x.data_type = "RGBA"; ll.new(t.outputs[0], r.inputs[0]); ll.new(r.outputs[0], x.inputs[0]); x.inputs[6].default_value = (c[0] * .6, c[1] * .5, c[2] * .45, 1); x.inputs[7].default_value = (*c, 1); ll.new(x.outputs[2], h.inputs["Color"])
    k = nn.new("ShaderNodeMapRange"); k.inputs[3].default_value = .72; k.inputs[4].default_value = 1.18; ll.new(o.outputs["Random"], k.inputs[0]); ll.new(k.outputs[0], h.inputs["Value"]); ll.new(h.outputs[0], b.inputs["Base Color"]); return m
brown = shellmat((.50, .21, .10))
glow = mat("bulb", (0, 0, 0), .5, 0, Emission_Color=(1, .58, .24, 1), Emission_Strength=0)
net = mat("net", (.55, .56, .58), .4, .9); nn, ll = net.node_tree.nodes, net.node_tree.links; tc, sp = nn.new("ShaderNodeTexCoord"), nn.new("ShaderNodeSeparateXYZ"); ll.new(tc.outputs["Object"], sp.inputs[0]); last = None
for ax in (0, 2):
    q = [nn.new("ShaderNodeMath") for _ in range(3)]; q[0].operation = "MULTIPLY"; q[0].inputs[1].default_value = 26; q[1].operation = "FRACT"; q[2].operation = "LESS_THAN"; q[2].inputs[1].default_value = .07; ll.new(sp.outputs[ax], q[0].inputs[0]); ll.new(q[0].outputs[0], q[1].inputs[0]); ll.new(q[1].outputs[0], q[2].inputs[0])
    if last: mx = nn.new("ShaderNodeMath"); mx.operation = "MAXIMUM"; ll.new(last, mx.inputs[0]); ll.new(q[2].outputs[0], mx.inputs[1]); ll.new(mx.outputs[0], nn["Principled BSDF"].inputs["Alpha"])
    last = q[2].outputs[0]

def slope(x0, x1, y0, z0, y1, z1, m, t=.05): return mesh("slope", [(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1), (x0, y0, z0 - t), (x1, y0, z0 - t), (x1, y1, z1 - t), (x0, y1, z1 - t)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], m, 0)
def group(name, obs):
    c = bpy.data.collections.new(name)
    for o in obs:
        for u in list(o.users_collection): u.objects.unlink(o)
        c.objects.link(o)
    return c
def ball(r, m, at): bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=at, segments=24, ring_count=14); o = bpy.context.object; o.data.materials.append(m); soft(o); return o
def rod(p, q, r, m):
    p, q = Vector(p), Vector(q); bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=(q - p).length, location=(p + q) / 2, vertices=12); o = bpy.context.object; o.rotation_euler = (q - p).to_track_quat("Z", "Y").to_euler(); o.data.materials.append(m); soft(o); return o

# ---------- Ground with soft swells, a worn yard, grass beyond it.
def rise(x, y): d = max(0, abs(y - 4) - 16) * .035 + max(0, abs(x - 16) - 34) * .03; return .05 * math.sin(x * .31) * math.cos(y * .27) * min(1, d * 6) + d * d * .8
G = 130; gv = [(-90 + i * 210 / G, -70 + j * 210 / G) for i in range(G + 1) for j in range(G + 1)]; mesh("ground", [(x, y, rise(x, y) - .02) for x, y in gv], [(i * (G + 1) + j, (i + 1) * (G + 1) + j, (i + 1) * (G + 1) + j + 1, i * (G + 1) + j + 1) for i in range(G) for j in range(G)], earth, 60)

# ---------- A house: low wall, posts, netting, iron roof with a raised ridge. Long side faces -Y. The camera goes in at the near end.
bulbs = []
def house(x0, y0, L, W, full=False):
    H, E, T = .75, 2.55, 4.25; x1, y1 = x0 + L, y0 + W; ym = y0 + W / 2; box(x0, y0, -.05, x1, y1, .03, conc)
    for y in (y0, y1 - .15): box(x0, y, 0, x1, y + .15, H, wall)
    box(x1 - .15, y0, 0, x1, y1, E, wall); door = 1.5
    for q in ((y0, ym - door), (ym + door, y1)): box(x0 - .004, q[0] - .004, 0, x0 + .15, q[1] + .004, H + .004, wall)
    k = int(L / 3)
    for i in range(k + 1):
        x = x0 + .09 + (L - .18) * i / k
        for y in (y0 + .075, y1 - .075): box(x - .055, y - .055, H - .01, x + .055, y + .055, E, post)
        for sg in (-1, 1): rod((x, ym + sg * W / 2, E), (x, ym, T - .12), .045, post)
        rod((x, y0, E), (x, y1, E), .04, post)
    for y in (y0 + .075, y1 - .075): o = mesh("net", [(x0, y, H), (x1, y, H), (x1, y, E), (x0, y, E)], [(0, 1, 2, 3)], net, 0)
    ov = .85; dz = (T - E) / (W / 2) * ov
    slope(x0 - .7, x1 + .7, y0 - ov, E - dz, ym - .3, T - .14, roof); slope(x0 - .7, x1 + .7, ym + .3, T - .14, y1 + ov, E - dz, roof); slope(x0 - .7, x1 + .7, ym - .62, T + .1, ym, T + .34, rust); slope(x0 - .7, x1 + .7, ym, T + .34, ym + .62, T + .1, rust)
    # Litter with real lumps
    if full:
        A, B = 160, 46; mesh("litter", [(x0 + .16 + (L - .32) * i / A, y0 + .16 + (W - .32) * j / B, .09 + rnd.uniform(-.012, .012) + .018 * math.sin(i * .7) * math.cos(j * .9)) for i in range(A + 1) for j in range(B + 1)], [(i * (B + 1) + j, (i + 1) * (B + 1) + j, (i + 1) * (B + 1) + j + 1, i * (B + 1) + j + 1) for i in range(A) for j in range(B)], litter, 60)
    else: box(x0 + .16, y0 + .16, .03, x1 - .16, y1 - .16, .09, litter)
    for i in range(int(L / 4)):
        x = x0 + 2.4 + i * 4
        for y in (ym - W * .24, ym + W * .24):
            rod((x, y, 2.16), (x, y, E), .006, steel); bulbs.append(ball(.045, glow, (x, y, 2.1)))
            d = bpy.data.lights.new("bulb", "POINT"); d.color = (1, .62, .3); d.shadow_soft_size = .06; o = bpy.data.objects.new("bulb", d); o.location = (x, y, 2.0); bpy.context.collection.objects.link(o); LAMPS.append(o)
LAMPS = []
house(0, 0, 32, 9, True); house(6, 17, 30, 9); house(44, 1, 26, 8.500)

feeder = group("feeder", [lathe("pan", [(0, .0), (.2, 0), (.215, .06), (.2, .065), (.19, .02), (.09, .03)], red, 48), lathe("tub", [(.09, .035), (.115, .05), (.12, .34), (.125, .345), (.112, .35), (.105, .06)], steel, 48), rod((0, 0, .34), (0, 0, 2.4), .005, steel), lathe("feed", [(.1, .035), (.195, .045)], pbr("sandy_gravel", 6, "1k", (1, .82, .5)), 48)])
drinker = group("drinker", [lathe("dish", [(0, 0), (.17, 0), (.185, .045), (.175, .05), (.16, .015), (.1, .02)], red, 48), lathe("jar", [(.1, .02), (.115, .05), (.12, .26), (.07, .33), (0, .34)], mat("jar", (.9, .93, .95), .25, 0, Transmission_Weight=.55, Subsurface_Weight=.1), 48), rod((0, 0, .33), (0, 0, 2.4), .005, steel)])
FEED = []
for i in range(10):
    for y in (2.0, 7.0):
        x = 1.9 + i * 3.1; p = (x, y + rnd.uniform(-.1, .1), .24); put(feeder if (i + int(y)) % 2 else drinker, p); FEED.append(p)
# Nest boxes along the back wall, straw inside.
for i in range(14):
    x = 9.4 + i * 1.5; box(x, 8.3, .55, x + .04, 8.8, 1.05, post)
box(9.4, 8.3, .52, 30.4, 8.8, .56, post); box(9.4, 8.3, 1.05, 30.4, 8.8, 1.09, post); box(9.4, 8.28, .52, 30.4, 8.31, .66, post)

# ---------- Hens. One scan, eight held poses worked out once, and a rhythm for each bird.
bpy.ops.import_scene.gltf(filepath=str(ROOT / "farm_assets/hen-hi.glb")); hen = next(o for o in bpy.context.selected_objects if o.type == "MESH"); hen.parent = None; hen.rotation_euler = (0, 0, 0); hm = hen.data.materials[0]; hn, hl = hm.node_tree.nodes, hm.node_tree.links; hb = next(x for x in hn if x.type == "BSDF_PRINCIPLED")
import numpy as np
me = hen.data; V0 = np.empty(len(me.vertices) * 3, "f4"); me.vertices.foreach_get("co", V0); V0 = V0.reshape(-1, 3)
if V0[:, 2].max() - V0[:, 2].min() < V0[:, 1].max() - V0[:, 1].min(): V0 = np.stack([V0[:, 0], -V0[:, 2], V0[:, 1]], 1)
print("HEN", V0.min(0), V0.max(0)); FOOT = .085
src = hb.inputs["Base Color"].links[0].from_socket if hb.inputs["Base Color"].links else None
if not src: at = hn.new("ShaderNodeVertexColor"); at.layer_name = me.color_attributes[0].name; src = at.outputs[0]
hs, inf, mr = hn.new("ShaderNodeHueSaturation"), hn.new("ShaderNodeObjectInfo"), hn.new("ShaderNodeMapRange"); mr.inputs[3].default_value = .7; mr.inputs[4].default_value = 1.35; hs.inputs["Saturation"].default_value = .86; hl.new(inf.outputs["Random"], mr.inputs[0]); hl.new(mr.outputs[0], hs.inputs["Value"]); sr, lo, cb = hn.new("ShaderNodeSeparateColor"), hn.new("ShaderNodeMath"), hn.new("ShaderNodeCombineColor"); mu = hn.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = .56; lo.operation = "MINIMUM"; hl.new(src, sr.inputs[0]); hl.new(sr.outputs[0], cb.inputs[0]); hl.new(sr.outputs[0], mu.inputs[0]); hl.new(mu.outputs[0], lo.inputs[0]); hl.new(sr.outputs[1], lo.inputs[1]); hl.new(lo.outputs[0], cb.inputs[1]); hl.new(sr.outputs[2], cb.inputs[2]); hl.new(cb.outputs[0], hs.inputs["Color"]); hl.new(hs.outputs[0], hb.inputs["Base Color"]); hb.inputs["Roughness"].default_value = .68; hb.inputs["Metallic"].default_value = 0
nz, bp = hn.new("ShaderNodeTexNoise"), hn.new("ShaderNodeBump"); nz.inputs["Scale"].default_value = 130; bp.inputs["Strength"].default_value = .35; bp.inputs["Distance"].default_value = .004; hl.new(nz.outputs[0], bp.inputs["Height"]); hl.new(bp.outputs[0], hb.inputs["Normal"])
def smooth(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def bird(peck, turn, lean):
    """Neck and head follow; the feet stay. peck 0..1 brings the beak to the feed, turn looks aside, lean tips the body."""
    P = V0.copy(); z = P[:, 2]; x = P[:, 0]; hip = np.array([0, 0, .17])
    k = smooth((z - .12) / .1) * lean; Q = P - hip; c, d = np.cos(k), np.sin(k); P = np.stack([Q[:, 0] * c + Q[:, 2] * d, Q[:, 1], -Q[:, 0] * d + Q[:, 2] * c], 1) + hip
    piv = np.array([.05, 0, .255]); g = smooth(((x - .03) * .75 + (z - .27) * .9) / .13); k = g * peck * 1.75; Q = P - piv; c, d = np.cos(k), np.sin(k); P = np.stack([Q[:, 0] * c + Q[:, 2] * d, Q[:, 1], -Q[:, 0] * d + Q[:, 2] * c], 1) + piv
    k = g * turn; Q = P - piv; c, d = np.cos(k), np.sin(k); return np.stack([Q[:, 0] * c - Q[:, 1] * d, Q[:, 0] * d + Q[:, 1] * c, Q[:, 2]], 1) + piv
STEP = 14; POSES = {}
def pose_mesh(kind, i):
    key = (kind, i)
    if key not in POSES:
        t = i / STEP; e = ease(t); P = bird(*{"peck": (e, 0, .3 * e), "look": (0, -.75 * e, 0), "back": (0, .75 * e, 0)}[kind]); m = me.copy(); m.vertices.foreach_set("co", P.astype("f4").ravel()); m.update(); POSES[key] = m
    return POSES[key]
def rhythm(seed):
    """A loop of LOOP frames: (first frame, kind) for each movement, so the resting films join up."""
    q = random.Random(seed); out, f = [], q.randint(0, 9)
    while f < LOOP - 22: k = q.choice(["peck", "peck", "peck", "look", "back"]); h = q.randint(2, 7) if k == "peck" else q.randint(7, 14); out.append((f, k, h)); f += 10 + h + q.randint(1, 14)
    return out
def at_frame(r, f):
    for f0, k, h in r:
        d = f - f0
        if 0 <= d <= 10 + h: u = d / 5 if d < 5 else 1 if d <= 5 + h else 1 - (d - 5 - h) / 5; return (k, round(max(0, u) * STEP))
    return ("peck", 0)
HENS, spots = [], []
def add_hen(x, y, z, turn=None, size=None):
    o = bpy.data.objects.new("hen", me); bpy.context.collection.objects.link(o); size = size or rnd.uniform(.9, 1.06); o.scale = (size, size * rnd.choice((-1, 1)), size); o.location = (x, y, z - FOOT * size); o.rotation_euler = (0, 0, R(turn if turn is not None else rnd.uniform(0, 360))); HENS.append((o, rhythm(len(HENS)), rnd.randint(0, LOOP - 1)))
def free(x, y, r): return all((x - p) ** 2 + (y - q) ** 2 > r * r for p, q in spots)
CLEAR = [(-.5, 4.5, 1.0), (3.4, 4.6, .75), (6.6, 4.4, .75), (9.6, 4.5, .9)]
def ok(x, y): return all((x - p) ** 2 + (y - q) ** 2 > r * r for p, q, r in CLEAR)
for fx, fy, _ in FEED:
    for j in range(rnd.randint(4, 7)):
        g = rnd.uniform(0, 360); d = rnd.uniform(.42, .52); x, y = fx + math.cos(R(g)) * d, fy + math.sin(R(g)) * d
        if free(x, y, .3) and .5 < y < 8.2 and ok(x, y): spots.append((x, y)); add_hen(x, y, .1, g + 180 + rnd.uniform(-14, 14))
for _ in range(2600):
    x, y = rnd.uniform(.5, 31), rnd.uniform(.5, 8.1)
    if len(spots) < 330 and free(x, y, .36) and ok(x, y): spots.append((x, y)); add_hen(x, y, .1)
for _ in range(400):
    x, y = rnd.uniform(-7, 22), rnd.uniform(-6.5, -1.4)
    if len(HENS) < 352 and free(x, y, .8) and not (-9 < x < 1.2 and y < -2): spots.append((x, y)); add_hen(x, y, rise(x, y) + .01)
for _ in range(120): add_hen(rnd.uniform(6.5, 35), rnd.uniform(17.6, 24), .1) if _ < 70 else add_hen(rnd.uniform(45, 69), rnd.uniform(1.6, 8), .1)

# ---------- The egg store at the near end: table, trays, crates, scale.
def egg(m, seg=28, ring=18):
    v = [];
    for j in range(ring + 1):
        t = math.pi * j / ring; r = .0222 * math.sin(t) * (1 + .16 * math.cos(t) * -1); v.append((r, -.0285 * math.cos(t)))
    return lathe("egg", v, m, seg)
eg = egg(brown).data; bpy.data.objects.remove(bpy.data.objects["egg"])
def tray_mesh():
    U, K = 6 * 9, 5 * 9; v = [((i / U * 6 - .5) * .05, (j / K * 5 - .5) * .05, .022 * (.5 - .25 * (math.cos(i / U * 12 * math.pi) + math.cos(j / K * 10 * math.pi)))) for i in range(U + 1) for j in range(K + 1)]; o = mesh("tray", v, [(i * (K + 1) + j, (i + 1) * (K + 1) + j, (i + 1) * (K + 1) + j + 1, i * (K + 1) + j + 1) for i in range(U) for j in range(K)], pulp, 60); m = o.modifiers.new("t", "SOLIDIFY"); m.thickness = .003; return o
tr = tray_mesh(); trays = group("tray", [tr])
def tray(x, y, z, turn=0, fill=30, eggs=True):
    c, d = math.cos(R(turn)), math.sin(R(turn)); put(trays, (x, y, z), turn)
    for i in range(6):
        for j in range(5):
            if not eggs or i * 5 + j >= fill: continue
            o = bpy.data.objects.new("e", eg); bpy.context.collection.objects.link(o); u, v = i * .05, j * .05; o.location = (x + u * c - v * d, y + u * d + v * c, z + .031); o.rotation_euler = (R(rnd.uniform(-9, 9)), R(rnd.uniform(-9, 9)), rnd.uniform(0, 6))
def stack(x, y, z, k, turn=0, top=30):
    for i in range(k):
        put(trays, (x, y, z + i * .046), turn)
        if i == k - 1: tray(x, y, z + i * .046, turn, top)
        else:
            c, d = math.cos(R(turn)), math.sin(R(turn))
            for e_ in [(i_, j_) for i_ in range(6) for j_ in range(5) if i_ in (0, 5) or j_ in (0, 4)]:
                o = bpy.data.objects.new("e", eg); bpy.context.collection.objects.link(o); u, v = e_[0] * .05, e_[1] * .05; o.location = (x + u * c - v * d, y + u * d + v * c, z + i * .046 + .031)
SX, SY = -12, 1.2  # the store stands across the yard, open to the front
box(SX - 3.2, SY, -.05, SX + 3.2, SY + 4, .06, conc)
for q in ((SX - 3.2, SY + 3.85, SX + 3.2, SY + 4), (SX - 3.2, SY, SX - 3.05, SY + 4), (SX + 3.05, SY, SX + 3.2, SY + 4)): box(q[0], q[1], 0, q[2], q[3], 2.7, wall)
for x in (SX - 3.1, SX, SX + 3.1): box(x - .06, SY - .02, .06, x + .06, SY + .1, 2.7, post)
slope(SX - 3.7, SX + 3.7, SY - 1.1, 2.62, SY + 4.5, 3.3, roof); table = .86
for i in range(5): box(SX - 1.9, SY + .55 + i * .17, table - .04, SX + 1.9, SY + .71 + i * .17, table, post)
for x in (SX - 1.8, SX + 1.72):
    for y in (SY + .6, SY + 1.3): box(x, y, .06, x + .08, y + .08, table - .04, post)
tray(SX - .5, SY + .66, table + .004, 4); tray(SX - .12, SY + .7, table + .004, -3, 17); stack(SX - 1.2, SY + .72, table + .004, 5, 2); stack(SX - 1.62, SY + .7, table + .004, 7, -4); stack(SX + 1.0, SY + .74, table + .004, 9, 3); stack(SX + 1.42, SY + .72, table + .004, 6, -2)
for i in range(6): stack(SX - 2.9 + i * .42, SY + 3.35, .07, rnd.randint(14, 24), rnd.uniform(-3, 3))
for x, y, k in ((SX + 2.3, SY + 3.1, "plastic_crate_01"), (SX + 2.35, SY + 2.45, "plastic_crate_02")): put(asset(k), (x, y, .06), rnd.uniform(-8, 8), 1)
basket = asset("wicker_basket_01"); put(basket, (SX + .52, SY + 1.0, table), 20, .8)
sl = lamp((SX, SY + 1.6, 2.45), (SX, SY + 1.3, 0), .5, 0, (1, .66, .36)); bulbs.append(ball(.05, glow, (SX, SY + 1.4, 2.35)))

# ---------- Around the yard
trees = [asset("island_tree_01"), asset("island_tree_02"), asset("island_tree_03"), asset("jacaranda_tree")]; bush = [asset("shrub_01"), asset("shrub_02"), asset("shrub_04")]; tuftc = [asset("grass_medium_01"), asset("grass_medium_02")]
for m in {m for c in trees + bush for o in c.all_objects for m in getattr(o.data, "materials", []) if m and m.use_nodes}:  # leaves let light through
    b = next((x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"), None)
    if b and b.inputs["Base Color"].links: h = m.node_tree.nodes.new("ShaderNodeHueSaturation"); h.inputs["Value"].default_value = 2.1; h.inputs["Saturation"].default_value = 1.08; m.node_tree.links.new(b.inputs["Base Color"].links[0].from_socket, h.inputs["Color"]); m.node_tree.links.new(h.outputs[0], b.inputs["Base Color"])
for x, y, k, z in ((-19, 9, 3, 1.3), (52, 13, 0, 1.4), (-5.5, 12.500, 1, 1.15), (41, 14, 2, 1.3), (-24, -4, 1, 1.2), (-3, 33, 0, 1.0), (22, 38, 3, 1.2)): put(trees[k], (x, y, rise(x, y) - .05), rnd.uniform(0, 360), z)
for _ in range(110):
    x, y = rnd.uniform(-85, 115), rnd.uniform(34, 125)
    put(rnd.choice(trees), (x, y, rise(x, y) - .1), rnd.uniform(0, 360), rnd.uniform(1.1, 2.1))
for _ in range(26):
    x, y = rnd.choice((rnd.uniform(-64, -34), rnd.uniform(84, 110))), rnd.uniform(4, 34); put(rnd.choice(trees), (x, y, rise(x, y) - .1), rnd.uniform(0, 360), rnd.uniform(1, 1.7))
def grassy(x, y): return not (-17 < x < 72 and -1.2 < y < 11) and not (5 < x < 37 and 15.500 < y < 27.5) and (y < -7.5 or y > 11.5 or x < -18) and not abs(y + 3.6 - x * .05) < 1.5
for _ in range(5200):
    x, y = rnd.gauss(6, 22), rnd.gauss(-2, 17)
    if grassy(x, y): put(rnd.choice(tuftc), (x, y, rise(x, y) - .02), rnd.uniform(0, 360), rnd.uniform(.7, 1.5))
for _ in range(46):
    x, y = rnd.uniform(-34, 70), rnd.choice((rnd.uniform(-24, -9), rnd.uniform(12, 15.5), rnd.uniform(28, 34))); put(rnd.choice(bush), (x, y, rise(x, y) - .03), rnd.uniform(0, 360), rnd.uniform(.8, 1.4))
tank = lathe("tank", [(0, 0), (.82, 0), (.86, .1), (.86, 1.5), (.64, 1.82), (.28, 1.95), (.28, 2.06), (0, 2.06)], mat("poly", (.02, .02, .024), .42), 64); tank.location = (-4.5, 10.4, 2.4)
for x in (-5.3, -3.7):
    for y in (9.6, 11.2): box(x - .06, y - .06, 0, x + .06, y + .06, 2.4, conc)
box(-5.5, 9.4, 2.3, -3.5, 11.4, 2.4, conc)

# ---------- People, each on their own clip.
def person(name, at, turn, clip, start=0, speed=1.0):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(ROOT / f"farm_assets/{name}-raw.glb")); new = [o for o in bpy.data.objects if o not in old]; arm = next(o for o in new if o.type == "ARMATURE"); hold = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(hold)
    for o in new:
        if o.parent is None: o.parent = hold
    hold.location = at; hold.rotation_euler = (0, 0, R(turn)); ad = arm.animation_data
    for t in list(ad.nla_tracks):
        if clip not in t.name.lower() and clip not in " ".join(x.name.lower() for x in t.strips): ad.nla_tracks.remove(t)
        else:
            t.mute = False
            for x in t.strips: PEOPLE.append((x, start, speed)); LEN = x.frame_end - x.frame_start; print("CLIP", name, t.name, LEN); x.use_animated_time = True; x.extrapolation = "HOLD"
    ad.action = None; return hold
PEOPLE = []
att = person("attendant", (3.4, 4.6, .1), -118, "phone", 110); keep = person("keeper", (SX + .1, SY + 1.95, .06), 0, "note", 20); buy = person("buyer", (SX + 1.3, SY - .55, 0), 158, "talk", 10); walker = person("attendant", (0, 0, 0), 0, "walk")
hand = next(o for o in bpy.data.objects if o.type == "ARMATURE" and o.parent is att); slab = box(-.037, -.004, -.075, .037, .004, .075, mat("phone", (.01, .01, .012), .2, 0, Coat_Weight=1)); scr = box(-.034, -.0052, -.07, .034, -.0045, .07, mat("screen", (0, 0, 0), .2, 0, Emission_Color=(.75, .85, 1, 1), Emission_Strength=2.2)); scr.parent = slab; scr.location = (0, -.0048, .005)
def phone_in():
    """The phone lies in the hand and faces the eyes."""
    bpy.context.view_layer.update(); M = hand.matrix_world; q = {k: M @ hand.pose.bones[k].tail for k in ("Bip01 R Hand", "Bip01 Head")}; up = (q["Bip01 Head"] - q["Bip01 R Hand"]).normalized(); slab.location = q["Bip01 R Hand"] + up * .035; slab.rotation_euler = up.to_track_quat("-Y", "Z").to_euler()

# ---------- The camera: at, aim, lens (wide), f-stop, hour. One line through the farm.
STOPS = [
    dict(at=(-9.5, -8.6, 1.75), aim=(7, 2.6, 2.15), lens=30, stop=7, hour=0.0, tall=((-8, -9.6, 1.7), (3.2, 2.0, 2.9), 25)),
    dict(at=(.6, 3.35, 1.5), aim=(5.3, 5.0, 1.12), lens=27, stop=3.2, hour=.16, tall=((.3, 3.2, 1.5), (4.2, 4.9, 1.5), 24)),
    dict(at=(6.5, 4.35, .52), aim=(9.4, 6.4, .3), lens=36, stop=2.4, hour=.3, tall=((6.4, 4.3, .62), (8.6, 6.0, .52), 27)),
    dict(at=(SX - .75, SY - .12, 1.32), aim=(SX + .02, SY + .86, table + .03), lens=42, stop=3.4, hour=.45, tall=((SX - .62, SY - .22, 1.42), (SX - .16, SY + .8, table + .16), 32)),
    dict(at=(SX - 3.7, SY - 4.0, 1.6), aim=(SX + .7, SY + .9, 1.12), lens=36, stop=4, hour=.66, tall=((SX - 2.2, SY - 4.6, 1.55), (SX + .55, SY + .8, 1.5), 28)),
    dict(at=(-13.5, -13.5, 3.4), aim=(9, 5, 2.2), lens=31, stop=8, hour=1.0, tall=((-9.5, -14.500, 3.2), (6, 4.2, 4.0), 25))]
# Between two stops the way bends through these points, so it goes through doors, not walls.
VIA = [[(-3.2, .2, 1.7), (-1.0, 4.2, 1.6)], [(3.0, 3.2, 1.15)], [(3.3, 2.8, 1.35), (-1.2, 4.2, 1.65), (-6.5, -1.4, 1.75), (SX + .6, SY - 3.3, 1.65), (SX - 1.35, SY - 1.7, 1.5)], [(SX - 2.0, SY - 1.9, 1.5)], [(SX - 4.5, SY - 8, 2.4)]]
def path(i, u):
    """Point u of the way along move i, at an even pace on a curve through its points."""
    P = [Vector(X["at"]) for X in (STOPS[i],)] + [Vector(v) for v in VIA[i]] + [Vector(STOPS[i + 1]["at"])]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; pts = []
    for k in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[k - 1:k + 3]
        for j in range(24): t = j / 24; pts.append(.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    pts.append(P[-2]); d = [0]
    for p, q in zip(pts, pts[1:]): d.append(d[-1] + (q - p).length)
    g = u * d[-1]; k = next((k for k in range(len(d) - 1) if d[k + 1] >= g), len(d) - 2); return pts[k].lerp(pts[k + 1], (g - d[k]) / max(1e-6, d[k + 1] - d[k]))
W_, H_ = map(int, a.size.split("x")); TALL = H_ > W_; cam = camera(30, 5); bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"; s.render.motion_blur_shutter = .5; cam.data.sensor_fit = "HORIZONTAL"
if TALL:
    for X in STOPS: X["at"], X["aim"], X["lens"] = X["tall"]
def where(f):
    """Frame of the film -> (stage, how far along the move to the next, frame inside the loop)."""
    i, r = divmod(f, LOOP + MOVE); return (i, 0.0, r) if r < LOOP else (i, ease((r - LOOP + 1) / (MOVE + 1)), r - LOOP)
def shot(f):
    i, u, r = where(f); A = STOPS[i]
    if not u: at, aim, lens, stop, hour = Vector(A["at"]), Vector(A["aim"]), A["lens"], A["stop"], A["hour"]; g = 2 * math.pi * r / LOOP; right = (aim - at).cross(Vector((0, 0, 1))).normalized(); far = (aim - at).length; at = at + right * math.sin(g) * .004 * far + Vector((0, 0, math.sin(g * 2) * .0016 * far))
    else: B = STOPS[i + 1]; at = path(i, u); lead = ease(min(1, u * 1.12)); aim = Vector(A["aim"]).lerp(Vector(B["aim"]), lead); lens, stop, hour = mix(A["lens"], B["lens"], u), mix(A["stop"], B["stop"], u), mix(A["hour"], B["hour"], u)
    if u and i == 2:  # back out of the door with the flock still in view, then turn to the store
        mid = Vector((15, 4.6, 1.25)); aim = Vector(A["aim"]).lerp(mid, ease(min(1, u / .3))); to = (Vector((SX + .2, SY + 1.5, 1.45)).lerp(Vector(B["aim"]), ease(max(0, min(1, (u - .66) / .32)))) - at).normalized(); far = (aim - at).length; k = ease(max(0, min(1, (u - .3) / .4))); aim = at + (aim - at).normalized().slerp(to, k) * mix(far, (Vector(B["aim"]) - at).length, k)
    if u and i == 0:  # look where you are going in the middle of a long way
        ahead = path(i, min(1, u + .16)); k = math.sin(math.pi * u) ** 2 * .85; far = (aim - at).length; dirn = (aim - at).normalized().lerp((ahead - at + Vector((0, 0, -.06))).normalized() if (ahead - at).length > .01 else (aim - at).normalized(), k); aim = at + dirn.normalized() * max(1.5, far)
    return at, aim, lens, stop, hour
def set_frame(f):
    f = int(f); i, u, r = where(f); at, aim, lens, stop, hour = shot(f)
    cam.data.lens = lens; cam.data.shift_y = -.05 if TALL else 0; side = (aim - at).cross(Vector((0, 0, 1))).normalized(); cam.data.shift_x = 0 if TALL else -.13; look(cam, at, aim); cam.data.dof.aperture_fstop = stop; cam.data.dof.focus_distance = (aim - at).length
    # Real camera blur on the moves: the shutter sees where the camera was and where it goes.
    cam.animation_data_clear(); s.render.use_motion_blur = u > 0
    if u:
        last = None
        for k, g in ((0, f - 1), (1, f), (2, f + 1)):
            p = shot(max(0, min(TOTAL - 1, g))); look(cam, p[0], p[1]); e = cam.rotation_euler.copy()
            if last: e.make_compatible(last); cam.rotation_euler = e
            last = e; cam.keyframe_insert("location", frame=k); cam.keyframe_insert("rotation_euler", frame=k)
        s.frame_set(1)
    # The hour: low gold sun at the start, high and clear by the store, gone at lamp time.
    dusk = ease((hour - .7) / .3); day = ease(hour / .3) * (1 - ease((hour - .55) / .35)); el = keys(hour, [(0, 13), (.16, 24), (.3, 22), (.45, 30), (.66, 20), (.9, 6), (1, 2)]); az = keys(hour, [(0, 58), (.3, 22), (.45, -20), (.66, -34), (1, -62)])
    sun.rotation_euler = (R(90 - el), 0, R(az)); sun.data.energy = keys(hour, [(0, 5.2), (.3, 6.5), (.5, 6), (.75, 4.6), (.92, .4), (1, .05)]); sun.data.color = mix(mix((1, .62, .32), (1, .93, .82), day), (1, .45, .2), dusk)
    blend.inputs[0].default_value = dusk; bg.inputs[1].default_value = mix(mix(.75, 1.0, day), .5, dusk); mp.inputs["Rotation"].default_value[2] = R(mix(200, 150, hour)); s.view_settings.exposure = keys(hour, [(0, 1.35), (.16, 2.7), (.3, 2.6), (.45, 1.15), (.66, 1.55), (.85, 1.5), (1, 2.1)]); tint.inputs[7].default_value = (*mix((1.25, .93, .68), (1, 1, 1), ease(hour / .3)), 1)
    on = ease((hour - .78) / .14); glow.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 60 * on; sl.data.energy = 90 * on
    for o in LAMPS: o.data.energy = 26 * on; o.hide_render = on <= 0
    lf = r if not u else r % LOOP
    for o, rh, off in HENS:
        k = pose_mesh(*at_frame(rh, (lf + off) % LOOP))
        if o.data is not k: o.data = k
    for x, start, speed in PEOPLE:
        g = lf / LOOP; L_ = x.action_frame_end - x.action_frame_start; back = start + (1 - math.cos(2 * math.pi * g)) * .5 * 40; x.strip_time = x.action_frame_start + min(L_, back) if "walk" not in x.name.lower() else x.action_frame_start + (f * 1.25) % L_
    phone_in()
    # One person crosses the yard at dawn and again at dusk.
    if i == 0: walker.location = (6.2 + lf * .045 - 1.3, -2.6, 0); walker.rotation_euler = (0, 0, R(90)); walker.scale = (1, 1, 1)
    elif i == 5 or (i == 4 and u > .5): walker.location = (-1.2 + (lf if i == 5 else 0) * .045, -2.0, 0); walker.rotation_euler = (0, 0, R(90)); walker.scale = (1, 1, 1)
    else: walker.location = (0, 0, -50)
s.render.fps = 24
if a.shot == "stops": a.frames = ",".join(str(i * (LOOP + MOVE)) for i in map(int, a.frames.split(",")))
a.shot = ("t" if TALL else "w"); s.frame_set(1); render(a, lambda t: set_frame(round(t * (TOTAL - 1))), TOTAL)

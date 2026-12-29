"""Spenfleet's film: one trotro, one day. The first photo at five, the road, the fuel stop, the money counted at the owner's gate, and the town at eight in the evening.
	python trotro.py --shot stops --size 640x360 --spp 24 --frames 0,1,2 --out out     (--shot film takes frame numbers)
Same clock as the other films: LOOP frames of rest, MOVE frames to the next stage. The town, its shop, gate and station come from town.py; the van from trotro_van.py.
Hours pass while the camera moves, so the sky, the sun and the lamps are set again for every frame."""
from kit import *
import random, re
from trotro_van import van, glow, wire, WR
LOOP, MOVE, N = 60, 48, 6; TOTAL = N * LOOP + (N - 1) * MOVE
a = args(); W, H = map(int, a.size.split("x")); TALL = H > W
src = (ROOT / "town.py").read_text(encoding="utf8"); src = src[:src.index("# ---------- Light: the last of the sun")].replace("clear = [", "clear = [(-52, road(-52) - 9, 13), (18, road(18) - 6, 10), ").replace("mesh(\"hills\"", "HILLS = mesh(\"hills\"")
T = dict(__name__="town", __file__=str(ROOT / "town.py")); exec(compile(src, "town.py", "exec"), T); s, G, road = T["s"], T["G"], T["road"]; SHOP, GATE, STN = T["SHOP"], T["GATE"], T["STN"]; person, PEOPLE = T["person"], T["F"]["PEOPLE"]
bpy.context.view_layer.update()

# ---------- The van and its way through the town. Heading comes from the line it drives.
def floor(x, y):
    """How high the ground is here, looked up before the van and its people arrive."""
    hit, at, *_ = s.ray_cast(DG, Vector((x, y, 4)), Vector((0, 0, -1))); return at.z if hit and at.z < .9 else .03
DG = bpy.context.evaluated_depsgraph_get()
V = lambda x, dy: Vector((x, road(x) + dy, 0))
# The tarmac runs from .35 to 5.95 north of road(x): 1.7 is the middle of the lane going east, 4.55 the one coming back.
WAY = [[V(-54, 1.55), V(-54, 1.55)], [V(-54, 1.55), V(-30, 1.75), V(-6, 1.75), V(14, 1.55)], [V(14, 1.55), V(46, 1.75), V(78, 1.75), Vector((STN.x - 12.5, STN.y - 2.6, 0)), Vector((STN.x - 7, STN.y + 5.8, 0)), Vector((STN.x + 2.9, STN.y + 7.6, 0))],
       [Vector((STN.x + 2.9, STN.y + 7.6, 0)), Vector((STN.x + 8.4, STN.y + 7.2, 0)), Vector((STN.x + 11.2, STN.y + 3.4, 0)), Vector((STN.x + 9.8, STN.y - 1.0, 0)), V(STN.x + 4.6, 4.5), V(88, 4.6), V(74, 4.6), Vector((GATE.x - 8.6, GATE.y - 3.25, 0))], [Vector((GATE.x - 8.6, GATE.y - 3.25, 0))] * 2]
HEAD = [5.7, 5.7, 5.7, 0, 185.7, 185.7]
def line(P):
    P = [Vector(p) for p in P]; ext = [P[0] * 2 - P[1], *P, P[-1] * 2 - P[-2]]; out = []
    for j in range(len(P) - 1):
        p0, p1, p2, p3 = ext[j:j + 4]; out += [.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3) for t in (k / 24 for k in range(24))]
    return out + [P[-1]]
def along(P, u):
    f = line(P); run = [0.0]
    for p, q in zip(f, f[1:]): run.append(run[-1] + (q - p).length)
    want = u * run[-1]; j = next((j for j in range(1, len(run)) if run[j] >= want), len(run) - 1); return f[j - 1].lerp(f[j], (want - run[j - 1]) / max(1e-6, run[j] - run[j - 1])), run[-1]
def ease(x): x = max(0.0, min(1.0, x)); return x * x * x * (x * (x * 6 - 15) + 10)
def where(f): i, r = divmod(f, LOOP + MOVE); return (i, 0.0, r) if r < LOOP else (i, ease((r - LOOP + 1) / (MOVE + 1)), r - LOOP)
HIGH = []
for P in WAY:
    z = []
    for k in range(121):
        p, L_ = along(P, k / 120); q = along(P, min(1, k / 120 + .01))[0] - along(P, max(0, k / 120 - .01))[0]; h = math.atan2(q.y, q.x) if q.length > 1e-4 else R(5.7) if P is not WAY[-1] else R(185.7); c, d = math.cos(h), math.sin(h); z.append(sum(floor(p.x + x * c - y * d, p.y + x * d + y * c) for x in (-1.72, 1.78) for y in (-.87, .87)) / 4)
    HIGH.append([sum(z[max(0, k - 3):k + 4]) / len(z[max(0, k - 3):k + 4]) for k in range(121)])
stood = lambda x, y: Vector((x, y, floor(x, y)))
FEET = [stood(*q[:2]) for q in (V(-53.0, -.95), V(12.9, -.35), V(14.7, -.75), V(16.9, -.25), (STN.x + 1.0, STN.y + 5.85))]  # before the van stands in the way
BUS, WHEELS, LIGHTS = van()
def bus(f):
    """Where the van stands, which way it points, and how far its wheels have turned."""
    i, u, _ = where(f)
    if not u: p = WAY[min(i, N - 2)][0 if i < N - 1 else -1]; h, d = HEAD[i], 0
    else:
        p, L_ = along(WAY[i], u); d = u * L_; h = HEAD[i]
        if L_ > 1:
            q0, q1 = along(WAY[i], max(0, u - .012))[0], along(WAY[i], min(1, u + .012))[0]; h = math.degrees(math.atan2((q1 - q0).y, (q1 - q0).x)); k = min(1, u / .06, (1 - u) / .06); near = HEAD[i] if u < .5 else HEAD[i + 1]; h = near + (((h - near + 180) % 360) - 180) * k
    return Vector((p.x, p.y, HIGH[min(i, N - 2)][round(120 * (u if u else 0 if i < N - 1 else 1))])), h, d / WR

# ---------- People: Kwame with his phone, passengers at the stop, the pump, two at the counting table.
def phone(o):
    arm = next(q for q in o.children_recursive if q.type == "ARMATURE"); slab = box(-.037, -.004, -.075, .037, .004, .075, T["F"]["slab"].data.materials[0]); scr = box(-.034, -.0052, -.07, .034, -.0045, .07, T["F"]["scr"].data.materials[0]); scr.parent = slab; scr.location = (0, -.0048, .005); HANDS.append((arm, slab))
T["CARS"][1].location = V(-14, 4.55) + Vector((0, 0, .04))
HANDS = []; g = Vector((0, 0, G))
kwame = person("attendant", FEET[0], 158, "phone", 110); phone(kwame)
wait = [person("buyer", FEET[1], 160, "talk", 10), person("keeper", FEET[2], 215, "idle", 0), person("attendant", FEET[3], 120, "phone", 40)]; phone(wait[2])
for o in (T["pump"], T["guard"], T["shopper"], T["CARS"][0], T["CARS"][2]): [q.__setattr__("hide_render", True) for q in (o, *o.children_recursive)]
fuel = person("attendant", FEET[4], 25, "phone", 110); phone(fuel)
B = T["B"]; TB = Vector((GATE.x - 2.9, GATE.y - 2.6, G + .05)); plank, dark, white = T["plank"], T["dark"], T["white"]
B(TB, -.6, -.35, .7, .6, .35, .74, plank)
for x in (-.55, .5):
    for y in (-.3, .25): B(TB, x, y, 0, x + .05, y + .05, .7, plank)
notes = [mat(f"note{i}", c, .7) for i, c in enumerate(((.12, .3, .2), (.42, .2, .1), (.16, .2, .42), (.45, .34, .12)))]; rnd = random.Random(3)
for i, (x, y, k) in enumerate(((-.3, -.05, 7), (-.08, .02, 11), (.14, -.04, 5), (.36, .04, 9))):
    for j in range(k): o = B(TB, x - .075, y - .034, .74 + j * .0032, x + .075, y + .034, .743 + j * .0032, notes[i]); o.rotation_euler = (0, 0, R(rnd.uniform(-9, 9)))
B(TB, -.52, .1, .74, -.32, .28, .755, dark); T["lamp"]((TB.x + .1, TB.y - .1, 2.35), 130, (1, .74, .42), .22); B(TB, .02, -.18, 2.36, .18, -.02, 2.42, T["lit"]("bulb", (1, .82, .55), 24)); keepw = wire("flex", [(TB.x + .1, TB.y - .1, G + 2.42), (GATE.x - 4.4, GATE.y, G + 3.1)], .008, dark)
person("keeper", (TB.x + .15, TB.y + .78, G + .05), 4, "note", 20); person("buyer", (TB.x - .85, TB.y - .55, G + .05), 118, "talk", 40)

# ---------- The day line, laid over the road for the last view: the way it drove, its trips, and a sun where the money was counted.
sunm = T["lit"]("dayline", (1, .36, .05), 0); mark = T["lit"]("daymark", (1, .95, .88), 0); P = []
for w in WAY[1:4]: P += line(w)[:-1]
ribbon = wire("dayline", [p + Vector((0, 0, .5)) for p in P], .34, sunm); marks = [ribbon]
for p, r in ((WAY[1][0], .75), (WAY[2][0], .75), (WAY[3][0], .75), (WAY[4][0], 1.5)): o = lathe("mark", [(0, 0), (r, 0), (r, .1), (0, .1)], mark if r < 1 else sunm, 64); o.location = p + Vector((0, 0, .75 if r < 1 else 6.2 * 0 + .8)); marks.append(o)

# ---------- Light. One place's real skies, from dawn to night, mixed by the hour. hour: 0 dawn, 1 morning, 2 noon, 3 dusk, 4 night.
SKIES = [("qwantani_dawn_puresky", 150, .42), ("qwantani_morning_puresky", 205, 1.0), ("qwantani_noon_puresky", 230, 1.0), ("qwantani_dusk_1_puresky", 263, .5), ("qwantani_dusk_2_puresky", 263, .13)]
w = bpy.data.worlds.new("day"); s.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); out = nt.nodes.new("ShaderNodeOutputWorld"); co = nt.nodes.new("ShaderNodeTexCoord"); last, BG = None, []
for id_, turn, k in SKIES:
    e, m, b = nt.nodes.new("ShaderNodeTexEnvironment"), nt.nodes.new("ShaderNodeMapping"), nt.nodes.new("ShaderNodeBackground"); e.image = bpy.data.images.load(grab(files(id_)["hdri"]["4k"]["hdr"]["url"], f"hdri/{id_}_4k.hdr")); m.inputs["Rotation"].default_value[2] = R(turn); nt.links.new(co.outputs["Generated"], m.inputs[0]); nt.links.new(m.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], b.inputs[0]); BG.append((b, k)); p = b.outputs[0]
    if last: ad = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(last, ad.inputs[0]); nt.links.new(p, ad.inputs[1]); p = ad.outputs[0]
    last = p
nt.links.new(last, out.inputs[0])
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); s.collection.objects.link(sun); sun.data.angle = R(1.6)
SUN = [(0, 84, 118, 0, (1, .55, .32)), (.6, 80, 112, 1.4, (1, .62, .38)), (1, 58, 66, 3.6, (1, .84, .64)), (2, 26, 20, 4.2, (1, .95, .87)), (2.6, 66, -60, 3, (1, .72, .45)), (3, 84, -74, .5, (1, .5, .26)), (4, 88, -80, 0, (1, .5, .26))]
AIR = [(0, .6, (.2, .15, .24)), (.5, .5, (.52, .32, .27)), (1, .22, (.62, .66, .74)), (2, .16, (.68, .78, .92)), (2.7, .3, (.6, .45, .34)), (3.3, .6, (.16, .13, .17)), (4, .8, (.022, .03, .055))]
def HAZE(h):
    for p, q in zip(AIR, AIR[1:]):
        if h <= q[0]: t = (h - p[0]) / (q[0] - p[0]); return mix(p[1], q[1], t), mix(p[2], q[2], t)
    return AIR[-1][1:]
def by_hour(h):
    for p, q in zip(SUN, SUN[1:]):
        if h <= q[0]: t = (h - p[0]) / (q[0] - p[0]); return [mix(x, y, t) for x, y in zip(p[1:], q[1:])]
    return SUN[-1][1:]
LAMPS = [(o.data, o.data.energy) for o in s.objects if o.type == "LIGHT" and o is not sun and not o.name.startswith("beam")]
EMIT = [(q, q.default_value) for m in bpy.data.materials if m.use_nodes and m.name not in ("vanlamp", "vantail", "screen", "dayline", "daymark") for n_ in m.node_tree.nodes if n_.type == "BSDF_PRINCIPLED" for q in (n_.inputs["Emission Strength"],) if q.default_value > 0]
s.view_settings.look = "AgX - Medium High Contrast"; s.cycles.max_bounces = 7; s.cycles.transparent_max_bounces = 48; s.cycles.adaptive_threshold = .035; s.cycles.use_light_tree = True

# ---------- The camera. at, aim, lens, exposure, hour; tall screens get their own framing.
O = lambda o, x, y, z: Vector((o.x + x, o.y + y, o.z + z))
U = lambda x, dy, z: Vector((x, road(x) + dy, z))
STOPS = [
    dict(at=U(-42.3, -3.9, 1.5), aim=U(-54, 1.9, 1.9), lens=30, ev=.3, hour=.06, tall=(U(-43.3, -3.8, 1.5), U(-54, 1.6, 2.6), 25)),
    dict(at=U(-46.2, -2.9, 1.62), aim=U(-51.4, .8, 1.35), lens=30, ev=.3, hour=.3, tall=(U(-45.9, -3.3, 1.6), U(-51.6, .5, 1.9), 25)),
    dict(at=U(24.8, 3.7, 1.6), aim=U(14.8, .9, 1.4), lens=31, ev=-.15, hour=1.15, tall=(U(25, 3.4, 1.6), U(14.8, .8, 2.2), 25)),
    dict(at=O(STN, -5.2, -1.9, 1.65), aim=O(STN, 1.9, 6, 1.5), lens=30, ev=.35, hour=2, tall=(O(STN, -4.2, -2.9, 1.65), O(STN, 1.7, 6, 2.2), 26)),
    dict(at=O(GATE, 1.6, -8.4, 1.6), aim=O(GATE, -4.3, -2.0, 1.25), lens=32, ev=.75, hour=3.5, tall=(O(GATE, .8, -9.4, 1.6), O(GATE, -4.8, -2.2, 1.9), 24)),
    dict(at=Vector((112, -74, 62)), aim=Vector((26, 12, 0)), lens=30, ev=1.9, hour=4, tall=(Vector((104, -62, 78)), Vector((40, 14, 0)), 24))]
if TALL:
    for q in STOPS: q["at"], q["aim"], q["lens"] = q["tall"]
VIA = [[], [U(-28, -.6, 2.3), U(2, 2.6, 2.5)], [U(36, 5.0, 4.0), U(60, 5.7, 4.9), U(82, 3.2, 3.7)], [U(84, -2.6, 2.6)], [Vector((78, -8, 14)), Vector((96, -40, 40))]]
def shot(f):
    i, u, r = where(f); A = STOPS[i]
    if not u:
        at, aim = Vector(A["at"]), Vector(A["aim"]); g_ = 2 * math.pi * r / LOOP; right = (aim - at).cross(Vector((0, 0, 1))).normalized(); d = min(30, (aim - at).length); return at + right * math.sin(g_) * .005 * d + Vector((0, 0, math.sin(2 * g_) * .002 * d)), aim, A["lens"], A["ev"], A["hour"]
    C = STOPS[i + 1]; at, _ = along([A["at"], *VIA[i], C["at"]], u); da, dc = A["aim"] - bus(i * (LOOP + MOVE))[0], C["aim"] - bus((i + 1) * (LOOP + MOVE))[0]; follow = bus(f)[0] + da.lerp(dc, u); straight = A["aim"].lerp(C["aim"], u); k = 1 if 0 < i < 4 else 0
    return at, straight.lerp(follow, k), mix(A["lens"], C["lens"], u), mix(A["ev"], C["ev"], u), mix(A["hour"], C["hour"], u)
cam = camera(30, 4); cam.data.dof.use_dof = False; cam.data.clip_end = 9000; s.render.motion_blur_shutter = .35; s.render.fps = 24
def stand(f):
    p, h, spin = bus(f); BUS.location = p; BUS.rotation_euler = (0, 0, R(h))
    for q in WHEELS: q.rotation_euler = (0, spin, 0)
def set_frame(f):
    f = int(f); i, u, r = where(f); at, aim, lens, ev, hour = shot(f); cam.data.lens = lens; cam.data.shift_x = 0 if TALL else -.14; cam.data.shift_y = -.09 if TALL else 0; moving = [cam, BUS, *WHEELS]
    for o in moving: o.animation_data_clear()
    look(cam, at, aim); stand(f); s.render.use_motion_blur = u > 0
    if u:
        prev = {}
        for k, q in ((0, f - 1), (1, f), (2, f + 1)):
            q = max(0, min(TOTAL - 1, q)); p = shot(q); look(cam, p[0], p[1]); stand(q)
            for o in moving:
                e = o.rotation_euler.copy()
                if o in prev: e.make_compatible(prev[o])
                o.rotation_euler = e; prev[o] = e; o.keyframe_insert("location", frame=k); o.keyframe_insert("rotation_euler", frame=k)
        s.frame_set(1)
    s.view_settings.exposure = ev; j = min(3, int(hour)); t = hour - j
    for n_, (b, k) in enumerate(BG): b.inputs[1].default_value = k * ((1 - t) if n_ == j else t if n_ == j + 1 else 0)
    el, az, power, col = by_hour(hour); sun.rotation_euler = (R(el), 0, R(az)); sun.data.energy = power; sun.data.color = col
    night = max(1 - hour / .75, min(1, max(0, (hour - 2.45) / .5)), 0); night = max(0, min(1, night)); thick, tone = HAZE(hour); T["haze"].inputs[1].default_value = T["m1"].inputs[1].default_value = T["THICK"] * thick; T["em"].inputs["Color"].default_value = (*tone, 1)
    for d, e in LAMPS: d.energy = e * (night if e else 0)
    for q, e in EMIT: q.default_value = e * max(.12, night)
    glow(LIGHTS, max(0, 1 - hour / .7) * .55 if i < 2 else .0 if i < 3 else (night * .7 if u and i == 3 else 0)); on = 0 if i < 4 else u if u else (0 if i == 4 else 1); on = max(0, on * 1.6 - .6)
    for m, e in ((sunm, .55), (mark, .8)): m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = e * on
    for o in marks: o.hide_render = on <= 0
    lf = r if not u else r % LOOP
    for x, start, speed in PEOPLE: L_ = x.action_frame_end - x.action_frame_start; x.strip_time = x.action_frame_start + min(L_, start + (1 - math.cos(2 * math.pi * lf / LOOP)) * 20)
    bpy.context.view_layer.update()
    for arm, slab in HANDS: M = arm.matrix_world; h_, e_ = M @ arm.pose.bones["Bip01 R Hand"].tail, M @ arm.pose.bones["Bip01 Head"].tail; up = (e_ - h_).normalized(); slab.location = h_ + up * .035; slab.rotation_euler = up.to_track_quat("-Y", "Z").to_euler()
if a.shot == "stops": a.frames = ",".join(str(int(float(i)) * (LOOP + MOVE) + (LOOP + round(float(i) % 1 * MOVE) if "." in i else 0)) for i in a.frames.split(","))
a.shot = "t" if TALL else "w"; s.frame_set(1); print("OBJECTS", len(s.objects)); render(a, lambda t: set_frame(round(t * (TOTAL - 1))), TOTAL)

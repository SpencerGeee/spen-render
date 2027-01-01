"""Spenstock's film: one crate's whole day at a wholesaler in Ghana. Eight stages: it comes off the lorry, is counted in, stands on its rack, goes out on the van, is sold, comes back empty, the van is counted in and one crate is short, and the day's money and stock agree on the desk.
python stock_film.py --shot stops --size 960x540 --spp 24 --frames 0,1 --out out     (stops: stage numbers, 1.5 = halfway from 1 to 2; film: frame numbers; check: is the way clear; qstops: without the town, quick; bench: the people and the crate alone, without the town)
1 unit = 1 m. The warehouse front is the plane x = 0 and looks at -x, over the yard; the high street of town.py runs along y = 16; the shop stands on the lane behind the yard. The camera always looks towards the street, so the town is behind everything.
The numbers, the same in every stage and on the page: 80 came in, 40 went out on the van, 27 sold, 13 should be left, 12 counted, 1 short. 52 on the shelf at night. 27 x 240 = 6,480, of it 3,900 cash and 2,580 by phone.
Our crate is the green one, with 17 painted on it. All others are yellow."""
from kit import *
import random, bmesh
from mathutils import Matrix, Quaternion
LOOP, MOVE, N = 60, 48, 8; TOTAL = N * LOOP + (N - 1) * MOVE
a = args(); W, H = map(int, a.size.split("x")); TALL = H > W; rnd = random.Random(7); BENCH = a.shot.startswith("bench")
IN, OUT, SOLD, BACK, PRICE, CASH, MOMO = 80, 40, 27, 12, 240, 3900, 2580
assert OUT - SOLD - BACK == 1 and IN - OUT + BACK == 52 and SOLD * PRICE == CASH + MOMO == 6480
def borrow(name, start, end, edit=lambda t: t):
    """Run a part of another scene's file here. Those films are finished, so their files stay as they are."""
    t = (ROOT / name).read_text(encoding="utf8"); i = t.index(start); exec(compile(edit(t[i:t.index(end, i + 1)]), name, "exec"), globals())
if BENCH or a.shot[0] == "q": s = reset(); T, KERB, TOWNLAMPS, TOWNEMIT = {}, 12.35, [], []  # q before a shot's name: without the town, for a quick look
else: borrow("fuel_film.py", "import re, bmesh", "# People and cars"); s.cycles.max_bounces = 8
PEOPLE = []; borrow("farm.py", "def person(", "PEOPLE = []"); borrow("town.py", "def model(", "CARS = ["); borrow("trotro_van.py", "def rounded(", "def van(")
borrow("fuel_film.py", "paint = lambda", "def ground_cover"); borrow("fuel_film.py", "def words(", "# ---------- The tanks"); borrow("fuel_film.py", "def stripes(", "miss_m, MISS"); borrow("fuel_film.py", "class Counting", "from mathutils import Quaternion")

# ---------- Surfaces
DEEP, LEAF, BRAND, CREAM = (.0075, .022, .011), (.105, .3, .07), (.014, .075, .026), (.78, .77, .68)
deep, brand, leaf, cream = worn("deep", DEEP, .4, .5, .9), worn("brand", BRAND, .38, .6, .9), worn("leaf", LEAF, .4, .5, .7), worn("cream", (.66, .64, .56), .45, .55, .8)
steel, alu, dark, rubber = worn("steel", (.42, .43, .44), .42, .6, .8, .8), worn("alu", (.66, .67, .68), .3, .5, .5, 1.0, False), paint("dark", (.02, .021, .022), .5), paint("rubber", (.018, .018, .02), .75)
amber = worn("amber", (.72, .29, .012), .42, .5, .6); white = paint("white", (.78, .77, .72), .5); wood = pbr("weathered_planks", .9, "2k", (1.0, .82, .64)); plank = pbr("wood_table_worn", .8, "2k")
INK, PAPER = (22, 41, 28), (248, 249, 245)

# ---------- The crate: 24 bottles of malt, 40 x 30 x 27 cm.
def joined(name, parts):
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        for m in list(o.modifiers): bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=m.name)
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = name; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); o.select_set(False); return o
def shelve(name, *obs):
    """Out of the scene and into a collection that can be placed many times."""
    c = bpy.data.collections.new(name)
    for o in obs:
        for k in list(o.users_collection): k.objects.unlink(o)
        c.objects.link(o)
    return c
CL, CW, CH = .40, .30, .27
def shell(m):
    L_, W_, t = CL / 2, CW / 2, .011; P = [box(-L_ + .01, -W_ + .01, 0, L_ - .01, W_ - .01, .01, m)]
    for y in (-1, 1):
        f = lambda x0, z0, x1, z1, d=0: P.append(box(max(x0, .002 - L_), min(y * W_, y * (W_ - t)) - (d if y < 0 else 0), z0, min(x1, L_ - .002), max(y * W_, y * (W_ - t)) + (d if y > 0 else 0), z1, m))
        f(-L_, .0, L_, .1); f(-L_, .2, L_, CH); f(-L_, .1, -L_ + .035, .2); f(L_ - .035, .1, L_, .2); f(-L_, .0, L_, .012, .003); f(-L_, CH - .016, L_, CH, .004); f(-L_, .094, L_, .1, .002)
        for k in range(1, 6): x = -L_ + CL * k / 6; f(x - .009, .1, x + .009, .2)
    for x in (-1, 1):
        f = lambda y0, z0, y1, z1, d=0: P.append(box(min(x * L_, x * (L_ - t)) - (d if x < 0 else 0), max(y0, .002 - W_), z0, max(x * L_, x * (L_ - t)) + (d if x > 0 else 0), min(y1, W_ - .002), z1, m))
        f(-W_, 0, W_, .1); f(-W_, .1, -W_ + .05, .2); f(W_ - .05, .1, W_, .2); f(-.012, .1, .012, .2); f(-W_, .2, -.06, CH); f(.06, .2, W_, CH); f(-.06, .245, .06, CH); f(-W_, CH - .016, W_, CH, .004)
    for k in range(1, 6): x = -L_ + CL * k / 6; P.append(box(x - .002, -W_ + .01, .01, x + .002, W_ - .01, .16, m))
    for k in range(1, 4): y = -W_ + CW * k / 4; P.append(box(-L_ + .01, y - .002, .01, L_ - .01, y + .002, .16, m))
    o = joined("crate", P); b = o.modifiers.new("b", "BEVEL"); b.width = .0035; b.segments = 2; b.limit_method = "ANGLE"; soft(o, 40); return o
glassb, cap, tagm = mat("malt", (.045, .014, .004), .08, 0, Coat_Weight=1, Coat_Roughness=.03), mat("cap", (.7, .42, .08), .3, .9), mat("maltlabel", (.72, .6, .36), .55)
def bottles():
    P = []
    for i in range(6):
        for j in range(4):
            x, y = -CL / 2 + CL * (i + .5) / 6, -CW / 2 + CW * (j + .5) / 4
            for q, m in (([(0, .012), (.026, .012), (.028, .02), (.028, .13), (.022, .16), (.0135, .185), (.012, .225), (0, .228)], glassb), ([(.0284, .05), (.0284, .115)], tagm), ([(.0145, .222), (.0145, .232), (.0125, .2365), (0, .237)], cap)): o = lathe("b", q, m, 14); o.location = (x, y, 0); P.append(o)
    return joined("bottles", P)
yellow, green = worn("crateyellow", (.76, .36, .008), .42, .3, .35, 0.0, False), worn("crategreen", (.012, .27, .055), .42, .25, .35, 0.0, False); BOT = bottles()
def our_mark():
    """A white band and a number in house paint, on all four sides: how a wholesaler marks its crates."""
    P = []
    for t in (0, 90, 180, 270):
        M = Matrix.Rotation(R(t), 4, "Z"); d = CW / 2 if t % 180 == 0 else CL / 2; w_ = .062
        b = box(-w_, -d - .0052, .014, w_, -d - .0035, .092, white); k = words("17", (0, -d - .0056, .053), .085, deep, 0, .0004)
        bpy.context.view_layer.objects.active = k; k.select_set(True); bpy.ops.object.convert(target="MESH"); k = bpy.context.view_layer.objects.active; k.select_set(False)
        for o in (b, k): bpy.context.view_layer.update(); o.data.transform(M @ o.matrix_world); o.matrix_world = Matrix(); P.append(o)
    return P
ys, gs = shell(yellow), shell(green); mk = our_mark(); BOT2 = BOT.copy(); s.collection.objects.link(BOT2)
def twin(o): q = o.copy(); s.collection.objects.link(q); return q
KIND = dict(full=shelve("full", ys, BOT), empty=shelve("empty", twin(ys)), ours=shelve("ours", gs, *mk, BOT2), oursempty=shelve("oursempty", twin(gs), *[twin(o) for o in mk]))
def crate(kind, at, turn=0, parent=None):
    o = put(KIND[kind], at, turn + rnd.uniform(-.8, .8)); o.parent = parent; return o

# ---------- People. One pose each, held by the joints; the chest breathes.
def wake(k=0):
    for x, start, speed in PEOPLE: x.strip_time = x.action_frame_start + min(x.action_frame_end - x.action_frame_start, start + k * 20)
borrow("home.py", "def dress(", "def who(")
def plain(who):
    """The guard without his cap, radio and sleeve badges: a storekeeper."""
    import numpy as np
    for im in {q.image for m in {m for o in who.children_recursive if o.type == "MESH" for m in o.data.materials if m and m.name.startswith("body")} for q in m.node_tree.nodes if q.type == "TEX_IMAGE" and q.image}:
        w_, h_ = im.size; px = np.empty(w_ * h_ * 4, dtype=np.float32); im.pixels.foreach_get(px); px = px.reshape(h_, w_, 4); yy, xx = np.mgrid[0:h_, 0:w_] / w_
        for cx in (158 / 1024, 878 / 1024): d = np.hypot(xx - cx, yy - (1 - 534 / 1024)); px[d < .037] = np.median(px[(d > .037) & (d < .045)], axis=0)
        im.pixels.foreach_set(px.ravel()); im.update(); im.pack()
    o = next(o for o in who.children_recursive if o.type == "MESH" and len(o.data.materials) > 3); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index in (1, 2)], context="FACES"); b.to_mesh(o.data); b.free()
class Stand(Counting):
    """Local places: x to the person's left, -y ahead, z up. hands = {"R": (wrist, elbow points, fingers, roll), ...}."""
    def __init__(z, kind, at, turn, clip="idle", start=0, hands={}, lean=(), nod=0, color=None, things=()):
        z.who = person(kind, at, turn, clip, start); s.frame_set(2); wake(); s.frame_set(1)
        if color: dress(z.who, color, kind == "attendant")
        if kind == "guard": plain(z.who)
        super().__init__(z.who); z.M = z.who.matrix_world.copy(); z.hands, z.lean, z.nod, z.things = hands, lean, nod, [(o, Vector(p), g) for o, p, g in things]
        for o, p, g in z.things: o.parent = z.who
        z.parts = [z.who, *z.who.children_recursive]; print("STAND", kind, [round(v, 3) for v in z.pose(0)], "head", [round(v, 2) for v in z.at("Head")])
    def pose(z, k):
        for b in z.arm.pose.bones: b.matrix_basis = z.base[b.name]
        bpy.context.view_layer.update(); D = z.M.to_3x3(); X = D @ Vector((1, 0, 0)); up = Vector((0, 0, .006 * k))
        for n, v in zip(("Spine", "Spine1", "Spine2"), z.lean or (0, 0, 0)): z.turn(n, Quaternion(X, R(v + .35 * k)))
        z.turn("Head", Quaternion(X, R(z.nod + 1.2 * k))); z.turn("Head", Quaternion(Vector((0, 0, 1)), R(2.5 * k)))
        for o, p, g in z.things: o.location = p + (up if g else Vector())
        return [z.reach(q, z.M @ (Vector(w_) + up), D @ Vector(o_), D @ Vector(f), r_) for q, (w_, o_, f, r_) in z.hands.items()]
def both(w_, out, fingers, roll):
    """The same grip with two hands."""
    m = lambda v: (-v[0], v[1], v[2]); return dict(L=(w_, out, fingers, -roll), R=(m(w_), m(out), m(fingers), roll))
CARRY = both((.235, -.33, 1.02), (.9, .5, -.2), (-.04, -.38, -.92), 0)
def board_():
    """A clipboard with a form on it, and a pen."""
    P = [round_box((-.115, -.005, -.16, .115, .005, .16), plank, .004), box(-.1, -.0062, -.15, .1, -.0052, .125, white), round_box((-.045, -.014, .125, .045, .004, .155), steel, .004)] + [box(-.085, -.0066, .085 - k * .03, .085 if k % 3 else .03, -.0062, .09 - k * .03, dark) for k in range(8)]; return group("clip", P)
def pen_(): o = rod("pen", (0, 0, 0), (0, 0, .135), .004, paint("penblue", (.02, .05, .3), .3)); o.rotation_euler = (R(-14), R(-12), 0); return o
def noting(): c_ = board_(); c_.rotation_euler = (R(-62), 0, R(180)); return [(c_, (.02, -.36, 1.12), 1), (pen_(), (.01, -.37, 1.15), 1)]
NOTE = dict(L=((.15, -.27, 1.07), (.9, .3, -.5), (-.75, -.6, .12), -100), R=((-.11, -.27, 1.2), (-.9, .2, -.5), (.45, -.75, -.35), 20))
if BENCH:
    plane(30, paint("g", (.3, .29, .27), .8)); sky("qwantani_noon_puresky", "1k", .8, 200); sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); s.collection.objects.link(sun); sun.data.energy = 3; sun.rotation_euler = (R(50), 0, R(-30))
    rolls = [float(v) for v in a.shot[5:].split("_") if v] or [0]; X = 0
    for r_ in rolls:
        g = both(*CARRY["L"][:3], r_); Stand("attendant", (X, 0, 0), 20, "phone", 60, g, (4, 2, 0), 12, (.3, .05, .03), [(crate("ours", (0, 0, 0)), (0, -.37, .72), 1)])
        n_ = dict(L=(*NOTE["L"][:3], NOTE["L"][3] + r_), R=(*NOTE["R"][:3], NOTE["R"][3] + r_)); Stand("guard", (X, 2.2, 0), 20, "phone", 120, n_, (0, 0, 2), 14, BRAND, noting()); X += 1.25
    for k, q in enumerate(("full", "empty", "ours", "oursempty")): crate(q, (-1.3, -.2 + k * .5, 0), 20)
    cam = camera(50, 16); look(cam, ((X - 1.25) / 2 - 1.2, -6.0, 2.0), ((X - 1.25) / 2 - .1, .9, .85)); a.frames = "0"; cam.data.lens = 34
    if len(rolls) == 1: cam.data.lens = 50; look(cam, (-.9, .3, 1.6), (.02, 2.1, 1.12))
    cam.data.dof.use_dof = False; a.shot = "bench"; render(a, lambda t: None, 1); sys.exit()

# ---------- What is there when. Times are the story's: 1.5 is halfway from stage 1 to stage 2.
WHEN = []
def during(t0, t1, *things):
    for o in things:
        o = o.who if isinstance(o, Stand) else o; WHEN.extend((q, t0, t1) for q in (o, *o.children_recursive) if q.type != "ARMATURE")
    return things[0]
SWAP = dict(unload=.56, rack=1.5, van=1.7, shop=3.6, home=4.6)

# ---------- Ground, walls, the yard.
WX, WY0, WY1, DY0, DY1, DH = 18.5, -8.0, 9.0, -1.2, 4.8, 4.3  # the building's far end and sides, its door
yard_m = pbr("concrete_floor_02", .32, "2k", (1.0, .95, .88)); floor_m = pbr("concrete_floor_02", .45, "2k", (.86, .88, .86), .42); laterite = pbr("red_laterite_soil_stones", .3, "2k", (.72, .6, .46)); plaster, block = pbr("white_plaster_rough_01", .5, "2k", (.95, .94, .84)), pbr("concrete_floor_02", .5, "2k", (.8, .78, .72))
box(-16.2, -14, -.3, 0, KERB, 0, yard_m, "yard"); box(0, WY0, -.3, WX, WY1, .012, floor_m, "floor"); box(-60, -40, -.35, -16.2, KERB, -.02, laterite, "lane"); box(0, WY1, -.3, WX, KERB, -.01, laterite); box(WX, -40, -.35, 70, KERB, -.02, laterite); box(-16.2, -40, -.35, WX, -14, -.02, laterite); box(0, -14, -.35, WX, WY0, -.02, laterite)
mesh("ramp", [(-60, KERB, -.02), (70, KERB, -.02), (70, KERB + .9, -.36), (-60, KERB + .9, -.36)], [(0, 1, 2, 3)], laterite, 0)
for x in range(-12, 0, 4): box(x, -14, -.01, x + .02, KERB, .0006, dark, "joint")
for y in (-4, 1, 6): box(-16.2, y, -.01, 0, y + .02, .0006, dark, "joint")
def wall_(x0, y0, x1, y1, h, t=.1):
    box(x0 - t, y0 - t, -.3, x1 + t, y1 + t, h, plaster, "wall"); box(x0 - t - .004, y0 - t - .004, -.05, x1 + t + .004, y1 + t + .004, .55, brand, "band"); box(x0 - t - .05, y0 - t - .05, h, x1 + t + .05, y1 + t + .05, h + .08, block, "coping")
wall_(-16.1, 11.5, -11.4, 11.5, 1.75); wall_(-6.6, 11.5, 0, 11.5, 1.75); wall_(-16.1, 4.9, -16.1, 11.5, 1.75)
for x in (-11.4, -6.6): round_box((x - .22, 11.28, -.2, x + .22, 11.72, 2.15), plaster, .02); box(x - .27, 11.23, 2.15, x + .27, 11.77, 2.25, block)
for x, d in ((-11.15, -1), (-6.85, 1)):  # the gate, folded open along the wall
    for k in range(13): rod("bar", (x, 11.2 - k * .17, .12), (x, 11.2 - k * .17, 1.95), .012, brand)
    for z in (.12, 1.0, 1.95): rod("bar", (x, 11.2, z), (x, 9.16, z), .02, brand)
wall_(-29, -14, -29, 11.4, 2.0)
if T:
    wood_, scrub, tufts = T["wood"], T["scrub"], T["tufts"]
    for x, y, k, z in ((-13.6, 9.7, 0, .5), (-32, 3.5, 1, .95), (-33, 9.6, 2, .8), (-31.5, -5, 0, .9), (-37, 7, 2, 1.0), (3.2, 10.9, 2, .42)): put(wood_[k], (x, y, -.06), rnd.uniform(0, 360), z)
    for _ in range(1500):
        q = rnd.random(); x, y = (rnd.choice((-28.7, -16.4)) + rnd.gauss(0, .16), rnd.uniform(-9, 11.9)) if q < .35 else (rnd.uniform(-50, -29.3), rnd.uniform(-10, 12)) if q < .7 else (rnd.uniform(-60, 30), rnd.uniform(11.85, 12.5))
        if (-16.6 < x < -16.2 and y < 5) or -11.6 < x < -6.4 or -27.6 < x < -21.4: continue
        put(rnd.choice(tufts) if rnd.random() < .97 else rnd.choice(scrub), (x, y, -.05), rnd.uniform(0, 360), rnd.uniform(.35, .9))
pole_m = pbr("weathered_planks", .7, "1k", (.55, .47, .4)); PX = (-41, -19, 3, 25)
for x in PX: rod("pole", (x, 12.9, -.5), (x, 12.9, 7.6), .11, pole_m); box(x - .06, 12.2, 7.0, x + .06, 13.6, 7.12, pole_m)
for x0, x1 in zip(PX, PX[1:]):
    for y in (12.3, 12.9, 13.5): wire("cable", [(x0, y, 7.2), ((x0 * 3 + x1) / 4, y, 6.75), ((x0 + x1) / 2, y, 6.58), ((x0 + x1 * 3) / 4, y, 6.75), (x1, y, 7.2)], .009, dark)
if T: model("estate_assets/taxi/taxi.glb", (-1.5, 14.6, -.34), 180, 4.4); model("estate_assets/sedan/sedan.glb", (-20.5, 17.8, -.34), 0, 4.6)

# ---------- The warehouse: sheet walls on steel, one wide door, lamps and roof lights.
def sheet(x0, y0, x1, y1, z0, z1, m, deep=.032, pitch=.2):
    """Ribbed cladding between two points on plan. The ribs stand out to the left of the way from first to second."""
    p, q = Vector((x0, y0, 0)), Vector((x1, y1, 0)); L_ = (q - p).length; d = (q - p) / L_; n_ = Vector((-d.y, d.x, 0)); pts = []; k = 0
    while k * pitch < L_:
        for e, h in ((0, 0), (.1, 0), (.125, deep), (.175, deep)): pts.append((min(L_, k * pitch + e), h))
        k += 1
    pts.append((L_, 0)); v = [tuple(p + d * e + n_ * h + Vector((0, 0, z))) for z in (z0, z1) for e, h in pts]; c_ = len(pts); return mesh("sheet", v, [(i, i + 1, c_ + i + 1, c_ + i) for i in range(c_ - 1)], m, 0)
clad = worn("clad", (.6, .59, .5), .42, .6, 1.1, .1, False); roof_m = worn("roofsheet", (.5, .52, .52), .4, .3, -2, .5, False); frame_m = worn("frame", (.16, .2, .17), .5, .4, .6, .3)
EAVE, TOP, OY0, OY1 = 5.5, 6.75, -6.35, -5.2  # the office has its own small door
for y0, y1, z0 in ((WY0, OY0, 1.0), (OY1, DY0, 1.0), (DY1, WY1, 1.0), (OY0, OY1, 2.2), (DY0, DY1, DH)): sheet(0, y1, 0, y0, z0, EAVE, clad) if y1 > y0 else None
for y0, y1 in ((WY0, OY0), (OY1, DY0), (DY1, WY1)): box(-.06, y0, 0, .14, y1, 1.02, brand, "plinth"); box(.12, y0, 0, .14, y1, EAVE, frame_m) if y0 == DY1 else None
box(-.14, WY0 - .1, EAVE - .05, .16, WY1 + .1, TOP, deep, "fascia"); box(-.17, WY0 - .12, EAVE - .1, .18, WY1 + .12, EAVE - .02, leaf); words("ASAFO WHOLESALE", (-.15, 1.75, 6.14), .78, paint("sign", (.86, .85, .76), .4, Emission_Color=(1, .95, .8, 1), Emission_Strength=.15), -90, .03)
for y in (DY0, DY1): box(-.1, y - .09, 0, .2, y + .09, DH, amber, "jamb")
box(-.1, DY0 - .09, DH, .2, DY1 + .09, DH + .2, amber); roll = lathe("roll", [(0, 0), (.3, 0), (.3, DY1 - DY0), (0, DY1 - DY0)], steel, 40); roll.location = (.55, DY0, DH + .42); roll.rotation_euler = (R(-90), 0, 0); box(.22, DY0, DH - .1, .25, DY1, DH + .3, steel)
sheet(0, WY1, WX, WY1, 0, EAVE, clad); sheet(WX, WY1, WX, WY0, 0, EAVE, clad); sheet(WX, WY0, 0, WY0, 0, EAVE, clad); [box(.0, y - .05, 0, WX, y + .05, 1.0, brand) for y in (WY0 + .06, WY1 - .06)]
RID = 7.3
for y0, y1 in ((WY0 - .2, .5), (WY1 + .2, .5)): mesh("roof", [(.15, y0, EAVE), (WX + .2, y0, EAVE), (WX + .2, y1, RID), (.15, y1, RID)], [(0, 1, 2, 3)], roof_m, 0)
for k in range(5):
    x = .6 + k * 4.35; [box(x - .09, y - .09, 0, x + .09, y + .09, EAVE, frame_m, "post") for y in (WY0 + .2, WY1 - .2)]
    for y0, y1 in ((WY0, .5), (WY1, .5)): rod("rafter", (x, y0, EAVE - .12), (x, y1, RID - .14), .07, frame_m); rod("strut", (x, (y0 + y1) / 2, 5.25), (x, (y0 + y1) / 2, (EAVE + RID) / 2 - .1), .035, frame_m)
    rod("tie", (x, WY0, 5.25), (x, WY1, 5.25), .05, frame_m); rod("king", (x, .5, 5.25), (x, .5, RID - .1), .035, frame_m)
for k in range(1, 7):
    for s_, y0 in ((1, WY0), (-1, WY1)): t = k / 7; y, z = mix(y0, .5, t), mix(EAVE, RID, t) - .07; box(.2, y - .03, z - .05, WX, y + .03, z + .03, frame_m, "purlin")
SKYL = lit("skylight", (.86, .94, 1), 1); SKYLAMPS = []
for x in (2.8, 7.1, 11.5, 15.8):
    for y0, y1 in ((-5.6, -2.0), (3.0, 6.8)):
        zz = lambda y: RID - (RID - EAVE) * abs(y - .5) / (8.7 if y < .5 else 8.7) - .03; mesh("rooflight", [(x - .45, y0, zz(y0)), (x + .45, y0, zz(y0)), (x + .45, y1, zz(y1)), (x - .45, y1, zz(y1))], [(0, 1, 2, 3)], SKYL, 0); l_ = lamp((x, (y0 + y1) / 2, 5.9), (x, (y0 + y1) / 2, 0), .9, 1, (.88, .94, 1), 3.4); SKYLAMPS.append(l_)
BAYS, bay_m = [], lit("bay", (1, .94, .82), 9)
for x, y in ((3.0, -.6), (3.0, 4.0), (9.0, -1.3), (13.4, -1.3), (9.0, 4.0), (13.4, 4.0), (9.0, -5.3)):
    o = lathe("shade", [(.06, .34), (.07, .2), (.26, 0), (.255, 0), (.06, .19)], deep, 40); o.location = (x, y, 4.75); o = lathe("bulb", [(0, .03), (.2, .03), (.2, .04), (0, .04)], bay_m, 32); o.location = (x, y, 4.74); rod("drop", (x, y, 5.05), (x, y, 6.3), .008, dark); BAYS.append(lamp((x, y, 4.7), (x, y, 0), .4, 1, (1, .91, .76)))
line_y = paint("liney", (.6, .3, .02), .6)
for y in (-2.62, .02): box(7.2, y - .04, .012, 15.9, y + .04, .0135, line_y, "line")
for q in ((3.5, -3.3, 6.2, -3.22), (3.5, -.95, 6.2, -.87), (3.5, -3.22, 3.58, -.95), (6.12, -3.22, 6.2, -.95)): box(q[0], q[1], .012, q[2], q[3], .0135, line_y, "line")

# ---------- Goods on pallets.
def pallet_():
    P = [box(-.6, -.4 + k * .1375, .122, .6, -.4 + k * .1375 + .112, .144, wood) for k in range(6)] + [box(x - .05, -.4, .1, x + .05, .4, .122, wood) for x in (-.55, 0, .55)] + [box(x - .05, y - .05, .02, x + .05, y + .05, .1, wood) for x in (-.55, 0, .55) for y in (-.35, 0, .35)] + [box(-.6, y - .05, 0, .6, y + .05, .02, wood) for y in (-.35, 0, .35)]
    return joined("pallet", P)
PAL = shelve("pallet", pallet_()); board_m = mat("carton", (.36, .22, .115), .82); n1, r1 = nodes(board_m, "TexNoise", "ValToRGB"); n1.inputs["Scale"].default_value = 9; n1.inputs["Detail"].default_value = 8; board_m.node_tree.links.new(n1.outputs[0], r1.inputs[0]); ramp(r1, (.3, (.3, .18, .09)), (.7, (.42, .27, .145))); board_m.node_tree.links.new(r1.outputs[0], board_m.node_tree.nodes["Principled BSDF"].inputs["Base Color"]); tape_m = paint("tape", (.5, .36, .2), .25)
def carton(name, size, col, word):
    x, y, z = size[0] / 2, size[1] / 2, size[2]; P = [round_box((-x + .002, -y + .002, .001, x - .002, y - .002, z - .002), board_m, .006), box(-x, -.025, z - .002, x, .025, z - .001, tape_m), box(-x - .0002, -.025, z * .72, -x + .002, .025, z - .001, tape_m), box(x - .002, -.025, z * .72, x + .0002, .025, z - .001, tape_m)]
    for t in (0, 180): d = -1 if not t else 1; P += [box(-x + .002, d * y - .0006, z * .12, x - .002, d * y + .0006, z * .3, col), words(word, (0, d * (y + .0004), z * .55), z * .26, col, t, .0002)]
    return shelve(name, *P)
def sack_(m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=14); o = bpy.context.object; o.data.materials.append(m)
    for v in o.data.vertices: v.co = Vector([math.copysign(abs(c_) ** e, c_) for c_, e in zip(v.co, (.5, .5, .75))])
    for v in o.data.vertices: v.co = Vector((v.co.x * .38, v.co.y * .2, v.co.z * .085 + .085)) + Vector((0, 0, .006 * math.sin(v.co.x * 9 + v.co.y * 5)))
    soft(o, 60); return o
def load(name, k):
    """One pallet of something: cartons, or sacks."""
    P = []; P.append(put(PAL, (0, 0, 0)))
    if k == "sack":
        for l_ in range(7):
            for i, (x, y, t) in enumerate(((-.2, -.2, 0), (-.2, .2, 0), (.38, 0, 90)) if l_ % 2 else ((.2, -.2, 0), (.2, .2, 0), (-.38, 0, 90))): P.append(put(SACK, (x, y, .144 + l_ * .15), t + rnd.uniform(-3, 3)))
    else:
        c_, (x, y, z), high = k; nx, ny = int(1.21 / x), int(.81 / y)
        for l_ in range(high):
            for i in range(nx):
                for j in range(ny):
                    if l_ == high - 1 and rnd.random() < .25: continue
                    P.append(put(c_, ((i - (nx - 1) / 2) * x, (j - (ny - 1) / 2) * y, .144 + l_ * z), rnd.uniform(-1.2, 1.2)))
    return shelve(name, *P)
SACK = shelve("sack", sack_(mat("sackcloth", (.68, .64, .54), .8))); col = [paint(f"ink{i}", c_, .6) for i, c_ in enumerate(((.5, .02, .02), (.02, .09, .35), (.03, .2, .06), (.5, .2, .01)))]
C4 = [(carton(f"c{i}", z, col[i], q), z, h) for i, (z, q, h) in enumerate((((.4, .26, .24), "TOMATO", 5), ((.3, .4, .2), "MILK", 6), ((.4, .4, .3), "SOAP", 4), ((.6, .4, .33), "NOODLES", 4)))]
LOADS = [load(f"load{i}", q) for i, q in enumerate(C4)] + [load("loadsack", "sack")]
def stack_of(kind, ours, at, parent=None, layers=5):
    """40 crates on a pallet: 5 layers of 4 by 2. ours: which place the green one has, or None."""
    e = group("stack", [put(PAL, (0, 0, 0))], at); e.parent = parent; n_ = 0
    for l_ in range(layers):
        for i in range(4):
            for j in range(2):
                if ours == "gone" and (l_, i, j) == (4, 3, 1): continue
                crate("ours" if ours == (l_, i, j) else kind, (-.453 + i * .302, -.202 + j * .404, .144 + l_ * CH), 90, e); n_ += 1
    return e, n_

# ---------- Racks: green uprights, amber beams, a label at every place.
RX, BAYW, LEV = 7.5, 2.7, (1.75, 3.45)
def rack(y0, face, row, n_=3, skip=()):
    """A row one metre deep from y0; face -1 looks to -y."""
    yf = y0 if face < 0 else y0 + 1
    for k in range(n_ + 1):
        x = RX + k * BAYW
        for y in (y0 + .04, y0 + .96): box(x - .045, y - .035, .012, x + .045, y + .035, 4.95, brand, "upright"); box(x - .08, y - .06, .012, x + .08, y + .06, .022, steel)
        for j in range(5): rod("brace", (x, y0 + .06, .4 + j * .9), (x, y0 + .94, .4 + j * .9 + (.45 if j % 2 else -.0)), .012, brand)
    for k in range(n_):
        x = RX + k * BAYW
        for z in LEV:
            for y in (y0 + .02, y0 + .98): box(x + .045, y - .025, z - .12, x + BAYW - .045, y + .025, z, amber, "beam")
        for l_, z in enumerate((.012, *LEV)):
            for i in range(2):
                px = x + .74 + i * 1.24; zl = (LEV[0] if l_ == 0 else z) - .1 if l_ < 2 else z - .1; code = f"{row} {k * 2 + i + 1:02d} {l_ + 1}"
                if l_ != 1: box(px - .15, yf + face * .0275 - .001, zl + .005, px + .15, yf + face * .0275 + .001, zl + .085, white); words(code, (px, yf + face * .0292, zl + .045), .07, dark, 0 if face < 0 else 180, .0002)
                if (k, i, l_) not in skip and rnd.random() < .93: put(rnd.choice(LOADS), (px, y0 + .5, z), rnd.choice((0, 180)) + rnd.uniform(-1, 1))
SLOT = [(1, 0, 0), (1, 1, 0)]; rack(-3.8, 1, "A"); rack(.2, -1, "B", 3, SLOT); rack(1.3, 1, "C"); rack(5.9, -1, "D"); rack(-7.6, 1, "E")
for x, y, k in ((2.0, 8.0, 4), (3.6, 8.0, 0), (5.2, 8.0, 2)): put(LOADS[k], (x, y, .012), rnd.uniform(-3, 3))
for k in range(7): put(PAL, (1.3, 6.2, .012 + k * .146), rnd.uniform(-4, 4))
f1, n1_ = stack_of("full", (4, 1, 1), (4.75, -1.62, .012)); f2, n2_ = stack_of("full", None, (4.75, -2.55, .012)); assert n1_ + n2_ == IN; during(SWAP["unload"], SWAP["rack"], f1, f2)
r1_, _ = stack_of("full", (4, 2, 0), (RX + BAYW + .74, .7, .012)); r2_, _ = stack_of("full", None, (RX + BAYW + 1.98, .7, .012)); during(SWAP["rack"], 9, r1_, r2_)
def jack(at, turn):
    """A hand pallet truck."""
    P = [round_box((-.27, -.0, .05, -.11, 1.15, .1), amber, .01), round_box((.11, -.0, .05, .27, 1.15, .1), amber, .01), round_box((-.27, -.16, .05, .27, .02, .3), amber, .03), rod("pump", (0, -.16, .1), (0, -.16, .48), .05, steel), rod("arm", (0, -.2, .45), (0, -.42, 1.18), .018, amber)] + [wire("loop", [(-.0, -.42, 1.18), (-.16, -.45, 1.26), (-.14, -.49, 1.38), (.14, -.49, 1.38), (.16, -.45, 1.26), (0, -.42, 1.18)], .014, dark)]
    for x in (-.09, .09): o = lathe("w", [(0, -.03), (.09, -.03), (.09, .03), (0, .03)], dark, 32); o.rotation_euler = (0, R(90), 0); o.location = (x, -.18, .09); P.append(o)
    g = group("jack", P, at); g.rotation_euler = (0, 0, R(turn)); return g
jack((6.55, -1.1, .012), 150)

# ---------- Chalk boards: the count, for all to see.
from PIL import Image, ImageDraw, ImageFont, ImageFilter
CACHE.mkdir(exist_ok=True); fo = lambda k: ImageFont.load_default(size=k)
def picture(name, im, glow=0.0, rough=.7):
    p = CACHE / f"stock-{name}.png"; im.save(p); m = mat(name, (0, 0, 0) if glow else (.8, .8, .8), rough); q = m.node_tree.nodes.new("ShaderNodeTexImage"); q.image = bpy.data.images.load(str(p), check_existing=False); b = m.node_tree.nodes["Principled BSDF"]; m.node_tree.links.new(q.outputs[0], b.inputs["Emission Color" if glow else "Base Color"]); b.inputs["Emission Strength"].default_value = glow; b.inputs["Specular IOR Level"].default_value = .15; return m
def face(name, w_, h_, m):
    """A flat picture that looks to -y."""
    o = mesh(name, [(-w_ / 2, 0, 0), (w_ / 2, 0, 0), (w_ / 2, 0, h_), (-w_ / 2, 0, h_)], [(0, 1, 2, 3)], m, 0); uv = o.data.uv_layers.new(name="u")
    for li in o.data.loops: q = o.data.vertices[li.vertex_index].co; uv.data[li.index].uv = (q.x / w_ + .5, q.z / h_)
    return o
def chalk(name, title, rows, at, look_at):
    im = Image.new("L", (900, 1180), 0); d = ImageDraw.Draw(im); d.text((450, 84), title, fill=235, font=fo(112), anchor="mm", stroke_width=3, stroke_fill=235); d.line((50, 158, 850, 158), fill=200, width=8); gap = min(190, 980 / len(rows))
    for k, (q, v, bad) in enumerate(rows):
        y = 168 + gap * (k + .5); d.text((50, y), q, fill=250 if bad else 215, font=fo(88), anchor="lm", stroke_width=2); d.text((850, y), v, fill=250, font=fo(122), anchor="rm", stroke_width=4, stroke_fill=250)
        if bad: d.rounded_rectangle((24, y - gap * .46, 876, y + gap * .46), 26, outline=250, width=8)
    im = im.filter(ImageFilter.GaussianBlur(1.4)); noise_ = Image.effect_noise(im.size, 90).point(lambda v: max(0, min(255, 120 + v))); from PIL import ImageChops; im = ImageChops.multiply(im, noise_); g = Image.merge("RGB", [Image.new("L", im.size, c_) for c_ in (24, 46, 34)]); hot = Image.new("RGB", im.size, (236, 238, 226)); smear = Image.effect_noise((18, 7), 60).resize(im.size, Image.BICUBIC).point(lambda v: max(0, v - 128) // 7); g = Image.composite(hot, g, smear); im = Image.composite(hot, g, im)
    k = face(name, .74, .97, picture(name, im)); k.location = (0, -.022, .32); P = [k, round_box((-.4, -.018, .28, .4, .004, 1.33), wood, .006)] + [round_box((x - .025, -.03, .0, x + .025, .012, 1.36), wood, .006) for x in (-.4, .4)] + [round_box((-.4, -.03, z, .4, .012, z + .045), wood, .006) for z in (.27, 1.29)]
    e = group(name, P, at); d_ = Vector(look_at) - Vector(at); back = group("back", [rod("leg", (x, 0, 1.25), (x, .5, .03), .016, wood) for x in (-.36, .36)]); back.parent = e; e.rotation_euler = (R(-8), 0, math.atan2(d_.y, d_.x) + math.pi / 2); return e

# ---------- The supplier's lorry: the cab and frame of the road tanker, with an open bed instead of the barrel.
WHEELS = []; purple, pinkp = worn("cabblue", (.02, .085, .24), .34, .6, 1.1), white
def no_barrel(t):
    gone = ('"barrel"', '"hoop"', "10,000 L", '"hatch"', "-3.93, q, .95", '"rung"', "(-3.4, y, ZC", '"placard"'); t = "\n".join(l for l in t.split("\n") if not any(g in l for g in gone)); t = t.replace(", box(-3.5, -.42, ZC + B_ - .02, 1.8, .42, ZC + B_ + .05, steel)", "")
    i = t.index('    keep(rod("outlet"'); return t[:i] + '    return group("lorry", P)\n'
borrow("fuel_film.py", "def tanker():", "TY, TKX", no_barrel); LORRY = tanker(); canvas = worn("canvas", (.14, .15, .09), .85, .5, 2.2, 0.0, False); BEDP = [box(-3.9, -1.2, .98, 2.25, 1.2, 1.07, wood), round_box((2.2, -1.2, 1.07, 2.27, 1.2, 3.25), purple, .01), box(-3.9, -1.22, 1.07, 2.25, -1.17, 1.5, purple)]
BEDP += [box(-3.86, 1.2, .5, 2.2, 1.235, .97, purple)] + [box(-3.86 + k * 1.52, 1.236, .5, -3.82 + k * 1.52, 1.246, .97, steel) for k in range(5)]  # the near side hangs open
BEDP += [rod("post", (x, y, 1.05), (x, y, 3.25), .025, steel) for x in (-3.84, -1.85, .15, 2.18) for y in (-1.17, 1.17)]; tv = [(x, y, z + (.03 * math.sin(x * 5 + y * 3) if -3.8 < x < 2.1 else 0)) for x in [-3.95 + i * .25 for i in range(26)] for y, z in ((-1.25, 2.85), (-1.24, 3.26), (-.8, 3.42), (0, 3.5), (.8, 3.42), (1.24, 3.26), (1.25, 2.95))]
BEDP += [mesh("tarp", tv, [(i * 7 + j, i * 7 + j + 1, i * 7 + 8 + j, i * 7 + 7 + j) for i in range(25) for j in range(6)], canvas, 60)]
for o in BEDP: o.parent = LORRY
for x, y, k in ((-.55, .7, 4), (.75, .7, 1), (-3.2, -.65, 0), (-1.9, -.65, 2), (-.6, -.65, 4), (.7, -.65, 3)): o = put(LOADS[k], (x, y, 1.07), 0); o.parent = LORRY
l1, c1 = stack_of("full", None, (-1.95, .72, 1.07), LORRY); l2, c2 = stack_of("full", "gone", (-3.24, .72, 1.07), LORRY); assert c1 + c2 + 1 == IN  # the eightieth is in the porter's hands
LORRY.location = (-5.25, 3.25, 0); LORRY.rotation_euler = (0, 0, math.pi); during(0, SWAP["unload"], l1, l2); during(0, 1.5, LORRY); WHEN = [q for q in WHEN if not (q[2] == 1.5 and any(q[0] is z or q[0] in z.children_recursive for z in (l1, l2)))]

# ---------- The wholesaler's van: the nose of the trotro, an open cage behind it.
from trotro_van import van, glow
def delivery():
    hold, wheels, lights = van("GT 2217-24", "Nyame Adom"); CUT = .93; bpy.context.view_layer.update()
    for o in list(hold.children):
        if o in wheels or o.type == "LIGHT": continue
        pts = [o.matrix_local @ Vector(q) for q in o.bound_box]; x0, x1 = min(q.x for q in pts), max(q.x for q in pts)
        if x1 < .99 or (o.type == "CURVE" and x0 < .5) or o.name.startswith(("bar", "rail")): bpy.data.objects.remove(o); continue
        if o.type == "MESH" and x0 < CUT:
            b = bmesh.new(); b.from_mesh(o.data); M = o.matrix_local.inverted(); r_ = bmesh.ops.bisect_plane(b, geom=[*b.verts, *b.edges, *b.faces], plane_co=M @ Vector((CUT, 0, 0)), plane_no=(M.to_3x3() @ Vector((-1, 0, 0))).normalized(), clear_outer=True)
            if o.name.startswith(("body", "box")): bmesh.ops.holes_fill(b, edges=[q for q in b.edges if q.is_boundary], sides=0)
            b.to_mesh(o.data); b.free()
    mats = {m.name.split(".")[0]: m for o in hold.children_recursive if getattr(o.data, "materials", None) for m in o.data.materials if m}
    for n_, c_ in (("vanwhite", (.66, .66, .58)), ("vanred", (.02, .13, .045))): mats[n_].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*c_, 1)
    X0, X1, Z = -2.78, .9, .8; P = [box(X0, -.97, Z - .07, X1, .97, Z, wood), box(X0, -.35, .5, X1, .35, Z - .07, dark), round_box((X1 - .05, -.97, Z, X1, .97, 2.2), brand, .01), box(X0 - .02, -.97, .34, X0 + .01, .97, Z - .07, brand)]
    for y in (-1, 1):
        P += [box(X0, min(y * .97, y * .94), Z - .1, X1, max(y * .97, y * .94), Z + .2, brand), round_box((-2.13, min(y * .99, y * .72), .715, -1.31, max(y * .99, y * .72), .735), dark, .008), box(X0 + .5, min(y * .9, y * .93), .5, X0 + .52, max(y * .9, y * .6), .72, dark)] + [rod("post", (x, y * .945, Z), (x, y * .945, 2.18), .022, brand) for x in (X0 + .03, -1.55, -.33, X1 - .03)] + [rod("rail", (X0 + .03, y * .945, z), (X1 - .03, y * .945, z), .014, brand) for z in (1.45, 1.8)]
        P += [box(X0 - .05, min(y * .99, y * .975), 2.12, X1 + .05, max(y * .99, y * .975), 2.4, brand, "valance"), words("ASAFO WHOLESALE", (-.95, y * .9915, 2.26), .2, white, 0 if y < 0 else 180, .0006), round_box((X0 - .045, min(y * .95, y * .8), .5, X0 - .018, max(y * .95, y * .8), .68), lit("vantail2", (1, .03, .01), .5), .006)]
    P += [mesh("tarp", [(x, y * .99, z) for x in (X0 - .05, X1 + .05) for y, z in ((-1, 2.38), (-.6, 2.5), (0, 2.54), (.6, 2.5), (1, 2.38))], [(i, i + 1, i + 6, i + 5) for i in range(4)], brand, 60), box(X0 - .05, -.99, 2.12, X0 - .04, .99, 2.4, brand), words("ASAFO WHOLESALE", (X0 - .052, 0, 2.26), .17, white, -90, .0006), box(X0 - .03, -.26, .4, X0 - .022, .26, .51, mat("plate2", (.86, .6, .04), .4)), words("GT 2217-24", (X0 - .0325, 0, .455), .088, dark, -90, .0004), rod("tailrail", (X0 + .03, -.945, 2.15), (X0 + .03, .945, 2.15), .022, brand)]
    tail = [box(X0 - .035, -.95, Z - .24, X0 - .02, .95, Z - .01, brand, "tailgate")]  # let down
    for o in P + tail: o.parent = hold
    return hold, wheels, lights
VAN, VWH, VANL = delivery(); BED = .8; spot = lambda k, j, l_: (-2.56 + k * .306, -.63 + j * .42, BED + l_ * CH)
def bed(kind, k, j, l_): return crate(kind, spot(k, j, l_), 90, VAN)
OURS3 = (0, 3, 1); morning = [(k, j, l_) for l_ in range(2) for k in range(5) for j in range(4)]; assert len(morning) == OUT
m_ = [bed("full", *q) for q in morning if q != OURS3]; five = [(0, j, 1) for j in range(4)] + [(1, 3, 1)]; during(SWAP["van"], SWAP["home"], *[o for o, q in zip(m_, [q for q in morning if q != OURS3]) if q not in five]); during(SWAP["van"], SWAP["shop"], *[o for o, q in zip(m_, [q for q in morning if q != OURS3]) if q in five])
late = [(k, j, 0) for k in range(3) for j in range(4)]; assert len(late) == BACK
OURS5 = (3, 0, 2); back = [q for q in [(k, j, l_) for l_ in range(3) for k in range(3, 5) for j in range(4)] + [(5, j, 0) for j in range(3)] if q != OURS5]; assert len(back) + 1 == SOLD
during(SWAP["home"], 9, *[bed("full", *q) for q in late], *[bed("empty", *q) for q in back], bed("oursempty", *OURS5)); during(SWAP["van"], 9, VAN); WHEN = [q for q in WHEN if not (q[1] == SWAP["van"] and q[2] == 9 and q[0].instance_type == "COLLECTION")]
miss_m, MISS, MISSE = stripes("missing", (.75, .02, .012), 11); gx, gy, gz = spot(0, 2, 1); GHOST = box(gx - .15, gy - .2, gz + .004, gx + .15, gy + .2, gz + CH, miss_m, "ghost"); GHOST.parent = VAN

# ---------- The shop on the lane.
SX, SX1, SY0, SY1 = -21.0, -17.3, 5.4, 10.8; kiosk, trim = worn("kiosk", (.5, .46, .3), .5, .6, .9), leaf
box(SX - 1.4, SY0 - .2, -.1, SX1, SY1 + .2, .1, block, "step"); box(SX1 - .1, SY0, .1, SX1, SY1, 2.9, plaster); [box(SX, y, .1, SX1, y + .1, 2.9, plaster) for y in (SY0, SY1 - .1)]; box(SX, SY0 + .1, .1, SX + .1, SY0 + .7, 2.9, kiosk); box(SX, SY1 - 1.3, .1, SX + .1, SY1 - .1, 2.9, kiosk); box(SX, SY0 + .7, .1, SX + .1, SY1 - 1.3, .95, leaf); box(SX, SY0 + .7, 2.3, SX + .1, SY1 - 1.3, 2.9, kiosk)
CY0, CY1, CTZ = SY0 + .7, SY1 - 1.3, 1.0; round_box((SX - .35, CY0 - .05, CTZ - .05, SX + .45, CY1 + .05, CTZ), plank, .012, "counter"); box(SX - .06, SY0 - .1, 2.6, SX - .01, SY1 + .1, 3.25, brand, "signboard"); words("Maame Esi Provisions", (SX - .065, (SY0 + SY1) / 2, 2.93), .42, paint("shopsign", (.9, .86, .68), .4, Emission_Color=(1, .93, .75, 1), Emission_Strength=.2), -90, .004)
mesh("shoproof", [(SX - .1, SY0 - .3, 3.25), (SX - .1, SY1 + .3, 3.25), (SX1 + .2, SY1 + .3, 2.9), (SX1 + .2, SY0 - .3, 2.9)], [(0, 1, 2, 3)], roof_m, 0)
av = [(SX - e * 1.35, SY0 + .3 + k * .1, 2.6 - e * .42 + .02 * (k % 2)) for k in range(49) for e in (0, 1)]; mesh("awning", av, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(48)], clad, 0)
for y in (SY0 + .32, SY1 - .32): rod("strut", (SX - .02, y, 1.75), (SX - 1.25, y, 2.2), .016, brand)
tin = [worn(f"tin{i}", c_, .3, .2, 0, 0.0, False) for i, c_ in enumerate(((.5, .02, .02), (.03, .1, .36), (.03, .25, .07), (.6, .32, .02), (.55, .5, .4)))]; tin_b = [lathe(f"tin{i}", [(0, 0), (.037, 0), (.037, .1), (.034, .105), (0, .104)], tin[i], 20) for i in range(5)]; tin_c = [shelve(f"tinc{i}", o, lathe("lb", [(.0375, .025), (.0375, .07)], paint("lbl", (.75, .72, .6)), 20)) for i, o in enumerate(tin_b)]
bot_c = [shelve(f"bot{i}", lathe("bt", [(0, 0), (.033, 0), (.036, .02), (.036, .15), (.014, .2), (.014, .235), (0, .237)], tin[i], 20), lathe("lb", [(.0365, .05), (.0365, .12)], paint("lbl", (.78, .76, .66)), 20), lathe("cp", [(.016, .225), (.016, .25), (0, .251)], white, 16)) for i in range(5)]
pkt_c = [shelve(f"pkt{i}", round_box((-.05, -.03, 0, .05, .03, .17), tin[i], .012), box(-.035, -.0305, .05, .035, -.0295, .12, paint("lbl", (.8, .78, .66)))) for i in range(5)]
for z in (.35, .8, 1.25, 1.7, 2.15):
    box(SX1 - .5, SY0 + .1, z, SX1 - .1, SY1 - .1, z + .025, wood); y = SY0 + .2
    while y < SY1 - .25:
        c_ = rnd.choice(rnd.choice((tin_c, bot_c, pkt_c))); w_ = .115 if c_.name.startswith("pkt") else .085
        for _ in range(rnd.randint(3, 6)):
            if y > SY1 - .2: break
            put(c_, (SX1 - .42, y, z + .025), -90 + rnd.uniform(-6, 6)); put(c_, (SX1 - .28, y, z + .025), -90)
            if c_.name.startswith("tin") and rnd.random() < .7: put(c_, (SX1 - .42, y, z + .13), rnd.uniform(0, 90))
            y += w_
for k in range(7):  # sachets on strings under the lintel
    y = CY0 + .35 + k * .42
    if 7.0 < y < 8.2: continue
    rod("string", (SX - .05, y, 1.75), (SX - .05, y, 2.35), .002, dark)
    for j in range(6): o = box(-.004, -.035, 0, .004, .035, .08, tin[k % 5]); o.location = (SX - .056, y, 1.74 + j * .095); o.rotation_euler = (0, 0, R(rnd.uniform(-14, 14)))
BULBS = [lamp((SX + .9, y, 2.75), (SX + 1.4, y, 1), .35, 1, (1, .82, .58)) for y in (7.0, 9.2)]; tube = lit("tube", (1, .9, .72), 7); [box(SX + .8, y - .45, 2.8, SX + .86, y + .45, 2.85, tube) for y in (7.0, 9.2)]
borrow("fuel_film.py", 'im = Image.new("RGB", (600, 300)', "for k in range(32)")
NY = 7.35; cash4 = [notes(SX - .12 + k * .016, NY - .26 + k * .05, CTZ + .0006 + k * .0013, .0012, 78 + k * 9) for k in range(6)]  # six hundreds
def phone_(rows, glow_=1.3):
    im = Image.new("RGB", (500, 1040), (246, 248, 241)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 500, 190), fill=(22, 41, 28)); y = 95
    for q, size, c_, gap in rows: d.text((250, y), q, fill=c_, font=fo(size), anchor="mm", stroke_width=2, stroke_fill=c_); y += gap
    d.ellipse((165, 690, 335, 860), fill=(47, 122, 71)); d.line((205, 778, 238, 812, 298, 740), fill="white", width=20, joint="curve"); f_ = face("phone", .066, .14, picture("phone", im, glow_, .2)); f_.location = (0, -.0052, .006); return group("phone", [round_box((-.037, -.005, 0, .037, .004, .152), dark, .004), f_])
PH = phone_((("Payment in", 62, (248, 249, 245), 235), ("600.00", 128, (22, 41, 28), 110), ("cedis", 62, (76, 86, 78), 130), ("5 crates, half", 50, (76, 86, 78), 0))); PH.location = (SX - .2, NY + .42, CTZ + .006); PH.rotation_euler = (R(-90), 0, R(-62))
for i, (y, l_) in enumerate(((6.2, 0), (6.2, 1), (6.66, 0), (6.66, 1))): crate("full", (SX - .62, y, .1 + l_ * CH), 90 + (4 if l_ else -3))
for i, (y, l_) in enumerate(((9.95, 0), (9.95, 1), (9.95, 2), (10.4, 0), (10.4, 1))): crate("empty", (SX - .6, y, .1 + l_ * CH), 90 + (3 if l_ % 2 else -2))

# ---------- The office at the front of the warehouse: a desk, a laptop, the day book, the crate.
PX1, PY0, PY1 = 4.3, WY0, -4.1; wallm = paint("office", (.6, .62, .52), .75); wallg = paint("officeg", (.05, .14, .07), .6)
def part_(x0, y0, x1, y1, z0, z1): box(x0, y0, max(z0, .95) if z0 else .95, x1, y1, z1, wallm); z0 or box(x0, y0, .012, x1, y1, .95, wallg)
part_(.14, PY1 - .1, PX1, PY1, 0, 2.8); part_(PX1 - .1, PY0, PX1, -7.1, 0, 2.8); part_(PX1 - .1, -4.55, PX1 - .002, PY1 - .1, 0, 2.8); box(PX1 - .1, -7.1, .012, PX1, -4.55, .95, wallg); box(PX1 - .1, -7.1, .95, PX1, -4.55, 1.16, wallm); box(PX1 - .1, -7.1, 2.25, PX1, -4.55, 2.8, wallm); box(.14, PY0 + .1, .012, PX1, PY0 + .18, 2.8, wallm); box(.1, PY0, 2.8, PX1, PY1, 2.86, wallm)
box(.14, PY0, 1.0, .18, OY0, 2.8, wallm); box(.14, OY1, .012, .18, PY1, 2.8, wallm); box(.14, OY0, 2.2, .18, OY1, 2.8, wallm)
for y in (-7.1, -5.83, -4.58): box(PX1 - .12, y, 1.16, PX1 + .02, y + .05, 2.25, white)
for z in (1.13, 2.22): box(PX1 - .14, -7.1, z, PX1 + .04, -4.53, z + .05, white)
for y in (OY0, OY1): box(-.1, y - .05, 0, .2, y + .05, 2.2, amber)
box(-.1, OY0, 2.15, .2, OY1, 2.25, amber); DKX, DKY, DZ = 3.35, -5.75, .78
round_box((DKX - .45, DKY - 1.15, DZ - .04, DKX + .45, DKY + 1.15, DZ), plank, .008, "desk"); [box(DKX - .42, DKY + y, .012, DKX + .42, DKY + y + .04, DZ - .04, plank) for y in (-1.1, 1.06)]; box(DKX + .3, DKY - 1.1, .3, DKX + .33, DKY + 1.1, DZ - .04, plank)
OFFL = lamp((2.2, -5.7, 2.7), (2.6, -5.7, .7), .7, 1, (1, .87, .68)); box(1.9, -6.2, 2.77, 2.0, -5.2, 2.8, lit("officetube", (1, .92, .78), 6))
im = Image.new("RGB", (1640, 1040), (248, 249, 245)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 1640, 130), fill=(22, 41, 28)); d.text((60, 65), "Asafo Wholesale", fill=(237, 240, 232), font=fo(70), anchor="lm", stroke_width=2); d.text((1580, 65), "Close of day", fill=(169, 214, 160), font=fo(60), anchor="rm", stroke_width=1)
for x, title, rows in ((60, "Malt, crates", (("Came in", f"{IN}", 0), ("Out on the van", f"{OUT}", 0), ("Came back", f"{BACK}", 0), ("Short", "1", 1), ("On the shelf", f"{IN - OUT + BACK}", 2))), (870, "Money, cedis", (("Sold 27 crates", f"{SOLD * PRICE:,}", 0), ("Cash", f"{CASH:,}", 0), ("Mobile money", f"{MOMO:,}", 0), ("Rep owes", f"{PRICE}", 1), ("Counted", f"{CASH + MOMO:,}", 2)))):
    d.text((x, 196), title, fill=(76, 86, 78), font=fo(56), anchor="lm", stroke_width=1)
    for k, (q, v, hot) in enumerate(rows):
        y = 292 + k * 112; c_ = (169, 44, 30) if hot == 1 else (22, 41, 28); w_ = 3 if hot else 2
        if hot == 2: d.rounded_rectangle((x - 24, y - 50, x + 730, y + 50), 20, fill=(222, 236, 216))
        d.text((x, y), q, fill=c_, font=fo(66), anchor="lm", stroke_width=w_, stroke_fill=c_); d.text((x + 706, y), v, fill=c_, font=fo(78), anchor="rm", stroke_width=w_, stroke_fill=c_)
        if hot != 2: d.line((x, y + 55, x + 706, y + 55), fill=(214, 220, 210), width=3)
d.rounded_rectangle((36, 868, 1604, 1000), 34, fill=(31, 77, 46)); d.text((90, 934), "Stock and money agree", fill="white", font=fo(74), anchor="lm", stroke_width=2); d.line((1480, 932, 1512, 966, 1562, 902), fill=(169, 214, 160), width=16, joint="curve")
books = face("books", .385, .244, picture("books", im, .85)); books.location = (0, -.0012, .012); base = [round_box((-.2, -.25, 0, .2, .02, .016), alu, .006)] + [box(-.175 + i * .027, -.125 + j * .027, .016, -.153 + i * .027, -.103 + j * .027, .0185, dark) for i in range(13) for j in range(5)] + [box(-.055, -.235, .016, .055, -.155, .0166, steel)]
lid = group("lid", [round_box((-.2, 0, 0, .2, .008, .268), alu, .0035), books], (0, .022, .012)); lid.rotation_euler = (R(-16), 0, 0); LAP = group("laptop", [*base, lid], (DKX + .1, DKY + .22, DZ)); LAP.rotation_euler = (0, 0, R(-90 + 4))
im = Image.new("RGB", (1500, 1000), (243, 238, 222)); d = ImageDraw.Draw(im); pen = (28, 42, 110)
for y in range(150, 960, 74): d.line((40, y, 1460, y), fill=(178, 196, 214), width=3)
d.line((750, 0, 750, 1000), fill=(196, 188, 168), width=10); d.line((520, 60, 520, 960), fill=(214, 120, 120), width=3); d.line((1230, 60, 1230, 960), fill=(214, 120, 120), width=3)
for x, x1, rows in ((60, 700, (("Crates", ""), ("In", "80"), ("Van out", "40"), ("Sold", "27"), ("Back", "12"), ("Short", "1"))), (790, 1440, (("Cedis", ""), ("Cash", "3,900"), ("Mobile", "2,580"), ("Total", "6,480"), ("Rep owes", "240")))):
    for k, (q, v) in enumerate(rows): y = 112 + k * 148; d.text((x, y), q, fill=pen, font=fo(72), anchor="lm", stroke_width=1); d.text((x1, y), v, fill=pen, font=fo(80), anchor="rm", stroke_width=2)
bk = face("daybook", .42, .28, picture("daybook", im)); bk.rotation_euler = (R(-90), 0, 0); bk.location = (0, -.14, .0165); BOOK = group("book", [round_box((-.215, -.145, 0, .215, .145, .005), brand, .002), box(-.21, -.14, .005, .21, .14, .016, paint("pages", (.75, .72, .62), .9)), bk], (DKX - .1, DKY - .27, DZ)); BOOK.rotation_euler = (0, 0, R(-90 - 7))
pn = rod("pen", (0, 0, 0), (0, .14, 0), .0045, paint("penblue", (.02, .05, .3), .3)); pn.location = (DKX - .3, DKY - .02, DZ + .0045); pn.rotation_euler = (0, 0, R(-8))
notes(DKX - .28, DKY + .36, DZ, .0048, -96); tp = box(-.014, -.0385, 0, .014, .0385, .005, tape); tp.location = (DKX - .28, DKY + .36, DZ); tp.rotation_euler = (0, 0, R(84))  # 39 hundreds
crate("oursempty", (DKX + .08, DKY + .74, DZ), 84)
chair = put(asset("plastic_monobloc_chair_01"), (-.75, -3.6, 0), 60); put(asset("plastic_monobloc_chair_01"), (2.35, -6.9, .012), 120)
for k in range(9): put(PAL, (-14.6, 7.0, .146 * k), rnd.uniform(-3, 3))
for x, y, n_ in ((-14.9, 8.5, 4), (-14.5, 8.5, 3), (-14.9, 8.95, 5)): [crate("empty", (x, y, l_ * CH), 90) for l_ in range(n_)]

# ---------- People.
MAROON = (.24, .035, .02)
porter = Stand("attendant", (-.72, 1.25, 0), -86, "phone", 60, CARRY, (4, 2, 0), 4, (.1, .12, .16), [(crate("ours", (0, 0, 0)), (0, -.37, .72), 1)]); clerk0 = Stand("guard", (-2.15, 1.18, 0), 84, "phone", 120, NOTE, (0, 0, 2), 14, BRAND, noting()); during(0, SWAP["unload"], porter, clerk0)
clerk1 = Stand("guard", (4.45, -.62, .012), -12, "phone", 120, NOTE, (0, 0, 2), 12, BRAND, noting()); during(SWAP["unload"], SWAP["rack"], clerk1)
rep3 = Stand("attendant", (-1.02, 1.95, 0), -84, "phone", 60, CARRY, (4, 2, 0), 6, MAROON, [(crate("ours", (0, 0, 0)), (0, -.37, .72), 1)]); clerk3 = Stand("guard", (-.3, 1.1, 0), -62, "phone", 120, NOTE, (0, 0, 2), 8, BRAND, noting()); during(SWAP["van"], SWAP["shop"], rep3, clerk3)
rep4 = Stand("attendant", (SX - 1.05, 8.5, .1), 60, "phone", 60, CARRY, (4, 2, 0), 4, MAROON, [(crate("ours", (0, 0, 0)), (0, -.37, .72), 1)]); esi = Stand("keeper", (SX + .72, 7.75, .1), -90, "note", 20, dict(R=((-.24, -.5, CTZ - .1 + .07), (-.8, .5, -.2), (.1, -1, -.3), -62), L=((.2, -.5, CTZ - .1 + .07), (.8, .5, -.2), (-.1, -1, -.3), 62)), (7, 7, 5), 2); during(SWAP["shop"], SWAP["home"], rep4, esi)
clerk6 = Stand("guard", (-7.85, 4.3, 0), 52, "phone", 120, NOTE, (0, 0, 2), 6, BRAND, noting()); rep6 = Stand("attendant", (-6.75, 4.75, 0), -42, "phone", 60, both((.27, -.06, .86), (.9, .6, 0), (-.02, -.15, -1), 0), (0, 0, 0), 8, MAROON); during(SWAP["home"], 9, clerk6, rep6)
b1 = chalk("b1", "Delivery", (("Malt, crates", "", 0), ("Ordered", f"{IN}", 0), ("Counted", f"{IN}", 0), ("Missing", "0", 0)), (3.55, -1.9, .012), (1.5, 1.2, 0)); b3 = chalk("b3", "Van 1", (("Malt, crates", "", 0), ("Out", f"{OUT}", 0), ("Rep agrees", f"{OUT}", 0)), (-1.3, -.62, 0), (-6.2, -3.2, 0)); b6 = chalk("b6", "Van 1", (("Out", f"{OUT}", 0), ("Sold", f"{SOLD}", 0), ("Should be", f"{OUT - SOLD}", 0), ("Counted", f"{BACK}", 0), ("Short", "1", 1)), (-7.55, 1.72, 0), (-10.9, .9, 0))
during(0, SWAP["rack"], b1); during(SWAP["van"], SWAP["shop"], b3); during(SWAP["home"], 9, b6)
FLOOD = lamp((-.5, 1.8, 5.2), (-6.5, 2.5, .6), .5, 1, (1, .88, .68)); box(-.55, 1.5, 5.15, -.15, 2.1, 5.25, lit("flood", (1, .9, .72), 1)); floodm = bpy.data.materials["flood"]

# ---------- Light: fuel_film's skies and hours, with an evening sun that comes low over the street.
borrow("fuel_film.py", "SKIES = [", "EMIT = [", lambda t: t.replace("4k", "1k") if a.shot[0] == "q" else t)
SUN = [(0, 79, -72, 5.6, (1, .58, .28)), (.5, 70, -60, 6, (1, .74, .46)), (1.1, 40, -30, 4.8, (1, .95, .87)), (1.6, 56, -84, 4.6, (1, .8, .55)), (1.95, 66, -140, 6.5, (1, .56, .26)), (2.35, 77, -134, 2.2, (1, .42, .2)), (2.7, 90, -132, 0, (1, .4, .2)), (3, 90, -132, 0, (1, .4, .2))]

# ---------- The camera. at, aim, lens, f-stop, exposure, hour; tall screens get their own framing.
STOPS = [dict(zip(("at", "aim", "lens", "stop", "ev", "hour", "tall", "up"), q)) for q in (
    ((-7.9, -5.6, 1.5), (-1.95, 2.4, 2.65), 24, 8, .25, 0, ((-5.0, -6.6, 1.5), (-1.9, 1.6, 1.5), 28), .07),             # the lorry at the door
    ((1.5, 1.2, 1.55), (4.5, -1.5, 1.02), 27, 5.6, .5, .3, ((1.35, 1.5, 1.6), (4.1, -1.5, 1.1), 27), -.13),             # counted in against the order
    ((8.0, -2.1, 1.5), (11.3, .25, 1.25), 27, 5.6, .5, .5, ((8.7, -2.3, 1.45), (11.15, .4, 1.4), 27), -.12),              # in its place
    ((-6.2, -3.2, 1.55), (-1.7, 1.75, 1.25), 27, 8, .1, .7, ((-5.2, -4.35, 1.55), (-.82, 1.38, 1.25), 28), -.13),           # out on the van
    ((-26.2, 2.2, 1.6), (-21.9, 7.35, 1.35), 27, 8, .2, 1.1, ((-26.0, 2.6, 1.6), (-21.7, 7.7, 1.35), 27), -.12),          # sold
    ((-5.3, -4.9, 1.55), (-5.9, 3, 1.35), 27, 8, .45, 1.95, ((-7.4, -4.6, 1.6), (-6.0, 3, 1.35), 28), -.12),             # the empties come home
    ((-10.9, .9, 1.75), (-7.05, 3.15, 1.25), 27, 5.6, .6, 2.35, ((-11.8, .45, 1.75), (-7.05, 2.95, 1.2), 27), -.13),    # counted in by somebody else
    ((1.72, -5.72, 1.52), (3.25, -5.42, .95), 27, 4, .3, 2.9, ((1.5, -5.57, 1.66), (3.25, -5.42, .95), 27), -.12))]         # the day agrees
for q in STOPS:
    if TALL: q["at"], q["aim"], q["lens"] = q["tall"]
    q["at"], q["aim"] = Vector(q["at"]), Vector(q["aim"])
VIA = [[(-3.6, -3.0, 1.6), (-.9, -.35, 1.6)], [(4.4, 1.25, 1.75), (6.6, -.5, 1.7)], [(6.0, -.3, 1.75), (2.6, .2, 1.75), (-.3, -.55, 1.7)], [(-13, -4.2, 2.1), (-22, -2.4, 1.8)], [(-22, -2.8, 1.9), (-13, -5.0, 1.8)], [(-9.2, -3.6, 1.8)], [(-6.6, -3.6, 1.7), (-1.3, -5.78, 1.6)]]
SWING = {3: 34}  # degrees the view turns further to the left halfway, so the van is out of sight when it changes place
borrow("fuel_film.py", "def flow(", "def shot("); cam = camera(30, 4); cam.data.clip_end = 9000; cam.data.clip_start = .03; s.render.motion_blur_shutter = .25; s.render.fps = 24
def part(u, p, q): return flow((u - p) / (q - p))
def heading(v): return math.atan2(v.y, v.x), math.asin(v.normalized().z)
def shot(f):
    """Camera at a frame. A rest drifts out and back the same way, so its second half is its first half backwards and need not be rendered."""
    i, u, r = where(f); A = STOPS[i]
    if not u: at, aim = A["at"], A["aim"]; far = (aim - at).length; right = (aim - at).cross(Vector((0, 0, 1))).normalized(); k = (1 - math.cos(2 * math.pi * r / LOOP)) / 2 * far * .022; return at + right * k + Vector((0, 0, k * .2)), aim, A["lens"], A["stop"], A["ev"], A["hour"], far
    B = STOPS[i + 1]; at = bend([A["at"], *VIA[i], B["at"]], u); va, vb = A["aim"] - A["at"], B["aim"] - B["at"]; far = mix(va.length, vb.length, u); (h0, p0), (h1, p1) = heading(va), heading(vb); h1 += math.tau * round((h0 - h1) / math.tau); h = mix(h0, h1, u) + R(SWING.get(i, 0)) * math.sin(math.pi * u) ** 2; p_ = mix(p0, p1, u) * (1 - .5 * math.sin(math.pi * u) ** 2); d = Vector((math.cos(h) * math.cos(p_), math.sin(h) * math.cos(p_), math.sin(p_))); q = lambda n: mix(A[n], B[n], u); return at, at + d * far, q("lens"), 1 / mix(1 / A["stop"], 1 / B["stop"], u), q("ev"), q("hour"), far
STANDS = [(z, t0, t1) for z in (porter, clerk0, clerk1, rep3, clerk3, rep4, esi, clerk6, rep6) for q, t0, t1 in WHEN if q is z.who]
def van_at(f):
    """Where the van stands, which way it looks, how far its wheels have turned."""
    i, u, r = where(f); t = i + u
    if t < SWAP["shop"]: d = 7.5 * part(u, .12, .85) if i == 3 else 0; return (-4.6 - d, 3.0, 0), 180, d
    if t < SWAP["home"]: return (-25.3, 11.0, -.02), 90, 20
    return (-4.3, 3.0, 0), 0, 40
def move(f):
    at, turn, d = van_at(f); VAN.location = at; VAN.rotation_euler = (0, 0, R(turn))
    for w_ in VWH: w_.rotation_euler = (0, d / .335, 0)
hour_mix = lambda h, *ks: next((mix(p[1], q[1], (h - p[0]) / (q[0] - p[0])) for p, q in zip(ks, ks[1:]) if h <= q[0]), ks[-1][1])
def set_frame(f):
    f = int(f); i, u, r = where(f); t = i + u; at, aim, lens, stop, ev, hour, far = shot(f); cam.data.lens = lens; cam.data.shift_x = 0 if TALL else -.13; cam.data.shift_y = mix(STOPS[i]["up"], STOPS[min(N - 1, i + 1)]["up"], u) if TALL else 0; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = stop; cam.data.dof.focus_distance = far
    for o in (cam, VAN, *VWH): o.animation_data_clear()
    look(cam, at, aim); move(f); s.render.use_motion_blur = u > 0
    if u:
        prev = None
        for k, q in ((0, f - 1), (1, f), (2, f + 1)):
            q = max(0, min(TOTAL - 1, q)); q = f if van_at(q)[1] != van_at(f)[1] else q; p = shot(q); look(cam, p[0], p[1]); e = cam.rotation_euler.copy(); move(q)
            if prev: e.make_compatible(prev)
            cam.rotation_euler = e; prev = e; cam.keyframe_insert("rotation_euler", frame=k); cam.keyframe_insert("location", frame=k); VAN.keyframe_insert("location", frame=k); [w_.keyframe_insert("rotation_euler", frame=k) for w_ in VWH]
        s.frame_set(1)
    for o, t0, t1 in WHEN: o.hide_render = not t0 <= t < t1
    gap = 0 if t < 5 else part(u, .45, .95) if i == 5 else 1; MISS.inputs[0].default_value = gap * .92; GHOST.hide_render = gap <= 0; MISSE.inputs[1].default_value = .5
    s.view_settings.exposure = ev; j = min(2, int(hour)); g = hour - j
    for n_, (b, k) in enumerate(BG): b.inputs[1].default_value = k * ((1 - g) if n_ == j else g if n_ == j + 1 else 0)
    el, az, power, col_ = by_hour(hour); sun.rotation_euler = (R(el), 0, R(az)); sun.data.energy = power; sun.data.color = col_; night = max(0, min(1, (hour - 1.95) / .7)); day = hour_mix(hour, (0, .25), (.5, .8), (1.1, 1), (1.95, .4), (2.5, .05), (3, 0))
    if T:
        thick, tone = haze_by(hour); T["haze"].inputs[1].default_value = T["m1"].inputs[1].default_value = T["THICK"] * thick * 2.4; T["em"].inputs["Color"].default_value = (*tone, 1)
    for d, e in TOWNLAMPS: d.energy = e * night
    for q, e in TOWNEMIT: q.default_value = e * max(.12, night)
    for q in BAYS: q.data.energy = 95
    for q in SKYLAMPS: q.data.energy = 130 * day
    SKYL.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 2.2 * day + .01
    for q in BULBS: q.data.energy = 80
    OFFL.data.energy = 55; FLOOD.data.energy = hour_mix(hour, (0, 160), (.5, 0), (1.95, 0), (2.35, 330), (3, 420)); floodm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = hour_mix(hour, (0, 9), (.5, .2), (1.95, .2), (2.35, 12), (3, 14)); glow(VANL, 0)
    rest = (1 - math.cos(2 * math.pi * r / LOOP)) / 2 if not u else 0
    for z, t0, t1 in STANDS:
        if t0 <= t < t1: z.pose(rest)
    bpy.context.view_layer.update()
def clear_way():
    """Says where the camera comes nearer than 40 cm to anything, or passes through it."""
    n_ = 0
    for f in range(LOOP, TOTAL - 1):
        if not where(f)[1]: continue
        set_frame(f); dg = bpy.context.evaluated_depsgraph_get(); p = shot(f)[0]
        for d in (shot(f + 1)[0] - p, *(Vector(q) * .4 for q in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, -1), (0, 0, 1)))):
            hit, w_, _, _, o_, _ = s.ray_cast(dg, p, d.normalized(), distance=max(.05, d.length)) if d.length > 1e-5 else (0,) * 6
            if hit and not o_.hide_render: n_ += 1; print("CLOSE", f, round(where(f)[0] + where(f)[1], 2), o_.name, round((w_ - p).length, 2), [round(q, 1) for q in p]); break
    print("way checked,", n_, "close")
QUICK = a.shot[0] == "q"; a.shot = a.shot[1:] if QUICK else a.shot
if QUICK: s.cycles.max_bounces = 5; s.cycles.adaptive_threshold = .08
if a.shot == "check": set_frame(0); clear_way(); a.frames = "0"; a.shot = "film"
if a.shot == "stops": a.frames = ",".join(str(int(float(i)) * (LOOP + MOVE) + (LOOP + round(float(i) % 1 * MOVE) if "." in i else 0)) for i in a.frames.split(","))
a.shot = "t" if TALL else "w"; s.frame_set(1); print("OBJECTS", len(s.objects)); render(a, lambda t: set_frame(round(t * (TOTAL - 1))), TOTAL)

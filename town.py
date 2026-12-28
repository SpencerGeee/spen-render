"""Spentech's film: one town at lamp time and the five businesses in it. Down the high street from the shop to the farm, then up until every light is in view.
python town.py --shot film --size 1280x720 --spp 40 --frames 0,1,2 --out out     (--shot stops takes stage numbers)
Same clock as the farm film: each stage rests for LOOP frames, then MOVE frames carry the camera on. 1 unit = 1 m, y runs north, the street rises gently to the east.
The estate and town come from estate_world.py, the farm from farm.py; the shop, the gate and the station are built here."""
import sys, types
from pathlib import Path
from kit import *
import random
LOOP, MOVE, N = 60, 48, 7; TOTAL = N * LOOP + (N - 1) * MOVE
a = args(); W, H = map(int, a.size.split("x")); TALL = H > W; rnd = random.Random(5)
road = lambda x: 7.6 + .1 * x  # the middle of the high street
SHOP, GATE, STN, FARM = Vector((-60, road(-60) + 6.2, 0)), Vector((66, road(66) + 8, 0)), Vector((98, road(98) + 7, 0)), Vector((150, road(150) + 14, 0))

# ---------- The estate and the town around it, with their lamps and windows lit.
src = (ROOT / "estate_world.py").read_text(encoding="utf8"); src = src[:src.index('if J == "geo"')].replace("p_.parse_args()", 'p_.parse_args(["--light", "lamp", "--job", "town_film"])')
E = dict(__name__="estate_world", __file__=str(ROOT / "estate_world.py")); exec(compile(src, "estate_world.py", "exec"), E); s = E["sc"]
G = E["G0"] + .02  # floors stand just above the plots
for q in (SHOP, GATE, STN, FARM): q.z = G
clear = [(SHOP.x, SHOP.y + 5, 17), (GATE.x, GATE.y + 8, 17), (STN.x, STN.y + 9, 25), (FARM.x + 14, FARM.y + 8, 46)]
free = lambda x, y, pad=0: all((x - p) ** 2 + (y - q) ** 2 > (r + pad) ** 2 for p, q, r in clear)
keep = [q for q in E["SPOT"] if free(q[1], -q[2], 6)]; E["SPOT"][:] = keep; E["TREES"][:] = [t for t in E["TREES"] if t["k"] not in ("grass", "shrub") and free(t["p"][0], -t["p"][2])]
E["daylight"] = lambda: None; E["scene"](4, gmap="near")
far, *_ = E["ground"](E["FAR"], 2048, False); far.location.z -= .03
for x, y, z in E["LAMPS"]:
    l_ = bpy.data.lights.new("lamp", "SPOT"); l_.energy = 420; l_.spot_size = R(150); l_.spot_blend = .9; l_.shadow_soft_size = .14; l_.color = (1, .62, .32); o = bpy.data.objects.new("lamp", l_); s.collection.objects.link(o); o.location = (x, -z, y - .05)

# ---------- The farm at the edge of town.
before = set(bpy.data.objects); fsrc = (ROOT / "farm.py").read_text(encoding="utf8"); fsrc = fsrc[:fsrc.index("# ---------- The camera")].replace("s = reset()", "s = bpy.context.scene")
F = dict(__name__="farm", __file__=str(ROOT / "farm.py")); exec(compile(fsrc, "farm.py", "exec"), F)
for o in F["LAMPS"]: o.data.energy = 30
gone = set(); hold = bpy.data.objects.new("farm", None); s.collection.objects.link(hold)
for o in [o for o in bpy.data.objects if o not in before and o is not hold]:
    if o.name.startswith("ground") or o.type == "LIGHT" and o.data.type == "SUN": bpy.data.objects.remove(o); continue
    if o.parent is None and o.name in s.objects:
        if (o.location.x - 16) ** 2 + (o.location.y - 5) ** 2 > 44 ** 2 and not any(q.type == "ARMATURE" for q in (o, *o.children_recursive)): gone.add(o.name); continue
        o.parent = hold
F["HENS"][:] = [h for h in F["HENS"] if h[0].name not in gone]
for o in [bpy.data.objects[q] for q in gone]: bpy.data.objects.remove(o)
hold.location = FARM - Vector((8, 0, 0)); F["glow"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 60
earth = F["earth"]; ring = [(math.cos(i / 48 * TAU) * (43 + 2 * math.sin(i * 1.7)) + FARM.x + 8, math.sin(i / 48 * TAU) * (30 + 2 * math.sin(i * 2.3)) + FARM.y + 8, G + .012) for i in range(48)] if (TAU := 2 * math.pi) else []
mesh("yard", ring, [tuple(range(48))], earth)

# ---------- Things the three new places share.
conc, wall, iron, plank = F["conc"], F["wall"], F["roof"], F["post"]
paint = lambda n, c, r=.45: mat(n, c, r)
def lit(n, c, p): return mat(n, (0, 0, 0), .5, 0, Emission_Color=(*c, 1), Emission_Strength=p)
def lamp(at_, w, col=(1, .74, .46), size=.5, kind="AREA", aim=None):
    at = Vector(at_) + Vector((0, 0, G)); l_ = bpy.data.lights.new("l", kind); l_.energy = w; l_.color = col
    if kind == "AREA": l_.size = size
    else: l_.shadow_soft_size = size
    o = bpy.data.objects.new("l", l_); s.collection.objects.link(o); o.location = at
    if aim: o.rotation_euler = (Vector(aim) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    return o
def words(t, at_, size, m, turn=0, deep=.03):
    at = Vector(at_) + Vector((0, 0, G))
    c = bpy.data.curves.new(t, "FONT"); c.body = t; c.size = size; c.extrude = deep; c.align_x = "CENTER"; c.align_y = "CENTER"; o = bpy.data.objects.new(t, c); s.collection.objects.link(o); o.location = at; o.rotation_euler = (R(90), 0, R(turn)); c.materials.append(m); return o
def B(o3, x0, y0, z0, x1, y1, z1, m): return box(o3.x + x0, o3.y + y0, o3.z + z0, o3.x + x1, o3.y + y1, o3.z + z1, m)
glass = mat("shopglass", (.9, .95, .95), .03, 0, Transmission_Weight=1, IOR=1.45)
white, dark, green, deep = paint("white", (.75, .74, .7)), paint("dark", (.03, .032, .036)), paint("green", (.045, .19, .08)), paint("deepgreen", (.02, .075, .032))

# ---------- The shop: an open front, full shelves, a till, goods by the door.
P = SHOP; B(P, -6, -1.6, -.4, 6, 8, .16, conc); B(P, -6, 7.8, .16, 6, 8, 4, wall)
for x in (-6, 5.8): B(P, x, 0, .16, x + .2, 8, 4, wall)
B(P, -6, 0, 3.15, 6, .22, 4.6, green); B(P, -6.2, -.1, 4.55, 6.2, 8.2, 4.75, conc); words("Asafo Provisions", (P.x, P.y - .03, 3.88), .78, lit("sign", (1, .93, .78), 5))
for i in range(12): mesh("awn", [(P.x - 6 + i, P.y, G + 3.12), (P.x - 5 + i, P.y, G + 3.12), (P.x - 5 + i, P.y - 1.7, G + 2.62), (P.x - 6 + i, P.y - 1.7, G + 2.62)], [(0, 1, 2, 3)], white if i % 2 else green)
packs = [mat(f"p{i}", c, .38, 0, Coat_Weight=.3) for i, c in enumerate(((.55, .06, .04), (.72, .42, .05), (.05, .16, .42), (.75, .72, .62), (.08, .3, .12), (.5, .2, .06), (.68, .1, .22), (.12, .36, .42)))]
def shelf(x0, x1, y, depth, tiers=5):
    for t in range(tiers + 1): B(P, x0, y, .3 + t * .52, x1, y + depth, .33 + t * .52, white)
    for x in (x0, x1 - .04): B(P, x, y, .16, x + .04, y + depth, .33 + tiers * .52, dark)
    for t in range(tiers):
        x = x0 + .07
        while x < x1 - .2:
            w_, h_, m = rnd.uniform(.09, .24), rnd.uniform(.2, .42), rnd.choice(packs)
            for _ in range(rnd.randint(2, 5)):
                if x + w_ > x1 - .05: break
                B(P, x, y + .02, .33 + t * .52, x + w_ - .008, y + rnd.uniform(.2, depth - .03), .33 + t * .52 + h_, m); x += w_
shelf(-5.7, 5.7, 7.3, .45, 6); shelf(-5.7, -1.2, 4.6, .5, 4); shelf(1.6, 5.7, 4.6, .5, 4)
B(P, .3, 1.5, .16, 3.7, 2.2, 1.1, plank); B(P, .24, 1.44, 1.1, 3.76, 2.26, 1.16, white); B(P, 2.6, 1.7, 1.16, 3.1, 2.0, 1.2, dark); till = B(P, 2.58, 1.86, 1.2, 3.12, 1.9, 1.56, dark); B(P, 2.61, 1.852, 1.23, 3.09, 1.86, 1.53, lit("till", (.75, .92, .8), 3))
for i, (x, y, k) in enumerate(((-4.6, -.6, 5), (-3.9, -.7, 3), (-4.4, .3, 4), (4.6, -.5, 4), (5.2, .2, 6), (3.9, -.9, 2))):
    for t in range(k): B(P, x - .3, y - .22, .17 + t * .3, x + .3, y + .22, .46 + t * .3, packs[(i + t // 3) % 8] if i % 2 else plank)
for x in (-3.6, 0, 3.6):
    for y in (1.6, 5.6): B(P, x - .6, y - .06, 3.6, x + .6, y + .06, 3.66, lit("tube", (1, .93, .8), 14)); lamp((P.x + x, P.y + y, 3.55), 95, (1, .88, .68), 1.1)

# ---------- The gate: a walled compound, a cabin, a barrier, a guard on post.
P = GATE; B(P, -13, 0, 0, -4.2, .25, 2.5, wall); B(P, 4.2, 0, 0, 13, .25, 2.5, wall); B(P, -13, -.05, 2.5, -4.2, .3, 2.62, conc); B(P, 4.2, -.05, 2.5, 13, .3, 2.62, conc); B(P, -4.2, -2.9, -.7, 6.4, 14, .05, conc)
for x in (-4.6, 4.2): B(P, x, -.15, 0, x + .4, .4, 3.1, wall); B(P, x - .08, -.23, 3.1, x + .48, .48, 3.22, conc); B(P, x + .1, .02, 3.22, x + .3, .22, 3.5, lit("post", (1, .8, .52), 26)); lamp((P.x + x + .2, P.y - .3, 3.4), 45, size=.1, kind="POINT")
Q = P + Vector((5.6, -3.2, 0)); B(Q, 0, 0, -.4, 2.4, 2.4, .18, conc)
for x0, x1, z0, z1 in ((0, 2.4, .18, 1.05), (0, .14, 1.05, 2.5), (2.26, 2.4, 1.05, 2.5), (0, 2.4, 2.3, 2.6)): B(Q, x0, 0, z0, x1, .1, z1, white); B(Q, x0, 2.3, z0, x1, 2.4, z1, white)
B(Q, 0, 0, .18, .1, 2.4, 1.05, white); B(Q, 0, 0, 2.3, .1, 2.4, 2.6, white); B(Q, 2.3, 0, .18, 2.4, 2.4, 2.6, white); B(Q, -.35, -.45, 2.6, 2.75, 2.75, 2.74, dark); B(Q, .14, .03, 1.05, 2.26, .05, 2.3, glass)
B(Q, .3, 1.5, .95, 2.1, 2.2, 1.0, plank); B(Q, .9, 1.9, 1.0, 1.5, 1.94, 1.4, lit("cctv", (.55, .72, 1), 4)); lamp((Q.x + 1.2, Q.y + 1.2, 2.25), 40, (1, .86, .66), .6)
B(P, 3.4, -1.3, 0, 3.75, -.95, 1.1, dark); arm = [B(P, 3.4 - (i + 1) * .75, -1.16, .93, 3.4 - i * .75, -1.09, 1.05, paint("red", (.6, .03, .02)) if i % 2 else white) for i in range(10)]
for x in (-11, -8, 8, 11): lamp((P.x + x, P.y - .5, 2.45), 16, size=.08, kind="POINT"); B(P, x - .1, -.12, 2.3, x + .1, 0, 2.42, lit("w", (1, .78, .5), 18))
flats = B(P, -9, 15, 0, 9, 25, 10.5, paint("render", (.5, .43, .33), .85))
for f_ in range(3):
    for i in range(6): B(P, -8 + i * 2.8, 14.95, 1.2 + f_ * 3.3, -6.4 + i * 2.8, 15.02, 2.7 + f_ * 3.3, lit(f"win{f_}{i}", rnd.choice(((1, .66, .36), (1, .6, .28))), 1.0) if rnd.random() < .7 else mat("off", (.015, .02, .03), .08)); B(P, -8.2 + i * 2.8, 14.2, .95 + f_ * 3.3, -6.2 + i * 2.8, 15, 1.05 + f_ * 3.3, conc)

# ---------- The station: a lit canopy, two islands, four pumps, a small shop behind.
P = STN; B(P, -17, -2.4, -.4, 17, 16, .05, conc); can = B(P, -10, 0, 5.1, 10, 9.5, 5.2, white); pink = lit("fascia", (1, .1, .26), 2.6)
for q in ((-10, -.06, 10, .06), (-10, 9.44, 10, 9.56), (-10.06, 0, -9.94, 9.5), (9.94, 0, 10.06, 9.5)): B(P, q[0], q[1], 5.1, q[2], q[3], 5.95, white); B(P, q[0] - .012, q[1] - .012, 5.22, q[2] + .012, q[3] + .012, 5.42, pink)
words("Odwira Fuels", (P.x - 5.2, P.y - .1, 5.68), .46, dark)
for x in (-6.5, 6.5): B(P, x - .22, 4.5, 0, x + .22, 4.95, 5.1, white)
for x in (-7.5, -2.5, 2.5, 7.5):
    for y in (2.4, 7): B(P, x - .5, y - .5, 5.04, x + .5, y + .5, 5.1, lit("can", (1, .96, .88), 20)); lamp((P.x + x, P.y + y, 5.0), 150, (1, .94, .84), .9)
numb = lit("num", (.7, 1, .85), 5)
for cx in (-4.2, 4.2):
    B(P, cx - 2.4, 4.1, .05, cx + 2.4, 5.4, .22, conc)
    for dx in (-1.2, 1.2):
        x = cx + dx; B(P, x - .42, 4.45, .22, x + .42, 5.05, 1.95, white); B(P, x - .43, 4.43, .22, x + .43, 5.07, .75, paint("pumpred", (.55, .02, .1))); B(P, x - .34, 4.42, 1.28, x + .34, 4.46, 1.78, dark); words("402.50", (P.x + x, P.y + 4.41, 1.62), .15, numb, deep=.002); words("26.8", (P.x + x, P.y + 4.41, 1.42), .13, numb, deep=.002)
        for q in (-.47, .43): B(P, x + q, 4.6, .9, x + q + .05, 4.72, 1.35, dark)
        cv = bpy.data.curves.new("hose", "CURVE"); cv.dimensions = "3D"; cv.bevel_depth = .022; sp = cv.splines.new("BEZIER"); sp.bezier_points.add(2)
        for bp, c in zip(sp.bezier_points, ((x + .46, 4.6, 1.8), (x + .62, 4.3, .5), (x + .47, 4.58, 1.2))): bp.co = c; bp.handle_left_type = bp.handle_right_type = "AUTO"
        ho = bpy.data.objects.new("hose", cv); s.collection.objects.link(ho); ho.location = P; cv.materials.append(dark)
B(P, -9, 13, 0, 9, 17.5, 3.6, wall); B(P, -9.2, 12.4, 3.6, 9.2, 17.7, 3.85, dark)
for i in range(6): B(P, -8.4 + i * 2.8, 12.97, .4, -6 + i * 2.8, 13.02, 3, lit(f"sw{i}", (1, .74, .42), 1.5)); B(P, -8.4 + i * 2.8, 12.94, 1.1 + .5 * (i % 2), -6 + i * 2.8, 12.97, 1.16 + .5 * (i % 2), dark)
B(P, 13.2, -1.6, 0, 15.6, -1.3, 6.4, dark)
for i, (t, c) in enumerate((("15.00", (.55, .02, .1)), ("15.86", (.62, .4, .03)), ("17.20", (.03, .15, .4)))): B(P, 13.35, -1.64, 4.9 - i * 1.25, 15.45, -1.6, 5.95 - i * 1.25, paint(f"pr{i}", c)); words(t, (P.x + 14.4, P.y - 1.66, 5.42 - i * 1.25), .72, lit("pn", (1, .95, .85), 5), deep=.004)

# ---------- Cars and people.
def model(path, at, turn, scale=1.0, tail=True):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(ROOT / path)); new = [o for o in bpy.data.objects if o not in old]; e = bpy.data.objects.new("m", None); s.collection.objects.link(e)
    for o in new:
        if o.parent is None: o.parent = e
    bpy.context.view_layer.update(); pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]; lo, hi = [min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)]; print("SIZE", path, [round(h - l, 2) for l, h in zip(lo, hi)])
    k = scale / max(hi[0] - lo[0], hi[1] - lo[1]); in_ = bpy.data.objects.new("c", None); s.collection.objects.link(in_); in_.parent = e
    for o in new:
        if o.parent is e: o.parent = in_
    in_.location = (-(lo[0] + hi[0]) / 2 * k, -(lo[1] + hi[1]) / 2 * k, -lo[2] * k); in_.scale = (k, k, k); e.location = at; e.rotation_euler = (0, 0, R(turn)); return e
CARS = [model("estate_assets/sedan/sedan.glb", (STN.x - 4.4, STN.y + 2.7, G + .05), 0, 4.6), model("estate_assets/taxi/taxi.glb", (SHOP.x + 11, road(SHOP.x + 11) + 2.7, .03), 185.7, 4.5), model("estate_assets/sedan/sedan.glb", (24, road(24) - 2.7, .03), 5.7, 4.6)]
person = F["person"]; keeper = person("buyer", (SHOP.x + 1.7, SHOP.y + 2.85, G + .16), 0, "talk", 30); shopper = person("keeper", (SHOP.x + 1.2, SHOP.y + .55, G + .16), 172, "idle", 0)
has = (ROOT / "farm_assets/guard-raw.glb").exists(); guard = person("guard" if has else "attendant", (GATE.x + 2.3, GATE.y - 2.1, G + .05), 18, "idle" if has else "phone", 0); pump = person("attendant", (STN.x - 1.9, STN.y + 3.5, G + .05), -60, "phone", 60)

# ---------- What hides the edge of the world: land to the horizon, low hills, woods, trees and grass between the houses, evening haze.
land = mat("land", (.075, .062, .03), .95); disc = mesh("landfar", [(math.cos(i / 96 * 6.28319) * 3600, math.sin(i / 96 * 6.28319) * 3600, -.6) for i in range(96)], [tuple(range(96))], land, 0)
hv, hf = [], []
for i in range(180):
    q = i / 180 * 2 * math.pi; tall_ = 34 + 22 * math.sin(q * 3 + 1) + 13 * math.sin(q * 7 + 2) + 7 * math.sin(q * 17); hv += [(60 + math.cos(q) * d, 10 + math.sin(q) * d, z) for d, z in ((760, -2), (1050, max(9, tall_) * .72), (1350, max(12, tall_) * 1.25), (1900, -2))]
for i in range(180):
    for j in range(3): k = (i + 1) % 180; hf.append((i * 4 + j, i * 4 + j + 1, k * 4 + j + 1, k * 4 + j))
mesh("hills", hv, hf, mat("hill", (.03, .042, .02), .95))
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
def bare(x, y, pad):
    """True where only open plot lies below, so no tree stands in a road or a roof."""
    for dx, dy in ((0, 0), (pad, 0), (-pad, 0), (0, pad), (0, -pad)):
        ok, at, _, _, o, _ = s.ray_cast(dg, Vector((x + dx, y + dy, 70)), Vector((0, 0, -1)))
        if not ok or not o.name.startswith("ground") or at.z < E["G0"] - .06: return False
    return True
for m in E["LIT"]:  # windows glow warm, not white
    q = m.node_tree.nodes["Principled BSDF"].inputs; q["Emission Strength"].default_value *= .4; q["Emission Color"].default_value = (1, .6, .28, 1)
for m in {m for c in F["tuftc"] for o in c.all_objects for m in getattr(o.data, "materials", []) if m and m.use_nodes}:
    q = next((x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"), None)
    if q and q.inputs["Base Color"].links: h = m.node_tree.nodes.new("ShaderNodeHueSaturation"); h.inputs["Value"].default_value = 2.6; m.node_tree.links.new(q.inputs["Base Color"].links[0].from_socket, h.inputs["Color"]); m.node_tree.links.new(h.outputs[0], q.inputs["Base Color"])
wood, scrub, tufts = F["trees"], F["bush"], F["tuftc"]; put = F["put"]; n_ = 0
for _ in range(1500):
    x, y = rnd.uniform(-150, 250), rnd.uniform(-95, 150)
    if n_ < 230 and free(x, y) and bare(x, y, 2.6): put(rnd.choice(wood), (x, y, G - .08), rnd.uniform(0, 360), rnd.uniform(.45, .95)); n_ += 1
print("TREES", n_)
for _ in range(900):
    q, d = rnd.uniform(0, 2 * math.pi), rnd.uniform(0, 1) ** .7 * 330 + 190; x, y = 55 + math.cos(q) * d * 1.15, 15 + math.sin(q) * d
    if abs(y - road(x)) > 9 and (x < -150 or x > 235 or abs(y - 20) > 118): put(rnd.choice(wood), (x, y, -.3), rnd.uniform(0, 360), rnd.uniform(1.1, 2.2))
for cx, cy, spread, n in ((SHOP.x, SHOP.y, 17, 1500), (GATE.x, GATE.y + 5, 16, 1500), (STN.x, STN.y + 6, 24, 1300), (FARM.x, FARM.y - 5, 17, 3000), (0, 2, 26, 2200)):
    for _ in range(n):
        x, y = rnd.gauss(cx, spread), rnd.gauss(cy, spread * .8)
        if bare(x, y, .25): put(rnd.choice(tufts) if rnd.random() < .985 else rnd.choice(scrub), (x, y, G - .04), rnd.uniform(0, 360), rnd.uniform(.5, 1.2))
hz = bpy.data.materials.new("haze"); hz.use_nodes = True; nt = hz.node_tree; nt.nodes.clear(); out_ = nt.nodes.new("ShaderNodeOutputMaterial"); lp = nt.nodes.new("ShaderNodeLightPath"); ab, em, ad = nt.nodes.new("ShaderNodeVolumeAbsorption"), nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeAddShader"); ab.inputs["Color"].default_value = (0, 0, 0, 1)
def times(v): m = nt.nodes.new("ShaderNodeMath"); m.operation = "MULTIPLY"; m.inputs[1].default_value = v; nt.links.new(lp.outputs["Is Camera Ray"], m.inputs[0]); return m
THICK = .0012; m1, haze = times(THICK), times(THICK); nt.links.new(m1.outputs[0], ab.inputs["Density"]); nt.links.new(haze.outputs[0], em.inputs["Strength"]); em.inputs["Color"].default_value = (.3, .2, .17, 1); nt.links.new(ab.outputs[0], ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], out_.inputs["Volume"])
air = box(-3400, -3400, -40, 3400, 3400, 260, hz, "air")

# ---------- Light: the last of the sun, a deepening sky.
bg = sky("qwantani_dusk_2_puresky", "4k", .5, 263, (1, .9, .94)); sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); s.collection.objects.link(sun); sun.data.angle = R(3); sun.data.color = (1, .5, .26); sun.rotation_euler = (R(83), 0, R(218))
s.view_settings.look = "AgX - Medium High Contrast"; s.cycles.max_bounces = 7; s.cycles.transparent_max_bounces = 48; s.cycles.adaptive_threshold = .035; s.cycles.use_light_tree = True

# ---------- The camera. at, aim, lens, exposure; tall screens get their own framing.
def P_(o3, x, y, z): return Vector((o3.x + x, o3.y + y, o3.z + z))
O = Vector((0, 0, 0))
STOPS = [
    dict(at=(-112, -52, 30), aim=(-10, 22, 2), lens=30, ev=1.0, hour=0, tall=((-104, -40, 27), (-42, 14, 6), 26)),
    dict(at=P_(SHOP, -4.6, -9.6, 1.9), aim=P_(SHOP, .6, 2, 1.95), lens=30, ev=.45, hour=.15, tall=(P_(SHOP, -3, -11, 1.9), P_(SHOP, 1, 2, 2.4), 25)),
    dict(at=(-13, road(-13) + .2, 2.5), aim=(4.5, -3.4, 3.1), lens=27, ev=1.15, hour=.3, tall=((-12.5, road(-12) + 1.4, 2.6), (1.5, -3.5, 4.4), 24)),
    dict(at=P_(GATE, -4.2, -8.8, 1.75), aim=P_(GATE, 2.6, 0, 1.75), lens=32, ev=.95, hour=.45, tall=(P_(GATE, -1.6, -8.6, 1.7), P_(GATE, 2.6, 0, 2.2), 27)),
    dict(at=P_(STN, -14.5, -7.2, 2.1), aim=P_(STN, 1, 6, 2.6), lens=28, ev=.3, hour=.6, tall=(P_(STN, -10.5, -9.5, 2.0), P_(STN, -1.4, 5, 3.3), 24)),
    dict(at=P_(FARM, -19.5, -9.4, 2.5), aim=P_(FARM, -1, 2.4, 1.9), lens=30, ev=1.45, hour=.8, tall=(P_(FARM, -17.5, -10.6, 2.4), P_(FARM, -4.5, 2, 3), 25)),
    dict(at=(196, -78, 62), aim=(64, 18, 0), lens=31, ev=1.35, hour=1, tall=((186, -62, 66), (82, 20, 0), 25))]
if TALL:
    for q in STOPS: q["at"], q["aim"], q["lens"] = q["tall"]
# The way between two stops bends through these: down to the street, along it, up over the walls.
hi = lambda x, y, z: Vector((x, y, z))
VIA = [[hi(-92, -20, 12)], [hi(-50, road(-50) - 2, 4.5)], [hi(12, road(12), 5), hi(48, road(48) - 3, 3.6)], [hi(74, road(74) - 1, 3.2)], [hi(104, road(104) - 3, 6)], [hi(150, 2, 22)]]
def ease(x): x = max(0.0, min(1.0, x)); return x * x * x * (x * (x * 6 - 15) + 10)
mix = lambda p, q, t: p + (q - p) * t if not isinstance(p, tuple) else tuple(x + (y - x) * t for x, y in zip(p, q))
def way(i, u):
    """A smooth line through the points, walked at an even pace."""
    pts = [Vector(STOPS[i]["at"]), *VIA[i], Vector(STOPS[i + 1]["at"])]; ext = [pts[0] * 2 - pts[1], *pts, pts[-1] * 2 - pts[-2]]; fine = []
    for j in range(len(pts) - 1):
        p0, p1, p2, p3 = ext[j:j + 4]
        for k in range(24): t = k / 24; fine.append(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    fine.append(pts[-1]); run = [0.0]
    for p, q in zip(fine, fine[1:]): run.append(run[-1] + (q - p).length)
    want = u * run[-1]; j = next((j for j in range(1, len(run)) if run[j] >= want), len(run) - 1); return fine[j - 1].lerp(fine[j], (want - run[j - 1]) / max(1e-6, run[j] - run[j - 1]))
def where(f): i, r = divmod(f, LOOP + MOVE); return (i, 0.0, r) if r < LOOP else (i, ease((r - LOOP + 1) / (MOVE + 1)), r - LOOP)
def shot(f):
    i, u, r = where(f); A = STOPS[i]
    if not u:
        at, aim = Vector(A["at"]), Vector(A["aim"]); g = 2 * math.pi * r / LOOP; right = (aim - at).cross(Vector((0, 0, 1))).normalized(); d = min(30, (aim - at).length); return at + right * math.sin(g) * .004 * d + Vector((0, 0, math.sin(2 * g) * .0016 * d)), aim, A["lens"], A["ev"], A["hour"]
    B_ = STOPS[i + 1]; at = way(i, u); d0, d1 = (Vector(A["aim"]) - Vector(A["at"])).normalized(), (Vector(B_["aim"]) - Vector(B_["at"])).normalized(); go = (way(i, min(1, u + .08)) - way(i, max(0, u - .02))).normalized(); go.z = go.z * .6 - .08; go.normalize()
    if i == N - 2: return at, Vector(A["aim"]).lerp(Vector(B_["aim"]), ease(u * 1.15)), mix(A["lens"], B_["lens"], u), mix(A["ev"], B_["ev"], u), mix(A["hour"], B_["hour"], u)  # leaving: eyes stay on the farm, then the town
    k = math.sin(math.pi * u) ** 2 * .7; d = d0.slerp(d1, ease(u)).lerp(go, k).normalized(); return at, at + d * mix((Vector(A["aim"]) - Vector(A["at"])).length, (Vector(B_["aim"]) - Vector(B_["at"])).length, u), mix(A["lens"], B_["lens"], u), mix(A["ev"], B_["ev"], u), mix(A["hour"], B_["hour"], u)
cam = camera(30, 4); cam.data.dof.use_dof = False; cam.data.clip_end = 9000; s.render.motion_blur_shutter = .4
def set_frame(f):
    f = int(f); i, u, r = where(f); at, aim, lens, ev, hour = shot(f); cam.data.lens = lens; cam.data.shift_x = 0 if TALL else -.13; cam.data.shift_y = -.07 if TALL else 0; cam.animation_data_clear(); look(cam, at, aim); s.render.use_motion_blur = u > 0
    if u:
        last = None
        for k, g in ((0, f - 1), (1, f), (2, f + 1)):
            p = shot(max(0, min(TOTAL - 1, g))); look(cam, p[0], p[1]); e = cam.rotation_euler.copy()
            if last: e.make_compatible(last); cam.rotation_euler = e
            last = e; cam.keyframe_insert("location", frame=k); cam.keyframe_insert("rotation_euler", frame=k)
        s.frame_set(1)
    s.view_settings.exposure = ev; bg.inputs[1].default_value = mix(.5, .3, hour); sun.data.energy = mix(1.6, .12, ease(hour * 1.4)); haze.inputs[1].default_value = THICK * mix(1, .55, hour)
    lf = r if not u else r % LOOP; g = lf / LOOP
    for o, rh, off in F["HENS"]:
        k = F["pose_mesh"](*F["at_frame"](rh, (lf + off) % LOOP))
        if o.data is not k: o.data = k
    # Everyone breathes there and back once in each rest, so the loop has no join.
    for x, start, speed in F["PEOPLE"]: L_ = x.action_frame_end - x.action_frame_start; x.strip_time = x.action_frame_start + min(L_, start + (1 - math.cos(2 * math.pi * g)) * 20)
s.render.fps = 24
if a.shot == "stops": a.frames = ",".join(str(round(float(i) * (LOOP + MOVE)) + (LOOP // 2 if "." in i else 0)) for i in a.frames.split(","))
a.shot = "t" if TALL else "w"; s.frame_set(1); print("OBJECTS", len(s.objects)); render(a, lambda t: set_frame(round(t * (TOTAL - 1))), TOTAL)

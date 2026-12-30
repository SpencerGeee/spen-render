"""Spenfuel's film: one day at a Ghanaian fuel station with the ground cut away, so the pumps and the tank under them are in one picture. Seven stages, one per step on the page, with the page's numbers.
python fuel_film.py --shot stops --size 960x540 --spp 24 --frames 0,1 --out out     (stops: stage numbers, 1.5 = halfway from 1 to 2; film: frame numbers; check: is the way clear)
1 unit = 1 m. The cut is the plane y = 0: the camera lives at y < 0 or on the forecourt, the station stands at y > 0, the tanks lie along x with their middles on the cut.
Levels are true to the litres. The missing part is not: 50 or 60 litres is 4 mm of a tank this size, so the striped band is drawn GAP high. Say so wherever it is shown."""
from kit import *
import random
from mathutils import noise
LOOP, MOVE, N = 60, 48, 7; TOTAL = N * LOOP + (N - 1) * MOVE
a = args(); W, H = map(int, a.size.split("x")); TALL = H > W; rnd = random.Random(4); s = reset(); c = s.cycles
c.max_bounces = 9; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 8; c.transparent_max_bounces = 24; c.adaptive_threshold = .035; c.caustics_refractive = c.caustics_reflective = False; c.sample_clamp_indirect = 4; c.use_light_tree = True
s.render.use_persistent_data = False; G = 0
# People and cars come in through the functions the farm and the town already have.
def borrow(name, start, end): t = (ROOT / name).read_text(encoding="utf8"); i = t.index(start); exec(compile(t[i:t.index(end, i)], name, "exec"), globals())
PEOPLE = []; borrow("farm.py", "def person(", "PEOPLE = []"); borrow("town.py", "def model(", "CARS = [")

# ---------- Surfaces
paint = lambda n, c_, r=.35, **k: mat(n, c_, r, 0, **k)
def lit(n, c_, p): return mat(n, (0, 0, 0), .5, 0, Emission_Color=(*c_, 1), Emission_Strength=p)
PINK, YEL, PUR = (.95, .045, .24), (1, .62, .03), (.052, .014, .085)
slab, soil, stones, sand, plaster, iron, wood, tar = pbr("dirty_concrete", .4, "2k", (.95, .92, .88)), pbr("red_laterite_soil_stones", .3, "2k", (1.15, .74, .5)), pbr("gravel_floor", .7, "2k", (.95, .9, .86)), pbr("red_laterite_soil_stones", .16, "2k", (.62, .36, .27)), pbr("white_plaster_rough_01", .5, "2k", (1, .95, .86)), pbr("corrugated_iron", .45, "2k", (.8, .82, .84), None, .8), pbr("weathered_planks", .8, "2k", (1, .8, .62)), pbr("clean_asphalt", .2, "2k")
white, purple, pinkp, dark, rubber = paint("white", (.78, .76, .74), Coat_Weight=.4), paint("purple", PUR, .3, Coat_Weight=.6), paint("pinkp", (.7, .02, .16), .3, Coat_Weight=.6), paint("dark", (.02, .02, .024), .45), paint("rubber", (.018, .018, .02), .7)
steel, alu, brass = mat("steel", (.55, .56, .58), .3, 1), mat("alu", (.78, .79, .81), .2, 1), mat("brass", (.75, .5, .2), .25, 1); lining = paint("lining", (.86, .84, .82), .5); edge = paint("edge", (.16, .035, .25), .35, Coat_Weight=.5)
line_m = lit("fascia", (1, .1, .32), 3); numb = lit("num", (.75, 1, .88), 4)
def words(t, at, size, m, turn=0, deep=.004, tilt=90):
    k = bpy.data.curves.new(t, "FONT"); k.body = t; k.size = size; k.extrude = deep; k.align_x = k.align_y = "CENTER"; k.materials.append(m); o = bpy.data.objects.new(t, k); s.collection.objects.link(o); o.location = at; o.rotation_euler = (R(tilt), 0, R(turn)); return o
def wire(name, pts, r, m):
    k = bpy.data.curves.new(name, "CURVE"); k.dimensions = "3D"; k.bevel_depth = r; k.bevel_resolution = 5; k.use_fill_caps = True; k.bevel_factor_mapping_end = "SPLINE"; q = k.splines.new("BEZIER"); q.bezier_points.add(len(pts) - 1)
    for b, p in zip(q.bezier_points, pts): b.co = p; b.handle_left_type = b.handle_right_type = "AUTO"
    k.materials.append(m); o = bpy.data.objects.new(name, k); s.collection.objects.link(o); return o
def group(name, parts, at=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); s.collection.objects.link(e)
    for o in parts: o.parent = e
    e.location = at; return e
def rod(name, p, q, r, m):
    p, q = Vector(p), Vector(q); o = lathe(name, [(0, 0), (r, 0), (r, (q - p).length), (0, (q - p).length)], m, 32); o.location = p; o.rotation_euler = (q - p).to_track_quat("Z", "Y").to_euler(); return o
def round_box(q, m, r=.04, name="rb"):
    o = box(*q, m, name); b = o.modifiers.new("b", "BEVEL"); b.width = r; b.segments = 4; soft(o, 40); return o

# ---------- The tanks. 30,000 litres each: 1.25 m radius, 6.11 m long.
RAD, LEN, AX, FULL = 1.25, 6.11, -2.25, 30000; BOT = AX - RAD; GAP = .17
TX = (0.0, 8.0)  # where each begins: petrol, diesel
def height(v):
    """Depth of fuel for a volume in litres."""
    lo, hi = 0, 2 * RAD
    for _ in range(40):
        h = (lo + hi) / 2; t = RAD * RAD * math.acos(1 - h / RAD) - (RAD - h) * math.sqrt(max(0, 2 * RAD * h - h * h)); lo, hi = (h, hi) if t * LEN * 1000 < v else (lo, h)
    return h
assert abs(height(15000) - RAD) < .01 and 12000 + 9950 - 2200 == 19750 and 32 * 1000 + 8 * 100 == 32800
ARC = [math.pi * i / 64 for i in range(65)]  # from the top round the back to the bottom
def half(x0, x1, r, m, name):
    v = [(x, r * math.sin(t), AX + r * math.cos(t)) for x in (x0, x1) for t in ARC]; n_ = len(ARC); return mesh(name, v, [(i, i + 1, n_ + i + 1, n_ + i) for i in range(n_ - 1)], m, 60)
def disc(x, r, m, name): return mesh(name, [(x, r * math.sin(t), AX + r * math.cos(t)) for t in ARC], [tuple(range(len(ARC)))], m, 0)
def ring(x0, x1, m):  # the sawn edge of the shell, painted as on a training model
    t_ = .055
    for q in ((x0 - t_, AX + RAD, x1 + t_, AX + RAD + t_), (x0 - t_, BOT - t_, x1 + t_, BOT), (x0 - t_, BOT, x0, AX + RAD), (x1, BOT, x1 + t_, AX + RAD)): box(q[0], -.012, q[1], q[2], .03, q[3], m, "edge")
for x in TX:
    half(x, x + LEN, RAD, lining, "inside"); disc(x, RAD, lining, "end"); disc(x + LEN, RAD, lining, "end"); ring(x, x + LEN, edge)
    for k in range(1, 4): w_ = x + LEN * k / 4; o = half(w_ - .02, w_ + .02, RAD - .03, lining, "rib")
    l_ = lamp((x + LEN / 2, .3, AX + RAD - .1), (x + LEN / 2, .75, BOT), 1, 42, (1, .95, .9)); l_.data.shape = "RECTANGLE"; l_.data.size = LEN * .9; l_.data.size_y = .12

def fluid(name, color, density):
    """Clear dyed fuel. Lamps and bounced light pass its skin, so the tank behind is lit without caustics."""
    m = mat(name, (1, 1, 1), .02, 0, Transmission_Weight=1.0, IOR=1.12); n, l = m.node_tree.nodes, m.node_tree.links; v = n.new("ShaderNodeVolumeAbsorption"); v.inputs[0].default_value = (*color, 1); v.inputs[1].default_value = density; l.new(v.outputs[0], n["Material Output"].inputs["Volume"])
    lp, mx, t, x = n.new("ShaderNodeLightPath"), n.new("ShaderNodeMath"), n.new("ShaderNodeBsdfTransparent"), n.new("ShaderNodeMixShader"); mx.operation = "MAXIMUM"; l.new(lp.outputs["Is Shadow Ray"], mx.inputs[0]); l.new(lp.outputs["Is Diffuse Ray"], mx.inputs[1]); l.new(mx.outputs[0], x.inputs[0]); l.new(n["Principled BSDF"].outputs[0], x.inputs[1]); l.new(t.outputs[0], x.inputs[2]); l.new(x.outputs[0], n["Material Output"].inputs["Surface"]); return m
petrol, diesel = fluid("petrol", (1, .2, .66), 1.9), fluid("diesel", (1, .84, .1), 1.9)
NX, NY = 72, 14; FUEL = {}
def fill(key, x0, depth, phase, amp, m):
    if key in FUEL: bpy.data.meshes.remove(FUEL[key].data)
    z0 = BOT + depth; e = -.012; r = RAD - e; v, f = [], []
    # Rows run from the cut to the back wall on top, then down the wall and back to the cut at the bottom.
    zt = lambda x: z0 + amp * (math.sin(2.1 * x + phase) + .5 * math.sin(4.7 * x - phase))
    for i in range(NX + 1):
        x = x0 + e + (LEN - 2 * e) * i / NX; z = zt(x); d = max(-.999, min(.999, (z - AX) / r)); t0 = math.acos(d); top = r * math.sin(t0)
        v += [(x, .002 + (top - .002) * j / NY, z) for j in range(NY)] + [(x, max(.002, r * math.sin(t)), AX + r * math.cos(t)) for t in (t0 + (math.pi - t0) * j / 40 for j in range(41))]
    n_ = NY + 41
    for i in range(NX):
        for j in range(n_): k = (j + 1) % n_; f.append((i * n_ + j, i * n_ + k, (i + 1) * n_ + k, (i + 1) * n_ + j))
    f += [tuple(range(n_)), tuple(NX * n_ + j for j in range(n_))[::-1]]; FUEL[key] = mesh(key, v, f, m, 30)

# The missing part: pink and white stripes on the cut, from the fuel up to where it should be.
def stripes(name, col, scale):
    m = mat(name, (0, 0, 0), .6); n, l = m.node_tree.nodes, m.node_tree.links; co, sp, ad, fr, lt, x, em, tr, mx = (n.new(f"ShaderNode{q}") for q in ("NewGeometry", "SeparateXYZ", "Math", "Math", "Math", "Mix", "Emission", "BsdfTransparent", "MixShader"))
    l.new(co.outputs["Position"], sp.inputs[0]); l.new(sp.outputs[0], ad.inputs[0]); l.new(sp.outputs[2], ad.inputs[1]); mu = n.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = scale; l.new(ad.outputs[0], mu.inputs[0]); fr.operation = "FRACT"; l.new(mu.outputs[0], fr.inputs[0]); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = .5; l.new(fr.outputs[0], lt.inputs[0])
    x.data_type = "RGBA"; l.new(lt.outputs[0], x.inputs[0]); x.inputs[6].default_value = (1, .93, .9, 1); x.inputs[7].default_value = (*col, 1); l.new(x.outputs[2], em.inputs[0]); em.inputs[1].default_value = .8; mx.inputs[0].default_value = 0; l.new(tr.outputs[0], mx.inputs[1]); l.new(em.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], n["Material Output"].inputs["Surface"]); return m, mx, em
miss_m, MISS, MISSE = stripes("missing", (.9, .01, .12), 5.5)
band = box(.02, -.006, 0, LEN - .02, .0, GAP, miss_m, "band"); goal_m, GOAL, _ = stripes("goal", (1, .93, .9), 1); goal = box(-.12, -.02, GAP - .012, LEN + .12, -.004, GAP + .012, goal_m, "goal"); goal.parent = band; goal.location = (0, -.009, GAP - .012)

tag_m, TAG, TAGE = stripes("tag", (.9, .01, .12), 7); tags = []
skins = [box(x + .004, -.004, -.008, x + LEN - .004, .003, .006, lit("skin" + str(i), q, 1.0), "skin") for i, (x, q) in enumerate(zip(TX, ((1, .03, .3), (1, .5, .02))))]
# ---------- The cut ground: slab, stone bed, gravel round the tanks, red laterite.
STICK, FILL = 2.4, 5.0
def layer(x, z):
    w_ = .05 * math.sin(x * 1.3) + .03 * math.sin(x * 3.7 + 1) + .07 * noise.noise(Vector((x * 7, z * 7, 3)))
    if z > -.17: return 0
    if z > -.46 + w_: return 1
    for t in TX:
        dx, dz = max(t - .42 - x, x - t - LEN - .42, 0), max(BOT - .38 - z, z - AX - RAD - .6, 0)
        if dx * dx + dz * dz < .02 + w_ * .1: return 1
    return 2 if z > -4.7 + w_ * 5 else 3
ST, X0, X1, Z1 = .025, -9.9, 23.1, -7.7; nx, nz = round((X1 - X0) / ST), round(-Z1 / ST); v, f, ms = [], [], []
for j in range(nz + 1):
    for i in range(nx + 1):
        x, z = X0 + i * ST, -j * ST; q = layer(x, z); p = Vector((x, 0, z)); y = 0 if q == 0 else .035 * noise.noise(p * 2.3) + (.035 if q == 1 else .022) * noise.noise(p * (11 if q == 1 else 6)); v.append((x, max(-.05, y) + .012 if not any(t - .12 < x < t + LEN + .12 and BOT - .12 < z < AX + RAD + .12 for t in TX) else .012, z))
for j in range(nz):
    for i in range(nx):
        x, z = X0 + (i + .5) * ST, -(j + .5) * ST
        if any(t - .03 < x < t + LEN + .03 and BOT - .03 < z < AX + RAD + .03 for t in TX) or z > AX and (abs(x - STICK) < .1 or abs(x - FILL) < .1): continue
        k = j * (nx + 1) + i; f.append((k, k + 1, k + nx + 2, k + nx + 1)); ms.append(layer(x, z))
me = bpy.data.meshes.new("cut"); me.from_pydata(v, [], f); cut = bpy.data.objects.new("cut", me); s.collection.objects.link(cut)
for m in (slab, stones, soil, sand): me.materials.append(m)
me.polygons.foreach_set("material_index", ms); me.polygons.foreach_set("use_smooth", [True] * len(f))
for x0, x1 in ((-90, X0), (X1, 110)): box(x0, .012, -.17, x1, .1, 0, slab); box(x0, .02, -4.7, x1, .1, -.17, soil); box(x0, .015, -30, x1, .1, -4.7, sand)
box(X0, .02, -30, X1, .1, Z1, sand)
pebble = [mesh(f"peb{k}", [(p.x * rnd.uniform(.8, 1.2), p.y, p.z * rnd.uniform(.6, .9)) for p in (Vector((math.sin(b) * math.cos(g), math.sin(b) * math.sin(g), math.cos(b))) for b in (.01, .8, 1.57, 2.3, 3.13) for g in (0, 1.05, 2.1, 3.14, 4.2, 5.25))], [(r_ * 6 + q, r_ * 6 + (q + 1) % 6, r_ * 6 + 6 + (q + 1) % 6, r_ * 6 + 6 + q) for r_ in range(4) for q in range(6)], paint(f"peb{k}", c_, .8), 180) for k, c_ in enumerate(((.42, .37, .33), (.3, .25, .23), (.55, .47, .4), (.36, .17, .1)))]
for o in pebble: o.location = (0, 50, -20)
for _ in range(4200):
    x, z = rnd.uniform(-9, 22), rnd.uniform(-7, -.2); q = layer(x, z)
    if any(t - .17 < x < t + LEN + .17 and BOT - .17 < z < AX + RAD + .17 for t in TX) or z > AX and (abs(x - STICK) < .16 or abs(x - FILL) < .16) or q != 1 and rnd.random() > .05: continue
    o = bpy.data.objects.new("pb", pebble[3 if q > 1 and rnd.random() < .6 else rnd.randrange(3)].data); s.collection.objects.link(o); o.location = (x, .012, z); o.scale = [rnd.uniform(.018, .042) * (1.6 if q > 1 else 1)] * 3; o.rotation_euler = [rnd.uniform(0, 6) for _ in range(3)]
# Pipes in the cut: the dip hole and the filling pipe, sawn open like the tank, and the lines up to the pumps.
for x, r in ((STICK, .085), (FILL, .085)):
    n_ = 24; vv = [(x + r * math.cos(math.pi * i / n_), r * math.sin(math.pi * i / n_), z) for z in (AX + RAD - .02, .0) for i in range(n_ + 1)]; mesh("tube", vv, [(i, i + 1, n_ + 2 + i, n_ + 1 + i) for i in range(n_)], steel, 60)
    for d in (-r - .02, r): box(x + d, -.014, AX + RAD, x + d + .02, .03, .0, edge)
    o = lathe("collar", [(r, 0), (r + .1, 0), (r + .1, .03), (r, .05)], pinkp if x == FILL else steel, 48); o.location = (x, .13, 0); lid = lathe("lid", [(0, 0), (.17, 0), (.17, .025), (0, .04)], purple, 48); lid.location = (x + .36, .3, .02)
rod("dropper", (FILL, .03, .1), (FILL, .03, AX + RAD - .35), .045, steel)
for x, d in ((1.1, 1), (4.0, 1), (10.4, 1)): wire("line", [(x, .02, AX + RAD - 1.9), (x, .02, AX + RAD), (x, .02, -.62), (x + .12, .05, -.5), (x + .3, .4, -.48)], .035, brass)

# ---------- The forecourt.
box(-90, .1, -.3, 110, 13.5, -.002, slab, "floor"); box(-200, 13.5, -.4, 260, 400, -.03, pbr("red_laterite_soil_stones", .12, "2k", (1.1, .78, .52)), "land"); box(-200, 24, -.2, 260, 31, -.01, tar, "road")
for x in range(-18, 24, 6): box(x, .1, -.01, x + .025, 13.5, .0005, dark, "joint")
CX0, CX1, CY0, CY1, CZ = -2.2, 11.6, 1.2, 9.8, 4.75
box(CX0, CY0, CZ, CX1, CY1, CZ + .12, white, "canopy")
for q in ((CX0, CY0 - .06, CX1, CY0 + .06), (CX0, CY1 - .06, CX1, CY1 + .06), (CX0 - .06, CY0, CX0 + .06, CY1), (CX1 - .06, CY0, CX1 + .06, CY1)): box(q[0], q[1], CZ, q[2], q[3], CZ + .85, purple); box(q[0] - .015, q[1] - .015, CZ + .1, q[2] + .015, q[3] + .015, CZ + .2, line_m)
words("Odwira Fuels", (CX1 - 3.1, CY0 - .075, CZ + .53), .46, lit("name", (1, .93, .88), 3))
for x in (.35, 9.4): round_box((x - .2, 4.7, 0, x + .2, 5.1, CZ), white, .05); round_box((x - .22, 4.68, 0, x + .22, 5.12, .9), purple, .04)
CAN = []
for x in (0, 3.1, 6.2, 9.3):
    for y in (3.0, 7.4): box(x - .5, y - .3, CZ - .03, x + .5, y + .3, CZ, lit("can", (1, .95, .86), 9)); CAN.append(lamp((x, y, CZ - .08), (x, y, 0), .9, 170, (1, .9, .76)))
round_box((-.3, 4.25, 0, 10.1, 5.55, .17), slab, .05); box(-.31, 4.24, .02, 10.11, 4.26, .15, paint("kerb", (.8, .5, .04)))
PUMPS = (2.0, 4.25, 7.6)
def pump(x):
    round_box((x - .42, 4.55, .17, x + .42, 5.15, 1.95), white, .05); round_box((x - .43, 4.53, .17, x + .43, 5.17, .78), pinkp, .05); round_box((x - .45, 4.52, 1.93, x + .45, 5.18, 2.22), purple, .05)
    for y, t in ((4.535, 0), (5.165, 180)): box(x - .33, min(y, y + (.02 if t else -.0)), 1.2, x + .33, y + .012, 1.76, dark); k = -1 if not t else 1; words("600.00", (x, y + k * .014, 1.64), .13, numb, t, .001); words("40.00", (x, y + k * .014, 1.46), .13, numb, t, .001); words("15.00", (x, y + k * .014, 1.3), .08, numb, t, .001)
def nozzle():
    """Handle, trigger guard and spout; it points along -y and hangs from its own middle."""
    parts = [round_box((-.028, -.04, -.035, .028, .2, .035), pinkp, .02), rod("spout", (0, -.03, 0), (0, -.2, -.035), .013, alu), rod("grip", (0, .19, .0), (0, .33, -.07), .024, dark), rod("cuff", (0, -.065, 0), (0, -.04, 0), .034, rubber), wire("guard", [(0, .06, -.03), (0, .11, -.1), (0, .22, -.11), (0, .27, -.05)], .007, dark)]; return group("nozzle", parts)
for x in PUMPS:
    pump(x)
    for d in (-.5, .5):
        if x == PUMPS[1] and d > 0: continue
        q = nozzle(); q.location = (x + d, 4.78, 1.12); q.rotation_euler = (R(70), 0, R(180)); wire("hose", [(x + d * .9, 4.95, 1.85), (x + d * 1.35, 4.8, 1.2), (x + d * 1.3, 4.75, .5), (x + d * 1.05, 4.72, .75), (x + d, 4.72, .98)], .017, rubber)
# The office, its awning and the table where the shift is counted.
OX, OY = -1.4, 12.2; box(OX, OY, 0, OX + 11, OY + 4.5, 3.4, plaster, "office"); box(OX - .4, OY - 1.6, 3.35, OX + 11.4, OY + 4.8, 3.5, white); box(OX - .42, OY - 1.63, 3.3, OX + 11.42, OY - 1.58, 3.56, purple); box(OX, OY - .02, 0, OX + 11, OY, .75, purple)
for x in (OX + 5.4, OX + 8.3): box(x, OY - .03, 1.0, x + 2.1, OY + .02, 2.6, lit("win", (1, .74, .42), 1.0)); [box(x + k * .7 - .02, OY - .05, 1.0, x + k * .7 + .02, OY - .02, 2.6, dark) for k in range(4)]
box(OX + 3.9, OY - .03, 0, OX + 4.9, OY + .02, 2.3, wood, "door")
DX, DY, DZ = 1.3, 10.55, .82; round_box((DX - 1.0, DY - .45, DZ - .05, DX + 1.0, DY + .42, DZ), wood, .012, "table")
for x in (-.9, .84):
    for y in (-.38, .3): box(DX + x, DY + y, 0, DX + x + .06, DY + y + .06, DZ - .05, wood)
# 32 bundles of a thousand and eight single hundreds: 32,800. Two hundreds are missing from the row of ten.
from PIL import Image, ImageDraw, ImageFont
CACHE.mkdir(exist_ok=True); im = Image.new("RGB", (600, 300), (176, 104, 154)); d = ImageDraw.Draw(im)
for k in range(0, 600, 12): d.line([(k, 0), (600 - k, 300)], fill=(160, 86, 138), width=2)
d.rectangle((14, 14, 585, 285), outline=(96, 30, 92), width=8); d.ellipse((215, 65, 385, 235), fill=(214, 160, 194), outline=(96, 30, 92), width=7); font = ImageFont.load_default(size=88)
for x, y in ((40, 26), (410, 180)): d.text((x, y), "100", fill=(82, 20, 80), font=font)
im.save(CACHE / "note.png"); note_m = mat("note", (.8, .6, .75), .75); tx = note_m.node_tree.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(str(CACHE / "note.png")); note_m.node_tree.links.new(tx.outputs[0], note_m.node_tree.nodes["Principled BSDF"].inputs["Base Color"]); side_m = paint("paperedge", (.74, .62, .7), .9); tape = paint("tape", (.93, .9, .84), .6)
def notes(x, y, z, h, turn, long=.15):
    w2, d2 = long / 2, long / 4; o = box(-w2, -d2, 0, w2, d2, h, side_m, "cash"); o.data.materials.append(note_m); uv = o.data.uv_layers.new(name="u")
    for p in o.data.polygons:
        if p.normal.z > .9:
            p.material_index = 1
            for li in p.loop_indices: q = o.data.vertices[o.data.loops[li].vertex_index].co; uv.data[li].uv = (q.x / long + .5, q.y / (long / 2) + .5)
    o.location = (x, y, z); o.rotation_euler = (0, 0, R(turn)); return o
for k in range(32):
    i, j, l_ = k % 4, k // 4 % 4, k // 16; x, y, t = DX + .1 + i * .172, DY - .02 + j * .092, rnd.uniform(-2.5, 2.5); notes(x, y, DZ + l_ * .021, .02, t); o = box(-.014, -.0385, 0, .014, .0385, .0212, tape); o.location = (x, y, DZ + l_ * .021); o.rotation_euler = (0, 0, R(t))
for k in range(8): notes(DX - .1 + k * .09, DY - .235, DZ, .0012, 90 + rnd.uniform(-2, 2))
cash_m, CASH, _ = stripes("cashgap", (.9, .01, .12), 34); CASH.inputs[0].default_value = 1; empty = []
for k in (8, 9): x, y = DX - .1 + k * .09, DY - .235; empty.append(box(x - .0375, y - .075, DZ + .0004, x + .0375, y + .075, DZ + .0014, cash_m))
calc = group("calc", [round_box((-.05, -.085, 0, .05, .085, .018), dark, .006), box(-.042, .03, .018, .042, .072, .019, lit("lcd", (.62, .8, .66), .5)), words("32800", (0, .05, .0195), .026, dark, 0, .0002, 0)] + [round_box((-.042 + i * .022, -.074 + j * .02, .018, -.026 + i * .022, -.06 + j * .02, .022), purple if i == 3 else white, .002) for i in range(4) for j in range(5)], (DX + .82, DY + .1, DZ)); calc.rotation_euler = (0, 0, R(-14))
pen = rod("pen", (DX - .28, DY - .28, DZ + .006), (DX - .2, DY - .15, DZ + .006), .005, purple)
# The price board.
round_box((13.4, 1.6, 0, 15.6, 1.9, 6.2), purple, .06)
for i, (t, m) in enumerate((("15.00", pinkp), ("15.86", paint("yel", (.8, .45, .02))))): box(13.6, 1.56, 4.6 - i * 1.25, 15.4, 1.6, 5.65 - i * 1.25, m); words(t, (14.5, 1.55, 5.12 - i * 1.25), .66, lit("pn", (1, .95, .88), 3))

# ---------- Behind the station: homes, trees, grass.
for x, y, w_, d_, h_ in ((-22, 36, 11, 8, 3.2), (-6, 40, 9, 8, 6), (13, 35, 12, 8, 3.3), (31, 38, 10, 9, 6.2), (49, 35, 12, 8, 3.2)):
    box(x, y, 0, x + w_, y + d_, h_, plaster if rnd.random() < .6 else paint("ochre", (.5, .27, .1), .8)); mesh("roof", [(x - .6, y - .6, h_), (x + w_ + .6, y - .6, h_), (x + w_ + .6, y + d_ + .6, h_), (x - .6, y + d_ + .6, h_), (x + 2, y + d_ / 2, h_ + 1.7), (x + w_ - 2, y + d_ / 2, h_ + 1.7)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)], iron, 0)
    for q in range(3): box(x + 1.2 + q * w_ / 3.2, y - .04, 1, x + 2.3 + q * w_ / 3.2, y, 2.3, dark)
trees = [asset("island_tree_01"), asset("island_tree_02"), asset("jacaranda_tree")]; bush = [asset("shrub_01"), asset("shrub_02")]
for m in {m for q in trees + bush for o in q.all_objects for m in getattr(o.data, "materials", []) if m and m.use_nodes}:
    b = next((x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"), None)
    if b and b.inputs["Base Color"].links: h_ = m.node_tree.nodes.new("ShaderNodeHueSaturation"); h_.inputs["Value"].default_value = 2.0; m.node_tree.links.new(b.inputs["Base Color"].links[0].from_socket, h_.inputs["Color"]); m.node_tree.links.new(h_.outputs[0], b.inputs["Base Color"])
for x, y, k, z in ((-16, 19, 0, 1.2), (-8.5, 21, 1, 1.1), (16.5, 18, 1, 1.25), (24, 20, 0, 1.3), (-28, 24, 2, 1.2), (36, 22, 2, 1.2), (4, 46, 0, 1.5), (24, 48, 1, 1.6), (-34, 44, 0, 1.6), (44, 46, 0, 1.6), (62, 40, 1, 1.6), (-50, 38, 1, 1.6), (-14, 52, 1, 1.7), (80, 50, 0, 1.8), (-70, 52, 0, 1.8)): put(trees[k], (x, y, -.03), rnd.uniform(0, 360), z)
for _ in range(34): x = rnd.choice((rnd.uniform(-40, -5), rnd.uniform(12, 50))); put(rnd.choice(bush), (x, rnd.uniform(14.5, 23), -.03), rnd.uniform(0, 360), rnd.uniform(.7, 1.3))

# ---------- The road tanker. It faces +x; its middle is the holder.
def tanker():
    P = []; keep = lambda *q: P.extend(q); L0, L1, A_, B_, ZC = -3.7, 2.0, 1.2, .88, 1.98; n_ = 72
    prof = [(L0 - .16, .55), (L0 - .1, .82), (L0, .97), (L0 + .1, 1), (L1 - .1, 1), (L1, .97), (L1 + .1, .82), (L1 + .16, .55)]; v = [(x, A_ * k * math.cos(2 * math.pi * i / n_), ZC + B_ * k * math.sin(2 * math.pi * i / n_)) for x, k in prof for i in range(n_)]
    keep(mesh("barrel", v, [(r_ * n_ + i, r_ * n_ + (i + 1) % n_, r_ * n_ + n_ + (i + 1) % n_, r_ * n_ + n_ + i) for r_ in range(len(prof) - 1) for i in range(n_)] + [tuple(range(n_)), tuple((len(prof) - 1) * n_ + i for i in range(n_))], alu, 35))
    for x in (-2.55, -.85, .85): v = [(x + dx, (A_ + .012) * math.cos(2 * math.pi * i / n_), ZC + (B_ + .012) * math.sin(2 * math.pi * i / n_)) for dx in (-.035, .035) for i in range(n_)]; keep(mesh("hoop", v, [(i, (i + 1) % n_, n_ + (i + 1) % n_, n_ + i) for i in range(n_)], steel, 60))
    for y in (-1, 1): keep(round_box((-3.2, y * (A_ + .03) - .015, ZC - .3, .6, y * (A_ + .03) + .015, ZC + .28), white, .01), box(-3.2, y * (A_ + .047) - .003, ZC - .3, .6, y * (A_ + .047) + .003, ZC - .22, pinkp), words("10,000 L", (-1.3, y * (A_ + .05), ZC + .03), .42, purple, 0 if y < 0 else 180))
    keep(box(-3.8, -.45, .72, 4.1, .45, .98, dark), box(-3.5, -.42, ZC + B_ - .02, 1.8, .42, ZC + B_ + .05, steel))
    for x in (-2.6, -.9, .8): o = lathe("hatch", [(0, 0), (.24, 0), (.24, .1), (0, .14)], steel, 40); o.location = (x, 0, ZC + B_ + .05); keep(o)
    side = [(2.42, .62), (4.3, .62), (4.36, 1.5), (4.12, 2.62), (3.95, 2.72), (2.5, 2.72), (2.42, 2.62)]; m_ = len(side); cab = mesh("cab", [(x, y, z) for y in (-1.12, 1.12) for x, z in side], [tuple(range(m_)), tuple(range(m_, 2 * m_))[::-1]] + [(i, (i + 1) % m_, m_ + (i + 1) % m_, m_ + i) for i in range(m_)], purple, 0); b = cab.modifiers.new("b", "BEVEL"); b.width = .07; b.segments = 5; soft(cab, 40); keep(cab)
    pane = paint("pane", (.012, .014, .018), .06, Coat_Weight=1)
    for y in (-1, 1): keep(mesh("sidepane", [(x, y * 1.126, z) for x, z in ((2.95, 1.62), (4.16, 1.62), (3.98, 2.42), (2.95, 2.42))], [(0, 1, 2, 3)], pane, 0), box(2.9, y * 1.13 - .004, .85, 2.915, y * 1.13 + .004, 2.45, dark), round_box((3.0, y * 1.135 - .015, 1.42, 3.16, y * 1.135 + .015, 1.46), dark, .008), round_box((4.1, y * 1.28 - .05, 1.75, 4.18, y * 1.28 + .05, 2.2), dark, .02), rod("arm", (4.05, y * 1.1, 2.2), (4.14, y * 1.28, 2.18), .012, dark), round_box((4.33, y * .85 - .16, .86, 4.4, y * .85 + .16, 1.06), lit("head", (1, .95, .85), .8), .02), round_box((-3.95, y * .95 - .14, .8, -3.88, y * .95 + .14, .94), lit("tail", (1, .02, .01), .8), .02))
    keep(mesh("screen", [(4.368, -.98, 1.58), (4.368, .98, 1.58), (4.15, .94, 2.5), (4.15, -.94, 2.5)], [(0, 1, 2, 3)], pane, 0), round_box((4.32, -.6, .9, 4.4, .6, 1.4), dark, .02), round_box((4.26, -1.12, .45, 4.45, 1.12, .74), white, .04), box(-3.95, -1.1, .5, -3.88, 1.1, .6, dark), round_box((-.4, -1.05, .45, 1.6, -.75, .95), steel, .03), round_box((-.4, .75, .45, 1.6, 1.05, .95), steel, .03))
    R_ = .5
    for x in (-2.9, -1.78, 3.35):
        for y in (-1, 1):
            q = lathe("tyre", [(.28, -.14), (.44, -.15), (R_ - .02, -.13), (R_, -.09), (R_, .09), (R_ - .02, .13), (.44, .15), (.28, .14)], rubber, 64); h_ = lathe("hub", [(0, .05), (.1, .06), (.13, .02), (.24, .0), (.285, .12), (.285, -.12), (0, -.12)], white, 48)
            for o in (q, h_): o.rotation_euler = (R(90 if y < 0 else -90), 0, 0); o.location = (x, y * .98, R_); keep(o)
            keep(round_box((x - .56, y * 1.0 - .17, 1.04, x + .56, y * 1.0 + .17, 1.07), dark, .015))
    keep(rod("outlet", (-1.15, .5, .72), (-1.15, 1.12, .72), .06, steel), rod("valve", (-1.15, 1.1, .72), (-1.15, 1.2, .72), .085, pinkp)); return group("tanker", P)
TY, TKX = 2.95, 3.95; TANK = tanker(); TANK.rotation_euler = (0, 0, math.pi); FUELHOSE = wire("fuelhose", [(TKX + 1.15, TY - 1.2, .72), (TKX + 1.2, TY - 1.55, .5), (TKX + 1.2, .75, .12), (FILL, .3, .42), (FILL, .05, .36), (FILL, .03, .1)], .055, paint("hosep", (.6, .03, .15), .5))
STREAM = rod("stream", (0, 0, 0), (0, 0, 1), .035, petrol)

# ---------- The taxi at the pump, with the nozzle in it.
CARX, CARY = 4.7, 2.85; TAXI = model("estate_assets/taxi/taxi.glb", (CARX, CARY, .0), 180, 4.4); model("estate_assets/sedan/sedan.glb", (6.6, 7.1, 0), 180, 4.6)
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); hit, at_, nr, *_ = s.ray_cast(dg, Vector((CARX + 1.62, CARY - 1.4, .86)), Vector((0, 1, 0))); print("FILLER", hit, tuple(round(v, 2) for v in at_)); at_ = at_ if hit and at_.y < CARY else Vector((CARX + 1.62, CARY - .8, .86))
port = lathe("port", [(0, -.01), (.05, -.01), (.05, .006), (.085, .006), (.085, 0)], dark, 40); port.location = at_; port.rotation_euler = (R(90), 0, 0); flap = round_box((-.004, -.16, -.08, .004, 0, .08), white, .003); flap.location = at_ + Vector((-.1, -.08, -.08)); GUN = nozzle(); GUN.location = at_ + Vector((.04, -.1, .03)); GUN.rotation_euler = (R(14), 0, R(216)); bpy.context.view_layer.update()
px = PUMPS[2]; e_ = GUN.matrix_world @ Vector((0, .32, -.066)); b_ = (GUN.matrix_world.to_3x3() @ Vector((0, 1, -.35))).normalized(); PIPE = wire("pumphose", [(px - .45, 4.95, 1.85), (px - .3, 4.3, .9), (px - .15, 3.0, .3), (px - .3, 1.7, .3), tuple(e_ + b_ * .3 + Vector((0, 0, -.22))), tuple(e_ + b_ * .06), tuple(e_)], .017, rubber); CARKIT = group("carkit", [port, flap]); AT = at_

# ---------- People. Each stands where the page's question lands: the tank, the truck, the money.
def hand_to(who, target):
    """Slide a person along the ground until the right hand is at the stick."""
    s.frame_set(2); pose(0); s.frame_set(1); arm = next(o for o in who.children_recursive if o.type == "ARMATURE").evaluated_get(bpy.context.evaluated_depsgraph_get()); p = arm.matrix_world @ arm.pose.bones["Bip01 R Hand"].tail; print("HAND", [round(v, 2) for v in p]); ok = .7 < p.z < 1.7 and (p - who.location).to_2d().length < .9; who.location = who.location + Vector((target[0] - p.x, target[1] - p.y, 0)) if ok else Vector((target[0] + .17, .37, 0)); return p.z if ok else 1.25
def pose(k):
    for x, start, speed in PEOPLE: x.strip_time = x.action_frame_start + min(x.action_frame_end - x.action_frame_start, start + k * 20)
dipper = person("attendant", (STICK, .9, 0), 22, "phone", 60); driver = person("buyer", (7.9, .85, 0), -40, "idle", 10); count = person("keeper", (DX + .45, DY + .85, 0), 4, "note", 20); s.frame_set(1); pose(0); HANDZ = hand_to(dipper, (STICK, -.01));
# The dip stick: a mark every ten centimetres, darker and pink where the fuel wets it.
SL = HANDZ + .35 - BOT; dry = pbr("weathered_planks", 2.2, "1k", (2.0, 1.6, 1.15)); wet = paint("wet", (.3, .005, .05), .1, Coat_Weight=1); sticks = [box(-.03, -.016, 0, .03, .016, SL, dry, "stick")] + [box(-.0305, -.017, z / 10, .0305 if z % 5 == 0 else .004, -.0155, z / 10 + (.012 if z % 5 == 0 else .006), dark, "tick") for z in range(1, int(SL * 10))]
WETB = box(-.0312, -.0168, 0, .0312, .0172, 1, wet, "wet"); MARKB = box(-.05, -.03, -.011, .05, .024, .011, lit("wetline", (1, .1, .32), 1.6), "mark"); DIP = group("dip", sticks + [WETB, MARKB], (STICK, .02, BOT + .01))

for q, z in ((dipper, 2.12), (driver, 2.12), (count, 2.05)): o = mesh("tag", [(x, y, z_) for y in (-.03, .03) for x, z_ in ((-.3, .1), (-.07, .1), (0, 0), (.07, .1), (.3, .1), (.3, .3), (-.3, .3))], [tuple(range(7)), tuple(range(7, 14))[::-1]] + [(i, (i + 1) % 7, 7 + (i + 1) % 7, 7 + i) for i in range(7)], tag_m, 0); o.location = q.location + Vector((0, 0, z)); tags.append(o)
lamp((DX + .1, DY - .1, 2.9), (DX + .2, DY - .1, DZ), .5, 26, (1, .82, .6))
# ---------- Light: one place's real skies, morning to night. The sun comes from the camera's side, so it reaches into the cut.
SKIES = [("qwantani_morning_puresky", 321, .85), ("qwantani_noon_puresky", 270, .9), ("qwantani_dusk_1_puresky", 139, .55), ("qwantani_dusk_2_puresky", 139, .16)]
w = bpy.data.worlds.new("day"); s.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); out = nt.nodes.new("ShaderNodeOutputWorld"); co = nt.nodes.new("ShaderNodeTexCoord"); last, BG = None, []
for id_, turn, k in SKIES:
    e, m, b = nt.nodes.new("ShaderNodeTexEnvironment"), nt.nodes.new("ShaderNodeMapping"), nt.nodes.new("ShaderNodeBackground"); e.image = bpy.data.images.load(grab(files(id_)["hdri"]["4k"]["hdr"]["url"], f"hdri/{id_}_4k.hdr")); m.inputs["Rotation"].default_value[2] = R(turn); nt.links.new(co.outputs["Generated"], m.inputs[0]); nt.links.new(m.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], b.inputs[0]); BG.append((b, k)); p = b.outputs[0]
    if last: ad = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(last, ad.inputs[0]); nt.links.new(p, ad.inputs[1]); p = ad.outputs[0]
    last = p
nt.links.new(last, out.inputs[0]); sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); s.collection.objects.link(sun); sun.data.angle = R(.9)
# hour: 0 morning, 1 noon, 2 late sun, 3 night. from the zenith, round, power, colour
SUN = [(0, 70, -48, 4.6, (1, .72, .44)), (.5, 58, -36, 4.8, (1, .85, .66)), (1, 44, -20, 4.8, (1, .94, .84)), (1.6, 62, 30, 4.6, (1, .78, .52)), (2, 74, 42, 3.8, (1, .56, .28)), (2.5, 84, 50, .7, (1, .42, .2)), (3, 90, 55, 0, (1, .4, .2))]
def by_hour(h):
    for p, q in zip(SUN, SUN[1:]):
        if h <= q[0]: t = (h - p[0]) / (q[0] - p[0]); return [mix(x, y, t) for x, y in zip(p[1:], q[1:])]
    return SUN[-1][1:]
EMIT = [(m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], d, e) for n_, d, e in (("can", .25, 1), ("win", .15, 3.2), ("fascia", .55, 1), ("name", .5, 1), ("pn", .5, 1), ("head", .3, 3)) for m in bpy.data.materials if m.name.split(".")[0] == n_]; EMIT = [(q, q.default_value * d, q.default_value * e) for q, d, e in EMIT]

# ---------- The camera. at, aim, lens, f-stop, exposure, hour; tall screens get their own framing.
P3 = Vector
STOPS = [dict(zip(("at", "aim", "lens", "stop", "ev", "hour", "tall"), q)) for q in (
    ((-3.4, -14.6, 1.5), (3.4, 0, .75), 29, 22, .1, 0, ((2.0, -15.0, 1.4), (3.5, 0, .7), 28)),                    # the station, sliced
    ((.9, -6.3, .7), (2.45, 0, -.4), 28, 9, .1, .25, ((1.7, -6.6, .7), (2.7, 0, -.35), 28)),                      # the morning dip
    ((-1.2, -10.6, .7), (3.0, 0, -.1), 29, 22, .0, .8, ((2.2, -12.4, .8), (3.4, 0, 0), 28)),                      # the truck
    ((CARX + .75, .02, 1.5), (CARX + 1.72, 2.0, .98), 27, 4, .2, 1.15, ((CARX + .95, -.35, 1.55), (CARX + 1.8, 2.0, 1.0), 27)),  # the nozzle
    ((DX + .05, DY - 1.12, 1.62), (DX + .32, DY - .08, DZ), 33, 4.5, .4, 1.95, ((DX + .3, DY - 1.35, 1.95), (DX + .33, DY - .06, DZ), 30)),  # the money
    ((.7, -3.9, -1.3), (2.35, 0, -1.9), 29, 9, .3, 2.0, ((1.6, -4.6, -1.25), (2.6, 0, -1.85), 29)),               # the tank, short
    ((-5.4, -16.5, 3.0), (3.4, 0, .6), 30, 22, .95, 2.93, ((.2, -17.5, 2.8), (3.2, 0, .7), 28)))]                 # evening: three gaps
for q in STOPS:
    if TALL: q["at"], q["aim"], q["lens"] = q["tall"]
    q["at"], q["aim"] = P3(q["at"]), P3(q["aim"])
VIA = [[(-1, -9.5, 1.0)], [(-.4, -9, .6)], [(2.6, -5, 1.3)], [(3.6, -.5, 2.5), (.6, .9, 2.9), (-1.2, 4.0, 2.9), (-.2, 7.8, 2.5)], [(.4, 8.2, 2.5), (-1.2, 5.0, 2.9), (-1.7, .2, 2.4), (-1.0, -3.6, .5)], [(-2, -10, .4)]]
def flow(x): x = max(0.0, min(1.0, x)); return x * x * x * (x * (x * 6 - 15) + 10)
def where(f): i, r = divmod(f, LOOP + MOVE); return (i, 0.0, r) if r < LOOP else (i, flow((r - LOOP + 1) / (MOVE + 1)), r - LOOP)
def bend(P, u):
    P = [Vector(p) for p in P]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; pts = []
    for p0, p1, p2, p3 in zip(P, P[1:], P[2:], P[3:]): pts += [.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3) for t in (k / 24 for k in range(24))]
    pts.append(P[-2]); d = [0]
    for p, q in zip(pts, pts[1:]): d.append(d[-1] + (q - p).length)
    g = u * d[-1]; k = next((k for k in range(len(d) - 1) if d[k + 1] >= g), len(d) - 2); return pts[k].lerp(pts[k + 1], (g - d[k]) / max(1e-6, d[k + 1] - d[k]))
def shot(f):
    """Camera at a frame. A rest drifts out and back the same way, so its second half is its first half backwards and need not be rendered."""
    i, u, r = where(f); A = STOPS[i]
    if not u: at, aim = A["at"], A["aim"]; far = (aim - at).length; right = (aim - at).cross(Vector((0, 0, 1))).normalized(); k = (1 - math.cos(2 * math.pi * r / LOOP)) / 2 * far * .022; return at + right * k + Vector((0, 0, k * .2)), aim, A["lens"], A["stop"], A["ev"], A["hour"], far
    B = STOPS[i + 1]; at = bend([A["at"], *VIA[i], B["at"]], u); va, vb = A["aim"] - A["at"], B["aim"] - B["at"]; far = mix(va.length, vb.length, u); d = va.normalized().slerp(vb.normalized(), u, vb.normalized()) if i in (2, 3, 4) else (A["aim"].lerp(B["aim"], u) - at).normalized(); q = lambda n: mix(A[n], B[n], u); return at, at + d * far, q("lens"), 1 / mix(1 / A["stop"], 1 / B["stop"], u), q("ev"), q("hour"), far
cam = camera(30, 4); cam.data.clip_end = 9000; cam.data.clip_start = .03; s.render.motion_blur_shutter = .35; s.render.fps = 24
def part(u, p, q): return flow((u - p) / (q - p))

def state(f):
    """The day's facts at a frame: litres in the petrol tank, where the vehicles are, how much of each gap shows."""
    i, u, r = where(f); rest = (1 - math.cos(2 * math.pi * r / LOOP)) / 2 if not u else 0; o = dict(v=(12000, 12000, 21950, 19750, 19750, 19690, 19690)[i], truck=(60, 60, TKX, -60, -60, 60, 9.0)[i], taxi=(CARX, -60, 60, CARX, CARX, -60, -60)[i], gap=(0, 0, 1, 0, 0, 1, 1)[i], hose=(0, 0, 1, 0, 0, 0, 0)[i], gun=(1, 0, 0, 1, 1, 0, 0)[i], tag=(0, 0, 0, 0, 0, 0, 1)[i], lift=(0, .62, 0, 0, 0, 0, 0)[i] * rest, stream=0, rest=rest, stir=0)
    if u:
        if i == 0: o.update(taxi=mix(CARX, -60, part(u, .08, .9)), gun=1 - part(u, 0, .08))
        if i == 1: o.update(v=mix(12000, 21950, part(u, .4, .97)), truck=mix(60, TKX, 1 - (1 - min(1, u / .36)) ** 3), hose=part(u, .34, .42), stream=1 if .41 < u < .965 else 0, gap=part(u, .72, .97), stir=math.sin(math.pi * min(1, max(0, (u - .4) / .6))))
        if i == 2: o.update(v=mix(21950, 19750, part(u, .1, .9)), truck=mix(TKX, -60, part(u, .08, .8)), hose=1 - part(u, 0, .08), gap=1 - part(u, 0, .12), taxi=mix(60, CARX, 1 - (1 - min(1, max(0, (u - .3) / .5))) ** 3), gun=part(u, .82, .92))
        if i == 4: o.update(v=mix(19750, 19690, u), taxi=mix(CARX, -60, part(u, .1, .75)), gun=1 - part(u, 0, .1), gap=part(u, .7, .97))
        if i == 5: o.update(truck=mix(60, 9.0, 1 - (1 - min(1, u / .45)) ** 3), tag=part(u, .75, 1))
    return o
def move(f):
    o = state(f); TANK.location = (o["truck"], TY, 0); TAXI.location = (o["taxi"], CARY, 0); CARKIT.location = (o["taxi"] - CARX, 0, 0); DIP.location = (STICK, .02, BOT + .01 + o["lift"])
def set_frame(f):
    f = int(f); i, u, r = where(f); at, aim, lens, stop, ev, hour, far = shot(f); cam.data.lens = lens; cam.data.shift_x = 0 if TALL else -.13; cam.data.shift_y = -.1 if TALL else 0; cam.data.dof.use_dof = stop < 16; cam.data.dof.aperture_fstop = stop; cam.data.dof.focus_distance = far; moving = [cam, TANK, TAXI, CARKIT, DIP]
    for o in moving: o.animation_data_clear()
    look(cam, at, aim); move(f); s.render.use_motion_blur = u > 0
    if u:
        prev = None
        for k, q in ((0, f - 1), (1, f), (2, f + 1)):
            q = max(0, min(TOTAL - 1, q)); p = shot(q); look(cam, p[0], p[1]); e = cam.rotation_euler.copy(); move(q)
            if prev: e.make_compatible(prev)
            cam.rotation_euler = e; prev = e; cam.keyframe_insert("rotation_euler", frame=k)
            for o in moving: o.keyframe_insert("location", frame=k)
        s.frame_set(1)
    o = state(f); depth = height(o["v"]); ph = 2 * math.cos(2 * math.pi * r / LOOP) if not u else 2 + 6 * math.pi * u; fill("petrol", TX[0], depth, ph, .007 + .022 * o["stir"], petrol); fill("diesel", TX[1], height(16500), ph * 1.0 + 1, .006, diesel)
    for q, d in zip(skins, (depth, height(16500))): q.location.z = BOT + d
    WETB.scale.z = depth + .002; MARKB.location.z = depth; band.location.z = BOT + depth + .008; MISS.inputs[0].default_value = GOAL.inputs[0].default_value = o["gap"]; band.hide_render = goal.hide_render = o["gap"] <= 0; MISSE.inputs[1].default_value = mix(.95, .45, max(0, hour - 1.9)); GOAL.inputs[0].default_value = o["gap"]
    TAG.inputs[0].default_value = o["tag"]; TAGE.inputs[1].default_value = .5
    for q in tags: q.hide_render = o["tag"] <= 0
    FUELHOSE.data.bevel_factor_end = max(.001, o["hose"]); FUELHOSE.hide_render = o["hose"] <= 0; GUN.hide_render = PIPE.hide_render = o["gun"] <= 0; PIPE.data.bevel_factor_end = max(.001, o["gun"])
    for q in GUN.children: q.hide_render = o["gun"] <= .5
    z = BOT + depth; STREAM.location = (FILL, .035, z - .05); STREAM.scale = (1, 1, max(.01, AX + RAD - .33 - z)); STREAM.hide_render = not o["stream"]
    s.view_settings.exposure = ev; j = min(2, int(hour)); t = hour - j
    for n_, (b, k) in enumerate(BG): b.inputs[1].default_value = k * ((1 - t) if n_ == j else t if n_ == j + 1 else 0)
    el, az, power, col = by_hour(hour); sun.rotation_euler = (R(el), 0, R(az)); sun.data.energy = power; sun.data.color = col; night = max(0, min(1, (hour - 1.9) / .7))
    for q in CAN: q.data.energy = mix(45, 300, night)
    for q, lo, hi in EMIT: q.default_value = mix(lo, hi, night)
    pose(o["rest"]); bpy.context.view_layer.update()
def clear_way():
    """Says where the camera comes nearer than half a metre to anything, or passes through it."""
    n_ = 0
    for f in range(LOOP, TOTAL - 1):
        if not where(f)[1]: continue
        set_frame(f); dg = bpy.context.evaluated_depsgraph_get(); p = shot(f)[0]
        for d in (shot(f + 1)[0] - p, *(Vector(q) * .5 for q in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, -1), (0, 0, 1)))):
            hit, w_, _, _, o_, _ = s.ray_cast(dg, p, d.normalized(), distance=max(.05, d.length)) if d.length > 1e-5 else (0,) * 6
            if hit: n_ += 1; print("CLOSE", f, round(where(f)[0] + where(f)[1], 2), o_.name, round((w_ - p).length, 2), [round(q, 1) for q in p]); break
    print("way checked,", n_, "close")
if a.shot == "check": set_frame(0); clear_way(); a.frames = "0"; a.shot = "film"
if a.shot == "stops": a.frames = ",".join(str(int(float(i)) * (LOOP + MOVE) + (LOOP + round(float(i) % 1 * MOVE) if "." in i else 0)) for i in a.frames.split(","))
a.shot = "t" if TALL else "w"; s.frame_set(1); print("OBJECTS", len(s.objects)); render(a, lambda t: set_frame(round(t * (TOTAL - 1))), TOTAL)

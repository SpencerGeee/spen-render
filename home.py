"""Spenguard's film: one walled family house in Accra, looked after for a day and a night. A guest's code, a delivery, a camera, a torch, and a quiet morning.
python home.py --shot stops --size 960x540 --spp 32 --frames 0,1 --out out     (stops: stage numbers, 2.5 is halfway to stage 3; film: frame numbers; check: is the way clear)
The town around it is town.py, the sky and sun by the hour are trotro.py's. Local places are metres from the middle of the front wall: x along it, -y to the street, +y to the house. A person turned 0 looks at the street."""
from kit import *
import random
LOOP, MOVE, N = 60, 48, 7; TOTAL = N * LOOP + (N - 1) * MOVE
a = args(); W, H = map(int, a.size.split("x")); TALL = H > W; rnd = random.Random(9)
NIGHT, DAY, COCOA = (.95, .117, .023), (.0086, .1, .262), (.028, .009, .005)  # Spenguard's orange, blue and brown

def cut(text, start, end):
    assert text.count(start) == 1, start; i = text.index(start); return i, text.index(end, i + len(start))
def quad(name, pts, m, uv=((0, 0), (1, 0), (1, 1), (0, 1))):
    o = mesh(name, pts, [(0, 1, 2, 3)], m, 0); l_ = o.data.uv_layers.new()
    for l in o.data.loops: l_.data[l.index].uv = uv[l.vertex_index]
    return o

# ---------- The house. Built when town.py reaches the place where its own gate stood, so no grass grows through the floors.
def weather(m, amount=1.0):
    """Dust thrown up along the foot of the wall and thin rain marks under every ledge, by height above the ground."""
    n, l = m.node_tree.nodes, m.node_tree.links; b = next(q for q in n if q.type == "BSDF_PRINCIPLED"); pos = n.new("ShaderNodeNewGeometry").outputs["Position"]; sep = n.new("ShaderNodeSeparateXYZ"); l.new(pos, sep.inputs[0])
    def ramp(v, a0, a1, b0=0., b1=1.): q = n.new("ShaderNodeMapRange"); q.interpolation_type = "SMOOTHSTEP"; l.new(v, q.inputs[0]); q.inputs[1].default_value, q.inputs[2].default_value, q.inputs[3].default_value, q.inputs[4].default_value = a0, a1, b0, b1; return q.outputs[0]
    def do(op, x, y):
        q = n.new("ShaderNodeMath"); q.operation = op
        for k, v in enumerate((x, y)):
            if isinstance(v, (int, float)): q.inputs[k].default_value = v
            else: l.new(v, q.inputs[k])
        return q.outputs[0]
    def noise(size, detail): v = n.new("ShaderNodeVectorMath"); v.operation = "MULTIPLY"; l.new(pos, v.inputs[0]); v.inputs[1].default_value = size; q = n.new("ShaderNodeTexNoise"); l.new(v.outputs[0], q.inputs["Vector"]); q.inputs["Scale"].default_value = 1; q.inputs["Detail"].default_value = detail; return q.outputs[0]
    z = sep.outputs[2]; g = HO.z; foot = do("MULTIPLY", ramp(z, g + .05, g + .95, 1., 0.), ramp(noise((1.7, 1.7, 2.6), 6), .3, .72)); runs = ramp(noise((7.5, 7.5, .35), 4), .5, .78); under = 0.
    for top, deep in ((2.31, .75), (3.21, .9), (6.41, 1.1)): under = do("MAXIMUM", under, do("MULTIPLY", ramp(z, g + top - deep, g + top), do("LESS_THAN", z, g + top)))
    fac = do("MINIMUM", do("ADD", do("MULTIPLY", foot, .62 * amount), do("MULTIPLY", do("MULTIPLY", under, runs), .34 * amount)), .8); mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; l.new(fac, mx.inputs[0]); mx.inputs[6].default_value = b.inputs["Base Color"].default_value; mx.inputs[7].default_value = (.36, .21, .115, 1); l.new(mx.outputs[2], b.inputs["Base Color"]); return m
def house():
    global HO, B, plaster, orange, brown, steel, paver, lawn, timber, white, dark, L, ROOMS
    B, HO = T["B"], T["GATE"] + Vector((0, 4, 0)); white, dark = T["white"], T["dark"]; L = lambda x, y, z=0: HO + Vector((x, y, z))
    plaster = skin(pbr("white_plaster_02", .5, "2k", None, None, .45), (.8, .7, .55)); band = skin(pbr("white_plaster_rough_01", .5, "2k"), (.36, .07, .022)); paver = pbr("concrete_pavers_02", .38, "2k", (1, .86, .74)); lawn = pbr("sparse_grass", .3, "2k", (.95, 1.5, .5)); timber = pbr("wood_floor_deck", .6, "2k", (1, .62, .4)); floor_ = pbr("terrazzo_tiles", .5, "2k", (1, .96, .9))
    weather(plaster); weather(band, .9)
    orange = mat("gatepaint", NIGHT, .34, 0, Coat_Weight=.4); brown = mat("cocoa", COCOA, .4); steel = mat("steel", (.32, .33, .35), .32, .9); glass = mat("pane", (.92, .96, .96), .02, 0, Transmission_Weight=1, IOR=1.1); inner = mat("inner", (.62, .4, .24), .8); cloth_ = mat("curtain", (.8, .74, .62), .9)
    b = lambda *v: B(HO, *v)
    # Ground: a paved drive, lawns either side, a dropped kerb to the road.
    b(-3.2, 0, -.3, 4.9, 9, .06, paver); b(-12.5, 0, -.3, -3.2, 19, .04, lawn); b(4.9, 0, -.3, 12.5, 19, .04, lawn); b(-3.2, 9, -.3, 4.9, 19, .05, lawn); b(-7.4, 6.6, -.2, 7.4, 9.1, .13, floor_)
    e = lambda x: -6.05 + .1 * x; z = .05; x0, x1 = -3.4, 4.7
    mesh("apron", [L(x0, e(x0) - .55, -.29), L(x1, e(x1) - .55, -.29), L(x1, e(x1) + .15, z), L(x0, e(x0) + .15, z), L(x1, .05, z), L(x0, .05, z)], [(0, 1, 2, 3), (3, 2, 4, 5)], paver, 0)
    # The wall, its gate and its door.
    for x0, x1 in ((-12.5, -2.9), (4.3, 12.5)):
        b(x0, 0, -.2, x1, .22, 2.3, plaster); b(x0, -.03, 0, x1, 0, .5, band); b(x0 - .02, -.07, 2.3, x1 + .02, .29, 2.4, brown)
    for x in (-12.5, 12.28): b(x, .22, -.2, x + .22, 19, 2.3, plaster); b(x - .05, .22, 2.3, x + .27, 19, 2.4, brown)
    b(-12.5, 19, -.2, 12.5, 19.22, 2.3, plaster)
    for x in (-2.95, 2.45, 4.0):
        b(x, -.12, 0, x + .42, .36, 2.65, plaster); b(x - .06, -.18, 2.65, x + .48, .42, 2.75, brown); b(x + .13, -.15, 1.75, x + .29, -.12, 2.25, T["lit"]("post", (1, .72, .42), 9)); T["lamp"]((HO.x + x + .21, HO.y - .35, 2.0), 14, (1, .7, .42), .1, "POINT")
    for z in (.12, 1.1, 2.12): b(-2.55, .06, z, 2.45, .12, z + .09, orange)
    for i in range(42): b(-2.53 + i * .1185, .03, .12, -2.46 + i * .1185, .06, 2.21, orange)
    b(2.87, .06, .1, 4.0, .12, 2.2, brown)
    for i in range(6): b(2.93, .03, .25 + i * .32, 3.94, .06, .5 + i * .32, orange)
    b(3.02, -.03, 1.05, 3.06, .03, 1.35, steel); b(4.1, -.16, 1.2, 4.3, -.12, 1.55, dark); b(4.13, -.17, 1.38, 4.27, -.16, 1.52, T["lit"]("bell", (.5, .75, 1), 2)); T["words"]("24", (HO.x + 5.0, HO.y - .03, 1.65), .5, brown)
    # The house: walls laid round their openings.
    def face(y, x0, x1, z0, z1, holes, m, th=.2):
        xs = sorted({x0, x1, *(v for h in holes for v in h[:2])}); zs = sorted({z0, z1, *(v for h in holes for v in h[2:4])})
        for p, q in zip(xs, xs[1:]):
            for r, t in zip(zs, zs[1:]):
                if not any(h[0] <= p and q <= h[1] and h[2] <= r and t <= h[3] for h in holes): b(p, y, r, q, y + th, t, m)
    def window(x0, x1, z0, z1, y, n=2):
        for p, q, r, t in ((x0, x1, z0, z0 + .06), (x0, x1, z1 - .06, z1), *((x0 + (x1 - x0 - .05) * i / n, x0 + (x1 - x0 - .05) * i / n + .05, z0, z1) for i in range(n + 1))): b(p, y + .06, r, q, y + .13, t, brown)
        b(x0, y + .09, z0, x1, y + .1, z1, glass); w = (x1 - x0) * .17
        for s0 in (x0 + .03, x1 - .03 - w):
            v = [L(s0 + w * i / 40, y + .32 + .035 * math.sin(i * 1.15), z) for i in range(41) for z in (z0 + .02, z1 + .1)]; mesh("curtain", v, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(40)], cloth_, 60)
    low = [(-6.2, -2.6, .2, 2.65), (-1.5, -.3, .15, 2.55), (2.3, 5.8, .85, 2.55)]; up = [(1.0, 4.4, 3.52, 5.95), (5.2, 6.5, 4.35, 5.95), (-2.6, -2.0, 4.0, 5.95)]
    face(9, -7, 7, 0, 3.2, low, plaster); face(9, -3.2, 7, 3.5, 6.4, up, plaster); window(*low[0], 9, 3); window(*low[2], 9, 3); window(*up[0], 9, 3); window(*up[1], 9, 1); window(*up[2], 9, 1); b(-1.5, 9.06, .15, -.3, 9.12, 2.55, timber); b(-.52, 9.0, 1.0, -.48, 9.05, 1.5, steel)
    for x, y0, z0, z1 in ((-7, 9.2, 0, 3.2), (6.8, 9.2, 0, 6.4), (-3.2, 9.2, 3.5, 6.4)): b(x, y0, z0, x + .2, 17, z1, plaster)
    b(-7, 17, 0, 7, 17.2, 3.2, plaster); b(-3.2, 17, 3.5, 7, 17.2, 6.4, plaster); b(-7.5, 6.7, 3.2, 7.5, 17.4, 3.5, plaster); b(-7.55, 6.65, 3.42, 7.55, 6.7, 3.52, brown); b(-3.9, 7.4, 6.4, 7.7, 17.8, 6.65, plaster); b(-3.95, 7.35, 6.4, 7.75, 7.4, 6.72, brown); b(-3.8, 7.5, 6.36, 7.6, 9, 6.4, timber)
    for i in range(16): b(-1.75 + i * .155, 8.88, 3.55, -1.67 + i * .155, 9, 6.36, timber)
    for x in (-7.2, 6.95): b(x, 6.85, .1, x + .25, 7.1, 3.2, plaster)
    for x in [.4 + i * .118 for i in range(59)]: b(x, 6.86, 3.5, x + .016, 6.876, 4.45, brown)
    b(.38, 6.84, 4.45, 7.36, 6.9, 4.5, timber); b(.38, 6.86, 3.5, .42, 9, 4.45, glass)
    # Rooms behind the glass, each with a lamp that comes on at dusk.
    ROOMS = [(-6.9, -2, 0, 3.2), (1.6, 6.7, 0, 3.2), (-.2, 6.7, 3.5, 6.4), (-3.0, -.3, 3.5, 6.4)]
    for x0, x1, z0, z1 in ROOMS:
        b(x0, 13.2, z0, x1, 13.3, z1, inner); b(x0, 9.2, z0, x0 + .06, 13.2, z1, inner); b(x1 - .06, 9.2, z0, x1, 13.2, z1, inner); b(x0, 9.2, z0, x1, 13.2, z0 + .16, timber); b(x0, 9.2, z1 - .06, x1, 13.2, z1, white)
        T["lamp"](((x0 + x1) / 2 + HO.x, HO.y + 11, z1 - .3), 170, (1, .68, .38), 1.2); b(x0 + 1, 13.16, z0 + 1.3, x0 + 2.1, 13.2, z0 + 2.1, orange)
    for x in (-5.8, -3.3, -.9, 1.6, 4.2, 6.2): T["lamp"]((HO.x + x, HO.y + 7.9, 3.15), 11, (1, .72, .42), .12)

twn = (ROOT / "town.py").read_text(encoding="utf8"); twn = twn[:twn.index("# ---------- Light: the last of the sun")]; i, j = cut(twn, "# ---------- The gate: a walled compound", "\n# ----------"); twn = twn[:i] + "HOUSE()" + twn[j:]
assert "(GATE.x, GATE.y + 8, 17)" in twn; twn = twn.replace("(GATE.x, GATE.y + 8, 17)", "(GATE.x, GATE.y + 13, 21)")
old = 'if t["k"] not in ("grass", "shrub") and '; assert old in twn; twn = twn.replace(old, old + 'not (t["k"] == "ashoka" and abs(t["p"][0] - GATE.x) < 16 and abs(t["p"][2] + GATE.y) < 26) and ')  # the pillar trees that stood between the street and the house
T = dict(__name__="town", __file__=str(ROOT / "town.py"), HOUSE=house); exec(compile(twn, "town.py", "exec"), T); s, G, F, person, put = T["s"], T["G"], T["F"], T["person"], T["put"]; PEOPLE = F["PEOPLE"]
tro = (ROOT / "trotro.py").read_text(encoding="utf8"); i, j = cut(tro, "def line(P):", "\nHIGH = []"); exec(compile(tro[i:j], "trotro.py", "exec"), globals())
hide = lambda o, v=True: [q.__setattr__("hide_render", v) for q in (o, *o.children_recursive)]
for o in (T["pump"], T["guard"], T["shopper"], T["keeper"]): hide(o)

# ---------- The garden: scanned plants, a hedge, and bougainvillea over the wall.
shrubs = [asset(q) for q in ("shrub_01", "shrub_02", "shrub_04")]; grass = [asset(q) for q in ("grass_medium_01", "grass_medium_02")]; pots = [asset(q) for q in ("potted_plant_01", "potted_plant_02", "potted_plant_04")]
for k in range(1500):
    x, y = rnd.uniform(-12, 12), rnd.uniform(.5, 18.5)
    if (-3.4 < x < 5.1 and y < 9.2) or (-7.6 < x < 7.6 and y > 6.4): continue
    put(rnd.choice(grass), L(x, y, .02), rnd.uniform(0, 360), rnd.uniform(.35, .7))
for x, y in [(q, .95) for q in (-11.6, -10.3, -9.0, -7.9, 5.9, 10.6, 11.6)] + [(-11.7, q) for q in (3, 5, 7, 12)] + [(11.7, q) for q in (3, 5.2, 8, 11)] + [(-7.9, 9.6), (7.9, 9.4)]: put(rnd.choice(shrubs), L(x, y, .02), rnd.uniform(0, 360), rnd.uniform(.7, 1.15))
for x, y, z in ((-2.05, 8.5, .13), (.2, 8.5, .13), (6.6, 8.5, 3.5), (.85, 8.6, 3.5), (6.5, 7.3, .13)): put(rnd.choice(pots), L(x, y, z), rnd.uniform(0, 360), 1.1)
put(asset("outdoor_table_chair_set_01"), L(-5.0, 7.6, .13), 20); put(asset("sofa_02"), L(-4.4, 12.2, .16), 0); put(asset("sofa_02"), L(3.2, 12.3, 3.66), 0)
petal, leaf = mat("petal", (.62, .012, .16), .6, 0, Subsurface_Weight=.2), mat("leaf", (.035, .1, .018), .55)
def bough(spots, name):
    for m, n_, size in ((leaf, 1500, .05), (petal, 1700, .042)):
        v, f = [], []
        for cx, cy, cz, r in spots:
            for _ in range(n_):
                p = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized() * r * rnd.uniform(.55, 1.08); p.z *= .62; p.x *= 1.5; c = L(cx, cy, cz) + p; u = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized(); w_ = u.orthogonal().normalized() * size * rnd.uniform(.6, 1.2); u = u * size; k = len(v); v += [c - u, c + w_, c + u, c - w_]; f.append((k, k + 1, k + 2, k + 3))
        mesh(name, v, f, m, 0)
bough([(-4.3, .1, 2.5, .55), (-5.4, .05, 2.6, .7), (-6.6, .1, 2.45, .55), (-5.1, -.2, 1.95, .42), (-6.0, -.2, 1.8, .36)], "bough"); bough([(7.6, 6.9, 3.6, .5), (7.7, 7.1, 2.9, .4), (11.8, .2, 2.5, .6)], "bough2")

# ---------- Cameras on the wall and the house: a white housing, a hood, a dark eye.
eye, shell = mat("eye", (.004, .005, .008), .05, 0, Coat_Weight=1), mat("shell", (.78, .78, .76), .32, 0, Coat_Weight=.3)
def cctv(at, aim, big=1.0):
    e = bpy.data.objects.new("cctv", None); s.collection.objects.link(e); d = Vector(aim) - Vector(at)
    parts = [box(-.045, -.13, -.04, .045, .12, .045, shell), box(-.054, -.175, .046, .054, .125, .054, shell), box(-.055, -.175, .005, -.05, .1, .054, shell), box(.05, -.175, .005, .055, .1, .054, shell), box(-.018, .02, -.13, .018, .056, -.04, shell), box(-.043, -.134, -.038, .043, -.13, .043, dark)]
    ring = lathe("ring", [(.021, 0), (.031, 0), (.031, .012), (.021, .012), (.021, 0)], steel, 48); lens = lathe("lens", [(0, .009), (.012, .007), (.021, 0)], eye, 48); led = lathe("led", [(0, 0), (.004, 0), (.004, .003), (0, .003)], T["lit"]("beamled", NIGHT, 9), 16)
    for o, x, z in ((ring, 0, .004), (lens, 0, .004), (led, .031, -.026)): o.rotation_euler = (R(90), 0, 0); o.location = (x, -.134, z); parts.append(o)
    for o in parts: o.parent = e; bv = o.modifiers.new("b", "BEVEL"); bv.width = .004; bv.segments = 2
    e.location = at; e.scale = (big,) * 3; e.rotation_euler = d.to_track_quat("-Y", "Z").to_euler(); return e
POLE = L(-5.05, 1.9, 2.78); B(HO, -5.075, 1.92, 0, -5.025, 1.97, 2.68, brown); B(HO, -5.09, 1.9, 2.62, -5.01, 1.98, 2.67, brown); cctv(POLE, POLE + Vector((-1.0, -.75, -.28)), 1.25)
for at, aim in (((-2.74, -.2, 2.95), (0, -6, 0)), ((4.2, -.2, 2.95), (8, -4, 0)), ((-6.9, 8.85, 2.95), (-11, 1, 0)), ((6.9, 8.85, 6.1), (10, 0, 0)), ((-3.1, 8.85, 6.1), (-8, 0, 0))): cctv(L(*at), L(*aim), 1.35)

# ---------- The people and what they hold. CAST[n] is only there at stage n.
CAST = {n_: [] for n_ in range(N)}; HANDS = []
def cast(n_, *things):
    for o in things: CAST[n_].append(o)
    return things[0]
def dress(o, color, blue=False):
    """New colour for the clothes, same folds. The guard's cloth is the grey in the scan, the attendant's is the blue; skin is neither."""
    for m in {m for q in o.children_recursive if q.type == "MESH" for m in q.data.materials if m and m.name.startswith("body")}:
        n, l = m.node_tree.nodes, m.node_tree.links; b = next(q for q in n if q.type == "BSDF_PRINCIPLED"); i_ = b.inputs["Base Color"]
        if not i_.links: continue
        src = i_.links[0].from_socket; sp = n.new("ShaderNodeSeparateColor"); sp.mode = "HSV"; l.new(src, sp.inputs[0]); k = n.new("ShaderNodeMath" if blue else "ShaderNodeMapRange")
        if blue: k.operation = "COMPARE"; l.new(sp.outputs[0], k.inputs[0]); k.inputs[1].default_value = .61; k.inputs[2].default_value = .12
        else: l.new(sp.outputs[1], k.inputs[0]); k.inputs[1].default_value = .42; k.inputs[2].default_value = .6; k.inputs[3].default_value = 1; k.inputs[4].default_value = 0
        pw = n.new("ShaderNodeMath"); pw.operation = "POWER"; l.new(sp.outputs[2], pw.inputs[0]); pw.inputs[1].default_value = .6; sc = n.new("ShaderNodeVectorMath"); sc.operation = "SCALE"; sc.inputs[0].default_value = tuple(v * 2.2 for v in color); l.new(pw.outputs[0], sc.inputs["Scale"])
        mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; l.new(k.outputs[0], mx.inputs[0]); l.new(src, mx.inputs[6]); l.new(sc.outputs[0], mx.inputs[7]); l.new(mx.outputs[2], i_)
    return o
def who(n_, kind, x, y, turn, clip, start=0, z=.06, speed=1., color=None):
    o = cast(n_, person(kind, L(x, y, z), turn, clip, start, speed))
    if color: dress(o, color, kind == "attendant")
    return o
def screen(name, lines):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", (340, 700), (255, 246, 241)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 340, 120), fill=(249, 96, 42)); big = lambda n_: ImageFont.load_default(size=n_)
    for y, size, text, fill in lines:
        if fill == "tick": d.rounded_rectangle((24, y, 316, y + 130), 26, fill=(23, 89, 140)); d.text((170, y + 65), text, font=big(size), fill="white", anchor="mm"); continue
        d.text((170, y), text, font=big(size), fill=fill, anchor="mm")
    p = CACHE / f"{name}.png"; im.save(p); m = mat(name, (0, 0, 0), .15, 0, Emission_Strength=1.5, Coat_Weight=.6); t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(p)); m.node_tree.links.new(t.outputs[0], m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"]); return m
def phone(o, m, size=1.0):
    arm = next(q for q in o.children_recursive if q.type == "ARMATURE"); slab = box(-.039, -.004, -.079, .039, .004, .079, F["slab"].data.materials[0]); q = quad("beamscreen", [(-.035, -.0047, .005), (.035, -.0047, .005), (.035, -.0047, .153), (-.035, -.0047, .153)], m); q.parent = slab; slab.scale = (size,) * 3; HANDS.append((arm, slab)); return cast(next(n_ for n_, c in CAST.items() if o in c), slab)
INK = (46, 18, 11)
PASS = screen("beampass", [(60, 46, "Guest code", "white"), (178, 80, "246 810", INK), (250, 38, "Ama Owusu", INK), (290, 58, "Allow in", "tick"), (470, 32, "GR 2207-24", INK)]); ASK = screen("beamask", [(60, 46, "At the gate", "white"), (180, 50, "Delivery", INK), (235, 34, "for house 24", INK), (280, 60, "Allow", "tick"), (470, 46, "Refuse", INK)])
g1 = who(1, "guard", -2.0, -3.0, 90, "phone", 120, color=DAY); cast(0, g1, phone(g1, PASS, 1.25))  # one guard for the opening and the visitor, who drives in between the two
rider = who(2, "attendant", -.9, -4.4, 86, "phone", 40, color=(.95, .42, .012)); texting = PEOPLE[-1][0]; phone(rider, F["scr"].data.materials[0]); owner = who(2, "buyer", 2.7, 7.3, 38, "talk", 110, 3.52); own = PEOPLE[-1][0]  # one skeleton for all the men, so the owner can use the phone clip
own.action = texting.action; own.action_slot = texting.action.slots[0]; own.action_frame_start, own.action_frame_end = texting.action_frame_start, texting.action_frame_end; phone(owner, ASK, 1.2); who(2, "guard", .5, -4.5, -84, "idle", 60, color=DAY)
who(3, "keeper", -.9, 6.0, -70, "idle", 20); who(3, "buyer", -2.2, 5.6, 62, "talk", 60); who(3, "guard", 2.0, 1.2, 175, "idle", 80, color=DAY)
STRAY = Vector((6.4, 1.6, .05)); figure = who(4, "attendant", STRAY.x, STRAY.y, -118, "walk", 9, speed=.12, color=(.012, .012, .014))
g5 = who(5, "guard", 7.2, 2.6, 52, "phone", 200, color=DAY); who(6, "guard", 1.7, -1.5, -24, "idle", 30, color=DAY); who(6, "keeper", -.9, 5.6, -10, "idle", 20)
CARS = T["CARS"]
for o in {q for c in CARS[:2] for q in c.children_recursive if q.type == "MESH" and any(m and m.name.startswith("paint") for m in q.data.materials)}:
    m = o.data.materials[0]; b = m.node_tree.nodes["Principled BSDF"]
    for l in list(b.inputs["Base Color"].links): m.node_tree.links.remove(l)
    b.inputs["Base Color"].default_value = (.62, .63, .64, 1); b.inputs["Roughness"].default_value = .38; b.inputs["Coat Weight"].default_value = .5; b.inputs["Coat Roughness"].default_value = .08
    if "custom_normal" in o.data.attributes: o.data.attributes.remove(o.data.attributes["custom_normal"])
    import bmesh
    k = bmesh.new(); k.from_mesh(o.data); bmesh.ops.remove_doubles(k, verts=k.verts, dist=max(o.dimensions) / max(o.matrix_world.to_scale()) * 4e-4); [f_.__setattr__("smooth", True) for f_ in k.faces]; k.to_mesh(o.data); k.free(); o.data.set_sharp_from_angle(angle=R(38)); w_ = o.modifiers.new("n", "WEIGHTED_NORMAL"); w_.keep_sharp = True
CARS[0].location = L(1.2, 4.0, .06); CARS[0].rotation_euler = (0, 0, R(-90)); CARS[1].location = L(.35, -3.1, .05); CARS[1].rotation_euler = (0, 0, R(90)); cast(1, CARS[1])

# The rider's motorbike, with a box for parcels.
def bike(at, turn):
    e = bpy.data.objects.new("bike", None); s.collection.objects.link(e); tyre = mat("tyre", (.012, .012, .013), .8); red = mat("bikered", (.35, .01, .012), .25, 0, Coat_Weight=.6); seat = mat("seat", (.015, .014, .014), .6); parts = []
    def rod(p, q, r, m): p, q = Vector(p), Vector(q); o = lathe("rod", [(0, 0), (r, 0), (r, (q - p).length), (0, (q - p).length)], m, 16); o.rotation_euler = (q - p).to_track_quat("Z", "Y").to_euler(); o.location = p; parts.append(o)
    for y in (-.62, .62):
        for prof, m in (([(.24, -.045), (.29, -.045), (.31, 0), (.29, .045), (.24, .045), (.24, -.045)], tyre), ([(.215, -.03), (.24, -.03), (.24, .03), (.215, .03), (.215, -.03)], steel), ([(0, -.05), (.05, -.05), (.05, .05), (0, .05)], steel)): o = lathe("wheel", prof, m, 48); o.rotation_euler = (0, R(90), 0); o.location = (0, y, .31); parts.append(o)
        for i in range(12): c, d = math.cos(i * .5236), math.sin(i * .5236); rod((0, y, .31), (0, y + c * .22, .31 + d * .22), .003, steel)
    for x in (-.075, .075): rod((x, -.62, .31), (x, -.42, .92), .018, steel); rod((x, .62, .31), (x, .1, .45), .016, dark); rod((x, .55, .36), (x, .42, .74), .02, steel)
    rod((-.34, -.36, 1.02), (.34, -.36, 1.02), .012, dark); rod((0, -.42, .9), (0, .1, .5), .03, dark); rod((.12, 0, .3), (.14, .85, .36), .035, steel); rod((-.3, -.36, 1.02), (-.34, -.44, 1.2), .006, dark); rod((.3, -.36, 1.02), (.34, -.44, 1.2), .006, dark)
    for v, m, w in (((-.12, -.32, .66, .12, .12, .9), red, .07), ((-.12, .1, .72, .12, .62, .82), seat, .045), ((-.13, -.16, .28, .13, .2, .6), steel, .05), ((-.07, -.95, .6, .07, -.4, .64), red, .02), ((-.07, .5, .62, .07, .95, .67), red, .02), ((-.1, -.56, .84, .1, -.44, 1.02), dark, .04), ((-.22, .5, .84, .22, .98, 1.26), orange, .035), ((-.23, .49, 1.2, .23, .99, 1.24), brown, .01)): o = box(*v, m); bv = o.modifiers.new("b", "BEVEL"); bv.width = w; bv.segments = 4; parts.append(o)
    lens = lathe("lens", [(0, 0), (.07, 0), (0, .02)], mat("headlamp", (.8, .85, .9), .05, .2), 32); lens.rotation_euler = (R(90), 0, 0); lens.location = (0, -.565, .93); parts.append(lens)
    for o in parts: o.parent = e
    e.location = at; e.rotation_euler = (0, R(7), R(turn)); return e
cast(2, bike(L(-2.3, -4.6, .05), 40)); card = asset("cardboard_box_01"); cast(2, put(card, L(-.75, -3.75, .05), 25, 1.0))

# 02:00. A light comes on over the lawn, and the camera has already drawn a box round what moved.
def beam(n_, at, aim, power, angle, color, soft=.05):
    d = bpy.data.lights.new("beam", "SPOT"); d.energy = power; d.color = color; d.spot_size = R(angle); d.spot_blend = .5; d.shadow_soft_size = soft; o = bpy.data.objects.new("beam", d); s.collection.objects.link(o); look(o, at, aim); return cast(n_, o)
flood = beam(4, L(11.9, 6.8, 4.2), L(6.0, 1.4, .3), 1900, 58, (.8, .9, 1))
EYE4 = L(-9.4, 5.7, 5.5); mark = mat("beammark", (0, 0, 0), .5, 0, Emission_Color=(*NIGHT, 1), Emission_Strength=3.2); tag = bpy.data.objects.new("mark", None); s.collection.objects.link(tag); w_, h_, t_ = .72, 1.12, .035
for x in (-1, 1):
    for z in (-1, 1):
        for v in ((min(x * w_, x * (w_ - .34)), 0, z * h_ - t_ / 2, max(x * w_, x * (w_ - .34)), .01, z * h_ + t_ / 2), (x * w_ - t_ / 2, 0, min(z * h_, z * (h_ - .34)), x * w_ + t_ / 2, .01, max(z * h_, z * (h_ - .34)))): box(*v, mark).parent = tag
c_ = bpy.data.curves.new("mark", "FONT"); c_.body = "Movement 02:04"; c_.size = .3; c_.align_x = "CENTER"; c_.extrude = .003; c_.materials.append(mark); o = bpy.data.objects.new("mark", c_); s.collection.objects.link(o); o.parent = tag; o.rotation_euler = (R(90), 0, 0); o.location = (0, 0, h_ + .2); back = box(-1.12, .012, h_ + .08, 1.12, .02, h_ + .5, brown); back.parent = tag
tag.location = L(STRAY.x, STRAY.y, .98) + (EYE4 - L(*STRAY)).normalized() * .6; tag.rotation_euler = (L(*STRAY) - EYE4).to_track_quat("Y", "Z").to_euler(); cast(4, tag)

# 02:06. The torch finds how it got in: a ladder left against the wall, beside the plate the guard scans on every round.
rung = pbr("weathered_planks", 1.2, "2k", (1, .8, .6)); lad = bpy.data.objects.new("ladder", None); s.collection.objects.link(lad)
for x in (-.22, .22): box(x - .025, -.035, 0, x + .025, .035, 2.75, rung).parent = lad
for i in range(8): box(-.22, -.02, .3 + i * .31, .22, .02, .34 + i * .31, rung).parent = lad
lad.location = L(8.45, 1.0, .04); lad.rotation_euler = (R(16), 0, R(3)); cast(5, lad); cast(4, lad)
plate = lathe("plate", [(0, 0), (.17, 0), (.17, .012), (0, .012)], mat("plate", (.7, .06, .008), .7), 64); plate.rotation_euler = (R(-90), 0, 0); plate.location = L(7.72, .222, 1.5); qr = random.Random(4); cell = .018; paper = mat("paper", (.85, .84, .8), .5); B(HO, 7.62, .234, 1.4, 7.82, .238, 1.6, paper)
for i in range(10):
    for j in range(10):
        if qr.random() < .5: B(HO, 7.63 + i * cell, .238, 1.41 + j * cell, 7.63 + (i + 1) * cell, .2395, 1.41 + (j + 1) * cell, dark)
TORCH = lathe("torch", [(0, 0), (.02, 0), (.02, .17), (.034, .205), (.034, .245), (0, .24)], dark, 32); lathe("band", [(.02, .15), (.0235, .15), (.0235, .168), (.02, .168)], orange, 32).parent = TORCH; lathe("bulb", [(0, .2415), (.03, .2415), (.03, .243), (0, .243)], T["lit"]("beambulb", (1, .92, .78), 14), 32).parent = TORCH; cast(5, TORCH); FIND = L(8.08, .4, 1.3); glowing = beam(5, L(7.3, 2.2, 1.3), FIND, 40, 62, (1, .9, .74), .03); glowing.data.spot_blend = 1; TORCHARM = next(q for q in g5.children_recursive if q.type == "ARMATURE")

# ---------- Light. trotro.py's skies and sun by the hour, with the morning sun moved to the front of the house. 0 dawn, 1 morning, 2 noon, 3 dusk, 4 night, 5 dawn again.
i, j = cut(tro, "# ---------- Light. One place's", "# ---------- The camera."); lit_ = tro[i:j]
for old, new in (('"qwantani_dawn_puresky", 150', '"qwantani_dawn_puresky", 185'), ('"qwantani_morning_puresky", 205', '"qwantani_morning_puresky", 325'), ("(0, 84, 118,", "(0, 84, 72,"), ("(.6, 80, 112, 1.4", "(.6, 76, 66, 2.6"), ("(2.6, 66, -60, 3,", "(2.6, 71, -24, 4.4,"), ("(3, 84, -74, .5", "(3, 84, -34, .5")): assert old in lit_, old; lit_ = lit_.replace(old, new)
exec(compile(lit_, "trotro.py", "exec"), globals()); bpy.context.view_layer.update()
# What glows, by its material. Phone screens (a picture on the glow) and the beams keep their own light; all else follows the hour.
OWNER = {m.node_tree: m.name.split(".")[0] for m in bpy.data.materials if m.node_tree}; EMIT = [(q, e, OWNER.get(q.id_data, "")) for q, e in EMIT if not q.node.inputs["Emission Color"].is_linked]; EMIT = [(q, e, .002 if k in ("can", "fascia", "num", "pn", *(f"sw{n_}" for n_ in range(6))) else 1) for q, e, k in EMIT if not k.startswith("beam")]
HOMES = {o.data.name: o.matrix_world.translation - HO for o in s.objects if o.type == "LIGHT"}; STAY = T["STN"] - HO
def asleep(p): return .004 if (p - STAY).length < 26 or p.x > 14 and abs(p.y) < 40 else .05 if p.y > 10 and abs(p.x) < 8 else .3 if p.y > 7 and abs(p.x) < 8 else 1
LAMPS = [(d, e, asleep(HOMES[d.name])) for d, e in LAMPS]; assert sum(k == .004 for *_, k in LAMPS) >= 4, "the station lamps were not found"; print("glow", len(EMIT), "lamps", len(LAMPS), "station", sum(k == .004 for *_, k in LAMPS))
for k in (0, 1, 3):  # more colour in the first and last light
    b = BG[k][0]; w_ = b.id_data; src = b.inputs[0].links[0].from_socket; hs = w_.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 1.75; w_.links.new(src, hs.inputs["Color"]); w_.links.new(hs.outputs[0], b.inputs[0])
s.cycles.diffuse_bounces = 3; sun.data.angle = R(.9)

# ---------- The camera: at, aim, lens, f-stop, exposure, hour; tall screens get their own framing.
def animate(sway):
    for x, start, speed in PEOPLE: n_ = x.action_frame_end - x.action_frame_start; x.strip_time = x.action_frame_start + min(n_, start + sway * speed)
    s.frame_set(1); bpy.context.view_layer.update()
def bone(arm, name):
    """The palm or the middle of the head, from the joints: how far a bone's tip reaches differs from one rig to the next."""
    j_ = lambda n_: arm.matrix_world @ arm.pose.bones[n_].head
    return j_(name).lerp(j_("Bip01 R Finger2"), .75) if name.endswith("Hand") else j_(name) + Vector((0, 0, .09))
animate(0); arm1 = HANDS[0][0]; hnd, head = bone(arm1, "Bip01 R Hand"), bone(arm1, "Bip01 Head"); print("HAND", [round(v, 2) for v in hnd - HO], "HEAD", [round(v, 2) for v in head - HO])
def S_(at, aim, lens, stop, ev, hour, tall): v = tall if TALL else (at, aim, lens); return dict(at=Vector(v[0]), aim=Vector(v[1]), lens=v[2], stop=stop, ev=ev, hour=hour)
P1 = head + Vector((-.42, -.36, .1)); P1t = head + Vector((-.5, -.36, .13))
STOPS = [
    S_(L(-4.7, -13.0, 1.7), L(.9, 2, 2.75), 28, 11, .95, .46, (L(-1.0, -8.6, 3.0), L(.35, 4, 2.7), 35)),               # morning: a house behind a wall
    S_(P1, hnd + Vector((.3, .02, -.03)), 38, 4, .3, 1.15, (P1t, hnd + Vector((.25, .0, .0)), 34)),                   # the guest's code
    S_(L(4.9, 8.55, 5.35), L(-.95, 1.9, 3.1), 25, 6, -.1, 2.0, (L(4.3, 8.5, 5.3), L(1.2, 2.6, 3.5), 27)),                # the owner lets a delivery in
    S_(L(-6.35, 1.35, 2.6), L(1.6, 7.6, 2.45), 29, 6, .45, 2.62, (L(-6.1, 1.3, 2.55), L(-2.0, 4.9, 2.45), 31)),      # evening, and a camera that watches it
    S_(EYE4, L(4.8, 1.8, 1.2), 36, 12, 1.2, 4.0, (EYE4 + Vector((2.2, -.4, .2)), L(6.2, 1.7, 1.2), 52)),             # 02:00, movement
    S_(L(9.35, 4.95, 1.62), L(7.62, 1.2, 1.3), 33, 4.5, 1.25, 4.0, (L(8.95, 5.0, 1.6), L(7.6, 1.3, 1.22), 45)),     # the torch
    S_(L(14.2, -6.2, 8.6), L(.6, 5.6, 1.5), 25, 12, .55, 5.72, (L(11.8, -6.4, 8.0), L(.9, 5.0, 1.9), 30))]           # and a quiet morning
VIA = [[L(-4.6, -8, 1.9)], [L(-4.6, -2.6, 4.4), L(-3.0, 1.4, 6.6), L(2.6, 3.6, 6.4)], [L(2.0, 4.4, 5.6), L(-3.2, 3.0, 4.4)], [L(-8.0, 3.2, 4.0)], [L(-5, 4.6, 5.6), L(3.0, 5.0, 4.4)], [L(10.4, 3.4, 4.6), L(12.8, -1.6, 7.3)]]
LIFT = {1: (20, 44), 3: (16, 43), 5: (12, 26)}  # degrees the view rises to the skyline halfway, so people change places out of sight
def turning(va, vb, x, lift):
    """Heading and tilt turn on their own, so the view never tips over or spins. x is the time through the move; the turn runs at an even pace with soft ends."""
    e = .25; v = 1 / (1 - e); g = v * x * x / (2 * e) if x < e else v * (x - e / 2) if x < 1 - e else 1 - v * (1 - x) ** 2 / (2 * e)
    ya, yb = math.atan2(va.x, va.y), math.atan2(vb.x, vb.y); yaw = ya + ((yb - ya + math.pi) % (2 * math.pi) - math.pi) * g; tilt = mix(math.asin(va.normalized().z), math.asin(vb.normalized().z), g) + R(lift) * math.sin(math.pi * x) ** 2
    return Vector((math.sin(yaw) * math.cos(tilt), math.cos(yaw) * math.cos(tilt), math.sin(tilt)))
def shot(f):
    i, u, r = where(f); A = STOPS[i]
    if not u:
        at, aim = A["at"], A["aim"]; far = (aim - at).length; right = (aim - at).cross(Vector((0, 0, 1))).normalized(); k = (1 - math.cos(2 * math.pi * r / LOOP)) / 2 * far * .018; return at + right * k + Vector((0, 0, k * .2)), aim, A["lens"], A["stop"], A["ev"], A["hour"], far
    C = STOPS[i + 1]; way = [A["at"], *VIA[i], C["at"]]; at = along(way, u)[0]; va, vb = A["aim"] - A["at"], C["aim"] - C["at"]; d_ = turning(va, vb, (r + 1) / (MOVE + 1), LIFT.get(i, (0, 0))[TALL]); far = mix(va.length, vb.length, u); q = lambda n_: mix(A[n_], C[n_], u)
    return at, at + d_ * far, q("lens"), q("stop") + 7 * math.sin(math.pi * u), q("ev"), q("hour"), far
cam = camera(30, 4); cam.data.clip_end = 9000; cam.data.clip_start = .03; cam.data.sensor_fit = "HORIZONTAL"; s.render.motion_blur_shutter = .3; s.render.fps = 24
# The visitor drives in from the street during the first move: a short run along the lane, then a turn onto the paving.
LANE = [Vector(v) for v in ((10.5, -7.05, 0), (7.5, -7.35, 0), (4.6, -7.64, 0), (3.4, -3.1, 0), (.35, -3.1, 0))]; ROAD = [LANE[0].lerp(LANE[1], n_ / 20) for n_ in range(20)]
for n_ in range(61): t = n_ / 60; ROAD.append(LANE[1] * (1 - t) ** 3 + LANE[2] * 3 * t * (1 - t) ** 2 + LANE[3] * 3 * t * t * (1 - t) + LANE[4] * t ** 3)
FAR = [0]
for p, q in zip(ROAD, ROAD[1:]): FAR.append(FAR[-1] + (q - p).length)
drive_ = CARS[1]; drive_.location = L(.35, -3.1, .05); bpy.context.view_layer.update(); WHEELS = []
for o in drive_.children_recursive:
    if o.type == "MESH" and o.name.startswith(("rim", "rubber")): ax = max(range(3), key=lambda n_: o.dimensions[n_]); a_ = o.matrix_world.to_3x3().col[ax]; v = [0, 0, 0]; v[ax] = 1 if a_.dot(Vector((0, 0, 1)).cross(Vector((-1, 0, 0)))) > 0 else -1; o.rotation_mode = "QUATERNION"; WHEELS.append((o, o.rotation_quaternion.copy(), Vector(v)))
assert len(WHEELS) == 4, [o.name for o in drive_.children_recursive]
def drive(x, key=None):
    from mathutils import Quaternion
    d = FAR[-1] * (1 - (1 - min(1, x / .88)) ** 1.7); n_ = max(1, next((k for k, v in enumerate(FAR) if v >= d), len(FAR) - 1)); p, q = ROAD[n_ - 1], ROAD[n_]; at = p.lerp(q, (d - FAR[n_ - 1]) / (FAR[n_] - FAR[n_ - 1])); c = q - p
    drive_.location = L(at.x, at.y, .05); drive_.rotation_euler = (0, 0, R(90) + (math.atan2(c.y, c.x) + math.pi) % (2 * math.pi) - (2 * math.pi if (math.atan2(c.y, c.x) + math.pi) % (2 * math.pi) > math.pi else 0))
    for o, rest_, v in WHEELS: o.rotation_quaternion = rest_ @ Quaternion(v, (d - FAR[-1]) / .29)
    if key is not None:
        drive_.keyframe_insert("location", frame=key); drive_.keyframe_insert("rotation_euler", frame=key); [o.keyframe_insert("rotation_quaternion", frame=key) for o, *_ in WHEELS]
def swaps():
    """When each person or thing may come or go in each move: only while the camera cannot see it. Rays from the camera to a grid of points in its box say when that is."""
    animate(0); dg = bpy.context.evaluated_depsgraph_get(); wide, high = (int(v) for v in a.size.split("x")); extras = {q.name for c in CAST.values() for o in c for q in (o, *o.children_recursive)}; pts = {}
    for o in {o for c in CAST.values() for o in c}:
        cs = [q.matrix_world @ Vector(c) for q in (m.evaluated_get(dg) for m in (o, *o.children_recursive) if m.type == "MESH") for c in q.bound_box]
        if cs: lo, hi = [min(c[k] for c in cs) for k in range(3)], [max(c[k] for c in cs) for k in range(3)]; pts[o] = [Vector((mix(lo[0], hi[0], x), mix(lo[1], hi[1], y), mix(lo[2], hi[2], z))) for x in (0, .5, 1) for y in (0, .5, 1) for z in (.02, .25, .5, .75, 1)]
    for arm, slab in HANDS: pts[slab] = pts[next(o for o in pts if arm in o.children_recursive)]
    pts[TORCH] = pts[g5]
    def seen(f, ps):
        at, aim, lens, *_ = shot(f); w_ = (aim - at).normalized(); rt = w_.cross(Vector((0, 0, 1))).normalized(); up = rt.cross(w_); k = lens / 36; sx, sy = (0, -.09) if TALL else (-.14, 0)
        for p in ps:
            v = p - at; z = v.dot(w_)
            if z < .05 or abs(v.dot(rt) / z * k - sx) > .53 or abs(v.dot(up) / z * k - sy) > .5 * high / wide + .03: continue
            go = at
            for _ in range(12):  # past the people and cars themselves, which are not all there
                hit, w2, _, _, o, _ = s.ray_cast(dg, go, v.normalized(), distance=(p - go).length)
                if not hit or (w2 - at).length > v.length - .15: return True
                if o.name not in extras: break
                go = w2 + v.normalized() * .02
        return False
    out = []
    for i in range(N - 1):
        row = {}
        for o in {*CAST[i]} ^ {*CAST[i + 1]}:
            if o not in pts: row[o] = MOVE // 2 + 1; continue
            look_ = [seen(i * (LOOP + MOVE) + LOOP + r, pts[o]) for r in range(MOVE)]; gone = [r for r, v in enumerate(look_) if not v]; leaves = o in CAST[i]
            row[o] = (gone[0] if leaves else gone[-1] + 1) if gone else 20 if i == 4 else MOVE // 2 + 1; print("SWAP", i, "out" if leaves else "in", o.name, row[o], "" if gone else "IN VIEW ALL THE WAY", "".join("#" if v else "." for v in look_), [round(v, 1) for v in o.location - HO], flush=True)
        out.append(row)
    start = [seen(LOOP + r, [L(at.x + dx, at.y + dy, z) for at in (ROAD[0],) for dx in (-2.3, 0, 2.3) for dy in (-.9, .9) for z in (.2, 1.4)]) for r in range(2)]; print("CAR STARTS", "IN VIEW" if any(start) else "out of view"); return out
def set_frame(f):
    f = int(f); i, u, r = where(f); at, aim, lens, stop, ev, hour, far = shot(f); cam.animation_data_clear(); look(cam, at, aim); cam.data.lens = lens; cam.data.shift_x = 0 if TALL else -.14; cam.data.shift_y = -.09 if TALL else 0; cam.data.dof.use_dof = stop < 11; cam.data.dof.aperture_fstop = stop; cam.data.dof.focus_distance = max(.3, far - (.3 if i == 1 and not u else 0)); s.render.use_motion_blur = u > 0
    if u:
        last = None
        for k, g in ((0, f - 1), (1, f), (2, f + 1)):
            p = shot(max(0, min(TOTAL - 1, g))); d_ = (p[1] - p[0]).normalized(); z = -math.atan2(d_.x, d_.y)  # angles straight from the heading: to_euler() may answer with the other set of angles, and the blur then sweeps between the two
            if last is not None: z += round((last - z) / (2 * math.pi)) * 2 * math.pi
            last = z; cam.location = p[0]; cam.rotation_euler = (R(90) + math.asin(d_.z), 0, z); cam.keyframe_insert("location", frame=k); cam.keyframe_insert("rotation_euler", frame=k)
        s.frame_set(1)
    s.view_settings.exposure = ev; j = min(5, int(hour)); t = hour - j; share = [0.0] * 5; share[j % 5] += 1 - t; share[(j + 1) % 5] += t
    for (b, k), v in zip(BG, share): b.inputs[1].default_value = k * v * (.42 if b is BG[4][0] else 1)
    h = hour if hour <= 4 else max(0, hour - 5); el, az, power, col = by_hour(h); sun.rotation_euler = (R(el), 0, R(az)); sun.data.energy = power; sun.data.color = col
    night = max(0, min(1, max(1 - h / .75, (h - 2.45) / .5))); thick, tone = HAZE(h) if not 4 < hour < 5 else [mix(x, y, hour - 4) for x, y in zip(HAZE(4), HAZE(0))]; T["haze"].inputs[1].default_value = T["m1"].inputs[1].default_value = T["THICK"] * thick; T["em"].inputs["Color"].default_value = (*tone, 1)
    late = max(0, min(1, (hour - 3) / .7 if hour < 4 else (5.35 - hour) / .3))
    for d, e, k in LAMPS: d.energy = e * night * mix(1, k, late)
    for q, e, k in EMIT: q.default_value = e * max(.12, night) * mix(1, k, late)
    shown = set(CAST[i]) if not u else {o for o, k in SWAP[i].items() if (r < k if o in CAST[i] else r >= k)} | set(CAST[i]) & set(CAST[i + 1])
    for things in CAST.values():
        for o in things: hide(o)
    for o in shown: hide(o, False)
    CARS[1].animation_data_clear(); [q.animation_data_clear() for q, *_ in WHEELS]
    if i == 0 and u:
        hide(CARS[1], False)
        for k in (0, 1, 2): drive((r + k) / (MOVE + 1), k)
        s.frame_set(1)
    else: drive(1)
    step = lambda x, lo, hi: ease((x - lo) / (hi - lo)); seen = step(u, .84, 1) if i == 3 else 1 - step(u, .06, .2) if i == 4 else 0
    hide(tag, seen <= 0); rest = .15 * (step(u, .5, .85) if i == 4 else 1 - step(u, .1, .5) if i == 5 else 0); flood.hide_render = seen + rest <= 0; flood.data.energy = 1500 * max(seen, rest); mark.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 5 * seen; glowing.data.energy = 40 * (step(u, .5, .85) if i == 4 else 1)
    animate((1 - math.cos(2 * math.pi * r / LOOP)) * 18 if not u else 0)
    for arm, slab in HANDS: h_, e_ = bone(arm, "Bip01 R Hand"), bone(arm, "Bip01 Head"); up = (e_ - h_).normalized(); slab.location = h_ + up * .03 - Vector((0, 0, .02)); slab.rotation_euler = up.to_track_quat("-Y", "Z").to_euler()
    h_ = bone(TORCHARM, "Bip01 R Hand"); d_ = (FIND - h_).normalized(); TORCH.location = h_ - d_ * .1; TORCH.rotation_euler = d_.to_track_quat("Z", "Y").to_euler(); glowing.location = h_ + d_ * .17; glowing.rotation_euler = d_.to_track_quat("-Z", "Y").to_euler()
SWAP = swaps()
def clear_way():
    dg = bpy.context.evaluated_depsgraph_get(); n_ = 0
    for f in range(LOOP, TOTAL - 1):
        if not where(f)[1]: continue
        p = shot(f)[0]; step = shot(f + 1)[0] - p
        for d in (step, *(Vector(v) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, -1), (0, 0, 1), (.7, .7, 0), (-.7, .7, 0), (.7, -.7, 0), (-.7, -.7, 0)))):
            if d.length < 1e-4: continue
            hit, w_, _, _, o, _ = s.ray_cast(dg, p, d.normalized(), distance=max(.45, step.length))
            if hit: n_ += 1; print("CLOSE", f, o.name if o else "", round((w_ - p).length, 2), [round(v, 1) for v in p - HO]); break
    print("way checked,", n_, "close", flush=True)
clear_way()
if a.shot == "stops": a.frames = ",".join(str(int(float(i)) * (LOOP + MOVE) + (LOOP + round(float(i) % 1 * MOVE) if "." in i else 0)) for i in a.frames.split(","))
if a.shot == "check": a.frames = "0"
a.shot = "t" if TALL else "w"; print("OBJECTS", len(s.objects)); render(a, lambda t: set_frame(round(t * (TOTAL - 1))), TOTAL)

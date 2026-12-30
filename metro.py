"""Spentech's film: a flight through one big town at dusk, just after rain. The streets and buildings stand where they do in Osu, Accra (metro_map.py; map data (c) OpenStreetMap contributors, ODbL).
python metro.py --shot look --size 960x540 --spp 32 --frames 0,1 --out out     (look: test views, stops: stage numbers, film: frame numbers)
1 unit = 1 m, x runs east, y north. Every building is one of about a hundred detailed ones, fitted to a real outline."""
import gzip, json, random, re, time, zlib
import numpy as np
from kit import *
import guard_city as gc
from guard_kit import Kit, PLA, WOR, CON, ASP, PAV, SLA, GRS, COR, BIT, MET, TIL, LAT, LAMP, PAINT, GLOSS, FAN, WOOD
T0 = time.time(); a = args(); W, H = map(int, a.size.split("x")); TALL = H > W; rnd = random.Random(11); s = reset(); C0 = s.collection
def say(*q): print(f"[{time.time() - T0:.0f}s]", *q)
D = json.load(gzip.open(ROOT / "metro_map.json.gz", "rt")); lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); hexa = lambda h: tuple(float(v) for v in lin(np.array([(h >> 16) & 255, (h >> 8) & 255, h & 255]) / 255))

# ---------- Surfaces: scanned photographs, tinted by the shape and by the building that wears them, then dirtied and rained on.
def cloud(n=1024):
    """Soft noise that repeats, as a picture: far cheaper than working noise out at every hit."""
    f = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.fftfreq(n)[None]) * n; q = np.fft.ifft2(np.fft.fft2(np.random.default_rng(3).normal(size=(n, n))) * np.where(f < 8, 0, 1 / np.maximum(f, 1) ** 1.7)).real; q = np.clip(.5 + q / q.std() * .115, 0, 1); i = bpy.data.images.new("cloud", n, n, float_buffer=True, is_data=True); i.pixels.foreach_set(np.dstack([q, q, q, np.ones_like(q)]).astype("f").ravel()); i.update(); return i
CLOUD = cloud(); TILE, GLOWN = 1655, 2048; GLOWMAP = bpy.data.images.new("lamplight", GLOWN, GLOWN, float_buffer=True, is_data=True)
class G:
    """Shader nodes written as sums."""
    def __init__(g, name): g.m = bpy.data.materials.new(name); g.m.use_nodes = True; g.t = g.m.node_tree; g.b = g.t.nodes["Principled BSDF"]
    def n(g, kind, **k):
        x = g.t.nodes.new("ShaderNode" + kind)
        for q, v in k.items(): setattr(x, q, v)
        return x
    def to(g, v, sock):
        if isinstance(v, bpy.types.NodeSocket): g.t.links.new(v, sock)
        else: sock.default_value = v
    def f(g, op, *v):
        x = g.n("Math", operation=op)
        for i, q in enumerate(v): g.to(q, x.inputs[i])
        return x.outputs[0]
    def step(g, v, lo, hi, a0=0., a1=1.):
        x = g.n("MapRange"); x.interpolation_type = "SMOOTHSTEP"; g.to(v, x.inputs[0])
        for i, q in enumerate((lo, hi, a0, a1)): x.inputs[i + 1].default_value = q
        return x.outputs[0]
    def mix(g, k, p, q, how="MIX"):
        x = g.n("Mix", data_type="RGBA", blend_type=how); g.to(k, x.inputs[0]); g.to((*p, 1) if isinstance(p, tuple) else p, x.inputs[6]); g.to((*q, 1) if isinstance(q, tuple) else q, x.inputs[7]); return x.outputs[2]
    def noise(g, at, scale, how="BOX"): x = g.n("TexImage"); x.image = CLOUD; x.projection = how; x.projection_blend = .2 if how == "BOX" else 0; g.to(g.scaled(at, scale / 16), x.inputs[0]); return x.outputs[0]
    def attr(g, name): return g.n("Attribute", attribute_name=name)
    def img(g, path, at, data=False, how="BOX"): x = g.n("TexImage"); x.image = bpy.data.images.load(path, check_existing=True); x.projection = how; x.projection_blend = .2 if how == "BOX" else 0; x.image.colorspace_settings.name = "Non-Color" if data else "sRGB"; g.to(at, x.inputs[0]); return x.outputs[0]
    def lamplit(g, col):
        """What the street lamps, shops and headlights throw here, read from one map seen from above. The town has thousands; as real lamps they took half the time."""
        geo = g.n("NewGeometry"); uv = g.n("Mapping"); g.to(geo.outputs["Position"], uv.inputs[0]); uv.inputs["Scale"].default_value = (1 / TILE,) * 3; uv.inputs["Location"].default_value = (.5, .5, 0); x = g.n("TexImage"); x.image = GLOWMAP; g.to(uv.outputs[0], x.inputs[0]); q, up = g.n("SeparateXYZ"), g.n("SeparateXYZ"); g.to(geo.outputs["Position"], q.inputs[0]); g.to(geo.outputs["Normal"], up.inputs[0])
        g.to(g.mix(1, col, x.outputs[0], "MULTIPLY"), g.b.inputs["Emission Color"]); g.to(g.f("MULTIPLY", g.step(q.outputs[2], 3.5, 8.6, 1, 0), g.step(up.outputs[2], -.3, .8, .22, 1)), g.b.inputs["Emission Strength"]); g.m.cycles.emission_sampling = "NONE"
    def scaled(g, at, k): x = g.n("Mapping"); g.to(at, x.inputs[0]); x.inputs["Scale"].default_value = k if isinstance(k, tuple) else (k,) * 3; return x.outputs[0]
MEAN = {}
def mean(path):
    """Average colour of a scan, so a tint comes out as the colour asked for."""
    if path not in MEAN: i = bpy.data.images.load(path, check_existing=True); p = np.empty(len(i.pixels), "f"); i.pixels.foreach_get(p); MEAN[path] = tuple(float(v) for v in lin(p.reshape(-1, 4)[::37, :3]).mean(0))
    return MEAN[path]
PAINTS = [0xe9dfc8, 0xd9b67a, 0xe3c9b4, 0xb9ccd1, 0xc9d2b6, 0xf0ede4, 0xc98d66, 0xbdb9b0, 0xe6d59a, 0xd5a79a, 0xf0ede4, 0xe0d4be]
SHEETS = [0x8b8d8e, 0x7b4a33, 0x9a9c9b, 0x6a3526, 0x8a5a3e, 0x7f8f98, 0x5c6b5a, 0xa3a5a4]
def ramp(g, v, colors):
    x = g.n("ValToRGB"); e = x.color_ramp; e.interpolation = "CONSTANT"
    for i, c in enumerate(colors): q = e.elements[i] if i < 2 else e.elements.new(i / len(colors)); q.position = i / len(colors); q.color = (*hexa(c), 1)
    g.to(v, x.inputs[0]); return x.outputs[0]
def surface(name, id, metres, rough=1., metal=0., paint=None, grime=0., wet=0., own=True, res="1k", bump=.8, tone=1., pools=(.47, .57), grow=0.):
    g = G(name); f = files(id); c = g.n("TexCoord").outputs["Object"]; at = g.scaled(c, 1 / metres); P = lambda k: grab(f[k][res]["jpg"]["url"], f"tex/{id}_{k}_{res}.jpg"); d = P("Diffuse"); m = mean(d)
    col = g.mix(1, g.img(d, at), tuple(tone / max(.02, v) for v in m), "MULTIPLY"); info = g.n("ObjectInfo").outputs["Random"]
    # The mix node may clamp at one, so the scan is evened out first and coloured after.
    if own: col = g.mix(1, col, g.attr("Col").outputs["Color"], "MULTIPLY")
    if paint: col = g.mix(1, col, ramp(g, g.f("FRACT", g.f("MULTIPLY", info, 17.3)), paint), "MULTIPLY")
    xyz = g.n("SeparateXYZ"); geo = g.n("NewGeometry"); g.to(c, xyz.inputs[0]); up = g.n("SeparateXYZ"); g.to(geo.outputs["Normal"], up.inputs[0]); r = g.f("MULTIPLY", g.img(P("Rough"), at, True), rough)
    if grime:
        run = g.step(g.noise(g.scaled(c, (1.3, 1.3, .11)), 1.6), .45, .72); foot = g.step(xyz.outputs[2], 0, 1.3, 1, 0); big = g.step(g.noise(c, .35), .4, .7)
        col = g.mix(g.f("MULTIPLY", run, grime), col, g.mix(1, col, (.34, .30, .25), "MULTIPLY")); col = g.mix(g.f("MULTIPLY", foot, grime * .8), col, g.mix(1, col, (.45, .30, .2), "MULTIPLY")); col = g.mix(g.f("MULTIPLY", big, grime * .5), col, g.mix(1, col, (.6, .57, .5), "MULTIPLY"))
    if grow: col = g.mix(g.f("MULTIPLY", g.step(g.noise(geo.outputs["Position"], .09, "FLAT"), .46, .56), grow), col, g.mix(g.noise(geo.outputs["Position"], 3.1, "FLAT"), (.018, .03, .008), (.07, .085, .022)))
    nm = g.n("NormalMap"); g.to(g.img(P("nor_gl"), at, True), nm.inputs[1]); nm.inputs[0].default_value = bump
    if wet:
        flat = g.step(up.outputs[2], .55, .95); pool = g.f("MULTIPLY", g.step(g.noise(geo.outputs["Position"], .23, "FLAT"), *pools), flat); damp = g.f("MULTIPLY", flat, wet); k = g.f("MULTIPLY", pool, wet)
        col = g.mix(damp, col, g.mix(1, col, (.42, .42, .44), "MULTIPLY")); r = g.f("MULTIPLY", r, g.f("SUBTRACT", 1, g.f("MULTIPLY", damp, .55))); r = g.f("ADD", g.f("MULTIPLY", r, g.f("SUBTRACT", 1, k)), g.f("MULTIPLY", k, .035)); g.to(g.f("MULTIPLY", g.f("SUBTRACT", 1, k), bump), nm.inputs[0])
    g.to(col, g.b.inputs["Base Color"]); g.to(r, g.b.inputs["Roughness"]); g.to(nm.outputs[0], g.b.inputs["Normal"]); g.b.inputs["Metallic"].default_value = metal; g.lamplit(col); return g.m
def plain(name, rough, metal=0., coat=0.): g = G(name); g.to(g.attr("Col").outputs["Color"], g.b.inputs["Base Color"]); g.b.inputs["Roughness"].default_value = rough; g.b.inputs["Metallic"].default_value = metal; g.b.inputs["Coat Weight"].default_value = coat; return g.m
def shine(name, color, k): m = mat(name, (.8, .8, .8), .4); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (*color, 1); b.inputs["Emission Strength"].default_value = k; m.cycles.emission_sampling = "NONE"; return m
def rooms():
    """Windows: a photographed room or a drawn curtain behind the glass, some dark, no two the same brightness. The sky still mirrors in the pane."""
    g = G("window"); v = g.n("SeparateXYZ"); g.to(g.attr("wuv").outputs["Vector"], v.inputs[0]); u, w, own = v.outputs; seed = g.f("FRACT", g.f("ADD", own, g.f("MULTIPLY", g.n("ObjectInfo").outputs["Random"], 91.7)))
    pick = lambda k: g.f("FRACT", g.f("MULTIPLY", seed, k)); shop = g.f("LESS_THAN", g.attr("room").outputs["Fac"], 0); cell = g.f("FLOOR", g.f("MULTIPLY", pick(7.31), 7.999)); cell = g.f("ADD", g.f("MULTIPLY", cell, g.f("SUBTRACT", 1, shop)), g.f("MULTIPLY", shop, 3)); cx, cy = g.f("FLOORED_MODULO", cell, 4), g.f("SUBTRACT", 1, g.f("FLOOR", g.f("DIVIDE", cell, 4)))
    # Looking in from the side shows the side of the room: the picture slides against the way you look.
    inc = g.n("NewGeometry"); vt = g.n("VectorTransform", vector_type="VECTOR", convert_from="WORLD", convert_to="CAMERA"); at = g.n("CombineXYZ"); uu = g.f("ADD", .14, g.f("MULTIPLY", u, .72)); ww = g.f("ADD", .1, g.f("MULTIPLY", w, .76))
    g.to(g.f("DIVIDE", g.f("ADD", cx, uu), 4), at.inputs[0]); g.to(g.f("DIVIDE", g.f("ADD", cy, ww), 2), at.inputs[1]); pic = g.img(str(ROOT / "metro_assets/rooms.png"), at.outputs[0], how="FLAT")
    pleat = g.f("ADD", .72, g.f("MULTIPLY", .28, g.f("SINE", g.f("MULTIPLY", u, 46)))); cloth = g.mix(1, ramp(g, pick(23.1), [0xe8c48a, 0xd9a066, 0xf0dcb0, 0xb9714c, 0xe6cfa8, 0x9fb7c4]), (1, 1, 1), "MULTIPLY"); x = g.n("CombineXYZ")
    for i in range(3): g.to(pleat, x.inputs[i])
    cloth = g.mix(1, cloth, x.outputs[0], "MULTIPLY"); drawn = g.f("MULTIPLY", g.f("LESS_THAN", pick(41.7), .46), g.f("SUBTRACT", 1, shop)); col = g.mix(drawn, pic, cloth)
    lit = g.f("MAXIMUM", g.f("LESS_THAN", pick(13.9), .5), g.f("MULTIPLY", shop, g.f("LESS_THAN", pick(3.3), .8))); k = g.f("MULTIPLY", lit, g.f("ADD", .35, g.f("MULTIPLY", g.f("POWER", pick(67.3), 2), 1.5))); k = g.f("MULTIPLY", k, g.f("ADD", g.f("MULTIPLY", drawn, -1.9), 3.2)); k = g.f("MULTIPLY", k, g.f("ADD", 1, g.f("MULTIPLY", shop, 1.4)))
    g.to(col, g.b.inputs["Emission Color"]); g.to(g.f("ADD", .012, k), g.b.inputs["Emission Strength"]); g.b.inputs["Base Color"].default_value = (.012, .014, .016, 1); g.b.inputs["Roughness"].default_value = .03; g.m.cycles.emission_sampling = "NONE"; return g.m
wall = surface("wall", "painted_plaster_wall", 3, 1, 0, PAINTS, .36); conc = surface("conc", "concrete_wall_006", 3.4, 1, grime=.5, wet=.5); sheet_ = surface("sheet", "corrugated_iron_02", 2.4, .75, .35, wet=.35, grime=.35); roof_ = surface("roof", "concrete_floor_worn_001", 4, 1, grime=.4, wet=.8)
tile_ = surface("tile", "clay_roof_tiles_02", 2.4, .8, wet=.3); metal_ = plain("metal", .38, .8); gloss = plain("gloss", .3, 0, .4); wood_ = plain("wood", .6); window = rooms(); lampw = shine("lampw", (1, .74, .42), 30)
LAYER = {PLA: wall, WOR: wall, CON: conc, PAV: conc, SLA: conc, COR: sheet_, BIT: roof_, TIL: tile_, MET: metal_, GLOSS: gloss, PAINT: gloss, FAN: metal_, WOOD: wood_, LAMP: lampw}; SLOTS = list(dict.fromkeys(LAYER.values())) + [window]
say("surfaces")

# ---------- Meshes from the shape kit.
def solid(name, k):
    own = random.Random(zlib.crc32(name.encode()))
    c = k.done(); n0 = len(c["P"]); wins = k.wins; P = np.concatenate([c["P"], *[w[0] for w in wins]]) if wins else c["P"]; tri = c["I"]; nt, nw = len(tri), len(wins); m = bpy.data.meshes.new(name); m.vertices.add(len(P)); m.vertices.foreach_set("co", np.c_[P[:, 0], -P[:, 2], P[:, 1]].astype("f").ravel())
    quads = np.arange(nw * 4).reshape(-1, 4) + n0; idx = np.r_[tri.ravel(), quads.ravel()].astype("i"); m.loops.add(len(idx)); m.loops.foreach_set("vertex_index", idx); m.polygons.add(nt + nw); m.polygons.foreach_set("loop_start", np.r_[np.arange(nt) * 3, nt * 3 + np.arange(nw) * 4].astype("i"))
    slot = {v: SLOTS.index(LAYER.get(v, conc)) for v in range(17)}; m.polygons.foreach_set("material_index", np.r_[[slot[int(v)] for v in c["A"][tri[:, 0], 3]], np.full(nw, len(SLOTS) - 1)].astype("i")); m.update(calc_edges=True)
    col = np.ones((len(P), 4), "f"); col[:n0, :3] = lin(c["A"][:, :3] / 255); m.color_attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", col.ravel())
    uv = np.zeros((len(P), 3), "f"); uv[n0:] = np.concatenate([[(0, 0, q), (1, 0, q), (1, 1, q), (0, 1, q)] for q in [own.random() for _ in wins]]) if nw else 0; m.attributes.new("wuv", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", uv.ravel())
    room = np.zeros(len(P), "f"); room[n0:] = np.repeat([-1. if w[4] == 3 and w[5] <= .05 else 1. for w in wins], 4) if nw else 0; m.attributes.new("room", "FLOAT", "POINT").data.foreach_set("value", room)
    for q in SLOTS: m.materials.append(q)
    return m
def many(name, items):
    """One collection of linked copies: (mesh, x, y, z, turn, sx, sy, sz)."""
    c = bpy.data.collections.new(name)
    for m, x, y, z, t, sx, sy, sz in items: o = bpy.data.objects.new(m.name, m); o.location = (x, y, z); o.rotation_euler = (0, 0, t); o.scale = (sx, sy, sz); c.objects.link(o)
    return c
WHITE = 0xf4f2ec; LIB = {}
def house(kind, w, d, floors, v):
    key = (kind, w, d, floors, v)
    if key not in LIB:
        k = Kit(zlib.crc32(str(key).encode()) % 9999 + 1); q = random.Random(str(key)); trim = q.choice([0x9b9a96, 0xb5ab9a, 0x8a8781, 0xd3c8b4])
        if kind == "tiled": gc.tiled(k, w, d, floors, wall=WHITE, trim=trim, iron=v != 2, roof=q.choice(SHEETS) if v != 2 else 0x9a5a40, hood=True, ac=.12)
        elif kind == "tower": gc.tower(k, w, d, floors, q.choice([0x8b9094, 0x4a4f55, 0xb3aca0]))
        else: gc.block(k, w, d, floors, wall=WHITE, trim=trim, shop=kind == "shop", bal=[False, True, "all"][v % 3], solid=v % 2 == 0, hood=v % 3 == 0, band=v % 2 == 1, ac=.3, gap=q.choice([2.4, 2.8, 3.2]))
        LIB[key] = (solid(f"{kind}{len(LIB)}", k), [l for l in k.lights[:3]])
    return LIB[key]

# ---------- The streets.
ROADS = [(h, w, np.array(P), n) for h, w, P, n in D["r"] if h not in ("footway", "path")]; MAIN = ("primary", "secondary", "tertiary")
def walk(P, gap, start=0.):
    """Points along a line with the direction there."""
    seg = np.hypot(*np.diff(P, axis=0).T); run = np.r_[0, np.cumsum(seg)]; out = []
    for t in np.arange(start, run[-1], gap): j = min(len(seg) - 1, int(np.searchsorted(run, t, "right")) - 1); d_ = (P[j + 1] - P[j]) / max(seg[j], 1e-6); out.append((*(P[j] + d_ * (t - run[j])), *d_))
    return out
PTS = np.array([(x, y, dx, dy, w / 2, h in MAIN) for h, w, P, _ in ROADS for x, y, dx, dy in walk(P, 3)]); PID = np.array([i for i, (h, w, P, _) in enumerate(ROADS) for _ in walk(P, 3)])
def crossing(x, y, i): q = np.hypot(PTS[:, 0] - x, PTS[:, 1] - y) < PTS[:, 4] + 2.4; return bool((q & (PID != i)).any())
say("road points", len(PTS))
def near(x, y): q = (PTS[:, 0] - x) ** 2 + (PTS[:, 1] - y) ** 2; i = int(q.argmin()); return math.sqrt(q[i]), PTS[i]
CLEAR, LOW, PATH = [], [], []  # (x, y, radius) kept free: the seven businesses, the view into them, the way of the camera
# ---------- Where the seven stand, down Oxford Street from north to south, and the flight that joins them.
LOOP, MOVE, N = 60, 48, 9; TOTAL = N * LOOP + (N - 1) * MOVE
def front(x, y, back):
    """A plot whose front looks at the main street, set back from its kerb."""
    M_ = PTS[PTS[:, 5] > 0]; q = M_[((M_[:, 0] - x) ** 2 + (M_[:, 1] - y) ** 2).argmin()]; d_ = np.array([x, y]) - q[:2]; side = np.array([-q[3], q[2]]); side *= np.sign(side @ d_); p_ = q[:2] + side * (q[4] + back); return Vector((*p_, .02)), math.atan2(side[1], side[0]) - math.pi / 2
PLACE = dict(shop=front(-200, 330, 8.6), estate=(Vector((-108, 165, 0)), 0), gate=front(-230, 108, 7.6), fuel=front(-240, -8, 7), farm=(Vector((-332, -112, 0)), R(-22)), care=front(-262, -190, 11.4), fleet=front(-349, -314, 3.4))
def at_(name, x, y, z): p_, t_ = PLACE[name]; return Vector((p_.x + x * math.cos(t_) - y * math.sin(t_), p_.y + x * math.sin(t_) + y * math.cos(t_), p_.z + z))
S_ = lambda name, at, aim, lens, stop, ev, hour, tall: dict(at=at_(name, *at), aim=at_(name, *aim), lens=lens, stop=stop, ev=ev, hour=hour, tall=(at_(name, *tall[0]), at_(name, *tall[1]), tall[2]))
STOPS = [
    dict(at=Vector((-74, 740, 78)), aim=Vector((-176, 330, 4)), lens=32, stop=16, ev=1.75, hour=0., tall=(Vector((-84, 720, 86)), Vector((-172, 380, 4)), 26)),
    S_("shop", (-6.6, -12.2, 2.3), (.6, 2, 2.5), 28, 4, 1.15, .12, ((-4, -13.5, 2.2), (.6, 2, 3.4), 23)),
    S_("estate", (-56, -60, 21), (6, 0, 1), 30, 11, 1.65, .24, ((-36, -46, 23), (6, 4, 2), 25)),
    S_("gate", (-6.4, -12.5, 2.5), (2.6, 0, 2.1), 28, 4, 1.3, .36, ((-3, -13, 2.3), (2.2, 0, 2.9), 24)),
    S_("fuel", (-17.5, -11, 3.1), (1, 6, 2.7), 27, 5.6, 1.1, .48, ((-13, -14, 3), (-.5, 5, 3.6), 23)),
    S_("farm", (-27, -18.5, 5.2), (0, -1, 1.7), 28, 5.6, 1.9, .6, ((-20, -14.5, 4), (-2, -1, 2.6), 24)),
    S_("care", (-5.4, -9.8, 2.2), (.6, 3.4, 2.2), 28, 4, 1.3, .72, ((-3, -11, 2.1), (.2, 3, 3), 23)),
    S_("fleet", (9.6, -9.4, 2.2), (.4, .6, 1.8), 28, 4, 1.4, .84, ((5.4, -7.8, 1.9), (.4, .6, 2.2), 23)),
    dict(at=Vector((-440, -560, 104)), aim=Vector((-246, -60, 0)), lens=30, stop=16, ev=1.95, hour=1., tall=(Vector((-432, -545, 112)), Vector((-262, -110, 0)), 25))]
if TALL:
    for q in STOPS: q["at"], q["aim"], q["lens"] = q["tall"]
def ease(x): x = max(0., min(1., x)); return x * x * (3 - 2 * x)
def where(f): i, r_ = divmod(f, LOOP + MOVE); return (i, 0., r_) if r_ < LOOP else (i, ease((r_ - LOOP + 1) / (MOVE + 1)), r_ - LOOP)
def shot(f):
    """Camera at a frame. At rest it drifts out and back the same way, so the second half of a rest is the first half played backwards and need not be rendered."""
    i, u, r_ = where(f); A = STOPS[i]
    if not u: at, aim = A["at"], A["aim"]; far = (aim - at).length; right = (aim - at).cross(Vector((0, 0, 1))).normalized(); k = (1 - math.cos(2 * math.pi * r_ / LOOP)) / 2 * min(far, 90) * .03; return at + right * k + Vector((0, 0, k * .25)), aim, A["lens"], A["stop"], A["ev"], A["hour"], far
    B_ = STOPS[i + 1]; a_, b_ = A["at"], B_["at"]; gap = (b_ - a_).length; rise = min(34, gap * .24) if 0 < i < N - 2 else 0; at = a_.lerp(b_, u); at.z += rise * math.sin(math.pi * u); flat = lambda v: Vector((v.x, v.y, 0)).normalized(); at -= flat(A["aim"] - a_).lerp(flat(B_["aim"] - b_), u) * (11 * math.sin(math.pi * u) if 0 < i < N - 2 else 0)  # up at once and out over the street, clear of the fronts
    va, vb = A["aim"] - a_, B_["aim"] - b_; go = (b_ - a_).normalized(); go = (go + Vector((0, 0, -.32))).normalized(); w_ = math.sin(math.pi * u) ** 2 * .3; d_ = va.normalized().slerp(vb.normalized(), ease(u), vb.normalized()); d_ = d_.lerp(go, w_).normalized(); far = mix(va.length, vb.length, u) + rise * 3 * math.sin(math.pi * u)
    q = lambda n_: mix(A[n_], B_[n_], u); return at, at + d_ * far, q("lens"), mix(A["stop"], B_["stop"], u) + 14 * math.sin(math.pi * u), q("ev"), q("hour"), far
PATH = [shot(f)[0] for i in range(N - 1) for f in range(i * (LOOP + MOVE) + LOOP, (i + 1) * (LOOP + MOVE) + 1, 2)]
for n_, x, y, rad in (("shop", 0, 3, 12), ("shop", -14, 4, 11), ("shop", -30, 5, 10), ("shop", 13, 4, 8), ("gate", 0, 9, 19), ("gate", -5, 25, 15), ("gate", 13, 13, 9), ("fuel", 0, 6, 21), ("fuel", -1, 19, 12), ("fuel", 20, 24, 10), ("care", 0, 1, 12), ("care", -12.6, 3.8, 9), ("care", 14.4, 4.8, 10), ("fleet", 0, 3, 17), ("farm", 0, 0, 44)): q = at_(n_, x, y, 0); CLEAR.append((q.x, q.y, rad))
CLEAR += [(PLACE["estate"][0].x + x, PLACE["estate"][0].y + y, 34) for x in (-42, 0, 42) for y in (-32, 32)]; PLOTS_ = len(CLEAR)
for q in STOPS[1:-1]:
    if q["at"].z < 10: CLEAR += [(*q["at"].lerp(q["aim"], k)[:2], 3 + 2.5 * k) for k in (0, .25, .5, .75)]; CLEAR.append((*q["at"][:2], 5))
CLEAR += [(p.x, p.y, 5) for p in PATH if p.z < 15]
def inway(x, y, rad, top): return any((p.x - x) ** 2 + (p.y - y) ** 2 < (rad + 5) ** 2 and p.z < top + 4 for p in PATH)
# Roads stop where a business stands.
def outside(P): return [bool(all((p[0] - x) ** 2 + (p[1] - y) ** 2 > (r_ - 3) ** 2 for x, y, r_ in CLEAR[:PLOTS_])) for p in P]
cut = []
for h, w, P, n in ROADS:
    if h in MAIN: cut.append((h, w, P, n)); continue
    P = np.array([p[:2] for p in walk(P, 4)] + [P[-1]]); run = []
    for p, ok in zip(P, outside(P)):
        if ok: run.append(p)
        if (not ok or p is P[-1]) and len(run) > 2: cut.append((h, w, np.array(run), n))
        if not ok: run = []
    if len(run) > 2 and not (cut and cut[-1][2][-1] is run[-1]): cut.append((h, w, np.array(run), n))
ROADS = cut; PTS = np.array([(x, y, dx, dy, w / 2, h in MAIN) for h, w, P, _ in ROADS for x, y, dx, dy in walk(P, 3)]); PID = np.array([i for i, (h, w, P, _) in enumerate(ROADS) for _ in walk(P, 3)])
free = lambda x, y, r=0: all((x - p) ** 2 + (y - q) ** 2 > (c + r) ** 2 for p, q, c in CLEAR)
asph = surface("asphalt", "clean_asphalt", 4.2, .9, wet=1., own=False, res="2k", tone=.075); pave = surface("pave", "concrete_pavers_02", 2.6, 1, wet=.7, own=False, res="2k", tone=.22); soil = surface("soil", "red_laterite_soil_stones", 5, 1, wet=.5, own=False, res="2k", tone=.12, pools=(.6, .67), grow=.85); paint = mat("paint", (.62, .61, .56), .45); kerb = mat("kerb", (.36, .35, .33), .7)
TREES = [asset("island_tree_02"), asset("jacaranda_tree"), asset("island_tree_01")]; BUSH = [asset("shrub_01"), asset("shrub_04")]
i0 = (ROOT / "town.py").read_text(encoding="utf8"); i0 = i0[i0.index("def model("):]; exec(i0[:i0.index("\nCARS = ")])
CARPAINT = [0xd8dadc, 0xb9bcc0, 0x26282b, 0x14161a, 0x7b8086, 0x5c1518, 0x1c2f4d, 0x3f4a42, 0xc9c3b4, 0xe4e6e8]
white_, red_ = shine("headlight", (1, .9, .74), 90), shine("taillight", (1, .03, .015), 22)
def car(path, length, beams):
    e = model(path, (0, 0, 0), 0, length); c = bpy.data.collections.new("car"); bpy.context.view_layer.update(); half = max((o.matrix_world @ Vector(q)).y for o in e.children_recursive if o.type == "MESH" for q in o.bound_box)
    for o in [e, *e.children_recursive]:
        for q in list(o.users_collection): q.objects.unlink(o)
        c.objects.link(o)
    for m in {q.material for o in e.children_recursive for q in o.material_slots if q.material and q.material.name.split(".")[0] == "paint"}:
        b = m.node_tree.nodes["Principled BSDF"]; g = G.__new__(G); g.t = m.node_tree; g.to(ramp(g, g.n("ObjectInfo").outputs["Random"], CARPAINT), b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .28; b.inputs["Coat Weight"].default_value = 1; b.inputs["Coat Roughness"].default_value = .04
    for sx, m, z in ((1, white_, .68), (-1, red_, .86)):
        for sy in (-1, 1):
            o = box(-.03, -.13, -.05, .03, .13, .05, m); [q.objects.unlink(o) for q in list(o.users_collection)]; c.objects.link(o); o.location = (sx * (length / 2 - .1), sy * half * .72, z)
    if False: l = bpy.data.lights.new("beam", "SPOT"); l.energy = 260; l.spot_size = R(58); l.spot_blend = .8; l.shadow_soft_size = .1; l.color = (1, .9, .74); o = bpy.data.objects.new("beam", l); c.objects.link(o); o.location = (length / 2 + .05, 0, .7); o.rotation_euler = (R(84), 0, R(-90))
    return c
CAR = [car("estate_assets/sedan/sedan.glb", 4.6, True), car("estate_assets/taxi/taxi.glb", 4.4, True)]
# ---------- The seven businesses.
import metro_sites
if a.shot != "look": LIVE = metro_sites.build(globals(), PLACE)
SIZES = [5, 6.5, 8.5, 11, 14, 18, 24, 32, 44]; built, RECT = [], []; LIGHTS = []
for x, y, w, d, t in D["b"]:
    if not free(x, y, max(w, d) / 2): continue
    dist, q = near(x, y); half = q[4]
    if dist < half + 1.2: continue
    if d > w: w, d, t = d, w, t + math.pi / 2
    main = q[5] and dist < half + d / 2 + 14; area = w * d; p = rnd.random(); toward = math.atan2(q[1] - y, q[0] - x)
    if main and area > 45: kind, fl = "shop", rnd.choice([2, 3, 3, 4, 4, 5, 6])
    elif area < 55: kind, fl = ("tiled", 1) if p < .78 else ("block", 1 + (p > .9))
    elif area < 170: kind, fl = ("tiled", 1 + (p > .3)) if p < .52 else ("block", rnd.choice([1, 2, 2, 3]))
    else: kind, fl = ("tiled", 2) if p < .22 else ("block", rnd.choice([2, 2, 3, 3, 4]))
    if area > 330 and (main or p > .93) and rnd.random() < .33: kind, fl = "tower", rnd.randint(7, 13)
    if inway(x, y, max(w, d) / 2, fl * 3.3 + 3):
        if inway(x, y, max(w, d) / 2, 6): continue
        kind, fl = "tiled", 1
    W_ = min(SIZES, key=lambda v: abs(math.log(v / w))); R_ = min((.5, .68, .9), key=lambda v: abs(math.log(v * W_ / d))); D_ = max(3.6, round(W_ * R_, 1)); v = rnd.randrange(3)
    m, li = house(kind, W_, D_, fl, v); turns = [t, t + math.pi]; face = min(turns, key=lambda u: math.cos(u - math.pi / 2 - toward) * -1)  # its front looks at the street
    over = half + 1.6 + d / 2 - dist
    if over > 0 and abs(math.sin(t - math.atan2(q[3], q[2]))) < .5: x -= math.cos(toward) * min(over, 3); y -= math.sin(toward) * min(over, 3)
    built.append((m, x, y, .12, face, w / W_, d / D_, rnd.uniform(.94, 1.06))); RECT.append((x, y, w, d, t))
    if kind == "shop":
        c_, s_ = math.cos(face), math.sin(face)
        for l in li: px, py = l[0] * w / W_, -l[2] * d / D_; LIGHTS.append((x + px * c_ - py * s_, y + px * s_ + py * c_, l[1], 170, rnd.choice([(1, .72, .42), (1, .86, .66), (.82, .9, 1)]), 150, .35))
say("houses", len(built), "of", len(LIB), "kinds,", sum(len(m.polygons) for m, _ in LIB.values()) // 1000, "k faces")
RA = np.array(RECT)
def inside(x, y, pad=.6):
    dx, dy = x - RA[:, 0], y - RA[:, 1]; c_, s_ = np.cos(RA[:, 4]), np.sin(RA[:, 4]); return bool(((np.abs(dx * c_ + dy * s_) < RA[:, 2] / 2 + pad) & (np.abs(-dx * s_ + dy * c_) < RA[:, 3] / 2 + pad)).any())
def ribbon(lines, z):
    """Flat strips: (points, left edge, right edge)."""
    V, F = [], []
    for P, l, r in lines:
        d_ = np.gradient(P, axis=0) if len(P) > 1 else None; d_ = d_ / np.maximum(1e-6, np.hypot(*d_.T))[:, None]; nrm = np.c_[-d_[:, 1], d_[:, 0]]; b = len(V)
        for p, n_ in zip(P, nrm): V += [(*(p + n_ * l), z), (*(p + n_ * r), z)]
        F += [(b + 2 * i, b + 2 * i + 1, b + 2 * i + 3, b + 2 * i + 2) for i in range(len(P) - 1)]
    return V, F
GROUND = bpy.data.collections.new("ground")
def lay(name, V, F, m): o = mesh(name, V, F, m, 0); [c.objects.unlink(o) for c in list(o.users_collection)]; GROUND.objects.link(o); return o
smooth_ = lambda P: np.array([p[:2] for p in walk(P, 5)] + [P[-1]]) if len(P) > 1 else P
L_ = [(smooth_(P), w, h) for h, w, P, _ in ROADS]; lay("roads", *ribbon([(P, w / 2, -w / 2) for P, w, h in L_ if h not in MAIN], .05), asph); lay("main", *ribbon([(P, w / 2, -w / 2) for P, w, h in L_ if h in MAIN], .07), asph)
lay("walks", *ribbon([(P, sg * (w / 2 + 2.8), sg * w / 2) if sg > 0 else (P, -w / 2, -w / 2 - 2.8) for P, w, h in L_ if h in MAIN for sg in (1, -1)], .045), pave)
dash = []
for h, w, P, _ in ROADS:
    if h in MAIN: dash += [(np.array([(x, y), (x + dx * 3, y + dy * 3)]), .07, -.07) for x, y, dx, dy in walk(P, 8, 2)]; Q = smooth_(P); dash += [(Q, w / 2 - .3, w / 2 - .42), (Q, -w / 2 + .42, -w / 2 + .3)]
lay("dashes", *ribbon(dash, .078), paint); lay("soil", [(-830, -830, 0), (830, -830, 0), (830, 830, 0), (-830, 830, 0)], [(0, 1, 2, 3)], soil)

# ---------- What fills a street: walls round the yards, poles and wires, lamps, trees, cars.
kw = Kit(9); poles, lamps = [], []; kp = Kit(4); kp.tube(CON, 0x8a8781, .15, .1, 9, seg=10); kp.box(WOOD, 0x4a3828, 1.9, .12, .12, 0, 8.3, 0).box(WOOD, 0x4a3828, 1.5, .12, .12, 0, 7.7, 0); pole = solid("pole", kp)
kl = Kit(4); kl.tube(MET, 0x6d7074, .1, .06, 8.2, seg=12).box(MET, 0x6d7074, .07, .07, 1.7, 0, 8.1, .8).box(MET, 0x54575a, .26, .1, .62, 0, 8.05, 1.75).box(LAMP, 0xffffff, .2, .03, .5, 0, 8.02, 1.75, floor=True); post = solid("post", kl); WIRE = []
for h, w, P, _ in ROADS:
    off = w / 2 + (2.3 if h in MAIN else .9); led = h in MAIN
    for i, (x, y, dx, dy) in enumerate(walk(P, 27 if led else 34, 9)):
        sg = 1 if i % 2 or not led else -1; px, py = x - dy * off * sg, y + dx * off * sg
        if inside(px, py, .1) or not free(px, py): continue
        lamps.append((post, px, py, .03, math.atan2(dx * -sg, dy * sg) if True else 0, 1, 1, 1)); LIGHTS.append((px + dy * 1.75 * sg, py - dx * 1.75 * sg, 7.95, 950 if led else 520, (1, .8, .56) if led else (1, .56, .24), 150, .16))
    if h in ("residential", "unclassified"):
        last = None
        for x, y, dx, dy in walk(P, 36, 3):
            px, py = x + dy * (w / 2 + .7), y - dx * (w / 2 + .7)
            if inside(px, py, .1) or not free(px, py): last = None; continue
            poles.append((pole, px, py, 0, math.atan2(dy, dx) + math.pi / 2, 1, 1, 1)); here = [(px - dy * u, py + dx * u, z) for u, z in ((-.85, 8.5), (0, 8.5), (.85, 8.5), (-.6, 7.9), (.6, 7.9))]
            if last: WIRE += [[Vector(p).lerp(Vector(q), t) - Vector((0, 0, 3.0 * t * (1 - t))) for t in (0, .17, .33, .5, .67, .83, 1)] for p, q in zip(last, here)]
            last = here
        for sg in (1, -1):
            skip = 0
            for x, y, dx, dy in walk(P, 6, 4):
                skip -= 1; px, py = x - dy * (w / 2 + 1.7) * sg, y + dx * (w / 2 + 1.7) * sg
                if skip > 0 or inside(px, py, .5) or near(px, py)[0] < w / 2 + 1 or not free(px, py, 4): continue
                if rnd.random() < .16: skip = 2; continue
                kw.M = np.eye(4); q = rnd.choice([0xd9cfbb, 0xb7ada0, 0xe6e4de, 0xc9b08a, 0x9b9a96])
                with kw.at(px, 0, -py, math.atan2(dy, dx)): kw.box(PLA if rnd.random() < .7 else CON, q, 6.02, 2.1, .16, 0, 0, 0, b=.02).box(CON, 0x9b9a96, 6.02, .07, .26, 0, 2.1, 0, b=.015)
walls = solid("walls", kw); say("walls", len(walls.polygons), "lamps", len(lamps), "poles", len(poles), "wires", len(WIRE))
cu = bpy.data.curves.new("wires", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .013; cu.bevel_resolution = 0; cu.materials.append(mat("wire", (.012, .012, .013), .5))
for q in WIRE:
    sp = cu.splines.new("POLY"); sp.points.add(len(q) - 1)
    for i, p in enumerate(q): sp.points[i].co = (*p, 1)
greens = bpy.data.collections.new("greens")
for m in {q.material for c in TREES + BUSH for o in c.all_objects for q in o.material_slots if q.material}:
    g = G.__new__(G); g.m = m; g.t = m.node_tree; g.b = next((n for n in g.t.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if g.b and g.b.inputs["Base Color"].links: g.lamplit(g.b.inputs["Base Color"].links[0].from_socket)
def plant(col, x, y, z, k, into):
    o = bpy.data.objects.new(col.name, None); o.instance_type = "COLLECTION"; o.instance_collection = col; o.location = (x, y, z); o.rotation_euler = (0, 0, rnd.uniform(0, 6.3)); o.scale = (k, k, k * rnd.uniform(.9, 1.15)); into.objects.link(o)
def tall_of(col): return max((o.matrix_world @ Vector(c)).z for o in col.all_objects if o.type == "MESH" for c in o.bound_box)
bpy.context.view_layer.update(); HT = [max(1, tall_of(c)) for c in TREES]; say("tree heights", [round(v, 1) for v in HT]); count = 0
for _ in range(11000):
    x, y = rnd.uniform(-825, 825), rnd.uniform(-825, 825)
    if inside(x, y, 1.6) or near(x, y)[0] < near(x, y)[1][4] + 1.5 or not free(x, y, 3): continue
    i = rnd.choices((0, 1, 2), (5, 3, 3))[0]; plant(TREES[i], x, y, 0, rnd.uniform(6, 13) / HT[i], greens); count += 1
    if rnd.random() < .5: plant(rnd.choice(BUSH), x + rnd.uniform(-3, 3), y + rnd.uniform(-3, 3), 0, rnd.uniform(1, 2.2), greens)
say("trees", count)
bpy.context.view_layer.update(); near_way = lambda o, r_: any((q.x - o.matrix_world.translation.x) ** 2 + (q.y - o.matrix_world.translation.y) ** 2 < r_ * r_ and q.z < 16 for q in PATH if all((q - S_["at"]).length > 6 for S_ in STOPS))
brush = [o for o in greens.objects if near_way(o, 8)] + [o for o in bpy.data.objects if o.name.startswith("plant") and max(o.dimensions) < 16 and near_way(o, 5)]  # taken out after planting, so every other tree stays where the tests showed it
for o in brush: bpy.data.objects.remove(o)
say("trees off the camera's way", len(brush))
traffic = bpy.data.collections.new("traffic"); count = 0
BEAMS = []
def drive(x, y, t, which=None): o = bpy.data.objects.new("car", None); o.instance_type = "COLLECTION"; o.instance_collection = which or rnd.choice(CAR); o.location = (x, y, .08); o.rotation_euler = (0, 0, t); traffic.objects.link(o); BEAMS.append((x, y, t))
for i_, (h, w, P, n_) in enumerate(ROADS):
    for sg in (1, -1):
        Q = P if sg > 0 else P[::-1]; t = rnd.uniform(2, 9); lane = min(w / 4, 2.9)
        for x, y, dx, dy in walk(Q, 1.):
            t -= 1
            if t > 0: continue
            t = rnd.choice([6.2, 6.8, 7.5, 9, 14, 26]) if h in MAIN else rnd.uniform(35, 160)
            if free(x, y, 2) and not crossing(x, y, i_): drive(x + dy * lane, y - dx * lane, math.atan2(dy, dx) + rnd.uniform(-.02, .02)); count += 1
say("cars", count)

# ---------- One town, then the same town again to the horizon.
HOUSES, LAMPS = many("houses", built), many("lamps", lamps + poles); WALLS = bpy.data.collections.new("walls"); WALLS.objects.link(bpy.data.objects.new("walls", walls)); WALLS.objects.link(bpy.data.objects.new("wires", cu))
for c in (HOUSES, LAMPS, WALLS, GROUND, greens, traffic): C0.children.link(c)
for i in range(-2, 3):
    for j in range(-2, 3):
        if i or j:
            for c in (HOUSES, LAMPS, GROUND, greens) if max(abs(i), abs(j)) < 2 else (HOUSES, GROUND): o = bpy.data.objects.new("again", None); o.instance_type = "COLLECTION"; o.instance_collection = c; o.location = (i * 1655, j * 1655, 0); C0.objects.link(o)
def lampmap():
    M = np.zeros((GLOWN, GLOWN, 3), "f"); k = TILE / GLOWN
    def splat(x, y, rad, fn, color):
        n = int(rad / k) + 1; i, j = int((x / TILE + .5) * GLOWN), int((y / TILE + .5) * GLOWN); I, J = np.arange(i - n, i + n + 1), np.arange(j - n, j + n + 1); X, Y = np.meshgrid((I + .5) * k - TILE / 2 - x, (J + .5) * k - TILE / 2 - y); M[np.ix_(J % GLOWN, I % GLOWN)] += fn(X, Y)[..., None] * np.array(color, "f")
    for x, y, z, p, c, spread, size in LIGHTS:
        shop = z < 5; h = 2.4 if shop else 7.9; rad = 9 if shop else 27; peak = .8 if shop else (1.7 if p > 600 else 1.3); splat(x, y, rad, lambda X, Y: peak * (h * h / (X * X + Y * Y + h * h)) ** 1.9 * np.clip(1 - np.hypot(X, Y) / rad, 0, 1), c)
    for x, y, t in BEAMS:
        c_, s_ = math.cos(t), math.sin(t)
        def beam(X, Y): u, v = X * c_ + Y * s_, -X * s_ + Y * c_; d = np.maximum(u - 2.3, .01); return np.where(u > 2.3, .7 * np.exp(-(v / (.9 + d * .2)) ** 2) * np.minimum(1, d / 1.5) * np.exp(-d / 6.5), 0)
        def tail(X, Y): u, v = -(X * c_ + Y * s_) - 2.3, -X * s_ + Y * c_; return np.where(u > 0, .16 * np.exp(-(v / 1.3) ** 2 - u / 1.6), 0)
        splat(x, y, 22, beam, (1, .88, .68)); splat(x, y, 9, tail, (1, .05, .03))
    GLOWMAP.pixels.foreach_set(np.dstack([M, np.ones((GLOWN, GLOWN), "f")]).ravel()); GLOWMAP.update(); GLOWMAP.pack()
lampmap()
far = mesh("far", [(-15000, -15000, -.4), (15000, -15000, -.4), (15000, 15000, -.4), (-15000, 15000, -.4)], [(0, 1, 2, 3)], mat("far", (.03, .035, .03), .9), 0); say("lights", len(LIGHTS))

# ---------- Sky and air.
SKY = os.environ.get("SKYNAME", "qwantani_dusk_2_puresky"); bg = sky(SKY, "4k", .27, 200, (.74, .9, 1.22))
HAZE, THICK = (.062, .06, .092), .0003
AIR = bpy.data.node_groups.new("air", "ShaderNodeTree"); AIR.interface.new_socket("Through", in_out="INPUT", socket_type="NodeSocketFloat"); AIR.interface.new_socket("Amount", in_out="OUTPUT", socket_type="NodeSocketFloat"); AIR.interface.new_socket("Glow", in_out="OUTPUT", socket_type="NodeSocketShader")
def air():
    """Haze by distance, part of every surface as the camera sees it, so edges against the sky stay clean and it costs next to nothing."""
    g = G.__new__(G); g.t = AIR; i_, o_ = AIR.nodes.new("NodeGroupInput"), AIR.nodes.new("NodeGroupOutput"); far_ = g.n("CameraData").outputs["View Distance"]; k = g.f("SUBTRACT", 1, g.f("EXPONENT", g.f("MULTIPLY", far_, -THICK))); k = g.f("MULTIPLY", g.f("MULTIPLY", k, g.n("LightPath").outputs["Is Camera Ray"]), i_.outputs[0]); e = g.n("Emission"); e.name = "glow"; e.inputs[0].default_value = (*HAZE, 1); AIR.links.new(k, o_.inputs[0]); AIR.links.new(e.outputs[0], o_.inputs[1])
    for m in bpy.data.materials:
        if not m.node_tree: continue
        nt_ = m.node_tree; out = next((n for n in nt_.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None)
        if not out or not out.inputs["Surface"].links: continue
        b = next((n for n in nt_.nodes if n.type == "BSDF_PRINCIPLED"), None); lamp_ = b and not b.inputs["Emission Strength"].links and b.inputs["Emission Strength"].default_value > .5 and max(b.inputs["Emission Color"].default_value[:3]) > 0
        if not lamp_: m.cycles.emission_sampling = "NONE"
        q = nt_.nodes.new("ShaderNodeGroup"); q.node_tree = AIR; q.inputs[0].default_value = 1; x = nt_.nodes.new("ShaderNodeMixShader")
        if b:
            al = b.inputs["Alpha"]
            if al.links: nt_.links.new(al.links[0].from_socket, q.inputs[0])
            else: q.inputs[0].default_value = al.default_value
        nt_.links.new(q.outputs[0], x.inputs[0]); nt_.links.new(out.inputs["Surface"].links[0].from_socket, x.inputs[1]); nt_.links.new(q.outputs[1], x.inputs[2]); nt_.links.new(x.outputs[0], out.inputs["Surface"])
air()
c = s.cycles; c.max_bounces = 4; c.diffuse_bounces = 1; c.glossy_bounces = 2; c.transmission_bounces = 3; c.transparent_max_bounces = 16; c.use_light_tree = True; c.adaptive_threshold = .03; c.sample_clamp_indirect = 3; c.sample_clamp_direct = 30; c.caustics_reflective = c.caustics_refractive = False; s.render.use_persistent_data = True; s.view_settings.look = "AgX - Medium High Contrast"
cam = camera(35, 5.6); cam.data.dof.use_dof = False; cam.data.clip_end = 20000; cam.data.sensor_fit = "HORIZONTAL"
# at, aim, lens, exposure
LOOKS = [((-60, 560, 62), (-190, 60, 0), 35, 1.2), ((-172, 330, 7), (-196, 60, 6), 32, 1.2), ((250, -120, 34), (420, 260, 4), 40, 1.2), ((-700, -300, 160), (-150, 150, 0), 45, 1.2)]
def bloom(path):
    """Bright lamps spill a little, as they do in a real lens."""
    from PIL import Image, ImageFilter
    im = Image.open(path).convert("RGB"); p = np.asarray(im, "f") / 255; hot = np.clip(p - .78, 0, 1) * 2.2; q = Image.fromarray((np.clip(hot, 0, 1) * 255).astype("uint8")); out = p.copy(); k = im.width / 1920
    for r_, g_ in ((5, .30), (18, .22), (60, .20)): out = 1 - (1 - out) * (1 - np.asarray(q.filter(ImageFilter.GaussianBlur(r_ * k)), "f") / 255 * g_ * 1.6)
    Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype("uint8")).save(path)
s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = W, H, 100; s.cycles.samples = a.spp; s.render.image_settings.file_format = "PNG"; s.render.fps = 24; s.render.film_transparent = False; Path(a.out).mkdir(parents=True, exist_ok=True)
SKYNODE = next(n for n in s.world.node_tree.nodes if n.type == "BACKGROUND"); s.render.motion_blur_shutter = .2; bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
def set_frame(f):
    i, u, r_ = where(f); at, aim, lens, stop, ev, hour, far = shot(f); cam.animation_data_clear(); look(cam, at, aim); cam.data.lens = lens; cam.data.shift_x = 0 if TALL else -.13; cam.data.shift_y = -.07 if TALL else 0; cam.data.dof.use_dof = stop < 12; cam.data.dof.aperture_fstop = stop; cam.data.dof.focus_distance = far; s.view_settings.exposure = ev; s.render.use_motion_blur = u > 0
    if u:
        last = None
        for k, g in ((0, f - 1), (1, f), (2, f + 1)):
            p = shot(max(0, min(TOTAL - 1, g))); look(cam, p[0], p[1]); e = cam.rotation_euler.copy()
            if last: e.make_compatible(last); cam.rotation_euler = e
            last = e; cam.keyframe_insert("location", frame=k); cam.keyframe_insert("rotation_euler", frame=k)
    s.frame_set(1); SKYNODE.inputs["Strength"].default_value = mix(.2, .075, ease(hour)); AIR.nodes["glow"].inputs[0].default_value = (*(v * mix(1.1, .75, ease(hour)) for v in HAZE), 1)
    if a.shot != "look":
        sway = (1 - math.cos(2 * math.pi * r_ / LOOP)) / 2 * 22 if not u else 0
        for x, start, speed in LIVE["people"]: x.strip_time = x.action_frame_start + min(x.action_frame_end - x.action_frame_start, start + sway)
def clear_way():
    """Anything within three metres of the camera on its way is reported, so no move goes through a wall."""
    dg = bpy.context.evaluated_depsgraph_get(); n_ = 0
    for f in range(LOOP, TOTAL - 1):
        if not where(f)[1]: continue
        p_ = shot(f)[0]
        for d_ in (shot(f + 1)[0] - p_, *(Vector(v) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, -1), (.7, .7, 0), (-.7, .7, 0), (.7, -.7, 0), (-.7, -.7, 0)))):
            if d_.length < 1e-4: continue
            hit, w_, _, _, o_, _ = s.ray_cast(dg, p_, d_.normalized(), distance=max(3., d_.length) if abs(d_.z) < .9 else 1.2)
            if hit: n_ += 1; say("CLOSE", f, o_.name if o_ else "", round((w_ - p_).length, 1), [round(v, 1) for v in p_]); break
    say("way checked,", n_, "close")
if a.shot == "check": a.shot = "film"; clear_way()
frames = [int(v) for v in a.frames.split(",")]; frames = [v * (LOOP + MOVE) for v in frames] if a.shot == "stops" else frames
for f in frames:
    p = str(Path(a.out).resolve() / f"{'look' if a.shot == 'look' else 't' if TALL else 'w'}-{f:03d}.png")
    if a.shot == "look": at, aim, lens, ev = LOOKS[f]; look(cam, Vector(at), Vector(aim)); cam.data.lens = lens; s.view_settings.exposure = ev + .35
    else: set_frame(f)
    s.render.filepath = p; bpy.ops.render.render(write_still=True); bloom(p); say("done", f)

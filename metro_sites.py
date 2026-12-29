"""The seven businesses standing in the town of metro.py, each on its own plot. The farm, the pharmacy, the estate and the trotro are the very sets of their own films.
Every place is built round its own middle with its front towards -Y, then hung on one empty and moved to its plot."""
import random
from kit import *
from trotro_van import van, glow
TOWN = (ROOT / "town.py").read_text(encoding="utf8")
def part(start, end): i = TOWN.index("# ---------- " + start); return TOWN[i:TOWN.index("# ---------- " + end, i)]
def quiet(src): return src.replace("s = reset()", "s = bpy.context.scene").replace("sc = reset()", "sc = bpy.context.scene")
def build(M, PLACE):
    """M: the town's own names (surfaces, helpers). PLACE: name -> (Vector, turn in radians). Returns what moves."""
    s = bpy.context.scene; say = M["say"]; world0 = s.world; out = {}
    def hang(name, before, at=None, turn=None, off=(0, 0, 0)):
        hold = bpy.data.objects.new("place-" + name, None); s.collection.objects.link(hold); mid = bpy.data.objects.new("mid-" + name, None); s.collection.objects.link(mid); mid.parent = hold; mid.location = off
        for o in list(s.objects):
            if o not in before and o.parent is None and o not in (hold, mid): o.parent = mid
        p, t = PLACE[name]; hold.location = at or p; hold.rotation_euler = (0, 0, t if turn is None else turn); return hold
    def ground(x0, y0, x1, y1, z, m): return mesh("lot", [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], m, 0)
    def above(w, d, floors, z, x=0, y=0, turn=0): o = bpy.data.objects.new("above", M["house"]("block", w, d, floors, 1)[0]); s.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler = (0, 0, turn); return o

    # ---------- The farm, as in Spenfarm's film: the house, the hens, the store, the tank.
    before = set(s.objects); src = (ROOT / "farm.py").read_text(encoding="utf8"); src = quiet(src[:src.index("# ---------- The camera")]); F = dict(__name__="farm", __file__=str(ROOT / "farm.py")); exec(compile(src, "farm.py", "exec"), F)
    gone = [o for o in s.objects if o not in before and (o.name.startswith("ground") or o.type == "LIGHT" and o.data.type == "SUN" or o.parent is None and not any(q.type == "ARMATURE" for q in (o, *o.children_recursive)) and (abs(o.location.x - 14) > 37 or abs(o.location.y - 6) > 26))]
    for o in gone: bpy.data.objects.remove(o)
    F["HENS"] = []
    for o in s.objects:
        if o not in before and o.type == "LIGHT": o.data.energy = 34  # some lamps left with the houses beyond the plot
    F["glow"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 60
    ground(-26, -20, 52, 32, .0, F["earth"]); hang("farm", before, off=(-14, -6, .1)); say("farm")

    # ---------- The shop, the gate and the station.
    Z = Vector((0, 0, 0)); N = dict(F, F=F, s=s, a=None, SHOP=Z, GATE=Z, STN=Z, G=0, rnd=random.Random(5), random=random)
    exec(compile(part("Things the three", "The shop:"), "town.py", "exec"), N); lamp, words, lit, B = N["lamp"], N["words"], N["lit"], N["B"]
    before = set(s.objects); exec(compile(part("The shop:", "The gate:"), "town.py", "exec"), N); ground(-9, -7.5, 9, -1.6, .13, M["pave"]); above(14, 9, 2, 4.72, 0, 4.2); hang("shop", before)
    before = set(s.objects); exec(compile(part("The gate:", "The station:"), "town.py", "exec"), N); ground(-13, -7, 13, 0, .06, M["asph"]); ground(-4.1, 0, 4.1, 14, .07, M["asph"]); hang("gate", before)
    before = set(s.objects); exec(compile(part("The station:", "Cars and people."), "town.py", "exec"), N); ground(-17, -7, 17, 12.9, .062, M["asph"]); hang("fuel", before); say("shop, gate, station")

    # ---------- The pharmacy, as in Spencare's film, given a front to the street and homes above it.
    before = set(s.objects); src = (ROOT / "care.py").read_text(encoding="utf8"); src = quiet(src[:src.index("# ---------- Across the street")]); C = dict(__name__="care", __file__=str(ROOT / "care.py")); exec(compile(src, "care.py", "exec"), C)
    gone = [o for o in s.objects if o not in before and (o.type == "LIGHT" and o.data.type == "SUN" or o.type == "MESH" and o.parent is None and max(o.dimensions) > 60)]  # its sun and its own street ground
    for o in gone: bpy.data.objects.remove(o)
    C["opal"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 14
    for k_, e_ in (("PL", 48), ("STRIPS", 12), ("LAB", 16)):
        for o in C[k_]: getattr(o, "data", o).energy = e_
    cobalt = mat("cobalt", (.012, .05, .42), .35, 0, Coat_Weight=.4); frame = mat("shopframe", (.03, .032, .036), .4)
    box(-4.5, -5.35, 3.02, 8.7, -4.95, 4.15, cobalt); words("ASEMPA PHARMACY", (1.6, -5.38, 3.58), .62, lit("caresign", (.93, .97, 1), 6)); cross = lit("cross", (.1, 1, .4), 9)
    for q in ((7.55, 7.85, 3.28, 3.9), (7.39, 8.01, 3.44, 3.74)): box(q[0], -5.42, q[2], q[1], -5.36, q[3], cross)
    for x in (-4.4, -1.1, 1.3, 4.6, 8.4): box(x, -5.2, 0, x + .14, -5.06, 3.05, frame)
    for x0, x1 in ((-4.4, -1.1), (1.3, 4.6), (4.6, 8.4)): box(x0, -5.2, 0, x1 + .14, -5.06, .38, frame); mesh("shopglass", [(x0, -5.13, .38), (x1 + .1, -5.13, .38), (x1 + .1, -5.13, 3.02), (x0, -5.13, 3.02)], [(0, 1, 2, 3)], C["pane"], 0)
    for x, y in ((-2, -3.4), (2, -3.4), (6, -3.2), (0, 0), (4, 0)): lamp((x, y, 2.95), 42, (1, .84, .64), .7)
    ground(-9, -11, 13, -5.05, .13, M["pave"]); above(14, 9, 2, 4.16, 2.1, -.9); hang("care", before, off=(-2, 5.2, .02)); say("pharmacy")

    # ---------- The estate, as in Spenstate's film.
    before = set(s.objects); src = (ROOT / "estate_world.py").read_text(encoding="utf8"); src = quiet(src[:src.index('if J == "geo"')]).replace("p_.parse_args()", 'p_.parse_args(["--light", "lamp", "--job", "town_film"])'); E = dict(__name__="estate_world", __file__=str(ROOT / "estate_world.py")); exec(compile(src, "estate_world.py", "exec"), E); E["daylight"] = lambda: None
    E["scene"](2.2, gmap="near", with_town=False)
    for x, y, z in E["LAMPS"]:
        l = bpy.data.lights.new("estatelamp", "SPOT"); l.energy = 700; l.spot_size = R(150); l.spot_blend = .9; l.shadow_soft_size = .14; l.color = (1, .66, .36); o = bpy.data.objects.new("estatelamp", l); s.collection.objects.link(o); o.location = (x, -z, y)
    hang("estate", before, off=(-8, 3, .1)); say("estate")

    # ---------- The trotro stop: three vans, a shelter, people waiting with their backs to us.
    before = set(s.objects); glows = []
    for i, (plate, name, x, y) in enumerate((("GT 4821-20", "Nyame Adom", 0, 0), ("GW 1190-19", "Still Blessed", -7.4, .15), ("GE 7704-21", "Sea Never Dry", 7.6, -.1))): hold, wheels, lights = van(plate, name); hold.location = (x, y, .1); glow(lights, 1 if i != 1 else .7); glows.append(lights)
    steel = mat("shelter", (.06, .07, .08), .4, .6)
    for x in (-5, 0, 5): box(x - .05, 3.3, .1, x + .05, 3.4, 2.7, steel)
    box(-5.4, 2.2, 2.7, 5.4, 4.0, 2.78, steel); box(-5.3, 2.28, 2.62, 5.3, 2.34, 2.7, lit("strip", (1, .93, .8), 16)); box(-4.6, 3.0, .5, 4.6, 3.35, .56, N["plank"]); words("OSU STATION", (0, 2.17, 2.96), .34, lit("stopsign", (1, .9, .7), 6))
    for x in (-3, 0, 3): lamp((x, 2.9, 2.55), 38, (1, .88, .7), 1.0)
    ground(-17, -3.2, 17, 1.7, .085, M["asph"]); ground(-17, 1.7, 17, 9, .13, M["pave"])
    person = F["person"]
    for who, x, y, t, clip, st in (("buyer", -2.2, 2.5, 172, "talk", 10), ("attendant", -1.4, 2.2, 200, "phone", 60), ("keeper", 2.4, 2.6, 165, "note", 20)): person(who, (x, y, .13), t, clip, st)
    hang("fleet", before)
    before = set(s.objects); person("guard", (2.3, -2.1, .06), 18, "idle", 0); hang("gate", before)
    before = set(s.objects); person("attendant", (-1.9, 3.5, .06), -60, "phone", 60); hang("fuel", before)
    before = set(s.objects); person("buyer", (1.7, 2.85, .16), 0, "talk", 30); person("keeper", (1.2, .55, .16), 172, "idle", 0); hang("shop", before)
    s.world = world0; say("places done"); return dict(people=F["PEOPLE"], F=F, N=N)

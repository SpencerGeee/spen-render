"""The seven businesses standing in the town of metro.py, each on its own plot. The farm, the pharmacy, the estate and the trotro are the very sets of their own films.
Every place is built round its own middle with its front towards -Y, then hung on one empty and moved to its plot."""
import random
from kit import *
import bmesh
import guard_city as gc
from guard_kit import PLA, CON, MET, WOOD, GLOSS, LAMP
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
    def stand(mesh_, x, y, turn=0., z=0.): o = bpy.data.objects.new(mesh_.name, mesh_); s.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler = (0, 0, turn); return o
    def next_door(kind, w, d, floors, x, y, v=1, turn=0.): return stand(M["house"](kind, w, d, floors, v)[0], x, y, turn)
    def above(w, d, floors, z, x, y, seed): k = M["Kit"](seed); gc.block(k, w, d, floors, wall=0xf4f2ec, trim=0xb5ab9a, bal="all", ac=0, band=True, gap=2.8); return stand(M["solid"](f"above{seed}", k), x, y, 0, z)
    def one(col, x, y, z, turn=0., k=1.): o = bpy.data.objects.new(col.name, None); o.instance_type = "COLLECTION"; o.instance_collection = col; s.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler = (0, 0, R(turn)); o.scale = (k, k, k); return o
    def parked(x, y, z, turn, i=0): return one(M["CAR"][i], x, y, z, turn)

    # ---------- The farm, as in Spenfarm's film: the house, the hens, the store, the tank.
    before = set(s.objects); src = (ROOT / "farm.py").read_text(encoding="utf8"); src = quiet(src[:src.index("# ---------- The camera")]); F = dict(__name__="farm", __file__=str(ROOT / "farm.py")); exec(compile(src, "farm.py", "exec"), F)
    gone = [o for o in s.objects if o not in before and (o.name.startswith("ground") or o.type == "LIGHT" and o.data.type == "SUN" or o.parent is None and not any(q.type == "ARMATURE" for q in (o, *o.children_recursive)) and (abs(o.location.x - 14) > 37 or abs(o.location.y - 6) > 26))]
    for o in gone: bpy.data.objects.remove(o)
    F["HENS"] = []
    for o in s.objects:
        if o not in before and o.type == "LIGHT": o.data.energy = 60  # some lamps left with the houses beyond the plot
    F["glow"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 60
    ground(-26, -20, 52, 32, .0, F["earth"]); hang("farm", before, off=(-14, -6, .1)); say("farm")

    # ---------- The shop, the gate and the station.
    Z = Vector((0, 0, 0)); N = dict(F, F=F, s=s, a=None, SHOP=Z, GATE=Z, STN=Z, G=0, rnd=random.Random(5), random=random)
    exec(compile(part("Things the three", "The shop:"), "town.py", "exec"), N); lamp, words, lit, B = N["lamp"], N["words"], N["lit"], N["B"]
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
    ground(-17, -11, 24, -5.05, .13, M["pave"]); above(13.6, 8.4, 2, 4.16, 2.1, -.9, 32); next_door("shop", 11, 7.5, 3, -10.6, -1.4, 1); next_door("shop", 14, 9.5, 4, 16.4, -.4, 0); parked(-9, -17.7, .03, 0, 1); hang("care", before, off=(-2, 5.2, .02)); say("pharmacy")

    # ---------- The shop: full shelves of labelled goods, a counter, a lit fridge, sacks and crates by the door.
    before = set(s.objects); rnd = random.Random(8); oak, stone, white, black = C["oak"], C["stone"], C["white"], C["black"]; pl = lambda n, c: C["plastic"]("g" + n, c, .4)
    green, red, gold, navy, orange, cream = pl("green", (.02, .2, .06)), pl("red", (.5, .02, .015)), pl("gold", (.72, .42, .03)), pl("navy", (.015, .04, .22)), pl("orange", (.68, .17, .02)), pl("cream", (.75, .68, .52))
    tins = [C["tub"](f"tin{i}", r_, h_, m) for i, (r_, h_, m) in enumerate(((.05, .13, red), (.06, .17, green), (.045, .1, gold), (.055, .15, navy), (.05, .12, orange), (.065, .19, cream)))]
    boxes = [C["carton"](f"pack{i}", *q) for i, q in enumerate(((.17, .24, .07, gold, 1), (.14, .2, .06, red, 0), (.2, .13, .09, navy, 1), (.12, .22, .05, green, 2), (.18, .1, .08, orange, 0), (.15, .26, .07, cream, 1), (.13, .17, .06, red, 2)))]
    drinks = [C["bottle"](f"drink{i}", r_, h_, g_, cap, band, True) for i, (r_, h_, g_, cap, band) in enumerate(((.036, .25, C["gamb"], red, red), (.036, .25, C["gcob"], white, navy), (.045, .3, C["gamb"], gold, gold), (.034, .24, C["gamb"], green, green)))]
    wide = {**{c: 2 * r_ + .012 for c, r_ in zip(tins, (.05, .06, .045, .055, .05, .065))}, **{c: w_ + .008 for c, w_ in zip(boxes, (.17, .14, .2, .12, .18, .15, .13))}, **{c: 2 * r_ + .014 for c, r_ in zip(drinks, (.036, .036, .045, .034))}}
    strip = lit("shopstrip", (1, .87, .7), 7)
    def shelves(x0, y0, turn, n, levels, sec=1.15):
        """A run of shelving. Each bay of each level carries one or two kinds of goods, faced up in rows as a shopkeeper does."""
        c_, s_ = math.cos(turn), math.sin(turn); put_ = lambda x, y: (x0 + x * c_ - y * s_, y0 + x * s_ + y * c_); hold = bpy.data.objects.new("shelves", None); s.collection.objects.link(hold); hold.location = (x0, y0, .16); hold.rotation_euler = (0, 0, turn); L = n * sec
        for i in range(n + 1): box(i * sec - .015, 0, 0, i * sec + .015, .42, levels[-1] + .42, oak).parent = hold
        box(0, .4, 0, L, .42, levels[-1] + .42, cream).parent = hold
        for z in (*levels, levels[-1] + .42): box(0, 0, z - .025, L, .42, z, oak).parent = hold; box(.02, .015, z - .034, L - .02, .03, z - .026, strip).parent = hold
        for z in levels:
            for i in range(n):
                x = i * sec + .04; end = (i + 1) * sec - .03
                for kind in rnd.sample([*tins, *boxes, *drinks], rnd.choice((1, 2, 2, 3))):
                    stop = min(end, x + sec * rnd.uniform(.3, .75))
                    while x + wide[kind] < stop:
                        for row in (.09, .24):
                            if rnd.random() < .95: q = put_(x + wide[kind] / 2, row + rnd.uniform(-.008, .008)); one(kind, *q, .16 + z, math.degrees(turn) + rnd.uniform(-4, 4))
                        x += wide[kind]
                    x += .03
    LEV = [.12, .5, .88, 1.26, 1.64, 2.02]; shelves(-5.75, 7.3, 0, 10, LEV); shelves(-5.72, 1.3, math.pi / 2, 5, LEV); shelves(5.72, 7.05, -math.pi / 2, 5, LEV)
    B(Z, -6, -1.6, -.3, 6, 8, .16, N["conc"]); B(Z, -6, 7.8, .16, 6, 8, 3.5, N["wall"]); B(Z, -6, 0, 3.2, 6, 8, 3.34, C["plaster"])
    for x in (-6, 5.75): B(Z, x, 0, .16, x + .25, 8, 3.5, N["wall"])
    forest = mat("forest", (.008, .06, .03), .38, 0, Coat_Weight=.3); B(Z, -6.1, -.16, 3.12, 6.1, .1, 4.3, forest); words("Asafo Provisions", (.2, -.2, 3.72), .66, lit("shopsign", (1, .9, .72), 3.4)); B(Z, -6.3, -1.5, 3.04, 6.3, -.1, 3.12, black)
    for x in (-4.5, -1.5, 1.5, 4.5): B(Z, x - .3, -.95, 3.03, x + .3, -.85, 3.045, strip); lamp((x, -.9, 2.98), 26, (1, .84, .62), .5)
    B(Z, .2, 2.6, .16, 4.4, 3.3, 1.12, oak); B(Z, .12, 2.5, 1.12, 4.48, 3.38, 1.17, stone); B(Z, 3.2, 2.8, 1.17, 3.75, 3.15, 1.21, black); B(Z, 3.22, 2.95, 1.21, 3.72, 2.98, 1.52, black)
    for i in range(38): B(Z, .22 + i * .11, 2.575, .2, .28 + i * .11, 2.6, 1.1, oak)
    for i, x in enumerate((.6, .85, 1.1)): one(tins[i], x, 2.75, 1.17, 0)
    # The fridge
    B(Z, -5.6, .15, .16, -4.2, .85, 2.35, black); B(Z, -5.52, .2, .4, -4.28, .8, 2.2, lit("fridge", (.82, .93, 1), 1.6)); lamp((-4.9, -.1, 2.0), 9, (.8, .92, 1), .6)
    for t_ in range(5):
        B(Z, -5.52, .14, .4 + t_ * .36, -4.28, .2, .41 + t_ * .36, C["steel"] if "steel" in C else white)
        for i in range(12): one(drinks[(t_ * 2 + i // 4) % 4], -5.44 + i * .1, .1, .41 + t_ * .36)
    # Sacks of rice, crates of minerals
    jute = [mat(f"sack{i}", c, .85) for i, c in enumerate(((.62, .56, .42), (.7, .68, .6), (.5, .4, .26)))]
    for i, (x, y, z, t_) in enumerate(((4.6, -.55, .16, 8), (5.35, -.5, .16, -6), (4.95, -.52, .4, 3), (4.55, .25, .16, -4), (4.7, .22, .4, 6))):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16); o = bpy.context.object; o.name = "sack"; o.data.materials.append(jute[i % 3])
        for v in o.data.vertices: v.co = Vector([math.copysign(abs(c) ** .5, c) for c in v.co])
        o.scale = (.4, .27, .13); o.location = (x, y, z + .13); o.rotation_euler = (0, 0, R(t_)); soft(o, 60)
    for x, y, n_, m in ((-3.3, -.7, 4, red), (-2.75, -.72, 3, gold), (-3.28, -.2, 5, green)):
        for k in range(n_):
            z = .16 + k * .3
            for q in ((-.24, -.17, .24, -.15), (-.24, .15, .24, .17), (-.24, -.17, -.22, .17), (.22, -.17, .24, .17)): B(Z, x + q[0], y + q[1], z, x + q[2], y + q[3], z + .24, m)
            for i in range(6):
                for j in range(2 if k < n_ - 1 else 4): one(drinks[(k + n_) % 4], x - .19 + i * .076, y - .11 + j * .075, z + .01)
    for x in (-3.6, 0, 3.6):
        for y in (1.7, 5): B(Z, x - .6, y - .05, 3.15, x + .6, y + .05, 3.19, lit("tube", (1, .92, .78), 9)); lamp((x, y, 3.1), 60, (1, .86, .66), 1.1)
    above(13, 9, 2, 3.36, 0, 4.4, 31); next_door("shop", 14, 9.5, 3, -14.2, 4.2, 1); next_door("shop", 11, 7.5, 4, 13.2, 3.4, 2); next_door("block", 14, 9.5, 3, -30, 5, 0)
    ground(-38, -5.6, 22, -.4, .1, M["pave"]); parked(-12.5, -9.8, .05, 0, 0); parked(10.5, -9.8, .05, 0, 1); hang("shop", before); say("shop")

    # ---------- The gate: a walled office yard, a steel gate standing open, a barrier, the guard's cabin.
    before = set(s.objects); k = M["Kit"](21); w0 = 0xd9cfbb
    for x0, x1 in ((-17, -4.6), (4.6, 17)):
        k.box(PLA, w0, x1 - x0, 2.5, .22, (x0 + x1) / 2, 0, 0, b=.02).box(CON, 0xb5ab9a, x1 - x0 + .06, .09, .36, (x0 + x1) / 2, 2.5, 0, b=.02).box(CON, 0x8a8781, x1 - x0, .35, .27, (x0 + x1) / 2, 0, 0, b=.02)
        for i in range(int((x1 - x0) / 3) + 1): k.box(PLA, w0, .34, 2.62, .34, x0 + i * (x1 - x0) / int((x1 - x0) / 3), 0, 0, b=.02)
    for x in (-4.6, 4.6): k.box(CON, 0x6f6c68, .8, 3.3, .8, x, 0, 0, b=.02).box(CON, 0xb5ab9a, .96, .1, .96, x, 3.3, 0, b=.02).box(LAMP, 0xffffff, .09, 1.3, .03, x, 1.5, .42, b=0)
    k.box(MET, 0x1c1e21, 4.4, .09, .07, -6.9, .16, -.35).box(MET, 0x1c1e21, 4.4, .09, .07, -6.9, 2.2, -.35).box(MET, 0x1c1e21, 4.4, .06, .06, -6.9, 1.2, -.35)
    for i in range(37): k.box(MET, 0x1c1e21, .035, 2.0, .035, -9.05 + i * .12, .2, -.35, b=0)
    # Cabin at x 6..8.6, in front of the wall
    cx, cz = 7.4, 1.9; k.box(CON, 0x8a8781, 3.0, .18, 2.8, cx, 0, cz, b=.02).box(PLA, 0xe6e4de, 2.6, .85, .1, cx, .18, cz + 1.15, b=.01).box(PLA, 0xe6e4de, 2.6, 2.4, .1, cx, .18, cz - 1.15, b=.01).box(PLA, 0xe6e4de, .1, .85, 2.4, cx - 1.25, .18, cz, b=.01).box(PLA, 0xe6e4de, .1, 2.4, 2.4, cx + 1.25, .18, cz, b=.01).box(CON, 0x55524e, 3.5, .16, 3.4, cx, 2.6, cz + .15, b=.03, floor=True)
    for x, z in ((-1.25, 1.15), (0, 1.15), (1.25, 1.15), (-1.25, 0), (-1.25, -1.15)): k.box(MET, 0x26292c, .07, 1.58, .07, cx + x, 1.03, cz + z, b=0)
    k.box(MET, 0x26292c, 2.6, .06, .16, cx, 1.02, cz + 1.17, b=0).box(MET, 0x26292c, .16, .06, 2.4, cx - 1.27, 1.02, cz, b=0).box(WOOD, 0x7a5a40, 2.2, .05, .6, cx, .98, cz + .75, b=.01).box(GLOSS, 0x17181a, .52, .34, .03, cx - .3, 1.06, cz + .6, b=0).box(GLOSS, 0x17181a, .52, .34, .03, cx + .4, 1.06, cz + .6, b=0).box(MET, 0x26292c, .4, 1.05, .4, 4.0, 0, 1.6, b=.02)
    stand(M["solid"]("gatewall", k), 0, 0)
    for x0, y0, x1, y1 in ((cx - 1.25, -cz - 1.15, cx + 1.25, -cz - 1.15), (cx - 1.25, -cz + 1.15, cx - 1.25, -cz - 1.15)): mesh("cabinglass", [(x0, y0, 1.05), (x1, y1, 1.05), (x1, y1, 2.6), (x0, y0, 2.6)], [(0, 1, 2, 3)], C["pane"], 0)
    for x in (-.56, .14): B(Z, cx + x, -cz - .57, 1.09, cx + x + .44, -cz - .56, 1.37, lit("cctv", (.45, .66, 1), 2.4))
    B(Z, cx - .6, -cz - .05, 2.5, cx + .6, -cz + .05, 2.54, lit("tube", (1, .92, .78), 9)); lamp((cx, -cz, 2.45), 34, (1, .87, .68), .6); lamp((cx, -cz - 1.9, 2.5), 22, (1, .8, .55), .4)
    for i in range(14): B(Z, 3.9 - (i + 1) * .55, -1.66, .98, 3.9 - i * .55, -1.58, 1.08, N["paint"]("armred", (.55, .025, .02)) if i % 2 else N["paint"]("armwhite", (.75, .74, .7)))
    words("ADOM HOUSE", (-9.8, -.14, 1.75), .42, lit("gatesign", (1, .85, .6), 3)); B(Z, -12.4, -.13, 1.4, -7.2, -.115, 2.1, black)
    for x in (-4.6, 4.6): lamp((x, -.7, 2.6), 60, (1, .78, .5), .3)
    for x in (-15.5, -13, -7, -5.6, 11, 13.5, 15.8): lamp((x, -.45, 2.4), 16, (1, .74, .44), .15)
    for i in range(26): x = rnd.choice((rnd.uniform(-16.5, -5.4), rnd.uniform(9.6, 16.5))); one(M["BUSH"][i % 2], x, -.75 + rnd.uniform(-.25, .2), 0, rnd.uniform(0, 360), rnd.uniform(.9, 1.6))
    next_door("tower", 24, 16.3, 7, -5, 25, 1); next_door("block", 14, 9.5, 2, 13, 13, 1); parked(-1.9, 7.5, .1, -90, 0); parked(9.5, 6.2, .1, 180, 1); parked(-10, 9, .1, 0, 0)
    for x, y in ((-3, 12), (3, 12), (-12, 5)): lamp((x, y, 4.4), 120, (1, .84, .62), .5)
    ground(-17, .2, 17, 17, .07, M["pave"]); ground(-4.2, -7, 4.2, .4, .09, M["asph"]); ground(-19, -7, -4.2, -.1, .05, M["soil"]); ground(4.2, -7, 19, -.1, .05, M["pave"]); hang("gate", before)

    # ---------- The station: a lit canopy over a wet forecourt, pumps, two cars filling, a shop behind.
    before = set(s.objects); src = part("The station:", "Cars and people."); i = src.index("B(P, -9, 13, 0"); src = (src[:i] + src[src.index("B(P, 13.2", i):]).replace('5.22, q[2]', '5.3, q[2]').replace('5.42, pink', '5.38, pink').replace('(1, .1, .26), 2.6', '(1, .07, .16), 6').replace('.46, dark)', '.5, lit("fuelsign", (1, .95, .9), 3.5))').replace('20)); lamp', '9)); lamp').replace(', 150, (1, .94, .84)', ', 210, (1, .92, .8)')
    exec(compile(src, "town.py", "exec"), N); next_door("shop", 18, 12.2, 1, -1, 19.4, 2); next_door("block", 14, 9.5, 3, 20, 24, 1); parked(-4.2, 2.7, .09, 0, 0); parked(4.4, 6.75, .09, 180, 1)
    for x in (-7, -2, 3): lamp((x, 12.4, 2.8), 40, (1, .84, .6), .6)
    ground(-19, -7.2, 19, 13.6, .066, M["asph"]); hang("fuel", before); say("gate, station")

    # ---------- The estate, as in Spenstate's film.
    before = set(s.objects); src = (ROOT / "estate_world.py").read_text(encoding="utf8"); src = quiet(src[:src.index('if J == "geo"')]).replace("p_.parse_args()", 'p_.parse_args(["--light", "lamp", "--job", "town_film"])'); E = dict(__name__="estate_world", __file__=str(ROOT / "estate_world.py")); exec(compile(src, "estate_world.py", "exec"), E); E["daylight"] = lambda: None
    E["scene"](2.2, gmap="near", with_town=False)
    for x, y, z in E["LAMPS"]:
        l = bpy.data.lights.new("estatelamp", "SPOT"); l.energy = 700; l.spot_size = R(150); l.spot_blend = .9; l.shadow_soft_size = .14; l.color = (1, .66, .36); o = bpy.data.objects.new("estatelamp", l); s.collection.objects.link(o); o.location = (x, -z, y)
    for o in s.objects:
        if o in before or o.type != "MESH" or max(o.dimensions) < 110: continue
        b = bmesh.new(); b.from_mesh(o.data); L_ = o.matrix_world.inverted()
        for co, no in (((-54, 0, 0), (-1, 0, 0)), ((68, 0, 0), (1, 0, 0)), ((0, -58, 0), (0, -1, 0)), ((0, 48, 0), (0, 1, 0))): bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=L_ @ Vector(co), plane_no=L_.to_3x3() @ Vector(no), clear_outer=True)
        b.to_mesh(o.data); b.free(); say("clipped", o.name)
    hang("estate", before, off=(-8, 3, .1)); say("estate")

    # ---------- The trotro stop: three vans, a shelter, people waiting with their backs to us.
    before = set(s.objects); glows = []
    for i, (plate, name, x, y) in enumerate((("GT 4821-20", "Nyame Adom", 0, 0), ("GW 1190-19", "Still Blessed", -7.4, .15), ("GE 7704-21", "Sea Never Dry", 7.6, -.1))): hold, wheels, lights = van(plate, name); hold.location = (x, y, .1); glow(lights, 1 if i != 1 else .7); glows.append(lights)
    steel = mat("shelter", (.06, .07, .08), .4, .6)
    for x in (-5, 0, 5): box(x - .05, 3.3, .1, x + .05, 3.4, 2.7, steel)
    box(-5.4, 2.2, 2.7, 5.4, 4.0, 2.78, steel); box(-5.3, 2.28, 2.62, 5.3, 2.34, 2.7, lit("strip", (1, .93, .8), 16)); box(-4.6, 3.0, .5, 4.6, 3.35, .56, N["plank"]); words("OSU STATION", (0, 2.17, 3.05), .42, lit("stopsign", (1, .9, .7), 6))
    for x in (-3, 0, 3): lamp((x, 2.9, 2.55), 95, (1, .88, .7), 1.0)
    ground(-17, -3.2, 17, 1.7, .085, M["asph"]); ground(-17, 1.7, 17, 9, .13, M["pave"])
    person = F["person"]
    for who, x, y, t, clip, st in (("buyer", -2.2, 2.5, 172, "talk", 10), ("attendant", -1.4, 2.2, 200, "phone", 60), ("keeper", 2.4, 2.6, 165, "note", 20)): person(who, (x, y, .13), t, clip, st)
    hang("fleet", before)
    before = set(s.objects); person("guard", (2.3, -2.5, .06), 18, "idle", 0); hang("gate", before)
    before = set(s.objects); person("attendant", (-1.1, 3.7, .06), -60, "phone", 60); hang("fuel", before)
    before = set(s.objects); person("keeper", (2.3, 4.0, .16), 0, "note", 30); person("buyer", (1.5, 1.75, .16), 180, "talk", 10); hang("shop", before)
    s.world = world0; say("places done"); return dict(people=F["PEOPLE"], F=F, N=N)

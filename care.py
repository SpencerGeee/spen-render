"""Spencare's film: one shift at a pharmacy counter in Ghana, first light to closing. One room, one camera, six resting places and the moves between them.
python care.py --shot film --size 1280x720 --spp 40 --frames 0,1,2 --out out      --shot stops --frames 0,3 renders the resting places only
Each stage i has a resting loop (LOOP frames), then a move (MOVE frames) to the next. 24 a second. 1 unit = 1 m. Customers stand at -Y, staff at +Y."""
import random
from kit import *
LOOP, MOVE, N = 60, 48, 6; TOTAL = N * LOOP + (N - 1) * MOVE
a = args(); s = reset(); c_ = s.cycles; c_.max_bounces = 10; c_.transmission_bounces = 10; c_.transparent_max_bounces = 16; c_.glossy_bounces = 4; c_.diffuse_bounces = 3; c_.adaptive_threshold = .03; c_.caustics_refractive = c_.caustics_reflective = False; c_.sample_clamp_indirect = 5; rnd = random.Random(11)

# ---------- Sky: morning and dusk, mixed by the hour
w = bpy.data.worlds.new("sky"); s.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links; co, mp = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping"); l.new(co.outputs["Generated"], mp.inputs[0]); bg = n["Background"]
def dome(id):
    e = n.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(grab(files(id)["hdri"]["2k"]["hdr"]["url"], f"hdri/{id}_2k.hdr")); l.new(mp.outputs[0], e.inputs[0]); return e.outputs[0]
blend = n.new("ShaderNodeMix"); blend.data_type = "RGBA"; l.new(dome("qwantani_sunrise_puresky"), blend.inputs[6]); l.new(dome("qwantani_dusk_2_puresky"), blend.inputs[7]); l.new(blend.outputs[2], bg.inputs[0])
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); bpy.context.collection.objects.link(sun); sun.data.angle = .012

# ---------- Surfaces
floor, plaster, oak, stone, dirt = pbr("terrazzo_tiles", .5, "2k", (1, .98, .95)), pbr("white_plaster_02", .5, "2k", (1, .98, .94)), pbr("oak_veneer_01", .9, "2k", (1, .86, .68)), pbr("marble_01", .7, "2k", (1, 1, 1), .22, .2), pbr("red_laterite_soil_stones", .22, "2k", (1, .74, .46))
COBALT, AMBER, RED = (.012, .055, .42), (.62, .17, .015), (.42, .012, .012)
def plastic(name, c, r=.35): return mat(name, c, r, 0, Coat_Weight=.2)
white, black, cream, steel, brass, cob, amb, red, grey = plastic("white", (.82, .83, .82)), plastic("black", (.015, .016, .02)), plastic("cream", (.8, .74, .6)), mat("steel", (.62, .63, .65), .25, 1), mat("brass", (.78, .52, .2), .22, 1), plastic("cobalt", COBALT), plastic("amber", (.72, .27, .03)), plastic("red", RED), plastic("grey", (.32, .35, .38))
paper = mat("paper", (.86, .86, .83), .75)
def glass(name, tint, rough=0.0, ior=1.47):
    """Tinted glass that lets its colour through to what stands behind it, without the noise of true caustics."""
    m = mat(name, tint, rough, 0, Transmission_Weight=1.0, IOR=ior); nn, ll = m.node_tree.nodes, m.node_tree.links; b, out = nn["Principled BSDF"], nn["Material Output"]; t, x, p, q = nn.new("ShaderNodeBsdfTransparent"), nn.new("ShaderNodeMixShader"), nn.new("ShaderNodeLightPath"), nn.new("ShaderNodeMath")
    q.operation = "MAXIMUM"; ll.new(p.outputs["Is Shadow Ray"], q.inputs[0]); ll.new(p.outputs["Is Diffuse Ray"], q.inputs[1]); t.inputs[0].default_value = (*[v ** .8 for v in tint], 1); ll.new(q.outputs[0], x.inputs[0]); ll.new(b.outputs[0], x.inputs[1]); ll.new(t.outputs[0], x.inputs[2]); ll.new(x.outputs[0], out.inputs[0]); return m
gcob, gamb, clear, pane, gvial, opal = glass("gcob", (.09, .22, .93)), glass("gamb", (.93, .42, .07)), glass("clear", (.96, .98, .98)), glass("pane", (.97, .99, .99), 0, 1.05), glass("gvial", (.95, .5, .1), .08), mat("opal", (.95, .9, .82), .3, 0, Emission_Color=(1, .68, .36, 1), Emission_Strength=0)
blood = plastic("blood", (.16, .004, .006), .2)
def group(name, obs):
    c = bpy.data.collections.new(name)
    for o in obs:
        for u in list(o.users_collection): u.objects.unlink(o)
        c.objects.link(o)
    return c
def rod(p, q, r, m, v=16):
    p, q = Vector(p), Vector(q); bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=(q - p).length, location=(p + q) / 2, vertices=v); o = bpy.context.object; o.rotation_euler = (q - p).to_track_quat("Z", "Y").to_euler(); o.data.materials.append(m); soft(o); return o
def slab(x0, y0, z0, x1, y1, z1, m, r=.006):
    """A box with soft edges, so light finds them."""
    o = box(x0, y0, z0, x1, y1, z1, m); b = o.modifiers.new("b", "BEVEL"); b.width = r; b.segments = 3; soft(o, 40); return o
def wrap(r, z0, z1, a0, a1, m, k=20):
    """A label bent round a bottle, facing -Y."""
    v = [(r * math.sin(R(a0 + (a1 - a0) * i / k)), -r * math.cos(R(a0 + (a1 - a0) * i / k)), z) for i in range(k + 1) for z in (z0, z1)]; return mesh("label", v, [(i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1) for i in range(k)], m, 60)
def emit(name, c, e): return mat(name, (0, 0, 0), .5, 0, Emission_Color=(*c, 1), Emission_Strength=e)

# ---------- The room: shop on the left, lab behind glass on the right, open to the street at the front
L, RT, BK, H = -4.2, 8.4, 2.3, 3.1
box(L - .2, -5, -.08, RT + .2, BK + .2, 0, floor); box(-60, -70, -.2, 70, 60, -.1, dirt); box(L - .2, -5, H, RT + .2, BK + .2, H + .15, plaster); box(L - .2, BK, 0, RT + .2, BK + .2, H, plaster); box(RT, -5, 0, RT + .2, BK, H, plaster)
WY0, WY1, WZ0, WZ1 = -2.9, .5, .85, 2.6
for q in ((-5, WY0, 0, H), (WY1, BK, 0, H), (WY0, WY1, 0, WZ0), (WY0, WY1, WZ1, H)): box(L - .2, q[0], q[2], L, q[1], q[3], plaster)
for i in range(5): y = WY0 + (WY1 - WY0) * i / 4; box(L - .12, y - .025, WZ0, L - .06, y + .025, WZ1, oak)
for z in (WZ0, 1.95, WZ1 - .05): box(L - .12, WY0, z, L - .06, WY1, z + .05, oak)
slab(L - .2, WY0 - .05, WZ0 - .04, L + .16, WY1 + .05, WZ0, stone)
box(L, -5, 0, L + .012, BK, .14, cob); box(L, BK - .012, 0, RT, BK, .14, cob)
# The lab's glass wall
PX = 4.3
for y in (.7, 1.5, 2.27): box(PX - .02, y - .02, 0, PX + .02, y + .02, H, oak)
for z in (.9, 2.4): box(PX - .02, .7, z, PX + .02, BK, z + .04, oak)
box(PX - .015, .7, 0, PX + .015, BK, .9, cream); box(PX - .003, .72, .94, PX + .003, BK - .02, 2.4, pane)

# ---------- Counter: oak slats, a stone top, a cobalt line
CX, CY, CH = 2.6, .62, .95
box(-CX, .05, .1, CX, CY - .03, CH - .04, oak); box(-CX + .04, .1, 0, CX - .04, CY - .1, .1, black); slab(-CX - .05, -.03, CH - .04, CX + .05, CY, CH, stone, .008); box(-CX - .004, .036, CH - .1, CX + .004, .06, CH - .045, cob)
for i in range(87): x = -CX + .03 + i * .06; slab(x - .018, .022, .11, x + .018, .052, CH - .105, oak, .008)

# ---------- Things on shelves
def bottle(name, r, h, g, cap, band, tall=False):
    n_ = r * (.36 if tall else .5); prof = [(0, 0), (r * .93, 0), (r, r * .1), (r, h * .68), (r * .9, h * .76), (n_, h * .84), (n_, h * .92), (n_ * .8, h * .92), (n_ * .8, h * .84), (r * .84, h * .74), (r * .93, h * .67), (r * .93, r * .16), (0, r * .14)]
    z0, z1 = h * .17, h * .58; lines = [wrap(r * 1.008, z0 + (z1 - z0) * (.12 + .1 * k), z0 + (z1 - z0) * (.15 + .1 * k), -38, 38 - 13 * (k % 3), grey, 8) for k in range(4)]
    return group(name, [lathe("b", prof, g, 40), lathe("cap", [(0, h * .9), (n_ * 1.25, h * .9), (n_ * 1.25, h), (0, h)], cap, 32), wrap(r * 1.004, z0, z1, -78, 78, paper), wrap(r * 1.008, z0 + (z1 - z0) * .66, z1, -78, 78, band), *lines])
AMB = [bottle("a1", .042, .17, gamb, black, cob), bottle("a2", .036, .15, gamb, white, red), bottle("a3", .046, .2, gamb, black, amb, True)]; COB = [bottle("c1", .042, .17, gcob, white, cob), bottle("c2", .036, .2, gcob, brass, amb, True), bottle("c3", .048, .15, gcob, black, cob)]
def tub(name, r, h, band): return group(name, [lathe("t", [(0, 0), (r * .96, 0), (r, .006), (r, h * .8), (r * .94, h * .82), (r * .94, h * .84), (r * 1.02, h * .84), (r * 1.02, h * .99), (r * .98, h), (0, h)], white, 40), wrap(r * 1.004, h * .12, h * .7, -80, 80, band), wrap(r * 1.008, h * .2, h * .36, -40, 30, paper)])
TUB = [tub("t1", .042, .12, cob), tub("t2", .036, .1, amb), tub("t3", .046, .13, red)]
teal, sand = plastic("teal", (.03, .3, .3), .5), plastic("sand", (.72, .55, .33), .5)
def carton(name, wd, h, d, col, style):
    y = -d / 2 - .0006; o = [slab(-wd / 2, -d / 2, 0, wd / 2, d / 2, h, paper if style else col, .0015)]
    def patch(x0, z0, x1, z1, m, k=0): o.append(mesh("p", [(x0, y - k, z0), (x1, y - k, z0), (x1, y - k, z1), (x0, y - k, z1)], [(0, 1, 2, 3)], m, 0))
    if style == 1: patch(-wd / 2, 0, wd / 2, h * .34, col)
    elif style == 2: patch(-wd / 2, 0, -wd * .22, h, col)
    else: patch(-wd * .4, h * .42, wd * .4, h * .86, paper)
    for k in range(3): patch(-wd * .16 if style == 2 else -wd * .34, h * (.52 + .1 * k), wd * (.36 - .1 * k), h * (.55 + .1 * k), black if k == 2 else grey, .0006)
    return group(name, o)
CAR = [carton(f"k{i}", *q) for i, q in enumerate([(.13, .055, .07, cob, 1), (.11, .07, .06, amb, 2), (.09, .1, .05, teal, 1), (.14, .045, .08, red, 2), (.1, .085, .06, cob, 0), (.12, .06, .07, sand, 0), (.085, .12, .05, amb, 1), (.13, .05, .07, teal, 2)])]
WCAR = [.13, .11, .09, .14, .1, .12, .085, .13]; HCAR = [.055, .07, .1, .045, .085, .06, .12, .05]

# ---------- The wall of shelves
SX0, SX1, SY0, LEV = -3.3, 3.3, 1.96, [.94, 1.3, 1.66, 2.02, 2.38]; SEC = 1.1
box(SX0, BK - .03, .9, SX1, BK - .001, 2.78, cream)
for i in range(7): slab(SX0 + i * SEC - .015, SY0, .9, SX0 + i * SEC + .015, BK, 2.78, oak, .004)
for z in LEV + [2.76]: slab(SX0 - .015, SY0, z - .025, SX1 + .015, BK, z, oak, .004)
for i in range(6):
    x = SX0 + i * SEC; slab(x + .006, SY0 - .08, .1, x + SEC / 2 - .004, BK, .9, cob if i % 2 else oak, .006); slab(x + SEC / 2 + .004, SY0 - .08, .1, x + SEC - .006, BK, .9, cob if i % 2 else oak, .006)
    for d in (-.05, .05): rod((x + SEC / 2 + d, SY0 - .1, .62), (x + SEC / 2 + d, SY0 - .1, .78), .006, brass)
slab(SX0 - .02, SY0 - .1, .9, SX1 + .02, BK, .94, stone, .005); strip = emit("strip", (1, .86, .68), 3); STRIPS = []
for z in LEV[1:] + [2.76]:
    box(SX0 + .02, SY0 + .012, z - .031, SX1 - .02, SY0 + .024, z - .025, strip); STRIPS.append(lamp((0, SY0 + .05, z - .034), (0, SY0 + .13, z - 1), SEC * 6, 9, (1, .84, .66), .03))
KINDS = [["C", "K", "A", "A", "T", "C"], ["K", "A", "C", "K", "A", "K"], ["A", "T", "K", "C", "K", "A"], ["K", "C", "A", "K", "C", "T"], ["A", "A", "C", "A", "K", "C"]]
for j, z in enumerate(LEV):
    for i in range(6):
        x0, x1, k = SX0 + i * SEC + .04, SX0 + (i + 1) * SEC - .04, KINDS[j][i]
        if k == "K":
            x = x0
            while x < x1 - .09:
                q = rnd.randrange(8); wd, h = WCAR[q], HCAR[q]
                if x + wd > x1: break
                for v in range(rnd.randint(1, max(1, int(.29 / h)))): put(CAR[q], (x + wd / 2 + rnd.uniform(-.002, .002), SY0 + .075 + rnd.uniform(-.004, .004), z + v * h), rnd.uniform(-1.5, 1.5))
                x += wd + rnd.uniform(.006, .02)
        else:
            q = rnd.choice({"A": AMB, "C": COB, "T": TUB}[k]); m = 10; gap = (x1 - x0) / m; full = rnd.randint(7, 10)
            for row in (1, 0):
                for t in range(m):
                    if row == 0 and t >= full: continue
                    put(q, (x0 + gap * (t + .5), SY0 + .06 + row * .115, z), rnd.uniform(-9, 9))
        # Shelf edge tickets: porcelain, an amber one for "sell first", and one deep red
        for t in range(3): x = SX0 + (i + (t + .5) / 3) * SEC; tone = red if (i, j, t) == (2, 1, 1) else amb if (i, j, t) in ((2, 2, 0), (3, 1, 2), (1, 2, 1), (3, 2, 1)) else paper; box(x - .03, SY0 - .003, z - .0235, x + .03, SY0 - .0002, z - .0015, tone)

# ---------- On the counter: the two old show globes, tray, till
def globe(g, x, y, k=1.0):
    p = [(0, 0), (.075, 0), (.085, .008), (.05, .03), (.03, .06), (.036, .085), (.075, .12), (.118, .18), (.128, .235), (.108, .3), (.06, .36), (.032, .4), (.028, .47), (.042, .485), (.042, .492), (.022, .492), (.024, .4), (.05, .355), (.1, .295), (.12, .235), (.11, .183), (.07, .128), (0, .1)]; top = [(0, .488), (.024, .488), (.026, .51), (.014, .525), (.03, .56), (.032, .585), (.018, .615), (0, .625)]
    fill = [(0, .104), (.069, .131), (.1085, .185), (.118, .235), (.1, .29), (0, .29)]
    for q, m in ((p, clear), (top, clear), (fill, g)): o = lathe("globe", [(r * k, z * k) for r, z in q], m, 96); o.location = (x, y, CH)
globe(gcob, -2.2, .3, 1.12); globe(gamb, 2.28, .27, 1.12); globe(gamb, -1.82, .4, .78)
TX, TY = -.72, .27
tray = [slab(-.13, -.09, 0, .13, .09, .006, cob, .004), slab(-.13, -.09, 0, -.123, .09, .02, cob, .002), slab(.123, -.09, 0, .13, .09, .02, cob, .002), slab(-.13, .083, 0, .13, .09, .02, cob, .002), slab(-.13, -.09, 0, .13, -.083, .013, cob, .002), slab(-.077, -.083, 0, -.072, .083, .016, cob, .002)]; put(group("tray", tray), (TX, TY, CH), 9)
pill = lathe("pill", [(0, 0), (.0042, 0), (.005, .0008), (.005, .0032), (.0042, .004), (0, .0044)], white, 28).data; bpy.data.objects.remove(bpy.data.objects["pill"]); cs, sn = math.cos(R(9)), math.sin(R(9))
def drop(u, v, z, tilt=6): o = bpy.data.objects.new("p", pill); bpy.context.collection.objects.link(o); o.location = (TX + u * cs - v * sn, TY + u * sn + v * cs, CH + z); o.rotation_euler = (R(rnd.uniform(-tilt, tilt)), R(rnd.uniform(-tilt, tilt)), rnd.uniform(0, 6))
for i in range(6):
    for j in range(5): drop(-.114 + j * .0085 * .98, -.066 + i * .0125, .0062, 1)  # counted in fives in the side channel
seen = []
while len(seen) < 88:
    u, v = rnd.gauss(.035, .036), rnd.gauss(.012, .03)
    if -.066 < u < .117 and -.075 < v < .077 and all((u - p) ** 2 + (v - q) ** 2 > .0001 for p, q in seen): seen.append((u, v)); drop(u, v, .0062, 3)
for i in range(26): drop(rnd.gauss(.045, .014), rnd.gauss(.018, .012), .0108 + rnd.uniform(0, .002), 16)
sp = group("spat", [mesh("blade", [(-.011, -.1, .001), (.011, -.1, .001), (.009, .02, .003), (-.009, .02, .003)], [(0, 1, 2, 3)], steel, 0), slab(-.008, .02, 0, .008, .12, .009, oak, .003)]); put(sp, (TX + .2, TY - .015, CH + .001), 24)
def vial(x, y, k, cap=True, turn=0):
    r, h = .0165 * k, .062 * k; o = [lathe("v", [(0, 0), (r, 0), (r, h), (r * .9, h), (r * .9, .003), (0, .003)], gvial, 40), wrap(r * 1.01, h * .16, h * .74, -100, 100, paper), wrap(r * 1.02, h * .56, h * .7, -70, 70, cob), *[wrap(r * 1.02, h * (.22 + .09 * i), h * (.245 + .09 * i), -46, 34 - 14 * i, grey, 8) for i in range(3)]]
    if cap: o.append(lathe("c", [(0, h), (r * 1.18, h - .004), (r * 1.18, h + .013), (r * 1.08, h + .016), (0, h + .016)], white, 40))
    put(group("vial", o), (x, y, CH), turn)
vial(TX - .2, TY + .08, 1.35, True, -14); vial(TX - .255, TY + .02, 1.1, True, 10); vial(TX + .27, TY + .12, 1.35, False, 6); vial(TX + .19, TY + .16, 1.35, True, -8)
for x, y, q, tn in ((TX - .36, TY + .12, AMB[0], 8), (TX - .45, TY + .05, COB[1], -12), (TX + .42, TY + .17, COB[0], 4), (TX + .52, TY + .12, AMB[2], -6)): put(q, (x, y, CH), tn)
sheet_ = [slab(-.074, -.105, 0, .074, .105, .0012, paper, .0004)] + [box(-.06, .075 - i * .016, .0012, .05 - (i * 7 % 5) * .012, .078 - i * .016, .0016, grey) for i in range(9)] + [box(-.06, .088, .0012, .06, .097, .0016, cob)]; put(group("rx", sheet_), (TX + .03, TY - .19, CH), -5)
# Till: a tablet on a stand, a printer with a slip, a drawer pulled open to the staff side
DX, DY = 1.55, .14; DW, DD, DH = .42, .4, .1
for q in ((DX - .23, DY - .02, CH, DX + .23, DY + .4, CH + .008), (DX - .23, DY - .02, CH + .112, DX + .23, DY + .4, CH + .124), (DX - .23, DY - .02, CH, DX - .218, DY + .4, CH + .12), (DX + .218, DY - .02, CH, DX + .23, DY + .4, CH + .12), (DX - .23, DY - .02, CH, DX + .23, DY - .008, CH + .12)): slab(*q, black, .003)
OUT = DY + .4 + .285; z0 = CH + .012; y0 = OUT - DD
slab(DX - .21, y0, z0, DX + .21, OUT, z0 + .006, black, .002); slab(DX - .225, OUT, z0 - .006, DX + .225, OUT + .014, z0 + .096, black, .004)
for x in (DX - .21, DX + .204): slab(x, y0, z0, x + .006, OUT, z0 + .075, black, .002)
for y in (y0, OUT - .115): slab(DX - .21, y, z0, DX + .21, y + .005, z0 + .062, black, .002)
for i in range(1, 4): slab(DX - .21 + i * .105 - .002, y0, z0, DX - .21 + i * .105 + .002, OUT - .115, z0 + .062, black, .001)
for i in range(1, 5): slab(DX - .21 + i * .084 - .002, OUT - .115, z0, DX - .21 + i * .084 + .002, OUT, z0 + .05, black, .001)
NOTES = [plastic(f"n{i}", c, .8) for i, c in enumerate([(.42, .13, .16), (.12, .3, .2), (.5, .3, .1), (.16, .24, .42)])]
for i, m in enumerate(NOTES):  # plain coloured paper, one slot nearly empty: the missing GHS 35
    x = DX - .1575 + i * .105
    for k in range((46, 30, 2, 38)[i]): t = rnd.uniform(-1.6, 1.6); o = box(-.036, -.074, 0, .036, .074, .00045, m); o.location = (x + rnd.uniform(-.004, .004), y0 + .13 + rnd.uniform(-.006, .006), z0 + .0065 + k * .0007); o.rotation_euler = (R(rnd.uniform(-.5, .5)), 0, R(t))
    if i != 2: rod((x, y0 + .02, z0 + .058), (x, y0 + .13, z0 + .012 + (46, 30, 2, 38)[i] * .0007), .003, steel); slab(x - .012, y0 + .12, z0 + .009 + (46, 30, 2, 38)[i] * .0007, x + .012, y0 + .15, z0 + .014 + (46, 30, 2, 38)[i] * .0007, steel, .002)
coin = [lathe(f"coin{i}", [(0, 0), (r, 0), (r, .0018), (r * .88, .0018), (r * .86, .0014), (0, .0014)], m, 36).data for i, (r, m) in enumerate(((.0125, brass), (.0115, steel), (.014, steel)))]
for i in range(3): bpy.data.objects.remove(bpy.data.objects[f"coin{i}"])
for i in range(5):
    for k in range((34, 26, 40, 8, 30)[i]): o = bpy.data.objects.new("coin", coin[i % 3]); bpy.context.collection.objects.link(o); o.location = (DX - .168 + i * .084 + rnd.uniform(-.024, .024), OUT - .057 + rnd.uniform(-.036, .036), z0 + .007 + k * .0006); o.rotation_euler = (R(rnd.uniform(-14, 14)), R(rnd.uniform(-14, 14)), rnd.uniform(0, 6))
screen = emit("screen", (.86, .9, .98), 1.0); ui = emit("ui", (.02, .1, .6), 1.4); uia = emit("uia", (.75, .28, .03), 1.2)
def display(at, turn, tilt, wd, h, rows, base=True):
    """A lit screen: a head bar, rows, one button. No words, so nothing can be misread."""
    hold = bpy.data.objects.new("display", None); bpy.context.collection.objects.link(hold); P = [slab(-wd / 2 - .008, 0, -.008, wd / 2 + .008, .012, h + .008, black, .004), box(-wd / 2, -.0008, 0, wd / 2, 0, h, screen), box(-wd / 2, -.0014, h * .88, wd / 2, -.0008, h, ui), box(wd * .1, -.0014, h * .06, wd * .45, -.0008, h * .17, uia)] + [box(-wd * .45, -.0014, h * (.76 - .11 * i), wd * (.2 - .07 * (i % 3)), -.0008, h * (.79 - .11 * i), black) for i in range(rows)] + [box(wd * .3, -.0014, h * (.76 - .11 * i), wd * .45, -.0008, h * (.79 - .11 * i), ui) for i in range(rows)]
    for o in P: o.parent = hold
    hold.location = at; hold.rotation_euler = (R(tilt), 0, R(turn)); return P
display((DX + .02, DY + .16, CH + .19), 180, -18, .26, .175, 5); rod((DX + .02, DY + .13, CH + .124), (DX + .02, DY + .15, CH + .22), .012, steel); slab(DX - .06, DY + .06, CH + .124, DX + .1, DY + .2, CH + .13, steel, .003)
slab(DX - .47, DY + .06, CH, DX - .33, DY + .25, CH + .13, white, .012); slip = mesh("slip", [(x, .012 * math.sin(k * .35), k * .012) for k in range(13) for x in (-.038, .038)], [(k * 2, k * 2 + 1, k * 2 + 3, k * 2 + 2) for k in range(12)], paper, 60); slip.location = (DX - .4, DY + .19, CH + .125)
put(asset("clipboard"), (.55, .27, CH + .002), 78)

# ---------- The lab bench
BX0, BX1, BY0, BH = 4.75, 8.3, 1.62, .92
slab(BX0, BY0, BH - .04, BX1, BK, BH, white, .008); box(BX0 + .02, BY0 + .05, .1, BX1, BK, BH - .04, cream); box(BX0 + .05, BY0 + .1, 0, BX1, BK, .1, black)
for i in range(6): x = BX0 + .05 + i * .59; slab(x, BY0 + .03, .12, x + .57, BY0 + .055, BH - .06, cob if i in (1, 4) else white, .005); rod((x + .2, BY0 + .012, .78), (x + .37, BY0 + .012, .78), .006, steel)
for z in (1.62, 2.0): slab(BX0 + .1, BK - .24, z, BX1 - .1, BK, z + .025, oak, .004)
for i in range(30): x = BX0 + .2 + i * .105; put(rnd.choice(AMB + COB + TUB), (x, BK - .12, 1.645), rnd.uniform(-8, 8)); (i % 3) and put(CAR[i % 8], (x, BK - .12, 2.025), rnd.uniform(-2, 2))
RX, RY = 5.86, 1.82  # the tube rack
for z in (.012, .05): 
    for y in (-.066, .06): slab(RX - .17, RY + y, BH + z, RX + .17, RY + y + .006, BH + z + .012, white, .002)
slab(RX - .175, RY - .07, BH, RX + .175, RY + .07, BH + .006, white, .002)
for x in (-.175, .169): slab(RX + x, RY - .07, BH, RX + x + .006, RY + .07, BH + .07, white, .002)
top_ = slab(RX - .175, RY - .07, BH + .064, RX + .175, RY + .07, BH + .069, white, .002)
CAPS = [plastic("cp", (.2, .05, .38)), plastic("cr", (.55, .02, .02)), plastic("cy", (.75, .5, .05)), plastic("cb", (.05, .2, .6))]
def tube(m): return group("tube", [lathe("g", [(0, 0), (.004, .0006), (.0062, .004), (.0066, .008), (.0066, .1), (.0057, .1), (.0057, .008), (0, .002)], clear, 28), lathe("f", [(0, .0022), (.0055, .008), (.0055, .052), (0, .052)], blood, 28), lathe("s", [(0, .0521), (.0055, .0521), (.0055, .068), (0, .068)], mat("serum", (.75, .5, .16), .2, 0), 28), lathe("c", [(0, .096), (.0085, .096), (.0085, .116), (.0075, .119), (0, .119)], m, 32), wrap(.0069, .03, .078, -95, 95, paper, 12), *[wrap(.007, .036 + .0032 * k, .0376 + .0032 * k + .0008 * (k % 3), -40, 40, black, 6) for k in range(9)]])
TUBES = [tube(m) for m in CAPS]
for i in range(8):
    for j in range(3):
        if (i, j) not in ((6, 0), (7, 0), (3, 1)): put(TUBES[(i // 2 + j) % 4], (RX - .147 + i * .042, RY - .044 + j * .044, BH + .007), rnd.uniform(-20, 20))
mic = put(asset("vintage_microscope"), (6.42, 1.86, BH), 200)
AX = 7.2; slab(AX - .3, 1.72, BH, AX + .3, 2.24, BH + .46, white, .035); slab(AX - .3, 1.705, BH + .02, AX + .3, 1.75, BH + .12, cob, .01); slab(AX - .25, 1.7, BH + .16, AX - .02, 1.73, BH + .2, black, .006); display((AX + .15, 1.71, BH + .2), 0, -12, .2, .17, 4); bar = box(0, 0, 0, .06, .002, .012, emit("bar", (.05, .5, .3), 2)); bar.location = (AX - .21, 1.697, BH + .174)
CF = 5.3; lathe("spin", [(0, 0), (.15, 0), (.16, .02), (.165, .16), (.14, .2), (.05, .215), (0, .215)], white, 80).location = (CF, 1.98, BH); lathe("lid", [(0, .2155), (.09, .211), (.09, .214), (0, .219)], glass("smoke", (.25, .3, .35)), 64).location = (CF, 1.98, BH); lathe("ring", [(.1655, .05), (.168, .05), (.168, .07), (.1655, .07)], cob, 80).location = (CF, 1.98, BH)
put(asset("chemistry_set"), (4.98, 1.9, BH), 15, .8)
LAB = [lamp((x, .9, H - .05), (x, .95, 0), 1.3, 34, (.93, .97, 1), .35) for x in (5.6, 7.2)]
for x in (5.6, 7.2): box(x - .65, .72, H - .03, x + .65, 1.08, H - .005, emit("panel", (.93, .97, 1), 3))

# ---------- Lamps over the counter, plants, stool, a slow fan
shade = [lathe("shade", [(0, .16), (.03, .16), (.05, .14), (.12, .06), (.15, 0), (.147, 0), (.117, .058), (.045, .134), (0, .15)], brass, 64), lathe("bulb", [(0, -.012), (.03, -.004), (.045, .03), (.03, .07), (0, .085)], opal, 32)]; PC = group("pendant", shade); PEND, PL = [], []
for x in (-1.6, 0, 1.6):
    PEND.append(put(PC, (x, .3, 2.2))); rod((x, .3, 2.35), (x, .3, H), .004, black); d = bpy.data.lights.new("pl", "SPOT"); d.color = (1, .66, .36); d.shadow_soft_size = .05; d.spot_size = R(125); d.spot_blend = .7; o = bpy.data.objects.new("pl", d); o.location = (x, .3, 2.17); bpy.context.collection.objects.link(o); PL.append(d)
put(asset("potted_plant_01"), (-3.75, -1.2, 0), 30, 1.0); put(asset("potted_plant_02"), (-3.95, .1, WZ0), 10, .8); put(asset("potted_plant_04"), (3.55, 2.0, 0), 0, 1.0); put(asset("wooden_stool_01"), (-.3, -1.35, 0), 25)
FAN = put(asset("ceiling_fan"), (0, -1.9, H), 0); FILL = lamp((1.5, -5.1, 1.8), (1.5, 1, 1.1), 9, 60, (1, .97, .93), 3)

# ---------- Across the street: painted shopfronts and a garden wall, so the openings look onto a town and not a bare horizon
paint = [mat(f"paint{i}", c, .8) for i, c in enumerate([(.72, .62, .42), (.09, .2, .5), (.78, .76, .7), (.6, .27, .08), (.2, .4, .34)])]; tar, dark = mat("tar", (.1, .095, .09), .9), mat("dark", (.02, .025, .03), .35)
box(-60, -12.5, -.099, 70, -7.5, -.09, tar)
for i in range(13):
    x0 = -32 + i * 5.2; h = 3.3 + .5 * ((i * 7) % 3); m = paint[i % 5]; box(x0, -20, -.1, x0 + 5.1, -15, h, m); box(x0 - .05, -15.05, h - .02, x0 + 5.15, -14.7, h + .14, paint[2]); box(x0, -15.02, -.1, x0 + 5.1, -14.98, .55, paint[(i + 2) % 5])
    box(x0 + .5, -15.03, 0, x0 + 1.5, -14.96, 2.15, dark); box(x0 + 2.0, -15.03, .95, x0 + 4.6, -14.96, 2.15, dark); mesh("awning", [(x0 + .3, -15, 2.75), (x0 + 4.8, -15, 2.75), (x0 + 4.8, -13.7, 2.3), (x0 + .3, -13.7, 2.3)], [(0, 1, 2, 3)], paint[(i + 3) % 5])
    for k in range(4): box(x0 + 2.0 + .65 * k, -14.97, .95, x0 + 2.04 + .65 * k, -14.94, 2.15, paint[2])
box(-15.2, -14, -.1, -15, 14, 1.9, paint[2]); box(-15.25, -14, 1.9, -14.95, 14, 2.0, paint[3])
for i in range(9): put(asset("potted_plant_01"), (-13.6 + rnd.uniform(-.4, .4), -11 + i * 2.6, -.1), 40 * i, 2.6 + .5 * (i % 3))
for i in range(6): put(asset("potted_plant_01"), (-14 + i * 6.1, -13.9, -.1), 70 * i, 1.9)

# ---------- Camera: at, aim, lens, f-stop, hour. One line through the shop.
STOPS = [
    dict(at=(-2.75, -3.1, 1.6), aim=(-.35, .9, 1.32), lens=27, stop=5.6, hour=0.0, tall=((-2.7, -2.75, 1.55), (-1.3, .8, 1.62), 24)),
    dict(at=(-1.15, .35, 1.62), aim=(-.42, 2.0, 1.49), lens=36, stop=2.8, hour=.2, tall=((-.95, .15, 1.6), (-.5, 2.0, 1.66), 27)),
    dict(at=(-1.02, -.36, 1.3), aim=(-.68, .32, .975), lens=40, stop=3.6, hour=.38, tall=((-.9, -.4, 1.4), (-.7, .3, 1.1), 30)),
    dict(at=(5.45, .72, 1.36), aim=(6.0, 1.85, 1.05), lens=34, stop=3.2, hour=.56, tall=((5.6, .6, 1.4), (5.95, 1.82, 1.2), 27)),
    dict(at=(1.28, 1.68, 1.66), aim=(1.57, .62, .99), lens=38, stop=3.6, hour=.76, tall=((1.36, 1.72, 1.72), (1.56, .66, 1.1), 28)),
    dict(at=(2.7, -3.5, 1.62), aim=(-.1, 1.1, 1.36), lens=26, stop=5.6, hour=1.0, tall=((1.9, -3.4, 1.55), (.5, 1.1, 1.75), 23))]
# Between two stops the way bends through these points, so it goes round the counter, not through it.
VIA = [[(-2.0, -1.4, 1.68)], [(-1.25, -.15, 1.5)], [(-.2, -1.15, 1.45), (2.6, -1.1, 1.5), (4.5, -.3, 1.45)], [(4.6, -.05, 1.5), (3.6, .35, 1.6), (3.0, 1.15, 1.68), (2.1, 1.55, 1.7)], [(2.2, 1.45, 1.82), (3.15, .75, 1.85), (3.3, -1.0, 1.75)]]
def path(i, u):
    """Point u of the way along move i, at an even pace on a curve through its points."""
    P = [Vector(STOPS[i]["at"])] + [Vector(v) for v in VIA[i]] + [Vector(STOPS[i + 1]["at"])]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; pts = []
    for k in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[k - 1:k + 3]
        for j in range(24): t = j / 24; pts.append(.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    pts.append(P[-2]); d = [0]
    for p, q in zip(pts, pts[1:]): d.append(d[-1] + (q - p).length)
    g = u * d[-1]; k = next((k for k in range(len(d) - 1) if d[k + 1] >= g), len(d) - 2); return pts[k].lerp(pts[k + 1], (g - d[k]) / max(1e-6, d[k + 1] - d[k]))
W_, H_ = map(int, a.size.split("x")); TALL = H_ > W_; cam = camera(30, 5); bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"; s.render.motion_blur_shutter = .45; cam.data.sensor_fit = "HORIZONTAL"; cam.data.clip_start = .02
if TALL:
    for X in STOPS: X["at"], X["aim"], X["lens"] = X["tall"]
def where(f): i, r = divmod(f, LOOP + MOVE); return (i, 0.0, r) if r < LOOP else (i, ease((r - LOOP + 1) / (MOVE + 1)), r - LOOP)
def shot(f):
    i, u, r = where(f); A = STOPS[i]
    if not u: at, aim = Vector(A["at"]), Vector(A["aim"]); g = 2 * math.pi * r / LOOP; right = (aim - at).cross(Vector((0, 0, 1))).normalized(); far = (aim - at).length; return at + right * math.sin(g) * .006 * far + Vector((0, 0, math.sin(g * 2) * .002 * far)), aim, A["lens"], A["stop"], A["hour"]
    B = STOPS[i + 1]; at = path(i, u); va, vb = Vector(A["aim"]) - Vector(A["at"]), Vector(B["aim"]) - Vector(B["at"])
    # Turn the head, not the target: directions are blended, so the view never swings through the lens.
    k = ease(min(1, u * 1.05)); dirn = va.normalized().slerp(vb.normalized(), k)
    if i in (2, 3): dirn = dirn.lerp((path(i, min(1, u + .2)) - at).normalized() if u < .8 else dirn, math.sin(math.pi * u) ** 2 * .5).normalized()
    return at, at + dirn * mix(va.length, vb.length, u), mix(A["lens"], B["lens"], u), mix(A["stop"], B["stop"], u), mix(A["hour"], B["hour"], u)
def set_frame(f):
    f = int(f); i, u, r = where(f); at, aim, lens, stop, hour = shot(f)
    cam.data.lens = lens; cam.data.shift_y = -.05 if TALL else 0; cam.data.shift_x = 0 if TALL else -.13; cam.animation_data_clear(); look(cam, at, aim); cam.data.dof.aperture_fstop = stop; cam.data.dof.focus_distance = (aim - at).length; s.render.use_motion_blur = u > 0
    if u:
        last = None
        for k, g in ((0, f - 1), (1, f), (2, f + 1)):
            p = shot(max(0, min(TOTAL - 1, g))); look(cam, p[0], p[1]); e = cam.rotation_euler.copy()
            if last: e.make_compatible(last); cam.rotation_euler = e
            last = e; cam.keyframe_insert("location", frame=k); cam.keyframe_insert("rotation_euler", frame=k)
        s.frame_set(1)
    # The hour: low gold through the window, high white noon, a last red line, then the lamps.
    dusk = ease((hour - .62) / .3); el = keys(hour, [(0, 15), (.2, 21), (.38, 27), (.56, 34), (.76, 11), (1, 2)]); az = keys(hour, [(0, 68), (.38, 60), (.76, 74), (1, 80)])
    sun.rotation_euler = (R(90 - el), 0, R(-az)); sun.data.energy = keys(hour, [(0, 6.5), (.38, 5.5), (.56, 5), (.76, 3.6), (.92, .2), (1, 0)]); sun.data.color = keys(hour, [(0, (1, .7, .42)), (.38, (1, .9, .76)), (.56, (1, .93, .84)), (.76, (1, .5, .22)), (1, (1, .4, .2))])
    blend.inputs[0].default_value = dusk; bg.inputs[1].default_value = mix(.9, .32, dusk); mp.inputs["Rotation"].default_value[2] = R(150); FILL.data.energy = mix(70, 5, dusk); FILL.data.color = mix((1, .97, .93), (.5, .62, 1), dusk)
    s.view_settings.exposure = keys(hour, [(0, .75), (.2, .9), (.38, .8), (.56, .55), (.76, .95), (1, 1.15)])
    on = ease((hour - .58) / .2); opal.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 14 * on
    for d in PL: d.energy = 48 * on
    for o in STRIPS: o.data.energy = mix(7, 12, dusk)
    for o in LAB: o.data.energy = mix(34, 14, dusk)
    lf = r if not u else 0; g = 2 * math.pi * lf / LOOP; FAN.rotation_euler = (0, 0, R(6 * (f % 60))); bar.scale = (.4 + 2.2 * (.5 - .5 * math.cos(g)), 1, 1)
    for k, o in enumerate(PEND): o.rotation_euler = (R(.5) * math.sin(g + k), 0, 0)
s.render.fps = 24
if a.shot == "stops": a.frames = ",".join(str(i * (LOOP + MOVE)) for i in map(int, a.frames.split(",")))
a.shot = ("t" if TALL else "w"); s.frame_set(1); render(a, lambda t: set_frame(round(t * (TOTAL - 1))), TOTAL)

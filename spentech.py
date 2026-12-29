"""Spentech's film: an architect's model of a town, in stone, plaster and brass, on a dark table. It stands on the Spentech mark: one disc cut into five slabs, one business on each. The last look, from above, is the logo.
python spentech.py --shot film --size 1280x720 --spp 40 --frames 0,1,2 --out out     (--shot stops takes stage numbers)
Same clock as the farm film: each stage rests for LOOP frames, then MOVE frames carry the camera on. Built in model units (the disc is 15 across its half), then shrunk by K so the lens sees a table-top object."""
from kit import *
import random
LOOP, MOVE, N, K = 60, 48, 7, .02; TOTAL = N * LOOP + (N - 1) * MOVE
a = args(); W, H = map(int, a.size.split("x")); TALL = H > W; rnd = random.Random(7); s = reset()

# ---------- Materials
def grain(m, scale, dark, amount, bump=.0):
    """Soft veins and a little relief, so stone is not one flat colour."""
    n, l = m.node_tree.nodes, m.node_tree.links; b = n["Principled BSDF"]; col = b.inputs["Base Color"].default_value[:]
    c, t, r, x = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeValToRGB"), n.new("ShaderNodeMix")
    t.inputs["Scale"].default_value = scale; t.inputs["Detail"].default_value = 9; t.inputs["Distortion"].default_value = .7; r.color_ramp.elements[0].position = .42; r.color_ramp.elements[1].position = .66
    x.data_type = "RGBA"; x.inputs[6].default_value = col; x.inputs[7].default_value = (*dark, 1); q = n.new("ShaderNodeMath"); q.operation = "MULTIPLY"; q.inputs[1].default_value = amount
    l.new(c.outputs["Object"], t.inputs["Vector"]); l.new(t.outputs[0], r.inputs[0]); l.new(r.outputs[0], q.inputs[0]); l.new(q.outputs[0], x.inputs[0]); l.new(x.outputs[2], b.inputs["Base Color"])
    if bump: u = n.new("ShaderNodeBump"); u.inputs["Strength"].default_value = bump; u.inputs["Distance"].default_value = .02; l.new(t.outputs[0], u.inputs["Height"]); l.new(u.outputs[0], b.inputs["Normal"])
    return m
STONE = grain(mat("stone", (.66, .59, .49), .38), .55, (.40, .32, .24), .55, .12)
PLASTER = grain(mat("plaster", (.84, .80, .73), .62), 2.2, (.70, .65, .57), .4, .08)
BRASS = mat("brass", (.83, .56, .27), .2, 1.0); BRONZE = mat("bronze", (.20, .13, .08), .32, 1.0)
WOOD = grain(mat("wood", (.16, .085, .045), .42), 1.4, (.06, .03, .016), .8, .1)
LACQUER = mat("lacquer", (.006, .006, .008), .07); TABLE = mat("table", (.012, .012, .014), .3); PORCELAIN = mat("porcelain", (.90, .86, .79), .16, Coat_Weight=.6)
LEAF = [grain(mat("leaf", c, .8), 6, d, .6, .5) for c, d in (((.24, .27, .17), (.12, .15, .08)), ((.33, .33, .21), (.18, .19, .11)))]; WATER = mat("water", (.02, .06, .065), .03)
def lit(name, color):
    m = mat(name, (0, 0, 0), .5); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (*color, 1); return b.inputs["Emission Strength"], m
GLOW = [lit(f"glow{i}", (1, .50, .19)) for i in range(6)]; G = lambda i: GLOW[i][1]  # one switch for each slab, and one for the town between

# ---------- Building blocks
def B(x0, y0, z0, x1, y1, z1, m, r=.035):
    o = box(min(x0, x1), min(y0, y1), z0, max(x0, x1), max(y0, y1), z1, m)
    if r: w = o.modifiers.new("edge", "BEVEL"); w.width = r; w.segments = 3; w.harden_normals = True; soft(o, 40)
    return o
def rod(x, y, z0, z1, r, m): o = lathe("rod", [(0, z0), (r, z0), (r, z1), (0, z1)], m, 24); o.location = (x, y, 0); return o
def ball(x, y, z, r, m, tall=1.0):
    o = lathe("ball", [(r * math.sin(math.pi * i / 20), -r * tall * math.cos(math.pi * i / 20)) for i in range(21)], m, 40); o.location = (x, y, z); return o
def tree(x, y, h=1.5, r=.5):
    rod(x, y, 0, h, .035, BRASS); o = ball(x, y, h, r, rnd.choice(LEAF), rnd.uniform(.9, 1.25)); d = bpy.data.textures.new("d", "CLOUDS"); d.noise_scale = .28; k = o.modifiers.new("d", "DISPLACE"); k.texture = d; k.strength = .08
def egg(x, y, z, r, m):
    pts = [(r * math.sin(t) * (1 - .17 * -math.cos(t)), r * 1.32 * -math.cos(t)) for t in (math.pi * i / 40 for i in range(41))]; o = lathe("egg", pts, m, 96); o.location = (x, y, z + r * 1.32); return o
def place(build, x, y, turn=0):
    old = set(bpy.data.objects); build(); e = bpy.data.objects.new(build.__name__, None); s.collection.objects.link(e)
    for o in set(bpy.data.objects) - old - {e}:
        if not o.parent: o.parent = e
    e.location = (x, y, 0); e.rotation_euler[2] = R(turn); return e
def windows(x0, x1, y, z0, z1, n, g, gap=.1, dark=.0):
    """A band of lit panes set back behind brass uprights, on the side that faces the reader."""
    w = (x1 - x0) / n
    for i in range(n):
        B(x0 + i * w + gap / 2, y + .1, z0, x0 + (i + 1) * w - gap / 2, y + .16, z1, BRONZE if rnd.random() < dark else G(g), 0)
        if i: B(x0 + i * w - .025, y - .02, z0, x0 + i * w + .025, y + .12, z1, BRASS, 0)

# ---------- The five businesses. Each is built facing the reader (towards -y).
def shop():
    B(-3.6, -1.5, 0, 3.6, 1.5, .16, WOOD); B(-3.4, -.6, .16, 3.4, 1.4, 2.0, PLASTER); B(-3.5, -1.35, 2.0, 3.5, 1.45, 2.2, PLASTER); B(-2.5, -.5, 2.2, 3.2, 1.3, 3.7, PLASTER); B(-2.7, -.8, 3.7, 3.4, 1.4, 3.84, BRONZE)
    B(-3.1, -.72, .3, 3.1, -.6, 1.85, G(0), 0)
    for z in (.62, 1.0, 1.38):  # shelves, with stock on them
        B(-3.1, -.98, z, 3.1, -.74, z + .035, WOOD, 0); x = -3.0
        while x < 2.85:
            w, h = rnd.uniform(.12, .26), rnd.uniform(.12, .27)
            if rnd.random() < .86: B(x, -.95, z + .035, x + w, -.77, z + .035 + h, rnd.choice((PORCELAIN, WOOD, BRASS, STONE, PLASTER)), .012)
            x += w + .035
    for i in range(9): B(-3.2 + i * .8 - .025, -1.16, .16, -3.2 + i * .8 + .025, -1.08, 2.0, BRASS, 0)
    for i in range(30): B(-3.4 + i * .234, -1.95, 1.93, -3.4 + i * .234 + .05, -1.3, 2.0, BRASS, 0)
    windows(-2.2, 2.9, -.62, 2.6, 3.4, 7, 0, dark=.2)
    for x, y, h in ((-4.6, -.8, .5), (-4.6, -.2, .34), (-4.15, -.55, .42)): B(x, y, 0, x + .42, y + .42, h, WOOD)
def home():
    B(-5.2, -1.7, 0, 4.4, 1.9, .14, STONE); B(-3.0, -.7, .14, 3.6, 1.6, 1.4, PLASTER); B(-4.2, -1.3, 1.4, 2.6, 1.6, 1.56, PLASTER); B(-3.9, -.9, 1.56, 2.2, 1.5, 2.8, PLASTER); B(-4.2, -1.3, 2.8, 2.6, 1.7, 2.96, PLASTER)
    B(-.6, -.5, 2.96, 3.0, 1.5, 4.2, WOOD); B(-.9, -.9, 4.2, 3.3, 1.7, 4.34, PLASTER); B(3.0, -.3, .14, 3.7, 1.7, 5.0, STONE)
    windows(-2.7, 2.8, -.86, .22, 1.3, 8, 1); windows(-3.7, 2.0, -1.06, 1.64, 2.7, 9, 1, dark=.15); windows(-.4, 2.8, -.66, 3.1, 4.05, 6, 1)
    B(-5.0, -1.5, .14, -3.5, .9, .17, WATER, 0); B(-5.08, -1.58, .12, -3.42, -1.5, .2, BRASS, 0); B(-5.08, .9, .12, -3.42, .98, .2, BRASS, 0)
    for x in (-3.9, -1.2, 1.5): rod(x, -1.15, .14, 1.4, .035, BRASS)
def gate():
    B(-2.6, -1.9, 0, 2.6, 1.9, .1, STONE); B(.5, -.7, .1, 1.9, .9, 3.9, PLASTER); B(.38, -.82, 3.9, 2.02, 1.02, 5.0, G(2), 0); B(.2, -1.0, 5.0, 2.2, 1.2, 5.16, BRASS)
    for x in (.36, .9, 1.46, 2.0): B(x, -.86, 3.9, x + .05, -.8, 5.0, BRASS, 0)
    for y in (-.3, .3, .9): B(.33, y, 3.9, .39, y + .05, 5.0, BRASS, 0); B(2.0, y, 3.9, 2.06, y + .05, 5.0, BRASS, 0)
    windows(.75, 1.65, -.86, .3, 1.5, 2, 2); B(-2.5, -1.2, 2.3, 1.2, 1.1, 2.46, BRONZE); B(-2.35, -1.0, 2.27, .4, .9, 2.3, G(2), 0); rod(-2.3, -.9, 0, 2.3, .05, BRASS); rod(-2.3, .8, 0, 2.3, .05, BRASS)
    B(.18, -1.5, .1, .42, -1.26, .95, BRONZE); o = B(-2.4, -1.42, 0, .3, -1.34, .08, BRASS, .01); o.location = (.3 - 1.35 * math.cos(R(24)), -1.38, .78 + 1.35 * math.sin(R(24))); o.rotation_euler[1] = R(24)
def fuel():
    B(-4.4, -1.9, 0, 4.4, 1.8, .1, STONE); B(-3.6, -1.7, 2.7, 2.6, 1.3, 3.0, PLASTER, .1); B(-3.4, -1.5, 2.66, 2.4, 1.1, 2.7, G(3), 0); B(-3.62, -1.72, 2.8, 2.62, -1.68, 2.88, BRASS, 0)
    for x in (-2.2, 1.0):
        rod(x, .3, .1, 2.7, .13, BRASS); B(x - .75, -1.0, .1, x + .75, -.2, .2, WOOD)
        B(x - .32, -.82, .2, x + .32, -.38, 1.55, PORCELAIN, .08); B(x - .22, -.835, 1.05, x + .22, -.81, 1.38, G(3), 0); B(x + .34, -.72, .8, x + .42, -.5, 1.2, BRASS, .02)
        c = bpy.data.curves.new("hose", "CURVE"); c.dimensions = "3D"; c.bevel_depth = .026; p = c.splines.new("BEZIER"); p.bezier_points.add(2)
        for q, v in zip(p.bezier_points, ((x + .38, -.72, 1.1), (x + .62, -.86, .42), (x + .33, -.62, 1.46))): q.co = v; q.handle_left_type = q.handle_right_type = "AUTO"
        o = bpy.data.objects.new("hose", c); c.materials.append(BRONZE); s.collection.objects.link(o)
    B(2.9, -.9, .1, 4.3, 1.5, 1.7, PLASTER); B(2.8, -1.1, 1.7, 4.4, 1.6, 1.84, BRONZE); windows(3.0, 4.2, -1.06, .3, 1.5, 3, 3); B(-4.2, -1.6, .1, -3.95, -1.35, 3.9, BRASS); B(-4.24, -1.64, 2.7, -3.91, -1.31, 3.7, G(3), 0)
def farm():
    B(-5.4, -1.6, 0, 5.2, 2.6, .08, STONE)
    for x0, x1, y0, y1 in ((-4.8, 2.6, -.9, .7), (-3.4, 3.6, 1.2, 2.4)):
        B(x0, y0, .08, x1, y1, .6, PLASTER); B(x0 + .1, y0 + .14, .6, x1 - .1, y1 - .14, 1.3, G(4), 0); n = int((x1 - x0) / .22); ym, z = (y0 + y1) / 2, 1.3
        for i in range(n + 1): B(x0 + i * (x1 - x0) / n - .025, y0 + .02, .6, x0 + i * (x1 - x0) / n + .025, y0 + .1, 1.3, BRASS if i % 4 == 0 else WOOD, 0)
        for e, t in ((y0 - .3, z - .05), (y1 + .3, z - .05)): mesh("roof", [(x0 - .25, e, t), (x1 + .25, e, t), (x1 + .25, ym, z + .75), (x0 - .25, ym, z + .75), (x0 - .25, e, t + .07), (x1 + .25, e, t + .07), (x1 + .25, ym, z + .82), (x0 - .25, ym, z + .82)], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], BRONZE, 0)
        B(x0 - .1, ym - .12, z + .78, x1 + .1, ym + .12, z + .9, BRASS)
    for x in (3.5, 4.5): lathe("silo", [(0, .5), (.12, .5), (.42, 1.1), (.42, 2.5), (.1, 2.9), (0, 2.9)], BRASS, 64).location = (x, -.2, 0); [rod(x + .3 * math.cos(q), -.2 + .3 * math.sin(q), .08, 1.1, .025, BRONZE) for q in (0, 1.57, 3.14, 4.71)]
    for i, x in enumerate((-3.6, -2.75, -1.9)): B(x - .3, -1.75, .08, x + .3, -1.2, .2, WOOD); egg(x, -1.47, .2, .25, PORCELAIN if i != 1 else BRASS)

# ---------- The mark: one disc, five slabs. Two are cut short, and black lacquer shows where they stop.
SLAB = [(9.88, 15, -99, 99), (3.66, 8.78, -99, -2.4), (-2.56, 2.56, -99, 99), (-8.78, -3.66, 2.4, 99), (-15, -9.88, -99, 99)]
for y0, y1, l, r in SLAB:
    half = lambda y: math.sqrt(max(0, 225 - y * y)); ys = [y0 + (y1 - y0) * i / 60 for i in range(61)]
    ring = [(min(r, half(y)), y) for y in ys] + [(max(l, -half(y)), y) for y in reversed(ys)]; pts = [p for i, p in enumerate(ring) if math.dist(p, ring[i - 1]) > 1e-4]; n = len(pts)
    o = mesh("slab", [(x, y, -1.3) for x, y in pts] + [(x, y, 0) for x, y in pts], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], STONE, 35); w = o.modifiers.new("edge", "BEVEL"); w.width = .07; w.segments = 3; w.angle_limit = R(50)
lathe("base", [(0, -1.32), (15.5, -1.32), (15.55, -1.36), (15.55, -2.1), (0, -2.1)], LACQUER, 256); lathe("rim", [(15.56, -1.5), (15.62, -1.5), (15.62, -1.62), (15.56, -1.62)], BRASS, 256); plane(900, TABLE, (0, 0, -2.1))

place(shop, 0, 11.9, 180); place(home, -8.4, 6.2, 180); place(gate, -11.6, 0, -90); place(fuel, 8.4, -6.2, 0); place(farm, -2.0, -12.2, 0)
# The town between them: plain houses, most of them asleep.
for x, w, d, h, y in ((-6.6, 2.0, 2.6, 1.7, .2), (-4.1, 1.7, 3.0, 2.6, 0), (-1.8, 2.2, 2.4, 1.5, .4), (1.1, 1.8, 3.0, 3.3, 0), (3.5, 2.0, 2.6, 2.1, -.2), (6.1, 2.2, 3.0, 1.6, .1), (8.8, 1.7, 2.6, 2.8, 0), (11.2, 2.0, 2.2, 1.7, .2)):
    B(x - w / 2, y - d / 2, 0, x + w / 2, y + d / 2, h, PLASTER, .05); B(x - w / 2 - .08, y - d / 2 - .08, h, x + w / 2 + .08, y + d / 2 + .08, h + .1, rnd.choice((BRONZE, WOOD, PLASTER)))
    for z in [.45 + .8 * i for i in range(int((h - .3) / .8))]:
        for q in (-.28, .28):
            for f in (-1, 1): B(x + q * w - .16, y + f * d / 2 - .02, z, x + q * w + .16, y + f * d / 2 + .02, z + .48, G(5) if rnd.random() < .5 else BRONZE, 0)
for x, y, h, r in ((-6.0, 10.9, 1.6, .55), (-7.4, 10.7, 1.2, .42), (5.4, 11.2, 1.7, .6), (6.9, 10.7, 1.2, .45), (-2.0, 14.0, 1.1, .4), (2.6, 14.1, 1.3, .42), (-3.1, 5.0, 1.8, .6), (-3.4, 7.6, 1.3, .45), (-13.4, 4.9, 1.3, .42), (-9.0, 1.7, 1.3, .42), (-8.6, -1.6, 1.7, .55), (13.3, 1.2, 1.5, .5), (13.4, -1.2, 1.1, .4), (13.2, -4.6, 1.4, .45), (3.3, -4.4, 1.5, .5), (3.2, -8.0, 1.1, .4), (6.4, -11.2, .8, .34), (-8.6, -10.8, 1.5, .5)): tree(x, y, h, r)

# ---------- Shrink to a table-top object, then light it like one.
root = bpy.data.objects.new("root", None); s.collection.objects.link(root)
for o in list(bpy.data.objects):
    if o is not root and not o.parent: o.parent = root
root.scale = (K,) * 3; w = bpy.data.worlds.new("dark"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.010, .012, .018, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1
P = lambda ang, r, z: Vector((r * math.cos(R(ang)), r * math.sin(R(ang)), z)) * K
lamp((0, 0, 1.3), (0, 0, 0), .9, 6, (.86, .92, 1)).visible_glossy = False; KEY = lamp((1, 0, .5), (0, 0, 0), .35, 7, (1, .80, .58)); RIM = lamp((1, 0, .5), (0, 0, 0), .7, 9, (.80, .89, 1), .25)

# ---------- The camera walks round the table. (angle, distance, height), aim, lens, f-stop, how far the subject stands right of the words, light on each slab
STOPS = [((222, 60, 22), (0, 0, .6), 62, 4.0, 9.5, (1, 1, 1, 1, 1, .8)),
         ((110, 34, 6.2), (0, 11.4, 1.7), 60, 3.2, 3.6, (1.4, .5, .4, .4, .4, .5)),
         ((128, 37, 7.6), (-8.4, 6.6, 1.9), 60, 3.2, 3.6, (.5, 1.4, .5, .4, .4, .5)),
         ((206, 34, 6.0), (-11.6, 0, 2.4), 60, 3.2, 3.4, (.4, .5, 1.5, .4, .4, .5)),
         ((314, 34, 7.4), (8.4, -6.4, 1.6), 58, 3.2, 3.8, (.4, .4, .4, 1.4, .5, .5)),
         ((252, 35, 6.4), (-1.4, -12.2, 1.1), 60, 3.2, 3.8, (.4, .4, .4, .5, 1.4, .5)),
         ((270, .4, 92), (0, 0, 0), 62, 5.6, 12.5, (1.5, 1.5, 1.5, 1.5, 1.5, 1.2))]
cam = camera(); cam.data.clip_end = 100
def pose_at(f):
    i, k = divmod(f, LOOP + MOVE); u = max(0, k - LOOP + 1) / (MOVE + 1) if k >= LOOP else 0; e = u * u * u * (u * (6 * u - 15) + 10); p, q = STOPS[i], STOPS[min(i + 1, N - 1)]
    breath = (1 - math.cos(2 * math.pi * k / LOOP)) / 2 if k < LOOP else 0  # there and back once in each rest, so the loop has no join
    (A0, r0, z0), (A1, r1, z1) = p[0], q[0]; ang, r, z = mix(A0, A1, e) + 1.6 * breath, mix(r0, r1, e), mix(z0, z1, e); hop = math.sin(math.pi * e) * min(1, abs(A1 - A0) / 70) if u else 0; r += 7 * hop; z += 5 * hop
    at, aim = P(ang, r, z), Vector(mix(p[1], q[1], e)) * K; lens, stop, shift = (mix(p[j], q[j], e) for j in (2, 3, 4)); fwd = (aim - at).normalized(); right = Vector((-math.sin(R(ang)), math.cos(R(ang)), 0))
    frame(a, cam, at, aim, right * -shift * K, mix(1.0 if i < 6 else 1.75, 1.0 if i < 5 else 1.75, e), lens * (.86 if TALL else 1), .16); top = mix(i == 6, i >= 5, e); cam.data.dof.focus_distance = (aim - at).length; cam.data.dof.aperture_fstop = stop
    look(KEY, P(ang - 58 + 7 * breath, 40 + 30 * top, 24 - 8 * top), aim); look(RIM, P(ang + 158, 46 + 30 * top, 22 - 8 * top), aim)
    KEY.data.energy = 7 + 14 * top; RIM.data.energy = 9 + 12 * top
    for j, (g, _) in enumerate(GLOW): g.default_value = 2.7 * mix(p[5][j], q[5][j], e)
s.render.fps = 24
if a.shot == "stops": a.frames = ",".join(str(int(i) * (LOOP + MOVE)) for i in a.frames.split(","))
a.shot = "t" if TALL else "w"; render(a, lambda t: pose_at(int(round(t * (TOTAL - 1)))), TOTAL)

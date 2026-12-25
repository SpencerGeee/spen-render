"""Spenstate hero: plot 15. Pegs, footings, walls, then a lit home at dusk. 1 unit = 1 m. The plot is 22.9 by 31.7 (75 by 104 ft); the street runs along y < 0."""
import random
from kit import *

a = args(); s = reset(); s.view_settings.exposure = .3; s.view_settings.look = "AgX - High Contrast"; rnd = random.Random(15)
bg = sky("qwantani_dusk_2_puresky", "4k", .8, 200, (.42, .58, 1.25))

plaster, conc, deck, stone = skin(pbr("white_plaster_02", .5, "1k", None, None, .35), (.86, .84, .8)), pbr("concrete_floor_02", .3, "2k", (.8, .8, .82)), pbr("wood_floor_deck", .5, "2k", (.75, .55, .42)), pbr("large_square_pattern_01", .28, "1k", (.75, .73, .72))
earth, road, lawn = pbr("dirt_floor", .16, "2k", (.62, .27, .16)), pbr("asphalt_02", .2, "2k", (.6, .6, .66)), pbr("sparse_grass", .2, "2k", (.42, .72, .3))
block, slat, trim, pink = pbr("concrete_layers_02", .8, "1k", (.8, .78, .76)), pbr("wood_cabinet_worn_long", .6, "1k", (.8, .46, .28)), mat("frame", (.02, .02, .025), .35, .6), mat("pink", (0, 0, 0), .5, 0, Emission_Color=(1, .004, .2, 1), Emission_Strength=3.2)
pane = mat("pane", (.92, .97, 1), 0, 0, Transmission_Weight=1.0, IOR=1.02, Coat_Weight=1.0, Coat_Roughness=0); warm = mat("warm", (0, 0, 0), .5, 0, Emission_Color=(1, .62, .3, 1), Emission_Strength=9); inner = mat("inner", (.72, .58, .45), .8)
water = mat("water", (.7, .95, 1), .015, 0, Transmission_Weight=1.0, IOR=1.33); n, l = water.node_tree.nodes, water.node_tree.links; w, bu = n.new("ShaderNodeTexNoise"), n.new("ShaderNodeBump"); w.inputs["Scale"].default_value = 2.2; bu.inputs["Strength"].default_value = .12; l.new(w.outputs[0], bu.inputs["Height"]); l.new(bu.outputs[0], n["Principled BSDF"].inputs["Normal"])

# Each thing is built between two moments of the film. rise = grows from its base.
PARTS = []
def at_(t0, t1, *obs):
    for o in obs: PARTS.append((o, t0, t1, o.scale.copy()))
    return obs[0]
def b(t0, t1, *x): return at_(t0, t1, box(*x))

W, D = 22.9, 31.7
plane(500, lawn, (0, 0, -.12)); box(-120, -9.5, -.1, 120, -2.6, -.02, road); box(-120, -2.6, -.1, 120, -1.7, .1, conc); box(-120, -10.4, -.1, 120, -9.5, .1, conc); box(0, 0, -.1, W, D, 0, earth)
white = mat("line", (.85, .85, .82), .6)
for i in range(-14, 16): box(i * 5, -6.1, -.02, i * 5 + 2.4, -5.97, -.012, white)
# Survey pillars and the pink edge.
for x in (0, W):
    for y in (0, D): box(x - .17, y - .17, 0, x + .17, y + .17, .75, conc); box(x - .19, y - .19, .75, x + .19, y + .19, .83, pink)
for q in ((0, -.05, W, .05), (0, D - .05, W, D + .05), (-.05, 0, .05, D), (W - .05, 0, W + .05, D)): box(q[0], q[1], .015, q[2], q[3], .07, pink)

# Footings and slab.
b(.24, .3, 3.2, 8.8, 0, 19.7, 22.2, .3, conc)
cols = [(3.6, 9.2), (9, 9.2), (14.4, 9.2), (19.3, 9.2), (3.6, 15.4), (19.3, 15.4), (3.6, 21.8), (9, 21.8), (14.4, 21.8), (19.3, 21.8)]
rust = mat("rust", (.22, .07, .03), .8, .5)
rebar = []
for x, y in cols:
    for dx in (-.1, .1):
        for dy in (-.1, .1): rebar.append(box(x + dx - .012, y + dy - .012, .3, x + dx + .012, y + dy + .012, 1.5, rust))
at_(.28, .34, *rebar)
# Raw block walls, floor slab, upper walls. The finished skin closes over them.
RAW = [(3.4, 8.95, .3, 8.6, 9.2, 3.4), (3.4, 9, .3, 3.62, 22, 3.4), (3.4, 21.8, .3, 19.5, 22, 3.4), (19.28, 9, .3, 19.5, 22, 3.4), (12.4, 14.5, .3, 19.4, 14.7, 3.4)]
UP = [(6.6, 7.1, 3.75, 19.7, 7.3, 4.15), (6.6, 7.1, 6.55, 19.7, 7.3, 7), (6.6, 7.1, 3.75, 6.82, 20, 7), (19.48, 7.1, 3.75, 19.7, 20, 7), (6.6, 19.8, 3.75, 19.7, 20, 7), (12.7, 7.09, 4.2, 13.5, 7.3, 6.5)]
for i, q in enumerate(RAW): b(.44 + i * .012, .52 + i * .012, *q, block)
b(.53, .56, 3, 7, 3.4, 20, 22.4, 3.75, conc)
for i, q in enumerate(UP): b(.56 + i * .008, .64 + i * .008, *q, block)
b(.65, .69, 6, 6.2, 7, 20.4, 20.8, 7.32, conc)
# Scaffold, gone once the walls are plastered.
pole = mat("pole", (.5, .5, .52), .35, 1); sc = []
for x in (6, 9, 12, 15, 18, 20.4): sc += [box(x - .03, 5.6, 0, x + .03, 5.66, 7.6, pole), box(x - .03, 6.6, 0, x + .03, 6.66, 7.6, pole)]
for z in (2, 4, 6): sc += [box(5.8, 5.6, z, 20.6, 5.66, z + .06, pole), box(5.8, 6.6, z, 20.6, 6.66, z + .06, pole), box(5.8, 5.7, z + .08, 20.6, 6.55, z + .13, deck)]
SCAFF = [(o, .52, .72) for o in sc]

# Finish: plaster skins, timber screen, glass, lit rooms, roof edge.
F = .72
e = .03
for i, (x0, y0, z0, x1, y1, z1) in enumerate(RAW[:4] + UP): b(F + i * .004, F + .05 + i * .004, x0 - e, y0 - e, z0, x1 + e, y1 + e, z1 + .002, plaster)
b(F, F + .05, 2.9, 6.9, 3.38, 20.1, 22.5, 3.78, plaster); b(F, F + .05, 5.9, 6.1, 6.98, 20.5, 20.9, 7.36, plaster)
b(F, F + .04, 2.9, 6.6, .3, 20.1, 9, .36, stone)
for i in range(26): b(.78 + i * .001, .82 + i * .001, 3.5 + i * .2, 8.72, .36, 3.6 + i * .2, 8.86, 3.38, slat)
def window(x0, x1, y, z0, z1, k, t0=.77):
    b(t0, t0 + .03, x0, y - .01, z0, x1, y + .01, z1, pane)
    for i in range(k + 1): x = x0 + (x1 - x0) * i / k; b(t0, t0 + .03, x - .03, y - .05, z0, x + .03, y + .05, z1, trim)
    for z in (z0, z1 - .06): b(t0, t0 + .03, x0, y - .05, z, x1, y + .05, z + .06, trim)
window(8.75, 19.2, 9.05, .36, 3.38, 5); window(6.85, 12.7, 7.2, 4.15, 6.55, 3); window(13.5, 19.45, 7.2, 4.15, 6.55, 3)
b(.75, .78, 8.7, 14.4, .36, 19.2, 14.5, 3.38, inner); b(.75, .78, 6.9, 12, 3.76, 19.4, 12.1, 6.98, inner); b(.75, .78, 8.7, 9.2, .36, 19.2, 14.4, .4, deck)
GLOW = [b(.8, .81, x, y, z, x + 1.3, y + .12, z + .03, warm) for x, y, z in [(9.5, 11, 3.34), (12.4, 11, 3.34), (15.4, 11, 3.34), (17.6, 12.6, 3.34), (8, 9.4, 6.94), (10.6, 9.4, 6.94), (14.6, 9.4, 6.94), (17.2, 9.4, 6.94)]]
GLOW += [b(.8, .81, 6.4 + i * 2.6, 6.75, 3.36, 6.5 + i * 2.6, 6.85, 3.38, warm) for i in range(6)] + [b(.8, .81, 3, 8.68, .37, 8.6, 8.71, .4, warm)]

# Pool, deck, steps, compound wall, water tank.
P = .8
b(P, P + .03, 7, 1.6, 0, 20, 6.6, .3, stone); pool = [b(P, P + .03, 8.2, 2.3, .302, 17.6, 5.3, .304, mat("tile", (.05, .3, .4), .3)), b(P, P + .03, 8.2, 2.3, .33, 17.6, 5.3, .335, water)]
for q in ((8.05, 2.15, 17.75, 2.3), (8.05, 5.3, 17.75, 5.45), (8.05, 2.3, 8.2, 5.3), (17.6, 2.3, 17.75, 5.3)): b(P, P + .03, q[0], q[1], .3, q[2], q[3], .38, stone)
b(P, P + .04, .3, 22.6, 0, W - .3, 22.8, 2.4, plaster); b(P, P + .04, .15, .6, 0, .35, 22.8, 2.4, plaster); b(P, P + .04, W - .35, .6, 0, W - .15, 22.8, 2.4, plaster)
b(P, P + .03, 2.6, .2, 0, 6, 9, .06, stone)
tank = lathe("tank", [(0, 0), (.75, 0), (.78, .1), (.78, 1.25), (.6, 1.5), (.25, 1.6), (.25, 1.7), (0, 1.7)], mat("poly", (.03, .03, .035), .45), 64); tank.location = (18.6, 18.5, 7.34); at_(.76, .79, tank)

# Furniture, trees, grass. Real scans.
sofa, table = asset("modern_arm_chair_01"), asset("outdoor_table_chair_set_01")
for x, r_ in ((10.5, 200), (12.2, 160), (15.8, 190), (17.2, 170)): at_(.8, .81, put(sofa, (x, 11.8, .4), r_, 1))
at_(.82, .84, put(table, (18.8, 4, .3), 30, 1))
trees = [asset("island_tree_01"), asset("island_tree_02"), asset("jacaranda_tree")]
at_(.82, .88, put(trees[0], (1.7, 4.2, 0), 40, .85), put(trees[1], (21.3, 9, 0), 10, .8))
for _ in range(34):
    x, y = rnd.uniform(-70, 95), rnd.uniform(36, 95); put(rnd.choice(trees), (x, y, -.12), rnd.uniform(0, 360), rnd.uniform(.9, 1.5))
for x, y in ((-7, 7), (-10, 16), (30, 13), (33, 24), (-6, 26), (29, 4)): put(rnd.choice(trees), (x, y, -.1), rnd.uniform(0, 360), rnd.uniform(.8, 1.2))
grass = asset("grass_medium_01")
def tuft(x, y, t0=None):
    o = put(grass, (x, y, -.03), rnd.uniform(0, 360), rnd.uniform(.7, 1.3))
    if t0: at_(t0, t0 + .05, o)
for _ in range(1800): x, y = rnd.uniform(-16, 40), rnd.uniform(-1.6, 34); (tuft(x, y) if not (-.3 < x < W + .3 and -.3 < y < D + .3) else None)
for _ in range(150): tuft(rnd.uniform(.5, 2.4), rnd.uniform(.3, 20), .82); tuft(rnd.uniform(20.3, 22.4), rnd.uniform(.3, 20), .82); tuft(rnd.uniform(6.2, W - .5), rnd.uniform(.2, 1.4), .82)

# A palm: ringed trunk, arching fronds, every leaflet its own blade.
bark, leaf = pbr("concrete_layers_02", .9, "1k", (.5, .4, .32)), mat("leaf", (.035, .1, .02), .4, 0, Subsurface_Weight=.15)
def palm(h, seed):
    q = random.Random(seed); c = bpy.data.collections.new("palm"); bend = lambda z: .5 * (z / h) ** 2
    v, f = [], []; N = 60
    for i in range(N + 1):
        z = h * i / N; r = .2 - .07 * i / N + (.018 if i % 2 else 0) + .1 * max(0, 1 - i / 5)
        v += [(bend(z) + r * math.cos(k * R(30)), r * math.sin(k * R(30)), z) for k in range(12)]
    f = [(i * 12 + k, i * 12 + (k + 1) % 12, (i + 1) * 12 + (k + 1) % 12, (i + 1) * 12 + k) for i in range(N) for k in range(12)]; obs = [mesh("trunk", v, f, bark)]; v, f = [], []
    for k in range(26):
        yaw, up, L = q.uniform(0, 360), R(q.uniform(-25, 72)), q.uniform(2.5, 3.3); d = Vector((math.cos(R(yaw)), math.sin(R(yaw)), 0)); sd = Vector((-d.y, d.x, 0)); p = Vector((bend(h), 0, h)); pts = []
        for i in range(41): g = up - R(88) * (i / 40) ** 1.4; pts.append(p.copy()); p += (d * math.cos(g) + Vector((0, 0, math.sin(g)))) * L / 40
        for i in range(3, 41):
            t = i / 40; ln = .72 * math.sin(math.pi * min(1, t * .86 + .1)) + .06; fw = (pts[min(40, i + 1)] - pts[i - 1]).normalized()
            for sgn in (-1, 1):
                tip = pts[i] + (sd * sgn + fw * .75 + Vector((0, 0, -.45 - .3 * q.random()))).normalized() * ln; m_ = (pts[i] + tip) / 2 + Vector((0, 0, .05)); j = len(v); v += [pts[i] - fw * .016, pts[i] + fw * .016, m_ + fw * .02, m_ - fw * .02, tip]; f += [(j, j + 1, j + 2, j + 3), (j + 3, j + 2, j + 4)]
        for i in range(40): j = len(v); v += [pts[i] - sd * .014, pts[i] + sd * .014, pts[i + 1] + sd * .012, pts[i + 1] - sd * .012]; f.append((j, j + 1, j + 2, j + 3))
    me = bpy.data.meshes.new("crown"); me.from_pydata(v, [], f); me.materials.append(leaf); o = bpy.data.objects.new("crown", me); obs.append(o)
    for o in obs:
        for u in list(o.users_collection): u.objects.unlink(o)
        c.objects.link(o)
    return c
palms = [palm(7.5, 1), palm(9.5, 2), palm(6, 3)]
at_(.83, .89, put(palms[0], (6.6, 4.4, .05), 200), put(palms[2], (4.9, 6.4, .05), 80), put(palms[1], (21.4, 2.6, 0), 120))
for x, y, k, r_ in ((-9, 12, 1, 20), (27, 2, 0, 100), (-13, 9, 0, 60), (38, 7, 1, 10), (26, 30, 1, 210), (-3, 33, 1, 300)): put(palms[k], (x, y, 0), r_)

SHOWN = [o for o in GLOW]
lamps = [lamp((x, 10.5, 3.2), (x, 10.5, 0), 1.6, 150, (1, .66, .36)) for x in (10.4, 14, 17.6)] + [lamp((x, 9.4, 6.8), (x, 9.4, 0), 1.5, 120, (1, .66, .36)) for x in (9.6, 16.4)]
under = [lamp((x, 3.8, .31), (x, 3.8, 3), 1.6, 26, (.25, .85, 1)) for x in (10, 13, 16)]
sun = lamp((-60, -34, 13), (10, 12, 2), 9, 90000, (1, .55, .3))

for o in lamps + under + [sun]: o.visible_transmission = False
cam = camera(34, 8)
def pose(t):
    hero = a.shot == "still"; t = 1 if hero else t
    for o, t0, t1, sz in PARTS:
        k = ease((t - t0) / (t1 - t0)); o.hide_render = k <= 0; o.scale = (sz[0], sz[1], sz[2] * max(.001, k)) if o.type == "MESH" else sz * max(.001, k)
    for o, t0, t1 in SCAFF: o.hide_render = not t0 < t < t1
    dusk = ease((t - .3) / .6); on = ease((t - .84) / .08); bg.inputs[1].default_value = mix(1.0, .42, dusk); sun.data.energy = mix(110000, 16000, dusk)
    for i, o in enumerate(lamps): o.data.energy = (150 if i < 3 else 120) * on
    for o in under: o.data.energy = 26 * on
    warm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 9 * on
    at = Vector(keys(t, [(0, (-7, -17, 12)), (.35, (1, -13, 7.5)), (.7, (0, -12, 4.2)), (1, (1.5, -11.5, 2.3))])); aim = Vector(keys(t, [(0, (11, 13, 0)), (.35, (11, 13, .6)), (.7, (11.5, 12, 2.8)), (1, (12, 12, 3.3))])); f = (aim - at).normalized(); side = f.cross(Vector((0, 0, 1))).normalized() * -keys(t, [(0, 4), (1, 4.4)])
    frame(a, cam, at, aim, side, 1.3, 34, -.2); cam.data.dof.focus_distance = (aim - at).length
SHOTS = {
    "open": (1, (1.5, -11.5, 2.3), (12, 12, 3.3), 34, 8, -4.4),
    "how": (.12, (-9, -20, 15), (11, 14, 0), 34, 8, -4), "who": (1, (11, -24, 3.2), (11.5, 8, 3.4), 40, 8, -3), "website": (1, (16.5, -2.6, 2.2), (9.5, 10, 3.0), 26, 8, 0), "sales": (1, (17.4, 6.3, 2.0), (10.5, 12.5, 1.7), 26, 5, -.6),
    "connections": (1, (-26, -34, 24), (12, 14, 1), 38, 8, -7), "plans": (.5, (-9, -17, 11), (11.5, 13, 1.6), 36, 8, -4.6), "security": (1, (-2.6, -4.6, 1.1), (0, 0, .75), 50, 1.6, -1.1), "questions": (.05, (-3.2, -4.8, 1.3), (0, 0, .7), 48, 1.4, -1.2), "contact": (1, (21.2, -1.2, 1.5), (11, 9, 2.6), 28, 6, -1)}
if a.shot in SHOTS: still(a, pose, SHOTS)
render(a, pose, 48)

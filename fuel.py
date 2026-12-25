"""Spenfuel hero: two dyed fuels in a heavy sight glass on a wet forecourt. 1 unit = 10 cm."""
from kit import *

a = args(); s = reset(); s.view_settings.exposure = .1
sky("cobblestone_street_night", "2k", .3, 150, (.5, .38, .95)); vis = s.world.cycles_visibility; vis.camera = vis.transmission = False

# Wet ground: scanned asphalt, with puddles where a noise is high.
g = pbr("clean_asphalt", .09, "2k", (.42, .36, .5)); n, l = g.node_tree.nodes, g.node_tree.links; b = n["Principled BSDF"]
c, no, ra = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeValToRGB"); no.inputs["Scale"].default_value = .32; no.inputs["Detail"].default_value = 5; l.new(c.outputs["Object"], no.inputs["Vector"]); l.new(no.outputs[0], ra.inputs[0])
ra.color_ramp.elements[0].position, ra.color_ramp.elements[1].position = .44, .56
old = b.inputs["Roughness"].links[0].from_socket; m = n.new("ShaderNodeMix"); m.data_type = "FLOAT"; l.new(ra.outputs[0], m.inputs[0]); l.new(old, m.inputs[2]); m.inputs[3].default_value = .03; l.new(m.outputs[0], b.inputs["Roughness"])
nm = [x for x in n if x.type == "NORMAL_MAP"][0]; k = n.new("ShaderNodeMapRange"); l.new(ra.outputs[0], k.inputs[0]); k.inputs[3].default_value, k.inputs[4].default_value = 1.1, .04; l.new(k.outputs[0], nm.inputs[0])
plane(400, g)

# The glass: thick walls, solid rounded foot, flat polished rim.
RO, RI, H, FOOT = .62, .52, 1.9, .2
def bowl(r, z0, rad, steps=14): return [(r - rad + rad * math.sin(i / steps * math.pi / 2), z0 + rad - rad * math.cos(i / steps * math.pi / 2)) for i in range(steps + 1)]
glass = mat("glass", (1, 1, 1), 0.0, 0, Transmission_Weight=1.0, IOR=1.5)
lathe("glass", [(0, .004)] + bowl(RO, .004, .3) + [(RO, H - .03), (RO - .012, H - .006), (RO - .03, H), (RI + .03, H), (RI + .012, H - .006), (RI, H - .03)] + bowl(RI, FOOT, .24)[::-1] + [(0, FOOT)], glass, 256)

def fluid(name, color, density):
    m = mat(name, (1, 1, 1), 0, 0, Transmission_Weight=1.0, IOR=1.4); nt = m.node_tree; v = nt.nodes.new("ShaderNodeVolumeAbsorption"); v.inputs[0].default_value = (*color, 1); v.inputs[1].default_value = density
    nt.links.new(v.outputs[0], nt.nodes["Material Output"].inputs["Volume"]); return m
petrol, diesel = fluid("petrol", (.98, .07, .28), 2.6), fluid("diesel", (1, .8, .05), 1.7)
SEG, RINGS = 160, 26
wave = lambda x, y, p: .085 * math.sin(3.1 * x / RI + p) + .03 * math.sin(5 * y / RI - p)
def body(name, material, lo, hi):
    """Closed liquid between two surfaces, a hair inside the wall so the glass touches it."""
    r = RI + .0015; v, f = [], []; pt = lambda q, i: (q * math.cos(2 * math.pi * i / SEG), q * math.sin(2 * math.pi * i / SEG))
    def cap(z):
        s0 = len(v); v.append((0, 0, z(0, 0, 0)))
        for k in range(1, RINGS + 1):
            for i in range(SEG): x, y = pt(r * k / RINGS, i); v.append((x, y, z(x, y, k / RINGS)))
        for i in range(SEG):
            j = (i + 1) % SEG; f.append((s0, s0 + 1 + i, s0 + 1 + j))
            for k in range(RINGS - 1): p = s0 + 1 + k * SEG; f.append((p + i, p + SEG + i, p + SEG + j, p + j))
        return s0 + 1 + (RINGS - 1) * SEG
    A, B = cap(lo), cap(hi)
    for i in range(SEG): j = (i + 1) % SEG; f.append((A + i, B + i, B + j, A + j))
    return mesh(name, v, f, material, 60)
def floor_(x, y, q):
    d = q * RI; e = RI - .24; return FOOT + (0 if d <= e else .24 - math.sqrt(max(0, .24 ** 2 - (d - e) ** 2))) - .0015
liquids = []
def fill(level, phase):
    for o in liquids: bpy.data.meshes.remove(o.data)
    split = .2 + level * .46; men = lambda q: .022 * q ** 18
    mid = lambda x, y, q: split + wave(x, y, phase)
    liquids[:] = [body("diesel", diesel, floor_, mid), body("petrol", petrol, lambda x, y, q: mid(x, y, q) + .0008, lambda x, y, q: level + men(q) + .004 * math.sin(4 * x + phase * 2))]

# Etched dip marks on the front, and the level the books expect.
etch = mat("etch", (.95, .93, 1), .6, 0, Emission_Color=(.95, .93, 1, 1), Emission_Strength=.35)
def arc(z, span, h, m, r=RO + .0025):
    v = []; k = 24
    for i in range(k + 1): t = R(-90 + 24 - span * i / k); v += [(r * math.cos(t), r * math.sin(t), z), (r * math.cos(t), r * math.sin(t), z + h)]
    return mesh("arc", v, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(k)], m)
for i in range(29): arc(.36 + i * .05, 15 if i % 5 == 0 else 7, .006, etch)

# What should be there and is not: a striped band between the two levels.
stripe = mat("stripe", (.75, .5, 1), .5, 0, Emission_Color=(.62, .3, 1, 1), Emission_Strength=1.6); gap = [arc(1.45, 78, .008, stripe), arc(1.2, 78, .008, stripe)]
for o in gap: o.rotation_euler[2] = R(30)
P3 = lambda d, z: ((RO + .003) * math.cos(R(d)), (RO + .003) * math.sin(R(d)), z)
for i in range(15): d = -114 + i * 5.2; gap.append(mesh("arc", [P3(d, 1.212), P3(d + 1.5, 1.212), P3(d + 5.5, 1.446), P3(d + 4, 1.446)], [(0, 1, 2, 3)], stripe, 0))

# The station behind, far out of focus: a lit canopy and three pumps.
pump = sculta("pump", """body = box(4.2,3,9.5,z0=1) | bevel(vertical,0.5,segs=4) | bevel(top_rim,0.3,segs=3)
plinth = box(5,3.8,1,z0=0) | bevel(top_rim,0.12,segs=2)
face = box(3.4,0.14,2.3,at=(0,-1.54,8)) | bevel(vertical,0.05)
hose = tube([(2.2,-0.4,8.6),(3.1,-0.8,7),(3.2,-1,4),(2.7,-1.1,2.2),(2.3,-1.2,4.4),(2.25,-1.2,6)],r=0.16)
""", None)
white, dark, lit = mat("white", (.75, .72, .78), .3, 0, Coat_Weight=.6), mat("dark", (.02, .015, .03), .4), mat("lit", (1, 1, 1), .5, 0, Emission_Color=(.8, .9, 1, 1), Emission_Strength=5)
for o, m in ((pump["body"], white), (pump["plinth"], dark), (pump["face"], lit), (pump["hose"], dark)): o.data.materials.clear(); o.data.materials.append(m)
for i, x in enumerate((-30, -9, 34)):
    for o in pump.values(): c2 = o.copy() if i else o; (bpy.context.collection.objects.link(c2) if i else None); c2.location = (x, 92 + i * 4, 0); c2.scale = c2.scale * 1.35
def glow(col, power): return mat("glow", (0, 0, 0), .5, 0, Emission_Color=(*col, 1), Emission_Strength=power)
def bar(w, d, h, at, m): o = mesh("bar", [(x * w / 2 + at[0], y * d / 2 + at[1], z * h / 2 + at[2]) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, 0); return o
bar(110, 50, 3.4, (-4, 135, 21), white); bar(110, .4, 1.1, (-4, 109.6, 20.2), glow((1, .03, .2), 7)); bar(110, .4, .6, (-4, 109.5, 22), glow((1, .55, .03), 6))
for x in range(-52, 50, 13): bar(6, 20, .1, (x, 130, 19.2), glow((1, .9, .8), 12))
for x in (-40, 0, 40): bar(2, 2, 26, (x, 128, 13), white)
bar(5.4, 1.4, 24, (-47, 84, 13), dark)
for z, col in ((21, (1, .05, .22)), (15.6, (1, .55, .03)), (10.2, (.08, .35, 1))): bar(4.4, .3, 4, (-47, 83, z), glow(col, 4))
bar(900, 1, 260, (0, 330, 100), glow((.035, .008, .045), 1))
for x, y, z, col in ((-46, 120, 9, (1, .45, .1)), (-60, 150, 16, (1, .7, .3)), (62, 130, 12, (.15, .5, 1)), (75, 160, 22, (1, .2, .35)), (-30, 170, 7, (1, .1, .1)), (-24, 170, 7, (1, .1, .1)), (48, 180, 26, (1, .8, .5))):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.3, location=(x, y, z)); bpy.context.object.data.materials.append(glow(col, 26))

# Light through the glass: a soft glow behind, hidden lamps for the edges.
back = halo((0, 9, 2.2), (0, 0, 1), 4.6, (1, .74, .7), 2.4); back.visible_camera = False; back.visible_glossy = False
L0 = set(bpy.data.objects)
lamp((-4.5, 4, 4), (0, 0, .9), 2.2, 330, (.72, .8, 1), 5); lamp((4.2, 3.4, 3), (0, 0, .8), 1.6, 300, (1, .72, .42), 4); lamp((-3, -4.5, 5), (0, 0, 1), 1, 70, (1, .9, .95), 4); lamp((0, 3, .7), (0, 0, .8), 1.8, 60, (1, .95, .9), 1.2)

for o in set(bpy.data.objects) - L0: o.visible_transmission = False
cam = camera(58, .42)
def pose(t):
    fill(keys(t, [(0, 1.5), (.05, 1.5), (.15, .98), (.325, .98), (.4, 1.66), (.433, 1.66), (.6, 1.45), (.758, 1.45), (.825, 1.2), (1, 1.2)]), t * 7)
    ang = keys(t, [(0, 0), (1, 38)]); d = keys(t, [(0, 7.4), (.35, 5.4), (.8, 4.3), (1, 6.2)]); h = keys(t, [(0, 1.15), (.5, 1.5), (.82, 1.0), (1, 1.7)]); aim = keys(t, [(0, 1.06), (.8, .95), (1, 1.0)])
    at = (d * math.sin(R(ang)), -d * math.cos(R(ang)), h); shift = keys(t, [(0, -1.3), (.35, -1), (.8, -.8), (1, -1.1)])
    v = (Vector((0, 0, aim)) - Vector(at)).normalized(); look(back, Vector((0, 0, 1.3)) + v * 9, (0, 0, 1.1)); side = Vector((math.cos(R(ang)), math.sin(R(ang)), 0)) * shift; frame(a, cam, at, (0, 0, aim), side, 2.1, 58, keys(t, [(0, .3), (.1, -.12), (1, -.12)]))
    for o in gap: o.hide_render = t < .79; cam.data.dof.focus_distance = d - RO
if a.shot == "phone":  # The station phone leans beside the glass, showing its real screen.
    im = bpy.data.images.load(str(ROOT / "pics/phone.png")); H2 = 1.62; W2 = H2 * im.size[0] / im.size[1]
    ph = sculta("phone", f"shell = box({W2 + .07:.3f},0.09,{H2 + .07:.3f},z0=0) | bevel(sharp,0.035,segs=4)", mat("shell", (.02, .015, .025), .25, .9))["shell"]
    sm = mat("screen", (0, 0, 0), .06, 0, Emission_Strength=1.15, Coat_Weight=1.0); n2 = sm.node_tree; ti = n2.nodes.new("ShaderNodeTexImage"); ti.image = im; n2.links.new(ti.outputs[0], n2.nodes["Principled BSDF"].inputs["Emission Color"])
    sc = mesh("screen", [(-W2 / 2, -.0465, .035), (W2 / 2, -.0465, .035), (W2 / 2, -.0465, .035 + H2), (-W2 / 2, -.0465, .035 + H2)], [(0, 1, 2, 3)], sm, 0); uv = sc.data.uv_layers.new()
    for lp in sc.data.loops: q = sc.data.vertices[lp.vertex_index].co; uv.data[lp.index].uv = (q.x / W2 + .5, (q.z - .035) / H2)
    ph.rotation_mode = "XYZ"
    for o in (ph, sc): o.location = (-1.15, -.35, 0); o.rotation_euler = (R(-9), 0, R(14))
if a.shot == "cylinders":
    for o in list(bpy.data.objects):
        if o.name.startswith(("glass", "arc", "diesel", "petrol")): o.location.x += 500
    for id, x, y, k, r_ in (("small_lpg_tank", -.1, 0, 4.4, 20), ("small_lpg_tank", 2.3, 1.2, 4.4, 110), ("propane_tank", -2.3, 1.7, 4.4, 60), ("small_lpg_tank", 4.4, 3.2, 4.4, 200)): put(asset(id, "2k"), (x, y, 0), r_, k)
SHOTS = {  # moment, camera, aim, lens, f-stop, shift
    "how": (.02, (1.1, -4.6, 1.5), (0, -.5, 1.35), 75, .5, -.75), "losses": (.9, (-1.2, -3.8, 1.0), (0, -.6, .95), 70, .4, -.6), "questions": (.5, (.5, -2.9, 3.6), (0, 0, 1.0), 62, .5, -.8),
    "phone": (.1, (-.7, -6.2, 1.25), (-.55, 0, .9), 62, .55, -1.0), "cylinders": (.1, (-1.5, -13, 2.4), (.4, 0, 1.5), 52, .8, -1.9), "security": (.05, (1.6, -3.3, 2.5), (0, -.3, 1.62), 80, .45, -.7),
    "contact": (.05, (-2.6, -9.5, 1.0), (0, 0, 1.25), 60, .6, -1.9), "stations": (.1, (3.4, -8.6, 1.5), (0, 0, .95), 52, .7, 0), "prices": (.1, (-3.8, -7.2, 2.4), (.2, 0, .8), 50, .7, -.4)}
if a.shot in SHOTS:
    if a.shot in ("stations", "prices"):  # A row of glasses, one for each station, each with its own level.
        fixed = [o for o in bpy.data.objects if o.name.startswith(("glass", "arc"))]
        for x, y, lv in ((-3.2, 1.0, 1.15), (-1.6, .4, .8), (1.6, .5, 1.4), (3.2, 1.2, .66)):
            fill(lv, x); extra = list(liquids); liquids.clear()
            for o in fixed + extra: c2 = o.copy() if o in fixed else o; (bpy.context.collection.objects.link(c2) if o in fixed else None); c2.location = Vector(c2.location) + Vector((x, y, 0))
    if a.shot == "cylinders": fill = lambda *_: None
    still(a, pose, SHOTS)
render(a, pose, 48)

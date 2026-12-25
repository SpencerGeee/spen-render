"""Spenguard hero: a 24-hour watch. Each enamel hour is one hour on post; the dark one is nobody there. 1 unit = 1 cm. 00 at the top, clockwise."""
from kit import *

a = args(); s = reset(); s.view_settings.exposure = .25
bg = sky("studio_small_09", "2k", .34, 40, (.8, .82, 1))

steel = mat("steel", (.8, .78, .76), .2, 1, Anisotropic=.7); polish = mat("polish", (.86, .84, .82), .045, 1); rose = mat("rose", (.95, .62, .42), .08, 1)
SKY, EMBER = (.16, .46, .78), (.95, .115, .02)
def enamel(name, c): return mat(name, c, .12, 0, Coat_Weight=1.0, Coat_Roughness=.02, Emission_Color=(*c, 1), Emission_Strength=0)
day, night, gone = enamel("day", SKY), enamel("night", EMBER), mat("gone", (.012, .006, .005), .35, 0, Coat_Weight=.4)
lume = mat("lume", (.93, .9, .82), .3, 0, Emission_Color=(.7, .9, 1, 1), Emission_Strength=.25)

# Dial: cocoa lacquer with rays brushed out from the middle.
dial = mat("dial", (.055, .014, .007), .32, .55, Coat_Weight=.45, Coat_Roughness=.22); n, l = dial.node_tree.nodes, dial.node_tree.links; b = n["Principled BSDF"]
c, gr, no, bu = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeTexGradient"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeBump"); gr.gradient_type = "RADIAL"; no.inputs["Scale"].default_value = 900; no.noise_dimensions = "1D"
l.new(c.outputs["Object"], gr.inputs[0]); l.new(gr.outputs[1], no.inputs["W"]); l.new(no.outputs[0], bu.inputs["Height"]); bu.inputs["Strength"].default_value = .55; bu.inputs["Distance"].default_value = .03; l.new(bu.outputs[0], b.inputs["Normal"])

CASE = [(0, -.9), (1.95, -.9), (2.2, -.78), (2.32, -.55), (2.34, -.2), (2.3, .02)]
lathe("case", CASE + [(2.24, .1), (1.9, .1), (1.9, -.35), (0, -.35)], steel, 256)
lathe("bezel", [(1.88, .08), (2.25, .08), (2.24, .14), (2.02, .335), (1.96, .345), (1.9, .32), (1.88, .3), (1.88, .08)], polish, 256)
lathe("rehaut", [(1.875, .3), (1.8, -.02), (1.79, -.05)], mat("rehaut", (.05, .016, .01), .3, .6), 256)
lathe("dial", [(0, 0), (1.02, 0), (1.02, -.02), (1.8, -.02)], dial, 256)
lathe("ring in", [(1.005, -.02), (1.005, .022), (1.02, .03), (1.035, .022), (1.035, -.02)], rose, 256)
xt = mat("sapphire", (1, 1, 1), 0, 0, Transmission_Weight=1.0, IOR=1.0, Specular_IOR_Level=.1); xt.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = .0; xt.node_tree.nodes["Principled BSDF"].inputs["Coat Roughness"].default_value = 0
lathe("crystal", [(1.9 * i / 20, .30 + .13 * math.cos(math.pi / 2 * i / 20)) for i in range(21)], xt, 192)

pos = lambda h, r, z=0: (r * math.sin(h / 24 * 2 * math.pi), r * math.cos(h / 24 * 2 * math.pi), z)
def seg(h, r0, r1, z0, z1, m, gap=.03, e=.016):
    """One raised hour block with soft edges."""
    v, f, N = [], [], 14
    for (rr0, rr1, g, z) in ((r0, r1, gap, z0), (r0, r1, gap, z1 - e), (r0 + e * .4, r1 - e * .4, gap + e * .3, z1 - e * .3), (r0 + e, r1 - e, gap + e, z1)):
        A, B = h + g / rr1 * 24 / 6.283, h + 1 - g / rr1 * 24 / 6.283
        v += [pos(A + (B - A) * i / N, rr1, z) for i in range(N + 1)] + [pos(B + (A - B) * i / N, rr0, z) for i in range(N + 1)]
    M = 2 * N + 2
    for k in range(3): f += [(k * M + i, k * M + (i + 1) % M, (k + 1) * M + (i + 1) % M, (k + 1) * M + i) for i in range(M)]
    f += [(3 * M + i, 3 * M + i + 1, 3 * M + M - 2 - i, 3 * M + M - 1 - i) for i in range(N)]
    return mesh(f"hour{h}", v, f, m, 30)
hours = []
for h in range(24): seg(h, 1.07, 1.42, -.02, .03, polish, .012, .008); hours.append(seg(h, 1.09, 1.4, .0, .062, day if 6 <= h < 18 else night, .03))
font = bpy.data.fonts.load(str(ROOT / "fonts/CabinetGrotesk-Bold.ttf"))
def text(body, size, at, m, turn=0, depth=.006):
    d = bpy.data.curves.new("t", "FONT"); d.body = body; d.font = font; d.size = size; d.align_x = "CENTER"; d.align_y = "CENTER"; d.extrude = depth; d.bevel_depth = .0025; o = bpy.data.objects.new("t", d); bpy.context.collection.objects.link(o); o.location = at; o.rotation_euler[2] = turn; d.materials.append(m); return o
for h in range(0, 24, 2): text(f"{h:02d}", .215, pos(h, 1.575, -.012), lume, -h / 24 * 2 * math.pi + (math.pi if 6 < h < 18 else 0))
def ray(h, r0, r1, w, z, t, m):
    d, p = Vector(pos(h, 1)), Vector(pos(h + 6, 1)) * w / 2; q = [d * r0 - p, d * r1 - p, d * r1 + p, d * r0 + p]; return mesh("tick", [(*x.xy, z) for x in q] + [(*x.xy, z + t) for x in q], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, 0)
for i in range(96):
    if i % 8: ray(i / 4, 1.7, 1.785 if i % 4 == 0 else 1.745, .012, -.02, .006, polish)

# The logo at noon's side of the dial, applied in the two shift colours.
def logo(pts, m):
    d = bpy.data.curves.new("s", "CURVE"); d.dimensions = "2D"; d.fill_mode = "BOTH"; d.extrude = .012; d.bevel_depth = .004; p = d.splines.new("POLY"); p.points.add(len(pts) - 1); p.use_cyclic_u = True
    for q, (x, y) in zip(p.points, pts): q.co = ((x - 32) * .0082, (32 - y) * .0082, 0, 1)
    o = bpy.data.objects.new("s", d); bpy.context.collection.objects.link(o); d.materials.append(m); o.location = (0, .56, .014)
arc = lambda cx, cy, r, a0, a1: [(cx + r * math.cos(R(a0 + (a1 - a0) * i / 24)), cy + r * math.sin(R(a0 + (a1 - a0) * i / 24))) for i in range(25)]
top = [(56, 9)] + arc(23.375, 23.375, 14.375, -90, -270) + [(25.5, 37.75), (35.5, 26.25)] + arc(23.375, 23.375, 2.875, 90, 270) + [(48, 20.5)]
logo(top, day); logo([(64 - x, 64 - y) for x, y in top], night)

# Hands: skeleton hour hand that points at one of 24 hours, slim minute hand.
def hand(L, w, z, m, tail, fillm):
    o = mesh("hand", [(-w * .5, -tail, z), (w * .5, -tail, z), (w, L * .62, z), (0, L, z), (-w, L * .62, z), (0, -tail, z + .022), (0, L * .62, z + .034), (0, L * .995, z + .01)], [(0, 5, 6, 4), (5, 1, 2, 6), (6, 2, 3, 7), (4, 6, 7, 3), (0, 4, 3, 2, 1), (0, 1, 5)], m, 0)
    i = mesh("lume", [(-w * .3, L * .3, z + .031), (w * .3, L * .3, z + .031), (w * .55, L * .62, z + .036), (0, L * .84, z + .03), (-w * .55, L * .62, z + .036)], [(0, 1, 2, 3, 4)], fillm, 0); i.parent = o; return o
HH, MH = hand(1.04, .085, .1, polish, .3, lume), hand(1.36, .045, .15, polish, .36, lume)
lathe("hub", [(0, .215), (.05, .213), (.075, .2), (.085, .17), (.085, .02)], rose, 96)

# Lugs, crown and a cocoa leather strap that falls away on both sides.
lug = sculta("lug", """lug = box(0.5,1.5,0.62,at=(0,0,0)) | bevel(sharp,0.1,segs=4)
crown = cyl(0.36,0.42,segs=96,axis=x) | bevel(sharp,0.03,segs=3) | cut(cyl(0.03,0.6,segs=12,axis=x),at=[(0,0.37*cos(2*pi*i/36),0.37*sin(2*pi*i/36)) for i in range(36)])
""", polish, 25)
for i, (x, y) in enumerate(((1.28, 2.15), (-1.28, 2.15), (1.28, -2.15), (-1.28, -2.15))):
    o = lug["lug"] if i == 0 else lug["lug"].copy()
    if i: bpy.context.collection.objects.link(o)
    o.location = (x, y, -.42); o.rotation_euler = (R(-16 if y > 0 else 16), 0, 0); o.rotation_mode = "XYZ"
lug["crown"].location = (2.56, 0, -.36)
hide = pbr("brown_leather", .22, "2k", (.42, .26, .2)); hide.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = .15; thread = mat("thread", (.85, .3, .12), .8)
for side in (1, -1):
    path = [(2.02 + 7 * i / 60, -.42 - 1.9 * ease(i / 60 * 1.15) - .1 * i / 60) for i in range(61)]; v = []
    for y, z in path:
        w = 1.0 - .13 * min(1, (y - 2) / 5); v += [(-w, y * side, z - .12), (-w, y * side, z + .06), (-w * .93, y * side, z + .125), (0, y * side, z + .165), (w * .93, y * side, z + .125), (w, y * side, z + .06), (w, y * side, z - .12)]
    mesh("strap", v, [(k * 7 + i, k * 7 + (i + 1) % 7, (k + 1) * 7 + (i + 1) % 7, (k + 1) * 7 + i) for k in range(60) for i in range(7)] + [tuple(range(7))], hide, 50)
    for x in (-.86, .86):
        for k in range(2, 58, 2):
            (y, z), (y2, z2) = path[k], path[k + 1]; d = bpy.data.curves.new("st", "CURVE"); d.dimensions = "3D"; d.bevel_depth = .018; p = d.splines.new("POLY"); p.points.add(2); q = 1 - .13 * min(1, (y - 2) / 5)
            for i, (yy, zz) in enumerate(((y, z + .125), ((y + y2) / 2, (z + z2) / 2 + .15), (y2, z2 + .125))): p.points[i].co = (x * q, yy * side, zz, 1)
            o = bpy.data.objects.new("st", d); d.materials.append(thread); bpy.context.collection.objects.link(o)

table = pbr("wood_table_worn", .055, "2k", (.2, .11, .08)); plane(120, table, (0, 0, -2.6))
key = lamp((-7, 5, 9), (0, 0, 0), 4, 900, (.86, .93, 1), 9); rim = lamp((8, 3, 3.2), (0, 0, 0), 1.6, 420, (1, .62, .36), 9); top_ = lamp((0, 8, 7), (0, 0, 0), 7, 260, (1, 1, 1), .7); low = lamp((-5, -8, 2.5), (0, 0, 0), 3, 70, (.6, .75, 1), 1)

cam = camera(78, 1.2)
TIME = [(0, 5.2), (.14, 6), (.26, 6), (.3, 18), (.385, 18), (.435, 18.17), (.56, 18.17), (.6, 18.95), (.74, 18.95), (.78, 26), (.87, 26), (.93, 30), (1, 30)]
def lit(m, v): m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = v
def pose(t):
    h = keys(t, TIME); HH.rotation_euler[2] = -h / 24 * 2 * math.pi; MH.rotation_euler[2] = -(h % 1) * 2 * math.pi
    d = ease((h - 17) / 1.2) * (1 - ease((h - 28.5) / 1.5)); lit(night, .1 + 1.5 * d); lit(day, .12 * (1 - d) + .03); lit(lume, .15 + 1.6 * d)
    key.data.energy = mix(900, 210, d); rim.data.energy = mix(420, 640, d); top_.data.energy = mix(260, 70, d); bg.inputs[1].default_value = mix(.34, .07, d)
    miss = .41 <= t < .585; hours[18].data.materials[0] = gone if miss else night
    az = keys(t, [(0, -16), (.3, 6), (.5, 30), (.74, 22), (1, -12)]); el = keys(t, [(0, 47), (.3, 58), (.5, 36), (.74, 44), (1, 56)]); D = keys(t, [(0, 17.5), (.2, 14.5), (.5, 9.6), (.74, 11), (1, 16.5)])
    aim = Vector(keys(t, [(0, (0, 0, 0)), (.3, (0, 0, 0)), (.5, (-1.0, -.2, 0)), (.74, (-.6, 0, 0)), (1, (0, 0, 0))])); at = aim + D * Vector((math.sin(R(az)) * math.cos(R(el)), -math.cos(R(az)) * math.cos(R(el)), math.sin(R(el))))
    side = Vector((math.cos(R(az)), math.sin(R(az)), 0)) * keys(t, [(0, -1.75), (.5, -1.5), (1, -1.8)]); frame(a, cam, at, aim, side, 1.5, 78); cam.data.dof.focus_distance = D - .1
SHOTS = {
    "product": (.2, (5.5, -9.5, 7.5), (0, 0, 0), 75, 1.4, -1.6), "check-in": (.2, (3.6, -4.2, 3.6), (1.2, .1, 0), 85, 1.1, -.9), "control-room": (.5, (-4.8, -3.6, 3.0), (-1.2, -.1, 0), 90, 1.1, -.8), "payroll": (.95, (7.2, -4.4, 2.2), (1.6, 0, -.2), 85, 1.2, -1.2),
    "savings": (.2, (0, -.8, 17), (0, 0, 0), 75, 3, -2.2), "pricing": (.95, (-6, -10.5, 4.2), (0, -.3, -.2), 80, 1.4, -1.8), "questions": (.6, (1.6, -4.2, 4.4), (0, .45, 0), 90, 1.0, -.9), "contact": (.8, (-7.5, -7.5, 5.5), (0, 0, 0), 72, 1.3, -1.9)}
if a.shot in SHOTS: still(a, pose, SHOTS)
render(a, pose, 48)

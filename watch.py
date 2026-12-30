"""Spenguard's film: one post in Osu, Accra, from the small hours to the next morning. The town, the street and the gate are the ones in metro.py; this file gives them a shift, a sky for each hour, people who come and go, and its own way for the camera.
python watch.py --shot stops --size 960x540 --spp 24 --frames 0,1 --out out     (stops: stage numbers, film: frame numbers, check: is the way clear)
Local places are metres from the middle of the gate: x along the wall, -y to the street, +y into the yard. A person turned 0 looks at the street."""
import re
from pathlib import Path
src = (Path(__file__).parent / "metro.py").read_text(encoding="utf8")
def swap(start, end, new, keep=True):
    """Replace from `start` up to `end`, and stop at once if metro.py has moved on."""
    global src
    assert src.count(start) == 1, start; i = src.index(start); j = src.index(end, i + len(start)); src = src[:i] + new + src[j:]
swap("LOOP, MOVE, N = 60, 48, 9;", " TOTAL", "LOOP, MOVE, N = 60, 48, 7;")
swap("STOPS = [\n", "if TALL:", '''G_ = lambda at, aim, lens, stop, ev, tall: S_("gate", at, aim, lens, stop, ev, 0, tall)
STOPS = [
    G_((-9.5, -15.5, 2.3), (2.2, -.4, 2.5), 27, 8, 1.75, ((-5.5, -16.5, 2.2), (1.6, 0, 3.4), 22)),       # the small hours: one lit gate, one guard
    G_((-1.0, -8.2, 1.62), (3.3, -2.6, 1.5), 38, 2.8, 1.1, ((1.2, -8.6, 1.6), (3.1, -2.6, 1.9), 28)),     # 06:00 he checks in
    G_((1.9, 11.2, 1.62), (1.0, -4, 1.75), 30, 4, 1.0, ((1.5, 10.6, 1.6), (.9, -4, 2.3), 23)),            # 18:00 from the yard, out to the road
    G_((4.75, -1.22, 1.66), (7.35, -2.2, 1.28), 25, 2.8, 1.15, ((4.75, -1.15, 1.7), (7.2, -2.15, 1.4), 20)),  # 18:10 the empty cabin
    G_((-6.2, -12.8, 1.5), (1.4, -4, 1.6), 33, 3.2, 1.45, ((-2.6, -13.2, 1.5), (1.2, -4, 2.2), 25)),      # 18:57 the reliever walks up
    G_((-14.2, 13.6, 3.7), (-6.2, 3.0, 1.1), 28, 4, 1.8, ((-12.6, 12.8, 3.5), (-6.9, 3.4, 1.6), 23)),     # 02:00 the round
    G_((-12.5, -17.5, 5.4), (1.2, 0, 2.6), 29, 11, 1.0, ((-8.5, -18.5, 5.2), (.8, 0, 3.4), 23))]          # 06:00 and it is morning
VIA = [[(-6, -12.5, 2.0)], [(.2, -4.4, 2.2), (1.2, .5, 2.35), (1.8, 6, 1.95)], [(1.4, 5.5, 1.75), (2.4, .7, 1.95), (3.7, -.85, 1.85)], [(3.5, -.8, 1.95), (.6, -1.5, 2.6), (-3.4, -6.5, 2.2)], [(-7.4, -7.5, 3.4), (-10, -1, 4.7), (-13.6, 7, 4.9)], [(-15, 7.5, 5.2), (-15, -2, 6.0), (-14, -10, 5.9)]]
# Sky by stage: how much sunrise there is in it, its strength, its tint.
SKIES = [(0, .035, (.5, .72, 1.5)), (1, .2, (1.02, .97, 1.0)), (0, .3, (1.05, .95, 1.05)), (0, .2, (.85, .92, 1.2)), (0, .075, (.62, .8, 1.4)), (0, .028, (.48, .7, 1.5)), (1, .34, (1.05, .98, .96))]
''')
swap("def shot(f):", "PATH = [", '''VIA = [[at_("gate", *v) for v in q] for q in VIA]
def bend(i, u):
    """Point u of the way along move i, at an even pace on a curve through its points."""
    P = [STOPS[i]["at"], *VIA[i], STOPS[i + 1]["at"]]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; pts = []
    for k in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[k - 1:k + 3]
        for j in range(24): t = j / 24; pts.append(.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    pts.append(P[-2]); d = [0]
    for p, q in zip(pts, pts[1:]): d.append(d[-1] + (q - p).length)
    g = u * d[-1]; k = next((k for k in range(len(d) - 1) if d[k + 1] >= g), len(d) - 2); return pts[k].lerp(pts[k + 1], (g - d[k]) / max(1e-6, d[k + 1] - d[k]))
def shot(f):
    """Camera at a frame. At rest it drifts out and back the same way, so the second half of a rest is the first half backwards and need not be rendered."""
    i, u, r_ = where(f); A = STOPS[i]
    if not u: at, aim = A["at"], A["aim"]; far = (aim - at).length; right = (aim - at).cross(Vector((0, 0, 1))).normalized(); k = (1 - math.cos(2 * math.pi * r_ / LOOP)) / 2 * far * .022; return at + right * k + Vector((0, 0, k * .2)), aim, A["lens"], A["stop"], A["ev"], i, far
    B_ = STOPS[i + 1]; at = bend(i, u); va, vb = A["aim"] - A["at"], B_["aim"] - B_["at"]; d_ = va.normalized().slerp(vb.normalized(), ease(u), vb.normalized()); go = bend(i, min(1, u + .2)) - at
    if go.length > .1: d_ = d_.lerp(go.normalized(), math.sin(math.pi * u) ** 2 * .35).normalized()
    far = mix(va.length, vb.length, u); q = lambda n_: mix(A[n_], B_[n_], u); return at, at + d_ * far, q("lens"), mix(A["stop"], B_["stop"], u) + 6 * math.sin(math.pi * u), q("ev"), i + u, far
''')
swap("SKYNODE = next(", "; s.render.motion_blur_shutter", '''SKYNODE = next(n for n in s.world.node_tree.nodes if n.type == "BACKGROUND")
nt = s.world.node_tree; tint_ = SKYNODE.inputs[0].links[0].from_node; dusk_ = tint_.inputs[6].links[0].from_socket; dawn_ = nt.nodes.new("ShaderNodeTexEnvironment"); dawn_.image = bpy.data.images.load(grab(files("qwantani_sunrise_puresky")["hdri"]["4k"]["hdr"]["url"], "hdri/qwantani_sunrise_puresky_4k.hdr"))
nt.links.new(dusk_.node.inputs[0].links[0].from_socket, dawn_.inputs[0]); mix_ = nt.nodes.new("ShaderNodeMix"); mix_.data_type = "RGBA"; nt.links.new(dusk_, mix_.inputs[6]); nt.links.new(dawn_.outputs[0], mix_.inputs[7]); nt.links.new(mix_.outputs[2], tint_.inputs[6])
# ---------- The shift: who is there at which stage. (stage, who, x, y, z, turn, clip, start)
for o in [o for o in s.objects if o.name.startswith("guard") and o.type == "EMPTY" and o.parent]:
    for q in (o, *o.children_recursive): q.hide_render = True
TURN = math.degrees(PLACE["gate"][1]); CAST = {n_: [] for n_ in range(N)}
def cast(n_, *things):
    for o in things: CAST[n_] += [o, *o.children_recursive]
def stand_(n_, who, x, y, turn, clip, start=0): cast(n_, LIVE["F"]["person"](who, at_("gate", x, y, .07), turn + TURN, clip, start))
def local(n_, at, aim, size, power, color): cast(n_, lamp(at_("gate", *at), at_("gate", *aim), size, power, color))
def torch(n_, at, aim, power, angle=26):
    d = bpy.data.lights.new("torch", "SPOT"); d.energy = power; d.color = (1, .95, .84); d.spot_size = R(angle); d.spot_blend = .55; d.shadow_soft_size = .03; o = bpy.data.objects.new("torch", d); s.collection.objects.link(o); look(o, at_("gate", *at), at_("gate", *aim)); cast(n_, o)
stand_(0, "guard", 2.5, -2.7, -38, "idle", 10)
stand_(1, "guard", 3.2, -3.0, 142, "phone", 40); local(1, (3.42, -2.66, 1.32), (3.2, -3.0, 1.6), .08, 1.2, (.7, .85, 1))
stand_(2, "guard", .7, -3.0, -14, "idle", 60)
local(3, (7.9, -2.5, 1.5), (7.2, -1.6, 1.1), .12, 5, (1, .08, .03))
stand_(4, "guard", 1.2, -5.0, 196, "idle", 90)
stand_(5, "guard", -7.4, 4.2, 196, "idle", 30); torch(5, (-7.35, 3.85, 1.15), (-5.6, .3, .7), 420)
stand_(6, "guard", 2.3, -2.9, 62, "idle", 20); stand_(6, "guard", 3.5, -3.3, -70, "phone", 80)
for n_, x, y, t in ((4, 7.6, -10.1, 180),):
    o = bpy.data.objects.new("cab", None); o.instance_type = "COLLECTION"; o.instance_collection = CAR[1]; o.location = at_("gate", x, y, .06); o.rotation_euler = (0, 0, R(t) + PLACE["gate"][1]); s.collection.objects.link(o); cast(n_, o)
# What a cabin has in it: a chair pushed back, the book, a flask, a cap on its hook, the radio.
k = Kit(5); cx, cz = 7.4, 1.9
k.box(PLA, 0x23282d, .46, .06, .46, cx - .1, .66, cz - .25, b=.02).box(PLA, 0x23282d, .44, .5, .05, cx - .1, .84, cz - .5, rx=-.12, b=.02).tube(MET, 0x55585c, .03, .03, .44, cx - .1, .22, cz - .25).box(MET, 0x55585c, .5, .04, .06, cx - .1, .2, cz - .25, b=0).box(MET, 0x55585c, .06, .04, .5, cx - .1, .2, cz - .25, b=0)
k.box(PLA, 0xe9e3d2, .3, .03, .22, cx - .92, 1.035, cz + .68, b=0).box(PLA, 0x1f3a5c, .31, .012, .23, cx - .92, 1.02, cz + .68, b=0).tube(GLOSS, 0x8a1f1f, .045, .045, .24, cx + .98, 1.03, cz + .7).box(PLA, 0x17181a, .06, .16, .035, cx - .62, 1.03, cz + .62, b=.01)
k.box(PLA, 0x1a2230, .2, .1, .22, cx + .5, 1.72, cz - 1.0, b=.03)
o = bpy.data.objects.new("cabin", solid("cabin", k)); s.collection.objects.link(o); o.location = at_("gate", 0, 0, 0); o.rotation_euler = (0, 0, PLACE["gate"][1])
air_done = AIR''')
swap("s.frame_set(1); SKYNODE.inputs", "    if a.shot != \"look\":", '''s.frame_set(1); j = min(N - 2, int(hour)); g = ease(hour - j); (m0, k0, t0), (m1, k1, t1) = SKIES[j], SKIES[j + 1]; power = math.exp(mix(math.log(k0), math.log(k1), g)); SKYNODE.inputs["Strength"].default_value = power; mix_.inputs[0].default_value = mix(m0, m1, g); tint_.inputs[7].default_value = (*mix(t0, t1, g), 1); AIR.nodes["glow"].inputs[0].default_value = (*(v * power / .2 for v in HAZE), 1)
    now = round(hour)  # people change places at the middle of a move, while the view is turned away and blurred
    for n_, things in CAST.items():
        for o in things: o.hide_render = n_ != now
''')
exec(compile(src, "watch(metro).py", "exec"), globals())

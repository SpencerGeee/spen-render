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
    G_((-9.5, -14.5, 2.0), (2.2, -.4, 2.5), 27, 8, 1.45, ((-4.6, -14.6, 1.9), (1.9, -.6, 2.7), 28)),      # the small hours: one lit gate, one guard
    G_((-1.0, -8.2, 1.62), (3.3, -2.6, 1.5), 38, 2.8, .95, ((1.2, -8.6, 1.6), (3.3, -2.6, 1.75), 31)),    # 06:00 he checks in
    G_((2.6, 4.2, 1.6), (.9, -4, 1.72), 34, 2.8, .95, ((1.6, 4.4, 1.6), (.3, -4, 2.0), 28)),              # 18:00 from the yard, out to the road
    G_((4.9, -.98, 1.62), (7.5, -2.35, 1.3), 23, 3.2, .7, ((4.75, -1.1, 1.66), (7.35, -2.2, 1.4), 20)),   # 18:10 the empty cabin
    G_((-8.6, -10.8, 1.45), (2.2, -5.0, 1.75), 33, 3.2, 1.2, ((-3.6, -11.8, 1.45), (.6, -4.6, 2.0), 31)), # 18:57 the reliever walks up from his taxi
    G_((-13.4, 11.6, 3.3), (-6.0, 2.2, 1.2), 31, 4, 1.5, ((-11.8, 11.4, 3.2), (-6.9, 2.6, 1.6), 28)),     # 02:00 the round
    G_((-12.0, -15.5, 4.6), (1.6, 0, 2.5), 31, 11, .7, ((-7.0, -16.0, 4.4), (1.6, 0, 3.0), 28))]          # 06:00 and it is morning
VIA = [[(-6, -12.5, 2.0)], [(.2, -4.4, 2.2), (1.2, .5, 2.35), (2.2, 2.6, 2.1)], [(2.7, 1.8, 1.85), (3.5, -.5, 1.85)], [(3.5, -.8, 1.95), (.6, -1.5, 2.6), (-4.4, -6.0, 2.2)], [(-7.4, -7.5, 3.4), (-10, -1, 4.7), (-13.6, 6, 4.7)], [(-15, 7, 4.9), (-15, -2, 5.6), (-14, -9.5, 5.3)]]
# Sky by stage: how much sunrise there is in it, its strength, its tint.
SKIES = [(0, .02, (.42, .68, 1.6)), (1, .1, (1.12, .96, .9)), (0, .3, (1.3, .95, .8)), (0, .13, (.9, .9, 1.15)), (0, .055, (.6, .8, 1.4)), (0, .016, (.42, .68, 1.6)), (1, .19, (1.18, .97, .84))]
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
stand_(0, "guard", 3.2, -3.0, 142, "phone", 40)  # the same guard in the same place, so nothing jumps on the way in
stand_(1, "guard", 3.2, -3.0, 142, "phone", 40); local(1, (3.42, -2.66, 1.32), (3.2, -3.0, 1.6), .08, 1.2, (.7, .85, 1))
stand_(2, "guard", .5, -.7, -14, "idle", 60)
local(3, (7.9, -2.5, 1.5), (7.2, -1.6, 1.1), .12, 5, (1, .08, .03))
stand_(4, "guard", .6, -5.0, 158, "idle", 90)
stand_(5, "guard", -7.6, 4.4, 24, "idle", 30); torch(5, (-7.35, 4.0, 1.15), (-5.9, .2, .75), 700)
stand_(6, "guard", 2.3, -2.9, 62, "idle", 20); stand_(6, "guard", 3.5, -3.3, -70, "phone", 80)
for n_, x, y, t in ((4, 6.4, -9.3, 180),):
    o = bpy.data.objects.new("cab", None); o.instance_type = "COLLECTION"; o.instance_collection = CAR[1]; o.location = at_("gate", x, y, .06); o.rotation_euler = (0, 0, R(t) + PLACE["gate"][1]); s.collection.objects.link(o); cast(n_, o)
for o in s.objects:  # cars left for the night: the one that hides the round is gone
    if o.instance_collection in CAR and (o.matrix_world.translation - at_("gate", -10, 9, .1)).length < 1: o.hide_render = True
# What a cabin has in it, all scanned (Poly Haven, CC0): a plastic chair pushed back, a flask, the clipboard, the radio.
cx, cy, deg = 7.4, -1.9, math.degrees(PLACE["gate"][1])
def prop(id, x, y, z, turn, size=1.): return put(asset(id), at_("gate", x, y, z), turn + deg, size)
prop("plastic_monobloc_chair_01", cx - .15, cy + .3, .25, 150); prop("plastic_thermos", cx + 1.0, cy - .7, 1.075, 20); prop("clipboard", cx - .92, cy - .72, 1.075, 12); prop("vintage_radio_transceiver", cx + .98, cy - .35, .26, -90); prop("korean_fire_extinguisher_01", cx - .2, cy + .85, .25, 120)
for m in bpy.data.materials:
    if m.name.startswith("cctv"): m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0
feed = mat("feed", (0, 0, 0), .4); q = feed.node_tree; e = q.nodes.new("ShaderNodeTexImage"); e.image = bpy.data.images.load(str(ROOT / "watch_assets/cctv.png")); b = q.nodes["Principled BSDF"]; q.links.new(e.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.6
for j_, x in enumerate((-.56, .14)):  # both monitors face the empty chair
    x0, x1, y = cx + x, cx + x + .44, cy - .55; o = mesh("monitor", [(x1, y, 1.09), (x0, y, 1.09), (x0, y, 1.37), (x1, y, 1.37)], [(0, 1, 2, 3)], feed, 0); uv = o.data.uv_layers.new()
    for l in o.data.loops: v = o.data.vertices[l.vertex_index].co; uv.data[l.index].uv = ((x1 - v.x) / .44 * .5 + .5 * j_, (v.z - 1.09) / .28)
    o.location = at_("gate", 0, 0, -.02); o.rotation_euler = (0, 0, PLACE["gate"][1])''')
swap("s.frame_set(1); SKYNODE.inputs", "    if a.shot != \"look\":", '''s.frame_set(1); j = min(N - 2, int(hour)); g = ease(hour - j); (m0, k0, t0), (m1, k1, t1) = SKIES[j], SKIES[j + 1]; power = math.exp(mix(math.log(k0), math.log(k1), g)); SKYNODE.inputs["Strength"].default_value = power; mix_.inputs[0].default_value = mix(m0, m1, g); tint_.inputs[7].default_value = (*mix(t0, t1, g), 1); AIR.nodes["glow"].inputs[0].default_value = (*(v * power / .2 for v in HAZE), 1)
    now = j + (hour - j > (.5, .5, .5, .1, .5, .2)[j])  # people change places on the way, at the point where neither place is in view
    for n_, things in CAST.items():
        for o in things: o.hide_render = n_ != now
''')
exec(compile(src, "watch(metro).py", "exec"), globals())

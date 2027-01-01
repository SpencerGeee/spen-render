"""Spenfuel's film: one day at a Ghanaian fuel station with the ground cut away, so the pumps and the tank under them are in one picture. Nine stages, one per step on the page: loaded and sealed at the depot, seven at the station, and the day in the accounts, with the page's numbers.
python fuel_film.py --shot stops --size 960x540 --spp 24 --frames 0,1 --out out     (stops: stage numbers, 1.5 = halfway from 1 to 2; film: frame numbers; check: is the way clear)
1 unit = 1 m. The cut is the plane y = 0: the camera lives at y < 0 or on the forecourt, the station stands at y > 0, the tanks lie along x with their middles on the cut.
The station stands on the high street of the town in town.py, across from the villas: the town is turned so its street runs along y = 16, and all of it nearer than the kerb is taken away.
Levels are true to the litres. The missing part is not: 50 or 60 litres is 4 mm of a tank this size, so the striped band is drawn GAP high. Say so wherever it is shown."""
from kit import *
import random
from mathutils import noise
LOOP, MOVE, N = 60, 48, 9; TOTAL = N * LOOP + (N - 1) * MOVE
a = args(); W, H = map(int, a.size.split("x")); TALL = H > W; rnd = random.Random(4)
import re, bmesh
from trotro_van import van, glow
src = (ROOT / "town.py").read_text(encoding="utf8"); src = src[:src.index("# ---------- Light: the last of the sun")]; i, j = src.index("# ---------- The station: a lit canopy"), src.index("# ---------- Cars and people."); src = src[:i] + src[j:]
T = dict(__name__="town", __file__=str(ROOT / "town.py")); exec(compile(src, "town.py", "exec"), T); s = T["s"]; KERB = 12.35
c = s.cycles; c.max_bounces = 9; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 8; c.transparent_max_bounces = 48; c.adaptive_threshold = .035; c.caustics_refractive = c.caustics_reflective = False; c.sample_clamp_indirect = 4; c.use_light_tree = True; s.view_settings.look = "AgX - Medium High Contrast"
from mathutils import Matrix
bpy.context.view_layer.update(); TURN = Matrix.Translation((3.5, 16, 0)) @ Matrix.Rotation(R(180 - 5.7106), 4, "Z") @ Matrix.Translation((-12, -(T["road"](12) + 3.15), -T["G"])); gone = []
for o in [o for o in s.objects if o.parent is None]:
    M = TURN @ o.matrix_world; pts = [M @ Vector(q) for q in o.bound_box] if o.type == "MESH" else [M.translation]; ys = [q.y for q in pts]; xs = [q.x for q in pts]
    if o.name.startswith(("air", "hills")): pass
    elif max(ys) < KERB or (min(ys) < KERB and max(ys) - min(ys) < 22 and max(xs) - min(xs) < 22): gone.append(o); continue
    elif min(ys) < KERB:
        b = bmesh.new(); b.from_mesh(o.data); q = M.inverted(); bmesh.ops.bisect_plane(b, geom=[*b.verts, *b.edges, *b.faces], plane_co=q @ Vector((0, KERB, 0)), plane_no=(q.to_3x3() @ Vector((0, 1, 0))).normalized(), clear_inner=True); b.to_mesh(o.data); b.free()
    o.matrix_world = M
for o in gone:
    for q in (*o.children_recursive, o): bpy.data.objects.remove(q)
print("TOWN", len(s.objects), "gone", len(gone)); TOWNLAMPS = [(o.data, o.data.energy) for o in s.objects if o.type == "LIGHT"]
TOWNEMIT = [(q, q.default_value) for m in bpy.data.materials if m.use_nodes for n_ in m.node_tree.nodes if n_.type == "BSDF_PRINCIPLED" for q in (n_.inputs["Emission Strength"],) if q.default_value > 0]
# People and cars come in through the functions the farm and the town already have.
def borrow(name, start, end): t = (ROOT / name).read_text(encoding="utf8"); i = t.index(start); exec(compile(t[i:t.index(end, i)], name, "exec"), globals())
PEOPLE = []; borrow("farm.py", "def person(", "PEOPLE = []"); borrow("town.py", "def model(", "CARS = [")

# ---------- Surfaces
paint = lambda n, c_, r=.35, **k: mat(n, c_, r, 0, **k)
def lit(n, c_, p): return mat(n, (0, 0, 0), .5, 0, Emission_Color=(*c_, 1), Emission_Strength=p)
PINK, YEL, PUR = (.95, .045, .24), (1, .62, .03), (.052, .014, .085)
plaster, iron, wood = pbr("white_plaster_rough_01", .5, "2k", (.92, .97, 1.12)), pbr("corrugated_iron", .45, "2k", (.8, .82, .84), None, .8), pbr("weathered_planks", .8, "2k", (1, .8, .62))
def nodes(m, *names): return [m.node_tree.nodes.new("ShaderNode" + q) for q in names]
def ramp(q, *stops):
    e = q.color_ramp.elements
    while len(e) < len(stops): e.new(.5)
    for x, (at, v) in zip(e, stops): x.position = at; x.color = (*v, 1) if isinstance(v, tuple) else (v, v, v, 1)
def times_(m, sock, fac, col):
    """Multiply a colour input by `col` where `fac` says so."""
    l = m.node_tree.links; x, = nodes(m, "Mix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; l.new(fac, x.inputs[0]); x.inputs[7].default_value = (*col, 1)
    if sock.links: l.new(sock.links[0].from_socket, x.inputs[6])
    else: x.inputs[6].default_value = sock.default_value
    l.new(x.outputs[2], sock)
def worn(name, col, rough=.35, dirt=.6, low=.8, metal=0.0, edge_=True, **k):
    """Paint or metal that has stood by a dusty road: brown film low down, rain streaks, rubbed edges."""
    m = mat(name, col, rough, metal, **k); l = m.node_tree.links; b = m.node_tree.nodes["Principled BSDF"]; geo, sep, mr, co, mp, n1, n2, r1, r2, mu, ad, cl, x, rr = nodes(m, "NewGeometry", "SeparateXYZ", "MapRange", "TexCoord", "Mapping", "TexNoise", "TexNoise", "ValToRGB", "ValToRGB", "Math", "Math", "Math", "Mix", "MapRange")
    l.new(geo.outputs["Position"], sep.inputs[0]); l.new(sep.outputs[2], mr.inputs[0]); mr.inputs[1].default_value = low; mr.inputs[2].default_value = 0; l.new(co.outputs["Object"], mp.inputs[0]); mp.inputs["Scale"].default_value = (7, 7, .7); l.new(co.outputs["Object"], n1.inputs["Vector"]); n1.inputs["Scale"].default_value = 5; n1.inputs["Detail"].default_value = 9; l.new(mp.outputs[0], n2.inputs["Vector"]); n2.inputs["Scale"].default_value = 1.6; n2.inputs["Detail"].default_value = 6
    l.new(n1.outputs[0], r1.inputs[0]); ramp(r1, (.3, .25), (.68, 1.0)); l.new(n2.outputs[0], r2.inputs[0]); ramp(r2, (.5, 0.0), (.75, .42)); mu.operation = "MULTIPLY"; l.new(mr.outputs[0], mu.inputs[0]); l.new(r1.outputs[0], mu.inputs[1]); l.new(mu.outputs[0], ad.inputs[0]); l.new(r2.outputs[0], ad.inputs[1]); cl.operation = "MULTIPLY"; cl.use_clamp = True; l.new(ad.outputs[0], cl.inputs[0]); cl.inputs[1].default_value = dirt
    x.data_type = "RGBA"; l.new(cl.outputs[0], x.inputs[0]); x.inputs[6].default_value = (*col, 1); x.inputs[7].default_value = (.2, .115, .066, 1); out = x.outputs[2]
    if edge_:
        bv, dt, er, ex = nodes(m, "Bevel", "VectorMath", "MapRange", "Mix"); bv.samples = 3; bv.inputs[0].default_value = .012; dt.operation = "DOT_PRODUCT"; l.new(bv.outputs[0], dt.inputs[0]); l.new(geo.outputs["Normal"], dt.inputs[1]); l.new(dt.outputs["Value"], er.inputs[0]); er.inputs[1].default_value = .985; er.inputs[2].default_value = .9; er.inputs[4].default_value = .55; ex.data_type = "RGBA"; l.new(er.outputs[0], ex.inputs[0]); l.new(out, ex.inputs[6]); ex.inputs[7].default_value = (*(min(1, v * .5 + .16) for v in col), 1); out = ex.outputs[2]
    l.new(out, b.inputs["Base Color"]); l.new(cl.outputs[0], rr.inputs[0]); rr.inputs[3].default_value = rough; rr.inputs[4].default_value = .85; l.new(rr.outputs[0], b.inputs["Roughness"]); return m
def ground_cover():
    """The forecourt: worn concrete, wheel tracks along the lanes, oil under where engines stand."""
    m = pbr("concrete_floor_02", .32, "2k", (1.02, .95, .86)); l = m.node_tree.links; b = m.node_tree.nodes["Principled BSDF"]; geo, sep, mr, lane, mp, n1, r1, mu, n2, r2, mk, mo = nodes(m, "NewGeometry", "SeparateXYZ", "MapRange", "ValToRGB", "Mapping", "TexNoise", "ValToRGB", "Math", "TexNoise", "ValToRGB", "ValToRGB", "Math")
    l.new(geo.outputs["Position"], sep.inputs[0]); l.new(sep.outputs[1], mr.inputs[0]); mr.inputs[2].default_value = 12.35; l.new(mr.outputs[0], lane.inputs[0]); q = lambda y: y / 12.35; ramp(lane, (q(1.7), 0.0), (q(2.0), 1.0), (q(2.35), .1), (q(3.4), .1), (q(3.75), 1.0), (q(4.1), 0.0), (q(7.3), 0.0), (q(7.6), .9), (q(7.9), .1), (q(9.0), .9), (q(9.4), 0.0))
    l.new(geo.outputs["Position"], mp.inputs[0]); mp.inputs["Scale"].default_value = (.35, 6, 1); l.new(mp.outputs[0], n1.inputs["Vector"]); n1.inputs["Detail"].default_value = 7; l.new(n1.outputs[0], r1.inputs[0]); ramp(r1, (.38, 0.0), (.62, .75)); mu.operation = "MULTIPLY"; l.new(lane.outputs[0], mu.inputs[0]); l.new(r1.outputs[0], mu.inputs[1]); times_(m, b.inputs["Base Color"], mu.outputs[0], (.3, .28, .27))
    l.new(geo.outputs["Position"], n2.inputs["Vector"]); n2.inputs["Scale"].default_value = 1.15; n2.inputs["Detail"].default_value = 5; l.new(n2.outputs[0], r2.inputs[0]); ramp(r2, (.6, 0.0), (.68, .85)); l.new(mr.outputs[0], mk.inputs[0]); ramp(mk, (q(1.2), 0.0), (q(2.6), 1.0), (q(4.2), 1.0), (q(5.0), .15), (q(8.4), .8), (q(10), 0.0)); mo.operation = "MULTIPLY"; l.new(r2.outputs[0], mo.inputs[0]); l.new(mk.outputs[0], mo.inputs[1]); times_(m, b.inputs["Base Color"], mo.outputs[0], (.13, .11, .1)); x, = nodes(m, "Mix"); x.data_type = "FLOAT"; l.new(mo.outputs[0], x.inputs[0]); l.new(b.inputs["Roughness"].links[0].from_socket, x.inputs[2]); x.inputs[3].default_value = .16; l.new(x.outputs[0], b.inputs["Roughness"]); return m
def earth_cut():
    """A dug face: slab, blinding, red laterite with pale mottles, then darker clay. Vertex attribute 'fill' over one half is the sand packed round a tank."""
    m = pbr("excavated_soil_wall", .3, "2k", None, None, .85); l = m.node_tree.links; tc, fl_, cb = nodes(m, "NewGeometry", "SeparateXYZ", "CombineXYZ"); l.new(tc.outputs["Position"], fl_.inputs[0]); l.new(fl_.outputs[0], cb.inputs[0]); l.new(fl_.outputs[2], cb.inputs[1])
    for q in [q for q in m.node_tree.nodes if q.type == "TEX_IMAGE"]: q.projection = "FLAT"; mp_ = nodes(m, "Mapping")[0]; mp_.inputs["Scale"].default_value = (.3, .3, .3); l.new(cb.outputs[0], mp_.inputs[0]); l.new(mp_.outputs[0], q.inputs[0])
    b = m.node_tree.nodes["Principled BSDF"]; geo, sep, n1, a1, mr, ra, bw, x, n3, r3 = nodes(m, "NewGeometry", "SeparateXYZ", "TexNoise", "Math", "MapRange", "ValToRGB", "RGBToBW", "Mix", "TexNoise", "ValToRGB")
    l.new(geo.outputs["Position"], sep.inputs[0]); l.new(geo.outputs["Position"], n1.inputs["Vector"]); n1.inputs["Scale"].default_value = .9; n1.inputs["Detail"].default_value = 6; a1.operation = "MULTIPLY_ADD"; l.new(n1.outputs[0], a1.inputs[0]); a1.inputs[1].default_value = 1.1; l.new(sep.outputs[2], a1.inputs[2]); l.new(a1.outputs[0], mr.inputs[0]); mr.inputs[1].default_value = .55; mr.inputs[2].default_value = -5.5
    l.new(mr.outputs[0], ra.inputs[0]); ramp(ra, (.05, (.17, .1, .055)), (.13, (.3, .13, .055)), (.24, (.42, .125, .045)), (.44, (.36, .085, .032)), (.6, (.4, .16, .07)), (.72, (.25, .07, .032)), (.95, (.12, .042, .024)))
    old = b.inputs["Base Color"].links[0].from_socket; l.new(old, bw.inputs[0]); mu, = nodes(m, "Math"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = 4.6; l.new(bw.outputs[0], mu.inputs[0]); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; bm, bn, br, by = nodes(m, "Mapping", "TexNoise", "ValToRGB", "Mix"); l.new(geo.outputs["Position"], bm.inputs[0]); bm.inputs["Scale"].default_value = (.22, 1, 4.2); l.new(bm.outputs[0], bn.inputs["Vector"]); bn.inputs["Scale"].default_value = 1.5; bn.inputs["Detail"].default_value = 7; l.new(bn.outputs[0], br.inputs[0]); ramp(br, (.34, (.5, .46, .44)), (.5, (.95, .95, .95)), (.62, (1.35, 1.2, 1.05))); by.data_type = "RGBA"; by.blend_type = "MULTIPLY"; by.inputs[0].default_value = 1; l.new(ra.outputs[0], by.inputs[6]); l.new(br.outputs[0], by.inputs[7]); l.new(by.outputs[2], x.inputs[6]); l.new(mu.outputs[0], x.inputs[7]); l.new(geo.outputs["Position"], n3.inputs["Vector"]); n3.inputs["Scale"].default_value = 3.2; n3.inputs["Detail"].default_value = 8; l.new(n3.outputs[0], r3.inputs[0]); ramp(r3, (.64, 0.0), (.74, .28)); y, = nodes(m, "Mix"); y.data_type = "RGBA"; l.new(r3.outputs[0], y.inputs[0]); l.new(x.outputs[2], y.inputs[6]); y.inputs[7].default_value = (.42, .24, .11, 1)
    at, n4, ad, st, sa, sr, z, n5 = nodes(m, "Attribute", "TexNoise", "Math", "MapRange", "TexNoise", "ValToRGB", "Mix", "TexNoise"); at.attribute_name = "fill"; l.new(geo.outputs["Position"], n4.inputs["Vector"]); n4.inputs["Scale"].default_value = 5; n4.inputs["Detail"].default_value = 7; ad.operation = "MULTIPLY_ADD"; l.new(n4.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = .22; l.new(at.outputs["Fac"], ad.inputs[2]); l.new(ad.outputs[0], st.inputs[0]); st.inputs[1].default_value = .59; st.inputs[2].default_value = .63; l.new(geo.outputs["Position"], sa.inputs["Vector"]); sa.inputs["Scale"].default_value = 95; sa.inputs["Detail"].default_value = 3; l.new(sa.outputs[0], sr.inputs[0]); ramp(sr, (.3, (.17, .115, .07)), (.7, (.36, .26, .165))); z.data_type = "RGBA"; l.new(st.outputs[0], z.inputs[0]); l.new(y.outputs[2], z.inputs[6]); l.new(sr.outputs[0], z.inputs[7]); l.new(z.outputs[2], b.inputs["Base Color"]); b.inputs["Specular IOR Level"].default_value = .25; return m
slab, soil, verge = ground_cover(), earth_cut(), pbr("red_laterite_soil_stones", .3, "2k", (1.0, .72, .48)); block = pbr("concrete_floor_02", .5, "2k", (.8, .76, .7))
white, purple, pinkp, dark, rubber = worn("white", (.7, .67, .62), .35), worn("purple", PUR, .32), worn("pinkp", (.6, .018, .13), .32), paint("dark", (.02, .02, .024), .45), paint("rubber", (.018, .018, .02), .7)
steel, alu, brass = worn("steel", (.5, .51, .53), .34, .7, .5, 1.0), worn("alu", (.7, .71, .73), .24, .75, 1.7, 1.0, False), worn("brass", (.42, .3, .15), .35, .5, .5, 1.0, False); lining = worn("lining", (.27, .28, .29), .34, .5, -2.2, 0.0, False); edge = paint("edge", (.16, .035, .25), .35, Coat_Weight=.5)
line_m = lit("fascia", (1, .1, .32), 3); numb = lit("num", (.75, 1, .88), 4)
def words(t, at, size, m, turn=0, deep=.004, tilt=90):
    k = bpy.data.curves.new(t, "FONT"); k.body = t; k.size = size; k.extrude = deep; k.align_x = k.align_y = "CENTER"; k.materials.append(m); o = bpy.data.objects.new(t, k); s.collection.objects.link(o); o.location = at; o.rotation_euler = (R(tilt), 0, R(turn)); return o
def wire(name, pts, r, m):
    k = bpy.data.curves.new(name, "CURVE"); k.dimensions = "3D"; k.bevel_depth = r; k.bevel_resolution = 5; k.use_fill_caps = True; k.bevel_factor_mapping_end = "SPLINE"; q = k.splines.new("BEZIER"); q.bezier_points.add(len(pts) - 1)
    for b, p in zip(q.bezier_points, pts): b.co = p; b.handle_left_type = b.handle_right_type = "AUTO"
    k.materials.append(m); o = bpy.data.objects.new(name, k); s.collection.objects.link(o); return o
def group(name, parts, at=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); s.collection.objects.link(e)
    for o in parts: o.parent = e
    e.location = at; return e
def rod(name, p, q, r, m):
    p, q = Vector(p), Vector(q); o = lathe(name, [(0, 0), (r, 0), (r, (q - p).length), (0, (q - p).length)], m, 32); o.location = p; o.rotation_euler = (q - p).to_track_quat("Z", "Y").to_euler(); return o
def round_box(q, m, r=.04, name="rb"):
    o = box(*q, m, name); b = o.modifiers.new("b", "BEVEL"); b.width = r; b.segments = 4; soft(o, 40); return o

# ---------- The tanks. 30,000 litres each: 1.25 m radius, 6.11 m long.
RAD, LEN, AX, FULL = 1.25, 6.11, -2.0, 30000; BOT = AX - RAD; GAP = .17
TX = (0.0, 8.0)  # where each begins: petrol, diesel
def height(v):
    """Depth of fuel for a volume in litres."""
    lo, hi = 0, 2 * RAD
    for _ in range(40):
        h = (lo + hi) / 2; t = RAD * RAD * math.acos(1 - h / RAD) - (RAD - h) * math.sqrt(max(0, 2 * RAD * h - h * h)); lo, hi = (h, hi) if t * LEN * 1000 < v else (lo, h)
    return h
assert abs(height(15000) - RAD) < .01 and 12000 + 9950 - 2200 == 19750 and 32 * 1000 + 8 * 100 == 32800
ARC = [math.pi * i / 64 for i in range(65)]  # from the top round the back to the bottom
def half(x0, x1, r, m, name):
    v = [(x, r * math.sin(t), AX + r * math.cos(t)) for x in (x0, x1) for t in ARC]; n_ = len(ARC); return mesh(name, v, [(i, i + 1, n_ + i + 1, n_ + i) for i in range(n_ - 1)], m, 60)
def disc(x, r, m, name): return mesh(name, [(x, r * math.sin(t), AX + r * math.cos(t)) for t in ARC], [tuple(range(len(ARC)))], m, 0)
def ring(x0, x1, m):  # the sawn edge of the shell, painted as on a training model
    t_ = .055
    for q in ((x0 - t_, AX + RAD, x1 + t_, AX + RAD + t_), (x0 - t_, BOT - t_, x1 + t_, BOT), (x0 - t_, BOT, x0, AX + RAD), (x1, BOT, x1 + t_, AX + RAD)): box(q[0], -.012, q[1], q[2], .03, q[3], m, "edge")
for x in TX:
    half(x, x + LEN, RAD, lining, "inside"); disc(x, RAD, lining, "end"); disc(x + LEN, RAD, lining, "end"); ring(x, x + LEN, edge)
    for k in range(1, 4): w_ = x + LEN * k / 4; o = half(w_ - .02, w_ + .02, RAD - .03, lining, "rib")
    l_ = lamp((x + LEN / 2, .3, AX + RAD - .1), (x + LEN / 2, .75, BOT), 1, 58, (1, .93, .86)); l_.data.shape = "RECTANGLE"; l_.data.size = LEN * .9; l_.data.size_y = .12

def fluid(name, color, density):
    """Clear dyed fuel. Lamps and bounced light pass its skin, so the tank behind is lit without caustics."""
    m = mat(name, (1, 1, 1), .02, 0, Transmission_Weight=1.0, IOR=1.27); n, l = m.node_tree.nodes, m.node_tree.links; v = n.new("ShaderNodeVolumeAbsorption"); v.inputs[0].default_value = (*color, 1); v.inputs[1].default_value = density; l.new(v.outputs[0], n["Material Output"].inputs["Volume"])
    lp, mx, t, x = n.new("ShaderNodeLightPath"), n.new("ShaderNodeMath"), n.new("ShaderNodeBsdfTransparent"), n.new("ShaderNodeMixShader"); mx.operation = "MAXIMUM"; l.new(lp.outputs["Is Shadow Ray"], mx.inputs[0]); l.new(lp.outputs["Is Diffuse Ray"], mx.inputs[1]); l.new(mx.outputs[0], x.inputs[0]); l.new(n["Principled BSDF"].outputs[0], x.inputs[1]); l.new(t.outputs[0], x.inputs[2]); l.new(x.outputs[0], n["Material Output"].inputs["Surface"]); return m
petrol, diesel = fluid("petrol", (1, .17, .52), 1.35), fluid("diesel", (1, .66, .06), 1.5)
def film(name, col):
    """The top of the fuel: tinted, with the light of the tank lying on it."""
    m = mat(name, (0, 0, 0), .04); n, l = m.node_tree.nodes, m.node_tree.links; tr, gl, fr, mx, lp, x, t = nodes(m, "BsdfTransparent", "BsdfAnisotropic", "Fresnel", "MixShader", "LightPath", "MixShader", "BsdfTransparent"); tr.inputs[0].default_value = (*col, 1); gl.inputs["Roughness"].default_value = .04; fr.inputs[0].default_value = 1.4; gl.inputs[0].default_value = (1, .62 + col[1] * .3, .72 - (.3 if col[1] > .3 else 0), 1); mu, = nodes(m, "Math"); mu.operation = "MAXIMUM"
    l.new(fr.outputs[0], mx.inputs[0]); l.new(tr.outputs[0], mx.inputs[1]); l.new(gl.outputs[0], mx.inputs[2]); l.new(lp.outputs["Is Shadow Ray"], mu.inputs[0]); l.new(lp.outputs["Is Diffuse Ray"], mu.inputs[1]); l.new(mu.outputs[0], x.inputs[0]); l.new(mx.outputs[0], x.inputs[1]); l.new(t.outputs[0], x.inputs[2]); l.new(x.outputs[0], n["Material Output"].inputs["Surface"]); return m
FILM = dict(petrol=film("petrolfilm", (.78, .07, .24)), diesel=film("dieselfilm", (.8, .45, .05)))
NX, NY = 72, 14; FUEL = {}
def fill(key, x0, depth, phase, amp, m):
    for q in (key, key + "top"):
        if q in FUEL: bpy.data.meshes.remove(FUEL[q].data)
    z0 = BOT + depth; e = -.012; r = RAD - e; v, f = [], []
    # Rows run from the cut to the back wall on top, then down the wall and back to the cut at the bottom.
    zt = lambda x: z0 + amp * (math.sin(2.1 * x + phase) + .5 * math.sin(4.7 * x - phase))
    for i in range(NX + 1):
        x = x0 + e + (LEN - 2 * e) * i / NX; z = zt(x); d = max(-.999, min(.999, (z - AX) / r)); t0 = math.acos(d); top = r * math.sin(t0)
        v += [(x, .002 + (top - .002) * j / NY, z) for j in range(NY)] + [(x, max(.002, r * math.sin(t)), AX + r * math.cos(t)) for t in (t0 + (math.pi - t0) * j / 40 for j in range(41))]
    n_ = NY + 41
    for i in range(NX):
        for j in range(n_): k = (j + 1) % n_; f.append((i * n_ + j, i * n_ + k, (i + 1) * n_ + k, (i + 1) * n_ + j))
    f += [tuple(range(n_)), tuple(NX * n_ + j for j in range(n_))[::-1]]; FUEL[key] = mesh(key, v, f, m, 30)
    FUEL[key + "top"] = mesh(key + "top", [Vector(v[i * n_ + j]) + Vector((0, 0, .004)) for i in range(NX + 1) for j in range(NY + 1)], [(i * (NY + 1) + j, i * (NY + 1) + j + 1, (i + 1) * (NY + 1) + j + 1, (i + 1) * (NY + 1) + j) for i in range(NX) for j in range(NY)], FILM[key], 60)

# The missing part: pink and white stripes on the cut, from the fuel up to where it should be.
def stripes(name, col, scale):
    m = mat(name, (0, 0, 0), .6); n, l = m.node_tree.nodes, m.node_tree.links; co, sp, ad, fr, lt, x, em, tr, mx = (n.new(f"ShaderNode{q}") for q in ("NewGeometry", "SeparateXYZ", "Math", "Math", "Math", "Mix", "Emission", "BsdfTransparent", "MixShader"))
    l.new(co.outputs["Position"], sp.inputs[0]); l.new(sp.outputs[0], ad.inputs[0]); l.new(sp.outputs[2], ad.inputs[1]); mu = n.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = scale; l.new(ad.outputs[0], mu.inputs[0]); fr.operation = "FRACT"; l.new(mu.outputs[0], fr.inputs[0]); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = .5; l.new(fr.outputs[0], lt.inputs[0])
    x.data_type = "RGBA"; l.new(lt.outputs[0], x.inputs[0]); x.inputs[6].default_value = (1, .93, .9, 1); x.inputs[7].default_value = (*col, 1); l.new(x.outputs[2], em.inputs[0]); em.inputs[1].default_value = .8; mx.inputs[0].default_value = 0; l.new(tr.outputs[0], mx.inputs[1]); l.new(em.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], n["Material Output"].inputs["Surface"]); return m, mx, em
miss_m, MISS, MISSE = stripes("missing", (.9, .01, .12), 5.5)
band = box(.02, -.006, 0, LEN - .02, .0, GAP, miss_m, "band"); goal_m, GOAL, _ = stripes("goal", (1, .93, .9), 1); goal = box(.0, -.02, GAP - .012, LEN, -.004, GAP + .012, goal_m, "goal"); goal.parent = band; goal.location = (0, -.009, GAP - .012)

tag_m, TAG, TAGE = stripes("tag", (.9, .01, .12), 7); tags = []
skins = [box(x + .004, -.004, -.008, x + LEN - .004, .003, .006, lit("skin" + str(i), q, 1.0), "skin") for i, (x, q) in enumerate(zip(TX, ((1, .03, .3), (1, .5, .02))))]
# ---------- The cut ground: slab, stone bed, gravel round the tanks, red laterite.
STICK, FILL = 2.4, 5.0
def fill_(x, z):
    """Over one half inside the sand bed round a tank and under the slab."""
    if z > -.36: return 1
    s_ = .3 + .16 * (z - BOT); return max(0, min(1, .5 - min(max(t - s_ - x, x - t - LEN - s_, BOT - .34 - z) for t in TX) * 1.6))
ST, X0, X1, Z1 = .04, -9.9, 23.1, -7.7; nx, nz = round((X1 - X0) / ST), round(-Z1 / ST); v, f, ms, fl = [], [], [], []
for j in range(nz + 1):
    for i in range(nx + 1):
        x, z = X0 + i * ST, -j * ST; q = fill_(x, z); p = Vector((x, 0, z)); away = min(max(t - .1 - x, x - t - LEN - .1, BOT - .1 - z, z - AX - RAD - .1) for t in TX); y = ease(min(away / .3, (-.2 - z) / .12)) * ((.05 * noise.noise(p * 1.1) + .035 * noise.noise(p * 4)) * (1 - .65 * q) + .03); v.append((x, y + .012, z)); fl.append(q)
for j in range(nz):
    for i in range(nx):
        x, z = X0 + (i + .5) * ST, -(j + .5) * ST
        if any(t - .03 < x < t + LEN + .03 and BOT - .03 < z < AX + RAD + .03 for t in TX) or z > AX and (abs(x - STICK) < .1 or abs(x - FILL) < .1): continue
        k = j * (nx + 1) + i; f.append((k, k + 1, k + nx + 2, k + nx + 1)); ms.append(0 if z > -.19 else 1)
me = bpy.data.meshes.new("cut"); me.from_pydata(v, [], f); cut = bpy.data.objects.new("cut", me); s.collection.objects.link(cut); me.materials.append(block); me.materials.append(soil); me.attributes.new("fill", "FLOAT", "POINT").data.foreach_set("value", fl)
me.polygons.foreach_set("material_index", ms); me.polygons.foreach_set("use_smooth", [True] * len(f))
for x0, x1 in ((-90, X0), (X1, 110)): box(x0, .012, -.19, x1, .1, 0, block); box(x0, .03, -30, x1, .1, -.19, soil)
box(X0, .04, -30, X1, .1, Z1, soil)
def stone(k):
    v = [Vector((math.sin(b) * math.cos(g), math.sin(b) * math.sin(g), math.cos(b))) for b in (.01, .5, 1, 1.57, 2.1, 2.7, 3.13) for g in (i * math.tau / 9 for i in range(9))]; v = [q * (1 + .75 * noise.noise(q * 1.3 + Vector((k * 7, 0, 0)))) for q in v]; return mesh(f"stone{k}", [(q.x, q.y * .6, q.z * .7) for q in v], [(r_ * 9 + q, r_ * 9 + (q + 1) % 9, r_ * 9 + 9 + (q + 1) % 9, r_ * 9 + 9 + q) for r_ in range(6) for q in range(9)], worn(f"stone{k}", ((.2, .1, .06), (.26, .16, .1), (.15, .1, .08))[k % 3], .8, .8, 9, 0.0, False), 50)
rocks = [stone(k) for k in range(6)]
for o in rocks: o.location = (0, 60, -30)
for _ in range(620):
    x, z = rnd.uniform(-9, 22), rnd.uniform(-7, -.25)
    if fill_(x, z) > .4 or any(t - .3 < x < t + LEN + .3 and z > BOT - .3 for t in TX): continue
    o = bpy.data.objects.new("pb", rnd.choice(rocks).data); s.collection.objects.link(o); o.location = (x, .045, z); o.scale = [rnd.uniform(.015, .05) * (2.2 if rnd.random() < .06 else 1)] * 3; o.rotation_euler = (rnd.uniform(-.4, .4), rnd.uniform(0, 6), rnd.uniform(-.4, .4))
root_m = paint("root", (.12, .065, .035), .9)
for _ in range(26):
    x, z = rnd.uniform(-9, -.8), rnd.uniform(-1.0, -.22); q = [(x, .03, z)]
    for _ in range(4): x += rnd.uniform(-.16, .16); z -= rnd.uniform(.08, .3); q.append((x, rnd.uniform(-.015, .03), z))
    wire("root", q, rnd.uniform(.003, .011), root_m)
# Pipes in the cut: the dip hole and the filling pipe, sawn open like the tank, and the lines up to the pumps.
for x, r in ((STICK, .085), (FILL, .085)):
    n_ = 24; vv = [(x + r * math.cos(math.pi * i / n_), r * math.sin(math.pi * i / n_), z) for z in (AX + RAD - .02, .0) for i in range(n_ + 1)]; mesh("tube", vv, [(i, i + 1, n_ + 2 + i, n_ + 1 + i) for i in range(n_)], steel, 60)
    for d in (-r - .02, r): box(x + d, -.014, AX + RAD, x + d + .02, .03, .0, edge)
    o = lathe("collar", [(r, 0), (r + .1, 0), (r + .1, .03), (r, .05)], pinkp if x == FILL else steel, 48); o.location = (x, .13, 0); lid = lathe("lid", [(0, 0), (.17, 0), (.17, .025), (0, .04)], purple, 48); lid.location = (x + .36, .3, .02)
rod("dropper", (FILL, .03, .1), (FILL, .03, AX + RAD - .35), .045, steel)
for x, d in ((1.1, 1), (4.1, 1), (10.4, 1)): wire("line", [(x, .02, AX + RAD - 1.9), (x, .02, AX + RAD), (x, .02, -.62), (x + .12, .05, -.5), (x + .3, .4, -.48)], .035, brass)

# ---------- The forecourt.
box(-11.5, .1, -.3, 18.5, KERB, -.002, slab, "floor")
for x0, x1 in ((-90, -11.5), (18.5, 110)): box(x0, .1, -.3, x1, KERB, -.03, verge, "verge")
for x in range(-6, 18, 6): box(x, .1, -.01, x + .02, KERB, .0005, dark, "joint")
box(-11.5, 6.4, -.01, 18.5, 6.42, .0005, dark, "joint")
CX0, CX1, CY0, CY1, CZ = -2.2, 11.4, 1.3, 10.3, 4.25
box(CX0, CY0, CZ, CX1, CY1, CZ + .1, white, "canopy")
for k in range(28): x = CX0 + .25 + k * .485; box(x, CY0 + .1, CZ - .022, x + .03, CY1 - .1, CZ, white, "rib")
for q in ((CX0, CY0 - .06, CX1, CY0 + .06), (CX0, CY1 - .06, CX1, CY1 + .06), (CX0 - .06, CY0, CX0 + .06, CY1), (CX1 - .06, CY0, CX1 + .06, CY1)): box(q[0], q[1], CZ - .04, q[2], q[3], CZ + .72, purple); box(q[0] - .015, q[1] - .015, CZ + .05, q[2] + .015, q[3] + .015, CZ + .12, line_m)
words("Odwira Fuels", (3.6, CY0 - .075, CZ + .43), .4, lit("name", (1, .93, .88), 3))
PY = 5.55  # the middle of the island
for x in (-.35, 9.35): round_box((x - .17, PY - .17, 0, x + .17, PY + .17, CZ), white, .03); round_box((x - .2, PY - .2, 0, x + .2, PY + .2, 1.0), purple, .03); [box(x - .205, PY - .205, z, x + .205, PY + .205, z + .06, pinkp) for z in (.82,)]
CAN = []
for x in (-.6, 2.6, 5.8, 9.0):
    for y in (3.0, 8.2): box(x - .45, y - .25, CZ - .05, x + .45, y + .25, CZ - .02, lit("can", (1, .93, .8), 9)); CAN.append(lamp((x, y, CZ - .1), (x, y, 0), .8, 170, (1, .86, .66)))
round_box((-1.1, PY - .75, 0, 10.1, PY + .75, .16), block, .05); box(-1.11, PY - .765, .02, 10.11, PY - .74, .15, worn("kerb", (.62, .4, .03), .5, .8, .3))
hazard = worn("hazard", (.62, .42, .02), .5, .7, .5)
for x in (-1.45, 10.45): lathe("bollard", [(0, 0), (.085, 0), (.085, .95), (.05, 1.02), (0, 1.03)], hazard, 32).location = (x, PY, 0); [setattr(lathe("band", [(.087, 0), (.087, .16)], dark, 32), "location", (x, PY, z)) for z in (.2, .55)]
PUMPS = (1.45, 7.4)
def pump(x):
    y0, y1 = PY - .3, PY + .3; round_box((x - .46, y0 - .04, .16, x + .46, y1 + .04, .26), dark, .01); round_box((x - .42, y0, .24, x + .42, y1, 1.98), white, .035); round_box((x - .428, y0 - .012, .3, x + .428, y1 + .012, .82), pinkp, .03); round_box((x - .45, y0 - .03, 1.96, x + .45, y1 + .03, 2.3), purple, .04); box(x - .425, y0 - .006, .86, x + .425, y1 + .006, .875, dark)
    words("PETROL", (x, y0 - .034, 2.13), .13, lit("grade", (1, .9, .85), 1.2), 0, .002)
    for y, t in ((y0, 0), (y1, 180)):
        k = -1 if not t else 1; f_ = lambda x0, z0, x1, z1, d, m: box(x + x0, min(y, y + k * d), z0, x + x1, max(y, y + k * d), z1, m)
        round_box((x - .35, min(y, y + k * .03), 1.2, x + .35, max(y, y + k * .03), 1.84), dark, .015); f_(-.31, 1.6, .31, 1.79, .032, scr_m); f_(-.31, 1.41, .31, 1.57, .032, scr_m); f_(-.31, 1.25, -.02, 1.37, .032, scr_m); words("600.00", (x + .02, y + k * .034, 1.695), .13, numb, t, .001); words("40.00", (x + .05, y + k * .034, 1.49), .11, numb, t, .001); words("15.00", (x + .165 * k, y + k * .034, 1.31), .075, numb, t, .001)
        for i in range(3):
            for j in range(3): f_(.06 + i * .075, 1.23 + j * .05, .115 + i * .075, 1.265 + j * .05, .036, steel)
        f_(-.3, .98, .3, 1.12, .004, paint("notice", (.7, .66, .55), .6)); f_(-.27, 1.03, .1, 1.045, .006, dark); f_(-.27, 1.065, .2, 1.08, .006, dark); f_(-.36, .36, .36, .37, .014, dark)
    for q in (-1, 1): round_box((x + q * .42 - .03, PY - .16, .98, x + q * .42 + .07 * q + .03, PY + .16, 1.5), dark, .02)
    rod("mast", (x - .3, PY, 2.28), (x - .3, PY, 2.62), .03, steel); rod("mast", (x + .3, PY, 2.28), (x + .3, PY, 2.62), .03, steel)
scr_m = mat("lcdback", (.01, .02, .016), .12, 0, Coat_Weight=1)
def nozzle():
    """Handle, trigger guard and spout; it points along -y and hangs from its own middle."""
    parts = [round_box((-.028, -.04, -.035, .028, .2, .035), pinkp, .02), rod("spout", (0, -.03, 0), (0, -.2, -.035), .013, alu), rod("grip", (0, .19, .0), (0, .33, -.07), .024, dark), rod("cuff", (0, -.065, 0), (0, -.04, 0), .034, rubber), wire("guard", [(0, .06, -.03), (0, .11, -.1), (0, .22, -.11), (0, .27, -.05)], .007, dark)]; return group("nozzle", parts)
for x in PUMPS:
    pump(x)
    for d in (-1, 1):
        if x == PUMPS[1] and d < 0: continue
        q = nozzle(); q.location = (x + d * .5, PY - .02, 1.24); q.rotation_euler = (R(70), 0, R(180)); wire("hose", [(x + d * .3, PY, 2.6), (x + d * .62, PY - .1, 2.25), (x + d * .74, PY - .12, 1.1), (x + d * .66, PY - .1, .5), (x + d * .55, PY - .08, .7), (x + d * .5, PY - .08, 1.1)], .017, rubber)
# The booth on the island, where the shift is counted: an open window, a counter, shelves of oil behind.
BX0, BX1, BY0, BY1 = 3.05, 5.75, PY - .45, PY + 1.6; warm = lamp(((BX0 + BX1) / 2, BY0 + .7, 2.5), ((BX0 + BX1) / 2, BY0 + .6, .9), .7, 60, (1, .74, .45)); DX, DY, DZ = 4.35, BY0 - .32, .98
round_box((BX0, BY0, .16, BX1, BY0 + .09, DZ - .06), purple, .015); box(BX0, BY1 - .08, .16, BX1, BY1, 2.65, plaster); [box(x, BY0, .16, x + .08, BY1, 2.65, plaster) for x in (BX0, BX1 - .08)]; round_box((BX0 - .3, BY0 - .75, 2.62, BX1 + .3, BY1 + .2, 2.78), white, .02); box(BX0 - .31, BY0 - .765, 2.6, BX1 + .31, BY0 - .74, 2.8, pinkp); box(BX0, BY0, 2.35, BX1, BY0 + .08, 2.63, purple); words("CASHIER", ((BX0 + BX1) / 2, BY0 - .012, 2.49), .17, lit("grade2", (1, .9, .82), 1.2), 0, .002)
for z in (1.15, 1.55, 1.95): box(BX0 + .1, BY1 - .36, z, BX1 - .1, BY1 - .08, z + .025, wood)
oils = [worn(f"oil{i}", q, .3, .2, 0, 0.0, False) for i, q in enumerate(((.55, .03, .1), (.62, .36, .02), (.05, .1, .3), (.45, .42, .36), (.06, .25, .1)))]
for z in (1.175, 1.575, 1.975):
    x = BX0 + .2
    while x < BX1 - .25:
        h_ = rnd.uniform(.2, .3); q = rnd.choice(oils); round_box((x, BY1 - .3, z, x + .11, BY1 - .2, z + h_), q, .02); rod("cap", (x + .055, BY1 - .25, z + h_), (x + .055, BY1 - .25, z + h_ + .035), .018, dark); box(x + .012, BY1 - .303, z + .06, x + .098, BY1 - .3, z + h_ * .6, paint("label", (.7, .67, .6))); x += rnd.choice((.125, .125, .125, .2))
round_box((DX - 1.0, DY - .45, DZ - .05, DX + 1.0, DY + .42, DZ), wood, .012, "table"); [box(DX + x, DY - .3, .16 if x else 0, DX + x + .06, DY + .3, DZ - .05, wood) for x in (-.9, .84)]
# 32 bundles of a thousand and eight single hundreds: 32,800. Two hundreds are missing from the row of ten.
from PIL import Image, ImageDraw, ImageFont
CACHE.mkdir(exist_ok=True); im = Image.new("RGB", (600, 300), (176, 104, 154)); d = ImageDraw.Draw(im)
for k in range(0, 600, 12): d.line([(k, 0), (600 - k, 300)], fill=(160, 86, 138), width=2)
d.rectangle((14, 14, 585, 285), outline=(96, 30, 92), width=8); d.ellipse((215, 65, 385, 235), fill=(214, 160, 194), outline=(96, 30, 92), width=7); font = ImageFont.load_default(size=88)
for x, y in ((40, 26), (410, 180)): d.text((x, y), "100", fill=(82, 20, 80), font=font)
im.save(CACHE / "note.png"); note_m = mat("note", (.8, .6, .75), .75); tx = note_m.node_tree.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(str(CACHE / "note.png")); note_m.node_tree.links.new(tx.outputs[0], note_m.node_tree.nodes["Principled BSDF"].inputs["Base Color"]); side_m = paint("paperedge", (.74, .62, .7), .9); tape = paint("tape", (.93, .9, .84), .6)
def notes(x, y, z, h, turn, long=.15):
    w2, d2 = long / 2, long / 4; o = box(-w2, -d2, 0, w2, d2, h, side_m, "cash"); o.data.materials.append(note_m); uv = o.data.uv_layers.new(name="u")
    for p in o.data.polygons:
        if p.normal.z > .9:
            p.material_index = 1
            for li in p.loop_indices: q = o.data.vertices[o.data.loops[li].vertex_index].co; uv.data[li].uv = (q.x / long + .5, q.y / (long / 2) + .5)
    o.location = (x, y, z); o.rotation_euler = (0, 0, R(turn)); return o
for k in range(32):
    i, j, l_ = k % 4, k // 4 % 4, k // 16; x, y, t = DX + .1 + i * .172, DY + .06 + j * .092, rnd.uniform(-2.5, 2.5); notes(x, y, DZ + l_ * .021, .02, t); o = box(-.014, -.0385, 0, .014, .0385, .0212, tape); o.location = (x, y, DZ + l_ * .021); o.rotation_euler = (0, 0, R(t))
for k in range(8): notes(DX - .1 + k * .09, DY - .14, DZ, .0012, 90 + rnd.uniform(-2, 2))
cash_m, CASH, _ = stripes("cashgap", (.9, .01, .12), 34); CASH.inputs[0].default_value = 1; empty = []
for k in (8, 9): x, y = DX - .1 + k * .09, DY - .14; empty.append(box(x - .0375, y - .075, DZ + .0004, x + .0375, y + .075, DZ + .0014, cash_m))
calc = group("calc", [round_box((-.05, -.085, 0, .05, .085, .018), dark, .006), box(-.042, .03, .018, .042, .072, .019, lit("lcd", (.62, .8, .66), .5)), words("32800", (0, .05, .0195), .026, dark, 0, .0002, 0)] + [round_box((-.042 + i * .022, -.074 + j * .02, .018, -.026 + i * .022, -.06 + j * .02, .022), purple if i == 3 else white, .002) for i in range(4) for j in range(5)], (DX + .82, DY + .1, DZ)); calc.rotation_euler = (0, 0, R(-14))
pen = rod("pen", (DX - .36, DY - .24, DZ + .006), (DX - .3, DY - .1, DZ + .006), .005, purple)
# The price board.
round_box((15.2, 1.5, 0, 17.2, 1.78, 5.6), purple, .05)
for i, (t_, m) in enumerate((("15.00", pinkp), ("15.86", worn("yel", (.7, .4, .02), .35)))): box(15.35, 1.47, 4.2 - i * 1.15, 17.05, 1.5, 5.15 - i * 1.15, m); words(t_, (16.2, 1.46, 4.67 - i * 1.15), .6, lit("pn", (1, .95, .88), 3))

# ---------- The street: poles and wires, a seller under an umbrella, a trotro at its stop, trees and grass on the verge.
pole_m = pbr("weathered_planks", .7, "1k", (.55, .47, .4)); PX = (-27, -4.5, 17.5, 40)
for x in PX: rod("pole", (x, 12.75, -.4), (x, 12.75, 7.6), .11, pole_m); box(x - .06, 12.05, 7.0, x + .06, 13.45, 7.12, pole_m); [rod("pin", (x, y, 7.12), (x, y, 7.26), .03, white) for y in (12.15, 12.75, 13.35)]
for x0, x1 in zip(PX, PX[1:]):
    for y in (12.15, 12.75, 13.35): wire("cable", [(x0, y, 7.26), ((x0 * 3 + x1) / 4, y, 6.8), ((x0 + x1) / 2, y, 6.62 - .1 * (y - 12)), ((x0 + x1 * 3) / 4, y, 6.8), (x1, y, 7.26)], .009, dark)
sx, sy = -7.6, 11.0; rod("shaft", (sx, sy, 0), (sx, sy, 2.35), .022, steel); cols = [paint("u0", (.6, .03, .05), .8), paint("u1", (.7, .62, .45), .8)]
for k in range(12): g0, g1 = k * math.tau / 12, (k + 1) * math.tau / 12; mesh("shade", [(sx, sy, 2.45), (sx + 1.35 * math.cos(g0), sy + 1.35 * math.sin(g0), 1.98), (sx + 1.35 * math.cos(g1), sy + 1.35 * math.sin(g1), 1.98)], [(0, 1, 2)], cols[k % 2], 0)
box(sx - .8, sy - .75, .72, sx + .8, sy - .1, .76, wood); [box(sx + x, sy + y, 0, sx + x + .05, sy + y + .05, .72, wood) for x in (-.78, .73) for y in (-.73, -.15)]
orange = paint("orange", (.7, .24, .02), .5)
for k in range(46): x, y = rnd.uniform(-.7, .1), rnd.uniform(-.68, -.2); lathe("fruit", [(0, 0), (.028, .008), (.042, .038), (.03, .068), (0, .076)], orange if k % 5 else oils[4], 16).location = (sx + x, sy + y, .76 + rnd.choice((0, 0, .06)))
for x, k in ((sx + .35, "plastic_crate_01"), (sx + 1.15, "plastic_crate_02")): put(asset(k), (x, sy - .45, .76 if x < sx + 1 else 0), rnd.uniform(-9, 9), 1)
person("keeper", (sx - .35, sy + .3, 0), 8, "idle", 40); person("buyer", (sx + .5, sy - 1.3, 0), 172, "talk", 60)
BUS, BUSW, BUSL = van(); BUS.location = (-5.2, 14.75, -.34); glow(BUSL, .0); FARCAR = model("estate_assets/sedan/sedan.glb", (20.5, 18.0, -.34), 180, 4.6)
wood_, scrub, tufts = T["wood"], T["scrub"], T["tufts"]
for x, y, k, z in ((-10.6, 9.6, 0, .62), (-17, 8.0, 1, .8), (-24, 10.5, 2, .85), (21.5, 9.4, 1, .75), (28, 7.5, 0, .85), (37, 10, 2, .9), (-35, 7, 0, .9), (50, 8, 1, .9)): put(wood_[k], (x, y, -.06), rnd.uniform(0, 360), z)
for _ in range(1900):
    x = rnd.choice((-1, 1)) * abs(rnd.gauss(0, 14)); x = x - 11.7 if x < 0 else x + 18.7; put(rnd.choice(tufts) if rnd.random() < .97 else rnd.choice(scrub), (x, rnd.uniform(.25, 12.2), -.05), rnd.uniform(0, 360), rnd.uniform(.5, 1.2))
for x0, x1 in ((-60, -12.2), (19.2, 60)): box(x0, 11.2, -.05, x1, 11.35, 1.15, plaster, "yardwall"); box(x0, 11.18, 1.15, x1, 11.37, 1.22, block)

# ---------- The road tanker. It faces +x; its middle is the holder.
WHEELS = []  # turning part, its axle axis, which way it turns when the vehicle goes +x, radius, vehicle
def tanker():
    P = []; keep = lambda *q: P.extend(q); L0, L1, A_, B_, ZC = -3.7, 2.0, 1.2, .88, 1.98; n_ = 72
    prof = [(L0 - .16, .55), (L0 - .1, .82), (L0, .97), (L0 + .1, 1), (L1 - .1, 1), (L1, .97), (L1 + .1, .82), (L1 + .16, .55)]; v = [(x, A_ * k * math.cos(2 * math.pi * i / n_), ZC + B_ * k * math.sin(2 * math.pi * i / n_)) for x, k in prof for i in range(n_)]
    keep(mesh("barrel", v, [(r_ * n_ + i, r_ * n_ + (i + 1) % n_, r_ * n_ + n_ + (i + 1) % n_, r_ * n_ + n_ + i) for r_ in range(len(prof) - 1) for i in range(n_)] + [tuple(range(n_)), tuple((len(prof) - 1) * n_ + i for i in range(n_))], alu, 35))
    for x in (-2.55, -.85, .85): v = [(x + dx, (A_ + .012) * math.cos(2 * math.pi * i / n_), ZC + (B_ + .012) * math.sin(2 * math.pi * i / n_)) for dx in (-.035, .035) for i in range(n_)]; keep(mesh("hoop", v, [(i, (i + 1) % n_, n_ + (i + 1) % n_, n_ + i) for i in range(n_)], steel, 60))
    for y in (-1, 1): keep(round_box((-3.2, y * (A_ + .03) - .015, ZC - .3, .6, y * (A_ + .03) + .015, ZC + .28), white, .01), box(-3.2, y * (A_ + .047) - .003, ZC - .3, .6, y * (A_ + .047) + .003, ZC - .22, pinkp), words("10,000 L", (-1.3, y * (A_ + .05), ZC + .03), .42, purple, 0 if y < 0 else 180))
    keep(box(-3.8, -.45, .72, 4.1, .45, .98, dark), box(-3.5, -.42, ZC + B_ - .02, 1.8, .42, ZC + B_ + .05, steel))
    for x in (-2.6, -.9, .8): o = lathe("hatch", [(0, 0), (.24, 0), (.24, .1), (0, .14)], steel, 40); o.location = (x, 0, ZC + B_ + .05); keep(o)
    side = [(2.42, .62), (4.3, .62), (4.36, 1.5), (4.12, 2.62), (3.95, 2.72), (2.5, 2.72), (2.42, 2.62)]; m_ = len(side); cab = mesh("cab", [(x, y, z) for y in (-1.12, 1.12) for x, z in side], [tuple(range(m_)), tuple(range(m_, 2 * m_))[::-1]] + [(i, (i + 1) % m_, m_ + (i + 1) % m_, m_ + i) for i in range(m_)], purple, 0); b = cab.modifiers.new("b", "BEVEL"); b.width = .07; b.segments = 5; soft(cab, 40); keep(cab)
    pane = paint("pane", (.012, .014, .018), .06, Coat_Weight=1)
    for y in (-1, 1): keep(mesh("sidepane", [(x, y * 1.126, z) for x, z in ((2.95, 1.62), (4.16, 1.62), (3.98, 2.42), (2.95, 2.42))], [(0, 1, 2, 3)], pane, 0), box(2.9, y * 1.13 - .004, .85, 2.915, y * 1.13 + .004, 2.45, dark), round_box((3.0, y * 1.135 - .015, 1.42, 3.16, y * 1.135 + .015, 1.46), dark, .008), round_box((4.1, y * 1.28 - .05, 1.75, 4.18, y * 1.28 + .05, 2.2), dark, .02), rod("arm", (4.05, y * 1.1, 2.2), (4.14, y * 1.28, 2.18), .012, dark), round_box((4.33, y * .85 - .16, .86, 4.4, y * .85 + .16, 1.06), lit("head", (1, .95, .85), .8), .02), round_box((-3.95, y * .95 - .14, .8, -3.88, y * .95 + .14, .94), lit("tail", (1, .02, .01), .8), .02))
    keep(mesh("screen", [(4.368, -.98, 1.58), (4.368, .98, 1.58), (4.15, .94, 2.5), (4.15, -.94, 2.5)], [(0, 1, 2, 3)], pane, 0), round_box((4.32, -.6, .9, 4.4, .6, 1.4), dark, .02), round_box((4.26, -1.12, .45, 4.45, 1.12, .74), white, .04), box(-3.95, -1.1, .5, -3.88, 1.1, .6, dark), round_box((-.4, -1.05, .45, 1.6, -.75, .95), steel, .03), round_box((-.4, .75, .45, 1.6, 1.05, .95), steel, .03))
    for q in (-.2, .2): keep(rod("rail", (-3.93, q, .95), (-3.93, q, 3.05), .018, steel))
    for k in range(7): keep(rod("rung", (-3.93, -.2, 1.05 + k * .3), (-3.93, .2, 1.05 + k * .3), .013, steel))
    for y in (-.42, .42): keep(rod("rail", (-3.4, y, ZC + B_ + .42), (1.7, y, ZC + B_ + .42), .016, steel), *[rod("post", (x, y, ZC + B_), (x, y, ZC + B_ + .42), .014, steel) for x in (-3.4, -1.7, 0, 1.7)])
    for y in (-1, 1): keep(box(-3.7, y * 1.0 - .02, .66, 2.2, y * 1.0 + .02, .72, dark), *[round_box((x - .05, y * 1.03 - .015, .66, x + .05, y * 1.03 + .015, .72), lit("side", (1, .35, .02), .5), .008) for x in (-3.2, -2.3, -.4, .7, 2.0)])
    for y in (-1, 1): d_ = box(-.15, -.004, -.15, .15, .004, .15, worn("placard", (.75, .1, .02), .4, .4, .5, 0.0, False)); d_.location = (1.35, y * (A_ + .03), ZC); d_.rotation_euler = (0, R(45), 0); keep(d_)
    keep(box(4.45, -.26, .53, 4.458, .26, .65, paint("plate", (.75, .7, .55), .4)), rod("exhaust", (2.35, .8, .7), (2.35, .8, 2.95), .05, steel))
    for y in (-1, 1):
        for x0, z0, x1, z1 in ((2.86, .92, 2.875, 2.52), (4.2, .92, 4.215, 1.6), (2.86, .92, 4.215, .935), (2.86, 1.5, 4.2, 1.51)): keep(box(x0, y * 1.124 - .003, z0, x1, y * 1.124 + .003, z1, dark))
        keep(round_box((3.0, y * 1.05 - .1, .5, 3.0 + .6, y * 1.05 + .1, .56), steel, .01), round_box((4.44, y * .86 - .12, .53, 4.47, y * .86 + .12, .65), lit("fog", (1, .9, .7), .5), .02), round_box((4.325, y * .85 - .2, .82, 4.385, y * .85 + .2, 1.1), steel, .03), rod("wiper", (4.385, y * .12, 1.56), (4.27, y * .62, 2.05), .008, dark), round_box((4.0, y * .8 - .06, 2.7, 4.12, y * .8 + .06, 2.76), lit("roof", (1, .4, .03), .6), .015))
    for k in range(5): keep(round_box((4.395, -.56, .95 + k * .085, 4.42, .56, .985 + k * .085), alu, .008))
    keep(round_box((4.02, -1.0, 2.52, 4.42, 1.0, 2.58), purple, .015))
    R_ = .5
    for x in (-2.9, -1.78, 3.35):
        for y in (-1, 1):
            q = lathe("tyre", [(.28, -.14), (.44, -.15), (R_ - .02, -.13), (R_, -.09), (R_, .09), (R_ - .02, .13), (.44, .15), (.28, .14)], rubber, 64); h_ = lathe("hub", [(0, .05), (.1, .06), (.13, .02), (.24, .0), (.285, .12), (.285, -.12), (0, -.12)], white, 48)
            for o in (q, h_): o.rotation_euler = (R(90 if y < 0 else -90), 0, 0)
            nuts = [rod("nut", (.19 * math.cos(g), y * .02, .19 * math.sin(g)), (.19 * math.cos(g), y * .05, .19 * math.sin(g)), .016, steel) for g in (k * math.tau / 8 for k in range(8))] + [box(math.cos(g) * .4 - .02, y * .14 - .005, math.sin(g) * .4 - .02, math.cos(g) * .4 + .02, y * .14 + .005, math.sin(g) * .4 + .02, dark) for g in (k * math.tau / 5 for k in range(5))]
            hub = group("wheel", [q, h_] + nuts, (x, y * .98, R_)); WHEELS.append((hub, 1, -1, R_, 0)); keep(hub)
            keep(round_box((x - .56, y * 1.0 - .17, 1.04, x + .56, y * 1.0 + .17, 1.07), dark, .015))
    keep(rod("outlet", (-1.15, .5, .72), (-1.15, 1.12, .72), .06, steel), rod("valve", (-1.15, 1.1, .72), (-1.15, 1.2, .72), .085, pinkp)); return group("tanker", P)
TY, TKX = 2.95, 3.95; TANK = tanker(); TANK.rotation_euler = (0, 0, math.pi); FUELHOSE = wire("fuelhose", [(TKX + 1.15, TY - 1.2, .72), (TKX + 1.2, TY - 1.55, .5), (TKX + 1.2, .75, .12), (FILL, .3, .42), (FILL, .05, .36), (FILL, .03, .1)], .055, paint("hosep", (.6, .03, .15), .5))
STREAM = rod("stream", (0, 0, 0), (0, 0, 1), .035, petrol)

# ---------- The taxi at the pump, with the nozzle in it.
CARX, CARY = 4.7, 2.85; TAXI = model("estate_assets/taxi/taxi.glb", (CARX, CARY, .0), 180, 4.4); model("estate_assets/sedan/sedan.glb", (9.0, 8.3, 0), 0, 4.6)
def axles(car, n_):
    """The model has one empty per axle; the long way of what hangs on it is the axle."""
    bpy.context.view_layer.update()
    for o in [o for o in car.children_recursive if o.name.startswith("axle")]:
        o.rotation_mode = "XYZ"; M = o.matrix_world.inverted(); q = [M @ m.matrix_world @ Vector(b) for m in o.children_recursive if m.type == "MESH" for b in m.bound_box]
        if not q: print("AXLE EMPTY", o.name); continue
        size = [max(v[i] for v in q) - min(v[i] for v in q) for i in range(3)]; i = size.index(max(size)); d = o.matrix_world.to_3x3() @ Vector([k == i for k in range(3)]); rad = sorted(size)[0] / 2 * o.matrix_world.to_scale()[0]; print("AXLE", o.name, i, round(rad, 3), [round(v, 2) for v in d], tuple(o.rotation_euler)); WHEELS.append((o, i, 1 if d.y > 0 else -1, rad, n_))
body = next(o for o in TAXI.children_recursive if o.type == "MESH" and any(m and m.name.startswith("paint") for m in o.data.materials))
livery = worn("taxi", (.72, .7, .65), .25, .45, .6, 0.0, False, Coat_Weight=.6); body.data.materials[0] = livery; M = body.matrix_world.inverted(); mid, lim, top = M @ Vector((CARX, CARY, 0)), (M.to_3x3() @ Vector((1.04, 0, 0))).length, (M @ Vector((CARX, CARY, .965))).z
co, sp, su, ab, g1, g2, mu = nodes(livery, "TexCoord", "SeparateXYZ", "Math", "Math", "Math", "Math", "Math"); l = livery.node_tree.links; l.new(co.outputs["Object"], sp.inputs[0]); su.operation, ab.operation, g1.operation, g2.operation, mu.operation = "SUBTRACT", "ABSOLUTE", "GREATER_THAN", "LESS_THAN", "MULTIPLY"
l.new(sp.outputs[0], su.inputs[0]); su.inputs[1].default_value = mid.x; l.new(su.outputs[0], ab.inputs[0]); l.new(ab.outputs[0], g1.inputs[0]); g1.inputs[1].default_value = lim; l.new(sp.outputs[2], g2.inputs[0]); g2.inputs[1].default_value = top; l.new(g1.outputs[0], mu.inputs[0]); l.new(g2.outputs[0], mu.inputs[1]); times_(livery, livery.node_tree.nodes["Principled BSDF"].inputs["Base Color"], mu.outputs[0], (1.15, .5, .02)); print("LIVERY", [round(v, 2) for v in (*mid, lim, top)])
axles(TAXI, 1)
WHEELS = [(q, i, d, min(w_[3] for w_ in WHEELS if w_[4] == n_), n_) for q, i, d, _, n_ in WHEELS]  # one axle carries more than its wheels
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); hit, at_, nr, *_ = s.ray_cast(dg, Vector((CARX + 1.62, CARY - 1.4, .86)), Vector((0, 1, 0))); print("FILLER", hit, tuple(round(v, 2) for v in at_)); at_ = at_ if hit and at_.y < CARY else Vector((CARX + 1.62, CARY - .8, .86))
port = lathe("port", [(0, -.01), (.05, -.01), (.05, .006), (.085, .006), (.085, 0)], dark, 40); port.location = at_; port.rotation_euler = (R(90), 0, 0); wing = worn("wing", (.83, .35, .014), .25, .45, .6, 0.0, False, Coat_Weight=.6); flap = group("flap", [round_box((-.005, -.19, -.085, .005, -.004, .085), wing, .0045), rod("hinge", (.004, -.004, -.05), (.004, -.004, .05), .007, steel)], at_ + Vector((-.1, .002, 0))); recess = lathe("recess", [(0, .001), (.092, .001), (.094, .004), (.098, 0)], dark, 40); recess.location = at_; recess.rotation_euler = (R(90), 0, 0); GUN = nozzle(); GUN.location = at_ + Vector((.04, -.1, .03)); GUN.rotation_euler = (R(14), 0, R(216)); bpy.context.view_layer.update()
px = PUMPS[1]; e_ = GUN.matrix_world @ Vector((0, .32, -.066)); b_ = (GUN.matrix_world.to_3x3() @ Vector((0, 1, -.35))).normalized(); PIPE = wire("pumphose", [(px - .3, PY, 2.6), (px - .6, PY - .12, 2.2), (px - .62, 4.5, .8), (px - .3, 3.2, .3), (px - .35, 1.75, .3), tuple(e_ + b_ * .3 + Vector((0, 0, -.22))), tuple(e_ + b_ * .06), tuple(e_)], .017, rubber); CARKIT = group("carkit", [port, flap, recess]); AT = at_
# The nozzle goes from the car back to its pump, and its hose with it: nothing vanishes in view.
IN = (GUN.location.copy(), GUN.rotation_euler.copy()); HOLSTER = (Vector((px - .5, PY - .02, 1.24)), (R(70), 0, R(180))); PIPE_IN = [q.co.copy() for q in PIPE.data.splines[0].bezier_points]
PIPE_UP = [Vector(q) for q in ((px - .3, PY, 2.6), (px - .62, PY - .1, 2.25), (px - .75, PY - .12, 1.7), (px - .75, PY - .12, 1.1), (px - .71, PY - .11, .68), (px - .65, PY - .1, .5), (px - .55, PY - .08, .7), (px - .5, PY - .08, 1.1))]; assert len(PIPE_IN) == len(PIPE_UP)
def gun_at(k):
    GUN.location = HOLSTER[0].lerp(IN[0], k) + Vector((0, 0, .12 * math.sin(math.pi * k))); GUN.rotation_euler = [mix(x, y, k) for x, y in zip(HOLSTER[1], IN[1])]; flap.rotation_euler = (0, 0, R(88) * (1 - k))
def hose_at(k):
    for q, x, y in zip(PIPE.data.splines[0].bezier_points, PIPE_UP, PIPE_IN): q.co = x.lerp(y, k)

# ---------- People. Each stands where the page's question lands: the tank, the truck, the money.
def hand_to(who, target):
    """Slide a person along the ground until the right hand, read from the skin itself, is at the stick."""
    s.frame_set(2); pose(0); s.frame_set(1); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); pts = []
    for o in who.children_recursive:
        ids = {g.index for g in o.vertex_groups if "R Finger" in g.name or "R Hand" in g.name} if o.type == "MESH" else ()
        if ids: e = o.evaluated_get(dg); me = e.to_mesh(); pts += [e.matrix_world @ me.vertices[v.index].co for v in o.data.vertices if sum(g.weight for g in v.groups if g.group in ids) > .6]; e.to_mesh_clear()
    p = sum(pts, Vector()) / max(1, len(pts)); print("HAND", len(pts), [round(v, 2) for v in p], [round(v, 2) for v in who.location]); assert pts and .6 < p.z < 1.8, "hand not found"; who.location = who.location + Vector((target[0] - p.x, target[1] - p.y, 0)); return p.z
def pose(k):
    for x, start, speed in PEOPLE: x.strip_time = x.action_frame_start + min(x.action_frame_end - x.action_frame_start, start + k * 20)
dipper = person("attendant", (STICK, .9, 0), 22, "phone", 60); driver = person("buyer", (7.35, .8, 0), -24, "idle", 10); count = person("keeper", (DX + .3, BY0 + .2, .03), 0, "note", 20); s.frame_set(1); pose(0); HANDZ = hand_to(dipper, (STICK, .02));
class Counting:
    """The cashier bends to the counter: right hand on the loose notes, left hand flat beside the bundles. Joints are bone heads; bone tails in these files are not to be trusted."""
    def __init__(z, who):
        z.arm = next(o for o in who.children_recursive if o.type == "ARMATURE"); bpy.context.view_layer.update(); e = z.arm.evaluated_get(bpy.context.evaluated_depsgraph_get()); z.base = {b.name: b.matrix_basis.copy() for b in e.pose.bones}
        for q in list(z.arm.animation_data.nla_tracks):
            for x in q.strips: PEOPLE[:] = [k for k in PEOPLE if k[0] != x]
            z.arm.animation_data.nla_tracks.remove(q)
    def at(z, n): return z.arm.matrix_world @ z.arm.pose.bones["Bip01 " + n].head
    def turn(z, n, q):
        b = z.arm.pose.bones["Bip01 " + n]; M = z.arm.matrix_world; h = z.at(n); b.matrix = M.inverted() @ Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ M @ b.matrix; bpy.context.view_layer.update()
    def aim(z, n, child, to): z.turn(n, (z.at(child) - z.at(n)).rotation_difference(to - z.at(n)))
    def reach(z, k, to, out, fingers, roll):
        up, fo, ha = k + " UpperArm", k + " Forearm", k + " Hand"; S = z.at(up); l1, l2 = (z.at(fo) - S).length, (z.at(ha) - z.at(fo)).length; d = to - S; n = min(d.length, l1 + l2 - .012); d.normalize(); x = (l1 * l1 - l2 * l2 + n * n) / (2 * n); pole = out - d * out.dot(d); pole.normalize()
        z.aim(up, fo, S + d * x + pole * math.sqrt(max(0, l1 * l1 - x * x))); z.aim(fo, ha, S + d * n); ax = (z.at(ha) - z.at(fo)).normalized(); z.turn(fo, Quaternion(ax, R(roll * .45))); z.aim(ha, k + " Finger2", z.at(ha) + fingers); z.turn(ha, Quaternion(fingers.normalized(), R(roll * .55))); return (z.at(ha) - to).length
    def pose(z, k):
        for b in z.arm.pose.bones: b.matrix_basis = z.base[b.name]
        bpy.context.view_layer.update(); X = Vector((1, 0, 0))
        for n, v in (("Spine", 10), ("Spine1", 12), ("Spine2", 10), ("Neck", 7), ("Head", 12)): z.turn(n, Quaternion(X, R(v)))
        z.turn("Head", Quaternion(Vector((0, 0, 1)), R(-9 + 7 * k)))
        a = z.reach("R", Vector((DX - .06 + .16 * k, DY + .12, DZ + .085 + .03 * math.sin(math.pi * k))), Vector((-.8, .5, -.2)), Vector((.05, -1, -.42)), -62); b = z.reach("L", Vector((DX + .74, DY + .24, DZ + .06)), Vector((.8, .5, -.2)), Vector((-.1, -1, -.28)), 62); return a, b
from mathutils import Quaternion
CASHIER = Counting(count); print("COUNTING miss", [round(v, 3) for v in CASHIER.pose(0)], "wrist", [round(v, 2) for v in CASHIER.at("R Hand")], "head", [round(v, 2) for v in CASHIER.at("Head")])
face = lamp((DX + .1, BY0 - .55, 2.28), (DX + .3, BY0 + .2, 1.4), .5, 1, (1, .84, .68))
# The dip stick: a mark every ten centimetres, darker and pink where the fuel wets it.
SL = HANDZ + .35 - BOT; dry = pbr("weathered_planks", 2.2, "1k", (2.0, 1.6, 1.15)); wet = paint("wet", (.3, .005, .05), .1, Coat_Weight=1); sticks = [box(-.03, -.016, 0, .03, .016, SL, dry, "stick")] + [box(-.0305, -.017, z / 10, .0305 if z % 5 == 0 else .004, -.0155, z / 10 + (.012 if z % 5 == 0 else .006), dark, "tick") for z in range(1, int(SL * 10))]
WETB = box(-.0312, -.0168, 0, .0312, .0172, 1, wet, "wet"); MARKB = box(-.05, -.03, -.011, .05, .024, .011, lit("wetline", (1, .1, .32), 1.6), "mark"); DIP = group("dip", sticks + [WETB, MARKB], (STICK, .02, BOT + .01))

for q, dy, z, k in ((dipper, 0, 1.86, 1.45), (driver, 0, 1.84, 1.45), (count, -.06, 1.68, 1.55)): o = mesh("tag", [(x, y, z_) for y in (-.03, .03) for x, z_ in ((-.3, .1), (-.07, .1), (0, 0), (.07, .1), (.3, .1), (.3, .3), (-.3, .3))], [tuple(range(7)), tuple(range(7, 14))[::-1]] + [(i, (i + 1) % 7, 7 + (i + 1) % 7, 7 + i) for i in range(7)], tag_m, 0); o.location = q.location + Vector((0, dy, z)); o.scale = (k, 1, k); tags.append(o)
front = lamp((3.6, -5.5, 4.4), (4.9, 1.0, .2), 2.6, 1, (1, .8, .62))  # evening only: the yard light that shows the three faces
# ---------- The depot, up the road the tanker comes from, and the laptop on the counter. Both were added later: nothing above may change, or the seven stages already rendered stop fitting.
D0, DEPOT = 42.0, []; before = set(bpy.data.objects); dwhite, dsteel, dgrey = worn("dwhite", (.72, .7, .66), .4, .55, 1.2), worn("dsteel", (.34, .36, .39), .45, .6, 1.0, .6), pbr("concrete_floor_02", .32, "2k", (.94, .92, .9))
box(33, -16, -.3, 58, KERB - .9, .004, dgrey, "apron"); [box(x, -16, 0, x + .12, 7, .006, worn(f"lane{x}", (.62, .42, .02), .6, .7, .2)) for x in (36.2, 48.6)]
GX0, GX1, GY0, GY1, GZ = 36.4, 48.4, .7, 6.9, 5.35
box(GX0, GY0, GZ, GX1, GY1, GZ + .12, dwhite); [box(GX0 + .2 + k * .5, GY0 + .1, GZ - .03, GX0 + .23 + k * .5, GY1 - .1, GZ, dwhite) for k in range(24)]; [round_box(q, purple, .02) for q in ((GX0 - .05, GY0 - .08, GZ - .05, GX1 + .05, GY0 + .05, GZ + .75), (GX0 - .08, GY0, GZ - .05, GX0 + .05, GY1, GZ + .75), (GX1 - .05, GY0, GZ - .05, GX1 + .08, GY1, GZ + .75))]; box(GX0 - .06, GY0 - .095, GZ + .02, GX1 + .06, GY0 - .08, GZ + .1, line_m); words("FUEL DEPOT", (43.4, GY0 - .1, GZ + .43), .42, lit("dname", (1, .93, .88), 2.2))
for x in (GX0 + .4, 42.4, GX1 - .4): [box(x - .1, y - .1, 0, x + .1, y + .1, GZ, dsteel) for y in (4.75, 6.6)]; box(x - .07, GY0 + .1, GZ - .28, x + .07, GY1, GZ - .03, dsteel)
box(GX0 + .2, 4.55, 2.95, GX1 - .2, 6.5, 3.03, dsteel, "deck")  # the walkway the loader works from
for z in (3.5, 4.0): rod("rail", (GX0 + .2, 4.58, z), (GX1 - .2, 4.58, z), .02, pinkp if z > 3.8 else dsteel)
for k in range(13): x = GX0 + .2 + k * (GX1 - GX0 - .4) / 12; rod("post", (x, 4.58, 3.0), (x, 4.58, 4.0), .018, dsteel)
for k in range(11): box(GX1 - .1 + k * .24, 5.0, 2.7 - k * .27, GX1 + .16 + k * .24, 6.1, 2.74 - k * .27, dsteel, "stair")
for y in (5.0, 6.1): rod("string", (GX1 - .1, y, 2.8), (GX1 + 2.6, y, 0), .05, dsteel)
for i, (y, m) in enumerate(((5.25, pinkp), (5.6, worn("dyel", (.7, .4, .02), .35)), (5.95, dwhite))): wire("main", [(GX0 - 1.5, y + 2, .5), (GX0 + 1, y + .3, .5), (GX0 + 1.2, y, 1.2), (GX0 + 1.2, y, 3.9), (GX0 + 1.5, y, 4.25), (GX1 - .6, y, 4.25)], .075, m)
for x in (38.2, 43.9, 46.6): round_box((x - .28, 5.0, 3.03, x + .28, 5.5, 4.35), dwhite, .03); box(x - .2, 4.985, 3.8, x + .2, 5.0, 4.15, scr_m)
for x, t_ in ((43.9, "10000"),): words(t_, (x, 4.98, 3.97), .12, numb, 0, .001)
HX = D0 + .9; ARM = group("arm", [rod("drop", (0, 0, 0), (0, 0, 1.55), .06, alu), lathe("cone", [(0, -.02), (.1, -.02), (.17, .12), (.06, .2), (0, .2)], rubber, 48), rod("reach", (0, 0, 1.5), (0, 2.3, 1.75), .06, alu), lathe("joint", [(0, 1.4), (.1, 1.4), (.1, 1.62), (0, 1.62)], pinkp, 32), rod("handle", (-.3, .0, .75), (.3, .0, .75), .015, dark)], (HX, TY, 2.98))
for x in (37.9, 42.0, 46.1, 50.2, 54.3): o = lathe("store", [(0, 0), (1.8, 0), (1.8, 6.6), (1.74, 6.7), (0, 7.1)], dwhite, 96); o.location = (x, 9.3, 0); o = lathe("belt", [(1.81, 5.4), (1.815, 5.4), (1.815, 5.95), (1.81, 5.95)], pinkp, 96); o.location = (x, 9.3, 0); [setattr(lathe("seam", [(1.8, z), (1.812, z + .01), (1.8, z + .02)], dsteel, 96), "location", (x, 9.3, 0)) for z in (1.6, 3.2, 4.8)]
for x in (39.0, 45.4): box(x - .5, 3.5, GZ - .07, x + .5, 3.9, GZ - .035, lit("dcan", (1, .93, .8), 5)); lamp((x, 3.7, GZ - .1), (x, 2.6, 0), .9, 130, (1, .88, .7))
for x in (36.6, 48.2): lathe("bollard", [(0, 0), (.09, 0), (.09, 1.0), (.05, 1.06), (0, 1.07)], hazard, 32).location = (x, 1.0, 0)
wire("earth", [(44.6, 4.7, 1.3), (44.7, 4.35, .5), (44.5, 4.1, .6), (44.4, 4.0, .75)], .014, worn("earth", (.1, .4, .08), .5)); round_box((44.45, 4.68, 1.2, 44.8, 4.78, 1.6), worn("earthbox", (.1, .4, .08), .5), .02)
loader = person("attendant", (D0 + .25, .95, 0), 62, "phone", 20)
# The seal: a numbered plate on a steel loop through the handle of the outlet. In the tanker's own space, so it leaves with the tanker.
seal_m = paint("seal", (.95, .03, .16), .35, Emission_Color=(1, .03, .18, 1), Emission_Strength=.55)
for o in (wire("loop", [(-1.17, 1.24, .72), (-1.23, 1.3, .64), (-1.17, 1.31, .56), (-1.11, 1.3, .64), (-1.17, 1.24, .72)], .005, alu), round_box((-1.27, 1.3, .36, -1.07, 1.312, .565), seal_m, .005), words("K60301", (-1.17, 1.3135, .5), .047, white, 180, .001), *[box(-1.25 + k * .013, 1.312, .385, -1.25 + k * .013 + (.007 if k % 3 else .003), 1.3135, .45, dark) for k in range(13)], rod("grip", (-1.27, 1.22, .72), (-1.07, 1.22, .72), .012, dark)): o.parent = TANK
DEPOT = [o for o in bpy.data.objects if o not in before]; UNDER = [o for o in s.objects if o not in DEPOT and o.parent is None and 32.6 < o.location.x < 58.4 and .2 < o.location.y < 11.3 and o.instance_type == "COLLECTION"]; print("DEPOT", len(DEPOT), "grass away", len(UNDER))
LX, LY = DX - .64, DY - .02; KEYS = [round_box((LX - .2, LY - .135, DZ, LX + .2, LY + .135, DZ + .016), alu, .006)] + [box(LX - .175 + i * .027, LY - .02 + j * .027, DZ + .016, LX - .153 + i * .027, LY + .002 + j * .027, DZ + .0185, dark) for i in range(13) for j in range(5)] + [box(LX - .055, LY - .12, DZ + .016, LX + .055, LY - .045, DZ + .0166, dsteel)]
im = Image.new("RGB", (1520, 1000), (250, 247, 250)); d = ImageDraw.Draw(im); fo = lambda k: ImageFont.load_default(size=k); ink, pink_ = (24, 6, 30), (190, 8, 76)
d.rectangle((0, 0, 1520, 120), fill=(42, 16, 48)); d.text((56, 24), "Odwira Fuels", fill=(250, 244, 250), font=fo(62), stroke_width=2, stroke_fill=(250, 244, 250)); d.text((1464, 38), "Today's accounts", fill=(225, 212, 232), font=fo(54), stroke_width=1, stroke_fill=(225, 212, 232), anchor="ra")
for k, (a_, n_, c_) in enumerate((("Fuel sold", "33,000", ink), ("Cash for the bank", "32,800", ink), ("Attendant is short", "200", pink_), ("Transporter owes", "50 L", pink_), ("Lost from the tank", "60 L", pink_))):
    y = 158 + k * 132; d.text((56, y + 8), a_, fill=ink, font=fo(76), stroke_width=3, stroke_fill=ink); d.text((1464, y + 4), n_, fill=c_, font=fo(84), anchor="ra", stroke_width=3, stroke_fill=c_); d.line((56, y + 118, 1464, y + 118), fill=(226, 216, 230), width=3)
d.rounded_rectangle((40, 842, 1480, 968), 30, fill=(222, 243, 226)); d.text((80, 864), "Every cedi and litre has a place", fill=(8, 62, 28), font=fo(66), stroke_width=2, stroke_fill=(8, 62, 28)); d.line((1370, 905, 1398, 932, 1444, 876), fill=(18, 110, 54), width=13, joint="curve")
im.save(CACHE / "books.png"); books_m = mat("books", (0, 0, 0), .7); q = books_m.node_tree.nodes.new("ShaderNodeTexImage"); q.image = bpy.data.images.load(str(CACHE / "books.png")); books_m.node_tree.links.new(q.outputs[0], books_m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"]); books_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .9; books_m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = .1
glass = mesh("books", [(-.188, -.012, -.0006), (.188, -.012, -.0006), (.188, -.259, -.0006), (-.188, -.259, -.0006)], [(0, 1, 2, 3)], books_m, 0); uv = glass.data.uv_layers.new(name="u")
for li in glass.data.loops: q = glass.data.vertices[li.vertex_index].co; uv.data[li.index].uv = ((q.x + .188) / .376, (-q.y - .012) / .247)
LID = group("lid", [round_box((-.2, -.27, 0, .2, 0, .008), alu, .0035), glass], (LX, LY + .133, DZ + .0185)); LAPTOP = KEYS + list(LID.children)

# ---------- Light: one place's real skies, morning to night. The sun comes from the camera's side, so it reaches into the cut.
SKIES = [("qwantani_morning_puresky", 204, .62), ("qwantani_noon_puresky", 270, .85), ("qwantani_dusk_1_puresky", 253, .42), ("qwantani_dusk_2_puresky", 247, .12)]
w = bpy.data.worlds.new("day"); s.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); out = nt.nodes.new("ShaderNodeOutputWorld"); co = nt.nodes.new("ShaderNodeTexCoord"); last, BG = None, []
for id_, turn, k in SKIES:
    e, m, b = nt.nodes.new("ShaderNodeTexEnvironment"), nt.nodes.new("ShaderNodeMapping"), nt.nodes.new("ShaderNodeBackground"); e.image = bpy.data.images.load(grab(files(id_)["hdri"]["4k"]["hdr"]["url"], f"hdri/{id_}_4k.hdr")); m.inputs["Rotation"].default_value[2] = R(turn); nt.links.new(co.outputs["Generated"], m.inputs[0]); nt.links.new(m.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], b.inputs[0]); BG.append((b, k)); p = b.outputs[0]
    if last: ad = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(last, ad.inputs[0]); nt.links.new(p, ad.inputs[1]); p = ad.outputs[0]
    last = p
nt.links.new(last, out.inputs[0]); sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); s.collection.objects.link(sun); sun.data.angle = R(.9)
# hour: 0 morning, 1 noon, 2 late sun, 3 night. from the zenith, round, power, colour
SUN = [(0, 78, -78, 6.2, (1, .58, .28)), (.5, 71, -66, 6, (1, .72, .44)), (1, 38, -24, 4.8, (1, .95, .87)), (1.6, 60, 34, 4.4, (1, .8, .55)), (2, 77, 62, 5.5, (1, .5, .21)), (2.5, 86, 55, .6, (1, .42, .2)), (3, 90, 58, 0, (1, .4, .2))]
AIR = [(0, .55, (.52, .33, .26)), (1, .2, (.66, .74, .86)), (2, .4, (.6, .4, .28)), (2.6, .6, (.2, .15, .19)), (3, .7, (.035, .04, .075))]
def haze_by(h):
    for p, q in zip(AIR, AIR[1:]):
        if h <= q[0]: t = (h - p[0]) / (q[0] - p[0]); return mix(p[1], q[1], t), [mix(x, y, t) for x, y in zip(p[2], q[2])]
    return AIR[-1][1:]
def by_hour(h):
    for p, q in zip(SUN, SUN[1:]):
        if h <= q[0]: t = (h - p[0]) / (q[0] - p[0]); return [mix(x, y, t) for x, y in zip(p[1:], q[1:])]
    return SUN[-1][1:]
EMIT = [(m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], d, e) for n_, d, e in (("can", .12, 1), ("name", .3, 1), ("pn", .35, .9), ("grade", .35, 1), ("grade2", .35, 1), ("head", .3, 2)) for m in bpy.data.materials if m.name.split(".")[0] == n_]; EMIT = [(q, q.default_value * d, q.default_value * e) for q, d, e in EMIT]

# ---------- The camera. at, aim, lens, f-stop, exposure, hour; tall screens get their own framing.
P3 = Vector
STOPS = [dict(zip(("at", "aim", "lens", "stop", "ev", "hour", "tall"), q)) for q in (
    ((39.4, -4.9, 1.15), (43.0, 2, 1.75), 26, 8, .1, 0, ((43.1, -6.2, 1.2), (43.3, 2, 1.75), 27)),                # the depot: loaded and sealed
    ((-1.9, -10.2, .75), (3.9, 0, .55), 28, 11, .1, 0, ((1.6, -9.6, .8), (3.3, 0, .55), 28)),                     # the station, sliced
    ((.5, -6.4, .4), (2.5, 0, -.62), 26, 4, .1, .25, ((1.5, -6.0, .45), (2.6, 0, -.6), 28)),                      # the morning dip
    ((-.8, -9.2, .55), (3.4, 0, -.05), 27, 8, .0, .8, ((2.0, -9.4, .7), (3.7, 0, .0), 28)),                       # the truck
    ((CARX + .75, .02, 1.3), (CARX + 1.72, 2.0, .98), 27, 2.8, .1, 1.15, ((CARX + .95, -.3, 1.08), (CARX + 1.75, 2.0, .84), 27)),  # the nozzle
    ((DX - .2, DY - 1.5, 1.56), (DX + .24, DY + .25, 1.16), 26, 4, .35, 1.95, ((DX + .1, DY - 1.55, 1.8), (DX + .26, DY + .02, 1.08), 28)),  # the money
    ((2.2, -4.0, -1.0), (2.5, 0, -1.58), 28, 5.6, .3, 2.0, ((2.5, -4.3, -1.0), (2.75, 0, -1.55), 28)),              # the tank, short
    ((1.7, -7.7, .85), (4.75, 0, .35), 27, 11, .65, 2.9, ((3.6, -8.9, .85), (4.6, 0, .25), 28)),
    ((DX - .74, DY - .98, 1.38), (DX - .5, DY + .12, 1.1), 28, 5.6, .2, 2.9, ((DX - .6, DY - 1.12, 1.5), (DX - .58, DY + .1, 1.03), 28)))]                      # the day in the accounts
for q in STOPS:
    if TALL: q["at"], q["aim"], q["lens"] = q["tall"]
    q["at"], q["aim"] = P3(q["at"]), P3(q["aim"])
VIA = [[(33, -8.5, 2.3), (12, -11.6, 2.0)], [(-1, -8.4, .6)], [(-.2, -8, .45)], [(3.2, -4.4, .95)], [(5.0, 1.5, 1.55)], [(4.9, .8, 1.45), (4.75, -2.8, .75)], [(2.0, -6.0, .05)], [(4.55, -2.6, 1.25), (4.5, 1.3, 1.5)]]
AIMS = {0: [(27, 2, 1.7), (11, 1, 1.1)], 7: [(4.3, 1.2, 1.1), (4.1, 4.2, 1.12)], 5: [(4.95, 4.8, 1.3), (4.3, 1.4, .35)]}  # back out of the booth with the pumps in view, and only then look down
def flow(x): x = max(0.0, min(1.0, x)); return x * x * x * (x * (x * 6 - 15) + 10)
def where(f): i, r = divmod(f, LOOP + MOVE); return (i, 0.0, r) if r < LOOP else (i, flow((r - LOOP + 1) / (MOVE + 1)), r - LOOP)
def bend(P, u):
    P = [Vector(p) for p in P]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; pts = []
    for p0, p1, p2, p3 in zip(P, P[1:], P[2:], P[3:]): pts += [.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3) for t in (k / 24 for k in range(24))]
    pts.append(P[-2]); d = [0]
    for p, q in zip(pts, pts[1:]): d.append(d[-1] + (q - p).length)
    g = u * d[-1]; k = next((k for k in range(len(d) - 1) if d[k + 1] >= g), len(d) - 2); return pts[k].lerp(pts[k + 1], (g - d[k]) / max(1e-6, d[k + 1] - d[k]))
def shot(f):
    """Camera at a frame. A rest drifts out and back the same way, so its second half is its first half backwards and need not be rendered."""
    i, u, r = where(f); A = STOPS[i]
    if not u: at, aim = A["at"], A["aim"]; far = (aim - at).length; right = (aim - at).cross(Vector((0, 0, 1))).normalized(); k = (1 - math.cos(2 * math.pi * r / LOOP)) / 2 * far * .022; return at + right * k + Vector((0, 0, k * .2)), aim, A["lens"], A["stop"], A["ev"], A["hour"], far
    B = STOPS[i + 1]; at = bend([A["at"], *VIA[i], B["at"]], u); va, vb = A["aim"] - A["at"], B["aim"] - B["at"]; far = mix(va.length, vb.length, u); d = va.normalized().slerp(vb.normalized(), u, vb.normalized()) if i in (3, 4) else (bend([A["aim"], *AIMS.get(i, ()), B["aim"]], u) - at).normalized(); q = lambda n: mix(A[n], B[n], u); return at, at + d * far, q("lens"), 1 / mix(1 / A["stop"], 1 / B["stop"], u), q("ev"), q("hour"), far
cam = camera(30, 4); cam.data.clip_end = 9000; cam.data.clip_start = .03; s.render.motion_blur_shutter = .25; s.render.fps = 24
def part(u, p, q): return flow((u - p) / (q - p))

def state(f):
    """The day's facts at a frame: litres in the petrol tank, where the vehicles are, how much of each gap shows."""
    i, u, r = where(f); rest = (1 - math.cos(2 * math.pi * r / LOOP)) / 2 if not u else 0; o = dict(v=(12000, 12000, 12000, 21950, 19750, 19750, 19690, 19690, 19690)[i], truck=(D0, 60, 60, TKX, -60, -60, 60, 10.7, 10.7)[i], taxi=(CARX, CARX, -60, 60, CARX, -60, -60, -60, -60)[i], gap=(0, 0, 0, 1, 0, 0, 1, 1, 1)[i], hose=(0, 0, 0, 1, 0, 0, 0, 0, 0)[i], gun=(1, 1, 0, 0, 1, 0, 0, 0, 0)[i], tag=(0, 0, 0, 0, 0, 0, 0, 1, 0)[i], lift=(0, 0, .3, 0, 0, 0, 0, 0, 0)[i] * rest, stream=0, rest=rest, stir=0, arm=0, lid=1 if i == 8 else 0)
    if u:
        if i == 1: o.update(taxi=mix(CARX, -20, part(u, .18, .95)), gun=1 - part(u, 0, .18))
        if i == 2: o.update(v=mix(12000, 21950, part(u, .48, .97)), truck=mix(20, TKX, 1 - (1 - min(1, u / .42)) ** 2), hose=part(u, .42, .5), stream=1 if .49 < u < .965 else 0, gap=part(u, .72, .97), stir=math.sin(math.pi * min(1, max(0, (u - .48) / .52))))
        if i == 3: o.update(v=mix(21950, 19750, part(u, .1, .9)), truck=mix(TKX, -20, part(u, .08, .72)), hose=1 - part(u, 0, .08), gap=1 - part(u, 0, .12), taxi=mix(20, CARX, 1 - (1 - min(1, max(0, (u - .28) / .52))) ** 2), gun=part(u, .82, 1))
        if i == 4: o.update(taxi=mix(CARX, -20, part(u, .18, .85)), gun=1 - part(u, 0, .18))
        if i == 5: o.update(v=mix(19750, 19690, u), gap=part(u, .7, .97))
        if i == 6: o.update(truck=mix(34, 10.7, 1 - (1 - min(1, u / .72)) ** 2), tag=part(u, .75, 1))
        if i == 0: o.update(arm=part(u, 0, .1), truck=D0 - 8 * max(0, (u - .1) / .9) ** 2)
        if i == 7: o.update(tag=1 - part(u, .1, .45), lid=part(u, .4, .9))
    return o
def move(f):
    o = state(f); TANK.location = (o["truck"], TY, 0); TAXI.location = (o["taxi"], CARY, 0); CARKIT.location = (o["taxi"] - CARX, 0, 0); gun_at(o["gun"]); DIP.location = (STICK, .02, BOT + .01 + o["lift"]); ARM.location = (HX, TY, 2.98 + 1.0 * o["arm"]); LID.rotation_euler = (R(-106 * o["lid"]), 0, 0)
    for q, ax, sign, rad, n_ in WHEELS: q.rotation_euler[ax] = sign * ((o["truck"], o["taxi"])[n_] / rad)
def set_frame(f):
    f = int(f); i, u, r = where(f); at, aim, lens, stop, ev, hour, far = shot(f); cam.data.lens = lens; cam.data.shift_x = 0 if TALL else -.13; cam.data.shift_y = -.005 if TALL else 0; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = stop; cam.data.dof.focus_distance = far; moving = [cam, TANK, TAXI, CARKIT, DIP, GUN, ARM]; turning = [q[0] for q in WHEELS] + [GUN, flap, LID]; [setattr(q, "hide_render", i != 0) for q in DEPOT]; [setattr(q, "hide_render", i == 0) for q in UNDER]; [setattr(q, "hide_render", i != 8 and not (i == 7 and u)) for q in LAPTOP]
    for o in moving + turning: o.animation_data_clear()
    look(cam, at, aim); move(f); s.render.use_motion_blur = u > 0
    if u:
        prev = None
        for k, q in ((0, f - 1), (1, f), (2, f + 1)):
            q = max(0, min(TOTAL - 1, q)); p = shot(q); look(cam, p[0], p[1]); e = cam.rotation_euler.copy(); move(q)
            if prev: e.make_compatible(prev)
            cam.rotation_euler = e; prev = e; cam.keyframe_insert("rotation_euler", frame=k)
            for o in moving: o.keyframe_insert("location", frame=k)
            for o in turning: o.keyframe_insert("rotation_euler", frame=k)
        s.frame_set(1)
    o = state(f); depth = height(o["v"]); ph = 2 * math.cos(2 * math.pi * r / LOOP) if not u else 2 + 6 * math.pi * u; fill("petrol", TX[0], depth, ph, .007 + .022 * o["stir"], petrol); fill("diesel", TX[1], height(16500), ph * 1.0 + 1, .006, diesel)
    for q, d in zip(skins, (depth, height(16500))): q.location.z = BOT + d
    WETB.scale.z = depth + .002; MARKB.location.z = depth; band.location.z = BOT + depth + .008; MISS.inputs[0].default_value = GOAL.inputs[0].default_value = o["gap"]; band.hide_render = goal.hide_render = o["gap"] <= 0; MISSE.inputs[1].default_value = mix(.95, .45, max(0, hour - 1.9)); GOAL.inputs[0].default_value = o["gap"]
    TAG.inputs[0].default_value = o["tag"]; TAGE.inputs[1].default_value = .5
    for q in tags: q.hide_render = o["tag"] <= 0
    FUELHOSE.data.bevel_factor_end = max(.001, o["hose"]); FUELHOSE.hide_render = o["hose"] <= 0;
    z = BOT + depth; STREAM.location = (FILL, .035, z - .05); STREAM.scale = (1, 1, max(.01, AX + RAD - .33 - z)); STREAM.hide_render = not o["stream"]
    s.view_settings.exposure = ev; j = min(2, int(hour)); t = hour - j
    for n_, (b, k) in enumerate(BG): b.inputs[1].default_value = k * ((1 - t) if n_ == j else t if n_ == j + 1 else 0)
    el, az, power, col = by_hour(hour); sun.rotation_euler = (R(el), 0, R(az)); sun.data.energy = power; sun.data.color = col; night = max(0, min(1, (hour - 1.9) / .7))
    for q in CAN: q.data.energy = mix(12, 135, night)
    front.data.energy = mix(0, 420, night); face.data.energy = mix(9, 26, night); warm.data.energy = mix(45, 80, night); thick, tone = haze_by(hour); T["haze"].inputs[1].default_value = T["m1"].inputs[1].default_value = T["THICK"] * thick * 2.4; T["em"].inputs["Color"].default_value = (*tone, 1)
    for d, e in TOWNLAMPS: d.energy = e * night
    for q, e in TOWNEMIT: q.default_value = e * max(.12, night)
    for q, lo, hi in EMIT: q.default_value = mix(lo, hi, night)
    hose_at(o["gun"]); pose(o["rest"]); CASHIER.pose(o["rest"] if i in (5, 8) else 0); bpy.context.view_layer.update()
def clear_way():
    """Says where the camera comes nearer than half a metre to anything, or passes through it."""
    n_ = 0
    for f in range(LOOP, TOTAL - 1):
        if where(f)[0] not in (0, 7) or not where(f)[1]: continue  # the other moves were checked when they were rendered
        set_frame(f); dg = bpy.context.evaluated_depsgraph_get(); p = shot(f)[0]
        for d in (shot(f + 1)[0] - p, *(Vector(q) * .5 for q in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, -1), (0, 0, 1)))):
            hit, w_, _, _, o_, _ = s.ray_cast(dg, p, d.normalized(), distance=max(.05, d.length)) if d.length > 1e-5 else (0,) * 6
            if hit: n_ += 1; print("CLOSE", f, round(where(f)[0] + where(f)[1], 2), o_.name, round((w_ - p).length, 2), [round(q, 1) for q in p]); break
    print("way checked,", n_, "close")
if a.shot == "check": set_frame(0); clear_way(); a.frames = "0"; a.shot = "film"
if a.shot == "stops": a.frames = ",".join(str(int(float(i)) * (LOOP + MOVE) + (LOOP + round(float(i) % 1 * MOVE) if "." in i else 0)) for i in a.frames.split(","))
a.shot = "t" if TALL else "w"; s.frame_set(1); print("OBJECTS", len(s.objects)); render(a, lambda t: set_frame(round(t * (TOTAL - 1))), TOTAL)

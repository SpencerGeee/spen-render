"""A Ghanaian trotro, built from its measurements. van() returns (holder, wheels, lights); it faces +x, stands on z = 0, 1 unit = 1 m."""
from kit import *
import bmesh
L0, L1, HW, BELT, ROOF, WR = -2.72, 2.72, .985, 1.27, 2.36, .335
AX = (-1.72, 1.78)
# Side view, from the back bumper round: a short nose, a raked windscreen, a flat roof.
SIDE = [(L0, .36), (L0 - .02, 1.2), (L0 + .1, 2.2), (L0 + .26, ROOF - .02), (.0, ROOF + .03), (1.36, ROOF), (1.62, ROOF - .1), (2.2, 1.34), (2.56, 1.2), (2.7, 1.0), (L1, .72), (L1, .36)]
def half(z): return HW - max(0, z - BELT) * .1
def front(z):
    """How far forward the nose reaches at this height."""
    r = SIDE[6:]
    for (x0, z0), (x1, z1) in zip(r, r[1:]):
        if z1 <= z <= z0: return x0 + (x1 - x0) * (z0 - z) / max(1e-6, z0 - z1)
    return L1
def back(z):
    r = SIDE[:4]
    for (x0, z0), (x1, z1) in zip(r, r[1:]):
        if z0 <= z <= z1: return x0 + (x1 - x0) * (z - z0) / max(1e-6, z1 - z0)
    return L0
def rounded(pts, r, n=5):
    out = []
    for i, p in enumerate(pts):
        a, b, c = Vector(pts[i - 1]), Vector(p), Vector(pts[(i + 1) % len(pts)]); u, v = (a - b), (c - b); k = min(r, u.length * .45, v.length * .45); s, e = b + u.normalized() * k, b + v.normalized() * k
        out += [tuple((1 - t) ** 2 * s + 2 * t * (1 - t) * b + t * t * e) for t in (j / n for j in range(n + 1))]
    return out
def van(plate="GT 4821-20", words="Nyame Adom"):
    hold = bpy.data.objects.new("van", None); bpy.context.collection.objects.link(hold); parts = []
    def keep(o): o.parent = hold; parts.append(o); return o
    white, red = mat("vanwhite", (.66, .65, .60), .28, 0, Coat_Weight=.7, Coat_Roughness=.08), mat("vanred", (.25, .028, .012), .3, 0, Coat_Weight=.7, Coat_Roughness=.08)
    yellow, black, rub = mat("vanyellow", (.62, .235, .003), .32, 0, Coat_Weight=.6), mat("vanblack", (.012, .012, .014), .5), mat("rubber", (.018, .018, .019), .82)
    glass = mat("vanglass", (.016, .024, .027), .045, 0, Specular_IOR_Level=.8, Coat_Weight=1, Coat_Roughness=.02); steel, dust = mat("vansteel", (.55, .55, .56), .3, .9), mat("under", (.03, .028, .026), .9)
    lampw = mat("vanlamp", (.9, .9, .88), .12, 0, Emission_Color=(1, .86, .62, 1), Emission_Strength=0, Coat_Weight=1); lampr, lampa = mat("vantail", (.5, .012, .008), .16, 0, Emission_Color=(1, .03, .01, 1), Emission_Strength=0, Coat_Weight=1), mat("vanamber", (.85, .25, .02), .16, 0, Coat_Weight=1)
    # The body: the side view pushed out to both sides, pulled in above the belt, edges rounded, wheel arches cut.
    P = rounded(SIDE, .09, 4)
    for x in sorted(AX, reverse=True): P += [(x + math.cos(R(q)) * (WR + .085), max(.36, WR + .02 + math.sin(R(q)) * (WR + .085))) for q in range(0, 181, 10)]
    n = len(P); me = bpy.data.meshes.new("body"); bm = bmesh.new()
    a, b = [bm.verts.new((x, -1, z)) for x, z in P], [bm.verts.new((x, 1, z)) for x, z in P]; bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(n): j = (i + 1) % n; bm.faces.new((a[i], b[i], b[j], a[j]))
    for z in (BELT,): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1))
    # Simple faces around each arch, so the flank is filled cleanly. Only below the band: higher up the cuts would reach the rounded bonnet.
    top = WR * 2 + .16; bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, top), plane_no=(0, 0, 1))
    low = lambda: [g for g in bm.verts if g.co.z < top + 1e-4] + [g for k in (bm.edges, bm.faces) for g in k if all(v.co.z < top + 1e-4 for v in g.verts)]
    for x in AX:
        for q in (-1, 1): bmesh.ops.bisect_plane(bm, geom=low(), plane_co=(x + q * (WR + .12), 0, 0), plane_no=(1, 0, 0))
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4 and all(v.co.z < top + 1e-4 for v in f.verts)])
    for v in bm.verts: v.co.y *= half(v.co.z)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); rim = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .9 and abs(e.verts[0].co.y - e.verts[1].co.y) < .3 and not any(math.hypot(v.co.x - x, v.co.z - WR - .02) < WR + .1 for v in e.verts for x in AX)]
    bmesh.ops.bevel(bm, geom=rim, offset=.075, segments=5, profile=.6, affect="EDGES"); bm.to_mesh(me); bm.free(); me.materials.append(white); me.materials.append(dust)
    for f in me.polygons:
        if abs(f.normal.y) < .5 and f.center.z < .85 and abs(f.center.x) < 2.5: f.material_index = 1
    body = bpy.data.objects.new("body", me); bpy.context.collection.objects.link(body); keep(body)
    for x in AX:
        for y in (-1, 1):
            pts = [(x + math.cos(R(q)) * (WR + .1), y * (half(WR) - .005), WR + .02 + math.sin(R(q)) * (WR + .1)) for q in range(-8, 189, 7)]; keep(wire("lip", pts, .026, black))
    soft(body, 32)
    def side(poly, m, y, off=.004, r=.05, name="pane"):
        """A flat shape in side view, laid on the van's flank."""
        q = rounded(poly, r) if r else poly; v = [(x, y * (half(z) + off), z) for x, z in q]; return keep(mesh(name, v, [tuple(range(len(v)))], m, 0))
    def nose(poly, m, at, off=.004, r=.05, name="pane"):
        q = rounded(poly, r) if r else poly; s = 1 if at is front else -1; v = [(at(z) + s * off, y, z) for y, z in q]; return keep(mesh(name, v, [tuple(range(len(v)))], m, 0))
    bandz = lambda x: .93 + .17 * max(0, min(1, (x + 2.4) / 4.2)) ** 2
    for y in (-1, 1):
        xs = [L0 + .06 + i * .13 for i in range(39)]; keep(mesh("band", [p for x in xs for p in ((x, y * (half(bandz(x) - .1) + .0035), bandz(x) - .12), (x, y * (half(bandz(x)) + .0035), bandz(x) + .06))], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(38)], red, 0))
        keep(mesh("pin", [p for x in xs for p in ((x, y * (half(.8) + .0037), bandz(x) - .19), (x, y * (half(.8) + .0037), bandz(x) - .155))], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(38)], yellow, 0))
        # Commercial vehicles carry yellow on the four corners.
        side([(L0 + .07, .42), (L0 + .07, .72), (L0 + .5, .72), (L0 + .5, .42)], yellow, y, .005, .02); side([(2.3, .72), (2.3, .98), (2.62, .92), (2.64, .72)], yellow, y, .005, .02)
        W = [[(1.02, 1.3), (1.02, 2.1), (1.5, 2.1), (2.02, 1.42), (2.02, 1.3)], [(-.02, 1.3), (-.02, 2.1), (.9, 2.1), (.9, 1.3)], [(-1.18, 1.3), (-1.18, 2.1), (-.14, 2.1), (-.14, 1.3)], [(-2.42, 1.3), (-2.4, 2.08), (-1.3, 2.1), (-1.3, 1.3)]]
        for w in W:
            cx, cz = sum(p[0] for p in w) / len(w), sum(p[1] for p in w) / len(w); side([(cx + (x - cx) * 1.05, cz + (z - cz) * 1.075) for x, z in w], rub, y, .003, .1); side(w, glass, y, .008, .08)
        for x0, x1 in ((-.72, -.7), (.42, .44)): side([(x0, 1.32), (x0, 2.08), (x1, 2.08), (x1, 1.32)], rub, y, .0095, 0)
        for x in ([.96, 2.08] if y > 0 else [.96, 2.08, -.08, -1.24]): side([(x - .005, .5), (x - .005, 2.18 if x < 2 else 1.3), (x + .005, 2.18 if x < 2 else 1.3), (x + .005, .5)], rub, y, .0045, 0)
        if y < 0: keep(box(-2.5, y * (HW + .012) - .012, 1.235, -.1, y * (HW + .012) + .012, 1.262, steel))
        for x in ((1.12,) if y > 0 else (1.12, -.02)): keep(box(x - .02, y * (HW + .02) - .014, 1.13, x + .15, y * (HW + .02) + .014, 1.17, black))
        keep(box(-1.24, y * HW - .016, .52, 1.3, y * HW + .016, .575, black)); q = 2.08; keep(wire("arm", [(q, y * .9, 1.36), (q + .1, y * 1.1, 1.4), (q + .1, y * 1.17, 1.52)], .014, black)); mr = keep(box(q + .06, y * 1.17 - .085, 1.48, q + .12, y * 1.17 + .085, 1.8, black)); keep(box(q + .053, y * 1.17 - .07, 1.5, q + .06, y * 1.17 + .07, 1.78, steel))
    nose([(-.8, 1.4), (-.7, 2.17), (.7, 2.17), (.8, 1.4)], rub, front, .004, .11); nose([(-.765, 1.435), (-.67, 2.14), (.67, 2.14), (.765, 1.435)], glass, front, .009, .09)
    nose([(-.74, 1.4), (-.7, 2.12), (.7, 2.12), (.74, 1.4)], rub, back, .004, .1); nose([(-.7, 1.44), (-.665, 2.085), (.665, 2.085), (.7, 1.44)], glass, back, .009, .08); keep(box(L0 - .035, -.006, .5, L0 - .015, .006, 1.2, rub))
    for s in (-1, 1): keep(wire("wiper", [(front(1.41) + .02, .1 * s - .28, 1.41), (front(1.62) + .022, .1 * s + .18, 1.62)], .008, black))
    nose([(-.6, .8), (-.58, .985), (.58, .985), (.6, .8)], black, front, .006, .04)
    for i in range(4): keep(box(front(.82 + i * .045) + .004, -.55, .815 + i * .045, front(.82 + i * .045) + .02, .55, .826 + i * .045, steel))
    for y in (-1, 1):
        nose([(y * .6, .69), (y * .6, 1.005), (y * .895, .985), (y * .915, .69)][::y], black, front, .008, .03); nose([(y * .62, .78), (y * .62, .99), (y * .88, .97), (y * .9, .78)][::y], lampw, front, .012, .03); nose([(y * .62, .7), (y * .62, .765), (y * .9, .765), (y * .9, .7)][::y], lampa, front, .01, .01)
        nose([(y * .8, .8), (y * .8, 1.16), (y * .93, 1.16), (y * .93, .8)][::y], lampr, back, .008, .02); nose([(y * .8, 1.17), (y * .8, 1.26), (y * .92, 1.26), (y * .92, 1.17)][::y], lampa, back, .008, .01)
    fb = keep(box(L1 - .06, -.97, .37, L1 + .09, .97, .58, black)); rb = keep(box(L0 - .1, -.96, .37, L0 + .06, .96, .55, black))
    for o in (fb, rb): m = o.modifiers.new("r", "BEVEL"); m.width = .035; m.segments = 4
    py = mat("plate", (.86, .6, .04), .4)
    def text(t, at, size, m, turn, tilt=90): c = bpy.data.curves.new(t, "FONT"); c.body = t; c.size = size; c.extrude = .0015; c.align_x = c.align_y = "CENTER"; c.materials.append(m); o = bpy.data.objects.new(t, c); bpy.context.collection.objects.link(o); o.location = at; o.rotation_euler = (R(tilt), 0, R(turn)); return keep(o)
    for x, t in ((L1 + .092, 90), (L0 - .102, -90)): s = 1 if t > 0 else -1; keep(box(x - .004, -.25, .42, x + .004, .25, .535, py)); text(plate, (x + s * .006, 0, .478), .098, black, t)
    lean = math.degrees(math.atan2(back(2.02) - back(1.44), .58)); text(words, (back(1.98) - .013, 0, 1.98), .17, mat("letters", (.92, .6, .06), .4), -90, 90 - lean); text(words, (front(2.06) + .012, 0, 2.06), .13, mat("letters2", (.9, .88, .8), .4), 90, 90 - math.degrees(math.atan2(.58, .76)))
    # Roof rack, loaded the way it leaves the station.
    for y in (-.62, .62): keep(wire("rail", [(-2.3, y, ROOF + .2), (.9, y, ROOF + .2)], .018, black))
    for i in range(6):
        x = -2.3 + i * .64; keep(wire("bar", [(x, -.62, ROOF + .2), (x, -.62, ROOF + .05), (x, .62, ROOF + .05), (x, .62, ROOF + .2)], .014, black))
    sack, blue, green = mat("sack", (.55, .43, .27), .9), mat("tarp", (.035, .12, .34), .55), mat("basin", (.05, .28, .14), .35)
    for x, y, sx, sy, sz, m, t in ((-1.85, -.24, .42, .27, .16, sack, 6), (-1.8, .3, .4, .25, .15, sack, -9), (-1.1, .1, .3, .42, .19, blue, 4), (-.45, -.22, .36, .24, .14, sack, 14)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16); o = bpy.context.object; o.name = "load"; o.data.materials.append(m)
        for v in o.data.vertices: v.co = Vector([math.copysign(abs(c) ** .55, c) for c in v.co])
        o.scale = (sx, sy, sz); o.location = (x, y, ROOF + .07 + sz); o.rotation_euler = (0, 0, R(t)); soft(o, 60); keep(o)
    o = keep(lathe("basin", [(0, 0), (.2, 0), (.31, .2), (.33, .2), (.33, .185), (.21, .02), (0, .02)], green, 64)); o.location = (-.4, .32, ROOF + .07)
    wheels = []
    for x in AX:
        for y in (-1, 1):
            w = bpy.data.objects.new("wheel", None); bpy.context.collection.objects.link(w); w.parent = hold; w.location = (x, y * (HW - .115), WR); wheels.append(w)
            t = lathe("tyre", [(.2, -.1), (.27, -.112), (.315, -.1), (WR, -.075), (WR, .075), (.315, .1), (.27, .112), (.2, .1)], rub, 72); d = lathe("rim", [(0, .05), (.06, .062), (.075, .035), (.13, .02), (.17, .045), (.2, .095), (.21, .1), (.21, -.09), (0, -.09)], steel, 72)
            for q in (t, d): q.rotation_euler = (R(-90 * y), 0, 0); q.parent = w; parts.append(q)
            for k in range(6): h = box(-.028, -.008, .1, .028, .008, .15, black); h.location = (0, 0, 0); e = bpy.data.objects.new("hole", None); bpy.context.collection.objects.link(e); e.parent = w; e.location = (0, y * .036, 0); e.rotation_euler = (0, R(k * 60), 0); h.parent = e
    keep(box(L0 + .2, -.8, .28, L1 - .3, .8, .42, dust)); lights = []
    for y in (-.75, .75): d = bpy.data.lights.new("beam", "SPOT"); d.energy = 0; d.spot_size = R(62); d.spot_blend = .7; d.shadow_soft_size = .06; d.color = (1, .84, .6); o = bpy.data.objects.new("beam", d); bpy.context.collection.objects.link(o); o.parent = hold; o.location = (L1 + .1, y, .88); o.rotation_euler = (R(84), 0, R(-90)); lights.append(o)
    return hold, wheels, (lampw, lampr, lights)
def wire(name, pts, r, m):
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 4; s = c.splines.new("POLY"); s.points.add(len(pts) - 1)
    for q, p in zip(s.points, pts): q.co = (*p, 1)
    c.materials.append(m); c.use_fill_caps = True; o = bpy.data.objects.new(name, c); bpy.context.collection.objects.link(o); return o
def glow(lights, k):
    """0 by day, 1 at night."""
    w, r, beams = lights; w.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 26 * k; r.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 5 * k
    for b in beams: b.data.energy = 900 * k
if __name__ == "__main__":
    a = args(); s = reset(); sky("qwantani_morning_puresky", "2k", .55, 40); plane(200, pbr("aerial_asphalt_01", .25)); h, _, lt = van(); glow(lt, .04); cam = camera(48, 8); cam.data.dof.use_dof = False; s.view_settings.exposure = .1
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); s.collection.objects.link(sun); sun.data.energy = 2.4; sun.data.angle = R(2); sun.rotation_euler = (R(48), 0, R(-40))
    V = {0: ((5.2, -3.4, 1.1), (.8, 0, .8)), 1: ((-7.4, -4.6, 2.2), (0, 0, 1.15)), 2: ((1.2, -9.2, 1.5), (0, 0, 1.15)), 3: ((8.4, 1.2, 1.2), (0, 0, 1.15))}
    a.shot = "van"; tot = 4; render(a, lambda t: look(cam, *V[round(t * 3)]), tot)

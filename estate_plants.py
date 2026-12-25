"""Trees and plants for the web: one atlas drawn from modelled leaves, and light meshes of leaf cards that carry wind weights.
Attributes: COLOR_0 = shade inside the crown; _WIND = (how far it sways, phase). Every plant stands on the origin."""
import random, math, sys
import numpy as np
from kit import *
from PIL import Image, ImageFilter

s = reset(); OUT = ROOT / "out"; OUT.mkdir(exist_ok=True); S = 4.0  # The atlas is a 4 by 4 square seen from above.
q = random.Random(7); U = q.uniform

def geo(name, v, f, c, m):
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update(); a = me.color_attributes.new("col", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.asarray([(*x, 1) for x in c], "f").ravel()); me.materials.append(m)
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o

def flat(tex=None, tint=(1, 1, 1)):
    """Shows its own colour, darker where leaves crowd each other."""
    m = bpy.data.materials.new("flat"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); e, o_ = n.new("ShaderNodeEmission"), n.new("ShaderNodeOutputMaterial"); l.new(e.outputs[0], o_.inputs[0])
    if tex:
        t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(grab(files(tex)["Diffuse"]["1k"]["jpg"]["url"], f"tex/{tex}_Diffuse_1k.jpg")); col = t.outputs[0]
        x = n.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; l.new(col, x.inputs[6]); x.inputs[7].default_value = (*tint, 1); l.new(x.outputs[2], e.inputs[0])
    else:
        a, ao, x = n.new("ShaderNodeVertexColor"), n.new("ShaderNodeAmbientOcclusion"), n.new("ShaderNodeMix"); a.layer_name = "col"; ao.inputs["Distance"].default_value = .12; ao.samples = 8
        x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = .8; l.new(a.outputs[0], x.inputs[6]); l.new(ao.outputs[1], x.inputs[7]); l.new(x.outputs[2], e.inputs[0])
    return m
LEAF = flat()

class Leaves:
    def __init__(k): k.v, k.f, k.c = [], [], []
    def leaf(k, p, d, L, w, col, curl=.25, fold=.35, side=None):
        """A folded, curling leaf from p along d."""
        d = d.normalized(); up = Vector((0, 0, 1)); sd = d.cross(up).normalized() if side is None else side; nn = sd.cross(d).normalized(); j = len(k.v); W = (.04, .62, 1, .8, .42, .03); tone = U(.72, 1.25); hue = U(-.12, .14)
        cc = (col[0] * tone * (1 + hue * 2.2), col[1] * tone, col[2] * tone * (1 - hue))
        for i, x in enumerate(W):
            t = i / 5; c = p + d * L * t - nn * curl * L * t * t; h = w / 2 * x
            k.v += [tuple(c - sd * h + nn * h * fold), tuple(c), tuple(c + sd * h + nn * h * fold)]; k.c += [tuple(a * .92 for a in cc), tuple(min(1, a * 1.55 + .012) for a in cc), cc]
        for i in range(5): a = j + i * 3; k.f += [(a, a + 1, a + 4, a + 3), (a + 1, a + 2, a + 5, a + 4)]
    def stem(k, a, b, r0, r1, col):
        d = (b - a).normalized(); sd = d.cross(Vector((0, 0, 1))).normalized(); up = sd.cross(d); j = len(k.v)
        for p, r in ((a, r0), (b, r1)): k.v += [tuple(p - sd * r), tuple(p + up * r), tuple(p + sd * r)]; k.c += [col, tuple(x * 1.3 for x in col), col]
        k.f += [(j, j + 1, j + 4, j + 3), (j + 1, j + 2, j + 5, j + 4)]
    def done(k, name): return geo(name, k.v, k.f, k.c, LEAF)

def V(x, y, z=0): return Vector((x, y, z))
def turned(d, a): c, s_ = math.cos(a), math.sin(a); return V(d.x * c - d.y * s_, d.x * s_ + d.y * c, d.z)
WOOD = (.06, .042, .03)

def twig(cell, col, L, w, whorls, per, spread=1.15, droop=0, bloom=None):
    """A branch end laid in its cell: stem from the bottom middle, side shoots, leaves in whorls."""
    k = Leaves(); x0, y0, sz = cell[0] * S, cell[1] * S, cell[2] * S; o = V(x0 + sz / 2, y0 + sz * .015); m = sz * .035; tips = []
    def grow(p, d, n, step, r):
        for i in range(n):
            e = p + d * step; k.stem(p, e, r, r * .8, WOOD); r *= .8; p = e; d = turned(d, U(-.22, .22)); tips.append((p, d))
    grow(o, V(0, 1), 9, sz * .095, .012); main = list(tips)
    for i, (p, d) in enumerate(main[:-1]):
        for sg in (-1, 1): grow(p, turned(d, sg * U(.6, 1.15)), max(1, int((6.2 - abs(i - 3)) * U(.7, 1.1))), sz * .078, .007)
    q.shuffle(tips); tips = [(V(min(x0 + sz * .93, max(x0 + sz * .07, p.x + U(-.05, .05))), min(y0 + sz * .95, p.y + U(-.03, .05)), 0), d) for p, d in tips]
    for p, d in (tips * 12)[:whorls]:
        z = U(0, .16); a0 = U(0, 6.3)
        for i in range(per):
            a = (i / per - .5) * 2 * math.pi * .72 * spread + U(-.3, .3); dd = turned(d, a) + V(0, -droop, U(-.35, .5)); LL = L * U(.7, 1.15); t = p + V(0, 0, z) + dd.normalized() * LL
            if not (x0 + m < t.x < x0 + sz - m and y0 + m * .5 < t.y < y0 + sz - m): continue
            k.leaf(p + V(0, 0, z + U(0, .05)), dd, LL, w * U(.8, 1.2), col, U(0, .4), U(.1, .5))
        if bloom and q.random() < .22:
            for _ in range(22):
                b = p + V(U(-.04, .04), U(-.04, .04), .2 + U(0, .05))
                if x0 + m < b.x < x0 + sz - m and y0 + m < b.y < y0 + sz - m: k.leaf(b, V(U(-1, 1), U(-1, 1), .5), .022, .017, bloom, 0, .1)
    return k.done("twig")

# Cells: x, y, size (fractions of the atlas).
C = dict(frond=(0, .75, 1, .25), mango0=(0, .5, .25), mango1=(.25, .5, .25), ashoka=(.5, .5, .25), small=(.75, .5, .25), hedge=(0, .25, .25), ixora=(.25, .25, .25), banana=(.5, .25, .5, .25), grass=(0, 0, .5, .25), palmbark=(.5, 0, .25), bark=(.75, 0, .25))
def atlas():
    G = (.045, .1, .022)
    twig(C["mango0"], (.035, .085, .02), .078, .021, 105, 7); twig(C["mango1"], (.05, .1, .02), .074, .02, 95, 7); twig(C["ashoka"], (.04, .11, .022), .105, .018, 95, 6, .8, .5)
    twig(C["small"], (.05, .12, .025), .042, .02, 170, 6); twig(C["hedge"], (.045, .13, .02), .043, .023, 240, 6); twig(C["ixora"], (.035, .1, .025), .058, .025, 140, 6, bloom=(.75, .2, .02))
    # A coconut frond: a long rib and about 110 leaflets a side.
    k = Leaves(); y = .875 * S; N = 105
    pt = lambda t: V(.02 + 3.95 * t, y, .02)
    for i in range(24): k.stem(pt(i / 24), pt((i + 1) / 24), .022 * (1 - .8 * i / 24), .022 * (1 - .8 * (i + 1) / 24), (.16, .17, .05))
    for i in range(N):
        t = .1 + .895 * i / N; ln = .47 * min(1, (t + .12) * 2.4) * (1 - .55 * max(0, t - .55) / .45)
        for sg in (-1, 1): d = V(.75 + t * .9, sg, U(-.16, .1)); d.normalize(); k.leaf(pt(t + U(-.003, .003)), d, min(ln * U(.88, 1.06), .485 / max(.01, abs(d.y))), .034, (.05, .105, .02) if q.random() > .08 else (.13, .11, .03), .1, .3)
    k.done("frond")
    # A banana leaf, torn along its veins.
    k = Leaves(); y = .375 * S; y0 = 2.02
    for i in range(12): k.stem(V(y0 + 1.95 * i / 12, y, .02), V(y0 + 1.95 * (i + 1) / 12, y, .02), .022 * (1 - i / 14), .02 * (1 - i / 14), (.2, .26, .07))
    for i in range(74):
        t = i / 74; w = .44 * math.sin(math.pi * min(1, .12 + t * .87)) ** .6
        for sg in (-1, 1): d = V(.3 + (.16 if (i // 9 + (sg > 0)) % 3 else -.1), sg, U(-.03, .03)); k.leaf(V(y0 + .16 + 1.72 * t, y, .01), d, w * U(.93, 1.05), .047, (.075, .17, .025), .05, .1)
    k.done("banana")
    k = Leaves()
    for _ in range(420):
        x = U(.12, 1.88); h = U(.35, .93) * (1 - .35 * abs(x - 1)); d = V(U(-.3, .3), 1, U(-.05, .05)); k.leaf(V(x, .01, U(0, .1)), d, h, U(.012, .02), (.13, .17, .045) if q.random() > .45 else (.3, .24, .1), 0, .3, None)
    k.done("grass")
    for name, tex, tint in (("palmbark", "palm_tree_bark", (.85, .8, .75)), ("bark", "bark_brown_02", (.8, .75, .7))):
        x, y_, z = [a * S for a in C[name]]; o = mesh(name, [(x, y_, 0), (x + z, y_, 0), (x + z, y_ + z, 0), (x, y_ + z, 0)], [(0, 1, 2, 3)], flat(tex, tint), 0); u = o.data.uv_layers.new(name="UVMap")
        for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): u.data[i].uv = c
    d = bpy.data.cameras.new("c"); d.type = "ORTHO"; d.ortho_scale = S; cam = bpy.data.objects.new("c", d); s.collection.objects.link(cam); cam.location = (S / 2, S / 2, 5); s.camera = cam
    s.render.film_transparent = True; s.render.resolution_x = s.render.resolution_y = 2048; s.cycles.samples = 64; s.cycles.use_denoising = False; s.view_settings.view_transform = "Standard"; s.view_settings.look = "None"; s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGBA"; s.render.filepath = str(OUT / "atlas_raw.png"); bpy.ops.render.render(write_still=True)
    # Push leaf colour out under the clear parts, so no dark rim shows at a distance.
    a = np.asarray(Image.open(OUT / "atlas_raw.png").convert("RGBA")).astype("f") / 255; rgb, al = a[..., :3] * a[..., 3:], a[..., 3:]
    acc, w = rgb.copy(), al.copy()
    for r in (2, 4, 8, 16, 40):
        def f(im):
            for ax in (0, 1): p = np.concatenate([im.take([0] * (r + 1), ax), im, im.take([-1] * r, ax)], ax).astype("d").cumsum(ax); n_ = im.shape[ax]; im = (p.take(range(2 * r + 1, 2 * r + 1 + n_), ax) - p.take(range(n_), ax)) / (2 * r + 1)
            return im
        br, bw = f(rgb.astype("f")), f(al.astype("f")); hole = np.clip(1 - w, 0, 1); acc += br * hole * 1.0; w = np.clip(w + bw * hole, 0, 9)
    out = np.where(al > .5, a[..., :3], acc / np.maximum(w, 1e-4)); Image.fromarray((np.clip(np.concatenate([out, al], -1), 0, 1) * 255).astype("u1"), "RGBA").save(OUT / "plants_atlas.png")
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)

class Plant:
    def __init__(k): k.v, k.f, k.uv, k.n, k.c, k.w = [], [], [], [], [], []
    def card(k, pts, uvs, ns, cs, ws):
        """A strip of quads: pts is rows of points."""
        j = len(k.v); R_, C_ = len(pts), len(pts[0])
        for a in range(R_):
            for b in range(C_): k.v.append(tuple(pts[a][b])); k.uv.append(uvs[a][b]); k.n.append(tuple(ns[a][b])); k.c.append(cs[a][b]); k.w.append(ws[a][b])
        for a in range(R_ - 1):
            for b in range(C_ - 1): i = j + a * C_ + b; k.f.append((i, i + 1, i + C_ + 1, i + C_))
    def tube(k, path, rad, cell, sides=7, rep=1.0, sway=lambda t: 0, ao=1.0):
        x, y, z = cell[:3]; n = len(path); fr = []
        for i, p in enumerate(path):
            d = (path[min(n - 1, i + 1)] - path[max(0, i - 1)]).normalized(); a = d.cross(Vector((.31, .95, .02))).normalized(); b = d.cross(a); fr.append((p, a, b))
        for i in range(n - 1):
            P, Nn, UVs, W_ = [], [], [], []
            for e, (p, a, b) in enumerate(fr[i:i + 2]):
                r = rad[i + e]; dirs = [a * math.cos(2 * math.pi * h / sides) + b * math.sin(2 * math.pi * h / sides) for h in range(sides + 1)]
                P.append([p + d * r for d in dirs]); Nn.append(dirs); UVs.append([(x + z * (.03 + .94 * h / sides), y + z * (.03 + .94 * (e * rep))) for h in range(sides + 1)]); W_.append([(sway((i + e) / (n - 1)), 0)] * (sides + 1))
            k.card(P, UVs, Nn, [[ao] * (sides + 1)] * 2, W_)
    def done(k, name):
        me = bpy.data.meshes.new(name); me.from_pydata(k.v, [], k.f); u = me.uv_layers.new(name="UVMap"); idx = np.zeros(len(me.loops), "i"); me.loops.foreach_get("vertex_index", idx); u.data.foreach_set("uv", np.asarray(k.uv, "f")[idx].ravel())
        a = me.color_attributes.new("Color", "BYTE_COLOR", "POINT"); a.data.foreach_set("color_srgb", np.asarray([(c, c, c, 1) for c in k.c], "f").ravel()); me.color_attributes.active_color = a
        w = me.attributes.new("_WIND", "FLOAT2", "POINT"); w.data.foreach_set("vector", np.asarray(k.w, "f").ravel()); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.normals_split_custom_set_from_vertices(k.n)
        me.materials.append(MAT); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); print(name, sum(len(p.vertices) - 2 for p in me.polygons), "tris"); return o

def crown(k, cards, cell, size, spread_n=.75, down=0):
    """cards: (place, outward direction, shade, sway)."""
    for p, out, ao, w in cards:
        x, y, z = q.choice(cell)[:3]; sz = size * U(.75, 1.25); o = (out + V(U(-.6, .6), U(-.6, .6), U(-.3, .7) - down)).normalized(); sd = o.cross(V(U(-1, 1), U(-1, 1), U(-1, 1))).normalized(); nn = sd.cross(o); ph = U(0, 6.28); bend = U(.05, .25) * sz; fl = q.random() > .5
        base = p - o * sz * .45; pts = [[base - sd * sz / 2, base + sd * sz / 2], [base + o * sz * .55 - sd * sz / 2 + nn * bend * .3, base + o * sz * .55 + sd * sz / 2 + nn * bend * .3], [base + o * sz - sd * sz / 2 - nn * bend, base + o * sz + sd * sz / 2 - nn * bend]]
        N_ = (out.normalized() * spread_n + V(0, 0, .35) + nn * .1 * (1 if nn.dot(out) > 0 else -1)).normalized(); us = (x + .004, x + z - .004); us = us[::-1] if fl else us
        k.card(pts, [[(us[0], y + z * t), (us[1], y + z * t)] for t in (.004, .55, .996)], [[N_, N_]] * 3, [[ao * .8] * 2, [ao] * 2, [min(1, ao * 1.12)] * 2], [[(w * .6, ph)] * 2, [(w, ph)] * 2, [(w * 1.7, ph)] * 2])

def limb(k, a, b, r0, r1, hi, ao=.6, wob=.12, top=1.0):
    n = 5 if hi else 2; m = [a.lerp(b, i / n) + (V(U(-1, 1), U(-1, 1), U(-.4, .4)) * wob * (b - a).length * (0 < i < n)) for i in range(n + 1)]; k.tube(m, [r0 + (r1 - r0) * i / n for i in range(n + 1)], C["bark"], 8 if hi else 5, 1, lambda t: top * .02 * t, ao); return m

def shade(name, hi, seed, H=6.4, R_=3.4):
    q.seed(seed); k = Plant(); fork = V(U(-.2, .2), U(-.2, .2), H * .3); limb(k, V(0, 0, -.1), fork, .24, .17, hi, .75, .05); blobs = []
    for i in range(7):
        a = i / 6 * 6.28 + U(-.3, .3); c = V(math.cos(a) * R_ * U(.42, .62), math.sin(a) * R_ * U(.42, .62), H * U(.56, .72)) if i < 6 else V(0, 0, H * .82); limb(k, fork, c, .11, .035, hi); blobs.append((c, R_ * U(.42, .56)))
    n, cards = (600 if hi else 230), []
    while len(cards) < n:
        c, r = q.choice(blobs); d = V(q.gauss(0, 1), q.gauss(0, 1), q.gauss(0, 1)).normalized(); f = U(.45, 1) ** .4; p = c + V(d.x, d.y, d.z * .78) * r * f
        if p.z < H * .33: continue
        inside = max(0, max(1 - ((p - c2).length / (r2 * 1.05)) for c2, r2 in blobs)); cards.append((p, d, max(.3, (.42 + .58 * (p.z - H * .35) / (H * .6)) * (1 - .8 * inside)), .05 + .05 * f))
    crown(k, cards, [C["mango0"], C["mango1"]], .9 if hi else 1.3); return k.done(name)

def ashoka(name, hi):
    q.seed(5); k = Plant(); H = 7; limb(k, V(0, 0, -.1), V(0, 0, H * .95), .12, .02, hi, .5, .01); cards = []; n = 260 if hi else 100
    for i in range(n): t = (i + U(0, 1)) / n; z = .7 + (H - .7) * t; r = (.95 * (1 - t) ** .75 + .12) * U(.55, 1); a = i * 2.4 + U(-.4, .4); d = V(math.cos(a), math.sin(a), -.15); cards.append((V(d.x * r, d.y * r, z), d, min(1, .45 + .35 * t + .3 * r), .03 + .07 * t))
    crown(k, cards, [C["ashoka"]], .8 if hi else 1.25, 1, .9); return k.done(name)

def palm(name, hi, seed, H=7.2, lean=1.1):
    q.seed(seed); k = Plant(); n = 12 if hi else 5; path = [V(lean * (i / n) ** 1.8, .25 * math.sin(i / n * 2.2), H * i / n - .1) for i in range(n + 1)]
    k.tube(path, [(.25 if i == 0 else .165 - .055 * i / n) for i in range(n + 1)], C["palmbark"], 8 if hi else 5, 1, lambda t: .05 * t * t, .8); top = path[-1]; x, y, w, h = C["frond"]; m = 26 if hi else 15; g = 7 if hi else 4
    for i in range(m):
        old = i / m; yaw = i * 2.39996 + U(-.2, .2); up = R(76 - 118 * old + U(-8, 8)); L = U(3.1, 3.7) * (1 - .15 * abs(old - .4)); d = V(math.cos(yaw), math.sin(yaw)); sd = V(-d.y, d.x); p = top + V(0, 0, .05) + d * .06; ph = U(0, 6.28); pts, uvs, ns, cs, ws = [], [], [], [], []
        for j in range(g + 1):
            t = j / g; a = up - R(78 + 25 * old) * t ** 1.25; hw = .47; dn = V(0, 0, -1) * (.2 + .25 * t + .2 * old) * hw * (.4 + .6 * t); upn = (V(0, 0, 1) * math.cos(a) - d * math.sin(a)).normalized(); tw = math.sin(yaw * 3) * .35 * t; s2 = sd * math.cos(tw) + V(0, 0, math.sin(tw))
            pts.append([p - s2 * hw + dn, p.copy(), p + s2 * hw + dn]); uvs.append([(x + .003 + .994 * t, y + .003), (x + .003 + .994 * t, y + h / 2), (x + .003 + .994 * t, y + h - .003)]); ns.append([(upn - s2 * .5).normalized(), upn, (upn + s2 * .5).normalized()]); c = min(1, (.5 + .5 * min(1, t * 2.5)) * (1.02 - .42 * old)); cs.append([c] * 3); ws.append([(.05 + .3 * t * t, ph + t)] * 3)
            p = p + (d * math.cos(a) + V(0, 0, math.sin(a))) * L / g
        k.card(pts, uvs, ns, cs, ws)
    for i in range(7 if hi else 0):
        a = i * .95; c = top + V(math.cos(a) * .2, math.sin(a) * .2, -.2 - .07 * (i % 2)); ring = [[c + V(math.cos(b) * r, math.sin(b) * r, z) for b in [u * 1.2566 for u in range(6)]] for r, z in ((.02, .13), (.12, .05), (.11, -.07), (.01, -.15))]; X, Y, Z = C["bark"]
        k.card(ring, [[(X + Z * (.3 + .05 * u), Y + Z * (.3 + .1 * e)) for u in range(6)] for e in range(4)], [[(pp - c).normalized() for pp in rr] for rr in ring], [[.85] * 6] * 4, [[(.05, 0)] * 6] * 4)
    return k.done(name)

def bush(name, n, cells, size, shape, sway=.03):
    q.seed(len(name) * 7 + n); k = Plant(); cards = [shape() for _ in range(n)]; crown(k, [(p, d, ao, sway) for p, d, ao in cards], cells, size); return k.done(name)
def dome(r, h):
    def f(): d = V(q.gauss(0, 1), q.gauss(0, 1), abs(q.gauss(0, 1)) + .1).normalized(); u = U(.55, 1); return V(d.x * r * u, d.y * r * u, .08 + d.z * h * u), d, .4 + .6 * d.z * u + .1
    return f
def block(L, W, H):
    def f():
        a = q.random(); y = U(-W / 2, W / 2); x = U(-L / 2, L / 2)
        if a < .34: return V(x, y, H), V(0, 0, 1), 1
        g = 1 if q.random() > .5 else -1; z = U(.1, H)
        return (V(x, g * W / 2, z), V(0, g, .25), .4 + .55 * z / H)
    return f
def banana(name, hi):
    q.seed(3); k = Plant(); x, y, w, h = C["banana"]; g = 6 if hi else 3
    for st in range(3 if hi else 2):
        o = V(U(-.4, .4) * st, U(-.4, .4) * st, 0); H = U(1.1, 1.9); k.tube([o, o + V(.03, 0, H / 2), o + V(.05, .02, H)], [.13, .11, .07], C["palmbark"], 7, 1, lambda t: .02 * t, .9)
        for i in range(7 if hi else 5):
            yaw = i * 2.2 + st; d = V(math.cos(yaw), math.sin(yaw)); sd = V(-d.y, d.x); p = o + V(.05, .02, H); L = U(1.5, 2.1); up = R(U(50, 82)); ph = U(0, 6); A = [[], [], [], [], []]
            for j in range(g + 1):
                t = j / g; a = up - R(105) * t ** 1.5; hw = .3; upn = V(0, 0, 1) * math.cos(a) - d * math.sin(a); row = [p - sd * hw + upn * .08, p.copy(), p + sd * hw + upn * .08]
                for l_, v in zip(A, (row, [(x + w * (.005 + .99 * t), y + h * e) for e in (.02, .5, .98)], [upn] * 3, [.55 + .45 * t] * 3, [(.04 + .16 * t, ph)] * 3)): l_.append(v)
                p = p + (d * math.cos(a) + V(0, 0, math.sin(a))) * L / g
            k.card(*A)
    return k.done(name)
def grass(name, n):
    q.seed(9); k = Plant(); x, y, w, h = C["grass"]
    for i in range(n): a = i * math.pi / n + .3; d = V(math.cos(a), math.sin(a)); f = V(-d.y, d.x) * U(-.2, .2); g = V(-d.y, d.x) * U(-.16, .16); h_ = U(.26, .4); k.card([[-d * .36 + g, d * .36 + g], [-d * .42 + g + V(0, 0, h_) + f, d * .42 + g + V(0, 0, h_) + f]], [[(x + .004, y + .003), (x + w - .004, y + .003)], [(x + .004, y + h - .004), (x + w - .004, y + h - .004)]], [[V(0, 0, 1)] * 2] * 2, [[.5] * 2, [1] * 2], [[(0, 0)] * 2, [(.06, i)] * 2])
    return k.done(name)

atlas()
MAT = bpy.data.materials.new("plants"); MAT.use_nodes = True; n, l = MAT.node_tree.nodes, MAT.node_tree.links; b = n["Principled BSDF"]; b.inputs["Roughness"].default_value = .62; t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(OUT / "plants_atlas.png")); l.new(t.outputs[0], b.inputs["Base Color"]); l.new(t.outputs[1], b.inputs["Alpha"]); MAT.use_backface_culling = False
obs = []
for hi, e in ((True, ""), (False, "_far")):
    obs += [palm("palm_a" + e, hi, 1), palm("palm_b" + e, hi, 2, 5.6, .5), palm("palm_c" + e, hi, 3, 8.6, 1.9), shade("mango_a" + e, hi, 11), shade("mango_b" + e, hi, 12, 5.4, 2.7), ashoka("ashoka" + e, hi), banana("banana" + e, hi)]
    obs += [bush("shrub" + e, 60 if hi else 22, [C["small"]], .5 if hi else .75, dome(.55, .75)), bush("ixora" + e, 52 if hi else 20, [C["ixora"]], .45 if hi else .7, dome(.45, .6)), bush("hedge" + e, 64 if hi else 20, [C["hedge"]], .34 if hi else .6, block(1, .5, .85))]
obs += [grass("grass", 6), grass("grass_far", 3)]
bpy.ops.object.select_all(action="DESELECT")
for o in obs: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(OUT / "plants_raw.glb"), use_selection=True, export_attributes=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_image_format="AUTO")

# A look at them under a dusk sky.
x = 0; sky("qwantani_dusk_2_puresky", "2k", 1.2, 200); s.render.film_transparent = False; s.view_settings.view_transform = "AgX"; plane(300, mat("g", (.12, .08, .05), .9)); lamp((-14, -30, 16), (12, 0, 2), 6, 9000, (1, .7, .45)); wd = dict(palm=5, mango=6.5, ashoka=2.6, banana=3, shrub=1.8, ixora=1.6, hedge=1.6, grass=1.2)
for i, o in enumerate(obs):
    far = o.name.endswith("_far"); w = wd[o.name.split("_")[0]]
    if i == 10 or i == 20: x = 0 if i == 10 else 40
    o.location = (x + w / 2, 9 if far else 0, 0); x += w
cam = camera(38, 11); look(cam, (20, -34, 7), (20, 2, 3.2)); cam.data.dof.use_dof = False; s.render.resolution_x, s.render.resolution_y = 1920, 800; s.cycles.samples = 64; s.cycles.use_denoising = True; s.cycles.transparent_max_bounces = 40; s.render.filepath = str(OUT / "plants_look.png"); bpy.ops.render.render(write_still=True)
sys.stdout.flush(); os._exit(0)

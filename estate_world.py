"""The estate at dusk: geometry for the web and the light baked onto it.
python estate_world.py --job geo|ground|far|homes|town|p15|g15|env|look [--spp N] [--px N] [--shot I]
Written in the web page's axes (x right, y up, z towards the viewer); Blender gets (x, -z, y). 1 unit = 1 m."""
import argparse, json, math, random, sys
import numpy as np
from kit import *
from mathutils import Matrix
from PIL import Image, ImageDraw, ImageFilter

p_ = argparse.ArgumentParser(); p_.add_argument("--job", default="geo"); p_.add_argument("--spp", type=int, default=64); p_.add_argument("--px", type=int, default=1024); p_.add_argument("--shot", default="0"); p_.add_argument("--part", default=""); p_.add_argument("--light", default="sun"); A_ = p_.parse_args()
OUT = ROOT / "out"; OUT.mkdir(exist_ok=True); HERE = ROOT / "estate_assets"
rnd = random.Random(11); r = rnd.random
def U(a, b): return a + (b - a) * r()
V3 = Vector
LEAN = .0997; RANGE = 2.0; G0 = .32  # G0: how high plot ground stands over the road.

# ---------------------------------------------------------------- plots, exactly as on the site
ROWS = [(-30, 128, [150, 138, 170, 142, 160, 150]), (128, 286, [178, 140, 152, 160, 138, 150]), (362, 528, [140, 168, 150, 176, 142, 140]), (528, 694, [164, 142, 180, 138, 160, 140]), (770, 930, [150, 160, 144, 172, 150, 140])]
ST = "S S A U S A R A S A H S S A A R A U A S U A S A A R A S A A".split()
def at_(x, y): return (math.floor(x + y * .17 + .5), math.floor(y - (x - 500) * .1 + .5))
def world(p): return ((p[0] - 870) / 10, (p[1] - 400) / 10)
def on_road(x, y): return world((x + y * .17, y - (x - 500) * .1))
PLOTS = {}
n = 0
for t, b, ws in ROWS:
    x = 470
    for w in ws:
        n += 1; c = [world(p) for p in (at_(x, t), at_(x + w, t), at_(x + w, b), at_(x, b))]; x += w; mid = (sum(p[0] for p in c) / 4, sum(p[1] for p in c) / 4)
        front = 1 if 6 < n < 13 else -1 if n < 7 or 12 < n < 19 else 1 if n < 25 else -1
        inner = [((p[0] - mid[0]) * .955 + mid[0], (p[1] - mid[1]) * .955 + mid[1]) for p in c]
        PLOTS[n] = dict(n=n, c=c, inner=inner, mid=mid, w=math.dist(c[0], c[1]), d=math.dist(c[1], c[2]), st=ST[n - 1], a=LEAN + (0 if front == 1 else math.pi), s=1 if n % 4 < 2 else -1)
def turn(x, y, z, a=0.0): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, "Y")
def frame_of(p): return turn(p["mid"][0], 0, p["mid"][1], p["a"])

# ---------------------------------------------------------------- surfaces. metres = how much ground one repeat covers
L = dict(plaster=0, block=1, concrete=2, asphalt=3, earth=4, grass=5, paver=6, sheet=7, tile=8, wood=9, plain=10, steel=11)
METRES = [3, 1.8, 2.6, 3.4, 2.6, 2.8, 2.2, 2, 2.0, 2.2, 4, 4]; SRC = {0: "white_plaster_02", 2: "concrete_floor_02", 3: "asphalt_02", 4: "red_laterite_soil_stones", 5: "leafy_grass", 6: "interlocking_concrete_pavers", 8: "clay_roof_tiles_02", 9: "wood_planks_dirt"}
ROUGH = [.85, .95, .85, .7, .95, .95, .8, .38, .7, .75, .6, .32]
def details():
    """One square picture for each surface: normalised colour for the baker, high-pass relief for the page."""
    N = 1024; nr = np.random.default_rng(4); out = []
    def cloud(size, amt): return np.asarray(Image.fromarray((nr.random((size, size)) * 255).astype("u1")).resize((N, N), 3)).astype("f") / 255 * amt + 1 - amt / 2
    for i in range(12):
        if i in SRC:
            a = np.asarray(Image.open(grab(files(SRC[i])["Diffuse"]["1k"]["jpg"]["url"], f"tex/{SRC[i]}_Diffuse_1k.jpg")).convert("RGB").resize((N, N))).astype("f") / 255; a = np.where(a < .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
        else: a = np.ones((N, N, 3), "f")
        if i == 1:  # 450 by 225 mm blocks, mortar between, no two quite the same grey
            g = np.asarray(Image.open(grab(files("concrete_floor_02")["Diffuse"]["1k"]["jpg"]["url"], "tex/concrete_floor_02_Diffuse_1k.jpg")).convert("L").resize((N, N))).astype("f") / 255; g = .55 + .45 * g / g.mean(); y, x = np.mgrid[0:N, 0:N] / N; row = np.floor(y * 8); xx = x * 4 + (row % 2) * .5; col = np.floor(xx) % 4; tone = nr.uniform(.78, 1.16, (8, 4))[row.astype(int), col.astype(int)]
            m = np.minimum(np.minimum(xx % 1, 1 - xx % 1) * .45, np.minimum(y * 8 % 1, 1 - y * 8 % 1) * .225); j = np.clip((m - .006) / .005, 0, 1); g = g * tone * cloud(512, .3) * j + (1 - j) * 1.42 * cloud(256, .3); a = np.repeat(g[..., None], 3, 2)
        if i == 7:  # long-span sheet: ribs run down the slope, a lap every two metres
            y, x = np.mgrid[0:N, 0:N] / N; k = x * 8 % 1; g = 1 - .55 * np.exp(-((k - .1) / .035) ** 2) + .5 * np.exp(-((k - .2) / .05) ** 2) - .3 * np.exp(-((k - .32) / .03) ** 2); g = g * (1 - .5 * (np.abs(y - .5) < .003)) * cloud(24, .16) * cloud(6, .2); a = np.repeat(g[..., None], 3, 2)
        if i in (10, 11): a = np.repeat((cloud(16, .1) * cloud(128, .06))[..., None], 3, 2)
        a = a / a.reshape(-1, 3).mean(0) if i not in (4, 5) else a / a.mean(); a = 1 + (a - 1) * (.35, 1, .6, .9, .8, 1, .8, 1, 1, 1, 1, 1)[i]; out.append(a.astype("f"))
    return out
DET = details()

# ---------------------------------------------------------------- geometry soup
class Kit:
    def __init__(k): k.m = Matrix(); k.F = []; k.anim = (0, 0, 9, 0); k.glass = []; k.glow = []; k.dens = 1.0; k.n = 0
    def within(k, m, f): old = k.m; k.m = old @ m; f(); k.m = old
    def face(k, layer, tint, pts, dens=None, chart=None, uv=None):
        w = [k.m @ V3(p) for p in pts]; k.F.append((w, layer, tint, k.anim, dens or k.dens, chart, uv))
    def box(k, layer, tint, x, y, z, w, h, d, dens=None, skip=""):
        a, b, c, e, f, g = x - w / 2, x + w / 2, y, y + h, z - d / 2, z + d / 2; S = L[layer]
        for key, q in (("f", ((a, c, g), (b, c, g), (b, e, g), (a, e, g))), ("r", ((b, c, g), (b, c, f), (b, e, f), (b, e, g))), ("b", ((b, c, f), (a, c, f), (a, e, f), (b, e, f))), ("l", ((a, c, f), (a, c, g), (a, e, g), (a, e, f))), ("t", ((a, e, g), (b, e, g), (b, e, f), (a, e, f))), ("d", ((a, c, f), (b, c, f), (b, c, g), (a, c, g)))):
            if key in skip or (key == "d" and k.m.translation.y + y < .7): continue
            k.face(S, tint, q, dens)
    def tube(k, layer, tint, a, b, ra, rb=None, n=8, dens=None, cap=True):
        a, b = V3(a), V3(b); rb = ra if rb is None else rb; d = (b - a).normalized(); u = d.cross(V3((.1, .2, 1)) if abs(d.z) < .9 else V3((1, 0, 0))).normalized(); v = d.cross(u); c = [(u * math.cos(2 * math.pi * i / n) + v * math.sin(2 * math.pi * i / n)) for i in range(n)]
        for i in range(n): p, q = c[i], c[(i + 1) % n]; k.face(L[layer], tint, (a + p * ra, a + q * ra, b + q * rb, b + p * rb), dens or .6)
        if cap: k.face(L[layer], tint, [b + p * rb for p in c], dens or .6)
    def light(k, col, x, y, z, w, h, d):
        a, b, c, e, f, g = x - w / 2, x + w / 2, y, y + h, z - d / 2, z + d / 2
        for q in (((a, c, g), (b, c, g), (b, e, g), (a, e, g)), ((b, c, g), (b, c, f), (b, e, f), (b, e, g)), ((a, c, f), (a, c, g), (a, e, g), (a, e, f)), ((a, c, f), (b, c, f), (b, c, g), (a, c, g)), ((b, c, f), (a, c, f), (a, e, f), (b, e, f)), ((a, e, g), (b, e, g), (b, e, f), (a, e, f))): k.glow.append(([k.m @ V3(p) for p in q], col, k.anim))

FRAME, CONC, SLAB, WHITE, TIMBER, STEEL = (.018, .02, .024), (.235, .23, .215), (.47, .455, .42), (.8, .77, .69), (.36, .19, .1), (.3, .31, .32)
BLOCK, WET, DRY = (.345, .325, .285), (.15, .148, .14), (.27, .262, .245)  # sandcrete, concrete just poured, concrete drying
def facade(k, W, H, ops, tint, layer="plaster", th=.15, lit=.7, fine=True, chart=False, back=False):
    """A wall standing on z = 0 and facing +z, with real openings: reveals, frames, sills, glass set back. ops: (centre, foot, width, height, kind)."""
    S = L[layer]; xs = sorted({-W / 2, W / 2, *[o[0] - o[2] / 2 for o in ops], *[o[0] + o[2] / 2 for o in ops]}); ch = None
    if chart: k.n += 1; ch = ("w", k.n)
    def f(x0, y0, x1, y1): k.face(S, tint, ((x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)), None, ch, ((x0 + W / 2, y0), (x1 + W / 2, y0), (x1 + W / 2, y1), (x0 + W / 2, y1)) if ch else None)
    for x0, x1 in zip(xs, xs[1:]):
        if x1 - x0 < 1e-4: continue
        c = (x0 + x1) / 2; y = 0
        for o in sorted((o for o in ops if abs(o[0] - c) < o[2] / 2), key=lambda o: o[1]):
            if o[1] - y > 1e-3: f(x0, y, x1, o[1])
            y = o[1] + o[3]
        if H - y > 1e-3: f(x0, y, x1, H)
    for cx, y, w, h, kind in ops:
        a, b, t, e = cx - w / 2, cx + w / 2, y + h, -th
        for q in (((a, y, e), (a, y, 0), (a, t, 0), (a, t, e))[::-1], ((b, y, 0), (b, y, e), (b, t, e), (b, t, 0))[::-1], ((a, t, 0), (b, t, 0), (b, t, e), (a, t, e))[::-1], ((a, y, e), (b, y, e), (b, y, 0), (a, y, 0))[::-1]): k.face(S, tint, q)
        if kind == "hole": continue
        if kind == "win":
            on = r() < lit; k.glass.append(([k.m @ V3(p) for p in ((a, y, e), (b, y, e), (b, t, e), (a, t, e))], w, h, rnd.randrange(4), 1 if on else 0, k.anim))
            if not fine: continue
            for q in (a + .03, b - .03): k.box("plain", FRAME, q, y, e + .02, .06, h, .07, .5)
            for q in (y, t - .06): k.box("plain", FRAME, cx, q, e + .02, w, .06, .07, .5)
            m = 0 if w < 1.2 else 1 if w < 2.4 else 2 if w < 3.4 else 3
            for i in range(m): k.box("plain", FRAME, a + w * (i + 1) / (m + 1), y, e + .02, .05, h, .06, .5)
            if y > .3: k.box("concrete", SLAB, cx, y - .07, .03, w + .2, .07, .16, .8)
            if y > .8 and w < 2.2: k.box("plaster", tuple(x * .96 for x in tint), cx, t + .12, .2, w + .4, .08, .42, .8)
        if kind == "door":
            k.box("wood", TIMBER, cx, y, e + .02, w, h, .06)
            for q in (.3, .55, .8): k.box("plain", (.1, .05, .025), cx, y + h * q, e + .055, w * .8, .02, .02, .4)
            k.box("steel", STEEL, b - .14, y + 1, e + .08, .03, .35, .04, .4)
        if kind == "garage":
            for i in range(7): k.box("plain", (.1, .105, .115), cx, y + i * h / 7 + .012, e + .02, w, h / 7 - .024, .05, .7)

def tank(k, x, y, z, stand=.5):
    for a in (-.4, .4):
        for b in (-.4, .4): k.box("steel", STEEL, x + a, y, z + b, .06, stand, .06, .5)
    k.box("concrete", SLAB, x, y + stand, z, 1.1, .06, 1.1, .7); y += stand + .06; bl = (.02, .021, .024); R_ = [(.52, 0), (.54, .1), (.54, .9), (.44, 1.12), (.17, 1.22), (.17, 1.32)]
    for (a, h0), (b, h1) in zip(R_, R_[1:]): k.tube("plain", bl, (x, y + h0, z), (x, y + h1, z), a, b, 14, .7, h1 > 1.3)
def solar(k, x, y, z, n):
    for i in range(n): k.within(turn(x + (i - (n - 1) / 2) * 1.12, y + .28, z) @ Matrix.Rotation(.2, 4, "X"), lambda: (k.box("steel", (.02, .03, .07), 0, 0, 0, 1.04, .04, 1.75), k.box("steel", (.5, .5, .5), 0, .041, 0, .02, .004, 1.75, .3), k.box("steel", (.5, .5, .5), 0, .041, 0, 1.04, .004, .02, .3)))
def ac(k, x, y, z):
    k.box("plain", (.62, .61, .58), x, y, z, .82, .58, .3); k.tube("plain", (.05, .05, .05), (x - .12, y + .29, z + .15), (x - .12, y + .29, z + .158), .22, None, 12, .6)
def rail(k, x, y, z, w, d=0):
    """Glass balustrade between steel posts reads as thin dark lines from the air."""
    k.box("steel", STEEL, x, y + .98, z, max(w, .05), .05, max(d, .05), .5); n = max(2, int(max(w, d) / .14)); W = max(w, d)
    for i in range(n + 1): q = -W / 2 + W * i / n; k.box("steel", STEEL, x + (q if w else 0), y, z + (q if d else 0), .02, .98, .02, .35)
def hip(k, layer, tint, x, y, z, w, d, h, hips=True):
    a, b, e = w / 2, d / 2, max(.3, w / 2 - d / 2 * .92); P = [(x - a, y, z + b), (x + a, y, z + b), (x + a, y, z - b), (x - a, y, z - b), (x - e, y + h, z), (x + e, y + h, z)]; S = L[layer]
    for q in ((0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)): k.face(S, tint, [P[i] for i in q])
    if hips:
        cap = tuple(c * .8 for c in tint)
        for i, j in ((0, 4), (3, 4), (1, 5), (2, 5), (4, 5)): k.tube("plain", cap, P[i], P[j], .09, None, 5, .5, False)

def villa(k, W, D, s, lit, wall, fine=True, solid=True, parts="gduryf"):
    """A modern two-storey home. s puts the garage to one side."""
    f, U_, V_, cx, uf = -.6 + D / 2, W * .7, D * .84, -s * W * .1, -.4 + D * .42; q4 = math.pi / 2; dark = (.12, .125, .14)
    g = s * W * .3; low = tuple(c * .96 for c in wall)
    if "g" in parts:
        k.box("paver", (.4, .38, .35), 0, G0, -.3, W + 1.5, .28, D + 2.1)
        k.within(turn(0, .6, f), lambda: facade(k, W, 2.95, [(-s * W * .28, .12, W * .36, 2.3, "win"), (s * W * .04, 0, 1.15, 2.4, "door"), (g, 0, W * .3, 2.35, "garage")], wall, lit=lit, fine=fine))
        for sg in (1, -1): k.within(turn(sg * W / 2, .6, -.6, sg * q4), lambda: facade(k, D, 2.95, [(-.24 * D, .8, D * .2, 1.4, "win"), (.22 * D, .8, D * .2, 1.4, "win")], wall, lit=lit, fine=fine))
        k.within(turn(0, .6, -.6 - D / 2, 2 * q4), lambda: facade(k, W, 2.95, [(q * W, .8, W * .17, 1.4, "win") for q in (-.32, 0, .32)], low, lit=lit, fine=fine))
        if fine: ac(k, W / 2 + .2 if s < 0 else -W / 2 - .2, 1.1, -D * .1); k.tube("plain", (.55, .54, .52), (-W / 2 + .1, .4, f + .07), (-W / 2 + .1, 3.5, f + .07), .045, None, 6)
        k.box("plaster", dark, s * W * .13, .6, f + .06, .5, 2.95, .14)
    if "d" in parts:
        k.box("plaster", tuple(c * .92 for c in wall), 0, 3.55, -.2, W + .9, .3, D + 1.6); k.box("concrete", (.36, .35, .34), 0, 3.85, -.2, W + .7, .012, D + 1.4, .9, "frbld")
    if "u" in parts:
        x = cx + s * U_ * .28; w = U_ * .34
        k.within(turn(cx, 3.8, uf), lambda: facade(k, U_, 2.75, [(-s * U_ * .2, .1, U_ * .46, 2.3, "win")], wall, lit=lit, fine=fine)); N = 15 if fine else 1
        for i in range(N): k.box("wood", TIMBER, x - w / 2 + w * (i + .5) / N, 3.86, uf + .05, w / N * .6, 2.6, .1)
        if fine: k.box("plain", (.03, .025, .02), x, 3.86, uf + .005, w, 2.6, .01, .4)
        for sg in (1, -1): k.within(turn(cx + sg * U_ / 2, 3.8, -.4, sg * q4), lambda: facade(k, V_, 2.75, [(-.24 * V_, .75, V_ * .2, 1.4, "win"), (.22 * V_, .75, V_ * .2, 1.4, "win")], wall, lit=lit, fine=fine))
        k.within(turn(cx, 3.8, -.4 - V_ / 2, 2 * q4), lambda: facade(k, U_, 2.75, [(q * U_, .75, U_ * .22, 1.4, "win") for q in (-.24, .24)], low, lit=lit, fine=fine))
    if "r" in parts:
        k.box("plaster", tuple(c * .92 for c in wall), cx, 6.55, -.2, U_ + 1.3, .24, V_ + 1.6); y = 6.79; a, b = U_ + 1.3, V_ + 1.6
        for z in (-b / 2 + .08, b / 2 - .08): k.box("plaster", wall, cx, y, -.2 + z, a, .34, .16)
        for x in (-a / 2 + .08, a / 2 - .08): k.box("plaster", wall, cx + x, y, -.2, .16, .34, b - .32)
        k.within(turn(cx, y + .1, -.2) @ Matrix.Rotation(.035, 4, "X"), lambda: k.face(L["sheet"], (.3, .31, .33), ((-a / 2 + .16, 0, b / 2 - .16), (a / 2 - .16, 0, b / 2 - .16), (a / 2 - .16, 0, -b / 2 + .16), (-a / 2 + .16, 0, -b / 2 + .16))))
        if fine: solar(k, cx, y + .12, -.9, 4)
        tank(k, s * W * .38, 3.87, -1.7, .4)
    if "f" in parts and fine:
        rail(k, cx - s * .2, 3.87, f + .72, U_); rail(k, s * (W / 2 + .1), 3.87, -.2, 0, D * .9)
        for q in (-1, 1): k.box("concrete", SLAB, q * W * .47, .6, f + .72, .24, 2.95, .24)
        for q in (-.34, -.1, .14, .38): k.light((1, .62, .3), q * W, 3.53, f + .45, .14, .02, .14)
        k.light((1, .62, .3), s * W * .04 + .85, 2.3, f + .06, .12, .3, .1)

ROOFS = [("tile", (.16, .055, .035)), ("tile", (.05, .06, .085)), ("sheet", (.16, .2, .26)), ("tile", (.11, .1, .1)), ("sheet", (.2, .06, .05))]
WALLS = [(.78, .73, .62), (.72, .55, .33), (.6, .33, .22), (.5, .56, .52), (.74, .64, .5)]
def bungalow(k, w, d, s, lit, pick, fine=True):
    W, D = w * .64, d * .46; f, e, q4 = -.5 + D / 2, s * W * .22, math.pi / 2; wall = WALLS[pick % 5]; lay, tone = ROOFS[pick % 5]
    k.box("paver", (.38, .36, .33), 0, G0, -.3, W + 1.1, .28, D + 1.7); band = (.2, .15, .13)
    k.within(turn(0, .6, f), lambda: facade(k, W, 2.95, [(-s * W * .27, .55, W * .26, 1.75, "win"), (s * W * .36, .7, W * .16, 1.5, "win"), (e * .35, 0, 1.15, 2.35, "door")], wall, lit=lit, fine=fine))
    for sg in (1, -1): k.within(turn(sg * W / 2, .6, -.5, sg * q4), lambda: facade(k, D, 2.95, [(-.24 * D, .7, D * .2, 1.4, "win"), (.22 * D, .7, D * .2, 1.4, "win")], wall, lit=lit, fine=fine))
    k.within(turn(0, .6, -.5 - D / 2, 2 * q4), lambda: facade(k, W, 2.95, [(q * W, .7, W * .17, 1.4, "win") for q in (-.32, 0, .32)], wall, lit=lit, fine=fine))
    a, b = W + 1.8, D + 1.8; k.box("plain", (.55, .53, .5), 0, 3.47, -.5, a - .1, .04, b - .1, .5, "t")
    for z in (-b / 2, b / 2): k.box("wood", (.6, .58, .55), 0, 3.46, -.5 + z, a, .2, .05)
    for x in (-a / 2, a / 2): k.box("wood", (.6, .58, .55), x, 3.46, -.5, .05, .2, b)
    hip(k, lay, tone, 0, 3.62, -.5, a + .12, b + .12, 2.2, fine); hip(k, lay, tone, e * .35, 3.3, f + .9, 3.6, 2.6, 1.0, fine); k.box("plain", (.55, .53, .5), e * .35, 3.2, f + .9, 3.4, .1, 2.4, .6)
    if fine:
        for q in (-1.3, 1.3): k.tube("plaster", WHITE, (e * .35 + q, .6, f + 1.6), (e * .35 + q, 3.25, f + 1.6), .13, .11, 12)
        k.light((1, .62, .3), e * .35, 3.17, f + .9, .2, .03, .2); ac(k, s * (W / 2 + .2), 1.2, -1.2)
        for q in (-1, 1): k.tube("plain", (.55, .54, .52), (q * (W / 2 - .1), .4, f + .07), (q * (W / 2 - .1), 3.45, f + .07), .045, None, 6)
        k.within(turn(-s * W * .3, 5.0, -.5 - D * .12), lambda: (k.tube("steel", STEEL, (0, -.6, 0), (0, .5, 0), .025, None, 5), k.tube("plain", (.5, .5, .5), (0, .5, .05), (.12, .62, .16), .02, .36, 12)))
    tank(k, s * (W / 2 + 1.35), G0, -2.4, 1.7)
def flats(k, w, d, lit, wall, fine=True):
    W, D, F, H, f, q4 = w * .74, d * .5, 4, 2.75, -.8 + d * .25, math.pi / 2; k.box("paver", (.38, .36, .33), 0, G0, -.8, W + 1.1, .28, D + 1.5)
    for i in range(F):
        y = .6 + i * H; c = tuple(x * (.82 if i == 0 else 1) for x in wall)
        k.within(turn(0, y, f), lambda: facade(k, W, H, [(W * (-.375 + c_ * .25), .12 if i else .7, W * .17, 2.15 if i else 1.4, "win") for c_ in (0, 1, 3)], c, lit=lit, fine=fine))
        k.within(turn(0, y, -.8 - D / 2, 2 * q4), lambda: facade(k, W, H, [(W * (-.375 + c_ * .25), .75, W * .13, 1.3, "win") for c_ in range(4)], c, lit=lit, fine=fine))
        for sg in (1, -1): k.within(turn(sg * W / 2, y, -.8, sg * q4), lambda: facade(k, D, H, [(-.24 * D, .75, D * .18, 1.3, "win"), (.22 * D, .75, D * .18, 1.3, "win")], c, lit=lit, fine=fine))
        if i:
            for x, bw in ((-W * .25, W * .46), (W * .375, W * .23)):
                k.box("plaster", SLAB, x, y - .12, f + .62, bw, .2, 1.3)
                if fine: rail(k, x, y + .08, f + 1.2, bw - .1); rail(k, x - bw / 2 + .05, y + .08, f + .62, 0, 1.15); rail(k, x + bw / 2 - .05, y + .08, f + .62, 0, 1.15)
            k.box("plaster", tuple(x * .85 for x in wall), 0, y - .1, -.8, W + .06, .16, D + .06)
        if fine: ac(k, W / 2 + .2, y + .5, -.9)
    k.box("plaster", (.13, .14, .17), W * .125, .6, f + .1, W * .16, F * H + 1.4, .55); k.light((1, .62, .3), W * .125, .75, f + .38, .8, 1.9, .03); t = .6 + F * H
    k.box("plaster", SLAB, 0, t, -.8, W + .7, .25, D + .8)
    for z in (-1, 1): k.box("plaster", wall, 0, t + .25, -.8 + z * (D / 2 + .32), W + .7, .55, .16)
    for x in (-1, 1): k.box("plaster", wall, x * (W / 2 + .27), t + .25, -.8, .16, .55, D + .5)
    k.face(L["concrete"], (.34, .33, .32), ((-W / 2, t + .27, D / 2 - .8), (W / 2, t + .27, D / 2 - .8), (W / 2, t + .27, -D / 2 - .8), (-W / 2, t + .27, -D / 2 - .8))); tank(k, W * .3, t + .27, -1.6); tank(k, W * .12, t + .27, -1.7)
    if fine: solar(k, -W * .24, t + .3, -.4, 3)

def yard(k, w, d, s, pool, gate=(.05, .055, .065)):  # gate=None: the page has one that slides
    W, D, g = w - 1.7, d - 1.7, s * w * .19; a, b = -W / 2, W / 2; wt = (.72, .7, .65)
    def wall(x, z, l, side=False, h=1.55):
        k.box("plaster", wt, x, G0, z, .2 if side else l, h, l if side else .2); k.box("concrete", SLAB, x, G0 + h, z, .32 if side else l, .07, l if side else .32); n = max(1, round(l / 2.8))
        for i in range(n + 1): q = -l / 2 + l * i / n; k.box("plaster", wt, x + (0 if side else q), G0, z + (q if side else 0), .3, h + .02, .3)
    wall(0, -D / 2, W); wall(a, 0, D, True); wall(b, 0, D, True)
    for x, n in ((a + (g - 2 - a) / 2, g - 2 - a), (b - (b - g - 2) / 2, b - g - 2)):
        wall(x, D / 2, n, h=.75); k.box("steel", (.03, .032, .036), x, G0 + 1.5, D / 2, n, .05, .05, .4); m = int(n / .16)
        for i in range(m): k.box("steel", (.03, .032, .036), x - n / 2 + n * (i + .5) / m, G0 + .8, D / 2, .025, .8, .025, .3)
    for x in (g - 2, g + 2): k.box("plaster", wt, x, G0, D / 2, .46, 1.9, .46); k.box("concrete", SLAB, x, G0 + 1.9, D / 2, .58, .08, .58); k.light((1, .66, .34), x, G0 + 1.98, D / 2, .2, .22, .2)
    for i in range(9 if gate else 0): k.box("steel", gate, g, G0 + .1 + i * .17, D / 2, 3.5, .12, .05, .7)
    k.box("paver", (.36, .33, .31), g, G0 - .02, D / 2 - 2.1, 3.5, .06, 4.6); k.box("concrete", (.4, .39, .37), g, .18, D / 2 + 1.0, 3.4, .1, 2.2)
    if pool:
        x, z = -s * w * .2, D / 2 - 2.4; k.box("paver", (.55, .52, .47), x, G0, z, 5, .1, 3.2, None, "t")
        for q in (-1, 1): k.box("paver", (.55, .52, .47), x, G0 + .1, z + q * 1.4, 5, .02, .4); k.box("paver", (.55, .52, .47), x + q * 2.25, G0 + .1, z, .5, .02, 2.4)
        k.box("plain", (.05, .3, .38), x, G0 + .02, z, 4, .02, 2.4, .8); PONDS.append([k.m @ V3((x, G0 + .1, z)), 4, 2.4])
        for q in (-.9, .9):  # Sun loungers
            k.within(turn(x + q, G0 + .12, z - 2.2, .1 * q), lambda: (k.box("wood", (.42, .26, .15), 0, .22, 0, .62, .05, 1.7), k.box("plain", (.7, .68, .62), 0, .27, .05, .56, .07, 1.5), [k.box("wood", TIMBER, a_, 0, b_, .05, .22, .05, .5) for a_ in (-.26, .26) for b_ in (-.7, .7)]))
PONDS = []

RUST = (.2, .085, .045)
def footings(k, W, D, rods=True, grow=False):
    """Strip footings, a slab over them, and the column starters standing out of it."""
    k.box("concrete", CONC, 0, G0 - .02, -.4, W + 1.4, .32, D + 1.9)
    if rods:
        for x in (-1, -.34, .34, 1):
            for z in (-1, 0, 1): starter(k, x * (W / 2 - .12), .6, -.6 + z * (D / 2 - .12))
def starter(k, x, y, z, h=1.1, kick=True):
    if kick: k.box("concrete", CONC, x, y, z, .3, .16, .3)
    for a in (-.09, .09):
        for b in (-.09, .09): k.box("steel", RUST, x + a, y, z + b, .025, h * (.92 + .16 * r()), .025, .5)
    for i in range(int(h / .28)): k.box("steel", RUST, x, y + .22 + i * .28, z, .22, .014, .22, .3)
def scaffold(k, W, D, z=None, lifts=(2.2, 4.3, 6.2), top=7.1, times=None):
    z = -.6 + D / 2 + 1.35 if z is None else z; n = 6; pole = (.36, .35, .34)
    for i, y in enumerate((*lifts, None)):
        y0 = 0 if i == 0 else lifts[i - 1]; y1 = top if y is None else y
        if times: k.anim = times[i]
        for j in range(n):
            x = -W / 2 - .2 + (W + .4) / (n - 1) * j
            for q in (0, .95): k.tube("steel", pole, (x, G0 + y0, z + q), (x, G0 + y1 + (.15 if y else 0), z + q), .028, None, 6, .5, False)
            if y: k.box("steel", pole, x, y, z + .47, .05, .05, 1.1, .5)
        if y:
            for q in (0, .95): k.box("steel", pole, 0, y, z + q, W + .7, .05, .05, .5); k.box("steel", pole, 0, y + .95, z + q, W + .7, .045, .045, .5)
            for q in range(4): k.box("wood", (.42 + .08 * r(), .3, .19), U(-.1, .1), y + .06, z + .13 + q * .225, W + .5 + U(-.2, .3), .045, .21)
        if i < 3:
            j = i % 2; a, b = (-W / 2 - .2, W / 2 + .2)[:: 1 if j else -1]; k.tube("steel", pole, (a, y0 + .3, z + 1), (a + (b - a) * .4, (y or top) + .1, z + 1), .024, None, 5, .5, False)
def blocks_stack(k, x, z, nx, ny, nz, a=0):
    def f():
        for i in range(nx):
            for j in range(ny):
                for l in range(nz):
                    if j == ny - 1 and r() < .35: continue
                    c = U(.29, .38); k.box("concrete", (c, c * .95, c * .84), (i - nx / 2) * .47 + U(-.01, .01), G0 + j * .228, (l - nz / 2) * .17 + U(-.006, .006), .45, .225, .15, .8)
    k.within(turn(x, 0, z, a), f)
def heap(k, x, z, R_, h, tint, layer="earth"):
    n, m = 18, 6; jit = [[U(.86, 1.12) for _ in range(n)] for _ in range(m + 1)]
    P = lambda i, j: (x + math.cos(j * 2 * math.pi / n) * R_ * i / m * jit[i][j % n], G0 - .03 + h * (math.cos(math.pi * min(1, i / m)) * .5 + .5) * (jit[i][j % n] if i else 1), z + math.sin(j * 2 * math.pi / n) * R_ * i / m * jit[i][j % n])
    for i in range(m):
        for j in range(n): q = (P(i, j), P(i, j + 1), P(i + 1, j + 1), P(i + 1, j)); k.face(L[layer], tint, q if i else q[1:], .8)
def mixer(k, x, z, a, drum=False):
    def f():
        o = (.55, .16, .03); drum and [k.tube("plain", o, (0, .95, 0), (.32, 1.35, 0), .42, .42, 14), k.tube("plain", o, (.32, 1.35, 0), (.55, 1.64, 0), .42, .24, 14, None, False), k.tube("plain", o, (-.25, .64, 0), (0, .95, 0), .2, .42, 14), k.tube("plain", (.03, .03, .03), (.5, 1.57, 0), (.55, 1.64, 0), .2, .2, 12)]
        for b in (-.5, .5): k.tube("steel", (.12, .12, .13), (-.5, .1, b), (.1, 1.1, b), .035, None, 5); k.tube("steel", (.12, .12, .13), (.55, .1, b), (.1, 1.1, b), .035, None, 5); k.tube("plain", (.02, .02, .02), (-.5, .22, b * 1.02), (-.5, .22, b * 1.18), .22, None, 14)
        k.box("plain", (.09, .1, .12), -.55, .55, 0, .4, .45, .5)
    k.within(turn(x, G0, z, a), f)

# ---------------------------------------------------------------- the estate
near, far15, p15 = Kit(), Kit(), Kit(); TREES, CARS, LAMPS = [], [], []
def tree(m, kind, x, z, sc=1.0, a=None, grp="e"):
    p = m @ V3((x, G0, z)); TREES.append(dict(k=kind, p=[round(p.x, 2), round(p.y, 2), round(p.z, 2)], s=round(sc * U(.9, 1.1), 2), a=round(U(0, 6.28) if a is None else a, 2), g=grp))
PINK_POSTS = {}
k = near
for p in PLOTS.values():
    m = frame_of(p); w, d, s, n = p["w"], p["d"], p["s"], p["n"]; k.m = Matrix(); W, D = w * .62, d * .46
    if n != 15:
        if p["st"] != "S":
            for x, z in p["inner"]: k.box("concrete", (.5, .49, .46), x, G0 - .05, z, .24, .62, .24); k.box("plain", (.7, .7, .66), x, G0 + .57, z, .2, .04, .2, .5)
        k.m = m
        if p["st"] == "S":
            kind = 2 if n in (5, 12, 28) else 1 if n == 9 or n % 2 == 0 else 0; yard(k, w, d, s, kind == 0)
            if kind == 0: villa(k, W, D, s, .75, WALLS[n % 5] if n != 13 else (.78, .77, .74))
            elif kind == 1: bungalow(k, w, d, s, .75, n)
            else: flats(k, w, d, .65, WALLS[(n + 1) % 5])
            if kind: q = m @ V3((s * w * .19, G0 + .04, d / 2 - 3.4)); CARS.append(dict(p=[round(q.x, 2), round(q.y, 2), round(q.z, 2)], a=round(p["a"] + math.pi / 2, 3), n=n))
            if n != 9: tree(m, rnd.choice(["palm_a", "palm_b"]), -s * w * .4, d * .3, .95)
            if n not in (20, 21): tree(m, rnd.choice(["mango_b", "palm_a", "ashoka"]), s * w * .4, -d * .38, .8)
            for i in range(5): tree(m, "ashoka" if n in (1, 13, 23) else "shrub", -s * (w / 2 - 1.5), -d / 2 + 1.7 + i * 1.7, .62 if n in (1, 13, 23) else 1.1)
            for i in range(4): tree(m, rnd.choice(["ixora", "shrub"]), s * U(.36, .4) * w, d / 2 - 1.6 - i * .9, .8)
            if n % 2: tree(m, "banana", s * w * .32, -d * .4, .9)
        elif p["st"] == "U":
            footings(k, W, D, False); q4 = math.pi / 2; f, g = -.6 + D / 2, s * W * .3; col = BLOCK
            sides = [(turn(0, .6, f), W, [(-s * W * .28, .12, W * .36, 2.3, "hole"), (s * W * .04, 0, 1.15, 2.4, "hole"), (g, 0, W * .3, 2.35, "hole")]), (turn(0, .6, -.6 - D / 2, 2 * q4), W, [(q * W, .8, W * .17, 1.4, "hole") for q in (-.32, 0, .32)])] + [(turn(sg * W / 2, .6, -.6, sg * q4), D, [(-.24 * D, .8, D * .2, 1.4, "hole"), (.22 * D, .8, D * .2, 1.4, "hole")]) for sg in (1, -1)]
            for t, l, ops in sides: k.within(t, lambda: (facade(k, l, 2.95, ops, col, "block"), k.within(turn(0, 0, -.15, math.pi), lambda: facade(k, l - .3, 2.95, [(-o[0], *o[1:]) for o in ops], col, "block", 0))))
            k.box("block", col, 0, .6, -.8, .15, 2.95, D - .4); k.box("concrete", CONC, 0, 3.55, -.2, W + .8, .26, D + 1.5); scaffold(k, W, D, None, (2.2, 4.3), 5.4)
            for x in (-1, -.34, .34, 1):
                for z in (-1, 0, 1): starter(k, x * (W / 2 - .12), 3.81, -.6 + z * (D / 2 - .12), .95)
            blocks_stack(k, W / 2 + 1.5, D / 2 + 1, 2, 4, 5, .1); heap(k, -W / 2 - .3, D / 2 + 2.9, 1.3, .8, (.5, .4, .28))
        elif p["st"] == "R": footings(k, W, D); blocks_stack(k, W / 2 + 1.2, D / 2 + 1.6, 2, 3, 5, .2)
        if p["st"] in "AH":
            for _ in range(5): tree(m, rnd.choice(["grass", "grass", "shrub"]), U(-.42, .42) * w, U(-.42, .42) * d, U(.7, 1.3))
            if r() < .3: tree(m, rnd.choice(["mango_a", "banana", "mango_b"]), rnd.choice((-1, 1)) * w * .36, -d * .36, .7)
        for _ in range(9): e_ = rnd.choice((-1, 1)); tree(m, "grass", e_ * w * U(.44, .48), U(-.46, .46) * d, U(.5, 1))
k.m = Matrix(); rnd2 = random.Random(3)
def loose(x0, x1, z0, z1, n, a=.05, b=.2):
    for _ in range(n):
        x, z = rnd2.uniform(x0, x1), rnd2.uniform(z0, z1) - 0; h = a + (b - a) * rnd2.random() ** 3; c = rnd2.uniform(.6, 1.15); m = turn(x, G0 - h * .2, z, rnd2.uniform(0, 6)); t = (.34 * c, .3 * c, .25 * c) if rnd2.random() < .6 else (.3 * c, .16 * c, .1 * c)
        q = [m @ V3((sx * h * rnd2.uniform(.5, .8), 0, sz * h * rnd2.uniform(.4, .7))) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))]; top = [v.lerp(m @ V3((0, 0, 0)), .35) + V3((0, h * rnd2.uniform(.5, .8), 0)) for v in q]
        for i in range(4): j = (i + 1) % 4; k.face(L["concrete"], t, (q[i], q[j], top[j], top[i]), .5)
        k.face(L["concrete"], t, top, .5)
for a in ((-19, -5, -3, 11, 70), (-31, -15, 14, 30, 60), (14, 30, -10, 8, 60), (18, 34, 12, 28, 40), (30, 46, -10, 6, 40), (-4, 12, -8.2, -6.6, 24), (0, 14, 10.5, 14, 30)): loose(*a)
f15 = PLOTS[15]; m15 = frame_of(f15); front15 = m15 @ V3((0, 0, f15["d"] / 2)); ROADS = ((286, 362), (694, 770))
for a, b in ROADS:
    x, i = 340, 0
    while x < 1640:
        up = i % 2; v = on_road(x, a + 6 if up else b - 6); t = on_road(x + 59, b - 6 if up else a + 6); dr = 1 if up else -1
        if math.hypot(v[0] - front15.x, v[1] - front15.z) > 7:
            pole = (.16, .165, .17); k.tube("steel", pole, (v[0], 0, v[1]), (v[0], .5, v[1]), .11, .1, 10); k.tube("steel", pole, (v[0], .5, v[1]), (v[0], 5.25, v[1]), .07, .045, 10); k.tube("steel", pole, (v[0], 5.2, v[1]), (v[0], 5.42, v[1] + dr * 1.05), .035, None, 7); k.box("steel", pole, v[0], 5.4, v[1] + dr * 1.3, .26, .07, .66); k.light((1, .66, .34), v[0], 5.385, v[1] + dr * 1.32, .2, .015, .5); LAMPS.append([round(v[0], 2), 5.38, round(v[1] + dr * 1.32, 2)])
        if math.hypot(t[0] - front15.x, t[1] - front15.z) > 13 and r() > .2: tree(Matrix.Translation((0, -.12, 0)), rnd.choice(["mango_b", "palm_a", "mango_a", "palm_b", "ashoka"]), t[0], t[1], .85)
        x += 118; i += 1

rnd3 = random.Random(8)
def weeds(x0, x1, z0, z1, n, grp="e", lo=.5, hi=1.15):
    for _ in range(n): x, z = rnd3.uniform(x0, x1), rnd3.uniform(z0, z1); TREES.append(dict(k="grass" if rnd3.random() > .06 else "shrub", p=[round(x, 2), G0, round(z, 2)], s=round(rnd3.uniform(lo, hi), 2), a=round(rnd3.uniform(0, 6.28), 2), g=grp))
for a in ((-19, -4, -4, 12, 60), (-31, -14, 13, 31, 60), (19, 33, 12, 28, 45), (30, 47, -11, 6, 45), (-2, 14, 10.8, 13.4, 24)): weeds(*a)
for t in range(26): x = 640 + t * 24; v = on_road(x + rnd3.uniform(-8, 8), rnd3.choice((284, 364)) ); weeds(v[0] - .4, v[0] + .4, v[1] - .5, v[1] + .5, 2, "e", .4, .8)
weeds(-1.5, 13, -5.5, 8, 34, "w15", .4, .9)
# ---------------------------------------------------------------- plot 15, in the order it is built. anim = (from, over, gone at, foot | -drop)
W, D = f15["w"] * .62, f15["d"] * .48; f = -.6 + D / 2; s = -1; k = p15; k.m = m15; ALWAYS = (-1, 0, 9, 0); q4 = math.pi / 2; pw, pd = f15["w"], f15["d"]
def an(t, dur, foot=None, drop=None, gone=9): k.anim = (t, dur, gone, foot if drop is None else -drop)
BW, BD = W, D; LINES = [(-BW / 2, BW / 2, "x", f - .075), (-BW / 2, BW / 2, "x", -.6 - BD / 2 + .075), (-.6 - BD / 2, f, "z", -BW / 2 + .075), (-.6 - BD / 2, f, "z", BW / 2 - .075), (-.6 - BD / 2, f, "z", W * .13)]
for x in (-1, 1):  # Setting out: pegs, profile boards and string round the house to come.
    for z in (-1, 1):
        an(.008 + .011 * ((x > 0) * 2 + (x * z > 0)), .012, drop=.9, gone=.97); X, Z = x * (W / 2 + .75), -.6 + z * (D / 2 + .75)
        for a, b in ((0, 0), (.7, 0), (0, .7)): k.box("wood", (.5, .36, .22), X + x * (a - .35), G0 - .1, Z + z * (b - .35), .06, .72, .06)
        k.box("wood", (.55, .4, .25), X, G0 + .46, Z - z * .35, .8, .1, .025); k.box("wood", (.55, .4, .25), X - x * .35, G0 + .46, Z, .025, .1, .8)
for i, (a, b, ax, c) in enumerate(LINES[:4]):
    an(.056 + .008 * i, .008, drop=.4, gone=.97)
    for o in (-.3, .3): k.box("plain", (.9, .85, .6), 0 if ax == "x" else c + o, G0 + .57, c + o if ax == "x" else (a + b) / 2, W + 1.6 if ax == "x" else .012, .012, .012 if ax == "x" else D + 1.6, .4)
an(.4, .16, 0)
for i, (a, b, ax, c) in enumerate(LINES): k.box("concrete", WET, (a + b) / 2 if ax == "x" else c, G0 - (.66 if ax == "x" else .664), c if ax == "x" else (a + b) / 2, b - a + .5 if ax == "x" else .56, .26, .56 if ax == "x" else b - a + .5)
COLS = [(x * (W / 2 - .12), -.6 + z * (D / 2 - .12)) for x in (-1, -.34, .34, 1) for z in (-1, 0, 1)]
for i, (x, z) in enumerate(COLS): an(.5 + i * .012, .1, drop=1.8, gone=9); starter(k, x, G0 - .4, z, 1.95, False)
an(.62, .14, 0)
for a, b, ax, c in LINES: k.box("block", BLOCK, (a + b) / 2 if ax == "x" else c, G0 - .4, c if ax == "x" else (a + b) / 2, b - a if ax == "x" else .24, .42, .24 if ax == "x" else b - a)
an(.78, .16, 0); k.box("concrete", WET, 0, G0 - .02, -.4, W + 1.4, .3, D + 1.9)
for i in range(4): an(.8 + i * .03, .1, drop=1.2, gone=2.95); blocks_stack(k, W / 2 + 1.7, D / 2 - .5 - i * 1.5, 2, 5, 6, U(-.06, .06))
an(.12, .3, G0 - .03, gone=2.95); heap(k, -W / 2 - 1.9, D / 2 + .6, 1.35, .85, (.55, .45, .32))
an(.85, .1, drop=1, gone=2.95); mixer(k, -W / 2 - 1.7, D / 2 - 2.2, .5)
# Concrete columns and the ring beam inside the blockwork.
for i, (x, z) in enumerate(COLS): an(1.12 + i * .012, .42, .6); k.box("concrete", DRY, x, .6, z, .235, 2.95, .235)
WALLSET = []
def bwall(name, m, l, h, ops, t0, t1):
    """A wall laid block by block on the page; here it is one plain sheet each side, for the light."""
    k.anim = (t1, 0, 9, 0); k.within(m, lambda: (facade(k, l, h, ops, BLOCK, "block", .15, chart=True), k.within(turn(0, 0, -.15, math.pi), lambda: facade(k, l, h, [(-o[0], *o[1:]) for o in ops], BLOCK, "block", 0, chart=True)))); g = m15 @ m; o = g @ V3((0, 0, 0)); x = (g @ V3((1, 0, 0))) - o; WALLSET.append(dict(o=[round(q, 3) for q in o], x=[round(x.x, 4), round(x.z, 4)], l=round(l, 3), h=h, ops=[[round(q, 3) for q in o_[:4]] for o_ in ops], t=[t0, t1], c=[k.n - 1, k.n]))
def H_(ops): return [(*o[:4], "hole") for o in ops]
C1, C2 = 2.95 / 13, 2.73 / 12  # one course of blocks, downstairs and upstairs
GF = [(-s * W * .28, C1, W * .36, 9 * C1), (s * W * .04, 0, 1.15, 10 * C1), (s * W * .3, 0, W * .3, 10 * C1)]
bwall("gf", turn(0, .6, f), W, 2.95, H_(GF), 1.02, 1.6); bwall("gb", turn(0, .6, -.6 - D / 2, 2 * q4), W, 2.95, H_([(q * W, 4 * C1, W * .17, 6 * C1) for q in (-.32, 0, .32)]), 1.0, 1.58)
for sg in (1, -1): bwall("gs", turn(sg * W / 2, .6, -.6, sg * q4), D, 2.95, H_([(-.24 * D, 4 * C1, D * .2, 6 * C1), (.22 * D, 4 * C1, D * .2, 6 * C1)]), 1.01, 1.59)
bwall("gi", turn(W * .13, .6, -.6, q4), D - .3, 2.95, H_([(.2 * D, 0, .95, 10 * C1)]), 1.05, 1.6)
an(1.56, .08, drop=.8); [k.box("concrete", DRY, o[0], .6 + o[1] + o[3], f - .075, o[2] + .4, .2, .17) for o in GF]
an(1.6, .1, 0, gone=2.3)
for i in range(5):
    for z in (D / 2 + .3, -D / 2 - 1.4): k.tube("wood", (.45, .33, .2), (-W / 2 + W * i / 4, .4, z), (-W / 2 + W * i / 4, 3.5, z), .05, None, 6)
an(1.62, .1, drop=.7, gone=2.3); k.box("wood", (.5, .38, .24), 0, 3.47, -.2, W + 1.0, .07, D + 1.7)
an(1.7, .16, 3.55); k.box("concrete", WET, 0, 3.55, -.2, W + .86, .27, D + 1.56)
U_, V_, cx, uf = W * .7, D * .84, -s * W * .1, -.4 + D * .42
UC = [(cx + x * (U_ / 2 - .12), -.4 + z * (V_ / 2 - .12)) for x in (-1, 0, 1) for z in (-1, 1)]
for i, (x, z) in enumerate(UC): an(1.82 + i * .01, .1, drop=1.5); starter(k, x, 3.82, z, 3.25, False); an(1.95 + i * .012, .38, 3.82); k.box("concrete", DRY, x, 3.82, z, .235, 2.73, .235)
UF = [(-s * U_ * .2, C2, U_ * .46, 9 * C2)]
bwall("uf", turn(cx, 3.82, uf), U_, 2.73, H_(UF), 1.88, 2.38); bwall("ub", turn(cx, 3.82, -.4 - V_ / 2, 2 * q4), U_, 2.73, H_([(q * U_, 4 * C2, U_ * .22, 6 * C2) for q in (-.24, .24)]), 1.86, 2.36)
for sg in (1, -1): bwall("us", turn(cx + sg * U_ / 2, 3.82, -.4, sg * q4), V_, 2.73, H_([(-.24 * V_, 4 * C2, V_ * .2, 6 * C2), (.22 * V_, 4 * C2, V_ * .2, 6 * C2)]), 1.87, 2.37)
an(2.34, .06, drop=.8); k.box("concrete", DRY, cx - s * U_ * .2, 3.82 + 10 * C2, uf - .075, U_ * .46 + .4, .2, .17)
scaffold(k, W, D, None, times=[(1.1, .14, 2.95, G0), (1.42, .14, 2.92, 2.2), (1.85, .14, 2.88, 4.3), (2.15, .1, 2.84, 6.2)])
an(1.5, .1, drop=.6, gone=1.95); blocks_stack(k, -W * .2, f + 1.8, 1, 2, 2)
# Roof: wall plate, rafters one after another, battens, sheets laid across.
rw, rd = U_ + 1.3, V_ + 1.6; RM = turn(cx, 6.62, -.2) @ Matrix.Rotation(.06, 4, "X")
def roof():
    global RM
    an(2.46, .06, drop=.9); [k.box("wood", (.45, .3, .18), cx, 6.55, -.4 + z * (V_ / 2 - .08), U_, .08, .12) for z in (-1, 1)]
    def rafters():
        for i in range(12): an(2.49 + i * .009, .06, drop=1.3); k.box("wood", (.48 + .06 * r(), .33, .2), -rw / 2 + .1 + (rw - .2) * i / 11, .02, 0, .055, .15, rd - .1)
        for i in range(8): an(2.6 + i * .006, .05, drop=1); k.box("wood", (.52, .37, .23), 0, .17, -rd / 2 + .15 + (rd - .3) * i / 7, rw, .045, .05)
        for i in range(9): an(2.66 + i * .014, .07, drop=1.6); w_ = rw / 9; k.box("sheet", (.3, .31, .33), -rw / 2 + w_ * (i + .5), .216 + .004 * (i % 2), 0, w_ + .03, .02, rd)
    k.within(RM, rafters)
roof(); RAWEND = len(k.F)
# Finish: plaster climbs the blockwork, then windows, boards, paint, yard, planting, lamps.
def finish():
    wall = (.82, .775, .68); e = .03
    def skin(m, l, h, ops, t, fr=True): an(t, .16, .6 if h > 2.9 else 3.82); k.within(m @ Matrix.Translation((0, 0, e)), lambda: facade(k, l + 2 * e, h, ops, wall, th=.17, lit=1))
    g0 = len(k.glass)
    skin(turn(0, .6, f), W, 2.95, [(*GF[0], "win"), (*GF[1], "door"), (*GF[2], "garage")], 2.95); skin(turn(0, .6, -.6 - D / 2, 2 * q4), W, 2.95, [(q * W, 4 * C1, W * .17, 6 * C1, "win") for q in (-.32, 0, .32)], 2.93)
    for sg in (1, -1): skin(turn(sg * W / 2, .6, -.6, sg * q4), D, 2.95, [(-.24 * D, 4 * C1, D * .2, 6 * C1, "win"), (.22 * D, 4 * C1, D * .2, 6 * C1, "win")], 2.94)
    skin(turn(cx, 3.82, uf), U_, 2.73, [(*UF[0], "win")], 2.86); skin(turn(cx, 3.82, -.4 - V_ / 2, 2 * q4), U_, 2.73, [(q * U_, 4 * C2, U_ * .22, 6 * C2, "win") for q in (-.24, .24)], 2.84)
    for sg in (1, -1): skin(turn(cx + sg * U_ / 2, 3.82, -.4, sg * q4), V_, 2.73, [(-.24 * V_, 4 * C2, V_ * .2, 6 * C2, "win"), (.22 * V_, 4 * C2, V_ * .2, 6 * C2, "win")], 2.85)
    k.glass[g0:] = [(*g[:5], (3.12, .1, 9, g[5][3])) for g in k.glass[g0:]]
    an(3.0, .1, 3.5); k.box("plaster", (.76, .71, .61), 0, 3.52, -.2, W + .96, .34, D + 1.66); an(3.0, .1, 6.5); a, b = rw + .1, rd + .1
    for z in (-1, 1): k.box("plaster", wall, cx, 6.5, -.2 + z * b / 2, a, .75, .14)
    for x in (-1, 1): k.box("plaster", wall, cx + x * a / 2, 6.5, -.2, .14, .75, b)
    x = cx + s * U_ * .28; w = U_ * .34
    for i in range(16): an(3.1 + i * .008, .06, 3.86); k.box("wood", TIMBER, x - w / 2 + w * (i + .5) / 16, 3.86, uf + .09, w / 16 * .6, 2.6, .1)
    an(3.05, .1, .55); k.box("paver", (.42, .39, .36), 0, .58, -.3, W + 1.5, .05, D + 2.1); an(3.15, .1, 3.86); rail(k, cx - s * .2, 3.86, f + .72, U_); rail(k, s * (W / 2 + .1), 3.86, -.2, 0, D * .9)
    an(3.15, .12, .6); [k.box("concrete", SLAB, q * W * .47, .6, f + .72, .24, 2.95, .24) for q in (-1, 1)]; an(3.0, .12, drop=1); solar(k, cx, 6.95, -.9, 4); tank(k, s * W * .38, 3.86, -1.7, .4)
    an(3.05, .25, G0 - .05); yard(k, pw, pd, s, True, None); an(3.4, .2, drop=0)
    for q in (-.34, -.1, .14, .38): k.light((1, .62, .3), q * W, 3.5, f + .45, .14, .02, .14)
    k.light((1, .62, .3), s * W * .04 + .85, 2.3, f + .09, .12, .3, .1)
finish(); k.glow[:] = [(g[0], g[1], (3.45, .3, 9, -.001)) for g in k.glow]
for kind, x, z, c in (("palm_a", .4, .3, 1.0), ("palm_c", .41, -.3, .85), ("mango_b", -.4, -.36, .8), ("ixora", .2, .36, 1), ("ixora", .27, .37, 1.1), ("shrub", .1, .37, 1), ("banana", -.38, .05, .8), ("hedge", .43, .1, 1.1), ("hedge", .43, .02, 1.1)): tree(m15, kind, x * pw, z * pd, c, None, "15")
Q = m15 @ V3((-pw * .19, G0 + .05, pd / 2 - 3.6)); CAR15 = dict(p=[round(q, 2) for q in Q], a=round(f15["a"] + math.pi / 2, 3))

# ---------------------------------------------------------------- the town round about: six homes, used again and again
town, TOWN = Kit(), []; spots = []
for gx in range(-8, 9):
    for gz in range(-7, 5):
        x = gx * 15.5 + U(-1.5, 1.5); z = gz * 17 - x * .1 + U(-1.5, 1.5)
        if (-47 + (z + 40) * .17 < x < 60 and -52 < z < 60) or abs(z + 7.6 + x * .1) < 11 or abs(z - 33 + x * .1) < 11: continue
        if r() < .28:
            for a, b, c in ((0, 0, 1.2), (5, 4, 1), (-4, 5, .9)): tree(Matrix(), rnd.choice(["mango_a_far", "mango_b_far", "palm_a_far", "palm_c_far"]), x + a, z + b, c, None, "t")
        else:
            spots.append((x, z, LEAN + (0 if r() > .5 else math.pi) + rnd.choice((0, 0, 0, q4))))
            if r() < .75: tree(Matrix(), rnd.choice(["mango_b_far", "palm_a_far", "palm_b_far", "mango_a_far", "ashoka_far"]), x + 6.6, z + U(-6, 6), .85, None, "t")
for i in range(6):
    town.m = Matrix(); a, b = len(town.F), len(town.glass); x, z, an_ = spots[i * 7 + 3]
    if i % 3 == 2: villa(town, 9, 7, 1, .5, WALLS[i % 5], False)
    elif i == 4: flats(town, 14, 14, .5, WALLS[2], False)
    else: bungalow(town, 14.5, 15, 1 if i % 2 else -1, .5, i, False)
    for q in (-1, 1): town.box("plaster", (.55, .5, .44), q * 6.9, G0, 0, .2, 1.5, 14); town.box("plaster", (.55, .5, .44), 0, G0, q * 7, 14, 1.5, .2) if q < 0 else town.box("plaster", (.55, .5, .44), -2.5, G0, 7, 9, 1.5, .2)
    TOWN.append((a, len(town.F), b, len(town.glass)))
SPOT = [(i * 0 + rnd.choice([0, 1, 2, 3, 5, 0, 1, 3, 4]), x, z, a) for i, (x, z, a) in enumerate(spots)]
for i in range(6): x, z, a = spots[i * 7 + 3]; SPOT[i * 7 + 3] = (i, x, z, a)

# ---------------------------------------------------------------- charts for baked light
def pack(F, px):
    """Every flat face gets its own patch, sized by its area. Returns uv for each face and pixels per metre.
    The sort is stable and sizes are rounded, so machines with other processors lay the same map."""
    ch = {}
    for i, (w, _, _, _, dens, c, uv) in enumerate(F):
        if uv is None:
            o = w[0]; e = (w[1] - o).normalized(); nn = (w[1] - o).cross(w[2] - o); nn = nn.normalized() if nn.length > 1e-9 else V3((0, 1, 0)); g = nn.cross(e); uv = [((q - o).dot(e), (q - o).dot(g)) for q in w]
            a, b = min(u[0] for u in uv), min(u[1] for u in uv); uv = [(u[0] - a, u[1] - b) for u in uv]
        ch.setdefault(c or i, []).append((i, uv, dens))
    keys = list(ch); size = np.array([(max(u[0] for _, uv, _ in ch[c] for u in uv), max(u[1] for _, uv, _ in ch[c] for u in uv)) for c in keys]); dn = np.array([ch[c][0][2] for c in keys])
    def go(den):
        wh = np.maximum(1.5, size * (den * dn)[:, None]); rot = wh[:, 1] > wh[:, 0]; wh2 = np.where(rot[:, None], wh[:, ::-1], wh); box_ = np.ceil(np.round(wh2, 2)) + 4; o = np.argsort(-box_[:, 1], kind="stable"); x = y = h = 0; pos = np.zeros((len(keys), 2))
        for i in o:
            bw, bh = box_[i]
            if bw > px: return None
            if x + bw > px: x = 0; y += h; h = 0
            if h == 0: h = bh
            pos[i] = (x + 2, y + 2); x += bw
            if y + h > px: return None
        return pos, wh, rot
    lo, hi = .5, 400
    for _ in range(22): mid = (lo * hi) ** .5; lo, hi = (mid, hi) if go(mid) else (lo, mid)
    pos, wh, rot = go(lo); out = [None] * len(F); rects = {}
    for j, c in enumerate(keys):
        s_ = wh[j] / np.maximum(size[j], 1e-6)
        for i, uv, _ in ch[c]:
            q = [(u[0] * s_[0], u[1] * s_[1]) for u in uv]; q = [(b, a) if rot[j] else (a, b) for a, b in q]; out[i] = [((pos[j][0] + a) / px, (pos[j][1] + b) / px) for a, b in q]
        if isinstance(c, tuple): rects[c[1]] = [round(float(v), 5) for v in (pos[j][0] / px, pos[j][1] / px, s_[0] / px, s_[1] / px)] + [int(rot[j])]
    print("atlas", px, "charts", len(keys), "px/m", round(lo, 1), flush=True); return out, rects

def tile_uv(w, layer):
    """The same mapping the page's shader works out for itself."""
    nn = (w[1] - w[0]).cross(w[2] - w[0]).normalized(); R_ = Matrix.Rotation(-LEAN, 3, "Y"); nn = R_ @ nn; P = [R_ @ p for p in w]; M = METRES[layer]
    if abs(nn.y) > max(abs(nn.x), abs(nn.z)):
        h = math.hypot(nn.x, nn.z)
        if h > .15: dx, dz = nn.x / h, nn.z / h; return [((p.x * dz - p.z * dx) / M, -(p.x * dx + p.z * dz) / abs(nn.y) / M) for p in P]
        return [(p.x / M, -p.z / M) for p in P]
    if abs(nn.x) > abs(nn.z): return [(p.z / M, p.y / M) for p in P]
    return [(p.x / M, p.y / M) for p in P]

# ---------------------------------------------------------------- Blender scene
def B(p): return (p.x, -p.z, p.y)
sc = reset(); sc.view_settings.look = "AgX - Medium High Contrast"
MATS = []
TMP = ROOT / "cache" / "tmp"; TMP.mkdir(parents=True, exist_ok=True)
def bimg(a, name):
    Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype("u1")).save(TMP / f"{name}.png"); im = bpy.data.images.load(str(TMP / f"{name}.png")); im.colorspace_settings.name = "Non-Color"; return im
class N:
    """A short way to wire shader nodes."""
    def __init__(k, m): m.use_nodes = True; k.t = m.node_tree; k.b = k.t.nodes["Principled BSDF"]
    def new(k, kind, **ins):
        n_ = k.t.nodes.new("ShaderNode" + kind)
        for a, v in ins.items():
            a = {"i0": 0, "i1": 1, "i2": 2}.get(a, a)
            if hasattr(v, "default_value"): k.t.links.new(v, n_.inputs[a])
            else: n_.inputs[a].default_value = v
        return n_
    def math(k, op, a, b=0.0, clamp=False): n_ = k.new("Math", i0=a, i1=b); n_.operation = op; n_.use_clamp = clamp; return n_.outputs[0]
    def mix(k, f, a, b, mode="MIX"):
        n_ = k.t.nodes.new("ShaderNodeMix"); n_.data_type = "RGBA"; n_.blend_type = mode
        for i, v in ((0, f), (6, a), (7, b)):
            if hasattr(v, "default_value"): k.t.links.new(v, n_.inputs[i])
            else: n_.inputs[i].default_value = v if i == 0 else (*v, 1)
        return n_.outputs[2]
    def noise(k, scale, detail=4, vec=None, rough=.55): n_ = k.new("TexNoise", Scale=scale, Detail=detail, Roughness=rough); n_.inputs["Vector"].default_value if vec is None else k.t.links.new(vec, n_.inputs["Vector"]); return n_.outputs[0]
    def ramp(k, v, a, b): n_ = k.new("MapRange", Value=v); n_.inputs[1].default_value = a; n_.inputs[2].default_value = b; n_.interpolation_type = "SMOOTHSTEP"; return n_.outputs[0]
    def attr(k, name): n_ = k.t.nodes.new("ShaderNodeAttribute"); n_.attribute_name = name; return n_
def surface(i, name):
    m = bpy.data.materials.new(name); x = N(m); uv = x.t.nodes.new("ShaderNodeUVMap"); uv.uv_map = "tile"; t = x.t.nodes.new("ShaderNodeTexImage"); t.image = bimg(DET[i][::2, ::2] * .4, "det" + name); x.t.links.new(uv.outputs[0], t.inputs[0]); tx = x.mix(1.0, t.outputs[0], (2.5, 2.5, 2.5), "MULTIPLY"); col = x.mix(1.0, x.attr("tint").outputs[0], tx, "MULTIPLY")
    g = x.t.nodes.new("ShaderNodeNewGeometry"); P = g.outputs["Position"]; z = x.t.nodes.new("ShaderNodeSeparateXYZ"); x.t.links.new(P, z.inputs[0]); H = z.outputs[2]
    big = x.noise(.55, 5, P); fine = x.noise(5, 5, P)
    if i in (0, 1, 2, 9):  # Red dust thrown up from the ground, rain streaks from above, uneven paint.
        lift = x.math("ADD", H, x.math("MULTIPLY", big, -.9)); dust = x.math("SUBTRACT", 1.0, x.ramp(lift, -.1, .75)); col = x.mix(x.math("MULTIPLY", dust, (.6, .5, .12, 0, 0, 0, 0, 0, 0, .1)[i]), col, (.3, .13, .07))
        mp = x.new("Mapping"); x.t.links.new(P, mp.inputs[0]); mp.inputs["Scale"].default_value = (3.2, 3.2, .16); nz = x.t.nodes.new("ShaderNodeSeparateXYZ"); x.t.links.new(g.outputs["Normal"], nz.inputs[0]); up = x.ramp(x.math("ABSOLUTE", nz.outputs[2]), .3, .7); st = x.math("MULTIPLY", x.ramp(x.noise(1.4, 6, mp.outputs[0], .65), .52, .78), x.math("SUBTRACT", 1.0, up)); col = x.mix(x.math("MULTIPLY", st, .3 if i == 0 else .42), col, (.13, .115, .09)); col = x.mix(.5, col, x.mix(1.0, col, x.mix(big, (.84, .83, .81), (1.12, 1.12, 1.12)), "MULTIPLY"))
    if i in (6, 7, 8): st = x.ramp(x.noise(.9, 7, P, .65), .45, .75); col = x.mix(x.math("MULTIPLY", st, .5), col, (.1, .06, .04)); col = x.mix(.6, col, x.mix(1.0, col, x.mix(fine, (.6, .6, .6), (1.35, 1.32, 1.3)), "MULTIPLY"))
    if i == 4: col = x.mix(.7, col, x.mix(1.0, col, x.mix(big, (.55, .5, .5), (1.4, 1.4, 1.35)), "MULTIPLY"))
    x.t.links.new(col, x.b.inputs["Base Color"]); x.b.inputs["Roughness"].default_value = ROUGH[i]; return m
for i, nm in enumerate(L): MATS.append(surface(i, nm))
def emit(name, col, power): m = mat(name, (0, 0, 0), .5, 0, Emission_Color=(*col, 1), Emission_Strength=power); return m
GLOWM = emit("glow", (1, .62, .3), 9); LIT = [emit(f"lit{i}", c, 2.1) for i, c in enumerate(((1, .6, .3), (1, .66, .38), (1, .56, .26), (1, .74, .5)))]; DARK = mat("dark", (.012, .016, .024), .06)

def build(name, F, uvs=None):
    v, f_, t, u, tint, li = [], [], [], [], [], []
    for i, (w, lay, col, *_r) in enumerate(F): j = len(v); v += [B(p) for p in w]; f_.append(tuple(range(j, j + len(w)))); t += tile_uv(w, lay); u += uvs[i] if uvs else [(0, 0)] * len(w); tint += [(*col, 1)] * len(w); li.append(lay)
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f_); [me.materials.append(m) for m in MATS]
    a = me.uv_layers.new(name="tile"); a.data.foreach_set("uv", np.asarray(t, "f").ravel()); b = me.uv_layers.new(name="macro"); b.data.foreach_set("uv", np.asarray(u, "f").ravel()); c = me.color_attributes.new("tint", "FLOAT_COLOR", "POINT"); c.data.foreach_set("color", np.asarray(tint, "f").ravel()); me.polygons.foreach_set("material_index", li); me.update()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
def lights(name, glass, glow):
    v, f_, mi = [], [], []
    for g in glass: j = len(v); v += [B(p) for p in g[0]]; f_.append((j, j + 1, j + 2, j + 3)); mi.append(1 + g[3] if g[4] else 5)
    for g in glow: j = len(v); v += [B(p) for p in g[0]]; f_.append((j, j + 1, j + 2, j + 3)); mi.append(0)
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f_); [me.materials.append(m) for m in (GLOWM, *LIT, DARK)]; me.polygons.foreach_set("material_index", mi); me.update(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o

# Ground. The page finds its place in the picture from where a point stands, so no patches are needed.
NEAR, FAR = (-64.0, -60.0, 144.0, 126.0), (-230.0, -215.0, 460.0, 380.0)  # x, z, width, depth
def paint(rect, px, detail):
    """Red = grass, green = white lime, blue = worn or wheel-marked."""
    X, Z, W_, D_ = rect; S_ = px / W_; H = int(px * D_ / W_); im = Image.new("RGB", (px, H), (120, 0, 0)); g, lime, worn = [Image.new("L", (px, H), c) for c in (150, 0, 0)]; q = lambda p: ((p[0] - X) * S_, (p[1] - Z) * S_); dg, dl, dw = map(ImageDraw.Draw, (g, lime, worn))
    if detail:
        for p in PLOTS.values(): dg.polygon([q(c) for c in p["c"]], dict(S=235, A=140, H=205, U=45, R=70)[p["st"]])
        for a, b in ROADS:
            for y in (a - 5, b + 5): dg.line([q(on_road(-900, y)), q(on_road(2800, y))], 40, int(.8 * S_))
            y = (a + b) / 2
            for x in range(300, 1700, 40): dl.line([q(on_road(x, y)), q(on_road(x + 18, y))], 190, max(1, int(.13 * S_)))
            for o in (-17, -9, 9, 17): dw.line([q(on_road(-900, y + o)), q(on_road(2800, y + o))], 120, int(.32 * S_))
        for path in ([(-34, -9.5), (-21, -3), (-9, 7), (-3, 13.5)], [(-21, 14), (-14, 7), (-7.5, -4.5)], [(17, 13), (27, 21), (31, 30)], [(33, -7), (41, 2), (52, 9)], [(-30, 14), (-24, 24), (-26, 33)]):  # Short cuts people take over empty plots
            dg.line([q(v) for v in path], 0, int(1.0 * S_), "curve"); dw.line([q(v) for v in path], 95, int(.5 * S_), "curve")
        for p in PLOTS.values():
            if p["st"] in "UR": m = frame_of(p); dw.line([q(((m @ V3(v)).x, (m @ V3(v)).z)) for v in ((2, 0, 9), (1.5, 0, 5), (3, 0, 3))], 200, int(2.4 * S_)); dg.line([q(((m @ V3(v)).x, (m @ V3(v)).z)) for v in ((2, 0, 9), (1.5, 0, 5))], 10, int(2.6 * S_))
            if p["st"] in "AH": m = frame_of(p); a = [U(-4, 4) for _ in range(4)]; [dw.line([q(((m @ V3(v)).x, (m @ V3(v)).z)) for v in ((a[0] + o, 0, 8), (a[1] + o, 0, 3), (a[2] + o, 0, -2), (a[3] + o, 0, -8))], 150, int(.3 * S_), "curve") for o in (-.75, .75)]
            if p["st"] != "S" and p["n"] != 15:
                c = [q(v) for v in p["inner"]]; dl.line([*c, c[0]], 185, max(1, int(.12 * S_)))
                if p["st"] in "AHR": numeral(lime, q, S_, p)
    g = g.filter(ImageFilter.GaussianBlur(.5 * S_)); worn = worn.filter(ImageFilter.GaussianBlur(.12 * S_)); return np.stack([np.asarray(c).astype("f") / 255 for c in (g, lime, worn)], -1)
from PIL import ImageFont
FONT = None
def numeral(im, q, S_, p, at=None, size=None):
    global FONT
    if FONT is None:
        import glob, urllib.request; FONT = grab("https://github.com/google/fonts/raw/main/ofl/archivoblack/ArchivoBlack-Regular.ttf", "font/ab.ttf")
    h = int((size or 3.4) * S_); f_ = ImageFont.truetype(FONT, h); t = Image.new("L", (h * 3, h * 2), 0); ImageDraw.Draw(t).text((h * 1.5, h), str(p["n"]), 205, f_, "mm"); t = t.rotate(math.degrees(LEAN), 3)
    x, y = at or q((p["mid"][0], p["mid"][1] + (5.6 if p["st"] == "R" else 0))); im.paste(Image.new("L", t.size, 205), (int(x - t.width / 2), int(y - t.height / 2)), t.point(lambda v: v))
def ground_mat(name, rect, paintpx, mode):
    """Laterite, grass, lime and tracks mixed by the painted plan and broken up by noise."""
    m = bpy.data.materials.new(name); x = N(m); g = x.t.nodes.new("ShaderNodeNewGeometry"); P = g.outputs["Position"]
    def tex(i, met): mp = x.new("Mapping"); x.t.links.new(P, mp.inputs[0]); mp.inputs["Scale"].default_value = (1 / met,) * 3; mp.inputs["Rotation"].default_value[2] = LEAN; t = x.t.nodes.new("ShaderNodeTexImage"); t.image = bimg(DET[i] * .4, name + str(i)); x.t.links.new(mp.outputs[0], t.inputs[0]); return x.mix(1.0, t.outputs[0], (2.5, 2.5, 2.5), "MULTIPLY")
    uv = x.t.nodes.new("ShaderNodeUVMap"); uv.uv_map = "plan"; t = x.t.nodes.new("ShaderNodeTexImage"); t.image = bimg(paintpx, name + "plan"); t.extension = "EXTEND"; x.t.links.new(uv.outputs[0], t.inputs[0]); s_ = x.t.nodes.new("ShaderNodeSeparateColor"); x.t.links.new(t.outputs[0], s_.inputs[0]); G, Li, Wo = s_.outputs
    big, mid, small = x.noise(.16, 6, P), x.noise(.9, 8, P, .65), x.noise(7, 6, P, .6)
    if mode == "road":
        a = x.mix(1.0, tex(3, METRES[3]), (.062, .062, .066), "MULTIPLY"); a = x.mix(x.ramp(big, .42, .62), a, x.mix(1.0, a, (.62, .62, .66), "MULTIPLY")); a = x.mix(x.math("MULTIPLY", Wo, .55), a, x.mix(1.0, a, (.6, .6, .62), "MULTIPLY")); a = x.mix(x.math("MULTIPLY", x.ramp(mid, .55, .75), .5), a, (.16, .085, .055)); col = x.mix(x.math("MULTIPLY", Li, x.ramp(small, .3, .55)), a, (.55, .54, .5)); rough = .6
    else:
        e = x.mix(1.0, tex(4, METRES[4]), (.2, .14, .1), "MULTIPLY"); e = x.mix(x.ramp(small, .35, .7), e, x.mix(1.0, e, (1.3, 1.27, 1.2), "MULTIPLY")); e = x.mix(x.math("MULTIPLY", Wo, .95), e, x.mix(1.0, e, (.42, .4, .4), "MULTIPLY"))
        gr = x.mix(1.0, tex(5, METRES[5]), (.075, .09, .032), "MULTIPLY"); gr = x.mix(x.ramp(mid, .4, .7), gr, x.mix(1.0, gr, (1.7, 1.35, .95), "MULTIPLY")); tuft = x.noise(19, 5, P, .7); k_ = x.math("ADD", G, x.math("ADD", x.math("MULTIPLY", x.math("SUBTRACT", mid, .5), .55), x.math("ADD", x.math("MULTIPLY", x.math("SUBTRACT", big, .5), .7), x.math("ADD", x.math("MULTIPLY", x.math("SUBTRACT", small, .5), 1.1), x.math("MULTIPLY", x.math("SUBTRACT", tuft, .5), 1.5))))); k_ = x.math("SUBTRACT", k_, x.math("MULTIPLY", Wo, .7)); col = x.mix(x.ramp(k_, .46, .6), e, gr); col = x.mix(x.math("MULTIPLY", Li, x.ramp(small, .36, .56)), col, (.62, .6, .55)); rough = .95
    x.t.links.new(col, x.b.inputs["Base Color"]); x.b.inputs["Roughness"].default_value = rough; return m
LC_, LS_ = math.cos(LEAN), math.sin(LEAN)
def along(rect):
    """The same field turned to run with the roads. Kerbs then follow the pixels of the map and do not break into steps."""
    x, z, w, d = rect; cx, cz = x + w / 2, z + d / 2; return [round(cx * LC_ - cz * LS_ - w / 2, 3), round(cx * LS_ + cz * LC_ - d / 2, 3), w, d]
def ground(rect, px, detail):
    """Strips along the roads, leaving out plot 15."""
    pl = paint(rect, px, detail); gm, rm = ground_mat("gr", rect, pl, "earth"), ground_mat("rd", rect, pl, "road"); v, f_, mi = [], [], []; pave = MATS[2]
    def strip(x0, x1, a, b, y0, y1, m):
        nx = max(1, int((x1 - x0) / 300))
        for i in range(nx): a0, a1 = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx; j = len(v); v.extend([(*[q for q in on_road(a0, b)], y1), (*on_road(a1, b), y1), (*on_road(a1, a), y0), (*on_road(a0, a), y0)]); f_.append((j, j + 1, j + 2, j + 3)); mi.append(m)
    lo, hi = -2400, 3600
    for a, b, holes in ((-2600, 286, None), (362, 528, (778, 928)), (528, 694, None), (770, 2600, None)):
        for x0, x1 in ([(lo, holes[0]), (holes[1], hi)] if holes else [(lo, hi)]): strip(x0, x1, a, b, G0, G0, 0)
    for a, b in ROADS:
        strip(lo, hi, a + 10, b - 10, .04, .04, 1)
        for sg, e in ((1, a), (-1, b)):
            y = lambda o: e + sg * o
            for o0, o1, h0, h1, mm in ((0, .2, G0, .2, 0), (.2, 6.4, .2, .2, 2), (6.4, 6.5, .2, -.3, 2), (6.5, 9, -.3, -.3, 2), (9, 9.1, -.3, .16, 2), (9.1, 10.4, .16, .16, 2), (10.4, 10.5, .16, .04, 2)):
                q = sorted([(y(o0), h0), (y(o1), h1)]); strip(lo, hi, q[0][0], q[1][0], q[0][1], q[1][1], mm)
    me = bpy.data.meshes.new("ground"); me.from_pydata([(x, -z, y) for x, z, y in v], [], f_); [me.materials.append(m) for m in (gm, rm, pave)]; me.polygons.foreach_set("material_index", mi); X, Z, W_, D_ = rect
    a = me.uv_layers.new(name="plan"); idx = [l.vertex_index for l in me.loops]; uv = [((v[i][0] - X) / W_, 1 - (v[i][1] - Z) / D_) for i in idx]; a.data.foreach_set("uv", np.asarray(uv, "f").ravel()); b = me.uv_layers.new(name="tile"); b.data.foreach_set("uv", np.asarray([(v[i][0] / 2.6, v[i][1] / 2.6) for i in idx], "f").ravel()); c = me.color_attributes.new("tint", "FLOAT_COLOR", "POINT"); c.data.foreach_set("color", np.asarray([(.36, .35, .33, 1)] * len(v), "f").ravel()); me.update()
    x0, z0, w_, d_ = along(rect); k = me.uv_layers.new(name="along"); k.data.foreach_set("uv", np.asarray([((v[i][0] * LC_ - v[i][1] * LS_ - x0) / w_, 1 - (v[i][0] * LS_ + v[i][1] * LC_ - z0) / d_) for i in idx], "f").ravel())
    o = bpy.data.objects.new("ground", me); sc.collection.objects.link(o); return o, v, f_

# Plot 15's own ground: a grid whose lines follow the trenches, so the digging has clean sides.
def g15(depth):
    ip = f15["c"]; inv = m15.inverted(); C_ = [inv @ V3((c[0], 0, c[1])) for c in ip]; hw, hd = pw / 2, pd / 2; T, E = .34, .06
    def lines(h, cuts): q = {-h, h}; [q.update((c - T, c - T + E, c + T - E, c + T)) for c in cuts]; [q.add(-h + 2 * h * i / 56) for i in range(57) if all(abs(-h + 2 * h * i / 56 - c) > T + .05 or abs(-h + 2 * h * i / 56 - c) < T - .12 for c in cuts)]; return sorted(q)
    vx, hz = [l[3] for l in LINES if l[2] == "z"], [l[3] for l in LINES if l[2] == "x"]; xs, zs = lines(hw, vx), lines(hd, hz); skew = .07; nr = random.Random(5); P, dig = [], []
    for z in zs:
        for x in xs:
            t = max(0, min(1, (abs(x) - BW / 2 - 1) / (hw - BW / 2 - 1))); X = x + math.copysign(1, 1) * z * skew * t
            trench = 0; dist = 9
            for a, b, ax, c in LINES:
                u, w_ = (x, z) if ax == "x" else (z, x)
                if a - T - .001 < u < b + T + .001:
                    dd = abs(w_ - c); trench = max(trench, min(1, max(0, (T - dd) / E)) * min(1, (u - a + T) / E, (b + T - u) / E)); dist = min(dist, dd)
                else: dist = min(dist, math.hypot(w_ - c, max(a - u, u - b)))
            out = abs(x) > BW / 2 or z > f or z < -.6 - BD / 2; h = .34 * math.exp(-((dist - .95) / .33) ** 2) * (nr.uniform(.55, 1.15) if out else .35) * (1 if dist > T + .02 else 0) * (0 if abs(x - s * W * .3) < 1.2 and z > 0 else 1)
            P.append((X, z)); dig.append(max(-1, -.72 * trench + h) if t < .95 else 0)
    nx = len(xs); F = [(j * nx + i, (j + 1) * nx + i, (j + 1) * nx + i + 1, j * nx + i + 1) for j in range(len(zs) - 1) for i in range(nx - 1)]; W3 = [m15 @ V3((x, G0 + d_ * depth, z)) for (x, z), d_ in zip(P, dig)]; uv = [(x / pw + .5, z / pd + .5) for x, z in P]; return W3, F, uv, dig
def ground15(depth, stage):
    W3, F, uv, dig = g15(depth); px = 1024; g_, li, wo = [Image.new("L", (px, px), c) for c in (135, 0, 0)]; dg, dl, dw = map(ImageDraw.Draw, (g_, li, wo)); q = lambda x, z: ((x / pw + .5) * px, (z / pd + .5) * px); S_ = px / pw
    if stage == 0:
        for o in (-.75, .75): dw.line([q(1 + o, 8), q(.4 + o, 3), q(1.5 + o, -2), q(3 + o, -8)], 130, int(.3 * S_), "curve")
    else: dg.rectangle([*q(-W / 2 - 1.6, -.6 - D / 2 - 1.4), *q(W / 2 + 1.6, pd / 2)], 0); dg.line([q(-6, 5), q(6, 5)], 0, int(4 * S_)); [dw.line([q(2.6 + o, 9), q(2.2 + o, 6), q(3 + o, 4)], 220, int(.34 * S_), "curve") for o in (-.8, -.6, .8, .6)]; dw.ellipse([*q(-6, 3), *q(-3, 6)], 170)
    if stage == 3: dg.rectangle([0, 0, px, px], 245); dw.rectangle([0, 0, px, px], 0)
    if stage < 3: a, b = .045, .955; dl.line([(px * a, px * a), (px * b, px * a), (px * b, px * b), (px * a, px * b), (px * a, px * a)], 185, int(.12 * S_))
    if stage == 0:
        t = Image.new("L", (px, px), 0); numeral(t, None, S_, dict(n=15, st="A", mid=(0, 0)), (px / 2, px / 2 + 0 * S_), 3.6); t = t.rotate(180 - math.degrees(LEAN)); li = Image.fromarray(np.maximum(np.asarray(li), np.asarray(t))); fr = ImageDraw.Draw(li); hx, hz = W / 2, D / 2; c = [q(-hx, -.6 - hz), q(hx, -.6 - hz), q(hx, -.6 + hz), q(-hx, -.6 + hz)]; fr.line([*c, c[0]], 170, int(.09 * S_))
    g_ = g_.filter(ImageFilter.GaussianBlur(.35 * S_)); wo = wo.filter(ImageFilter.GaussianBlur(.1 * S_)); pl = np.stack([np.asarray(c).astype("f") / 255 for c in (g_, li, wo)], -1); m = ground_mat(f"g15{stage}", None, pl, "earth")
    me = bpy.data.meshes.new("g15"); me.from_pydata([B(p) for p in W3], [], F); me.materials.append(m); a = me.uv_layers.new(name="plan"); idx = [l.vertex_index for l in me.loops]; a.data.foreach_set("uv", np.asarray([(uv[i][0], 1 - uv[i][1]) for i in idx], "f").ravel()); me.update(); o = bpy.data.objects.new("g15", me); sc.collection.objects.link(o); return o

def bake(o, uv, w, h, spp, name, sel=None, into=None):
    """Light and colour together, for matt surfaces."""
    im = into or bpy.data.images.new(name, w, h, float_buffer=True); im.colorspace_settings.name = "Non-Color" if im.is_float else "sRGB"
    for m in {m for m in o.data.materials}:
        t = m.node_tree.nodes.get("BAKE") or m.node_tree.nodes.new("ShaderNodeTexImage"); t.name = "BAKE"; t.image = im; t.select = True; m.node_tree.nodes.active = t
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; o.data.uv_layers.active = o.data.uv_layers[uv]; c = sc.cycles; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .015; bk = sc.render.bake; bk.use_pass_direct = bk.use_pass_indirect = bk.use_pass_color = True; bk.margin = 3; bk.use_clear = into is None
    import time; t0 = time.time(); bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT", "COLOR"}, margin=3, use_clear=into is None); print("BAKE", name, w, h, spp, f"{time.time() - t0:.0f}s", flush=True); assert arr(im).max() > 0, "baked nothing"; return im
def arr(im): a = np.empty(len(im.pixels), "f"); im.pixels.foreach_get(a); return a.reshape(im.size[1], im.size[0], 4)[::-1, :, :3]
def enc(a): x = np.clip(a / RANGE, 0, 1); return (np.where(x < .0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - .055) * 255 + .5).astype("u1")
def save(a, name):
    np.savez_compressed(OUT / f"{name}.npz", a=a.astype("f2")); Image.fromarray(enc(a)).save(OUT / f"{name}.png")

PLANTS = {}
def plants(show15=False, hi=True):
    f_ = HERE / "plants_raw.glb"
    if not f_.exists(): print("no plants yet"); return
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(f_)); [PLANTS.setdefault(o.name.split(".")[0], o.data) for o in bpy.data.objects if o not in old]; [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o not in old]
    for t in TREES:
        if t["g"] == "15" and not show15 or t["g"] == "w15" and show15 is not None: continue
        o = bpy.data.objects.new("plant", PLANTS[t["k"]]); o.location = (t["p"][0], -t["p"][2], t["p"][1]); o.rotation_euler = (0, 0, t["a"]); o.scale = (t["s"],) * 3; sc.collection.objects.link(o)
def daylight():
    """sun: low sun and open sky, clear long shadows. lamp: only street lamps, windows and house lights."""
    if A_.light == "lamp":
        w = sc.world or bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; [setattr(q.inputs[1], "default_value", 0) for q in w.node_tree.nodes if q.type == "BACKGROUND"]
        for x, y, z in LAMPS: l_ = bpy.data.lights.new("lamp", "SPOT"); l_.energy = 1500; l_.spot_size = R(150); l_.spot_blend = .8; l_.shadow_soft_size = .16; l_.color = (1, .6, .28); q = bpy.data.objects.new("lamp", l_); sc.collection.objects.link(q); q.location = (x, -z, y - .05)
        return
    sky("qwantani_dusk_2_puresky", "4k", .4, 238, (.74, .88, 1.16)); d = bpy.data.lights.new("sun", "SUN"); d.energy = 4.6; d.angle = R(2.5); d.color = (1, .6, .33); o = bpy.data.objects.new("sun", d); sc.collection.objects.link(o); look(o, (-60, 16, 24), (0, 0, 0))
def visible(b): return [i for i, q in enumerate(p15.F) if q[3][0] <= b < q[3][2]]
def town_objs(uvs=None):
    obs = [(build(f"town{i}", town.F[a:b], uvs[a:b] if uvs else None), lights(f"tl{i}", town.glass[c:d], [])) for i, (a, b, c, d) in enumerate(TOWN)]; used = set()
    for i, x, z, a in SPOT:
        for o in obs[i]:
            q = o if i not in used else bpy.data.objects.new("town", o.data)
            if q is not o: sc.collection.objects.link(q)
            q.location = (x, -z, 0); q.rotation_euler = (0, 0, a)
        used.add(i)
    return obs

ATL = dict(homes=4096, town=1024, p15=2048)
def scene(b, near_uv=None, p15uv=None, gmap="near", with_town=True):
    """Everything as it stands when plot 15 is built as far as b."""
    daylight(); H = build("homes", near.F, near_uv); lights("hl", near.glass, near.glow) if A_.light == "lamp" or J == "look" else lights("hl", [(*g[:4], 0, g[5]) for g in near.glass], []); idx = visible(b); LAMPED = A_.light == "lamp"; P = build("p15", [p15.F[i] for i in idx], [p15uv[i] for i in idx] if p15uv else None); lights("pl", [g if LAMPED else (*g[:4], 0, g[5]) for g in p15.glass if g[5][0] <= b], [g for g in p15.glow if g[2][0] <= b and LAMPED]); plants(b > 3.5)
    t = town_objs() if with_town else None; st = 0 if b < .1 else 1 if b < .7 else 2 if b < 3 else 3; G = ground15(1.0 if st == 1 else 0, st); E, *_ = ground(NEAR if gmap == "near" else FAR, 4096 if gmap == "near" else 1024, gmap == "near"); return H, P, G, E, t

def export():
    """Geometry for the page, without light. Attributes stay between 0 and 1 so they pack small."""
    nuv, _ = pack(near.F, ATL["homes"]); puv, rects = pack(p15.F, ATL["p15"]); tuv, _ = pack(town.F, ATL["town"]); obs = []
    def out(name, F, uvs, anim=False, skip=lambda q: False):
        v, f_, u, ly, an_ = [], [], [], [], []
        for q, uv in zip(F, uvs):
            if skip(q): continue
            j = len(v); v += [B(p) for p in q[0]]; f_.append(tuple(range(j, j + len(q[0])))); u += uv; ly += [q[1] / 16] * len(q[0]); a = q[3]; an_ += [(max(0, a[0] + 1) / 8, a[1], min(1, (a[2] + 1) / 8) if a[2] < 8 else 1, .5 + a[3] / 20)] * len(q[0])
        me = bpy.data.meshes.new(name); me.from_pydata(v, [], f_); a = me.uv_layers.new(name="UVMap"); a.data.foreach_set("uv", np.asarray(u, "f").ravel()); b = me.attributes.new("_LAYER", "FLOAT", "POINT"); b.data.foreach_set("value", np.asarray(ly, "f"))
        if anim: c = me.color_attributes.new("_ANIM", "FLOAT_COLOR", "POINT"); c.data.foreach_set("color", np.asarray(an_, "f").ravel())
        o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); obs.append(o)
    def panes(name, G):
        v, f_, u, rm, an_ = [], [], [], [], []
        for w, wd, ht, room, on, a in G: j = len(v); v += [B(p) for p in w]; f_.append((j, j + 1, j + 2, j + 3)); u += [(0, 0), (1, 0), (1, 1), (0, 1)]; rm += [(wd / 8, ht / 8, (room + .5) / 4, on)] * 4; an_ += [(max(0, a[0] + 1) / 8, a[1], 1, .5 + a[3] / 20)] * 4
        me = bpy.data.meshes.new(name); me.from_pydata(v, [], f_); a = me.uv_layers.new(name="UVMap"); a.data.foreach_set("uv", np.asarray(u, "f").ravel()); b = me.color_attributes.new("_ROOM", "FLOAT_COLOR", "POINT"); b.data.foreach_set("color", np.asarray(rm, "f").ravel()); c = me.color_attributes.new("_ANIM", "FLOAT_COLOR", "POINT"); c.data.foreach_set("color", np.asarray(an_, "f").ravel()); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); obs.append(o)
    def bulbs(name, G):
        v, f_ = [], []
        for w, _, _ in G: j = len(v); v += [B(p) for p in w]; f_.append((j, j + 1, j + 2, j + 3))
        me = bpy.data.meshes.new(name); me.from_pydata(v, [], f_); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); obs.append(o)
    out("homes", near.F, nuv); out("p15", p15.F, puv, True, lambda q: isinstance(q[5], tuple)); panes("glass", near.glass); panes("glass15", p15.glass); bulbs("bulbs", near.glow); bulbs("bulbs15", p15.glow)
    for i, (a, b, c, d) in enumerate(TOWN): out(f"town{i}", town.F[a:b], tuv[a:b]); panes(f"townglass{i}", town.glass[c:d])
    W3, F, uv, dig = g15(0); me = bpy.data.meshes.new("ground15"); me.from_pydata([B(p) for p in W3], [], F); a = me.uv_layers.new(name="UVMap"); a.data.foreach_set("uv", np.asarray([(uv[l.vertex_index][0], 1 - uv[l.vertex_index][1]) for l in me.loops], "f").ravel()); b = me.attributes.new("_DIG", "FLOAT", "POINT"); b.data.foreach_set("value", np.asarray(dig, "f")); o = bpy.data.objects.new("ground15", me); sc.collection.objects.link(o); obs.append(o)
    o, *_ = ground(NEAR, 64, False); o.name = "ground"; [o.data.uv_layers.remove(u) for u in list(o.data.uv_layers)]; o.data.color_attributes.remove(o.data.color_attributes[0]); o.data.materials.clear(); obs.append(o)
    for o in obs: o.data.materials.clear()
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in obs]
    bpy.ops.export_scene.gltf(filepath=str(OUT / "estate_raw.glb"), use_selection=True, export_attributes=True, export_normals=False, export_materials="NONE", export_vertex_color="NONE")
    for w in WALLSET: w["r"] = [rects[c] for c in w["c"]]; del w["c"]
    json.dump(dict(range=RANGE, near=along(NEAR), far=FAR, metres=METRES, rough=ROUGH, walls=WALLSET, trees=TREES, cars=CARS, car15=CAR15, lamps=LAMPS, town=[[i, round(x, 2), round(z, 2), round(a, 3)] for i, x, z, a in SPOT], pools=[[round(p.x, 2), round(p.y, 2), round(p.z, 2), w, d] for p, w, d in PONDS], plot15=dict(m=[round(v, 5) for c in m15.transposed() for v in c], w=round(pw, 3), d=round(pd, 3))), open(OUT / "estate.json", "w"), separators=(",", ":"))
    # Relief for the page: each surface with its slow changes of tone taken out, stacked in one picture.
    N_ = 512; st = []
    for a in DET: g = Image.fromarray(np.clip(a.mean(-1) * 100, 0, 255).astype("u1")).resize((N_, N_), 1); x = np.asarray(g).astype("f"); w = np.asarray(Image.fromarray(np.tile(x, (3, 3)).astype("u1")).filter(ImageFilter.GaussianBlur(26))).astype("f")[N_:2 * N_, N_:2 * N_]; st.append(np.clip(x / np.maximum(w, 1) * 128, 0, 255))
    Image.fromarray(np.concatenate(st).astype("u1")).save(OUT / "detail.png")
    for o in obs: print(o.name, len(o.data.vertices), "verts", sum(len(p.vertices) - 2 for p in o.data.polygons), "tris")

SHOTS = [((38, 10, 17), (8, 3.5, 2), 0), ((-15, 42, 46), (6, 0, 1), 0), ((-22, 32, 36), (6, 0, 1), 0), ((-27, 27, 29), (6, 0, 1), 0), ((-30, 25, 21), (6, .5, 1), 0), ((-32, 23, 3), (6, 1, 0), 1), ((-27, 16.5, -17), (6, 2, 0), 2.45), ((-13, 8.5, -26), (6, 2.7, 0), 4), ((-31, 24, 12), (6, .7, .5), .55), ((-30, 20, -7), (6, 1.5, 0), 1.45)]
J, S, PX = A_.job, A_.spp, A_.px; TAG = "-l" if A_.light == "lamp" else ""
if J == "geo": export()
elif J in ("ground", "far"):
    r_ = NEAR if J == "ground" else FAR; *_, E, _t = scene(0, gmap="near" if J == "ground" else "far"); save(arr(bake(E, "along" if J == "ground" else "plan", PX, int(PX * r_[3] / r_[2]), S, J)), J + TAG)
elif J == "homes": uv, _ = pack(near.F, ATL["homes"]); H, *_ = scene(0, uv); save(arr(bake(H, "macro", PX, PX, S, J)), J + TAG)
elif J == "town":
    uv, _ = pack(town.F, ATL["town"]); daylight(); plants(); ground(FAR, 1024, False); im = 0
    for o, _l in town_objs(uv): im = np.maximum(im, arr(bake(o, "macro", PX, PX, S, J)))
    save(im, J)
elif J == "p15":  # --part 1 = as built at footings, 2 = walls up, 4 = finished. Each fills its own patches; the packer joins them.
    uv, _ = pack(p15.F, ATL["p15"]); b = dict(a=.6, b=1.0, f=1.68, c=2.45, d=2.8, e=4.0)[A_.part]; _, P, *_ = scene(b, None, uv); save(arr(bake(P, "macro", PX, PX, S, J)), f"p15{A_.part}{TAG}")
elif J == "g15": b = [0, .6, 2.45, 4][int(A_.part)]; _, _, G, *_ = scene(b); save(arr(bake(G, "plan", PX, PX, S, J)), f"g15{A_.part}{TAG}")
elif J == "env":
    daylight(); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith("lamp")]; plane(900, mat("g", (.09, .055, .035), .9)); c = camera(35, 8); c.data.type = "PANO"; c.data.panorama_type = "EQUIRECTANGULAR"; c.data.dof.use_dof = False; c.location = (0, 0, 6); c.rotation_euler = (R(90), 0, 0)
    sc.render.resolution_x, sc.render.resolution_y = 2048, 1024; sc.cycles.samples = S; sc.view_settings.view_transform = "Raw"; sc.render.image_settings.file_format = "OPEN_EXR"; sc.render.filepath = str(OUT / "env.exr"); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(str(OUT / "env.exr")); im.colorspace_settings.name = "Non-Color"; save(arr(im), "env"); (OUT / "env.exr").unlink()
elif J == "look":
    for i in map(int, A_.shot.split(",")):
        [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; PLANTS.clear(); e, a, b = SHOTS[i]; scene(b); c = camera(35, 8); c.data.dof.use_dof = False; look(c, (e[0], -e[2], e[1]), (a[0], -a[2], a[1])); c.data.sensor_fit = "VERTICAL"; c.data.angle = R(30); c.data.shift_x = -.19 * 1.0; w, h = PX, int(PX * .5625); sc.render.resolution_x, sc.render.resolution_y = w, h; sc.cycles.samples = S; sc.cycles.transparent_max_bounces = 24; sc.view_settings.exposure = .55; sc.render.image_settings.file_format = "PNG"; sc.render.filepath = str(OUT / f"look{i}.png"); bpy.ops.render.render(write_still=True); print("LOOK", i, flush=True)
sys.stdout.flush(); os._exit(0)

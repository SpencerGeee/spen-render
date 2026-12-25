"""The round city: a district on a 24-hour dial. Pure shapes, so it runs anywhere. guard_bake.py lights it."""
import math
import numpy as np
from guard_kit import *
SAND, CREAM, WHITE, OCHRE, CLAY, SKY, SAGE, GREY, DARK, COCOA = 0xcdb592, 0xe0d6c2, 0xe6e4de, 0xc99a56, 0xb4694a, 0x9fb9c6, 0xa9b39a, 0x9b9a96, 0x3a3b3d, 0x3c2a22
ALU, STEEL, BLACK, EMBER, WARM, COOL = 0x9a9c9e, 0x6d7074, 0x17181a, 0xc9481c, 0xffb868, 0xdfeaff
def dial(h, r): a = h / 24 * TAU; return math.sin(a) * r, -math.cos(a) * r

def ac(k, x, y, z):
    with k.at(x, y, z): k.box(PLA, 0xd9d8d2, .82, .56, .3, 0, 0, .22, b=.02); k.quad((-.3, .06, .375), (.18, .06, .375), (.18, .5, .375), (-.3, .5, .375), FAN, 0xb8b8b4); k.box(MET, STEEL, .04, .04, .36, -.3, -.04, .18, b=0).box(MET, STEEL, .04, .04, .36, .3, -.04, .18, b=0)
def rail(k, x0, x1, y, z, h=1., mat=MET, col=DARK, step=.16, side=0):
    k.box(mat, col, x1 - x0, .05, .06, (x0 + x1) / 2, y + h - .05, z, b=.01); k.box(mat, col, x1 - x0, .03, .03, (x0 + x1) / 2, y + .1, z, b=0); n = max(2, round((x1 - x0) / step))
    for i in range(n + 1): x = x0 + (x1 - x0) * i / n; w = .012 if i % 7 else .03; k.quad((x - w, y, z + .01), (x + w, y, z + .01), (x + w, y + h - .04, z + .01), (x - w, y + h - .04, z + .01), mat, col); 
def side_rail(k, x, y, z0, z1, h=1., col=DARK):
    with k.at(x, 0, (z0 + z1) / 2, math.pi / 2): rail(k, -(z1 - z0) / 2, (z1 - z0) / 2, y, 0, h, col=col)
def tank(k, x, y, z, r=.62, col=BLACK, stand=.5):
    if stand:
        for i in (-1, 1): k.box(CON, GREY, .16, stand, r * 1.9, x + i * r * .6, y, z)
    y += stand
    for i in range(4): k.tube(PLA, col, r * (1 if i else .97), r, .2, x, y + i * .3, z, 18, cap=False); k.tube(PLA, col, r * .955, r * .955, .1, x, y + .2 + i * .3, z, 18, cap=False)
    k.tube(PLA, col, r, r * .55, .22, x, y + 1.2, z, 18).tube(PLA, col, r * .3, r * .3, .09, x, y + 1.42, z, 12)
def dish(k, x, y, z, ry):
    with k.at(x, y, z, ry): k.tube(MET, ALU, .03, .03, .9, 0, 0, 0, 6); k.tube(PLA, 0xc9c7c0, .1, .48, .16, 0, .85, .1, 16, cap=False, lie="z")
def cell(k, x0, x1, y0, y1, a, b, c, d, dep, mat, col, tr=None):
    """Wall panel with a hole a..b, c..d and its deep sides."""
    o = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; i = [(a, c), (b, c), (b, d), (a, d)]; P = np.array([(*p, 0) for p in o] + [(*p, 0) for p in i], float); m = P.mean(0); S = P.copy(); S[:4, :2] += (m[:2] - S[:4, :2]) * .06; S[4:, :2] += np.sign(S[4:, :2] - m[:2]) * .05
    k.mesh(P, np.tile([0, 0, 1.], (8, 1)), [0, 1, 5, 0, 5, 4, 1, 2, 6, 1, 6, 5, 2, 3, 7, 2, 7, 6, 3, 0, 4, 3, 4, 7], mat, col, S)
    t = tr or col; k.quad((a, c, -dep), (a, c, 0), (a, d, 0), (a, d, -dep), mat, t, (1, 0, 0)).quad((b, c, 0), (b, c, -dep), (b, d, -dep), (b, d, 0), mat, t, (-1, 0, 0)).quad((a, d, 0), (b, d, 0), (b, d, -dep), (a, d, -dep), mat, t, (0, -1, 0)).quad((a, c, -dep), (b, c, -dep), (b, c, 0), (a, c, 0), mat, t, (0, 1, 0))
SHOP = [0xb8442a, 0x2c5f8a, 0xd29a2e, 0x3d6b4b, 0x7a3550]
def side(k, L, floors, fh, y0, o, face):
    gap = o.get("gap", 2.6); n = max(1, round(L / gap)); bw = L / n; mat, col, tr = o.get("mat", PLA), o["wall"], o["trim"]; ww = min(bw - .7, o.get("ww", 1.45)); shop = o.get("shop") and face == 0
    for f in range(floors):
        y = y0 + f * fh; bal = o.get("bal") and f and face in (0, 2)
        for i in range(n):
            x = -L / 2 + (i + .5) * bw; x0, x1 = x - bw / 2, x + bw / 2; b = bal and (i % 2 == 0 or o["bal"] == "all")
            if f == 0 and shop:
                w = bw * .43; cell(k, x0, x1, y, y + fh, x - w, x + w, y + .12, y + 2.5, .25, mat, col, tr); shut = k.rnd() < .3
                if shut: k.grid((x - w, y + .12, -.24), (x + w, y + .12, -.24), (x - w, y + 2.5, -.24), COR, SHOP[int(k.rnd(0, 5))] if k.rnd() < .4 else ALU)
                else: k.win(x - w, x + w, y + .12, y + 2.5, -.2, 1, 3, .05, 1)
                c = SHOP[int(k.rnd(0, 5))]; k.box(GLOSS, c, bw - .25, .62, .1, x, y + 2.62, .1, b=.015); k.light(x, y + 2.55, .7, 26, 0xffe0b0, .5)
                if k.rnd() < .7: k.box(COR, c, bw - .3, .05, 1.3, x, y + 2.42, .68, rx=.22, b=0, floor=True)
                continue
            h0, h1 = (y + .08, y + 2.25) if b else (y + (fh - 1.45) / 2 + .15, y + (fh - 1.45) / 2 + 1.6); w = ww / 2; door = f == 0 and face == 0 and i == n // 2
            if door: h0, h1 = y + .1, y + 2.4
            cell(k, x0, x1, y, y + fh, x - w, x + w, h0, h1, .2, mat, col, tr); k.win(x - w, x + w, h0, h1, -.16, o.get("frame", 0), None, None, 2 if door else 0)
            if not b and not door: k.box(CON, tr, ww + .22, .08, .2, x, h0 - .08, .08, b=.012)
            if o.get("hood") and not b: k.box(CON, tr, ww + .5, .07, .55, x, h1 + .12, .26, b=.012, floor=True)
            if b:
                k.box(CON, tr, bw - .24, .14, 1.25, x, y - .1, .6, floor=True)
                if o.get("solid"): k.box(PLA, col, bw - .24, .85, .1, x, y + .04, 1.17); k.box(CON, tr, bw - .2, .07, .18, x, y + .89, 1.17)
                else: rail(k, x - bw / 2 + .15, x + bw / 2 - .15, y + .04, 1.18, .95)
                for q in (-1, 1): side_rail(k, x + q * (bw / 2 - .15), y + .04, .06, 1.16, .95) if not o.get("solid") else k.box(PLA, col, .1, .85, 1.1, x + q * (bw / 2 - .17), y + .04, .6)
                if k.rnd() < .45:  # washing on the line
                    for j in range(int(k.rnd(2, 5))): a = x - bw * .32 + j * .42; c = [0xc8d4dd, 0xb5533c, 0x365a7c, 0xdcc07a, 0xe6e2da][int(k.rnd(0, 5))]; k.quad((a, y + .95, 1.05), (a + .36, y + .95, 1.05), (a + .35, y + 1.6, 1.0), (a + .01, y + 1.6, 1.0), PLA, c)
            elif k.rnd() < o.get("ac", .28): ac(k, x + ww / 2 + .02 if bw - ww > 1.1 else x, h0 - .74, 0)
        if o.get("band") and f: k.box(CON, tr, L + .1, .16, .12, 0, y - .06, .03, b=.02)
    if o.get("fins"):
        for i in range(n + 1): k.box(CON, tr, .2, floors * fh, .42, -L / 2 + i * bw, y0, .2, b=.03)
    for x in (-L / 2 + .16, L / 2 - .16): k.box(PLA, 0xb9b6ac, .09, floors * fh, .09, x, y0, .07, b=.02)
    if face == 0 or o.get("wide"):
        for c in range(0, n, 3): k.box(PLA, 0xb9b6ac, .07, floors * fh * .97, .07, -L / 2 + c * bw + .04, y0, .06, b=.015)
def roof(k, w, d, h, o):
    k.grid((-w / 2, h, d / 2), (w / 2, h, d / 2), (-w / 2, h, -d / 2), BIT, o.get("top", 0x8d8983)); col, tr = o["wall"], o["trim"]
    for x, z, a, b in ((0, d / 2 - .08, w, .16), (0, -d / 2 + .08, w, .16), (-w / 2 + .08, 0, .16, d), (w / 2 - .08, 0, .16, d)): k.box(o.get("mat", PLA), col, a, .75, b, x, h, z, b=.02).box(CON, tr, a + .1, .08, b + .12, x, h + .75, z, b=.02)
    if o.get("bare"): return
    s = 1 if k.rnd() < .5 else -1; k.slab(PLA, col, 2.1, 2.3, 2.4, s * (w / 2 - 1.6), h, -d / 2 + 1.8, top=(BIT, 0x8d8983)); k.box(CON, tr, 2.4, .12, 2.7, s * (w / 2 - 1.6), h + 2.3, -d / 2 + 1.8, floor=True); k.box(MET, 0x5b4a3c, .8, 1.95, .06, s * (w / 2 - 1.6), h + .05, -d / 2 + 3.02)
    n = 2 if w * d > 34 else 1
    for i in range(n): tank(k, -s * (w / 2 - 1.1 - i * 1.5), h, -d / 2 + 1.2, .62 if i % 2 else .7, BLACK if k.rnd() < .75 else 0x3f6f97)
    dish(k, -s * (w / 2 - .7), h, d / 2 - .8, k.rnd(-.8, .8))
    if w * d > 30:
        for i in range(int(k.rnd(2, 5))): x, z = k.rnd(-w / 2 + 1.2, w / 2 - 3.4) * -s, k.rnd(-.3, d / 2 - 1); k.box(PLA, 0xc9c8c2, .95, .8, .75, x, h + .12, z, ry=0, b=.02); k.tube(FAN, 0xa9a9a6, .3, .3, .05, x, h + .92, z, 14)
        k.box(MET, STEEL, w * .5, .1, .14, 0, h + .1, .2, b=.02); k.tube(MET, ALU, .025, .015, 3.4, s * (w / 2 - .5), h, d / 2 - .5, 5)
        for j in range(4): k.box(MET, ALU, 1. - j * .16, .02, .02, s * (w / 2 - .5), h + 2.2 + j * .3, d / 2 - .5, b=0)
def block(k, w, d, floors, **o):
    o = dict(wall=CREAM, trim=GREY, fh=3.0) | o; fh = o["fh"]; k.box(CON, 0x8b8883, w + .5, .14, d + .5, 0, -.04, 0, b=.03)
    for i, (L, off) in enumerate(((w, d / 2), (d, w / 2), (w, d / 2), (d, w / 2))):
        a = i * math.pi / 2
        with k.at(math.sin(a) * off, 0, math.cos(a) * off, a): side(k, L, floors, fh, .1, o, i)
    roof(k, w, d, floors * fh + .1, o); return floors * fh + .1
def tower(k, w, d, floors, frame, glass=0):
    st = 3.; h = floors * st
    for i, (L, off) in enumerate(((w, d / 2), (d, w / 2), (w, d / 2), (d, w / 2))):
        a = i * math.pi / 2; n = round(L / 1.45); q = L / n
        with k.at(math.sin(a) * off, 0, math.cos(a) * off, a):
            for f in range(floors):
                y = f * st; k.box(MET, frame, L, .62, .1, 0, y, .02, b=.02); whole = k.rnd() < .25
                for j in range(n): x = -L / 2 + (j + .5) * q; k.win(x - q / 2 + .04, x + q / 2 - .04, y + .62, y + st, -.04, 2, None if f else 3, .1 + k.rnd() * .2 if whole else None, 3)
                if f and f % 4 == 0: k.box(CON, 0x77736d, L + .5, .22, .5, 0, y - .06, .1, b=.03, floor=True)
            for j in range(n + 1): k.box(MET, frame if j % 2 else 0x55585c, .07, h, .3 if j % 2 else .16, -L / 2 + j * q, 0, .1, b=.012)
            k.box(MET, frame, L + .3, .95, .22, 0, h - .1, .08, b=.03)
    k.grid((-w / 2, h, d / 2), (w / 2, h, d / 2), (-w / 2, h, -d / 2), BIT, 0x77746f); k.slab(MET, 0x7d8083, w * .55, 2.1, d * .5, 0, h, 0, top=(BIT, 0x8a8782))
    for i in (-1, 1): k.box(PLA, 0xbfbfba, 1.5, 1.2, 1.5, i * w * .37, h, -d * .33, b=.03); k.tube(FAN, 0x9b9b98, .55, .55, .1, i * w * .37, h + 1.2, -d * .33, 18)
    k.tube(MET, 0xc9c9c6, .07, .03, 5, w * .2, h + 2.1, 0, 6); k.tube(LAMP, 0xff3a1c, .09, .09, .16, w * .2, h + 7.1, 0, 6); return h
def tiled(k, w, d, floors, **o):
    """House with a pitched roof."""
    o = dict(wall=CREAM, trim=0x8d8a85, fh=2.9) | o; fh = o["fh"]; k.box(CON, 0x8b8883, w + .5, .14, d + .5, 0, -.04, 0, b=.03)
    for i, (L, off) in enumerate(((w, d / 2), (d, w / 2), (w, d / 2), (d, w / 2))):
        a = i * math.pi / 2
        with k.at(math.sin(a) * off, 0, math.cos(a) * off, a): side(k, L, floors, fh, .1, o, i)
    h = floors * fh + .1; X, Z, r = w / 2 + .55, d / 2 + .55, max(.3, (w - d) / 2); t = h + d * .3; m, c = (TIL, o.get("roof", 0xa65a3c)) if not o.get("iron") else (COR, o.get("roof", 0x8f4a35)); k.box(CON, 0xb8b3a8, w + 1.1, .12, d + 1.1, 0, h - .06, 0, b=.02, floor=True); A, B = (-r, t, 0), (r, t, 0)
    k.grid((-X, h + .06, Z), (X, h + .06, Z), A, m, c, n=None) if False else None
    def pane(a, b, c1, d1): k.quad(a, b, c1, d1, m, c)
    y = h + .06; pane((-X, y, Z), (X, y, Z), B, A); pane((X, y, -Z), (-X, y, -Z), A, B); k.mesh([(X, y, Z), (X, y, -Z), B], np.tile(np.cross((0, 0, -2 * Z), (r - X, t - y, -Z)) / np.linalg.norm(np.cross((0, 0, -2 * Z), (r - X, t - y, -Z))), (3, 1)), [0, 1, 2], m, c); k.mesh([(-X, y, -Z), (-X, y, Z), A], np.tile(np.cross((0, 0, 2 * Z), (X - r, t - y, Z)) / np.linalg.norm(np.cross((0, 0, 2 * Z), (X - r, t - y, Z))), (3, 1)), [0, 1, 2], m, c); k.box(m, c, 2 * r + .2, .14, .26, 0, t - .06, 0); return t
def container(k, col, x, y, z, ry=0.):
    with k.at(x, y, z, ry):
        L, H, D = 6.06, 2.55, 2.4
        k.grid((-L / 2 + .1, .15, D / 2 - .04), (L / 2 - .1, .15, D / 2 - .04), (-L / 2 + .1, H - .12, D / 2 - .04), COR, col); k.grid((L / 2 - .1, .15, -D / 2 + .04), (-L / 2 + .1, .15, -D / 2 + .04), (L / 2 - .1, H - .12, -D / 2 + .04), COR, col); k.grid((-L / 2, H - .04, D / 2), (L / 2, H - .04, D / 2), (-L / 2, H - .04, -D / 2), COR, col)
        k.grid((-L / 2 + .05, .15, -D / 2), (-L / 2 + .05, .15, D / 2), (-L / 2 + .05, H, -D / 2), COR, col)
        with k.at(L / 2 - .05, 0, 0, math.pi / 2):
            k.grid((-D / 2, .15, 0), (D / 2, .15, 0), (-D / 2, H, 0), GLOSS, col)
            for q in (-.85, -.35, .35, .85): k.box(MET, ALU, .04, H - .3, .05, q, .15, .04, b=.01); k.box(MET, STEEL, .16, .06, .08, q, 1.05, .06, b=.01)
        for sx in (-1, 1):
            for sz in (-1, 1): k.box(GLOSS, col, .15, H, .15, sx * (L / 2 - .07), 0, sz * (D / 2 - .07), b=.015)
        for sz in (-1, 1): k.box(GLOSS, col, L, .13, .1, 0, H - .12, sz * (D / 2 - .05), b=.015).box(GLOSS, col, L, .16, .1, 0, 0, sz * (D / 2 - .05), b=.015)
def lamp(k, x, z, ry, h=6., y=.2):
    with k.at(x, y, z, ry):
        k.tube(CON, 0x8d8a85, .2, .18, .25, 0, 0, 0, 10).tube(MET, 0x4a4d50, .1, .055, h, 0, .2, 0, 10); k.box(MET, 0x4a4d50, .07, .07, 2.3, 0, h + .05, 1.05, rx=-.08, b=.02).box(MET, 0x5a5d60, .3, .1, .82, 0, h + .12, 2.2, b=.03, floor=True); k.quad((-.11, h + .11, 1.86), (.11, h + .11, 1.86), (.11, h + .11, 2.54), (-.11, h + .11, 2.54), LAMP, WARM, (0, -1, 0)); k.light(0, h + .02, 2.2, 260, 0xffa858, .3); k.pin("glow", 0, h + .08, 2.2)
def kiosk(k, col):
    k.slab(COR, col, 2.5, 2.3, 1.9, 0, .1, 0, top=(COR, col)); k.box(CON, GREY, 2.8, .1, 2.2, 0, 0, 0); k.box(COR, col, 2.7, .05, 1.0, 0, 2.05, 1.35, rx=.2, b=0, floor=True); k.box(BIT, 0x2a2420, 1.7, 1.0, .06, -.1, 1., .94); k.box(WOOD, 0x7a5a40, 1.9, .06, .4, -.1, .94, 1.1); k.light(0, 1.95, 1.3, 9, 0xffd9a0, .2)
    for i in range(7): k.box(GLOSS, SHOP[i % 5], .16, .22, .14, -.8 + i * .24, 1.02, 1.04, b=.01)
def chair(k, x, z, ry, col=0xd8dadb):
    with k.at(x, 0, z, ry):
        k.box(GLOSS, col, .46, .04, .44, 0, .42, 0, b=.012, floor=True); k.box(GLOSS, col, .44, .46, .035, 0, .45, -.22, rx=-.16, b=.012)
        for a in (-1, 1):
            for b in (-1, 1): k.box(GLOSS, col, .045, .43, .045, a * .2, 0, b * .19, rx=b * .08, b=.008)
            k.box(GLOSS, col, .05, .035, .42, a * .235, .64, 0, b=.01); k.box(GLOSS, col, .04, .22, .04, a * .235, .43, .17, b=.008)

def ground(g):
    """Everything seen from straight above. Lit with one picture of the whole dial."""
    def sheet(r0, r1, a0, a1, y, mat, col, nr, na):
        P = [(math.sin(a) * r, y, math.cos(a) * r) for r in np.linspace(r0, r1, nr + 1) for a in np.linspace(a0(r), a1(r), na + 1)]; w = na + 1; T = [q for j in range(nr) for i in range(na) for q in (j * w + i, (j + 1) * w + i, (j + 1) * w + i + 1, j * w + i, (j + 1) * w + i + 1, j * w + i + 1)]; g.mesh(P, np.tile([0, 1., 0], (len(P), 1)), T, mat, col)
    full = (lambda r: 0., lambda r: TAU); sheet(.01, 38, *full, 0, ASP, 0x55534f, 12, 128)
    tops = [(SLA, 0xa19b92), (PAV, 0xa59a8d), (SLA, 0xaaa59c), (PAV, 0xb09a86)]
    for q in range(4):
        half = lambda r, s=0: math.pi / 4 - math.asin((2.7 + s) / r); c = q * math.pi / 2
        for r0, r1, s, m in ((11.6, 29.1, 0, (PAV, 0xa1978a)), (13., 27.6, 1.5, tops[q])): sheet(r0, r1, lambda r, s=s: c - half(r, s), lambda r, s=s: c + half(r, s), .18 if s == 0 else .185, *m, 12, 26)
    sheet(.01, 8.3, *full, .18, PAV, 0xb3a696, 5, 64); sheet(37.4, 45.7, *full, .18, GRS, 0x66733f, 5, 160); sheet(37.4, 39.4, *full, .2, SLA, 0xa49d93, 1, 160)
    # Paint on the road.
    def stripe(w, d, x, z, ry, y=.012, col=0xd8d4c8):
        with g.at(x, 0, z, ry): g.quad((-w / 2, y, d / 2), (w / 2, y, d / 2), (w / 2, y, -d / 2), (-w / 2, y, -d / 2), PAINT, col)
    for i in range(72): a = i / 72 * TAU; stripe(.13, 1.5, math.sin(a) * 33.7, math.cos(a) * 33.7, a + math.pi / 2)
    for r in (29.75, 36.85): sheet(r - .055, r + .055, *full, .01, PAINT, 0xcfcabd, 1, 160)
    for q in range(4):
        with g.at(ry=math.pi / 4 + q * math.pi / 2):
            for z in np.arange(12.4, 26.5, 2.6): stripe(.12, 1.2, 0, z, 0)
            for i in range(-4, 5): stripe(.34, 2., i * .58, 28.4, 0)
    for i in range(-5, 6): stripe(2.6, .42, -8.3 + i * .0, 33.4 + i * .66, 0)  # crossing near the gate
    with g.at(y=.18):
        for x in (-1.9, 1.9): stripe(.1, 9, x, 23, 0, .02)
        for i in range(5): stripe(.1, 4.6, 5.4 + i * 2.6, 13.6 if False else 17.2, 0, .02)
def city():
    g = Kit(5); ground(g); k = Kit(11)
    # Edges of every raised piece, painted black and white where cars pass.
    k.ring(CON, 0xb3aea5, 8.2, 8.5, 0, .2, 96); k.ring(CON, 0xb3aea5, 37.2, 37.45, 0, .22, 180)
    for q in range(4):
        c = q * math.pi / 2; half = lambda r: math.pi / 4 - math.asin(2.7 / r)
        def edge(pts):
            for (x0, z0), (x1, z1), i in zip(pts, pts[1:], range(999)):
                L = math.hypot(x1 - x0, z1 - z0); k.box(CON, 0xc9c5ba if i % 2 else 0x3b3a38, L - .01, .2, .24, (x0 + x1) / 2, .0, (z0 + z1) / 2, ry=-math.atan2(z1 - z0, x1 - x0), b=.03)
        arc = lambda r, n: [(math.sin(a) * r, math.cos(a) * r) for a in np.linspace(c - half(r), c + half(r), n + 1)]; edge(arc(29.05, 44)); edge(arc(11.65, 10))
        for s in (-1, 1): p, q1 = [(math.sin(c + s * half(r)) * r, math.cos(c + s * half(r)) * r) for r in (11.65, 29.05)]; edge([(p[0] + (q1[0] - p[0]) * t, p[1] + (q1[1] - p[1]) * t) for t in np.linspace(0, 1, 19)])
    for h in range(24): x, z = dial(h, 38.2); lamp(k, x, z, -h / 24 * TAU)
    r = np.random.default_rng(77)
    for i in range(62):
        a = (i / 62) * TAU + r.uniform(-.03, .03); rad = 41.2 + r.uniform(0, 3.3)
        if abs(math.atan2(math.sin(a - .06), math.cos(a - .06))) < .24: continue
        kind = "palm" if r.uniform() < .3 else "tree"; k.pin(kind, math.sin(a) * rad, .18, math.cos(a) * rad, r.uniform(0, 6), (.8 if math.cos(a) > .35 else 1.) * r.uniform(.8, 1.15))
    for i in range(120): a, rad = r.uniform(0, TAU), 40 + r.uniform(0, 5.2); k.pin("bush", math.sin(a) * rad, .18, math.cos(a) * rad, r.uniform(0, 6), r.uniform(.6, 1.3))
    for i, h in enumerate((3.4, 4.6, 20, 21.2, 22.6, 1.2)):
        x, z = dial(h, 42.5)
        with k.at(x, .18, z, -h / 24 * TAU): tiled(k, 6.2, 4.3, 2 if i % 3 else 1, wall=[CREAM, OCHRE, SKY, WHITE, SAGE, CLAY][i], iron=i % 2, hood=True, ac=.15)
    for h in (8.2, 15.6, 9.6, 14.3):
        x, z = dial(h, 39.9)
        with k.at(x, .2, z, -h / 24 * TAU + math.pi):
            for j in range(3): k.box(WOOD, 0x8a6a4c, 1.8, .05, .13, 0, .44, -.16 + j * .16, b=.01)
            for j in range(2): k.box(WOOD, 0x8a6a4c, 1.8, .13, .04, 0, .62 + j * .18, -.26, rx=-.15, b=.01)
            for s in (-.75, .75): k.box(CON, GREY, .1, .44, .5, s, 0, 0)
    # Middle: the control room that watches every post.
    k.tube(CON, 0xb9b3a8, 4.5, 4.35, .5, 0, .18, 0, 40).tube(GLOSS, 0x33363a, 3.9, 3.9, 3., 0, .68, 0, 32).tube(CON, 0xc4beb2, 4.6, 4.6, .3, 0, 3.6, 0, 40)
    for i in range(20):
        with k.at(ry=i / 20 * TAU): k.win(-.56, .56, .75, 3.55, 3.93, 2, 3, .1, 3); k.box(CON, 0xc4beb2, .14, 2.9, .3, .62, .7, 3.95)
    k.tube(CON, 0xc9c3b7, 2.45, 1.85, 17, 0, 3.9, 0, 32, rings=7)
    for i in range(12):
        with k.at(ry=i / 12 * TAU):
            k.box(CON, 0xb5afa3, .22, 16.9, .36, 0, 3.9, 2.2, rx=-.035, b=.03)
            for f in range(5): y = 5. + f * 3.; rr = 2.45 - .6 * (y - 3.9) / 17; k.win(.26, .74, y, y + 1.5, rr * .985 + .03, 0, None, None, 0)
    k.tube(CON, 0xc9c3b7, 2., 5., 1.9, 0, 20.7, 0, 48).tube(MET, 0x4b4f53, 5.25, 5.25, .3, 0, 22.6, 0, 48).tube(MET, 0x4b4f53, 5.6, 5.6, .32, 0, 25.3, 0, 48).tube(CON, 0xb9b3a8, 5.2, 4.1, .8, 0, 25.6, 0, 48).tube(MET, 0xa9abad, 1.2, .9, 1.1, 0, 26.4, 0, 24).tube(MET, 0xc4c4c0, .09, .03, 6.2, 0, 27.5, 0, 8).tube(LAMP, 0xff3a1c, .1, .1, .18, 0, 33.7, 0, 8).tube(PLA, 0x6b5c4a, 1.5, 1.5, 2.6, 0, 22.8, 0, 20)
    for i in range(28):
        with k.at(ry=i / 28 * TAU): k.win(-.57, .57, 22.9, 25.3, 5.02, 2, 5, .05, 3); k.box(MET, 0x4b4f53, .07, 2.5, .12, .59, 22.8, 5.05, b=.01)
    for i in range(20):
        with k.at(ry=i / 20 * TAU): rail(k, -.78, .78, 25.6, 5.05, .9, step=.3)
    for a, h, rr in ((.3, 1.6, .5), (2.2, 1.2, .35), (4.4, 1.9, .42)): x, z = math.sin(a) * 2.9, math.cos(a) * 2.9; k.tube(MET, ALU, .05, .05, h, x, 26.3, z, 6); dish(k, x, 26.3 + h - .9, z, a)
    for i in range(6): a = i / 6 * TAU + .5; k.pin("palm", math.sin(a) * 6.6, .18, math.cos(a) * 6.6, a, .72); x, z = math.sin(a) * 6.6, math.cos(a) * 6.6; k.tube(CON, 0xaaa498, .8, .8, .42, x, .18, z, 16); k.light(math.sin(a) * 5.6, .9, math.cos(a) * 5.6, 26, 0xffb878, .3)
    front(k); back(k); right(k); left(k); return g, k
def wallrun(k, col=0xd9cfbb, cop=0xa0907e, lo=.115, hi=.66):
    for i in range(-11, 12):
        a = i * .0585
        if abs(a) < lo or abs(a) > hi: continue
        with k.at(ry=a):
            k.grid((-.87, 0, 27.72), (.87, 0, 27.72), (-.87, 2, 27.72), PLA, col); k.grid((.87, 0, 27.48), (-.87, 0, 27.48), (.87, 2, 27.48), PLA, col); k.box(CON, cop, 1.74, .1, .38, 0, 2, 27.6, b=.025, floor=True); k.box(PLA, col, .42, 2.35, .42, .85, 0, 27.6, b=.03).box(CON, cop, .54, .12, .54, .85, 2.35, 27.6, b=.03, floor=True); k.box(CON, 0x7d756a, 1.76, .3, .3, 0, 0, 27.6, b=.02)
            for w in range(4): k.box(MET, 0x55585a, 1.74, .012, .012, 0, 2.28 + w * .13, 27.6, b=0)
            k.box(MET, STEEL, .03, .6, .03, 0, 2.1, 27.6, b=0)
def front(k):
    """The depot, where the story happens."""
    with k.at(0, .18, 0):
        with k.at(.4, 0, 15.9):  # warehouse
            X, Z, H = 7, 3, 5.2
            for a, b in (((X, -Z), (-X, -Z)), ((X, Z), (X, -Z)), ((-X, -Z), (-X, Z))): k.grid((a[0], .9, a[1]), (b[0], .9, b[1]), (a[0], H, a[1]), COR, 0xb9c4c9); k.grid((a[0], 0, a[1]), (b[0], 0, b[1]), (a[0], .9, a[1]), CON, 0x9a9690)
            for i, x in enumerate((-4.67, 0, 4.67)): cell(k, x - 2.333, x + 2.333, 0, H, x - 1.6, x + 1.6, .02, 3.7, .3, COR, 0xb9c4c9, 0x6b7175) if False else None
            with k.at(0, 0, Z):
                for i, x in enumerate((-4.67, 0, 4.67)):
                    cell(k, x - 2.333, x + 2.333, 0, H, x - 1.6, x + 1.6, .02, 3.7, .35, COR, 0xb9c4c9, 0x6b7175); k.box(MET, 0x4d5154, 3.5, .5, .3, x, 3.72, .1); k.box(LAMP, WARM, .5, .08, .22, x, 4.45, .32, b=.02, floor=True); k.light(x, 4.35, .6, 70, 0xffbe80, .4); k.pin("glow", x, 4.4, .4)
                    for s in (-1.72, 1.72): k.box(PAINT if False else CON, 0xc9a233, .16, 1., .16, x + s, 0, .3, b=.03)
                    if i != 1: k.grid((x - 1.6, .02, -.32), (x + 1.6, .02, -.32), (x - 1.6, 3.7, -.32), COR, 0x8d979b, vs=np.linspace(0, 1, 5))
                    else:
                        k.grid((-1.6, .02, -4.5), (1.6, .02, -4.5), (-1.6, 3.7, -4.5), WOR, 0xa89f90); k.grid((-1.6, .02, -.35), (-1.6, .02, -4.5), (-1.6, 3.7, -.35), WOR, 0xa89f90, n=(1, 0, 0)); k.grid((1.6, .02, -4.5), (1.6, .02, -.35), (1.6, 3.7, -4.5), WOR, 0xa89f90, n=(-1, 0, 0)); k.grid((-1.6, .03, -.35), (1.6, .03, -.35), (-1.6, .03, -4.5), CON, 0x8c8880); k.grid((-1.6, 3.7, -4.5), (1.6, 3.7, -4.5), (-1.6, 3.7, -.35), CON, 0x8c8880); k.light(0, 3.5, -2.4, 120, 0xffd8a0, .8); k.box(LAMP, 0xffe3bd, 1.2, .06, .2, 0, 3.62, -2.4, b=0, floor=True)
                        for a, b, h in ((-.9, -1.6, 1.), (.8, -2., 1.5), (-.8, -3.2, 1.9), (.9, -3.5, 1.)): k.box(WOOD, 0xa8835c, 1., h, .9, a, .05, b)
                k.box(GLOSS, 0x2f5d80, 14.1, .7, .12, 0, 4.72, .06, b=.02)
            for s in (-1, 1): k.grid((-7.3 * s, 5.05, s * 3.4), (7.3 * s, 5.05, s * 3.4), (-7.3 * s, 6.1, 0), COR, 0x9aa3a6); k.mesh([(s * 7, H - .05, 3 * s), (s * 7, H - .05, -3 * s), (s * 7, 6.05, 0)], [[s, 0, 0]] * 3, [0, 1, 2], COR, 0xb9c4c9)
            for i in range(5): k.tube(MET, 0xa7abad, .28, .28, .5, -5.2 + i * 2.6, 5.9, 0, 12).tube(MET, 0x8c9092, .42, .1, .22, -5.2 + i * 2.6, 6.4, 0, 12)
        T = [0xa84524, 0x2f6286, 0xbdb4a6, 0x5b3326, 0x6f97ab, 0x8a3a1e]
        def stack(x, z, t, n, c):
            for i in range(n): container(k, T[(c + i * 2) % 6], x, i * 2.57, z, t)
        stack(-7, 23.6, .03, 2, 0); stack(-7.2, 20.8, 0, 3, 1); stack(-6.9, 18, -.02, 1, 4); stack(9.2, 23.2, .06, 1, 3); stack(9.4, 20.4, 0, 2, 2)
        for i in range(6):  # crates on pallets
            x, z, h = 4.6 + (i % 3) * 1.12, 21.2 + (i // 3) * 1.15, .5 + (i % 3) * .3
            for j in range(3): k.box(WOOD, 0x9c7a55, 1., .09, .1, x, 0, z - .38 + j * .38, b=.01)
            k.box(WOOD, 0xb08a60, 1., .03, .98, x, .09, z, b=.005); k.box(PLA if i % 2 else WOOD, 0xb89a72 if i % 2 else 0xa07a52, .9, h, .88, x, .12, z, b=.015)
            if i % 2: k.box(GLOSS, 0xcbb48c, .1, h + .006, .888, x, .12, z, b=0)  # tape round a carton
        wallrun(k)
        for x in (-3.15, 1.95):  # gate pillars
            k.slab(PLA, 0xd9cfbb, .62, 3.0, .62, x, 0, 27.4); k.box(CON, 0x7d756a, .7, .4, .7, x, 0, 27.4, b=.03).box(CON, 0xa0907e, .82, .14, .82, x, 3., 27.4, b=.04, floor=True); k.box(MET, 0x2c2a28, .26, .06, .26, x, 3.14, 27.4).box(LAMP, WARM, .2, .3, .2, x, 3.2, 27.4, b=.02).box(MET, 0x2c2a28, .3, .06, .3, x, 3.5, 27.4, b=.02, floor=True); k.light(x, 3.35, 28.1, 34, 0xffb468, .2, down=False); k.pin("glow", x, 3.36, 27.4)
        k.box(GLOSS, 0x23405a, 1.5, .95, .05, -4.35, .95, 27.78, b=.015); k.box(PLA, 0xe8e6df, 1.38, .16, .02, -4.35, 1.6, 27.81, b=0)
        for j in range(3): k.box(PLA, 0xc9ced2, 1.1 - j * .2, .07, .02, -4.35, 1.4 - j * .16, 27.81, b=0)
        with k.at(5.25, 0, 25.7, -.1):  # guardhouse
            k.box(CON, 0x9c978d, 3.3, .16, 3.1, 0, 0, 0, b=.03); w = dict(mat=PLA)
            for i, (L, off, a, b, c, d) in enumerate(((2.7, 1.25, -.65, 1.05, 1.0, 2.1), (2.5, 1.35, -.7, .7, 1.0, 2.1), (2.7, 1.25, -.4, .4, 1.4, 2.0), (2.5, 1.35, .1, 1.05, 1.0, 2.1))):
                t = i * math.pi / 2
                with k.at(math.sin(t) * off, .16, math.cos(t) * off, t):
                    cell(k, -L / 2, L / 2, 0, 2.5, a, b, c, d, .16, PLA, 0xdfd5c1, 0xb8ab95); k.win(a, b, c, d, -.12, 0, 5, .02, 0); k.box(CON, 0xa0907e, b - a + .2, .07, .22, (a + b) / 2, c - .07, .08, b=.015); k.box(PLA, 0x2f5d80, L + .02, .34, .03, 0, .12, .005, b=.01)
                    for j in range(int((b - a) / .14)): k.box(MET, 0x3a3b3c, .014, d - c, .014, a + .1 + j * .14, c, -.03, b=0)
                    if i == 3: k.box(WOOD, 0x6b4a34, .84, 2., .06, -.62, 0, .0, b=.015); k.tube(MET, 0xb9b9b5, .03, .03, .1, -.32, 1., .06, 8)
            k.box(CON, 0xb1aa9d, 3.5, .16, 3.5, 0, 2.66, .1, b=.03, floor=True); k.box(BIT, 0x8d8983, 3.2, .04, 3.2, 0, 2.82, .1, b=0); k.box(LAMP, 0xfff0d8, 1.2, .05, .1, 0, 2.6, 1.42, b=0, floor=True); k.light(0, 2.5, 1.6, 60, 0xffdcae, .6); k.light(0, 2.3, 0, 30, 0xffd9a8, .4); ac(k, -.9, 1.9, 1.25); tank(k, .8, 2.86, -.5, .5, BLACK, .25); k.pin("glow", 0, 2.55, 1.5)
        with k.at(3.1, 0, 28.35): chair(k, 1.45, -.15, -.25); k.box(CON, 0xb9b2a4, .34, .34, .34, 2.35, 0, -.25, b=.03); k.pin("bush", 2.35, .3, -.25, 0, .5)
        for x, z in ((-3.9, 28.3), (2.35, 28.72)): k.box(BLACK and GLOSS, 0x1b1b1c, .36, .04, .36, x, 0, z, b=.01).tube(GLOSS, 0xc4471f, .13, .03, .62, x, .04, z, 14).tube(PLA, 0xd9d9d4, .095, .072, .15, x, .3, z, 14, cap=False)
        k.box(MET, 0xb9bbbc, .1, .1, .3, 1.95, 2.6, 27.86, b=.02).box(GLOSS, 0xdcdcd8, .16, .13, .34, 1.95, 2.55, 28.02, rx=.3, b=.03)  # camera
        for x, z in ((-8.6, 26), (10.2, 25.4)):
            k.tube(MET, 0x54575a, .12, .07, 8, x, 0, z, 10).box(MET, 0x54575a, 1.5, .1, .14, x, 7.9, z)
            for s in (-.5, .5): k.box(MET, 0x3c3f42, .46, .34, .16, x + s, 7.98, z - .08, rx=.5, b=.02); k.box(LAMP, 0xfff0d6, .38, .26, .04, x + s, 7.98, z - .18, rx=.5, b=0, floor=True)
            k.light(x, 7.9, z - .3, 420, 0xffe2b8, .5); k.pin("glow", x, 8.1, z - .2)
        with k.at(13., 0, 19.6, .55): block(k, 4.6, 4.6, 3, wall=OCHRE, trim=0xb5ab9a, shop=True, hood=True)
        with k.at(-12.9, 0, 20., -.5): block(k, 4.8, 4.8, 3, wall=0xc6cdc9, trim=0x8f938f, shop=True, bal=True)
        for x, z, s in ((-11.2, 24.6, .75), (12.6, 24.4, .7), (14.2, 23., .55), (-8.6, 14.8, .6), (9.6, 15.2, .65)): k.pin("tree", x, 0, z, x, s)
        for x in (5.4, 8., 10.6): k.pin("car", x + 1.3, .02, 17.2 + 0., math.pi, 1)
        for i in range(9): k.box(CON, 0xc4bfb3, .14, .75, .14, 8.8 + i * 1.02 if False else -12 + i * .9, 0, 27.3 - 0 if False else 26.4 - abs(-12 + i * .9 + 8) * .28 + .6, b=.03) if i < 4 else None
def back(k):
    with k.at(0, .18, 0, math.pi):
        with k.at(-4.4, 0, 21.6): tower(k, 8.6, 8.6, 11, 0x8b9094)
        with k.at(5.4, 0, 22.4): block(k, 8, 7.6, 8, wall=SAND, trim=0x9a9186, bal=True, band=True, shop=True)
        with k.at(3.6, 0, 14.8): tower(k, 5.4, 4.6, 7, 0xb3aca0)
        with k.at(-4, 0, 14.6): block(k, 6.4, 3.6, 3, wall=WHITE, trim=0x7f8a92, hood=True)
        with k.at(12.7, 0, 20.6, .4): block(k, 4.4, 4.6, 5, wall=CLAY, trim=0xb8ab98, bal="all", solid=True)
        with k.at(-12.3, 0, 20.8, -.4): block(k, 4.6, 4.6, 6, wall=0xc3c0b8, trim=0x8a8781, fins=True, mat=CON)
        for x in (-9.5, .6, 10.6, -13.5): k.pin("tree", x, 0, 27 - abs(x) * .28, x, .62)
def right(k):
    """The hospital, with a helipad."""
    with k.at(0, .18, 0, math.pi / 2):
        with k.at(-1.6, 0, 16.6):
            h = block(k, 13.4, 7, 5, wall=0xe3e6e4, trim=0x7f9aab, band=True, bare=True, gap=2.2, hood=True, wide=True); k.tube(CON, 0x7d8387, 3, 3, .4, 2.6, h + .5, 0, 40).ring(LAMP, 0xbfe0ff, 0, 0, 0, 0, 3, False) if False else k.tube(CON, 0x7d8387, 3.05, 3.05, .55, 2.6, h + .5, 0, 40); k.box(CON, 0x6d7377, .5, .5, 5, 1, h, 0).box(CON, 0x6d7377, .5, .5, 5, 4.2, h, 0)
            for w, d, x, z in ((.42, 2.6, -.8, 0), (.42, 2.6, .8, 0), (1.4, .42, 0, 0)): k.box(PLA, 0xe9e9e6, w, .02, d, 2.6 + x, h + 1.05, z, b=0)
            for i in range(12): a = i / 12 * TAU; k.tube(LAMP, 0xbfe0ff, .07, .06, .09, 2.6 + math.sin(a) * 2.9, h + 1.05, math.cos(a) * 2.9, 6)
            k.slab(PLA, 0xe3e6e4, 3, 2.4, 3, -4.6, h, 0, top=(BIT, 0x8d8983)); tank(k, -2.1, h, -1.6, .7); tank(k, -2.1, h, 0, .7)
            k.box(GLOSS, 0xb8302a, .3, 1.3, .1, -4.6, h + .5, 1.56, b=.02).box(GLOSS, 0xb8302a, 1.3, .3, .11, -4.6, h + 1., 1.56, b=.02)
        with k.at(-2, 0, 21.6):
            k.box(PLA, 0x4f7f9c, 6, .32, 3, 0, 3, 0, b=.05, floor=True).box(LAMP, 0xe8f4ff, 4, .04, .3, 0, 2.97, 0, b=0, floor=True); k.light(0, 2.8, 0, 130, 0xdcecff, 1.5)
            for x in (-2.7, 2.7): k.tube(MET, 0xb9bbbc, .09, .09, 3, x, 0, 1.2, 12)
        with k.at(7.9, 0, 21.8): block(k, 6, 5.2, 3, wall=0xd5cbb8, trim=0x8d8a85, shop=True)
        with k.at(-12.6, 0, 20.6, -.4): block(k, 4.4, 4.6, 4, wall=SAGE, trim=0xa9a598, bal=True)
        for x, z in ((-9.4, 23.6), (-7.6, 26), (2.4, 26.8), (13.4, 23.4)): k.pin("tree", x, 0, z, x, .62)
def left(k):
    """The fuel station and flats."""
    with k.at(0, .18, 0, -math.pi / 2):
        with k.at(1.6, 0, 23.6):
            k.box(PLA, 0xe6e4de, 12, .85, 6.4, 0, 4.4, 0, b=.05, floor=True).box(GLOSS, 0xc4471f, 12.08, .3, 6.48, 0, 4.62, 0, b=.03)
            for x in (-3.8, -1.3, 1.3, 3.8):
                for z in (-1.5, 1.5): k.box(LAMP, 0xfff2de, .7, .03, .7, x, 4.375, z, b=0, floor=True); k.light(x, 4.3, z, 75, 0xfff0dc, .6)
            for x in (-3.4, 3.4):
                k.slab(PLA, 0xd9d5cb, .5, 4.4, .5, x, 0, 0); k.box(CON, 0xb9b4a8, 1.4, .2, 4.4, x, 0, 0, b=.05)
                for z in (-1.3, 1.3): k.box(GLOSS, 0xc4471f, .55, 1.75, .85, x, .2, z, b=.05).box(BIT, 0x1b1d20, .57, .34, .6, x, 1.35, z, b=.01).box(GLOSS, 0xd8d8d4, .57, .35, .7, x, .85, z, b=.01); k.box(BIT, 0x141414, .1, .5, .06, x + .32, .7, z + .3, b=.02)
        with k.at(.4, 0, 16.4): block(k, 10, 4.4, 1, wall=0xdcd8ce, trim=0x9a958b, shop=True, gap=2, fh=3.5)
        with k.at(-9.2, 0, 22.2, .2): block(k, 6, 6, 5, wall=0xb86b48, trim=0xd3c8b4, bal="all")
        k.box(MET, 0x54575a, .24, 5, .24, 10.6, 0, 25.2).box(GLOSS, 0xc4471f, 2, 2.2, .24, 10.6, 4.2, 25.2, b=.04).box(LAMP, 0xfff0d8, 1.5, .3, .28, 10.6, 5.6, 25.2, b=0)
        with k.at(13., 0, 19.8, .45): block(k, 4.4, 4.4, 4, wall=SKY, trim=0xb5b0a4, bal=True, solid=True)
        k.pin("palm", 9.4, 0, 21.6, 2, .8)
        for x, z in ((-3.4, 26.9), (-13.6, 21.8)): k.pin("tree", x, 0, z, x, .55)
        with k.at(-8.2, 0, 15.4, .5): kiosk(k, 0x2c5f8a)
        with k.at(7.4, 0, 14.6, -.4): kiosk(k, 0xb8442a)
if __name__ == "__main__":
    import time; t = time.time(); g, k = city(); a, b = g.done(), k.done(); print("ground", len(a["P"]), len(a["I"]), "city", len(b["P"]), len(b["I"]), "windows", len(k.wins), "lights", len(k.lights), {n: len(v) for n, v in k.pins.items()}, round(time.time() - t, 1), "s", b["P"].min(0).round(1), b["P"].max(0).round(1))

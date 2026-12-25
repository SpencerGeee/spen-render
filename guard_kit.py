"""Small shape kit for the round city: every shape becomes shared-vertex triangles with a material number, a tint and a point to sample light at.
Y is up. Boxes have rounded edges for free: the edge faces reuse the corner points of the flat faces, so light rolls over them."""
import math
import numpy as np
PLA, WOR, CON, ASP, PAV, SLA, GRS, COR, BIT, MET, TIL, LAT, LAMP, PAINT, GLOSS, FAN, WOOD = range(17)
TAU = math.pi * 2
class Kit:
    def __init__(s, seed=3):
        s.P, s.N, s.S, s.A, s.I, s.wins, s.lights, s.n = [], [], [], [], [], [], [], 0; s.M = np.eye(4); s.stack = []; s.r = np.random.default_rng(seed); s.pins = {}
    def at(s, x=0, y=0, z=0, ry=0): return _In(s, x, y, z, ry)
    def rnd(s, a=0., b=1.): return float(s.r.uniform(a, b))
    def world(s, p): p = np.atleast_2d(np.asarray(p, float)); return p @ s.M[:3, :3].T + s.M[:3, 3]
    def pin(s, name, x, y, z, ry=0, size=1., **o): w = s.world([x, y, z])[0]; d = s.M[:3, :3] @ [math.sin(ry), 0, math.cos(ry)]; s.pins.setdefault(name, []).append([*map(lambda v: round(float(v), 3), (*w, math.atan2(d[0], d[2]), size)), *o.values()])
    def mesh(s, P, N, tri, mat, col, S=None, up=0.):
        P, N = np.asarray(P, float), np.asarray(N, float); P2 = s.world(P); N2 = N @ s.M[:3, :3].T; S2 = P2 if S is None else s.world(S); m = len(P)
        s.P.append(P2); s.N.append(N2); s.S.append(S2 + N2 * .004); a = np.zeros((m, 4)); a[:, :3] = [(col >> 16) & 255, (col >> 8) & 255, col & 255]; a[:, 3] = mat; s.A.append(a); s.I.append(np.asarray(tri, int).reshape(-1, 3) + s.n); s.n += m
        return s
    def quad(s, a, b, c, d, mat, col, n=None):
        P = np.array([a, b, c, d], float); n = np.cross(P[1] - P[0], P[2] - P[0]) if n is None else np.asarray(n, float); n = n / (np.linalg.norm(n) + 1e-9); c0 = P.mean(0); return s.mesh(P, np.tile(n, (4, 1)), [0, 1, 2, 0, 2, 3], mat, col, P + (c0 - P) * .13)
    def grid(s, a, b, d, mat, col, us=None, vs=None, n=None):
        """Flat patch from corner a along b-a and d-a, split so light has somewhere to change."""
        a, b, d = (np.asarray(v, float) for v in (a, b, d)); U, V = np.linalg.norm(b - a), np.linalg.norm(d - a)
        def cut(L): e = min(.4, L * .2); q = max(1, round((L - 2 * e) / 2.6)); return np.r_[0, np.linspace(e, L - e, q + 1), L] / L
        us, vs = cut(U) if us is None else us, cut(V) if vs is None else vs; P = np.array([a + (b - a) * u + (d - a) * v for v in vs for u in us]); w = len(us); n = np.cross(b - a, d - a) if n is None else np.asarray(n, float); n = n / np.linalg.norm(n)
        S = np.array([a + (b - a) * min(max(u, .04 / U * 2), 1 - .08 / U) + (d - a) * min(max(v, .08 / V), 1 - .08 / V) for v in vs for u in us]); t = [q for j in range(len(vs) - 1) for i in range(w - 1) for q in (j * w + i, j * w + i + 1, (j + 1) * w + i + 1, j * w + i, (j + 1) * w + i + 1, (j + 1) * w + i)]
        return s.mesh(P, np.tile(n, (len(P), 1)), t, mat, col, S)
    def box(s, mat, col, w, h, d, x=0, y=0, z=0, rx=0., ry=0., rz=0., b=None, floor=False, big=False):
        """x, z are the middle, y is the bottom."""
        m = min(w, h, d); b = min(.035, m * .16) if b is None else b; H = np.array([w, h, d]) / 2; faces = [(0, 1), (0, -1), (1, 1), (2, 1), (2, -1)] + ([(1, -1)] if floor else []); P, N, S, T, key = [], [], [], [], {}
        for ax, sg in faces:
            u, v = (ax + 1) % 3, (ax + 2) % 3; base = len(P); quad = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
            for su, sv in quad:
                p = np.zeros(3); p[ax] = sg * H[ax]; p[u] = su * (H[u] - b); p[v] = sv * (H[v] - b); n = np.zeros(3); n[ax] = sg; q = p.copy(); q[u] *= .8; q[v] *= .8
                e = np.zeros(3); e[ax] = sg; e[u] = su; e[v] = sv; key[(ax, sg, *map(int, e))] = len(P); P.append(p); N.append(n); S.append(q)
            o = [0, 1, 2, 0, 2, 3]; T += [base + i for i in (o if sg > 0 else o[::-1])]
        def k(ax, sg, e): return key.get((ax, sg, *e))
        for a in range(3):  # rounded edges
            u, v = (a + 1) % 3, (a + 2) % 3
            for su in (-1, 1):
                for sv in (-1, 1):
                    e0, e1 = [0] * 3, [0] * 3; e0[a], e1[a] = -1, 1
                    for e in (e0, e1): e[u], e[v] = su, sv
                    q = [k(u, su, e0), k(u, su, e1), k(v, sv, e1), k(v, sv, e0)]
                    if None in q: continue
                    c = np.cross(P[q[1]] - P[q[0]], P[q[2]] - P[q[0]]); out = np.zeros(3); out[u], out[v] = su, sv; q = q if c @ out > 0 else q[::-1]; T += [q[0], q[1], q[2], q[0], q[2], q[3]]
        for e in [(i, j, l) for i in (-1, 1) for j in (-1, 1) for l in (-1, 1)]:
            q = [k(ax, e[ax], e) for ax in range(3)]
            if None in q: continue
            c = np.cross(P[q[1]] - P[q[0]], P[q[2]] - P[q[0]]); T += q if c @ np.array(e) > 0 else q[::-1]
        P, N, S = map(np.array, (P, N, S))
        if b == 0: pass
        R = np.eye(3)
        for an, ax in ((rx, 0), (rz, 2), (ry, 1)):
            if an: c, t = math.cos(an), math.sin(an); q = np.eye(3); i, j = (ax + 1) % 3, (ax + 2) % 3; q[i, i] = q[j, j] = c; q[i, j], q[j, i] = -t, t; R = q @ R
        off = np.array([x, y + h / 2, z]); return s.mesh(P @ R.T + off, N @ R.T, T, mat, col, S @ R.T + off)
    def slab(s, mat, col, w, h, d, x=0, y=0, z=0, top=None):
        """Big plain body: four split walls and a split top."""
        X, Z = w / 2, d / 2
        with s.at(x, y, z):
            for (a, b_) in (((-X, 0, Z), (X, 0, Z)), ((X, 0, Z), (X, 0, -Z)), ((X, 0, -Z), (-X, 0, -Z)), ((-X, 0, -Z), (-X, 0, Z))): s.grid(a, b_, (a[0], h, a[2]), mat, col)
            m, c = top or (mat, col); s.grid((-X, h, Z), (X, h, Z), (-X, h, -Z), m, c)
        return s
    def tube(s, mat, col, r0, r1, h, x=0, y=0, z=0, seg=12, cap=True, rings=1, lie=None):
        a = np.arange(seg + 1) / seg * TAU; sl = math.atan2(r0 - r1, h) if h else 0; P, N, T = [], [], []
        for j in range(rings + 1):
            f = j / rings; r = r0 + (r1 - r0) * f; P += [(math.sin(t) * r, h * f, math.cos(t) * r) for t in a]; N += [(math.sin(t) * math.cos(sl), math.sin(sl), math.cos(t) * math.cos(sl)) for t in a]
        w = seg + 1; T = [q for j in range(rings) for i in range(seg) for q in (j * w + i, j * w + i + 1, (j + 1) * w + i + 1, j * w + i, (j + 1) * w + i + 1, (j + 1) * w + i)]
        if cap and r1 > 0: c = len(P); P += [(math.sin(t) * r1, h, math.cos(t) * r1) for t in a[:-1]]; N += [(0, 1, 0)] * seg; T += [q for i in range(1, seg - 1) for q in (c, c + i, c + i + 1)]
        P, N = np.array(P), np.array(N, float)
        if lie == "x": P, N = P[:, [1, 0, 2]] * [1, -1, 1], N[:, [1, 0, 2]] * [1, -1, 1]
        if lie == "z": P, N = P[:, [0, 2, 1]] * [1, -1, 1], N[:, [0, 2, 1]] * [1, -1, 1]
        return s.mesh(P + [x, y, z], N, T, mat, col)
    def ring(s, mat, col, r0, r1, y0, y1, seg=144, sides=True):
        a = np.arange(seg + 1) / seg * TAU
        def band(p, q, n):  # p, q: (radius, height)
            P = [(math.sin(t) * r, y, math.cos(t) * r) for r, y in (p, q) for t in a]; N = [(math.sin(t) * n[0], n[1], math.cos(t) * n[0]) for _ in (0, 1) for t in a]; w = seg + 1; T = [v for i in range(seg) for v in (i, i + 1, w + i + 1, i, w + i + 1, w + i)]
            m = np.cross(np.subtract(P[1], P[0]), np.subtract(P[w], P[0])); T = T if m @ np.array(N[0]) > 0 else T[::-1]; s.mesh(P, N, T, mat, col)
        band((r0, y1), (r1, y1), (0, 1))
        if sides: band((r1, y0), (r1, y1), (1, 0)); band((r0, y0), (r0, y1), (-1, 0))
        return s
    def win(s, x0, x1, y0, y1, z=0., frame=0, room=None, lit=None, kind=0):
        """Glass on the plane z, facing +z. The room behind it is drawn by the page."""
        P = s.world([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]); n = s.M[:3, :3] @ [0, 0, 1]; s.wins.append((P, n, x1 - x0, y1 - y0, int(s.r.integers(8)) if room is None else room, s.rnd(.15, 1.6) if lit is None else lit, frame, kind)); return s
    def light(s, x, y, z, power, col=0xffb266, size=.3, down=True, spread=150): s.lights.append((*s.world([x, y, z])[0], power, col, size, down, spread)); return s
    def done(s): return dict(P=np.concatenate(s.P), N=np.concatenate(s.N), S=np.concatenate(s.S), A=np.concatenate(s.A), I=np.concatenate(s.I))
class _In:
    def __init__(s, k, x, y, z, ry): s.k, s.v = k, (x, y, z, ry)
    def __enter__(s):
        x, y, z, a = s.v; c, t = math.cos(a), math.sin(a); s.k.stack.append(s.k.M); s.k.M = s.k.M @ np.array([[c, 0, t, x], [0, 1, 0, y], [-t, 0, c, z], [0, 0, 0, 1.]]); return s.k
    def __exit__(s, *_): s.k.M = s.k.stack.pop()

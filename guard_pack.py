"""Shapes and baked light -> small files for the page.  python guard_pack.py BAKE_FOLDER OUT_FOLDER   (then guard_pack.mjs squeezes the numbers)"""
import json, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from guard_city import city
B, O = Path(sys.argv[1]), Path(sys.argv[2]); O.mkdir(parents=True, exist_ok=True); T = O / "raw"; T.mkdir(exist_ok=True)
g, k = city(); SC = 600.; LM = .5  # positions in 1/600 m; the brightest lamp light kept
root = lambda v: np.clip(np.sqrt(np.clip(v, 0, LM) / LM) * 255 + .5, 0, 255).astype("uint8")
load = lambda n: np.load(B / n).astype("f") if (B / n).exists() else None
sky, lamps = load("sky-points.npy"), load("lamps-points.npy"); head = {"scale": SC, "lamp": LM, "pins": k.pins, "parts": {}}
def heal(d, s, l):
    """Points buried inside another shape come out black and would stain the wall beside them: take the light of their neighbours."""
    n = len(d["P"]); s, l = s[:n].mean(1).copy(), l[:n].copy(); T = d["I"].reshape(-1, 3); E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); E = np.concatenate([E, E[:, ::-1]]).astype(int); bad = s < .012
    for _ in range(8):
        e = E[bad[E[:, 0]] & ~bad[E[:, 1]]]
        if not len(e): break
        w = np.bincount(e[:, 0], minlength=n); hit = w > 0; s[hit] = np.bincount(e[:, 0], s[e[:, 1]], n)[hit] / w[hit]
        for c in range(3): l[hit, c] = np.bincount(e[:, 0], l[e[:, 1], c], n)[hit] / w[hit]
        bad &= ~hit
    print("still black", bad.mean()); return s[:, None], l
def part(name, d, s, l):
    n = len(d["P"]); s = np.full(n, 1.) if s is None else s[:n].mean(1); l = np.zeros((n, 3)) if l is None else l[:n]
    np.c_[np.round(d["P"] * SC), d["A"][:, 3]].astype("<i2").tofile(T / f"{name}.pos"); np.c_[np.round(d["N"] * 127).astype("i1").view("u1"), np.clip(s * 255 + .5, 0, 255).astype("u1")].tofile(T / f"{name}.nor"); np.c_[d["A"][:, :3].astype("u1"), np.full(n, 0, "u1")].tofile(T / f"{name}.col"); np.c_[root(l), np.zeros(n, "u1")].tofile(T / f"{name}.lit"); d["I"].astype("<u4").tofile(T / f"{name}.idx"); head["parts"][name] = [n, d["I"].size]
C = k.done(); n = len(C["P"]); part("city", C, *(heal(C, sky, lamps) if sky is not None else (None, None))); part("ground", g.done(), None, None)
w = k.wins; m = len(w); ws = np.full(m, 1.) if sky is None else sky[n:].mean(1); wl = np.zeros((m, 3)) if lamps is None else lamps[n:]; P = np.concatenate([q[0] for q in w]); four = lambda a: np.repeat(np.asarray(a), 4, 0)
np.c_[np.round(P * SC), four([q[7] for q in w])].astype("<i2").tofile(T / "wins.pos"); np.c_[np.round(four([q[1] for q in w]) * 127).astype("i1").view("u1"), four(np.clip(ws * 255 + .5, 0, 255)).astype("u1")].tofile(T / "wins.nor")
np.c_[four([[min(255, q[2] * 40), min(255, q[3] * 40), q[4], q[5] * 150] for q in w])].astype("u1").tofile(T / "wins.col"); np.c_[four(root(wl)), four([q[6] for q in w]) + np.tile([0, 16, 32, 48], m)].astype("u1").tofile(T / "wins.lit"); (np.arange(m)[:, None] * 4 + [0, 1, 2, 0, 2, 3]).astype("<u4").tofile(T / "wins.idx"); head["parts"]["wins"] = [m * 4, m * 6]
(T / "head.json").write_text(json.dumps(head, separators=(",", ":")))
if load("sky-ground.npy") is not None:
    a, b = load("sky-ground.npy").mean(-1), load("lamps-ground.npy")
    # Road paint lies a finger above the road and bakes a black shadow under itself. Fill those places from the road beside them.
    d = g.done(); px = (d["P"][:, [0, 2]] + 46.4) / 92.8 * 2048; m = Image.new("L", (2048, 2048)); q = ImageDraw.Draw(m)
    for t in d["I"].reshape(-1, 3):
        if d["A"][t[0], 3] == 13: q.polygon([tuple(px[i]) for i in t], fill=255)
    m = np.asarray(m.filter(ImageFilter.MaxFilter(5))) > 0
    def fill(v):
        v = v.copy(); bad = m.copy()
        while bad.any():
            w, s = np.zeros(bad.shape), np.zeros(bad.shape); ok = ~bad; z = np.where(ok, v, 0)
            for ax in (0, 1):
                for st in (-1, 1): w += np.roll(ok, st, ax); s += np.roll(z, st, ax)
            hit = bad & (w > 0); v[hit] = s[hit] / w[hit]; bad &= ~hit
        return v
    a = fill(a); b = np.dstack([fill(b[..., i]) for i in range(3)])
    for size, tag in ((2048, ""), (1024, "-s")):
        s = Image.fromarray(np.clip(a * 255 + .5, 0, 255).astype("u1")).filter(ImageFilter.GaussianBlur(.6)).resize((size, size), Image.LANCZOS); l = Image.fromarray(root(b)).filter(ImageFilter.GaussianBlur(1.)).resize((size, size), Image.LANCZOS); s.save(O / f"shade{tag}.webp", quality=72, method=6); l.save(O / f"glow{tag}.webp", quality=74, method=6)
print("points", n, "sizes", {f.name: f.stat().st_size for f in O.glob("*.webp")}); print(subprocess.run(["node", "guard_pack.mjs", str(T), str(O / "city.bin")], capture_output=True, text=True))

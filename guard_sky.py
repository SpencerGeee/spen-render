"""python guard_sky.py FOLDER OUT.webp: the two round cloud passes as one picture. Red: light from the whole sky. Green: light from the sun."""
import sys, numpy as np; from pathlib import Path; from PIL import Image
B = Path(sys.argv[1]); f = lambda k: np.load(B / f"cloud-{k}.npy").astype("f")
def norm(a, lo, hi):
    n = len(a); y, x = np.mgrid[:n, :n] / (n - 1) * 2 - 1; r = np.hypot(x, y); v = a[r < .85]; p, q = np.percentile(v, [lo, hi]); a = np.clip((a - p) / (q - p), 0, 1) if lo else np.clip(a / q, 0, 1); rim = a[(r > .9) & (r < .93)].mean(); return np.where(r > .965, rim, a)
sky, sun = f("sky"), f("sun"); n = 1600; im = [Image.fromarray(((v ** .5) * 255).astype("uint8")).resize((n, n), Image.LANCZOS) for v in (norm(sky, 1, 99.7), norm(sun, 0, 99.5))]
Image.merge("RGB", (*im, Image.new("L", (n, n)))).save(sys.argv[2], quality=70, method=6); print(Path(sys.argv[2]).stat().st_size)

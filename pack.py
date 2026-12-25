"""Rendered PNGs to site files: python pack.py scene SITE_PUBLIC. Reads out/<scene>/full, writes SITE_PUBLIC/film."""
import sys, re
from pathlib import Path
from PIL import Image
scene, pub = sys.argv[1], Path(sys.argv[2]); src = Path(__file__).parent / "out" / scene; dst = pub / "film"; (dst / "hero").mkdir(parents=True, exist_ok=True); n = 0
tall = {round(i * 47 / 23): i for i in range(24)}
for f in sorted(src.glob("full/*.png")) + sorted(src.glob("poster/*.png")):
    m = re.match(r"(.+)-(\d{3})$", f.stem); name, i = m[1], int(m[2]); im = Image.open(f).convert("RGB"); w, h = im.size
    if name == "hero" and w >= 1900: out, q = dst / "hero-wide.webp", 84
    elif name == "tall" and w >= 1000: out, q = dst / "hero-tall.webp", 82
    elif name == "hero": out, q = dst / f"hero/w-{i:02d}.webp", 74
    elif name == "tall": out, q = dst / f"hero/t-{tall[i]:02d}.webp", 72
    else: out, q = dst / f"{name.replace('open', 'hero')}.webp", 82
    im.save(out, "WEBP", quality=q, method=5); n += 1
print(n, "files", sum(f.stat().st_size for f in (dst / "hero").glob("*.webp")) // 1024, "KB film")

"""Contact sheet: python sheet.py OUT.jpg COLS WIDTH pattern..."""
import sys, glob
from PIL import Image
o, c, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); fs = [f for p in sys.argv[4:] for f in sorted(glob.glob(p))]
ims = [(i := Image.open(f).convert("RGB")).resize((w, i.height * w // i.width)) for f in fs]; h = max(i.height for i in ims)
s = Image.new("RGB", (c * (w + 6), -(-len(ims) // c) * (h + 6)), "#888")
for n, i in enumerate(ims): s.paste(i, (n % c * (w + 6), n // c * (h + 6)))
s.save(o, quality=82)

"""Cut rendered frames into the clips a page plays.  python film.py out/farm/w w 6 ../spenfarm/public/film [crf]
w-3.mp4 the loop of stage 3, w-3-4.mp4 the move on, w-4-3.mp4 the same move backwards, w-3.webp the stage as a picture. 24 frames a second."""
import subprocess, sys
from pathlib import Path
from PIL import Image
src, cut, n, dst = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3].rstrip("p")), Path(sys.argv[4]); crf = sys.argv[5] if len(sys.argv) > 5 else "23"; LOOP, MOVE = 60, 48; (dst / "s").mkdir(parents=True, exist_ok=True)
def frame(i):
    """A frame's file. Where a rest drifts out and back the same way (metro.py) its second half is the first half backwards and is not rendered."""
    p = src / f"{cut}-{i:03d}.png"; r = i % (LOOP + MOVE); return p if p.exists() or not LOOP / 2 < r < LOOP else src / f"{cut}-{i - 2 * r + LOOP:03d}.png"
total = n * LOOP + (n - 1) * MOVE; gone = [i for i in range(total) if not frame(i).exists()]
part = sys.argv[3].endswith("p")  # "9p": only some stages were rendered again, cut those
if gone and not part: sys.exit(f"{len(gone)} frames missing: {gone[:20]}")
def clip(name, ids):
    if part and any(not frame(i).exists() for i in ids): return
    one(name, ids, dst, "trunc(iw/2)*2:trunc(ih/2)*2", crf); one(name, ids, dst / "s", "960:-2" if cut == "w" else "540:-2", "30")  # s/ is the light cut, played first and on slow connections
def one(name, ids, dst, size, crf):
    lst = src / "list.txt"; lst.write_text("".join(f"file '{frame(i).name}'\nduration {1 / 24}\n" for i in ids))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-r", "24", "-f", "concat", "-safe", "0", "-i", str(lst), "-vf", f"fps=24,scale={size}:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p", "-frames:v", str(len(ids)), "-c:v", "libx264", "-preset", "slower", "-profile:v", "high", "-level", "4.2", "-refs", "3", "-bf", "2", "-crf", crf, "-tune", "film", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", "-an", str(dst / f"{cut}-{name}.mp4")], check=True)
for i in range(n):
    a = i * (LOOP + MOVE); clip(str(i), range(a, a + LOOP)); part and not frame(a).exists() or Image.open(frame(a)).convert("RGB").save(dst / f"{cut}-{i}.webp", quality=62, method=6)
    if i < n - 1: m = list(range(a + LOOP, a + LOOP + MOVE)); clip(f"{i}-{i + 1}", m); clip(f"{i + 1}-{i}", m[::-1])
print(*(f"{d}: {sum(f.stat().st_size for f in d.glob(cut + '-*.mp4')) / 1e6:.1f} MB" for d in (dst, dst / 's')))

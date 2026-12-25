"""python guard_shrink.py PEOPLE_FOLDER OUT_FOLDER : lighter pictures inside the people files, lighter surface pictures, and the two skies with real clouds (Poly Haven, CC0)."""
import io, json, struct, sys; from pathlib import Path; from PIL import Image
P, W = Path(sys.argv[1]), Path(sys.argv[2])
def glb(src, dst, q):
    b = src.read_bytes(); n = struct.unpack_from("<I", b, 12)[0]; j = json.loads(b[20:20 + n]); o = 20 + n + 8; new = {}
    for i in j["images"]: v = j["bufferViews"][i["bufferView"]]; a = o + v.get("byteOffset", 0); w = io.BytesIO(); Image.open(io.BytesIO(b[a:a + v["byteLength"]])).save(w, "WEBP", quality=q, method=6); new[i["bufferView"]] = w.getvalue()
    out = bytearray()
    for k, v in enumerate(j["bufferViews"]):
        e = v.get("extensions", {}).get("EXT_meshopt_compression", v)
        if e.get("buffer", 0) != 0: continue
        a = o + e.get("byteOffset", 0); d = new.get(k, b[a:a + e["byteLength"]]); out += b"\0" * (-len(out) % 16); e["byteOffset"], e["byteLength"] = len(out), len(d); out += d
    j["buffers"][0]["byteLength"] = len(out); t = json.dumps(j, separators=(",", ":")).encode(); t += b" " * (-len(t) % 4); out += b"\0" * (-len(out) % 4); dst.write_bytes(struct.pack("<4sIII4s", b"glTF", 2, 28 + len(t) + len(out), len(t), b"JSON") + t + struct.pack("<I4s", len(out), b"BIN\0") + out); print(dst.name, len(b), "->", dst.stat().st_size)
for n, q in (("guard", 74), ("reliever", 66), ("walker_m", 66), ("walker_f", 66), ("worker", 66), ("plants", 74)): glb(P / f"{n}.glb", W / f"{n}.glb", q)
import cv2, numpy as np
rows = []
for n, lift in (("kloofendal_48d_partly_cloudy_puresky", 1.), ("kloppenheim_06_puresky", 1.)):
    a = cv2.imread(f"out/sky/{n}-4k.hdr", cv2.IMREAD_UNCHANGED).astype("f")[..., ::-1]; h, w = a.shape[:2]; l = cv2.GaussianBlur(a.sum(-1), (0, 0), 5); s = np.unravel_index(l.argmax(), l.shape)[1] / w; k = np.percentile(a[int(h * .27):h // 2].sum(-1) / 3, 50); u = (np.arange(1600) / 1600 - .5) * .4 + .305
    # The part of the sky the story looks at: 144 degrees wide, 40 degrees high. The sun stays behind the viewer.
    if n.startswith("kloo"): x = u - (.75 - s)
    else: x = s + .537 - u
    x = np.mod(x, 1) * w; y = np.arange(456) / 456; el = (1 - y) * 40; my = np.repeat(((90 - el) / 180 * h)[:, None], 1600, 1).astype("f"); mx = np.repeat(x[None], 456, 0).astype("f"); im = cv2.remap(a, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); rows.append(np.sqrt(np.clip(im / k * .5 / 4, 0, 1)))
Image.fromarray((np.concatenate(rows) * 255 + .5).astype("uint8")).save(W / "clouds-day.webp", quality=74, method=6); print("clouds-day", (W / "clouds-day.webp").stat().st_size)

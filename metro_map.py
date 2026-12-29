"""Real street plan of Osu, Accra, as metres: every building as its tightest rectangle and every road as a line. python metro_map.py osu.json  ->  metro_map.json.gz
Map data © OpenStreetMap contributors, ODbL."""
import gzip, json, math, sys
import numpy as np
LAT, LON = 5.5575, -.1805; KX, KY = 111320 * math.cos(math.radians(LAT)), 110574
xy = lambda g: np.array([((p["lon"] - LON) * KX, (p["lat"] - LAT) * KY) for p in g])
WIDE = dict(primary=13, primary_link=8, secondary=10.5, tertiary=8, unclassified=6.5, residential=6, service=4, footway=2, path=2)
def tight(P):
    """Smallest rectangle round a shape: middle, long side, short side, turn."""
    best = None
    for i in range(len(P) - 1):
        e = P[i + 1] - P[i]
        if np.hypot(*e) < .5: continue
        a = math.atan2(e[1], e[0]); c, s = math.cos(a), math.sin(a); Q = P @ np.array([[c, -s], [s, c]]); lo, hi = Q.min(0), Q.max(0); w = hi - lo
        if best is None or w[0] * w[1] < best[0]: m = (lo + hi) / 2; best = (w[0] * w[1], m[0] * c - m[1] * s, m[0] * s + m[1] * c, w[0], w[1], a)
    return best
def main(src):
    d = json.load(open(src, encoding="utf8"))["elements"]; B, H = [], []
    for e in d:
        if e["type"] != "way": continue
        P = xy(e["geometry"]); t = e["tags"]
        if "building" in t and len(P) > 3:
            x, y = P[:, 0], P[:, 1]; area = abs(np.dot(x[:-1], y[1:]) - np.dot(x[1:], y[:-1])) / 2; q = tight(P)
            if q is None or area < 14: continue
            box, cx, cy, w, h, a = q; k = math.sqrt(area / box); w, h = w * k ** .7, h * k ** .7  # an L shape fills less than its rectangle
            B.append([round(float(v), 2) for v in (cx, cy, w, h, a)])
        elif t.get("highway") in WIDE: H.append([t["highway"], WIDE[t["highway"]], [[round(float(v), 2) for v in p] for p in P], t.get("name", "")])
    json.dump(dict(b=B, r=H), gzip.open("metro_map.json.gz", "wt"), separators=(",", ":")); return B, H
if __name__ == "__main__": B, H = main(sys.argv[1]); print(len(B), len(H))

"""Lighter cars for a page that shows many at once."""
import subprocess as s
s.run("npm i --silent --no-save --prefix /tmp/gt @gltf-transform/cli@4", shell=True, check=True); T = "/tmp/gt/node_modules/.bin/gltf-transform"
for n in ("sedan", "taxi"):
    a, b = f"/tmp/{n}a.glb", f"/tmp/{n}b.glb"; s.run(f"{T} dequantize estate_assets/{n}/{n}.glb {a} && {T} weld {a} {b} && {T} simplify {b} {a} --ratio 0.2 --error 0.006 && {T} quantize {a} {b} --quantize-position 14 --quantize-normal 8 && {T} meshopt {b} out/{n}.glb --level high && {T} inspect out/{n}.glb | grep -iE 'triangles|paint|glass' | cut -c1-170; ls -la out", shell=True, check=True)

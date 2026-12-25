"""Pictures for the round city.  python guard_tex.py mats|skies|rooms|clouds   (materials and skies: Poly Haven, CC0)"""
import json, math, sys, urllib.request
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
what = sys.argv[1]; C = Path("cache/ph"); C.mkdir(parents=True, exist_ok=True); O = Path("out"); O.mkdir(exist_ok=True)


def get(url, name):
    f = C / name
    if not f.exists():
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "asset-client"}), timeout=180) as r: f.write_bytes(r.read())
    return f


files = lambda i: json.loads(get(f"https://api.polyhaven.com/files/{i}", i + ".json").read_text())
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-9, None) ** (1 / 2.4) - .055)
if what == "mats":
    # Same order as the numbers in guard_kit.py. Every colour picture is evened out to middle grey, so the tint on the shape decides the colour.
    L = ["painted_plaster_wall", "worn_plaster_wall", "concrete_wall_006", "clean_asphalt", "concrete_pavers_02", "concrete_pavement_02", "forrest_ground_01", "corrugated_iron_02", "concrete_floor_worn_001", "painted_metal_shutter", "clay_roof_tiles_02", "gravel_floor", "brown_planks_03"]
    N = int(sys.argv[2]) if len(sys.argv) > 2 else 512; col, nr = [], []
    for i in L:
        f = files(i); keys = {k.lower(): k for k in f}; pick = lambda *n: next(f[keys[k]]["1k"]["jpg"]["url"] for k in n if k in keys and "1k" in f[keys[k]])
        c = lin(np.asarray(Image.open(get(pick("diffuse", "diff", "color"), i + "_c.jpg")).convert("RGB").resize((N, N), Image.LANCZOS), float) / 255)
        F = np.fft.fft2(c, axes=(0, 1)); q = np.fft.fftfreq(N) * N; low = np.real(np.fft.ifft2(F * np.exp(-(q[:, None] ** 2 + q[None] ** 2) / 4.5)[..., None], axes=(0, 1)))
        g = c / (np.clip(low, .01, None) * .6 + c.mean((0, 1)) * .4); g = g / g.mean((0, 1)); y = g.mean(-1, keepdims=True); g = y + (g - y) * .45; col.append(np.clip(srgb(np.clip(g * .215, 0, 1)), 0, 1)); n = np.asarray(Image.open(get(pick("nor_gl"), i + "_n.jpg")).convert("RGB").resize((N, N), Image.LANCZOS), float) / 255
        r = np.asarray(Image.open(get(pick("rough"), i + "_r.jpg")).convert("L").resize((N, N), Image.LANCZOS), float) / 255 if "rough" in keys else np.full((N, N), .7); nr.append(np.dstack([n[..., 0], n[..., 1], r])); print(i, "contrast", g.std().round(3), "rough", r.mean().round(2))
    for a, nme, q in ((col, "mat-c", 80 if N < 600 else 72), (nr, "mat-n", 78 if N < 600 else 66)): im = Image.fromarray((np.concatenate(a) * 255 + .5).astype("uint8")); im.save(O / f"{nme}.webp", quality=q, method=6); im.resize((256, 256 * len(L)), Image.LANCZOS).save(O / f"{nme}-s.webp", quality=q, method=6)
if what == "skies":
    import bpy
    out = []
    for i in ("qwantani_dawn_puresky", "qwantani_sunrise_puresky", "qwantani_mid_morning_puresky", "qwantani_late_afternoon_puresky", "qwantani_sunset_puresky", "qwantani_dusk_2_puresky", "qwantani_night_puresky"):
        im = bpy.data.images.load(str(get(files(i)["hdri"]["1k"]["hdr"]["url"], i + ".hdr").resolve())); w, h = im.size; p = np.empty(w * h * 4, "f"); im.pixels.foreach_get(p); a = p.reshape(h, w, 4)[::-1, :, :3].reshape(256, h // 256, 512, w // 512, 3).mean((1, 3)); top = a[:128]
        y, x = divmod(int(top.sum(-1).argmax()), 512); wt = np.sin((np.arange(128) + .5) / 256 * math.pi)[:, None, None]; m = (np.minimum(top, 20) * wt).sum((0, 1)) / wt.sum() / 512; print(i, "sun at turn", round(x / 512, 3), "height", round(90 - (y + .5) / 256 * 180, 1), "mean", m.round(4), "max", a.max().round(1)); a = a / m.mean(); a = np.roll(a, 256 - x, 1); out.append(np.sqrt(np.clip(a, 0, 9) / 9))
    im = Image.fromarray((np.concatenate(out) * 255 + .5).astype("uint8")); im.save(O / "skies.webp", quality=88, method=6)
if what in ("rooms", "clouds"):
    import bpy
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.use_denoising = True; w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); bg, wo = nt.nodes.new("ShaderNodeBackground"), nt.nodes.new("ShaderNodeOutputWorld"); nt.links.new(bg.outputs[0], wo.inputs[0])

    def mat(c, e=0., r=.7):
        m = bpy.data.materials.new("m"); m.use_nodes = True; n = m.node_tree.nodes; n.clear(); b, o = n.new("ShaderNodeBsdfPrincipled"), n.new("ShaderNodeOutputMaterial"); m.node_tree.links.new(b.outputs[0], o.inputs[0]); q = (*[float(lin(np.array(((c >> k) & 255) / 255))) for k in (16, 8, 0)], 1); b.inputs["Base Color"].default_value = q; b.inputs["Roughness"].default_value = r; b.inputs["Emission Color"].default_value = q; b.inputs["Emission Strength"].default_value = e; return m
    def box(m, x, y, z, a, b, c, bev=.01):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z + c / 2)); o = bpy.context.object; o.scale = (a, b, c); o.data.materials.append(m); bpy.ops.object.transform_apply(location=False, rotation=False)
        if bev: q = o.modifiers.new("b", "BEVEL"); q.width = bev; q.segments = 2
        return o
    if what == "rooms":
        # Room 1 wide, 1 high, 1 deep (each scaled by 3 m). The camera stands 1.5 rooms in front; the page projects its rays the same way.
        S = 3.; bg.inputs[1].default_value = .15; bg.inputs[0].default_value = (.5, .6, .8, 1); W = [(0xe8d9bd, 0x8a6a4c), (0xcfd8d6, 0x6d6a66), (0xe6c9a4, 0x9c7a55), (0xe9ece9, 0x9a9b98), (0xb9c9b4, 0x7a5a40), (0xd8d3c8, 0x55565a), (0xe3b98f, 0x7a5a40), (0xf0e8d8, 0xa88660)]; tiles = []
        for i, (wall, floor) in enumerate(W):
            for o in list(bpy.data.objects): bpy.data.objects.remove(o)
            r = np.random.default_rng(i + 4); a, f, wh = mat(wall), mat(floor, 0, .4), mat(0xf2efe8); box(a, 0, S, 0, S, .05, S, 0); box(a, -S / 2, S / 2, 0, .05, S, S, 0); box(a, S / 2, S / 2, 0, .05, S, S, 0); box(f, 0, S / 2, -.05, S, S, .05, 0); box(wh, 0, S / 2, S, S, S, .05, 0); dark, wood, cloth = mat(0x2b2623), mat(0x7b5234, 0, .4), mat([0x7a3b2c, 0x2f4d63, 0x6d7046, 0x9d8a6b][i % 4], 0, .9)
            cool = i in (3, 5); col = 0xeaf3ff if cool else 0xffd7a0; box(mat(col, 14 if cool else 9), 0, S * .5, S - .08, 1.4 if cool else .4, .2 if cool else .4, .06)
            if i in (0, 4, 6):  # sitting room
                box(cloth, -.2, S - .55, 0, 1.9, .8, .42, .08); box(cloth, -.2, S - .2, .3, 1.9, .25, .6, .08); [box(mat(0xd9c39a), -.75 + j * .75, S - .4, .42, .4, .16, .36, .06) for j in range(2)]; box(dark, .3, S - .04, 1.5, .9, .04, .6); box(mat(0xb7c9c0, .4), .3, S - .07, 1.55, .8, .02, .5, 0); box(wood, 1.1, S * .55, 0, .5, .9, .5); box(mat(0xffcf90, 6), 1.15, S * .55, .8, .24, .24, .28)
            if i in (1, 7):  # bedroom and curtains
                box(wood, .3, S - .9, 0, 1.6, 1.7, .35); box(wh, .3, S - .9, .35, 1.55, 1.65, .22, .08); box(cloth, .3, S - 1.2, .5, 1.58, 1.1, .12, .05); box(wood, .3, S - .05, .3, 1.7, .08, .9); [box(cloth, x, .12, 0, .1, .1, S * .94, .04) for x in (-1.45, -1.3, -1.15, 1.15, 1.3, 1.45)]
            if i == 2:  # kitchen
                box(wood, 0, S - .3, 0, S, .6, .9); box(mat(0x4b4b4d, 0, .25), 0, S - .3, .9, S, .62, .05); box(wood, -.6, S - .18, 1.6, 1.6, .34, .8); box(wh, 1.05, S - .35, 0, .7, .65, 1.8)
            if i == 3:  # shop
                for z in (.3, .8, 1.3, 1.8): box(wh, 0, S - .2, z, S * .95, .35, .04); [box(mat(int(q)), -1.3 + j * .22, S - .25, z + .04, .16, .2, r.uniform(.16, .34)) for j, q in enumerate(r.choice([0xb8442a, 0x2c5f8a, 0xd29a2e, 0x3d6b4b, 0xe6e2da, 0x7a3550], 13))]
                box(wood, -.4, 1.1, 0, 1.6, .5, .95)
            if i == 5:  # office
                for x in (-.75, .75): box(wood, x, S - 1., .7, 1.1, .6, .05); box(dark, x, S - .8, .95, .55, .04, .36); box(mat(0xa8cfee, 1.6), x, S - .83, .97, .5, .01, .31, 0); box(dark, x, S - 1.55, 0, .45, .45, .9, .06)
                box(mat(0x8f9498), 1.2, S - .2, 0, .5, .4, 1.9)
            c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); s.collection.objects.link(c); s.camera = c; c.location = (0, -1.5 * S, S / 2); c.rotation_euler = (math.pi / 2, 0, 0); c.data.sensor_width = 36; c.data.lens = 36 * 1.5; s.render.resolution_x = s.render.resolution_y = 256; s.cycles.samples = 128; s.view_settings.view_transform = "Standard"; s.view_settings.exposure = -.6; s.render.filepath = str((O / f"r{i}.png").resolve()); bpy.ops.render.render(write_still=True); tiles.append(Image.open(s.render.filepath).convert("RGB")); Path(s.render.filepath).unlink()
        A = Image.new("RGB", (1024, 512)); [A.paste(t, (i % 4 * 256, i // 4 * 256)) for i, t in enumerate(tiles)]; A.save(O / "rooms.webp", quality=82, method=6)
    else:
        # A sea of cloud seen from above it, all the way round. Red = soft light from the whole sky, green = low sun from the right.
        mode = sys.argv[2]; spp = int(sys.argv[3]); size = int(sys.argv[4]); m = bpy.data.materials.new("cloud"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); v, o = n.new("ShaderNodeVolumePrincipled"), n.new("ShaderNodeOutputMaterial"); l.new(v.outputs[0], o.inputs["Volume"]); v.inputs["Anisotropy"].default_value = .35; v.inputs["Color"].default_value = (1, 1, 1, 1)
        geo = n.new("ShaderNodeNewGeometry"); sep = n.new("ShaderNodeSeparateXYZ"); l.new(geo.outputs["Position"], sep.inputs[0])
        def noise(scale, detail, rough): x = n.new("ShaderNodeTexNoise"); x.inputs["Scale"].default_value = scale; x.inputs["Detail"].default_value = detail; x.inputs["Roughness"].default_value = rough; l.new(geo.outputs["Position"], x.inputs["Vector"]); return x.outputs[0]
        def math_(op, a, b, clamp=False):
            x = n.new("ShaderNodeMath"); x.operation = op; x.use_clamp = clamp
            for k, q in enumerate((a, b)): (l.new(q, x.inputs[k]) if hasattr(q, "links") else setattr(x.inputs[k], "default_value", q))
            return x.outputs[0]
        top = math_("ADD", math_("MULTIPLY", math_("SUBTRACT", noise(.012, 3, .5), .5), 70), math_("MULTIPLY", math_("SUBTRACT", noise(.06, 7, .62), .5), 26)); depth = math_("SUBTRACT", math_("ADD", top, -34), sep.outputs[2]); dens = math_("MULTIPLY", math_("DIVIDE", depth, 3., True), .55); l.new(dens, v.inputs["Density"])
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -45)); q = bpy.context.object; q.scale = (7000, 7000, 70); q.data.materials.append(m); bg.inputs[1].default_value = 1 if mode == "sky" else .0
        if mode == "sun": L = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); L.data.energy = 6; L.data.angle = .03; L.rotation_euler = Vector((-1, 0, -.3)).to_track_quat("-Z", "Y").to_euler(); s.collection.objects.link(L)
        c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); s.collection.objects.link(c); s.camera = c; c.location = (0, 0, 150); c.rotation_euler = (math.pi / 2, 0, 0); c.data.type = "PANO"
        try: c.data.panorama_type = "EQUIRECTANGULAR"
        except Exception: c.data.cycles.panorama_type = "EQUIRECTANGULAR"
        s.cycles.samples = spp; s.cycles.volume_bounces = 12; s.cycles.max_bounces = 14
        for a, b in (("volume_step_rate", 1.), ("volume_max_steps", 256)):
            try: setattr(s.cycles, a, b)
            except Exception as e: print(e)
        s.render.resolution_x, s.render.resolution_y = size, size // 2; s.view_settings.view_transform = "Raw"; s.render.image_settings.file_format = "OPEN_EXR"; s.render.use_border = True; s.render.use_crop_to_border = True; s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = 0, 1, 0, .5; s.render.filepath = str((O / f"cloud-{mode}.exr").resolve()); bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(s.render.filepath); a, b = im.size; p = np.empty(a * b * 4, "f"); im.pixels.foreach_get(p); p = p.reshape(b, a, 4)[::-1, :, 1]; print("cloud", mode, a, b, "mean", p.mean(), "max", p.max()); np.save(O / f"cloud-{mode}.npy", p.astype("float16")); Image.fromarray((np.clip(p / np.percentile(p, 99.5), 0, 1) ** .45 * 255).astype("uint8")).save(O / f"cloud-{mode}.png"); Path(s.render.filepath).unlink()

"""Four furnished rooms seen through a window, drawn so the page can give them depth: the opening fills the picture and the camera stands one room-depth outside."""
import sys
import numpy as np
from kit import *
from PIL import Image
OUT = ROOT / "out"; OUT.mkdir(exist_ok=True); SP = int(sys.argv[1]) if len(sys.argv) > 1 else 96; RANGE = 2.0; tiles = []
def room(i):
    s = reset(); W, D, H = 2.0, 4.0, 2.6; paint = [(.62, .5, .38), (.5, .52, .5), (.66, .58, .48), (.45, .33, .25)][i]; wall = skin(pbr("white_plaster_02", .5, "1k", None, None, .3), paint); white = mat("w", (.78, .76, .72), .6); wood = pbr("wood_floor_deck", .6, "1k", (.8, .62, .48)); tilef = pbr("large_square_pattern_01", .4, "1k", (.9, .86, .8)); dark = mat("dk", (.04, .03, .025), .5)
    box(-W, 0, -.05, W, D, 0, wood if i in (0, 1) else tilef); box(-W, 0, H, W, D, H + .05, white); box(-W - .05, 0, 0, -W, D, H, wall); box(W, 0, 0, W + .05, D, H, wall); box(-W, D, 0, W, D + .05, H, wall if i != 3 else pbr("wood_plank_wall", .6, "1k", (.7, .5, .35)))
    for q in ((-W, D - .03, 0, W, D, .1), (-W, 0, 0, -W + .02, D, .1), (W - .02, 0, 0, W, D, .1), (-W, D - .06, H - .09, W, D, H), (-W, 0, H - .09, -W + .06, D, H), (W - .06, 0, H - .09, W, D, H)): box(*q, white)
    # Sheer curtains gathered at both sides.
    v, f = [], []; cloth = mat("cl", (.8, .74, .64), .9, 0, Transmission_Weight=.25)
    for a, b in ((-W + .02, -W + (.55 if i % 2 else .8)), (W - (.8 if i % 2 else .5), W - .02)):
        j = len(v); n = 60; v += [(a + (b - a) * k / n, .2 + .05 * math.sin(k * 1.35) + .015 * math.sin(k * 3.1), z) for k in range(n + 1) for z in (.03, H - .1)]; f += [(j + k * 2, j + k * 2 + 2, j + k * 2 + 3, j + k * 2 + 1) for k in range(n)]
    mesh("curtain", v, f, cloth, 60); box(-W, .16, H - .1, W, .26, H - .06, dark)
    art = [("painted", (.1, .18, .24)), ("x", (.45, .16, .06)), ("y", (.2, .24, .1)), ("z", (.5, .4, .2))][i][1]
    if i == 0:  # Living room
        put(asset("sofa_02"), (.1, D - .75, 0), 0, .95); put(asset("modern_coffee_table_01"), (.1, D - 2, 0), 0, 1); put(asset("modern_arm_chair_01"), (-1.35, D - 1.9, 0), 60, 1); put(asset("potted_plant_04"), (1.55, D - .5, 0), 0, 2.2); box(-.9, D - .05, 1.35, .3, D - .02, 2.1, dark); box(-.84, D - .06, 1.41, .24, D - .045, 2.04, mat("art", art, .6)); box(.5, D - .05, 1.45, 1.1, D - .02, 2.05, dark); box(.55, D - .06, 1.5, 1.05, D - .045, 2, mat("art2", (.55, .4, .22), .6)); box(-1.3, D - 2.9, .002, 1.4, D - .9, .015, mat("rug", (.35, .1, .06), .95))
    if i == 1:  # Bedroom
        sh = mat("sheet", (.75, .73, .7), .85); box(-.95, D - 2.1, .12, .95, D - .1, .38, dark); box(-.92, D - 2.08, .38, .92, D - .15, .6, sh); box(-.96, D - 2.12, .5, .96, D - .95, .66, mat("throw", (.12, .2, .28), .9)); box(-1.1, D - .12, .1, 1.1, D - .03, 1.25, mat("head", (.3, .2, .14), .8))
        for x in (-.48, .48): box(x - .38, D - .55, .6, x + .38, D - .2, .78, sh)
        for x in (-1.5, 1.5): box(x - .24, D - .5, 0, x + .24, D - .08, .5, wood); lathe("shade", [(.1, .75), (.16, .75), (.12, 1.0), (.1, 1.0)], mat("sh", (0, 0, 0), .5, 0, Emission_Color=(1, .68, .36, 1), Emission_Strength=9), 32).location = (x, D - .3, 0)
        box(-.6, D - .05, 1.55, .6, D - .02, 2.2, mat("art", art, .6))
    if i == 2:  # Dining
        put(asset("dining_table"), (0, D - 1.7, 0), 90, 1); [put(asset("dining_chair_02"), (x, D - 1.7 + y, 0), r_, 1) for x, y, r_ in ((-.55, .75, 180), (.55, .75, 180), (-.55, -.75, 0), (.55, -.75, 0))]; box(-1.6, D - .4, 0, 1.6, D - .02, .85, mat("cab", (.5, .42, .32), .5)); box(-1.7, D - .3, 1.5, -.3, D - .02, 2.2, mat("cab2", (.55, .47, .36), .5)); box(.4, D - .05, 1.3, 1.5, D - .02, 2.1, mat("art", art, .6)); lathe("pend", [(.04, 1.75), (.24, 1.62), (.23, 1.6), (.03, 1.73)], dark, 48).location = (0, D - 1.7, .1); lathe("bulb", [(0, 1.66), (.07, 1.68), (0, 1.75)], mat("b", (0, 0, 0), .5, 0, Emission_Color=(1, .7, .4, 1), Emission_Strength=30), 24).location = (0, D - 1.7, 0)
    if i == 3:  # Study with shelves
        put(asset("mid_century_lounge_chair"), (-1.1, D - 1.7, 0), 40, 1); put(asset("potted_plant_01"), (-1.5, D - .5, 0), 0, 1.4)
        for z in (.4, .85, 1.3, 1.75, 2.2): box(-.6, D - .34, z, 1.7, D - .02, z + .035, dark)
        import random; q = random.Random(4)
        for z in (.435, .885, 1.335, 1.785):
            x = -.55
            while x < 1.55: w = q.uniform(.025, .06); box(x, D - .28, z, x + w, D - .06, z + q.uniform(.2, .33), mat("bk", (q.uniform(.1, .5), q.uniform(.06, .3), q.uniform(.05, .25)), .8)); x += w + (.14 if q.random() < .12 else .004)
        box(.2, D - 2, .7, 1.7, D - 1.3, .75, wood); [box(x, y, 0, x + .05, y + .05, .7, dark) for x in (.22, 1.63) for y in (D - 1.98, D - 1.37)]
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.12, .17, .32, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .5
    for x in (-1, 1): lamp((x, 2.4, H - .02), (x, 2.4, 0), .5, 34, (1, .7, .42)); lamp((x, 3.5, H - .02), (x, 3.9, 0), .25, 16, (1, .66, .36))
    cam = camera(36, 8); cam.data.dof.use_dof = False; look(cam, (0, -4, 1.3), (0, 4, 1.3)); s.render.resolution_x, s.render.resolution_y = 768, 500; s.cycles.samples = SP; s.view_settings.view_transform = "Raw"; s.render.image_settings.file_format = "OPEN_EXR"; p = OUT / f"r{i}.exr"; s.render.filepath = str(p); bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(str(p)); im.colorspace_settings.name = "Non-Color"; a = np.empty(len(im.pixels), "f"); im.pixels.foreach_get(a); a = a.reshape(500, 768, -1)[::-1, :, :3]; p.unlink(); print("ROOM", i, a.mean(), np.percentile(a, 95), flush=True); return a
for i in range(4):
    a = room(i); x = np.clip(a / RANGE, 0, 1); e = np.where(x < .0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - .055); tiles.append(Image.fromarray((e * 255 + .5).astype("u1")).resize((512, 512), 1))
im = Image.new("RGB", (1024, 1024)); [im.paste(t, (i % 2 * 512, i // 2 * 512)) for i, t in enumerate(tiles)]; im.save(OUT / "rooms.png"); sys.stdout.flush(); os._exit(0)

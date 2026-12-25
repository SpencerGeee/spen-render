import sys; sys.argv = ["x", "--job", "none"]
src = open("estate_world.py").read(); src = src[:src.index("J, S, PX = A_.job")]; exec(src)
print("ENGINE", sc.render.engine, bpy.app.version_string)
_, _, G, *_ = scene(0, with_town=False); G.data.update()
uv = np.empty(len(G.data.loops) * 2, "f"); G.data.uv_layers["plan"].data.foreach_get("uv", uv); print("UV", uv.min(), uv.max(), [m.name for m in G.data.materials], "hide", G.hide_render, G.visible_get(), "sel")
im = bpy.data.images.new("t", 256, 256, float_buffer=True); print("float", im.is_float, im.has_data)
print("before", im.pixels[0:4])

def t_(tag, f):
    im = f(G, "plan", 256, 256, 16, tag); print("TRY", tag, "mean", arr(im).mean((0, 1)), "data", im.has_data, flush=True)
t_("asis", bake)
i_ = src.index("def bake("); b_ = src[i_:src.index("def arr(", i_)]
exec(b_.replace('; im.colorspace_settings.name = "Non-Color" if im.is_float else "sRGB"', "").replace("def bake(", "def bake2(")); t_("nocolorspace", bake2)
exec(b_.replace("c.use_adaptive_sampling = True; c.adaptive_threshold = .015; ", "").replace("def bake(", "def bake3(")); t_("noadaptline", bake3)
open("out/x.txt", "w").write("x"); sys.stdout.flush(); os._exit(0)

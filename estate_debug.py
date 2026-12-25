import sys; sys.argv = ["x", "--job", "none"]
src = open("estate_world.py").read(); src = src[:src.index("J, S, PX = A_.job")]; exec(src)
print("ENGINE", sc.render.engine, bpy.app.version_string)
_, _, G, *_ = scene(0, with_town=False); G.data.update()
uv = np.empty(len(G.data.loops) * 2, "f"); G.data.uv_layers["plan"].data.foreach_get("uv", uv); print("UV", uv.min(), uv.max(), [m.name for m in G.data.materials], "hide", G.hide_render, G.visible_get(), "sel")
im = bpy.data.images.new("t", 256, 256, float_buffer=True); print("float", im.is_float, im.has_data)
print("before", im.pixels[0:4])
def go(tag, **k):
    import time
    im = bpy.data.images.new(tag, 256, 256, float_buffer=True); im.generated_color = (.2, 0, 0, 1); m = G.data.materials[0]; t = m.node_tree.nodes.get("BAKE") or m.node_tree.nodes.new("ShaderNodeTexImage"); t.name = "BAKE"; t.image = im; m.node_tree.nodes.active = t
    bpy.ops.object.select_all(action="DESELECT"); G.select_set(True); bpy.context.view_layer.objects.active = G; G.data.uv_layers.active = G.data.uv_layers["plan"]; sc.cycles.samples = 16; t0 = time.time(); r_ = bpy.ops.object.bake(**k); a = arr(im); print("TRY", tag, r_, f"{time.time() - t0:.1f}s", "mean", a.mean((0, 1)), "active", m.node_tree.nodes.active.name, flush=True)
go("asis", type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT", "COLOR"}, margin=3, use_clear=True)
go("noclear", type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT", "COLOR"}, margin=3)
go("emit", type="EMIT"); go("combined", type="COMBINED"); go("color", type="DIFFUSE", pass_filter={"COLOR"})
sc.cycles.use_adaptive_sampling = False; go("noadapt", type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT", "COLOR"})
G.data.materials.clear(); m = bpy.data.materials.new("plain"); m.use_nodes = True; G.data.materials.append(m); go("plainmat", type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT", "COLOR"})
open("out/x.txt", "w").write("x"); sys.stdout.flush(); os._exit(0)

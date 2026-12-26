"""Stacks all finished layers like in the game, looks for holes where they meet and takes pictures. Run it after building the layers.

    python stack_layers.py FOLDER [--fast]       FOLDER has the .blend of every layer, such as CoralReef.blend. --fast skips the pictures.

Makes stack.png (all of it from the side), join_1.png and so on (the view through each join) and stack.json. "holes" is the share of the view
at a join where a player looks past both layers into nothing. It counts only the rows near the join.
"""
import json, math, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); BLENDER = os.environ.get("BLENDER", r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")

if __name__ == "__main__" and "--inside" not in sys.argv:
    out = os.path.abspath(sys.argv[1]); log = os.path.join(out, "stack.log")
    with open(log, "w", encoding="utf-8", errors="replace") as f: code = subprocess.call([BLENDER, "--background", "--factory-startup", "--python-exit-code", "1", "--python", os.path.abspath(__file__), "--", "--inside", out, "fast" if "--fast" in sys.argv else "all"], stdout=f, stderr=subprocess.STDOUT)
    if code: print(open(log, encoding="utf-8", errors="replace").read()[-3000:]); sys.exit(1)
    os.remove(log); print(open(os.path.join(out, "stack.json"), encoding="utf-8").read())
elif __name__ == "__main__":
    import bpy
    from mathutils import Vector, Matrix
    out, mode = sys.argv[sys.argv.index("--inside") + 1:][:2]; specs = json.load(open(os.path.join(HERE, "..", "maps", "layers", "layers.json"), encoding="utf-8"))["layers"]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene; lin = lambda h: tuple((int(h[i:i+2], 16) / 255) ** 2.2 for i in (1, 3, 5)); y = 0; tops, fogs, result = [], [], dict(layers=[], joins=[])
    for s in specs:
        path = os.path.join(out, s["key"] + ".blend"); tops.append(y); H = round(s["height"] / s["scale"] / 4) * 4 * s["scale"]
        if os.path.exists(path):
            with bpy.data.libraries.load(path) as (src, dst): dst.collections = [c for c in src.collections if c.startswith("Preview")]
            for c in dst.collections: sc.collection.children.link(c)
            bpy.context.view_layer.update()                                                             # loaded objects have no matrix_world before this
            placed = {o.name: o.matrix_world.copy() for c in dst.collections for o in c.objects}
            for c in dst.collections: sc.collection.children.unlink(c)
            for c in dst.collections:
                for o in list(c.objects):
                    if o.type != "MESH" or o.name.split(".")[0].split("_")[0] in ("Bobber", "Line"): continue
                    sc.collection.objects.link(o); o.parent = None; o.matrix_world = Matrix.Translation((0, 0, y)) @ Matrix.Scale(s["scale"], 4) @ placed[o.name]
                    for slot in o.material_slots:
                        m = slot.material
                        if m and m.use_nodes and m.name not in fogs: m["layer"] = s["key"]; fogs.append(m.name)
            for n in ("Bobber", "Line"):
                for o in [o for o in bpy.data.objects if o.name.startswith(n)]: bpy.data.objects.remove(o)
        else: result.setdefault("missing", []).append(s["key"])
        result["layers"].append(dict(name=s["name"], top=y, bottom=y - H)); y -= H
    tops.append(y); bpy.context.view_layer.update(); deps = bpy.context.evaluated_depsgraph_get()
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_end = 20000
    for i in range(1, len(specs)):
        a, b = specs[i - 1], specs[i]; lens = b["camera"]; z = tops[i]; miss = seen = 0
        for up in (-.5, -.2, 0, .2, .5):
            eye = Vector((0, -lens, z + up * a["top"]))
            for h in range(-52, 53, 2):
                for v in range(-34, 35, 2):
                    d = Vector((math.tan(math.radians(h)), 1, math.tan(math.radians(v)))).normalized(); reach = (b["top"] / 2 + lens * .7) / max(.25, d.y); at = eye + d * reach
                    if abs(at.z - z) > .16 * b["top"]: continue                                    # only what's near the join
                    seen += 1; hit = sc.ray_cast(deps, eye, d, distance=6000); miss += not hit[0]
        result["joins"].append(dict(between=f'{a["name"]} / {b["name"]}', opening=b["top"], holes=round(miss / max(seen, 1), 3)))
    if mode != "fast":
        sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 16; sc.view_settings.view_transform = "Standard"; w = bpy.data.worlds.new("W"); w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); sc.world = w
        sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")); sun.data.energy = 2.1; sun.data.use_shadow = False; sun.rotation_euler = Vector((.3, -.45, -1)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(sun)
        def look(s, fog, far):
            for n in fogs:
                m = bpy.data.materials[n]; own = next(x for x in specs if x["key"] == m["layer"])
                for node in m.node_tree.nodes:
                    if node.type == "MATH" and node.operation == "MULTIPLY" and not node.inputs[1].is_linked: node.inputs[1].default_value = -fog / far
                    if node.type == "MATH" and node.operation == "SUBTRACT" and not node.inputs[1].is_linked: node.inputs[1].default_value = s["camera"] + 22 * s["scale"]
                    if node.type == "EMISSION": node.inputs[0].default_value = (*lin(s["water"][0]), 1)
        def shoot(file, eye, at, fov, size):
            cam.location = eye; cam.rotation_euler = (Vector(at) - Vector(eye)).to_track_quat("-Z", "Y").to_euler(); cam.data.sensor_fit = "VERTICAL"; cam.data.angle = math.radians(fov); sc.render.resolution_x, sc.render.resolution_y = size; sc.render.filepath = os.path.join(out, file); bpy.ops.render.render(write_still=True)
        bg.inputs[1].default_value = .9
        for i in range(1, len(specs)):
            s = specs[i]; look(s, 1, 1.25 * s["width"]); bg.inputs[0].default_value = (*lin(s["water"][0]), 1); shoot(f"join_{i}.png", (0, -s["camera"], tops[i] + 4), (0, 0, tops[i] - 2), 70, (960, 540))
        look(specs[0], 0, 1e9); bg.inputs[0].default_value = (.25, .4, .5, 1); cam.data.type = "ORTHO"; cam.data.ortho_scale = -y * 1.03; sc.render.resolution_x, sc.render.resolution_y = 520, 2400
        cam.location = (0, -3000, y / 2); cam.rotation_euler = (math.pi / 2, 0, 0); cam.data.sensor_fit = "VERTICAL"; sc.render.filepath = os.path.join(out, "stack.png"); bpy.ops.render.render(write_still=True)
    json.dump(result, open(os.path.join(out, "stack.json"), "w"), indent=1)

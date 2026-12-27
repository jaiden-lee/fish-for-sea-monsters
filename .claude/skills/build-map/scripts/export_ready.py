"""Makes files that only need importing: every underwater layer complete, at its real size and in its place in the stack.

    python export_ready.py --out FOLDER [--only TheVoid,Unknown]       FOLDER is the one with all the layers

Makes Ready/AllLayers.fbx, Ready/<number>_<Key>.fbx for each layer alone, Ready/AllLayers.blend and Ready/ready.json.
In a layer, still parts are joined into a few big meshes, because that draws faster than hundreds of copies. What should move later is on its own.
Names say what a mesh is: <number>_<Key>-<kind>-<tag>-<count>, such as 4_MidnightZone-Glow_86F0FF-LayerPulse-2. studio_finish_layers.luau reads them.
FBX can't hold glow or see-through parts. Glow is a bright color until that script runs, which also adds the light rays from ready.json.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); BLENDER = os.environ.get("BLENDER", r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")
TOP = (700, -250, 0)                 # where the top of the stack goes in Studio: under Beacon Falls. In Blender it's turned half around, see TURN
BAND, PLANTS, MAX = 4500, 14, 19000   # triangles in one joined mesh, how many plants per layer may move, and Roblox's limit of 20,000 for a mesh

if __name__ == "__main__" and "--inside" not in sys.argv:
    args = sys.argv[1:]; out = os.path.join(os.path.abspath(args[args.index("--out") + 1]), "Ready"); os.makedirs(out, exist_ok=True); log = os.path.join(out, "log.txt")
    with open(log, "w", encoding="utf-8", errors="replace") as f:
        code = subprocess.call([BLENDER, "--background", "--factory-startup", "--python-exit-code", "1", "--python", os.path.abspath(__file__), "--", "--inside", out, args[args.index("--only") + 1] if "--only" in args else "-"], stdout=f, stderr=subprocess.STDOUT)
    if code: print(open(log, encoding="utf-8", errors="replace").read()[-3000:]); sys.exit(1)
    os.remove(log); r = json.load(open(os.path.join(out, "ready.json"), encoding="utf-8")); print(json.dumps({k: {a: b for a, b in v.items() if a not in ("rays", "boxes")} for k, v in r["layers"].items()}, indent=1)); print("problems:", r["problems"])
elif __name__ == "__main__":
    import re
    sys.path.insert(0, os.path.join(HERE, "..", "..", "stud-modeling", "scripts")); from no_flicker import lift
    from collections import defaultdict
    import bpy
    from mathutils import Vector, Matrix
    out, only = sys.argv[sys.argv.index("--inside") + 1:][:2]; folder = os.path.join(HERE, "..", "maps", "layers")
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    specs = json.load(open(os.path.join(folder, "layers.json"), encoding="utf-8"))["layers"]; result = dict(top=TOP, layers={}, problems=[]); y = TOP[1]; made = {}
    TURN = Matrix(((-1, 0, 0), (0, 1, 0), (0, 0, -1)))                                  # Studio's importer turns the whole file half around, so it goes in turned the other way
    CORNERS = [[(1,-1,1),(1,-1,-1),(1,1,-1),(1,1,1)], [(-1,-1,-1),(-1,-1,1),(-1,1,1),(-1,1,-1)], [(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)], [(1,-1,-1),(-1,-1,-1),(-1,1,-1),(1,1,-1)], [(-1,1,1),(1,1,1),(1,1,-1),(-1,1,-1)], [(-1,-1,-1),(1,-1,-1),(1,-1,1),(-1,-1,1)]]
    for number, s in enumerate(specs, 1):
        key, k = s["key"], s["scale"]; H = round(s["height"] / k / 4) * 4 * k; top = y; y -= H
        if only != "-" and key not in only.split(","): continue
        g = {"OUT": out, "HERE": HERE, "__name__": "layer"}
        for path in (os.path.join(HERE, "map_kit.py"), os.path.join(HERE, "layer_kit.py"), os.path.join(folder, re.sub(r"(?<!^)([A-Z])", r"_\1", key).lower() + ".py")):
            with open(path, encoding="utf-8") as f: exec(compile(f.read(), path, "exec"), g)
        layer = g["layer"]; layer.finish(); rays, natives = [], []
        for n in layer.natives: (rays if n["tag"] == "LayerRay" or n["transparency"] > .5 else natives).append(n)
        for n in natives:                                                                                # plain colors go on the same texture
            if n["color"] not in layer.index: layer.palette.append((n["color"], n["color"], "plain")); layer.index[n["color"]] = len(layer.palette) - 1
        if len(layer.palette) > 36: result["problems"].append(f"{key}: {len(layer.palette)} colors, the texture has room for 36")
        # every thing as (faces, middle, tag, what it moves with, glow color)
        things, lifted = [], 0
        for p in layer.placed:
            f = [([p["pos"] + p["rot"] @ v for v in q], st, color) for q, st, color in layer.pieces[p["piece"]]["faces"]]; things.append([f, p["tag"], p["attributes"].get("Together", p["attributes"].get("School")), None])
        for n in natives:
            if n["shape"] == "Cylinder": result["problems"].append(f"{key}: {n['name']} is a cylinder, which isn't supported")
            f = [([n["pos"] + n["rot"] @ Vector(c[i] * n["size"][i] / 2 for i in range(3)) for c in side], [(3, 3), (5, 3), (5, 5), (3, 5)], n["color"]) for side in CORNERS]
            things.append([f, n["tag"], n["attributes"].get("Together", n["attributes"].get("School")), n["color"][1:].upper() if n["material"] == "Neon" else None])
        size = lambda t: max(max(v[i] for q, _, _ in t[0] for v in q) - min(v[i] for q, _, _ in t[0] for v in q) for i in range(3)); mid = lambda t: sum((q[0] + q[2] for q, _, _ in t[0]), Vector()) / (2 * len(t[0]))
        plants = sorted((t for t in things if t[1] in ("LayerSway", "LayerHang") and t[2] is None), key=lambda t: -size(t)); loose = {id(t) for t in plants[:PLANTS]}
        # nothing flickers: one of two faces in the same place is lifted by 0.15 studs. What moves is only compared with what moves along
        along = defaultdict(list)
        for t in things: along[0 if t[1] in (None, "LayerPulse") or t[1] in ("LayerSway", "LayerHang") and id(t) not in loose else (t[1], str(t[2])) if t[2] is not None else id(t)].append(t)
        for ts in along.values():
            where = [(t, i) for t in ts for i in range(len(t[0]))]; t = None
            for n, q in lift([(t[0][i][0], "*" + t[3] if t[3] else t[0][i][2]) for t, i in where], .15 / k).items(): t, i = where[n]; t[0][i] = (q, *t[0][i][1:]); lifted += 1
        groups = defaultdict(list); single = 0
        for t in things:
            tag, glow = t[1], t[3]; small = -mid(t).y / layer.H
            if tag in ("LayerSway", "LayerHang") and id(t) not in loose: tag = None                       # small plants stand still
            if tag is None and not glow: groups[("Scene", "Still", None)].append(t)
            elif tag in (None, "LayerPulse") : groups[("Glow_" + glow if glow else "Scene", tag or "Still", int(small * 3))].append(t)
            elif t[2] is not None: groups[("Glow_" + glow if glow else "Part", tag, "with" + str(t[2]).replace("-", "_").replace(".0", ""))].append(t)
            elif len(t[0]) <= 12: groups[("Glow_" + glow if glow else "Bits", tag, int(small * 4))].append(t)     # embers and pebbles move in a few groups
            else: single += 1; groups[("Glow_" + glow if glow else "Part", tag, "one" + str(single))].append(t)
        every = groups.pop(("Scene", "Still", None)); every.sort(key=lambda t: -mid(t).y)
        for side in ("back", "front"):                                                                   # and top to bottom, so what's behind, above and below the camera isn't drawn
            still = [t for t in every if (mid(t).z > 0) == (side == "front")]; total = sum(2 * len(t[0]) for t in still); parts = max(1, round(total / BAND)); done = 0
            for t in still: groups[("Scene", "Still", (side, min(parts - 1, int(done * parts / total))))].append(t); done += 2 * len(t[0])
        mat = bpy.data.materials.new(key); mat.use_nodes = True; nt = mat.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = layer._texture(); nt.links.new(tex.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .85
        base = Vector((TOP[0], top, TOP[2])); objects, boxes, count = [], {}, defaultdict(int); triangles = 0; T = g["TO_BLENDER"]
        for (kind, tag, which), ts in groups.items():
            faces = [f for t in ts for f in t[0]]; pts = [base + v * k for q, _, _ in faces for v in q]; lo, hi = (Vector(m(p[i] for p in pts) for i in range(3)) for m in (min, max)); c = (lo + hi) / 2
            count[(kind, tag)] += 1; name = f"{number}_{key}-{kind}-{tag}-{which if isinstance(which, str) else count[(kind, tag)]}"
            verts, ids, polys, uvs = [], {}, [], []
            for ti, t in enumerate(ts):
                for q, st, color in t[0]:
                    f = []
                    for v in q:
                        i = (ti, *(round(x, 4) for x in v))
                        if i not in ids: ids[i] = len(verts); verts.append(T @ TURN @ (base + v * k - c))
                        f.append(ids[i])
                    polys.append(f); uvs += [layer._uv(color, *x) for x in st]
            me = bpy.data.meshes.new(name); me.from_pydata(verts, [], polys); uv = me.uv_layers.new(name="UVMap"); uv.data.foreach_set("uv", [x for p in uvs for x in p]); me.materials.append(mat); me.update()
            o = bpy.data.objects.new(name, me); o.location = T @ TURN @ c; bpy.context.scene.collection.objects.link(o); objects.append(o); n = 2 * len(polys); triangles += n
            if n > MAX: result["problems"].append(f"{name}: {n} triangles")
            if max(hi - lo) > 2048: result["problems"].append(f"{name} is bigger than Roblox's 2,048 studs")
            boxes[name] = [[round(x, 2) for x in c], [round(x, 2) for x in hi - lo]]
        made[number, key] = objects
        result["layers"][f"{number}_{key}"] = dict(top=top, bottom=top - H, meshes=len(objects), triangles=triangles, lifted=lifted, colors=len(layer.palette), boxes=boxes,
            rays=[dict(name=n["name"], tag=n["tag"], size=[round(x * k, 3) for x in n["size"]], color=n["color"], clear=n["transparency"], neon=n["material"] == "Neon", together=n["attributes"].get("Together"),
                       at=[round(x, 3) for x in base + n["pos"] * k] + [round(n["rot"][i][j], 5) for i in range(3) for j in range(3)]) for n in rays])
    def save(file, objects):
        for o in bpy.data.objects: o.select_set(False)
        for o in objects: o.select_set(True)
        bpy.context.view_layer.objects.active = objects[0]
        bpy.ops.export_scene.fbx(filepath=os.path.join(out, file), use_selection=True, object_types={"MESH"}, axis_forward="-Z", axis_up="Y", apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", bake_space_transform=True, mesh_smooth_type="FACE", use_triangles=True, path_mode="COPY", embed_textures=True, bake_anim=False)
    for (number, key), objects in made.items(): save(f"{number}_{key}.fbx", objects)
    if only == "-": save("AllLayers.fbx", [o for v in made.values() for o in v])
    json.dump(result, open(os.path.join(out, "ready.json"), "w"), indent=1); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "AllLayers.blend"))

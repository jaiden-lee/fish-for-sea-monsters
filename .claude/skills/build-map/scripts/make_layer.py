"""Builds one underwater layer from maps/layers/<file>.py: meshes, checks, pictures and the .blend. export_ready.py makes the files for Studio. Runs its own hidden Blender.

    python make_layer.py <file> --out FOLDER [--fast] [--only top,middle]

--fast skips the pictures and the .blend. --only makes just these pictures and skips the .blend.
All layers share one FOLDER. Every file starts with the name of its layer, such as CoralReef_top.png and CoralReef_report.json.
Look at every picture, then at "problems", which must be empty.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); BLENDER = os.environ.get("BLENDER", r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")

if __name__ == "__main__" and "--inside" not in sys.argv:
    args = sys.argv[1:]; out = os.path.abspath(args[args.index("--out") + 1]); os.makedirs(out, exist_ok=True); key = args[0].title().replace("_", ""); log = os.path.join(out, key + "_log.txt")
    with open(log, "w", encoding="utf-8", errors="replace") as f:
        code = subprocess.call([BLENDER, "--background", "--factory-startup", "--python-exit-code", "1", "--python", os.path.abspath(__file__), "--", "--inside", args[0], out, "fast" if "--fast" in args else "all", args[args.index("--only") + 1] if "--only" in args else "-"], stdout=f, stderr=subprocess.STDOUT)
    if code: print(open(log, encoding="utf-8", errors="replace").read()[-3000:]); sys.exit(1)
    os.remove(log); r = json.load(open(os.path.join(out, key + "_report.json"), encoding="utf-8")); r.pop("sizes"); r["triangles"] = dict(sorted(r["triangles"].items(), key=lambda i: -i[1])[:12]); print(json.dumps(r))
elif __name__ == "__main__":
    import bpy
    name, out, mode, only = sys.argv[sys.argv.index("--inside") + 1:][:4]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    g = {"OUT": out, "HERE": HERE, "__name__": "layer"}
    for path in (os.path.join(HERE, "map_kit.py"), os.path.join(HERE, "layer_kit.py"), os.path.join(HERE, "..", "maps", "layers", name + ".py")):
        with open(path, encoding="utf-8") as f: exec(compile(f.read(), path, "exec"), g)
    layer = g["layer"]; layer.finish(); layer.meshes(); json.dump(layer.report(), open(os.path.join(out, layer.name + "_report.json"), "w"), indent=1)
    if mode != "fast":
        layer.scene()
        if only == "-":
            bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, layer.name + ".blend"))
        for view in layer.views() + g.get("VIEWS", []):
            if only == "-" or view["file"][:-4] in only.split(","): layer.shoot(**{**view, "file": f"{layer.name}_{view['file']}"})

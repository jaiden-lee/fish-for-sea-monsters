"""Builds one map from its file: meshes, hitboxes, checks, pictures and the two files for Studio. Runs its own hidden Blenders.

    python make_map.py <map_file_name> --out FOLDER [--fast] [--only spawn,aerial]

Reads maps/<map_file_name>.py. The checks with the export, and the pictures, run side by side in 3 Blenders. --fast skips the pictures.
--only makes just the pictures with these names, for trying out colors and light. The checks always run.
Look at every picture, then at "problems" in report.json, which must be empty.
"""
import json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__)); BLENDER = os.environ.get("BLENDER", r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")
PICTURE_JOBS = 2                           # more is slower, because they share one graphics card

if __name__ == "__main__" and "--inside" not in sys.argv:
    args = sys.argv[1:]; out = os.path.abspath(args[args.index("--out") + 1]); os.makedirs(out, exist_ok=True)
    jobs = ["build"] + ([] if "--fast" in args else [f"pictures{i}" for i in range(PICTURE_JOBS)]); runs = []
    for job in jobs:
        log = open(os.path.join(out, job + ".log"), "w+", encoding="utf-8", errors="replace")
        runs.append((job, log, subprocess.Popen([BLENDER, "--background", "--factory-startup", "--python-exit-code", "1", "--python", os.path.abspath(__file__), "--", "--inside", args[0], out, job, args[args.index("--only") + 1] if "--only" in args else ""], stdout=log, stderr=subprocess.STDOUT)))
    failed = False
    for job, log, run in runs:
        if run.wait(): failed = True; log.seek(0); print(f"{job} failed:\n" + log.read()[-3000:])
        log.close()
    if failed: sys.exit(1)
    for job in jobs: os.remove(os.path.join(out, job + ".log"))
    r = json.load(open(os.path.join(out, "report.json"), encoding="utf-8")); r.pop("sizes"); print(json.dumps(r))
elif __name__ == "__main__":
    import bpy; from mathutils import Vector
    name, out, job, only = (sys.argv[sys.argv.index("--inside") + 1:] + [""])[:4]; log, last = {}, time.time()
    def lap(what): global last; log[what] = round(time.time() - last, 1); last = time.time()
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    scratch = os.path.join(out, job); os.makedirs(scratch, exist_ok=True)          # each Blender writes its own texture file
    g = {"OUT": out if job == "build" else scratch, "__name__": "map", "HERE": HERE}
    for path in (os.path.join(HERE, "map_kit.py"), os.path.join(HERE, "water_kit.py"), os.path.join(HERE, "..", "maps", name + ".py")):
        with open(path, encoding="utf-8") as f: exec(compile(f.read(), path, "exec"), g)
    lap("map file"); kit = g["kit"]; kit.finish(); lap("faces"); kit.meshes(); lap("meshes")
    if job == "build":
        report = kit.report(); lap("hitbox test"); kit.scene(); kit.export()
        if g.get("water"): g["water"].export(); report["water"] = {n: {k: [round(x, 3) for x in v] if isinstance(v, Vector) else v for k, v in i.items()} for n, i in g["water"].info.items()}
        lap("export"); report["seconds"] = log
        json.dump(report, open(os.path.join(out, "report.json"), "w"), indent=1)
        bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, kit.name + ".blend"))
        for f in os.listdir(out):                                                 # the .blend and the FBX files hold the water pictures
            if f.startswith(kit.name + "_") and f.endswith(".png"): os.remove(os.path.join(out, f))
    else:
        kit.scene(); kit.out = out
        if g.get("water"): g["water"].preview()
        for view in [v for v in g["VIEWS"] if not only or v["file"][:-4] in only.split(",")][int(job[-1])::PICTURE_JOBS]: kit.shoot(**view)
        for f in os.listdir(scratch): os.remove(os.path.join(scratch, f))       # only its own textures are in here
    os.rmdir(scratch)

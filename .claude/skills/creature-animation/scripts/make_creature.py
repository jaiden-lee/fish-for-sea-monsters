"""Builds one creature from its file: model, rig, swim, checks, pictures and FBX. Runs its own hidden Blender.

    python make_creature.py <Name> [--work FOLDER] [--publish FOLDER] [--fast] [--video]

Reads creatures/<Name>.py. Writes to <work>/<Name>/: <Name>.fbx, <Name>.blend, report.json, and
    model.png   the concept art, with the model's side, front and top under it
    more.png    3/4 view, back view, and next to a 5-stud person
    swim.png    six moments of the loop, from the top, the side and 3/4. Ten moments of the whole loop for a kind with its own `beats`
    swim.mp4    the loop in motion, only with --video
--fast skips the swim pictures. --publish copies the .fbx and .blend there, only if every check passed.
"""
import csv, json, os, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
STUDS = os.path.join(HERE, "..", "..", "stud-modeling", "scripts"); FILES = os.path.join(HERE, "..", "creatures")
BLENDER = os.environ.get("BLENDER", r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")


class Timer:
    def __init__(self): self.last, self.log = time.time(), {}
    def __call__(self, what): now = time.time(); self.log[what] = round(now - self.last, 1); self.last = now


def in_index(name):
    with open(os.path.join(REPO, "docs/concept_art/fish/Creature-index.csv"), encoding="utf-8") as f: return next((r for r in csv.DictReader(f) if r["Name"].replace(" ", "") == name), None)


def inside_blender(name, work, fast):
    import bpy; t = Timer()
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    g = {"OUT": work}
    def load(path):
        with open(path, encoding="utf-8") as f: exec(compile(f.read(), path, "exec"), g)
    load(os.path.join(STUDS, "stud_blocks.py")); load(os.path.join(STUDS, "shapes.py")); load(os.path.join(FILES, name + ".py"))
    m, kind = g["m"], g["KIND"]; assert m.name == name.replace("_", ""), "the StudModel name must match the file"
    row = in_index(name); m.tier = next((t for t in ("Secret", "Forgotten") if row and t + ".png" in row["File"]), "Regular")
    g["tidy"](m); info = m.build(); bad = m.check(); t("model"); m.render(work); t("model pictures")
    r = {}; exec(compile(open(os.path.join(HERE, "sea_rig.py"), encoding="utf-8").read(), "sea_rig.py", "exec"), r)
    if isinstance(kind, str) and kind not in r["KINDS"] or callable(kind): kind = kind(r)       # a creature's own kind: a function that gets the rig tools
    long = isinstance(kind, dict) and kind.get("beats", 2) != 2
    rig = r["SeaRig"](m.name, kind, work); built = rig.build(); rig.swim(); t("rig and swim"); out = rig.export(); t("checks and export")
    if fast is None: rig.scene.render.engine = "BLENDER_EEVEE"; rig.scene.eevee.taa_render_samples = 8      # nicer light for the video
    if not fast: rig.preview(work, views=("top", "side", "three_quarter"), step=2,
        frames=None if fast is None else [i * rig.frames // 10 for i in range(10)] if long else [i * rig.frames // 12 for i in range(6)]); t("swim pictures")
    json.dump({"name": m.name, "kind": rig.kind, "problems": bad + out["problems"], "size in studs": info["size"], "triangles": built["triangles"], "bones": built["bones"],
               "bone names": built["names"], "parts without their own bones": built["unused parts"], "frames": rig.frames, "step": 2, "long": long, "seconds per stage": t.log,
               **{k: v for k, v in out.items() if k not in ("file", "problems")}}, open(os.path.join(work, "report.json"), "w"), indent=1)
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(work, m.name + ".blend"))


def pictures(name, work, fast, video):
    from PIL import Image
    row = in_index(name)
    def strip(names, size=(512, 410)):
        im = Image.new("RGB", (size[0] * len(names), size[1]))
        for i, n in enumerate(names): im.paste(Image.open(os.path.join(work, n + ".png")).convert("RGB").resize(size), (i * size[0], 0))
        return im
    ours = strip(["side", "front", "top"]); art = None
    if row:
        s = Image.open(os.path.join(REPO, "docs/concept_art/fish", row["File"])).convert("RGB"); w, h = s.size; k = int(row["Row"]) - 1
        art = s.crop((0, int(h * (.098 + .299 * k)), w, int(h * (.098 + .299 * (k + 1))))).resize((1536, 306))
    both = Image.new("RGB", (1536, 410 + (306 if art else 0)))
    if art: both.paste(art, (0, 0))
    both.paste(ours, (0, 306 if art else 0)); both.save(os.path.join(work, "model.png"))
    strip(["three_quarter", "back", "scale"]).save(os.path.join(work, "more.png"))
    if fast: return
    views = ["top", "side", "three_quarter"]; have = {v: sorted(f for f in os.listdir(work) if f.startswith(v + "_") and f[len(v) + 1:-4].isdigit()) for v in views}
    long = json.load(open(os.path.join(work, "report.json")))["long"]; k = 10 if long else 6                    # the whole loop, or one beat of the two
    im = Image.new("RGB", (k * 320, 3 * 240)); n = (len(have["top"]) if long else len(have["top"]) // 2) if video else k
    for r, v in enumerate(views):
        for i in range(k): im.paste(Image.open(os.path.join(work, have[v][i * n // k])).convert("RGB").resize((320, 240)), (i * 320, r * 240))
    im.save(os.path.join(work, "swim.png"))
    if video: film(work, views)
    for v in views:
        for f in have[v]: os.remove(os.path.join(work, f))


def film(work, views):
    fps = 30 // json.load(open(os.path.join(work, "report.json")))["step"]
    inputs = [a for v in ("three_quarter", "top", "side") for a in ("-framerate", str(fps), "-stream_loop", "2", "-i", os.path.join(work, v + "_%03d.png"))]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", "hstack=inputs=3", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", os.path.join(work, "swim.mp4")], check=True)


def main():
    a = sys.argv[1:]; name = a[0]; get = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    work = os.path.abspath(os.path.join(get("--work", os.path.join(os.environ.get("TEMP", "."), "creatures")), name)); os.makedirs(work, exist_ok=True); fast, video = "--fast" in a, "--video" in a
    for f in os.listdir(work):
        if f.endswith((".png", ".json", ".fbx", ".mp4", ".blend")): os.remove(os.path.join(work, f))
    build = lambda: subprocess.run([BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "-P", os.path.abspath(__file__), "--", "--inside", name, work, "fast" if fast else "video" if video else "full"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    run = build()
    if "EXCEPTION_ACCESS_VIOLATION" in run.stdout + run.stderr: run = build()      # Blender itself crashed, which is rare: try once more
    if run.returncode or not os.path.exists(os.path.join(work, "report.json")):
        print((run.stdout + run.stderr)[-3500:]); sys.exit("Building " + name + " failed")
    pictures(name, work, fast, video); report = json.load(open(os.path.join(work, "report.json"))); print(json.dumps({**report, "folder": work}, indent=1))
    if "--publish" in a:
        if report["problems"]: sys.exit("Not published: fix the problems first")
        for e in (".fbx", ".blend"): shutil.copy2(os.path.join(work, name + e), os.path.join(get("--publish"), name + e))
        print("published to", get("--publish"))


if "--inside" in sys.argv:
    i = sys.argv.index("--inside"); inside_blender(sys.argv[i + 1], sys.argv[i + 2] + os.sep, {"fast": True, "full": False, "video": None}[sys.argv[i + 3]])
elif __name__ == "__main__": main()

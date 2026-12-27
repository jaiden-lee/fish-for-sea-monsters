"""Builds the 15 fishing rods and their string for Roblox. Runs its own hidden Blender.

    python make_rods.py --out FOLDER [--only Dockside,Surge] [--pictures FOLDER]

Writes to --out:
    AllRods.fbx     every rod, standing in a row. Meshes are named <Rod>-<part>, or <Rod>-<part>_<glow name> for glowing pieces
    RodLine.fbx     the string and bobber on a chain of bones, with the looping RodLineSway inside
    Bobber.fbx      the same bobber alone, for the throw. BobberGlow is its tip, for Neon
    Rods.blend      both
    rods.json       glow colors and pivots for studio_rods.luau, triangles, and problems, which must be empty
--pictures also draws each rod from the side and from 3/4. Delete them when you're done (Kai's rule).
"""
import json, math, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); STUDS = os.path.join(HERE, "..", "scripts", "stud_blocks.py")
BLENDER = os.environ.get("BLENDER", r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")
SPACING = 5                                   # studs between two rods in the row
FPS, SECONDS, LINKS, LENGTH = 30, 4, 7, 2.4    # the sway: one loop, how many bones, and how long the string hangs
BOB_SCALE = .8                                # the bobber on the rod, next to Bobber.fbx
LEAN = 40                                     # degrees the rod leans forward in the hand (BackpackService), so the string hangs straight down there


def box(o, at):
    """The middle and size of a mesh, seen from the grip."""
    pts = [v.co + o.location - at for v in o.data.vertices]; lo, hi = ([f(p[k] for p in pts) for k in range(3)] for f in (min, max))
    return dict(middle=[round((a + b) / 2, 4) for a, b in zip(lo, hi)], size=[round(b - a, 4) for a, b in zip(lo, hi)])


def rod_meshes(g, only, out, pictures):
    import bpy; from mathutils import Vector
    objects, info, problems = [], {}, []
    for n, r in enumerate(g["rods"]()):
        if only and r.name not in only: continue
        used = [c for c in r.colors if any(c in cells.values() for _, _, cells, _, _ in r.grids)]
        m = g["StudModel"](r.name, [(c, r.colors[c], c[0] != "*" and c != "Line") for c in used], out)
        for key, part, cells, scale, frame in r.grids:
            name = f"{r.name}-{key}"
            if name not in m.parts: m.part(name, r.pivots[part])
            m.grid(name, cells, scale, frame)
        built = m.build(); problems += [f"{r.name}: {p}" for p in m.check()]
        if pictures:
            for e in m.objects: e.data.materials[0].use_nodes = True
            m.dummy.hide_render = True; mid = (m.lo + m.hi) / 2; m.scene.render.resolution_x, m.scene.render.resolution_y = 520, 900
            m._shoot(m.scene, os.path.join(pictures, f"{r.name}_side.png"), (1, 0, 0), mid, 8.2); m._shoot(m.scene, os.path.join(pictures, f"{r.name}_quarter.png"), (1, .9, .45), mid, 8.2)
            m.scene.render.resolution_y = 520; m._shoot(m.scene, os.path.join(pictures, f"{r.name}_reel.png"), (1, .55, .3), mid + Vector((0, .3, -1.4)), 2.6)
        first = m.parts[m.objects[0].name.split(".")[0]][0]; shift = m.objects[0].location - first           # build() moved the model, so move it back to the grip
        for o in m.objects: o.location = o.location - shift + Vector((n * SPACING, 0, 0)); objects.append(o)
        info[r.name] = dict(triangles=built["triangles"], size=built["size"], at=n * SPACING, parts={o.name: dict(pivot=[round(x, 4) for x in r.pivots[o.name.split("-")[1].split("_")[0]]], glow=r.colors.get("*" + o.name.split("_")[1]) if "_" in o.name else None, **box(o, Vector((n * SPACING, 0, 0)))) for o in m.objects})
    return objects, info, problems


def inside_out(meshes):
    """Every separate piece of every mesh has to face outward. One flipped piece doesn't show in the volume of the whole mesh."""
    import bmesh
    bad = []
    for o in meshes:
        b = bmesh.new(); b.from_mesh(o.data); left = set(b.faces); n = 0; flip = o.matrix_world.determinant() < 0
        while left:
            piece, todo = set(), [left.pop()]
            while todo:
                f = todo.pop(); piece.add(f)
                for v in f.verts:
                    for h in v.link_faces:
                        if h in left: left.discard(h); todo.append(h)
            mid = next(iter(piece)).verts[0].co.copy()
            volume = sum((f.verts[0].co - mid).dot((f.verts[i].co - mid).cross(f.verts[i + 1].co - mid)) for f in piece for i in range(1, len(f.verts) - 1))
            n += (volume <= 0) != flip
        b.free()
        if n: bad.append(f"{o.name}: {n} pieces are inside out")
    return bad


def string(g):
    """The string leaves the tip a little forward, curves and hangs down with the bobber at its end. The bones follow that curve."""
    import bpy; from mathutils import Vector, Matrix, Quaternion
    lean = math.radians(LEAN); down = Vector((0, math.sin(lean), -math.cos(lean))); out = Vector((0, math.cos(lean), math.sin(lean))); start = Vector((0, .1, g["TIP"]))
    at = lambda t: start + down * (LENGTH * t) + out * (.42 * math.sin(math.pi * min(t, 1)) * (1 - .35 * t))
    name = "RodLine"; m = g["bobber"](name, g["OUT"]); m.build(); bob = m.objects[0]; mat = bob.data.materials[0]; hang = Quaternion((1, 0, 0), lean)      # the bobber hangs straight down in the hand
    end = at(1); verts, faces, uvs, weights = [], [], [], []; RINGS = 14; half = .03
    row, col = divmod([c[0] for c in g["COLORS"]].index("Stem"), 4); uv_line = ((col * 128 + 64) / 512, 1 - (row * 128 + 64) / 512)
    for i in range(RINGS + 1):
        t = i / RINGS; p = at(t); d = (at(min(1, t + .01)) - at(max(0, t - .01))).normalized(); side = Vector((1, 0, 0)); up = side.cross(d)
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): verts.append(p + side * a * half + up * b * half)
        x = t * LINKS; j = min(LINKS - 1, int(x)); f = x - j
        low_w = {j: 1.} if f <= .5 and j == 0 or f >= .5 and j == LINKS - 1 else ({j - 1: .5 - f, j: .5 + f} if f < .5 else {j: 1.5 - f, j + 1: f - .5})
        weights += [low_w] * 4
    for i in range(RINGS):
        for q in range(4): a = i * 4; faces.append((a + q, a + 4 + q, a + 4 + (q + 1) % 4, a + (q + 1) % 4))
    faces += [(0, 1, 2, 3), tuple(RINGS * 4 + q for q in (3, 2, 1, 0))]; uvs = [[uv_line] * 4 for _ in faces]; first = len(verts)
    for v in bob.data.vertices: verts.append(end + hang @ ((v.co - Vector((0, 0, g["BOB_TOP"]))) * BOB_SCALE)); weights.append({LINKS: 1.})
    for p in bob.data.polygons: faces.append(tuple(first + v for v in p.vertices)); uvs.append([tuple(bob.data.uv_layers.active.data[l].uv) for l in p.loop_indices])
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); layer = me.uv_layers.new(name="UVMap")
    for poly, u in zip(me.polygons, uvs):
        for l, x in zip(poly.loop_indices, u): layer.data[l].uv = x
    me.materials.append(mat); me.update(); sc = bpy.data.scenes.new("RodLineSway"); sc.render.fps = FPS; mesh = bpy.data.objects.new(name, me); sc.collection.objects.link(mesh)
    arm = bpy.data.armatures.new("RodLineBones"); rig = bpy.data.objects.new("RodLineBones", arm); sc.collection.objects.link(rig); win = bpy.context.window_manager.windows[0]; win.scene = sc; sc.view_layers[0].objects.active = rig
    names = ["Root"] + [f"Line{i + 1}" for i in range(LINKS)] + ["Bobber"]
    bpy.ops.object.mode_set(mode="EDIT")
    for i, b in enumerate(names):
        e = arm.edit_bones.new(b)
        if i == 0: e.head, e.tail = (0, 0, 0), (0, 0, 1)
        elif i <= LINKS: e.head, e.tail = at((i - 1) / LINKS), at(i / LINKS)
        else: e.head, e.tail = end, end + down * .6
        e.roll = 0; e.align_roll(Vector((1, 0, 0)))
        if i: e.parent = arm.edit_bones[names[i - 1]]
        e.use_deform = i > 0
    bpy.ops.object.mode_set(mode="OBJECT")
    for i, b in enumerate(names):
        group = mesh.vertex_groups.new(name=b)
        for v, w in enumerate(weights):
            if i and w.get(i - 1, 0) > 0: group.add([v], w[i - 1], "REPLACE")
    mesh.parent = rig; mesh.modifiers.new("Bones", "ARMATURE").object = rig; frames = FPS * SECONDS; sc.frame_start, sc.frame_end = 0, frames
    # A slow wave runs down the string. Every link moves later and wider than the one above, and the bobber hangs behind.
    for f in range(frames + 1):
        a = math.tau * f / frames
        for i, b in enumerate(names):
            pb = rig.pose.bones[b]; pb.rotation_mode = "QUATERNION"
            if i == 0: q = Quaternion()
            else:
                late = .42 * i; s = 1. + .42 * i; fore = s * (math.sin(a - late) + .35 * math.sin(2 * a - late * 1.6)); aside = s * .7 * math.sin(a - late + 1.9)
                if b == "Bobber": fore, aside = fore * -1.2, aside * -1.2
                rest = pb.bone.matrix_local.to_quaternion(); q = rest.inverted() @ (Quaternion((1, 0, 0), math.radians(fore)) @ Quaternion(down.cross(Vector((1, 0, 0))), math.radians(aside))) @ rest
            pb.rotation_quaternion = q; pb.keyframe_insert("rotation_quaternion", frame=f)
    return sc, rig, mesh, at


def inside(out, only, pictures):
    import bpy; from mathutils import Matrix, Vector
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    g = {"OUT": out + os.sep}
    for path in (STUDS, os.path.join(HERE, "rods.py"), os.path.join(HERE, "bobber.py")):
        with open(path, encoding="utf-8") as f: exec(compile(f.read(), path, "exec"), g)
    objects, info, problems = rod_meshes(g, only, out + os.sep, pictures); win = bpy.context.window_manager.windows[0]
    sc = bpy.data.scenes.new("AllRods"); win.scene = sc
    for o in objects: o.parent = None; [c.objects.unlink(o) for c in list(o.users_collection)]; sc.collection.objects.link(o); o.select_set(True)
    sc.view_layers[0].objects.active = objects[0]; common = dict(use_selection=True, axis_forward="-Z", axis_up="Y", apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", mesh_smooth_type="FACE", use_triangles=True, path_mode="COPY", embed_textures=True, add_leaf_bones=False)
    bpy.ops.export_scene.fbx(filepath=os.path.join(out, "AllRods.fbx"), object_types={"MESH"}, bake_space_transform=True, bake_anim=False, **common)
    line, rig, mesh, at = string(g); line.view_layers[0].update()
    for o in line.objects: o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(out, "RodLine.fbx"), object_types={"ARMATURE", "MESH"}, bake_space_transform=False, use_mesh_modifiers=False, use_armature_deform_only=False, bake_anim=True, bake_anim_use_all_bones=True,
        bake_anim_use_nla_strips=False, bake_anim_use_all_actions=False, bake_anim_force_startend_keying=True, bake_anim_step=1, bake_anim_simplify_factor=0, **common)
    float_ = g["bobber"]("Bobber", out + os.sep, glow=True); float_.build(); problems += float_.check(); win.scene = float_.scene      # the same bobber without string, for the throw
    float_.objects[0].parent.name = "BobberRoot"; float_.objects[0].name = "Bobber"
    for o in float_.objects: o.parent = None; o.location = (0, 0, 0)
    for o in float_.scene.objects: o.select_set(o in float_.objects)
    float_.scene.view_layers[0].objects.active = float_.objects[0]; float_.scene.view_layers[0].update()
    bpy.ops.export_scene.fbx(filepath=os.path.join(out, "Bobber.fbx"), object_types={"MESH"}, bake_space_transform=True, bake_anim=False, **common)
    # Roblox shows only the front of a face, so check the files the way they come in.
    for file in ("AllRods", "RodLine", "Bobber"):
        old = set(bpy.data.objects); check = bpy.data.scenes.new("Check"); win.scene = check; bpy.ops.import_scene.fbx(filepath=os.path.join(out, file + ".fbx")); check.view_layers[0].update()
        new = [o for o in bpy.data.objects if o not in old]; problems += inside_out([o for o in new if o.type == "MESH"])
        for o in new: bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.scenes.remove(check)
    win.scene = line; pose = lambda f: (line.frame_set(f), [v.co.copy() for v in mesh.evaluated_get(line.view_layers[0].depsgraph).to_mesh().vertices])[1]
    a, b = pose(0), pose(FPS * SECONDS); jump = max((x - y).length for x, y in zip(a, b)); reach = max((x - y).length for f in range(0, 120, 12) for x, y in zip(a, pose(f)))
    if jump > .001: problems.append("the sway jumps where it starts over")
    lo = [min(v.co[k] for v in mesh.data.vertices) for k in range(3)]; hi = [max(v.co[k] for v in mesh.data.vertices) for k in range(3)]
    boxes = {o.name: box(o, Vector()) for o in float_.objects}; result = dict(rods=info, bobber=boxes, line=dict(triangles=2 * len(mesh.data.polygons), low=lo, high=hi, farthest_move=round(reach, 2)), problems=problems); json.dump(result, open(os.path.join(out, "rods.json"), "w"), indent=1)
    if pictures:
        src = next(s for s in bpy.data.scenes if s.camera and s.name != "RodLine"); line.world = src.world; line.view_settings.view_transform = "Standard"; line.render.engine = src.render.engine; line.collection.objects.link(src.camera); line.collection.objects.link(next(o for o in src.objects if o.type == "LIGHT")); line.camera = src.camera
        body = [o for o in objects if o.name.startswith(objects[0].name.split("-")[0])]
        for o in body: line.collection.objects.link(o); o.location.x -= info[body[0].name.split("-")[0]]["at"]
        line.render.resolution_x, line.render.resolution_y = 450, 450; cam = line.camera; cam.data.ortho_scale = 7.5; tilt = Matrix.Rotation(math.radians(-LEAN), 4, "X"); d = tilt.inverted().to_3x3()
        cam.matrix_world = tilt.inverted() @ (Matrix.Translation((30, 2.4, 2.6)) @ Vector((-1, 0, 0)).to_track_quat("-Z", "Y").to_matrix().to_4x4()); cam.data.clip_end = 100
        for i in range(8): line.frame_set(i * 15); line.render.filepath = os.path.join(pictures, f"sway_{i}.png"); bpy.ops.render.render(write_still=True, scene=line.name)
        line.frame_set(0)
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "Rods.blend"))


if "--inside" in sys.argv:
    o, n, p = sys.argv[sys.argv.index("--inside") + 1:][:3]; inside(o, n.split(",") if n != "-" else None, p if p != "-" else None)
elif __name__ == "__main__":
    a = sys.argv[1:]; get = lambda k: a[a.index(k) + 1] if k in a else None; out = os.path.abspath(get("--out")); os.makedirs(out, exist_ok=True); pics = get("--pictures")
    if pics: pics = os.path.abspath(pics); os.makedirs(pics, exist_ok=True)
    run = subprocess.run([BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "-P", os.path.abspath(__file__), "--", "--inside", out, get("--only") or "-", pics or "-"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if run.returncode: print((run.stdout + run.stderr)[-3000:]); sys.exit("failed")
    r = json.load(open(os.path.join(out, "rods.json"))); print({k: v["triangles"] for k, v in r["rods"].items()}, r["line"], "problems:", r["problems"])

"""Builds the 20 anchor stations for Roblox. Runs its own hidden Blender.

    python make_stations.py --out FOLDER [--only Dockside,Bamboo] [--pictures FOLDER]

Writes to --out:
    AnchorStations.fbx   every station in a row, with one texture for all. Meshes are named <Station>-<Part>, and <Station>-<Part>_Glow for Neon
    AnchorStations.blend the same
    stations.txt         where every mesh goes, pivots, glow colors and spins, for studio_stations.luau
    stations.json        the same, with triangles. "problems" must be empty
--pictures draws each station the way the training camera sees it. Delete them when you're done (Kai's rule).

Coordinates are the ones of StandSpot in a TrainingSpot in Studio: the player stands at 0, 0, 0 and looks at -Z, up is +Y,
the deck is at -3 and the black hole is at 1, -9. The designs are in stations.py.
"""
import json, math, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BLENDER = os.environ.get("BLENDER", r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")
SPACING, LIMIT = 40, 1200
SIZE, SHEET = 1024, 64          # the texture, and the square of one color in it
STUDLESS = .75                  # faces thinner than this get no stud


class Station:
    def __init__(self, name):
        from mathutils import Matrix
        self.name, self.parts, self.pivots, self.spins, self.glows, self.solids = name, {}, {}, {}, {}, []; self.here = Matrix.Identity(4)

    def frame(self, at, rot=(0, 0, 0), f=None):
        from mathutils import Matrix, Euler, Vector
        return (f or self.here) @ Matrix.Translation(Vector(at)) @ Euler([math.radians(a) for a in rot], "XYZ").to_matrix().to_4x4()

    def add(self, part, color, frame, faces):
        """faces: (corners, has a stud). Turns the whole piece the right way out by itself."""
        from mathutils import Vector
        glow = color[0] == "*"; key = part + "_Glow" if glow else part; color = color.lstrip("*")
        if glow: assert self.glows.setdefault(key, color) == color, f"{self.name} {key} has two glow colors"
        faces = [([frame @ Vector(p) for p in c], s) for c, s in faces]; m = faces[0][0][0]
        volume = sum((c[0] - m).dot((c[i] - m).cross(c[i + 1] - m)) for c, _ in faces for i in range(1, len(c) - 1))
        assert abs(volume) > 1e-6, f"{self.name} {part}: a flat piece"
        faces = [(c if volume > 0 else c[::-1], s and not glow, color) for c, s in faces]; me = len(self.solids); planes = []
        for c, _, _ in faces: k = (c[1] - c[0]).cross(c[2] - c[1]).normalized(); planes.append((k, k.dot(c[0])))
        convex = all(k.dot(p) <= d + 1e-3 for k, d in planes for c, _, _ in faces for p in c); self.solids.append((part, planes if convex else None))
        self.parts.setdefault(key, []).extend((*f, me) for f in faces)

    def trim(self):
        """Leaves out faces that sit completely inside another piece of the same part, because nobody sees them."""
        for key, faces in self.parts.items():
            part = key.split("_")[0]; others = [(i, p) for i, (q, p) in enumerate(self.solids) if p and q == part]
            self.parts[key] = [f for f in faces if not any(i != f[3] and all(k.dot(v) <= d - .004 for k, d in p for v in f[0]) for i, p in others)]

    def box(self, part, color, at, size, rot=(0, 0, 0), f=None, taper=1., lean=(0, 0)):
        """taper: how big the top is next to the bottom, one number or (x, z). lean moves the top."""
        tx, tz = taper if isinstance(taper, tuple) else (taper, taper); sx, sy, sz = (a / 2 for a in size); faces = []
        def corner(x, y, z):
            t = (y + 1) / 2; return ((x * sx) * (1 + (tx - 1) * t) + lean[0] * t, y * sy, (z * sz) * (1 + (tz - 1) * t) + lean[1] * t)
        for a, u, v in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
            for s in (1, -1):
                w, h = size[u], size[v]; thin = min(w, h); stud = thin >= STUDLESS and not (a == 1 and s > 0 and min(tx, tz) < .5); cell = min(max(thin, 1), 1.7)
                nu, nv = (max(1, round(w / cell)), max(1, round(h / cell))) if stud else (1, 1)
                for i in range(nu):
                    for j in range(nv):
                        c = []
                        for p, q in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                            e = [0, 0, 0]; e[a], e[u], e[v] = s, 2 * p / nu - 1, 2 * q / nv - 1; c.append(corner(*e))
                        faces.append((c if s > 0 else c[::-1], stud))
        self.add(part, color, self.frame(at, rot, f), faces)

    def poly(self, part, color, points, at, depth, rot=(0, 0, 0), f=None):
        """A flat outline in X and Y with some depth."""
        n = len(points); d = depth / 2; area = sum(points[i][0] * points[(i + 1) % n][1] - points[(i + 1) % n][0] * points[i][1] for i in range(n)); points = points if area > 0 else points[::-1]
        faces = [([(x, y, d) for x, y in points], False), ([(x, y, -d) for x, y in points[::-1]], False)]
        for i in range(n): (a, b), (c, e) = points[i], points[(i + 1) % n]; faces.append(([(a, b, -d), (c, e, -d), (c, e, d), (a, b, d)], False))
        # Outlines that bend inward need real triangles for the volume, so they are cut here.
        from mathutils.geometry import tessellate_polygon; from mathutils import Vector
        cut = []
        for c, s in faces[:2]:
            for t in tessellate_polygon([[Vector(p) for p in c]]):
                t = [c[i] for i in t]; k = (Vector(t[1]) - Vector(t[0])).cross(Vector(t[2]) - Vector(t[0])).z
                cut.append((t if (k > 0) == (t[0][2] > 0) else t[::-1], s))
        self.add(part, color, self.frame(at, rot, f), cut + faces[2:])

    def prism(self, part, color, at, r, length, axis="z", n=8, f=None, r2=None, studs=False, rot=(0, 0, 0)):
        """A straight pole with n sides."""
        turn = dict(z=(0, 0, 0), x=(0, 90, 0), y=(-90, 0, 0))[axis]; r2 = r if r2 is None else r2; h = length / 2; a = [math.tau * (i + .5) / n for i in range(n)]
        lo, hi = [(r * math.cos(t), r * math.sin(t), -h) for t in a], [(r2 * math.cos(t), r2 * math.sin(t), h) for t in a]
        faces = [(hi, False), (lo[::-1], False)] + [([lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]], studs) for i in range(n)]
        self.add(part, color, self.frame((0, 0, 0), turn, self.frame(at, rot, f)), faces)

    def ring(self, part, colors, at, R, wide, thick, n=8, rot=(0, 0, 0), f=None):
        """A ring around Z. More colors take turns."""
        colors = [colors] if isinstance(colors, str) else colors; r, d = wide / 2, thick / 2; fr = self.frame(at, rot, f); faces = {}
        p = lambda i, q, z: (q * math.cos(math.tau * (i + .5) / n), q * math.sin(math.tau * (i + .5) / n), z)
        many = len(colors) > 1
        for i in range(n):
            j = i + 1; a, b = R - r, R + r
            fs = [[p(i, a, d), p(i, b, d), p(j, b, d), p(j, a, d)], [p(i, a, -d), p(j, a, -d), p(j, b, -d), p(i, b, -d)], [p(i, b, -d), p(j, b, -d), p(j, b, d), p(i, b, d)], [p(i, a, -d), p(i, a, d), p(j, a, d), p(j, a, -d)]]
            if many: fs += [[p(i, a, -d), p(i, b, -d), p(i, b, d), p(i, a, d)], [p(j, a, -d), p(j, a, d), p(j, b, d), p(j, b, -d)]]; self.add(part, colors[i % len(colors)], fr, [(c, False) for c in fs])
            else: faces.setdefault(0, []).extend((c, False) for c in fs)
        if not many: self.add(part, colors[0], fr, faces[0])

    def gem(self, part, color, at, wide, high, rot=(0, 0, 0), f=None, point=.35, n=5):
        """A crystal that grows up from at: it gets wider, then ends in a point."""
        h1 = high * (1 - point); a = [math.tau * (i + .3) / n for i in range(n)]; ring = lambda r, y: [(r * math.cos(t), y, -r * math.sin(t)) for t in a]
        lo, hi = ring(wide * .36, 0), ring(wide * .5, h1); tip = (0, high, 0)
        faces = [(lo[::-1], False)] + [([lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]], False) for i in range(n)] + [([hi[i], hi[(i + 1) % n], tip], False) for i in range(n)]
        self.add(part, color, self.frame(at, rot, f), faces)

    def diamond(self, part, color, at, wide, high, deep, rot=(0, 0, 0), f=None):
        w, h, d = wide / 2, high / 2, deep / 2; q = [(w, 0, 0), (0, h, 0), (-w, 0, 0), (0, -h, 0)]
        self.add(part, color, self.frame(at, rot, f), [([q[i], q[(i + 1) % 4], (0, 0, d)], False) for i in range(4)] + [([q[(i + 1) % 4], q[i], (0, 0, -d)], False) for i in range(4)])

    def star(self, part, color, at, R, r, deep, n=4, rot=(0, 0, 0), f=None):
        self.poly(part, color, [((R if i % 2 == 0 else r) * math.sin(math.pi * i / n), (R if i % 2 == 0 else r) * math.cos(math.pi * i / n)) for i in range(2 * n)], at, deep, rot, f)


def inside(out, only, pictures):
    import bpy, numpy as np; from mathutils import Matrix, Vector, Euler
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    g = {}
    for path in (os.path.join(HERE, "..", "scripts", "stud_blocks.py"),): exec(compile(open(path, encoding="utf-8").read(), path, "exec"), g)
    d = {"Station": Station}; path = os.path.join(HERE, "stations.py"); exec(compile(open(path, encoding="utf-8").read(), path, "exec"), d)
    sys.path.insert(0, os.path.join(HERE, "..", "scripts")); from no_flicker import lift
    everything = d["stations"](); [s.trim() for s in everything]
    for s in everything:                                                # nothing flickers: one of two faces in the same place is lifted
        for part in {key.split("_")[0] for key in s.parts}:
            where = [(fs, i, key) for key, fs in s.parts.items() if key.split("_")[0] == part for i in range(len(fs))]; new = lift([(fs[i][0], ("*" if key.endswith("_Glow") else "") + fs[i][2]) for fs, i, key in where], .05); s.lifted = getattr(s, "lifted", 0) + len(new)
            for n, c in new.items(): fs, i, _ = where[n]; fs[i] = (c, *fs[i][1:])
    colors = sorted({c for s in everything for fs in s.parts.values() for _, _, c, _ in fs}); assert len(colors) <= 256; index = {c: i for i, c in enumerate(colors)}
    im = np.zeros((SIZE, SIZE, 3))
    for c, i in index.items():
        tile = g["stud_tile"](c, True); tile = (tile[::2, ::2] + tile[1::2, ::2] + tile[::2, 1::2] + tile[1::2, 1::2]) / 4; y, x = divmod(i, 16)
        im[y * SHEET:(y + 1) * SHEET, x * SHEET:(x + 1) * SHEET] = np.tile(tile, (3, 3, 1))[16:80, 16:80]
    px = np.ones((SIZE, SIZE, 4), np.float32); px[..., :3] = np.round(im)[::-1] / 255; img = bpy.data.images.new("AnchorStations_Texture", SIZE, SIZE); img.pixels.foreach_set(px.ravel())
    p = os.path.join(out, "AnchorStations_Texture.png"); img.filepath_raw = p; img.file_format = "PNG"; img.save(); bpy.data.images.remove(img); img = bpy.data.images.load(p); img.pack(); os.remove(p)
    mat = bpy.data.materials.new("AnchorStations"); mat.use_nodes = True; mat.use_backface_culling = True; nt = mat.node_tree; bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); bsdf.inputs["Roughness"].default_value = .85; bsdf.inputs["Specular IOR Level"].default_value = .1
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img; nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    sc = bpy.context.scene; info, problems = {}, []; toB = lambda v: Vector((v[0], -v[2], v[1]))
    glowing = {}
    def glow_mat(c):
        if c not in glowing:
            m = glowing[c] = bpy.data.materials.new("Glow" + c); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); rgb = [((int(c[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (1, 3, 5)]
            b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Emission Color"].default_value = (*rgb, 1); b.inputs["Emission Strength"].default_value = 1.15
        return glowing[c]
    objects = {}
    for n, s in enumerate(everything):
        if only and s.name not in only: continue
        entry = info[s.name] = dict(lifted=s.lifted, at=n * SPACING, triangles=0, parts={}, spins=s.spins); objects[s.name] = []
        for key, faces in s.parts.items():
            verts, polys, uvs, ids = [], [], [], {}
            for corners, stud, color, _ in faces:
                y, x = divmod(index[color], 16); poly = []
                for q, c in enumerate(corners):
                    v = toB(c); k = tuple(round(a, 4) for a in v)
                    if k not in ids: ids[k] = len(verts); verts.append(v)
                    poly.append(ids[k])
                    a, b = ((16, 16), (48, 16), (48, 48), (16, 48))[q] if stud else (17 + q % 2, 17 + q // 2 % 2)
                    uvs.append(((x * SHEET + a) / SIZE, 1 - (y * SHEET + 64 - b) / SIZE))
                if len(set(poly)) != len(poly): problems.append(f"{s.name} {key}: a broken face"); 
                polys.append(poly)
            lo, hi = ([fn(v[k] for v in verts) for k in range(3)] for fn in (min, max)); mid = Vector([(a + b) / 2 for a, b in zip(lo, hi)])
            me = bpy.data.meshes.new(f"{s.name}-{key}"); me.from_pydata([v - mid for v in verts], [], polys); layer = me.uv_layers.new(name="UVMap")
            for l, uv in zip(layer.data, uvs): l.uv = uv
            glow = s.glows.get(key); me.materials.append(mat); me.update(); o = bpy.data.objects.new(me.name, me); sc.collection.objects.link(o); o.location = mid + Vector((n * SPACING, 0, 0)); objects[s.name].append((o, glow))
            tris = sum(len(p) - 2 for p in polys); entry["triangles"] += tris; pivot = s.pivots.get(key.split("_")[0], (0, 0, 0))
            entry["parts"][key] = dict(middle=[round(mid.x, 4), round(mid.z, 4), round(-mid.y, 4)], size=[round(hi[0] - lo[0], 4), round(hi[2] - lo[2], 4), round(hi[1] - lo[1], 4)], pivot=list(pivot), glow=glow)
        if entry["triangles"] > LIMIT: problems.append(f"{s.name}: {entry['triangles']} triangles")
    bpy.ops.object.select_all(action="SELECT"); file = os.path.join(out, "AnchorStations.fbx")
    bpy.ops.export_scene.fbx(filepath=file, use_selection=True, object_types={"MESH"}, axis_forward="-Z", axis_up="Y", apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", bake_space_transform=True, mesh_smooth_type="FACE", use_triangles=True, path_mode="COPY", embed_textures=True, bake_anim=False, add_leaf_bones=False)
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "AnchorStations.blend"))
    json.dump(dict(stations=info, problems=problems), open(os.path.join(out, "stations.json"), "w"))
    # The same as short lines for studio_stations.luau: name | middle | size | pivot | glow | axis and speed. The parts every station shares are in there once per station.
    f = lambda v: ",".join(f"{x:.4g}" for x in v); lines = []
    for name, e in info.items():
        for key, q in e["parts"].items(): spin = e["spins"].get(key.split("_")[0]); lines.append(f"{name}-{key}|{f(q['middle'])}|{f(q['size'])}|{f(q['pivot'])}|{(q['glow'] or '')[1:]}|" + (f(spin["axis"]) + f",{spin['speed']}" if spin else ""))
    open(os.path.join(out, "stations.txt"), "w").write("\n".join(lines))
    if not pictures: return
    for os_ in objects.values():
        for o, glow in os_:
            if glow: o.data.materials[0] = glow_mat(glow)
    stage = []
    def block(at, size, color):
        me = bpy.data.meshes.new("b"); s = [a / 2 for a in size]; me.from_pydata([toB((x * s[0], y * s[1], z * s[2])) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
        m = bpy.data.materials.new("m"); m.use_nodes = True; next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (*color, 1); me.materials.append(m); o = bpy.data.objects.new("stage", me); sc.collection.objects.link(o); stage.append((o, toB(at)))
    block((1, -3.5, -6), (16.2, 1, 24.3), (.72, .3, .07)); block((1, -2.98, -9), (10, .1, 10), (0, 0, 0))
    for at, size in (((-.5, -2, 0), (1, 2, 1)), ((.5, -2, 0), (1, 2, 1)), ((0, 0, 0), (2, 2, 1)), ((-1.5, .3, -.6), (.9, 2, 1)), ((1.5, .3, -.6), (.9, 2, 1)), ((0, 1.6, 0), (1.1, 1.1, 1.1))): block(at, size, (.35, .36, .42))
    w = bpy.data.worlds.new("w"); w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.5, .74, .95, 1); bg.inputs[1].default_value = .75; sc.world = w
    sun = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); sun.data.energy = 2.4; sun.rotation_euler = toB((-.45, -1, -.55)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(sun)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; sc.view_settings.view_transform = "Standard"; sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 8; cam.data.clip_end = 80
    view = os.environ.get("VIEW", "close"); sc.render.resolution_x, sc.render.resolution_y = (1000, 475) if view == "game" else (560, 520)
    for name, os_ in objects.items():
        x = Vector((info[name]["at"], 0, 0))
        for o, at in stage: o.location = at + x
        if view == "game": at, to, cam.data.angle = (6.6, 5, 12.5), (6.6 - math.sin(math.radians(16)) * 10, 5 - 1.05, 12.5 - math.cos(math.radians(16)) * 10), 2 * math.atan(math.tan(math.radians(35)) * 1000 / 475)
        else: at, to, cam.data.angle = (9, 6, 14.5), (-3.2, 2.9, -4.5), math.radians(43)
        cam.location = toB(at) + x; cam.rotation_euler = toB(Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = os.path.join(pictures, name + ".png"); bpy.ops.render.render(write_still=True)


if "--inside" in sys.argv:
    sys.path.insert(0, HERE); o, n, p = sys.argv[sys.argv.index("--inside") + 1:][:3]; inside(o, n.split(",") if n != "-" else None, p if p != "-" else None)
elif __name__ == "__main__":
    a = sys.argv[1:]; get = lambda k: a[a.index(k) + 1] if k in a else None; out = os.path.abspath(get("--out")); os.makedirs(out, exist_ok=True); pics = get("--pictures")
    if pics: pics = os.path.abspath(pics); os.makedirs(pics, exist_ok=True)
    run = subprocess.run([BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "-P", os.path.abspath(__file__), "--", "--inside", out, get("--only") or "-", pics or "-"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if run.returncode: print((run.stdout + run.stderr)[-3000:]); sys.exit("failed")
    r = json.load(open(os.path.join(out, "stations.json"))); print({k: v["triangles"] for k, v in r["stations"].items()}, "problems:", r["problems"])

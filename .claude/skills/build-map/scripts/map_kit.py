"""Maps from square blocks. One list of blocks gives the visible meshes, the hitboxes and the Studio layout, so they always match.

Everything uses Roblox axes: X east, Y up, Z south, in studs. Only the export turns them into Blender's.
Run a map with make_map.py. maps/beacon_falls.py is the example.
"""
import functools, json, math, os, random
from collections import defaultdict
import bpy, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

SHEET, COLS, TILE = 1024, 6, 170        # one texture for the whole map: 6 x 6 colors
PATCH = 8                               # studs one color square covers, so studs have the same size everywhere
PAD = 13                                # repeat border, so colors don't bleed into each other
MAX_TRIANGLES = 1200                    # hard limit for one piece, from docs/agents/STYLE_GUIDE.md
SIDES = [((1,0,0),(0,0,-1),(0,1,0)), ((-1,0,0),(0,0,1),(0,1,0)), ((0,0,1),(1,0,0),(0,1,0)),
         ((0,0,-1),(-1,0,0),(0,1,0)), ((0,1,0),(1,0,0),(0,0,-1)), ((0,-1,0),(1,0,0),(0,0,1))]     # normal, right, up
TO_BLENDER = Matrix(((1,0,0),(0,0,-1),(0,1,0)))


def turn(yaw=0, pitch=0, roll=0):
    """Rotation like CFrame.Angles, in degrees: yaw around Y, then pitch around X, then roll around Z."""
    y, p, r = (math.radians(a) for a in (yaw, pitch, roll))
    return Matrix.Rotation(y, 3, "Y") @ Matrix.Rotation(p, 3, "X") @ Matrix.Rotation(r, 3, "Z")


@functools.lru_cache(None)
def noise(*key):
    """The same random number from 0 to 1 every time for the same key."""
    return random.Random(repr(key)).random()


# ---- texture
def tile(hexcolor, style):
    """8 x 8 studs of one color. Studs are square and only drawn, never raised."""
    h = hexcolor.lstrip("#"); n = TILE - 2 * PAD; s = n / PATCH
    img = np.tile(np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], float), (n, n, 1)); k = np.zeros((n, n))
    y, x = (np.mgrid[0:n, 0:n] + .5) / s
    if style != "plain":                                    # the same square stud as in stud-modeling, one every 2 studs
        soft = .6 if style == "faint" else 1; X, Y = x % 2 - 1, y % 2 - 1; d = np.maximum(abs(X), abs(Y)); edge = (d >= .47) & (d < .57)
        if style == "rock": k += (np.vectorize(lambda i, j: noise("rock", i, j))(x // 4, y // 4) - .5) * .1       # panels in slightly different shades
        if style == "planks": k += (np.vectorize(lambda i: noise("plank", i))(x // 2) - .5) * .12                 # boards 2 studs wide, running up the tile
        k[d < .57] += .05 * soft; k[edge] = (np.where(X + Y < 0, .2, -.13) * soft)[edge]
        if style == "planks": k[(x % 2) < .1] = -.28
    k = k[..., None]; img = np.where(k > 0, img + (255 - img) * k, img * (1 + k))
    return np.pad(img, ((PAD, PAD), (PAD, PAD), (0, 0)), mode="wrap")


def studs_on(length, parts):
    """Where a face of this length sits on the color square, cut in parts, so it shows only whole studs. Thin faces get none."""
    if length < 1.2: return [(2 - min(length, .7) / 2, 2 + min(length, .7) / 2)] * parts
    span = 2 * max(1, round(length / parts / 2)); return [(0, span)] * parts


# Light for the pictures: sky color, sky strength, sun color, sun strength, where the sun shines (Blender axes). Only roughly like Roblox's
LIGHTS = {"midday": ((.42, .72, 1), .62, (1, .95, .84), 3.3, (.45, .6, -1)), "afternoon": ((1, .74, .66), .55, (1, .8, .58), 3.1, (.85, .5, -.75))}


class Kit:
    def __init__(self, name, palette, out):
        """palette: up to 36 of (name, hex, style). style: studs, faint (quiet studs), rock, planks or plain (no studs)."""
        assert len(palette) <= COLS * COLS
        self.name, self.palette, self.out = name, palette, out; self.index = {p[0]: i for i, p in enumerate(palette)}
        self.pieces, self.placed, self.natives = {}, [], []; self.floor = -1e9        # floor: nobody can get below this height, so hitboxes there don't matter

    # ---- pieces: something modeled once and placed many times
    def piece(self, name): self.pieces[name] = {"faces": [], "solids": [], "blocks": []}; return Piece(self, name)

    def place(self, piece, pos=(0, 0, 0), yaw=0, group="Scenery", tag=None, name=None, rot=None, **attributes):
        self.placed.append(dict(piece=piece, pos=Vector(pos), rot=rot or turn(yaw), group=group, tag=tag, name=name or piece, attributes=attributes))

    def native(self, name, size, pos, color, rot=None, shape="Block", material="SmoothPlastic", transparency=0., collide=False, group="Scenery", tag=None, shadow=True, **attributes):
        """A plain Roblox part, for water, glow, colors per player and anything that moves on its own."""
        self.natives.append(dict(name=name, size=Vector(size), pos=Vector(pos), rot=rot or Matrix.Identity(3), color=color, shape=shape, material=material,
                                 transparency=transparency, collide=collide, group=group, tag=tag, shadow=shadow, attributes=attributes))

    def finish(self):
        """Block faces that are buried in another block of the same piece are left out. Nobody sees them."""
        for p in self.pieces.values():
            blocks = p["blocks"]
            for n, (color, mid, size, rot, solid) in enumerate(blocks):
                others = [(m, s, r.transposed()) for i, (_, m, s, r, hard) in enumerate(blocks) if i != n and (hard or not solid)]      # leaves never hide a solid face
                def buried(q): return any(all(abs(d) < h / 2 - .001 for d, h in zip(inv @ (q - m), s)) for m, s, inv in others)
                for nrm, u, v in SIDES:
                    axis = lambda a: sum(abs(a[i]) * size[i] for i in range(3)); w, h = axis(u), axis(v)
                    c = mid + rot @ Vector(nrm[i] * size[i] / 2 for i in range(3)); U, V, N = rot @ Vector(u), rot @ Vector(v), rot @ Vector(nrm)
                    cu, cv = math.ceil(w / PATCH - .001), math.ceil(h / PATCH - .001)
                    su, sv = studs_on(w, cu), studs_on(h, cv)
                    for i in range(cu):
                        for j in range(cv):
                            a0, a1, b0, b1 = w * i / cu, w * (i + 1) / cu, h * j / cv, h * (j + 1) / cv
                            q = [c + U * (a - w / 2) + V * (b - h / 2) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]
                            center = sum(q, Vector()) / 4
                            if all(buried(center + (p_ - center) * .998 + N * .02) for p_ in q + [center]): continue
                            (s0, s1), (t0, t1) = su[i], sv[j]; p["faces"].append((q, [(s0, t0), (s1, t0), (s1, t1), (s0, t1)], color))
                if solid: p["solids"].append((mid, size, rot))
            p["blocks"] = []

    # ---- meshes
    def _texture(self):
        im = np.full((SHEET, SHEET, 3), 255.)
        for i, (_, color, style) in enumerate(self.palette):
            r, c = divmod(i, COLS); im[r*TILE:(r+1)*TILE, c*TILE:(c+1)*TILE] = tile(color, style)
        px = np.ones((SHEET, SHEET, 4), np.float32); px[..., :3] = np.round(np.clip(im, 0, 255))[::-1] / 255
        img = bpy.data.images.new(self.name + "_Texture", SHEET, SHEET); img.pixels.foreach_set(px.ravel())
        path = os.path.join(self.out, self.name + "_Texture.png"); img.filepath_raw = path; img.file_format = "PNG"; img.save(); bpy.data.images.remove(img)
        img = bpy.data.images.load(path); img.pack(); os.remove(path); return img      # the .blend and the FBX hold it, so no file is left behind

    def _uv(self, color, s, t):
        r, c = divmod(self.index[color], COLS); n = TILE - 2 * PAD
        return ((c * TILE + PAD + s / PATCH * n) / SHEET, 1 - (r * TILE + TILE - PAD - t / PATCH * n) / SHEET)

    def meshes(self):
        mat = bpy.data.materials.new(self.name); mat.use_nodes = True; nt = mat.node_tree; bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = self._texture(); nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = .85; self.info = {}; self.mesh = {}
        for name, p in self.pieces.items():
            pts = [q for f in p["faces"] for q in f[0]]
            lo = Vector(min(q[i] for q in pts) for i in range(3)); hi = Vector(max(q[i] for q in pts) for i in range(3)); mid = (lo + hi) / 2
            verts, ids, faces, uvs = [], {}, [], []
            for q, st, color in p["faces"]:
                f = []
                for v in q:
                    key = tuple(round(x, 4) for x in v)
                    if key not in ids: ids[key] = len(verts); verts.append(TO_BLENDER @ (v - mid))
                    f.append(ids[key])
                faces.append(f); uvs.append([self._uv(color, *x) for x in st])
            me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); layer = me.uv_layers.new(name="UVMap")
            for poly, t in zip(me.polygons, uvs):
                for loop, uv in zip(poly.loop_indices, t): layer.data[loop].uv = uv
            me.materials.append(mat); me.update(); self.mesh[name] = me
            self.info[name] = dict(center=mid, size=hi - lo, triangles=2 * len(faces))      # Roblox puts a MeshPart's CFrame at the center of its box

    # ---- hitboxes
    def boxes(self):
        """Every hitbox in the map, as (center, size, rotation, group)."""
        for p in self.placed:
            for mid, size, rot in self.pieces[p["piece"]]["solids"]: yield p["pos"] + p["rot"] @ mid, size, p["rot"] @ rot, p["group"], p["name"]
        for n in self.natives:
            if n["collide"] and n["shape"] == "Block": yield n["pos"], n["size"], n["rot"], n["group"], n["name"]

    def compare_hitboxes(self, rays=30000):
        """Shoots rays at the solid part of the picture and at the hitboxes. Both must be hit at the same spot."""
        def tree(quads):
            v = [x for q in quads for x in q]; return BVHTree.FromPolygons(v, [tuple(range(i, i + 4)) for i in range(0, len(v), 4)])
        def corners(mid, size, rot, side):
            n, u, w = (Vector(a) for a in side)
            return [mid + rot @ Vector((n[i] + u[i] * a + w[i] * b) * size[i] / 2 for i in range(3)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        seen, loose = [], 0
        for p in self.placed:
            piece = self.pieces[p["piece"]]
            if not piece["solids"]: continue
            soft = piece.get("soft", set())
            seen += [[p["pos"] + p["rot"] @ v for v in q] for i, (q, _, color) in enumerate(piece["faces"]) if color not in soft]
        hit = [corners(m, s, r, side) for m, s, r, g, n in self.boxes() for side in SIDES if g != "Water"]
        natives = [corners(n["pos"], n["size"], n["rot"], side) for n in self.natives if n["collide"] and n["shape"] == "Block" and n["group"] != "Water" for side in SIDES]
        a, b = tree(seen + natives), tree(hit); rng = random.Random(1); worst, off, tried, where = 0, 0, 0, []
        box = list(self.boxes()); M = np.array([b[0] for b in box]); S = np.array([b[1] for b in box]) / 2 + .001; R = np.array([np.array(b[2]) for b in box])
        for _ in range(rays):
            q = rng.choice(seen); s, t = rng.random(), rng.random(); at = q[0] + (q[1] - q[0]) * s + (q[3] - q[0]) * t; n = (q[1] - q[0]).cross(q[3] - q[0]).normalized()
            start = at + n * 3 + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))); d = (at - start).normalized()
            if start.y < self.floor or at.y < self.floor: continue
            if (abs(np.einsum('nij,ni->nj', R, np.array(start) - M)) < S).all(1).any(): continue      # nobody can stand in there
            x, y = a.ray_cast(start, d, 20), b.ray_cast(start, d, 20)
            if x[0] is None: continue
            tried += 1; gap = abs(x[3] - y[3]) if y[0] is not None else 99; worst = max(worst, gap)
            if gap > .05: off += 1; where.append([round(c, 1) for c in at])
        return dict(rays=tried, different=off, biggest_gap=round(worst, 3), examples=where[:8])

    # ---- look at it
    def scene(self):
        sc = bpy.context.scene; self.kit_objects = []
        for i, (name, me) in enumerate(self.mesh.items()):
            o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); self.kit_objects.append(o)
        view = bpy.data.collections.new("Preview"); sc.collection.children.link(view); mats = {}
        def add(name, me, pos, rot):
            o = bpy.data.objects.new(name + "_view", me); m = (TO_BLENDER @ rot @ TO_BLENDER.transposed()).to_4x4(); m.translation = TO_BLENDER @ pos; o.matrix_world = m; view.objects.link(o)
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=.5, depth=1); tube = bpy.context.object; tube.data.transform(Matrix.Rotation(math.pi / 2, 4, "Y"))
        bpy.ops.mesh.primitive_cube_add(size=1); cube = bpy.context.object; shapes = dict(Block=cube.data, Cylinder=tube.data)      # made once and copied, which is much faster
        for o in (tube, cube): bpy.data.objects.remove(o)
        for p in self.placed: add(p["name"], self.mesh[p["piece"]], p["pos"] + p["rot"] @ self.info[p["piece"]]["center"], p["rot"])
        for n in self.natives:
            if n["transparency"] >= 1: continue
            key = (n["color"], n["transparency"], n["material"])
            if key not in mats:
                m = mats[key] = bpy.data.materials.new("n"); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
                rgb = [int(n["color"][i:i+2], 16) / 255 for i in (1, 3, 5)]; lin = [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in rgb]
                b.inputs["Base Color"].default_value = (*lin, 1); b.inputs["Alpha"].default_value = 1 - n["transparency"]; b.inputs["Roughness"].default_value = .5
                if n["material"] == "Neon": b.inputs["Emission Color"].default_value = (*lin, 1); b.inputs["Emission Strength"].default_value = 1
            me = shapes[n["shape"]].copy(); me.materials.clear(); s = n["size"]; me.transform(Matrix.Diagonal((s.x, s.z, s.y, 1))); me.materials.append(mats[key]); add(n["name"], me, n["pos"], n["rot"])
        self.view = view; sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 24; sc.view_settings.view_transform = "Standard"
        w = bpy.data.worlds.new("Sky"); w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); self.sky = bg; sc.world = w
        t = w.node_tree; seen = self.seen = t.nodes.new("ShaderNodeBackground"); mix = t.nodes.new("ShaderNodeMixShader"); ray = t.nodes.new("ShaderNodeLightPath"); end = next(n for n in t.nodes if n.type == "OUTPUT_WORLD")
        t.links.new(ray.outputs["Is Camera Ray"], mix.inputs[0]); t.links.new(bg.outputs[0], mix.inputs[1]); t.links.new(seen.outputs[0], mix.inputs[2]); t.links.new(mix.outputs[0], end.inputs["Surface"])      # the sky you see can be bright without washing out the map
        sun = bpy.data.lights.new("Sun", "SUN"); sun.energy = 2.6; so = bpy.data.objects.new("Sun", sun); self.sun = so; view.objects.link(so)
        self.cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); self.cam.data.clip_end = 3000; view.objects.link(self.cam); sc.camera = self.cam

    def shoot(self, file, eye, at, fov=70, size=(1280, 720), ortho=None, light="midday"):
        sky, strength, color, power, way = LIGHTS[light]; self.sky.inputs[0].default_value = (*sky, 1); self.sky.inputs[1].default_value = strength; self.seen.inputs[0].default_value = (*(c ** 1.6 for c in sky), 1)
        self.sun.data.color = color; self.sun.data.energy = power; self.sun.rotation_euler = Vector(way).to_track_quat("-Z", "Y").to_euler()
        sc = bpy.context.scene; a, b = TO_BLENDER @ Vector(eye), TO_BLENDER @ Vector(at); self.cam.location = a
        self.cam.rotation_euler = (b - a).to_track_quat("-Z", "Y").to_euler(); self.cam.data.type = "ORTHO" if ortho else "PERSP"
        if ortho: self.cam.data.ortho_scale = ortho
        self.cam.data.angle = math.radians(fov); sc.render.resolution_x, sc.render.resolution_y = size
        for o in self.kit_objects: o.hide_render = True
        sc.render.filepath = os.path.join(self.out, file); bpy.ops.render.render(write_still=True)

    # ---- files for Studio
    def export(self):
        """<name>_Kit.fbx has every piece once. <name>_Layout.rbxm has the hitboxes, the plain parts and a marker where each piece goes."""
        for o in bpy.data.objects: o.select_set(False)
        for i, o in enumerate(self.kit_objects): o.hide_render = False; o.select_set(True)
        bpy.context.view_layer.objects.active = self.kit_objects[0]
        bpy.ops.export_scene.fbx(filepath=os.path.join(self.out, self.name + "_Kit.fbx"), use_selection=True, object_types={"MESH"}, axis_forward="-Z", axis_up="Y",
            apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", bake_space_transform=True, mesh_smooth_type="FACE", use_triangles=True, path_mode="COPY", embed_textures=True, bake_anim=False)
        if not getattr(self, "far", False): self._layout()

    def _layout(self):
        import base64, struct, rbxm
        ref = [0]; groups = defaultdict(list); vec = lambda n, v: f'<Vector3 name="{n}"><X>{v[0]:.4f}</X><Y>{v[1]:.4f}</Y><Z>{v[2]:.4f}</Z></Vector3>'
        def attributes(values):
            """Roblox's own attribute format: text (2), true/false (3) and numbers (6)."""
            if not values: return ""
            text = lambda s: struct.pack("<I", len(s.encode())) + s.encode(); raw = struct.pack("<I", len(values))
            for k, v in values.items(): raw += text(k) + (b"\x03" + bytes([v]) if isinstance(v, bool) else b"\x02" + text(v) if isinstance(v, str) else b"\x06" + struct.pack("<d", v))
            return f'<BinaryString name="AttributesSerialize">{base64.b64encode(raw).decode()}</BinaryString>'
        def part(name, size, pos, rot, color="#FFFFFF", transparency=0., collide=True, shape="Block", material="SmoothPlastic", tag=None, shadow=False, query=True, values=None):
            ref[0] += 1; r = "".join(f"<R{i}{j}>{rot[i][j]:.6f}</R{i}{j}>" for i in range(3) for j in range(3)); b = lambda n, v: f'<bool name="{n}">{str(bool(v)).lower()}</bool>'
            tags = f'<BinaryString name="Tags">{base64.b64encode(tag.encode()).decode()}</BinaryString>' if tag else ""
            return (f'<Item class="Part" referent="P{ref[0]}"><Properties><string name="Name">{name}</string>{b("Anchored", 1)}{b("CanCollide", collide)}{b("CanTouch", 0)}{b("CanQuery", query)}{b("CastShadow", shadow)}'
                    f'<CoordinateFrame name="CFrame"><X>{pos[0]:.4f}</X><Y>{pos[1]:.4f}</Y><Z>{pos[2]:.4f}</Z>{r}</CoordinateFrame>{vec("size", size)}<Color3uint8 name="Color3uint8">{0xFF000000 + int(color[1:], 16)}</Color3uint8>'
                    f'<token name="Material">{dict(SmoothPlastic=272, Plastic=256, Neon=288, Glass=1568)[material]}</token><float name="Transparency">{transparency}</float><token name="shape">{dict(Block=1, Cylinder=2, Wedge=3)[shape]}</token>'
                    f'<token name="TopSurface">0</token><token name="BottomSurface">0</token>{tags}{attributes(values)}</Properties></Item>')
        for p in self.placed:
            i = self.info[p["piece"]]; groups[p["group"]].append(part(p["name"], i["size"], p["pos"] + p["rot"] @ i["center"], p["rot"], collide=False, tag=p["tag"], query=False, values={"Piece": p["piece"], **p["attributes"]}))
        for n in self.natives:
            groups[n["group"]].append(part(n["name"], n["size"], n["pos"], n["rot"], n["color"], n["transparency"], n["collide"], n["shape"], n["material"], n["tag"], n["shadow"], n["collide"], n["attributes"]))
        for mid, size, rot, group, name in self.boxes():
            if any(n["name"] == name and n["group"] == group and n["collide"] for n in self.natives): continue            # plain parts are their own hitbox
            groups[group + "/Hitboxes"].append(part(name, size, mid, rot, transparency=1., collide=True))
        folder = lambda cls, name, inside: (ref.__setitem__(0, ref[0] + 1), f'<Item class="{cls}" referent="P{ref[0]}"><Properties><string name="Name">{name}</string></Properties>{inside}</Item>')[1]
        body = ""
        for g in sorted({k.split("/")[0] for k in groups}):
            boxes = groups.get(g + "/Hitboxes"); body += folder("Model", g, "".join(groups.get(g, [])) + (folder("Folder", "Hitboxes", "".join(boxes)) if boxes else ""))
        with open(os.path.join(self.out, self.name + "_Layout.rbxm"), "wb") as f: f.write(rbxm.convert(f'<roblox version="4">{folder("Model", self.name, body)}</roblox>'))

    def report(self):
        if getattr(self, "far", False):                                                         # scenery nobody can reach: no hitboxes, and one mesh for all of it
            size = {n: i["size"] for n, i in self.info.items()}; per = {n: i["triangles"] for n, i in self.info.items()}
            return dict(problems=[f"{n}: {t} triangles, Roblox allows 20,000" for n, t in per.items() if t > 20000] + [f"{n} is wider than 2,048 studs" for n, s in size.items() if max(s) > 2048],
                        triangles=per, sizes={n: [round(x, 2) for x in s] for n, s in size.items()}, centers={n: [round(x, 3) for x in i["center"]] for n, i in self.info.items()})
        per = {n: i["triangles"] for n, i in self.info.items()}; problems = [f"{n}: {t} triangles, the limit is {MAX_TRIANGLES}" for n, t in per.items() if t > MAX_TRIANGLES]
        fit = self.compare_hitboxes()
        if fit["different"]: problems.append(f"hitboxes differ from the picture in {fit['different']} of {fit['rays']} rays")
        unused = set(self.pieces) - {p["piece"] for p in self.placed}
        if unused: problems.append(f"never placed: {sorted(unused)}")
        return dict(problems=problems, triangles=per, triangles_on_the_map=sum(per[p["piece"]] for p in self.placed), placed=len(self.placed), plain_parts=len(self.natives),
                    hitboxes=sum(1 for _ in self.boxes()), hitbox_test=fit, sizes={n: [round(x, 3) for x in i["size"]] for n, i in self.info.items()})


class Piece:
    def __init__(self, kit, name): self.kit, self.data, self.name = kit, kit.pieces[name], name

    def block(self, color, mid, size, yaw=0, pitch=0, roll=0, solid=True):
        """solid=False: players walk through it. Use it for leaves, flowers and small trim, and give those their own colors."""
        self.data["blocks"].append((color, Vector(mid), Vector(size), turn(yaw, pitch, roll), solid))
        if not solid: self.data.setdefault("soft", set()).add(color)
        return self


class Ground:
    """Land made of columns on a 1-stud grid: top height and top color. Neighbors with the same height become one hitbox."""
    def __init__(self, reach, bottom): self.n, self.bottom = reach, bottom; self.h = np.full((2 * reach, 2 * reach), np.nan); self.c = np.full((2 * reach, 2 * reach), "", object)

    def fill(self, rule):
        """rule(x, z, height now, color now) gives (height, color), or None to leave the column alone. x and z are the middle of the column."""
        n = self.n
        for i in range(2 * n):
            for j in range(2 * n):
                r = rule(i - n + .5, j - n + .5, self.h[i, j], self.c[i, j])
                if r: self.h[i, j], self.c[i, j] = r

    def cut(self, kit, sector, side):
        """Makes one piece per sector. sector(x, z) gives the piece's name. side(x, z, top, color) gives [(depth, color), ...] from the top down."""
        n, h = self.n, self.h; name = np.full(h.shape, "", object)
        for i, j in zip(*np.where(~np.isnan(h))): name[i, j] = sector(i - n + .5, j - n + .5)
        for who in sorted(set(name[name != ""])):
            mine = name == who; p = kit.piece(who); faces, solids = p.data["faces"], p.data["solids"]
            for i, j, w, d in self._merge(mine, lambda i, j: (h[i, j], self.c[i, j]), PATCH):
                x, z, y = i - n, j - n, h[i, j]; s, t = x % PATCH, (-z - d) % PATCH
                faces.append(([Vector(q) for q in ((x, y, z + d), (x + w, y, z + d), (x + w, y, z), (x, y, z))], [(s, t), (s + w, t), (s + w, t + d), (s, t + d)], self.c[i, j]))
            for i, j, w, d in self._merge(mine, lambda i, j: h[i, j], None):
                y = h[i, j]; solids.append((Vector((i - n + w / 2, (y + self.bottom) / 2, j - n + d / 2)), Vector((w, y - self.bottom, d)), Matrix.Identity(3)))
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                runs = {}
                for i, j in zip(*np.where(mine)):
                    a, b = i + di, j + dj; low = h[a, b] if 0 <= a < 2 * n and 0 <= b < 2 * n and not np.isnan(h[a, b]) else self.bottom
                    if low >= h[i, j]: continue
                    y, bands = h[i, j], []
                    for depth, color in side(i - n + .5, j - n + .5, h[i, j], self.c[i, j]):
                        while y > low + 1e-6 and y > h[i, j] - depth + 1e-6:
                            y1 = max(low, h[i, j] - depth, math.ceil(y / PATCH - 1 - 1e-6) * PATCH); bands.append((round(y1, 3), round(y, 3), color)); y = y1
                    line, along = ((i, j) if di else (j, i)); runs[(line, along)] = tuple(bands)
                done = set()
                for (line, along) in sorted(runs):
                    if (line, along) in done: continue
                    end = along + 1; done.add((line, along))
                    while (end - n) % PATCH and runs.get((line, end)) == runs[(line, along)]: done.add((line, end)); end += 1
                    a0, a1 = along - n, end - n; at = line - n + (1 if di + dj > 0 else 0)
                    for y0, y1, color in runs[(line, along)]:
                        if di: q = [(at, y0, a1), (at, y0, a0), (at, y1, a0), (at, y1, a1)]; s = -a1
                        else: q = [(a0, y0, at), (a1, y0, at), (a1, y1, at), (a0, y1, at)]; s = a0
                        if di + dj < 0: q = [q[1], q[0], q[3], q[2]]; s = a0 if di else -a1
                        s = s % PATCH; w = a1 - a0; t0, t1 = studs_on(y1 - y0, 1)[0]; faces.append(([Vector(v) for v in q], [(s, t0), (s + w, t0), (s + w, t1), (s, t1)], color))

    def _merge(self, mine, key, step):
        """Rectangles of equal columns. step: never cross a multiple of this, so the studs line up."""
        n = self.n; used = ~mine
        for i in range(2 * n):
            for j in range(2 * n):
                if used[i, j]: continue
                k = key(i, j); free = lambda a, b: a < 2 * n and b < 2 * n and not used[a, b] and key(a, b) == k; w = d = 1
                while (step is None or (j + d - n) % step) and free(i, j + d): d += 1
                while (step is None or (i + w - n) % step) and all(free(i + w, b) for b in range(j, j + d)): w += 1
                used[i:i + w, j:j + d] = True; yield i, j, w, d

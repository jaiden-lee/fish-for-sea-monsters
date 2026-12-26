"""Flat, square-block models with a Roblox stud texture, built in Blender and exported for Roblox.

Use from Blender (see creature-animation/creatures/Button.py):
    g = {}; exec(open(r"<repo>/.claude/skills/stud-modeling/scripts/stud_blocks.py").read(), g)
    m = g["StudModel"]("Button", palette, out_dir)
    m.part("Head", pivot); m.grid("Head", {(i, j, k): "Orange"}, (0.25, 0.25, 0.25))
    m.build(); m.render(folder); report = m.export()

Models face Blender +Y with Z up, which becomes -Z forward and Y up in Roblox. 1 unit = 1 stud.
"""
import bpy, bmesh, math, os
import numpy as np
from mathutils import Vector, Matrix

SIDES = [((1,0,0),(0,1,0),(0,0,1)), ((-1,0,0),(0,-1,0),(0,0,1)), ((0,1,0),(-1,0,0),(0,0,1)),
         ((0,-1,0),(1,0,0),(0,0,1)), ((0,0,1),(1,0,0),(0,1,0)), ((0,0,-1),(1,0,0),(0,-1,0))]  # normal, right, up
MAX_TRIANGLES = {"Regular": 1200, "Secret": 2500, "Forgotten": 3000}      # hard limits for a whole model. Nothing ever goes over 3,000
SIZE, SHEET, TILE = 512, 128, 64      # texture, one color's square, one stud (the rest is a repeat border)


def in_polygon(p, poly):
    inside = False; x, y = p
    for (a, b), (c, d) in zip(poly, poly[1:] + poly[:1]):
        if (b > y) != (d > y) and x < (c - a) * (y - b) / (d - b) + a: inside = not inside
    return inside


def stud_tile(hexcolor, stud):
    """One flat color with a square stud drawn on it: sharp corners, no circles. Nothing here is raised."""
    n = TILE; h = hexcolor.lstrip("#")
    img = np.tile(np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], float), (n, n, 1))
    if not stud: return img
    y, x = np.mgrid[0:n, 0:n] + .5; d = np.maximum(abs(x - n/2), abs(y - n/2))    # distance in squares, not circles
    k = np.zeros((n, n)); k[d < 18] = .05                                         # the square stud, with no seam around the block
    k[(d >= 15) & (d < 18)] = np.where(x + y < n, .2, -.13)[(d >= 15) & (d < 18)]  # lit top left, dark bottom right
    k = k[..., None]
    return np.where(k > 0, img + (255 - img) * k, img * (1 + k))


class StudModel:
    def __init__(self, name, palette, out_dir, pitch=1):
        """palette: up to 16 of (name, hex, has_studs). pitch: blocks per stud (1 keeps every stud whole)."""
        assert len(palette) <= 16
        self.name, self.palette, self.out, self.pitch = name, palette, out_dir, pitch
        self.index = {p[0]: i for i, p in enumerate(palette)}; self.parts = {}; self.objects = []; self.tier = "Regular"      # or "Secret" or "Forgotten". make_creature.py sets it from the creature list

    def part(self, name, pivot): self.parts[name] = (Vector(pivot), [])

    def grid(self, part, cells, scale, frame=None):
        """cells: {(i, j, k): color name}. frame: optional 4x4 matrix for a tilted part (mirrored is fine)."""
        self.parts[part][1].append((cells, Vector(scale), frame or Matrix.Identity(4)))

    # ---- build
    def _texture(self):
        im = np.full((SIZE, SIZE, 3), 255.)
        for i, (_, color, stud) in enumerate(self.palette):
            r, c = divmod(i, 4); im[r*SHEET:(r+1)*SHEET, c*SHEET:(c+1)*SHEET] = np.tile(stud_tile(color, stud), (3, 3, 1))[32:160, 32:160]
        px = np.ones((SIZE, SIZE, 4), np.float32); px[..., :3] = np.round(np.clip(im, 0, 255))[::-1] / 255
        name = self.name + "_Texture"; path = os.path.join(self.out, name + ".png")
        old = bpy.data.images.get(name)
        if old: bpy.data.images.remove(old)
        img = bpy.data.images.new(name, SIZE, SIZE); img.pixels.foreach_set(px.ravel())
        img.filepath_raw = path; img.file_format = "PNG"; img.save(); bpy.data.images.remove(img)
        img = bpy.data.images.load(path); img.name = name; img.pack(); os.remove(path); return img      # the .blend and the FBX hold it

    def _material(self):
        mat = bpy.data.materials.get(self.name + "_Studs") or bpy.data.materials.new(self.name + "_Studs")
        mat.use_nodes = True; nt = mat.node_tree
        for n in [n for n in nt.nodes if n.type == "TEX_IMAGE"]: nt.nodes.remove(n)
        img = self._texture(); bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Roughness"].default_value = .8; bsdf.inputs["Specular IOR Level"].default_value = .1
        tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img; tex.location = (-350, 250)
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"]); return mat

    def _faces(self):
        """Every visible face as (grid, normal, corners, color), to find the ones that would flicker."""
        out = []
        for name, (_, grids) in self.parts.items():
            for n, (cells, sc, frame) in enumerate(grids):
                grow = self.push.get((name, n), 0); rot = frame.to_3x3()
                for cell, color in cells.items():
                    for nrm, u, v in SIDES:
                        if tuple(cell[q] + nrm[q] for q in range(3)) in cells: continue
                        N = (rot @ Vector(nrm)).normalized()
                        out.append(((name, n), N, [frame @ Vector((cell[q] + .5 + nrm[q] * .5 + u[q] * a + v[q] * b) * sc[q] for q in range(3)) + N * grow
                                                   for a, b in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))], color))
        return out

    def flicker(self):
        """Pairs of grids with different colors in the same plane at the same spot. Those flicker in a game."""
        planes = {}; hits = set()
        for f in self._faces(): planes.setdefault(tuple(round(x, 1) + 0. for x in f[1]), []).append(f)
        def depth(A, B):
            axes = [(P[1] - P[0]).normalized() for P in (A, B)] + [(P[2] - P[1]).normalized() for P in (A, B)]; best = 9
            for e in axes: p = [v.dot(e) for v in A]; q = [v.dot(e) for v in B]; best = min(best, min(max(p), max(q)) - max(min(p), min(q)))
            return best
        for fs in planes.values():
            for i, (g, n, a, color) in enumerate(fs):
                for h, o, b, other in fs[:i]:
                    if g != h and color != other and abs((a[0] - b[0]).dot(n)) < self.gap * .5 and n.dot(o) > .9998 and depth(a, b) > .04: hits.add((h, g))
        return hits

    def _separate(self):
        """Pushes the surface of grids that share a plane out by a hair, each by a different amount."""
        self.push = {}; pts = [f[2][0] for f in self._faces()]; self.gap = max(.015, .0012 * max(max(p[k] for p in pts) - min(p[k] for p in pts) for k in range(3)))
        for _ in range(8):
            hits = self.flicker()
            if not hits: return
            for h, g in hits: self.push[g] = self.push.get(g, 0) + self.gap

    def _mesh(self, name):
        pivot, grids = self.parts[name]; verts, faces, uvs = [], [], []; P = self.pitch
        for n, (cells, sc, frame) in enumerate(grids):
            flip = frame.to_3x3().determinant() < 0; ids = {}; first = len(verts); out = {}; rot = frame.to_3x3()
            for cell, color in cells.items():
                r, c = divmod(self.index[color], 4)
                for nrm, u, v in SIDES:
                    if tuple(cell[q] + nrm[q] for q in range(3)) in cells: continue     # hidden face
                    mid = [cell[q] + .5 + nrm[q] * .5 for q in range(3)]
                    pu = sum(a * b for a, b in zip(cell, u)) % P; pv = sum(a * b for a, b in zip(cell, v)) % P
                    f, t = [], []
                    for a, b in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)):
                        g = tuple(round(mid[q] + u[q] * a + v[q] * b) for q in range(3))
                        if g not in ids: ids[g] = len(verts); verts.append(frame @ Vector(g[q] * sc[q] for q in range(3)) - pivot)
                        f.append(ids[g]); out.setdefault(ids[g], set()).add(nrm)
                        t.append(((c*SHEET + 32 + TILE*(pu + a + .5)/P) / SIZE, 1 - (r*SHEET + 96 - TILE*(pv + b + .5)/P) / SIZE))
                    faces.append(f[::-1] if flip else f); uvs.append(t[::-1] if flip else t)
            grow = self.push.get((name, n), 0)
            if grow:
                for i in range(first, len(verts)): verts[i] = verts[i] + sum(((rot @ Vector(s)).normalized() for s in out[i]), Vector()) * grow
        me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); layer = me.uv_layers.new(name="UVMap")
        for poly, t in zip(me.polygons, uvs):
            for loop, uv in zip(poly.loop_indices, t): layer.data[loop].uv = uv
        me.update(); return me

    def build(self):
        """Makes (or remakes) a scene named after the model. Other scenes are left alone."""
        sc = self.scene = bpy.data.scenes.get(self.name) or bpy.data.scenes.new(self.name)
        for o in list(sc.collection.all_objects): bpy.data.objects.remove(o, do_unlink=True)
        for c in list(sc.collection.children): bpy.data.collections.remove(c)
        for me in [m for m in bpy.data.meshes if not m.users]: bpy.data.meshes.remove(me)
        col = bpy.data.collections.new(self.name); sc.collection.children.link(col); mat = self._material()
        sc["max_triangles"] = MAX_TRIANGLES[self.tier]; self._separate(); root = bpy.data.objects.new(self.name, None); col.objects.link(root); self.objects = []
        for n, (pivot, _) in self.parts.items():
            me = self._mesh(n); me.materials.append(mat); o = bpy.data.objects.new(n, me)
            o.location = pivot; o.parent = root; col.objects.link(o); self.objects.append(o)
        pts = [v.co + o.location for o in self.objects for v in o.data.vertices]
        lo = Vector(min(p[k] for p in pts) for k in range(3)); hi = Vector(max(p[k] for p in pts) for k in range(3))
        base = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))             # the model's bottom center sits at 0, 0, 0
        for o in self.objects: o.location -= base
        self.lo, self.hi = lo - base, hi - base; sc.view_layers[0].update()
        self._stage(); return {"size": [round(x, 2) for x in self.hi - self.lo], "triangles": sum(2 * len(o.data.polygons) for o in self.objects)}

    def _stage(self):
        sc = self.scene; sc.view_settings.view_transform = "Standard"; sc.render.engine = "BLENDER_EEVEE"
        sc.render.resolution_x, sc.render.resolution_y = 600, 480; sc.eevee.taa_render_samples = 16
        world = bpy.data.worlds.get("StudWorld") or bpy.data.worlds.new("StudWorld"); world.use_nodes = True; sc.world = world
        bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = .6
        sun = bpy.data.lights.new("Sun", "SUN"); sun.energy = 2.2; sun.angle = .1
        self.sun = bpy.data.objects.new("Sun", sun); self.sun.rotation_euler = Vector((.5, -.6, -1)).to_track_quat("-Z", "Y").to_euler()
        cam = bpy.data.cameras.new("Cam"); cam.type = "ORTHO"; self.cam = bpy.data.objects.new("Cam", cam); sc.camera = self.cam
        sc.collection.objects.link(self.sun); sc.collection.objects.link(self.cam)
        grey = bpy.data.materials.get("Dummy_Grey") or bpy.data.materials.new("Dummy_Grey"); grey.use_nodes = True
        next(n for n in grey.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.35, .36, .4, 1)
        self.dummy = bpy.data.collections.new("ScaleDummy_5studs"); sc.collection.children.link(self.dummy)
        for n, size, at in (("LegL", (.98,1,2), (-.5,0,1)), ("LegR", (.98,1,2), (.5,0,1)), ("Torso", (2,1,2), (0,0,3)),
                            ("ArmL", (.96,1,2), (-1.5,0,3)), ("ArmR", (.96,1,2), (1.5,0,3)), ("Head", (1.1,1.1,1), (0,0,4.5))):
            me = bpy.data.meshes.new("Dummy_" + n); b = bmesh.new(); bmesh.ops.create_cube(b, size=1); bmesh.ops.scale(b, vec=size, verts=b.verts[:]); b.to_mesh(me); b.free()
            me.materials.append(grey); o = bpy.data.objects.new("Dummy_" + n, me); o.location = Vector((self.hi.x + 2.2, 0, self.lo.z)) + Vector(at); self.dummy.objects.link(o)

    # ---- look at it
    def _shoot(self, scene, path, direction, mid, width):
        d = Vector(direction).normalized(); self.cam.data.ortho_scale = width; self.cam.location = mid + d * (width * 4); self.cam.data.clip_end = width * 10
        self.cam.rotation_euler = (0, 0, -math.pi / 2) if direction == (0, 0, 1) else (-d).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = path; bpy.ops.render.render(write_still=True, scene=scene.name)

    def render(self, folder):
        mid = (self.lo + self.hi) / 2; d = self.hi - self.lo; w = max(d.y, d.x * 1.25, d.z * 1.25) * 1.15; out = []      # pictures are 5:4
        for n, d in {"side": (-1,0,0), "front": (0,1,0), "top": (0,0,1), "three_quarter": (-1,1.1,.6), "back": (-1,-1.2,.7)}.items():
            self.dummy.hide_render = True; out.append(os.path.join(folder, n + ".png")); self._shoot(self.scene, out[-1], d, mid, w)
        self.dummy.hide_render = False; out.append(os.path.join(folder, "scale.png"))
        self._shoot(self.scene, out[-1], (-.5, 1, .35), Vector((mid.x + 2.2, mid.y, self.lo.z + max(5, self.hi.z - self.lo.z) / 2)), w + 5)
        return out

    # ---- export
    def check(self):
        """Roblox's mesh rules. Returns the problems found, so an empty list is good."""
        bad = []; total = sum(2 * len(o.data.polygons) for o in self.objects)
        if total > MAX_TRIANGLES[self.tier]: bad.append(f"{total} triangles, the hard limit for {self.tier} is {MAX_TRIANGLES[self.tier]}")
        if self.flicker(): bad.append(f"surfaces that flicker: {sorted(self.flicker())[:3]}")
        for o in self.objects:
            b = bmesh.new(); b.from_mesh(o.data); uv = b.loops.layers.uv.active
            if any(len(e.link_faces) < 2 for e in b.edges): bad.append(f"{o.name}: not watertight")
            if b.calc_volume(signed=True) <= 0: bad.append(f"{o.name}: inside out")
            if any(not 0 <= x <= 1 for f in b.faces for l in f.loops for x in l[uv].uv): bad.append(f"{o.name}: UVs outside 0 to 1")
            if len(o.data.materials) != 1: bad.append(f"{o.name}: needs exactly one material")
            if any(p.use_smooth for p in o.data.polygons): bad.append(f"{o.name}: smooth shading")
            if o.modifiers: bad.append(f"{o.name}: has modifiers")
            b.free()
        return bad

    def export(self, preview=None):
        """Writes <name>.fbx, imports it back into a temporary scene and compares. preview: optional PNG of that import."""
        path = os.path.join(self.out, self.name + ".fbx"); problems = self.check(); win = bpy.context.window_manager.windows[0]; sc = self.scene; win.scene = sc
        with bpy.context.temp_override(window=win, scene=sc, view_layer=sc.view_layers[0]):
            for o in sc.objects: o.select_set(o in self.objects)
            sc.view_layers[0].objects.active = self.objects[0]
            bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"}, axis_forward="-Z", axis_up="Y",
                apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", bake_space_transform=True, mesh_smooth_type="FACE", use_triangles=True,
                path_mode="COPY", embed_textures=True, bake_anim=False, add_leaf_bones=False)
            for o in self.objects: o.select_set(False)
        kinds = (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.images); before = [set(k) for k in kinds]
        tmp = bpy.data.scenes.new("FBX check"); win.scene = tmp
        with bpy.context.temp_override(window=win, scene=tmp, view_layer=tmp.view_layers[0]): bpy.ops.import_scene.fbx(filepath=path)
        tmp.view_layers[0].update(); got = {o.name.split(".")[0]: o for o in bpy.data.objects if o not in before[0]}
        for o in self.objects:
            r = got.get(o.name)
            if not r: problems.append(f"{o.name}: missing from the FBX"); continue
            a = [o.matrix_world @ v.co for v in o.data.vertices]; b = [r.matrix_world @ v.co for v in r.data.vertices]
            box = lambda pts: [f(p[k] for p in pts) for k in range(3) for f in (min, max)]
            if len(a) != len(b) or max(abs(x - y) for x, y in zip(box(a), box(b))) > .001: problems.append(f"{o.name}: shape or direction changed")
            if (o.matrix_world.translation - r.matrix_world.translation).length > .001: problems.append(f"{o.name}: pivot moved")
            if not any(n.type == "TEX_IMAGE" and n.image and n.image.packed_file for m in r.data.materials for n in m.node_tree.nodes): problems.append(f"{o.name}: texture not embedded")
        if preview:
            tmp.world = sc.world; tmp.view_settings.view_transform = "Standard"; tmp.render.engine = sc.render.engine; tmp.render.resolution_x, tmp.render.resolution_y = 600, 480
            tmp.collection.objects.link(self.cam); tmp.collection.objects.link(self.sun); tmp.camera = self.cam
            self._shoot(tmp, preview, (-1, 1.1, .6), (self.lo + self.hi) / 2, max(self.hi - self.lo) * 1.15)
        win.scene = sc; bpy.data.scenes.remove(tmp)
        for kind, old in zip(kinds, before):
            for x in [x for x in kind if x not in old]: kind.remove(x)
        return {"file": path, "problems": problems}

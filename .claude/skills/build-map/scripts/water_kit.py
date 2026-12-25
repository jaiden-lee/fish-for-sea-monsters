"""Stud-style water with bones. Used by make_map.py.

A sheet of water is a flat mesh with bones spread over it. In Roblox, src/Client/MapMotion.local.luau pulls the bones a little up,
down and along a flow, which bends the stud picture on it. Keep it calm: the water is a toy sea, not a realistic one.
"""
import math, os
import bpy, numpy as np
from mathutils import Vector, Matrix

TO_BLENDER = Matrix(((1,0,0),(0,0,-1),(0,1,0)))
STUDS_PER_TILE = 72                     # must be even. Bigger hides the repeat


def save_png(path, rgba):
    h, w = rgba.shape[:2]; img = bpy.data.images.new("tmp", w, h, alpha=True); img.alpha_mode = "STRAIGHT"
    img.pixels.foreach_set(np.clip(rgba, 0, 1).astype(np.float32)[::-1].ravel()); img.filepath_raw = path; img.file_format = "PNG"; img.save(); bpy.data.images.remove(img); return path


def rgb(hexcolor): return np.array([int(hexcolor[i:i+2], 16) / 255 for i in (1, 3, 5)])


def draw_studs(img, px, strength=1.):
    """The square stud from stud-modeling on every 2 x 2 studs. px: pixels per stud."""
    h, w = img.shape[:2]; y, x = (np.mgrid[0:h, 0:w] + .5) / px; X, Y = x % 2 - 1, y % 2 - 1; d = np.maximum(abs(X), abs(Y)); k = np.where(d < .57, .06, 0.); edge = (d >= .45) & (d < .57)
    k[edge] = np.where(X + Y < 0, .26, -.16)[edge]; k = (k * strength)[..., None]; img[..., :3] = np.where(k > 0, img[..., :3] + (1 - img[..., :3]) * k, img[..., :3] * (1 + k)); return img


def stud_water(path, shades, tile=STUDS_PER_TILE, n=1024, seed=3):
    """Square studs in patches of blue with a few white and grey ones, like a flat stud sea. It repeats without a seam. shades: [(hex, share, alpha), ...], dark to light."""
    m = tile // 2; j, i = np.mgrid[0:m, 0:m] / m * 2 * np.pi; rng = np.random.default_rng(seed)
    v = np.sin(i + 1.3 * np.sin(j)) + np.sin(2 * j + 1.1 * np.sin(i + 1)) + .7 * np.sin(2 * i - j + 2) + .5 * np.sin(3 * j + 2 * i) + rng.uniform(-.55, .55, (m, m))      # soft bands, so the blocks form patches
    rank = v.ravel().argsort().argsort().reshape(m, m) / m / m; out = np.ones((m, m, 4)); low = 0
    for color, share, alpha in shades: pick = rank >= low - 1e-9; out[pick, :3] = rgb(color); out[pick, 3] = alpha; low += share
    px = n / tile; at = (np.arange(n) / px / 2).astype(int) % m; return save_png(path, draw_studs(out[np.ix_(at, at)], px))


def stud_depth(path, colors, reach, n=1024, strength=.6):
    """The floor of the hole from above, in stud blocks that get darker in steps. colors: [(distance from the middle, hex), ...]."""
    px = n / (2 * reach); y, x = (np.floor(np.mgrid[0:n, 0:n] / px / 2) * 2 + 1) - reach; rng = np.random.default_rng(5); m = reach + 1
    r = np.hypot(x, y) + rng.uniform(-2.2, 2.2, (m, m))[((y + reach) // 2).astype(int), ((x + reach) // 2).astype(int)]; out = np.ones((n, n, 4)); out[..., :3] = rgb(colors[-1][1])
    for d, c in reversed(colors[:-1]): out[r < d, :3] = rgb(c)
    return save_png(path, draw_studs(out, px, strength))


class WaterKit:
    def __init__(self, name, out): self.name, self.out, self.sheets, self.info = name, out, [], {}

    def _object(self, name, verts, faces, uvs, image):
        """verts in Roblox axes around the middle of the map."""
        lo = Vector(min(v[i] for v in verts) for i in range(3)); hi = Vector(max(v[i] for v in verts) for i in range(3)); mid = (lo + hi) / 2
        me = bpy.data.meshes.new(name); me.from_pydata([TO_BLENDER @ (Vector(v) - mid) for v in verts], [], faces); layer = me.uv_layers.new(name="UVMap")
        for poly in me.polygons:
            for loop, v in zip(poly.loop_indices, poly.vertices): layer.data[loop].uv = uvs[v]
        mat = bpy.data.materials.new(name); mat.use_nodes = True; nt = mat.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(image); tex.image.pack(); nt.links.new(tex.outputs["Color"], b.inputs["Base Color"]); nt.links.new(tex.outputs["Alpha"], b.inputs["Alpha"]); me.materials.append(mat); me.update()
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); self.info[name] = dict(center=mid, size=hi - lo, triangles=sum(len(p.vertices) - 2 for p in me.polygons), bones=0); return o, mid

    @staticmethod
    def _rings(radii, parts):
        spots, faces = [], []
        for r in radii: spots.append([(r * math.cos(2 * math.pi * i / parts), r * math.sin(2 * math.pi * i / parts)) for i in range(parts)] if r else [(0., 0.)])
        first = [0]
        for s in spots: first.append(first[-1] + len(s))
        for a in range(len(radii) - 1):
            for i in range(parts):
                j = (i + 1) % parts; B, C = first[a + 1] + i, first[a + 1] + j
                faces.append((first[a], C, B) if len(spots[a]) == 1 else (first[a] + i, first[a] + j, C, B))
        return [p for s in spots for p in s], faces

    def floor(self, name, profile, parts, image):
        """A bowl, or a ring when the first distance isn't 0. profile: [(distance, height), ...] from the middle outward."""
        spots, faces = self._rings([r for r, _ in profile], parts); reach = profile[-1][0]
        ys = np.interp([math.hypot(*p) for p in spots], [r for r, _ in profile], [y for _, y in profile])
        self.sheets.append((self._object(name, [(x, y, z) for (x, z), y in zip(spots, ys)], faces, [(.5 + x / reach / 2, .5 - z / reach / 2) for x, z in spots], image)[0], None))

    def sheet(self, name, radii, parts, bones, still, image):
        """bones: [(distance, how many), ...]. still(distance) is 1 where the water may not move, such as at the shore."""
        spots, faces = self._rings(radii, parts); verts = [(x, .15 * (-1) ** i, z) for i, (x, z) in enumerate(spots)]; o, mid = self._object(name, verts, faces, [(x / STUDS_PER_TILE, -z / STUDS_PER_TILE) for x, z in spots], image)
        # Names must differ between sheets, or the Studio importer mixes up their positions.
        joints = [(f"Edge_{name}", (0., 0.))] + [(f"Flow_{name}_{a}_{i}", (r * math.cos(2 * math.pi * (i + a / 2) / n), r * math.sin(2 * math.pi * (i + a / 2) / n)) if r else (0., 0.)) for a, (r, n) in enumerate(bones) for i in range(n)]
        arm = bpy.data.armatures.new(name + "_Rig"); rig = bpy.data.objects.new(name + "_Rig", arm); bpy.context.scene.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT")
        root = arm.edit_bones.new(f"Root_{name}"); root.head = (0, 0, 0); root.tail = (0, 0, 2)
        for n, (x, z) in joints: b = arm.edit_bones.new(n); b.head = TO_BLENDER @ Vector((x, 0, z)); b.tail = b.head + Vector((0, 0, 2)); b.parent = root
        bpy.ops.object.mode_set(mode="OBJECT"); groups = {n: o.vertex_groups.new(name=n) for n, _ in joints}; moving = joints[1:]
        for i, (x, z) in enumerate(spots):
            hold = min(1, max(0, still(math.hypot(x, z)))); near = sorted((math.hypot(x - a, z - b), n) for n, (a, b) in moving)[:3]; w = [1 / (d + 1.5) ** 2 for d, _ in near]
            if hold > 0: groups[f"Edge_{name}"].add([i], hold, "REPLACE")
            for (d, n), v in zip(near, w):
                if hold < 1: groups[n].add([i], v / sum(w) * (1 - hold), "REPLACE")
        o.parent = rig; o.modifiers.new("Armature", "ARMATURE").object = rig; self.info[name]["bones"] = len(joints) + 1; self.sheets.append((o, rig))

    def place(self, name, pos): self.info[name].setdefault("places", []).append([round(x, 3) for x in pos])

    def preview(self):
        """Puts the sheets where they go, for the pictures only."""
        for o, _ in self.sheets:
            o.parent = None; o.modifiers.clear(); spots = self.info[o.name].get("places", [(0, 0, 0)])
            for n, p in enumerate(spots):
                c = o if n == 0 else o.copy(); c.location = TO_BLENDER @ (Vector(p) + self.info[o.name]["center"])
                if n: bpy.context.scene.collection.objects.link(c)

    def export(self):
        for o in bpy.data.objects: o.select_set(False)
        for o, rig in self.sheets:
            o.select_set(True)
            if rig: rig.select_set(True)
        bpy.context.view_layer.objects.active = self.sheets[0][0]
        bpy.ops.export_scene.fbx(filepath=os.path.join(self.out, self.name + "_Water.fbx"), use_selection=True, object_types={"ARMATURE", "MESH"}, axis_forward="-Z", axis_up="Y", apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS",
            bake_space_transform=False, mesh_smooth_type="FACE", use_triangles=True, use_mesh_modifiers=False, path_mode="COPY", embed_textures=True, add_leaf_bones=False, use_armature_deform_only=False, bake_anim=False)

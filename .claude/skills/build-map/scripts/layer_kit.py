"""Underwater fishing layers. Runs after map_kit.py, through make_layer.py. maps/layers/coral_reef.py is the example.

Players only see a layer through the fishing camera, so nothing here has a hitbox. The camera hangs in front of the hook (+Z) and looks toward -Z
while fishing, so the landmark goes there, at the back. It circles the fish when a catch is shown, so every layer is finished all the way around.
The line hangs down the middle, at x 0, z 0. Y 0 is the top of the layer and -layer.H its bottom.
All numbers in a layer file are model units: studs in the game / layer.scale. Studio makes the finished layer that much bigger.
"""
import json, math, os
import bpy, numpy as np
from mathutils import Vector

LIMITS = dict(triangles=65000, triangles_in_one_half=45000, meshes=90, plain_parts=300, see_through=60)      # a camera looks at one half, back or front, at a time


def value_noise(x, y, z, size, seed=0):
    """Soft random numbers from 0 to 1, for arrays. size: how big the blobs are, in units."""
    def corner(i, j, k):
        h = (i.astype(np.int64) * 374761393 + j.astype(np.int64) * 668265263 + k.astype(np.int64) * 2147483647 + seed * 974634777) & 0xFFFFFFFF
        h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF; return ((h ^ (h >> 16)) & 0xFFFF) / 65535
    p = [np.asarray(a, float) / size for a in (x, y, z)]; b = [np.floor(a) for a in p]; f = [a - c for a, c in zip(p, b)]; f = [a * a * (3 - 2 * a) for a in f]; out = 0
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                out = out + corner(b[0] + i, b[1] + j, b[2] + k) * (f[0] if i else 1 - f[0]) * (f[1] if j else 1 - f[1]) * (f[2] if k else 1 - f[2])
    return out


class Layer(Kit):
    def __init__(self, key, palette, out):
        """palette: up to 36 of (name, hex, style), see Kit."""
        super().__init__(key, palette, out); specs = json.load(open(os.path.join(HERE, "..", "maps", "layers", "layers.json"), encoding="utf-8"))["layers"]
        n = next(i for i, s in enumerate(specs) if s["key"] == key); self.spec = s = specs[n]; k = self.scale = s["scale"]; below = specs[n + 1] if n + 1 < len(specs) else None
        self.H, self.width, self.top, self.bottom = round(s["height"] / k / 4) * 4, s["width"] / k, s["top"] / k, (below["top"] / k if below else None)      # bottom is None for the last layer, which has a floor
        self.clear, self.camera, self.water = s["clear"] / k, s["camera"] / k, s["water"]; self.look = max(self.camera, 38 / k) + 2        # how far from the line a camera ever gets

    def radius(self, y):
        """How far the open water reaches from the line at height y: narrow at the top opening, wide in the belly, narrow again at the bottom."""
        t = np.clip(-np.asarray(y, float) / self.H, 0, 1); ease = lambda a: a * a * (3 - 2 * a); r = self.width / 2
        up = ease(np.clip(t / .22, 0, 1)); down = ease(np.clip((1 - t) / .2, 0, 1)) if self.bottom else 1
        return np.minimum(self.top / 2 + (r - self.top / 2) * up, (self.bottom / 2 + (r - self.bottom / 2) * down) if self.bottom else r)

    def water_at(self, y):
        a, b = (np.array([int(h[i:i+2], 16) for i in (1, 3, 5)]) for h in self.water); return "#%02X%02X%02X" % tuple(int(v) for v in np.round(a + (b - a) * min(1, max(0, -y / self.H))))

    def mix(self, a, b, t):
        """A color between two hex colors."""
        p, q = (np.array([int(h[i:i+2], 16) for i in (1, 3, 5)]) for h in (a, b)); return "#%02X%02X%02X" % tuple(int(v) for v in np.round(p + (q - p) * t))

    def shell(self, x, z0, z1, dark="#0B0716", bands=6):
        """A closed dark box around a layer whose rock has gaps, from -x to x and z0 to z1, so no sky shows. It glows, so no light changes it, and gets darker toward the bottom."""
        H = self.H; put = lambda size, pos, color: self.native("Shell", size, pos, color, material="Neon", group="Shell", shadow=False); w, d, mid = 2 * x + 4, z1 - z0 + 4, (z0 + z1) / 2; color = lambda y: self.mix(self.water_at(y), dark, .45)
        for i in range(bands):
            y = -H * (i + .5) / bands
            for s in (-1, 1): put((2, H / bands, d), (s * (x + 1), y, mid), color(y)); put((w, H / bands, 2), (0, y, (z0 - 1, z1 + 1)[s > 0]), color(y))
        for y in (-1, -H + 1):                                                                       # a lid and a floor, around the openings
            c = color(-H * (.5 if y == -1 else bands - .5) / bands); r = self.width * .4
            for s in (-1, 1): put((x - r, 2, d), (s * (x + r) / 2, y, mid), c); a, b = ((z0, -r), (r, z1))[s > 0]; put((2 * r, 2, b - a), (0, y, (a + b) / 2), c)

    def echo(self, by=180, where=lambda n: True, drop=0):
        """Copies things that float, such as fish, stars and light rays, to another side: turned by degrees around the line. drop: how much lower.
        where gets the placed thing or plain part. Rock isn't checked, so look at the pictures."""
        m = turn(by)
        for things in (self.placed, self.natives):
            for n in [n for n in things if where(n)]:
                own = {k: v + 200 + int(by) if k in ("School", "Together") else v for k, v in n["attributes"].items()}; things.append({**n, "pos": m @ n["pos"] - Vector((0, drop, 0)), "rot": m @ n["rot"], "attributes": own})

    # ---- checks
    def report(self):
        per = {n: i["triangles"] for n, i in self.info.items()}; problems = [f"{n}: {t} triangles, the limit is {MAX_TRIANGLES}" for n, t in per.items() if t > MAX_TRIANGLES]
        total = sum(per[p["piece"]] for p in self.placed); clear = sum(1 for n in self.natives if 0 < n["transparency"] < 1)
        half = lambda front: sum(per[p["piece"]] for p in self.placed if ((p["pos"] + p["rot"] @ Vector(self.info[p["piece"]]["center"])).z > 0) == front); back, front = half(False), half(True)
        for what, count in dict(triangles=total, triangles_in_one_half=max(back, front), meshes=len(self.pieces), plain_parts=len(self.natives), see_through=clear).items():
            if count > LIMITS[what]: problems.append(f"{count} {what}, the limit is {LIMITS[what]}")
        unused = set(self.pieces) - {p["piece"] for p in self.placed}
        if unused: problems.append(f"never placed: {sorted(unused)}")
        blocked = set()                                                              # the middle, and the view from the camera to the hook, stay empty
        def test(name, points):
            for q in points:
                if (math.hypot(q.x, q.z) < self.clear - .01 or (abs(q.x) < self.clear * .7 and 0 < q.z < self.camera + 6)) and -self.H < q.y < 0: blocked.add((name, tuple(round(c) for c in q))); return
        for p in self.placed: test(p["name"], [p["pos"] + p["rot"] @ v for q, _, _ in self.pieces[p["piece"]]["faces"] for v in q + [sum(q, Vector()) / 4]])
        for n in self.natives:
            if n["tag"] != "LayerRay": test(n["name"], [n["pos"] + n["rot"] @ Vector(n["size"][i] * (a, b, c)[i] / 2 for i in range(3)) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1)])
        if blocked: problems.append(f"in the way of the line or the camera: {sorted(blocked)[:12]}")
        return dict(problems=problems, triangles=per, triangles_in_the_layer=total, triangles_back=back, triangles_front=front, meshes=len(self.pieces), placed=len(self.placed), plain_parts=len(self.natives), see_through=clear,
                    studs=dict(height=self.H * self.scale, width=self.spec["width"], top=self.spec["top"]), sizes={n: [round(x, 3) for x in i["size"]] for n, i in self.info.items()})

    # ---- pictures: like the fishing camera, with water that hides what's far away
    def scene(self):
        super().scene(); self.fogs = []
        for mat in bpy.data.materials:
            if not mat.use_nodes: continue
            nt = mat.node_tree; end = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None); bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if not end or not bsdf: continue
            if bsdf.inputs["Alpha"].default_value < 1: mat.surface_render_method = "BLENDED"; continue
            cam = nt.nodes.new("ShaderNodeCameraData"); near = nt.nodes.new("ShaderNodeMath"); near.operation = "SUBTRACT"; near.use_clamp = False; near.inputs[1].default_value = self.camera + 22; pos = nt.nodes.new("ShaderNodeMath"); pos.operation = "MAXIMUM"; pos.inputs[1].default_value = 0; power = nt.nodes.new("ShaderNodeMath"); power.operation = "MULTIPLY"; exp = nt.nodes.new("ShaderNodeMath"); exp.operation = "EXPONENT"; inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1
            fog = nt.nodes.new("ShaderNodeEmission"); mix = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(cam.outputs["View Distance"], near.inputs[0]); nt.links.new(near.outputs[0], pos.inputs[0]); nt.links.new(pos.outputs[0], power.inputs[0]); nt.links.new(power.outputs[0], exp.inputs[0]); nt.links.new(exp.outputs[0], inv.inputs[1])
            nt.links.new(inv.outputs[0], mix.inputs[0]); nt.links.new(bsdf.outputs[0], mix.inputs[1]); nt.links.new(fog.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], end.inputs["Surface"]); self.fogs.append((power, fog))
        def part(name, size, color):
            bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.scale = size; m = bpy.data.materials.new(name); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            b.inputs["Emission Color"].default_value = (*(c ** 2.2 for c in color), 1); b.inputs["Emission Strength"].default_value = 1; b.inputs["Base Color"].default_value = (0, 0, 0, 1); o.data.materials.append(m); return o
        t = bpy.context.scene.world.node_tree; tc = t.nodes.new("ShaderNodeTexCoord"); sep = t.nodes.new("ShaderNodeSeparateXYZ"); self.ramp = ramp = t.nodes.new("ShaderNodeValToRGB"); up = t.nodes.new("ShaderNodeMapRange"); up.inputs["From Min"].default_value = -.8; up.inputs["From Max"].default_value = .8
        t.links.new(tc.outputs["Generated"], sep.inputs[0]); t.links.new(sep.outputs["Z"], up.inputs["Value"]); t.links.new(up.outputs[0], ramp.inputs[0]); t.links.new(ramp.outputs[0], self.seen.inputs[0]); ramp.color_ramp.elements.new(.5)      # water gets lighter toward the surface and darker below
        k = self.scale; self.bobber = part("Bobber", (1.2 / k, 1.2 / k, 1.2 / k), (1, .45, .4)); self.line = part("Line", (.14 / k, .14 / k, 400), (1, .96, .9))

    def shoot(self, file, y=None, eye=None, at=None, fov=70, size=(1280, 720), fog=1.):
        """y: height of the hook, seen by the fishing camera. Or give eye and at. fog=0 shows everything, to check the shapes."""
        hook = Vector((0, y if y is not None else -self.H / 2, 0)); lens = self.camera
        if eye is None: eye, at = hook + Vector((0, 4 / self.scale, lens)), hook - Vector((0, 2 / self.scale, 0))
        lin = lambda h: tuple((int(h[i:i+2], 16) / 255) ** 2.2 for i in (1, 3, 5)); water = lin(self.water_at(hook.y)); far = 1.25 * self.width
        for power, node in self.fogs: power.inputs[1].default_value = -fog / far; node.inputs[0].default_value = (*water, 1)
        light = tuple(c + (1 - c) * .72 for c in water); self.sky.inputs[0].default_value = (*light, 1); self.sky.inputs[1].default_value = .85; 
        for e, c in zip(self.ramp.color_ramp.elements, (lin(self.water_at(hook.y - self.H * .6)), water, lin(self.water_at(hook.y + self.H * .3)))): e.color = (*(c if e.position else tuple(v * .6 for v in c)), 1)
        self.sun.data.energy = 2.1; self.sun.data.use_shadow = False; self.sun.data.color = tuple(c + (1 - c) * .85 for c in water); self.sun.rotation_euler = Vector((.3, .45, -1)).to_track_quat("-Z", "Y").to_euler()
        self.bobber.location = TO_BLENDER @ hook; self.line.location = TO_BLENDER @ (hook + Vector((0, 200, 0)))
        a, b = TO_BLENDER @ Vector(eye), TO_BLENDER @ Vector(at); self.cam.data.type = "PERSP"; self.cam.location = a; self.cam.rotation_euler = (b - a).to_track_quat("-Z", "Y").to_euler()
        self.cam.data.sensor_fit = "VERTICAL"; self.cam.data.angle = math.radians(fov); sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = size; sc.eevee.taa_render_samples = 16
        for o in self.kit_objects: o.hide_render = True
        sc.render.filepath = os.path.join(self.out, file); bpy.ops.render.render(write_still=True)

    def views(self):
        """The pictures every layer gets: the hook near the top, in the middle and near the bottom, one phone, and the whole layer without fog."""
        H = self.H; c = self.camera; turned = lambda name, a, y: dict(file=name + ".png", y=-H * y, eye=turn(a) @ Vector((0, 0, c)) + Vector((0, -H * y + 4 / self.scale, 0)), at=(0, -H * y - 2 / self.scale, 0))      # the camera on another side of the hook
        return [turned("front_top", 180, .2), turned("front", 180, .5), turned("front_bottom", 180, .8), turned("left", 90, .45), turned("right", -90, .55), dict(file="top.png", y=-H * .16), dict(file="middle.png", y=-H * .5), dict(file="bottom.png", y=-H * .84), dict(file="phone.png", y=-H * .62, size=(932, 430)),
                            dict(file="whole.png", eye=(0, -H / 2, H * 1.02 + 40), at=(0, -H / 2, 0), fov=52, size=(900, 1200), fog=.12)]


class Rock:
    """Land for a layer, made of cubes on a grid. Start empty, then fill and carve with masks. Only faces the camera can see become triangles.

        rock = Rock(layer, cell=4); r = np.hypot(rock.x, rock.z)
        rock.fill(r > layer.radius(rock.y) + 14 * (rock.noise(30) - .5), "Rock")
        rock.top("Sand")                 # recolors every cube with open water above it
        rock.build("Wall")
    """
    def __init__(self, layer, cell=4, reach=None):
        self.layer, self.c = layer, cell; r = reach or layer.width / 2 + 24; self.nx = int(math.ceil(r / cell)); self.nz0 = self.nx; self.nz1 = self.nx; self.ny = int(math.ceil(layer.H / cell))
        self.v = np.zeros((2 * self.nx, self.ny, self.nz0 + self.nz1), np.int16)                       # 0 is water. y runs from the bottom up
        self.x, self.y, self.z = np.meshgrid((np.arange(2 * self.nx) - self.nx + .5) * cell, (np.arange(self.ny) + .5) * cell - layer.H, (np.arange(self.nz0 + self.nz1) - self.nz0 + .5) * cell, indexing="ij")

    def noise(self, size, seed=0, stretch=(1, 1, 1)): return value_noise(self.x / stretch[0], self.y / stretch[1], self.z / stretch[2], size, seed)
    def fill(self, mask, color): self.v[mask] = self.layer.index[color] + 1; return self
    def carve(self, mask): self.v[mask] = 0; return self
    def paint(self, mask, color): self.v[mask & (self.v > 0)] = self.layer.index[color] + 1; return self

    def open_above(self, deep=1):
        """Cubes with water within deep cubes above them."""
        s = self.v > 0; out = np.zeros_like(s)
        for d in range(1, deep + 1): up = np.ones_like(s); up[:, :-d] = s[:, d:]; out |= s & ~up
        return out

    def open_below(self, deep=1):
        s = self.v > 0; out = np.zeros_like(s)
        for d in range(1, deep + 1): dn = np.ones_like(s); dn[:, d:] = s[:, :-d]; out |= s & ~dn
        return out

    def top(self, color, deep=1, where=None): return self.paint(self.open_above(deep) & (True if where is None else where), color)
    def under(self, color, deep=1, where=None): return self.paint(self.open_below(deep) & (True if where is None else where), color)

    def prune(self):
        """Removes cubes that float free of the outer rock. Call it before you paint, and before you add things that should float."""
        s = self.v > 0; keep = np.zeros_like(s); keep[0], keep[-1], keep[:, :, 0], keep[:, :, -1] = s[0], s[-1], s[:, :, 0], s[:, :, -1]; count = -1
        while keep.sum() != count:
            count = keep.sum(); k = keep.copy(); k[1:] |= keep[:-1]; k[:-1] |= keep[1:]; k[:, 1:] |= keep[:, :-1]; k[:, :-1] |= keep[:, 1:]; k[:, :, 1:] |= keep[:, :, :-1]; k[:, :, :-1] |= keep[:, :, 1:]; keep = k & s
        self.v[~keep] = 0; return self

    def spots(self, count, gap=10, where=None, seed=1, below=False):
        """Places to put things: (x, y, z) on top of rock with water above, at least gap apart. below=True: on ceilings, for things that hang.
        First come count places at the back and the sides, then as many as fit the front, a bit further apart."""
        ok = (self.open_below() if below else self.open_above()) & (np.hypot(self.x, self.z) > self.layer.clear + 3)
        if where is not None: ok &= where
        back = ok & (self.z < self.layer.camera); front = ok & ~back; found = []; share = min(1, .75 * front.sum() / max(1, back.sum()))
        for half, most, far in ((back, count, gap), (front, count + math.ceil(count * share), gap * 1.15)):
            cells = np.argwhere(half); np.random.default_rng(seed).shuffle(cells)
            for i, j, k in cells:
                if len(found) >= most: break
                p = Vector((self.x[i, j, k], self.y[i, j, k] + (-.5 if below else .5) * self.c, self.z[i, j, k]))
                if all((p - q).length >= far for q in found): found.append(p)
        return found

    def build(self, name, group="Rock"):
        c, lay, v = self.c, self.layer, self.v; quads = []; low = np.array([-self.nx * c, -lay.H, -self.nz0 * c]); step = max(1, int(round(PATCH / c)))
        for nrm, u, w in SIDES:
            a = next(i for i in range(3) if nrm[i]); sign = nrm[a]; other = [i for i in range(3) if i != a]; nb = np.full_like(v, 1); src = [slice(None)] * 3; dst = [slice(None)] * 3
            if sign > 0: src[a], dst[a] = slice(1, None), slice(None, -1)
            else: src[a], dst[a] = slice(None, -1), slice(1, None)
            nb[tuple(dst)] = v[tuple(src)]
            if a == 1:                                                                          # rims around the openings, so no gap shows where two layers meet
                edge = -1 if sign > 0 else 0; opening = lay.top if sign > 0 else lay.bottom
                if opening: nb[:, edge][np.hypot(self.x, self.z)[:, edge] < opening / 2 + 28 / lay.scale + 8] = 0
            show = np.where((v > 0) & (nb == 0), v, 0)
            if a != 1: show[((self.x if a == 0 else self.z) * sign) > lay.look] = 0                # these faces point outward, away from every camera
            for s in range(v.shape[a]):
                sl = [slice(None)] * 3; sl[a] = s; m = show[tuple(sl)].copy(); n0, n1 = m.shape
                for i, j in np.argwhere(m):
                    k = m[i, j]
                    if not k: continue
                    d = e = 1
                    while (j + d) % step and j + d < n1 and m[i, j + d] == k: d += 1
                    while (i + e) % step and i + e < n0 and (m[i + e, j:j + d] == k).all(): e += 1
                    m[i:i + e, j:j + d] = 0; lo, hi = np.zeros(3), np.zeros(3); lo[a] = hi[a] = low[a] + (s + (sign > 0)) * c
                    lo[other[0]], hi[other[0]] = low[other[0]] + i * c, low[other[0]] + (i + e) * c; lo[other[1]], hi[other[1]] = low[other[1]] + j * c, low[other[1]] + (j + d) * c
                    U, W = np.array(u, float), np.array(w, float); mid = (lo + hi) / 2; half = (hi - lo) / 2; hu, hw = abs(U @ half), abs(W @ half)
                    q = [Vector(mid + U * x * hu + W * y * hw) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; s0, t0 = (U @ mid - hu) % PATCH, (W @ mid - hw) % PATCH
                    s0, t0 = (0 if s0 > PATCH - .001 else s0), (0 if t0 > PATCH - .001 else t0)
                    if s0 + 2 * hu > PATCH + .001: s0 = 0
                    if t0 + 2 * hw > PATCH + .001: t0 = 0
                    quads.append((q, [(s0, t0), (s0 + 2 * hu, t0), (s0 + 2 * hu, t0 + 2 * hw), (s0, t0 + 2 * hw)], lay.palette[k - 1][0]))
        def split(qs):                                                                           # halves along the longest side until every piece is small enough
            if 2 * len(qs) <= MAX_TRIANGLES: return [qs]
            mids = np.array([sum(q[0], Vector()) / 4 for q in qs]); a = int(np.argmax(np.ptp(mids, axis=0))); order = np.argsort(mids[:, a], kind="stable"); h = len(qs) // 2
            return split([qs[i] for i in order[:h]]) + split([qs[i] for i in order[h:]])
        back = [sum(q[0], Vector()).z < 0 for q in quads]                                         # back and front apart, so the half behind the camera isn't drawn
        for n, part in enumerate(p for side in (True, False) for half in [[q for q, b in zip(quads, back) if b == side]] if half for p in split(half)):
            who = f"{name}{n + 1:02}"; lay.piece(who).data["faces"].extend(part); lay.place(who, group=group)
        return self

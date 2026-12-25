"""Rigs a stud-modeling creature with an armature, gives it a flowing swim loop and exports it for Roblox.

Use from Blender, with the model's .blend open:
    g = {}; exec(open(r"<repo>/.claude/skills/creature-animation/scripts/sea_rig.py").read(), g)
    rig = g["SeaRig"]("Button", "Fish", out_dir)
    rig.build(); rig.swim(); rig.preview(folder); report = rig.export()

The model's own scene is only read. The rig goes in a new scene called <name>_Animated.
Every creature of one kind gets the same bones, facing the same way, and the same keys,
so one animation uploaded to Roblox plays on all of them.
"""
import bpy, math, os
from mathutils import Vector, Matrix, Quaternion

FPS = 30
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def smooth(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)


def part_name(o): return o.name.split(".")[0]      # Blender adds .001 when two creatures share a file


def around(count):      # tentacles: directions spread evenly in a circle, starting front right
    return [Vector((math.cos(a), math.sin(a), 0)) for a in (math.tau * (i + .5) / count for i in range(count))]


def fin(part, parent, facing, moves, bones=2, lag=.9, delay=0.):
    """A chain of bones that hangs off the spine.
    facing: the way its bones point on every creature of this kind.
    moves: (axis, degrees at the base, degrees added per bone, beats per tail beat, phase).
    lag: how much later each bone moves than the one before it. This is the delayed, flowing part."""
    return dict(part=part, parent=parent, facing=Vector(facing), moves=moves, bones=bones, lag=lag, delay=delay)


def side(part, parent, moves, **more):   # a left and right pair that mirror each other
    return [fin("Right" + part, parent, X, moves, **more),
            fin("Left" + part, parent, -X, [(a, -d, -s, b, p) for a, d, s, b, p in moves], **more)]


# spine: bones from nose to tail. wave: how many S-curves fit on the body. turn: degrees at the nose, middle and tail tip.
# seconds: one tail beat. bob: studs up and down. roll: degrees.
KINDS = {
    "Fish": dict(spine=["Head", "Body", "Spine1", "Spine2", "Tail", "TailTip"], wave=1.0, turn=(6, 12, 38), seconds=1.2, bob=.07, roll=3,
        fins=[fin("DorsalFin", "Spine1", Z, [(Y, 5, 6, 1, 0)], delay=1.2), fin("BellyFin", "Spine1", -Z, [(Y, -5, -6, 1, 0)], delay=1.2),
              *side("Fin", "Body", [(Y, 13, 9, 1, 0), (Z, 8, 4, 1, 1.4)])]),
    "Serpent": dict(spine=["Head", "Body"] + [f"Spine{i}" for i in range(1, 8)] + ["Tail", "TailTip"], wave=1.35, turn=(9, 26, 42), seconds=1.8, bob=.08, roll=4,
        fins=[fin("DorsalFin", "Spine1", Z, [(Y, 6, 7, 1, 0)], delay=1.2), *side("Fin", "Body", [(Y, 14, 10, 1, 0), (Z, 8, 4, 1, 1.4)])]),
    "Ray": dict(spine=["Head", "Body", "Tail", "TailTip"], wave=.7, turn=(1, 2, 16), seconds=2.2, bob=.18, roll=0,
        fins=side("Wing", "Body", [(Y, 11, 7, 1, 0), (X, 3, 2, 1, 1.5)], bones=3, lag=.8)),
    "Kraken": dict(spine=["Head", "Body"], wave=.5, turn=(3, 2, 2), seconds=2.6, bob=.2, roll=2,
        fins=[fin(f"Tentacle{i + 1}", "Body", d, [(Z.cross(d), 9, 5, 1, 0), (Z, 6, 4, 1, 1.5)], bones=4, lag=.75, delay=i * .8)
              for i, d in enumerate(around(8))]),
}


class SeaRig:
    def __init__(self, name, kind, out_dir):
        self.name, self.kind, self.spec, self.out = name, kind, KINDS[kind], out_dir
        self.source = [o for o in bpy.data.scenes[name].objects if o.type == "MESH" and o.parent and o.parent.name == name]
        self.parts = {part_name(o): o for o in self.source}; assert self.source, "no parts found: build the model with stud-modeling first"
        self.fins = [f for f in self.spec["fins"] if f["part"] in self.parts]      # a creature may leave fins out
        known = {f["part"] for f in self.spec["fins"]} | {"Head", "Torso", "Tail"}
        self.unused = [p for p in self.parts if p not in known]                    # these follow the spine only

    # ---- fit the bones to this creature
    def _fit(self):
        pts = [o.location + v.co for o in self.source for v in o.data.vertices]; self.pts = pts
        self.lo = Vector(min(p[k] for p in pts) for k in range(3)); self.hi = Vector(max(p[k] for p in pts) for k in range(3))
        names = self.spec["spine"]; length = self.hi.y - self.lo.y
        head = self.parts["Head"].location.y if "Head" in self.parts else self.hi.y - length / 3
        mid = [n for n in names if n not in ("Head", "Tail", "TailTip")]
        tail = self.parts["Tail"].location.y if "Tail" in self.parts else self.lo.y
        cuts = [self.hi.y] + [head + (tail - head) * i / len(mid) for i in range(len(mid) + 1)]
        if "Tail" in names:
            assert "Tail" in self.parts, "this kind needs a Tail part"
            cuts += [(tail + self.lo.y) / 2, self.lo.y]
        self.cuts = cuts; z = self.parts["Head"].location.z if "Head" in self.parts else (self.lo.z + self.hi.z) / 2
        self.bones = [("Root", None, Vector(), Z, .5)]
        for i, n in enumerate(names):
            a, b = cuts[i], cuts[i + 1]
            at, face = (Vector((0, b, z)), Y) if n == "Head" else (Vector((0, (a + b) / 2 if n == "Body" else a, z)), -Y)
            self.bones.append((n, "Root" if n == "Body" else "Body" if i < 2 or names[i - 1] == "Body" else names[i - 1], at, face, abs(a - b) * (.5 if n == "Body" else 1)))
        self.bones.sort(key=lambda b: {"Root": 0, "Body": 1}.get(b[0], 2))
        for f in self.fins:
            o = self.parts[f["part"]]; rel = [v.co for v in o.data.vertices]; mean = sum(rel, Vector()) / len(rel)
            f["at"] = o.location.copy(); f["dir"] = f["facing"] if abs(f["facing"].z) > .9 else mean.normalized()
            f["len"] = max(p.dot(f["dir"]) for p in rel); f["names"] = [f"{f['part']}{j + 1}" for j in range(f["bones"])]
            for j, n in enumerate(f["names"]):
                step = f["len"] / f["bones"]; self.bones.append((n, f["names"][j - 1] if j else f["parent"], f["at"] + f["dir"] * step * j, f["facing"], step))

    # ---- skin weights come from position alone, so parts never pull apart
    @staticmethod
    def _along(d, cuts, names):
        """Blend between the middles of neighboring bones. At most two bones per point."""
        mids = [(a + b) / 2 for a, b in zip(cuts, cuts[1:])]
        if d <= mids[0]: return {names[0]: 1.}
        for i in range(len(mids) - 1):
            if d < mids[i + 1]: t = smooth((d - mids[i]) / (mids[i + 1] - mids[i])); return {names[i]: 1 - t, names[i + 1]: t}
        return {names[-1]: 1.}

    def _weights(self, part, p):
        cuts = [-c for c in self.cuts]
        near = 2 * cuts[1] - min(cuts[2], cuts[1] + (cuts[1] - cuts[0]))            # keep the face stiff, so eyes don't bend
        w = self._along(-p.y, [near] + cuts[1:], self.spec["spine"])
        f = next((f for f in self.fins if f["part"] == part), None)
        if f:
            d = (p - f["at"]).dot(f["dir"]) / f["len"]; hold = smooth(d / .3)       # the base stays glued to the body
            n = f["bones"]; own = self._along(d, [i / n for i in range(n + 1)], f["names"])
            w = {k: v * (1 - hold) for k, v in w.items()}
            for k, v in own.items(): w[k] = w.get(k, 0) + v * hold
        w = {k: v for k, v in w.items() if v > .001}; total = sum(w.values()); return {k: v / total for k, v in w.items()}

    # ---- build
    def build(self):
        self._fit(); label = self.name + "_Animated"; old = bpy.data.scenes.get(label)
        if old:
            for o in list(old.collection.all_objects): bpy.data.objects.remove(o, do_unlink=True)
            bpy.data.scenes.remove(old)
        for kind in (bpy.data.meshes, bpy.data.armatures, bpy.data.cameras, bpy.data.lights, bpy.data.actions):
            for x in [x for x in kind if not x.users or x.name == f"{self.kind}_Swim"]: kind.remove(x)
        sc = self.scene = bpy.data.scenes.new(label); src = bpy.data.scenes[self.name]; sc.world = src.world
        sc.view_settings.view_transform = "Standard"; sc.render.engine = src.render.engine; sc.render.fps = FPS
        win = bpy.context.window_manager.windows[0]; win.scene = sc
        # one mesh, so Roblox gets one MeshPart that holds every bone
        verts, faces, uvs, weights = [], [], [], []
        for o in self.source:
            base = len(verts); layer = o.data.uv_layers.active.data
            for v in o.data.vertices: p = o.location + v.co; verts.append(p); weights.append(self._weights(part_name(o), p))
            for f in o.data.polygons: faces.append([base + i for i in f.vertices]); uvs += [layer[i].uv.copy() for i in f.loop_indices]
        me = bpy.data.meshes.new(self.name + "_Skin"); me.from_pydata(verts, [], faces); uv = me.uv_layers.new(name="UVMap")
        for i, t in enumerate(uvs): uv.data[i].uv = t
        me.materials.append(self.source[0].data.materials[0]); self.mesh = bpy.data.objects.new(self.name + "_Skin", me); sc.collection.objects.link(self.mesh)
        arm = bpy.data.armatures.new(self.name + "_Rig"); arm.display_type = "STICK"; self.arm = bpy.data.objects.new(self.name + "_Rig", arm)
        self.arm.show_in_front = True; sc.collection.objects.link(self.arm)
        with bpy.context.temp_override(window=win, scene=sc, view_layer=sc.view_layers[0], active_object=self.arm, object=self.arm):
            sc.view_layers[0].objects.active = self.arm; bpy.ops.object.mode_set(mode="EDIT")
            for n, parent, at, face, size in self.bones:
                b = arm.edit_bones.new(n); b.head = at; b.tail = at + face * max(size, .1); b.align_roll(X if abs(face.z) > .9 else Z)
                if parent: b.parent = arm.edit_bones[parent]
                b.use_deform = n != "Root"
            bpy.ops.object.mode_set(mode="OBJECT")
        groups = {n: self.mesh.vertex_groups.new(name=n) for n, *_ in self.bones if n != "Root"}
        for i, w in enumerate(weights):
            for n, v in w.items(): groups[n].add([i], v, "REPLACE")
        self.mesh.parent = self.arm; mod = self.mesh.modifiers.new("Armature", "ARMATURE"); mod.object = self.arm
        self._stage(src); return {"bones": len(self.bones), "names": [b[0] for b in self.bones], "triangles": sum(len(f) - 2 for f in faces), "unused parts": self.unused}

    def _stage(self, src):
        sc = self.scene; sc.render.resolution_x, sc.render.resolution_y = 640, 480
        sun = bpy.data.lights.new("SwimSun", "SUN"); sun.energy = 2.2; sun.angle = .1; o = bpy.data.objects.new("SwimSun", sun); sc.collection.objects.link(o)
        o.rotation_euler = Vector((.5, -.6, -1)).to_track_quat("-Z", "Y").to_euler()
        cam = bpy.data.cameras.new("SwimCam"); cam.type = "ORTHO"; self.cam = bpy.data.objects.new("SwimCam", cam); sc.collection.objects.link(self.cam); sc.camera = self.cam

    # ---- motion. Everything is a sine of the loop, so the end always meets the start
    def _pose(self, u, speed_beats, strength):
        """Rotation in body space for each bone, and the Body's movement. u: 0 to 1 through the loop."""
        s = self.spec; names = s["spine"]; beat = math.tau * speed_beats * u; swell = strength * (1 + .08 * math.sin(math.tau * u))
        turn = {}
        for i, n in enumerate(names):                                             # a wave that travels from nose to tail and grows
            t = i / (len(names) - 1); a, b, c = s["turn"]
            size = a + (b - a) * smooth(t * 2) if t < .5 else b + (c - b) * ((t - .5) * 2) ** 1.4
            turn[n] = math.radians(size) * swell * math.sin(beat - math.tau * s["wave"] * t)
        q = {"Body": Quaternion(Z, turn["Body"]) @ Quaternion(Y, math.radians(s["roll"]) * swell * math.sin(beat - 1.1))
                     @ Quaternion(X, math.radians(1.5) * swell * math.sin(math.tau * u))}
        for i, n in enumerate(names):
            if n != "Body": q[n] = Quaternion(Z, turn[n] - turn["Body" if n == "Head" else names[i - 1]])
        for f in self.fins:
            for j, n in enumerate(f["names"]):
                r = Quaternion()
                for axis, base, add, beats, phase in f["moves"]:                  # each bone repeats the one before it, later and wider
                    r = r @ Quaternion(axis, math.radians(base + add * j) * swell * math.sin(beat * beats - f["delay"] - phase - f["lag"] * j))
                q[n] = r
        move = Vector((-.05 * swell * math.sin(beat - .4), 0, s["bob"] * strength * math.sin(math.tau * u - .6)))
        return q, move

    def swim(self, beats=2, strength=1., seconds=None):
        """A loop of `beats` tail beats. Keep the defaults for the shared animation."""
        self.frames = round((seconds or self.spec["seconds"]) * beats * FPS); sc = self.scene
        act = bpy.data.actions.new(f"{self.kind}_Swim"); self.arm.animation_data_create().action = act; last = {}
        rest = {b.name: b.matrix_local.to_quaternion() for b in self.arm.data.bones}
        for pb in self.arm.pose.bones: pb.rotation_mode = "QUATERNION"
        for fr in range(self.frames + 1):                                         # the last key equals the first, as Roblox loops need
            q, move = self._pose((fr % self.frames) / self.frames, beats, strength)
            for n, r in q.items():
                pb = self.arm.pose.bones[n]; r = rest[n].inverted() @ r @ rest[n]
                if n in last and r.dot(last[n]) < 0: r.negate()
                last[n] = r; pb.rotation_quaternion = r; pb.keyframe_insert("rotation_quaternion", frame=fr)
            pb = self.arm.pose.bones["Body"]; pb.location = rest["Body"].inverted() @ move; pb.keyframe_insert("location", frame=fr)
        sc.frame_start, sc.frame_end = 0, self.frames - 1; sc.frame_set(0)
        return {"frames": self.frames, "seconds": self.frames / FPS}

    # ---- look at it
    def _skin(self, frame):
        self.scene.frame_set(frame); e = self.mesh.evaluated_get(self.scene.view_layers[0].depsgraph); m = e.to_mesh()
        out = [e.matrix_world @ v.co for v in m.vertices]; e.to_mesh_clear(); return out

    def preview(self, folder, views=("top", "three_quarter"), step=2):
        """Numbered pictures of the loop, <view>_000.png and so on. Turn them into a GIF or video to judge the motion."""
        sc = self.scene; w = max(self.hi - self.lo) * 1.3; mid = (self.lo + self.hi) / 2; self.cam.data.ortho_scale = w; self.cam.data.clip_end = w * 10
        for v in views:
            d = Vector({"top": (0, 0, 1), "side": (-1, 0, 0), "front": (0, 1, 0), "three_quarter": (-1, 1.1, .6), "back": (-1, -1.2, .7)}[v]).normalized()
            self.cam.location = mid + d * w * 4; self.cam.rotation_euler = (0, 0, -math.pi / 2) if v == "top" else (-d).to_track_quat("-Z", "Y").to_euler()
            for i, fr in enumerate(range(0, self.frames, step)):
                sc.frame_set(fr); sc.render.filepath = os.path.join(folder, f"{v}_{i:03d}.png"); bpy.ops.render.render(write_still=True, scene=sc.name)
        sc.frame_set(0)

    # ---- check and export
    def check(self):
        bad = []; me = self.mesh.data
        for v in me.vertices:
            w = [g.weight for g in v.groups]
            if not 1 <= len(w) <= 4 or abs(sum(w) - 1) > .001: bad.append("a vertex needs 1 to 4 bones with weights that add up to 1"); break
        if sum(len(p.vertices) - 2 for p in me.polygons) > 20000: bad.append("over 20,000 triangles")
        if any((s - 1).magnitude > 1e-4 if isinstance(s, Vector) else abs(s - 1) > 1e-4 for o in (self.arm, self.mesh) for s in o.scale): bad.append("scale isn't 1")
        shots = [self._skin(f) for f in range(self.frames + 1)]; n = self.frames
        if max((a - b).length for a, b in zip(shots[0], shots[n])) > 1e-4: bad.append("the loop doesn't close")
        # biggest change of speed from one frame to the next, at the seam and everywhere else
        jolt = [max((shots[(f + 1) % n][i] - 2 * shots[f][i] + shots[(f - 1) % n][i]).length for i in range(0, len(shots[0]), 7)) for f in range(n)]
        if jolt[0] > 1.05 * max(jolt[1:]): bad.append("the loop jumps at the seam")
        stretch = max((max((s[a] - s[b]).length for s in shots[::4]) / max(1e-6, (me.vertices[a].co - me.vertices[b].co).length) for a, b in (e.vertices for e in me.edges)))
        if stretch > 1.8: bad.append(f"blocks stretch {stretch:.2f}x: lower the angles or add bones")
        self.scene.frame_set(0); return bad, {"most stretch": round(stretch, 2), "biggest jolt": round(max(jolt), 3), "jolt at seam": round(jolt[0], 3)}

    def export(self):
        """Writes <name>_Swim.fbx (mesh, bones, texture and one animation), loads it back and compares the motion."""
        path = os.path.join(self.out, f"{self.name}_Swim.fbx"); bad, info = self.check(); sc = self.scene; win = bpy.context.window_manager.windows[0]; win.scene = sc
        shots = {f: self._skin(f) for f in range(0, self.frames + 1, max(1, self.frames // 8))}; sc.frame_end = self.frames; sc.frame_set(0)
        with bpy.context.temp_override(window=win, scene=sc, view_layer=sc.view_layers[0]):
            for o in sc.objects: o.select_set(o in (self.arm, self.mesh))
            sc.view_layers[0].objects.active = self.arm
            bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"ARMATURE", "MESH"}, axis_forward="-Z", axis_up="Y",
                apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", bake_space_transform=False, mesh_smooth_type="FACE", use_triangles=True,
                use_mesh_modifiers=False, path_mode="COPY", embed_textures=True, add_leaf_bones=False, use_armature_deform_only=False,
                bake_anim=True, bake_anim_use_all_bones=True, bake_anim_use_nla_strips=False, bake_anim_use_all_actions=False,
                bake_anim_force_startend_keying=True, bake_anim_step=1, bake_anim_simplify_factor=0)
        sc.frame_end = self.frames - 1
        kinds = (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.armatures, bpy.data.actions); before = [set(k) for k in kinds]
        tmp = bpy.data.scenes.new("FBX check"); tmp.render.fps = FPS; win.scene = tmp
        with bpy.context.temp_override(window=win, scene=tmp, view_layer=tmp.view_layers[0]): bpy.ops.import_scene.fbx(filepath=path, anim_offset=0)
        new = [o for o in bpy.data.objects if o not in before[0]]; mesh = next((o for o in new if o.type == "MESH"), None); arm = next((o for o in new if o.type == "ARMATURE"), None)
        clips = [a for a in bpy.data.actions if a not in before[5]]
        if not mesh or not arm: bad.append("the mesh or the bones are missing from the FBX")
        else:
            if {b.name for b in arm.data.bones} != {b[0] for b in self.bones}: bad.append("bones changed in the FBX")
            if not any(i.packed_file for i in bpy.data.images if i not in before[3]) and not any(n.type == "TEX_IMAGE" and n.image and n.image.packed_file for m in mesh.data.materials for n in m.node_tree.nodes): bad.append("texture not embedded")
            worst = 0
            for f, want in shots.items():
                tmp.frame_set(f); e = mesh.evaluated_get(tmp.view_layers[0].depsgraph); m = e.to_mesh()
                worst = max(worst, max((e.matrix_world @ v.co - p).length for v, p in zip(m.vertices, want))) if len(m.vertices) == len(want) else 99; e.to_mesh_clear()
            info["motion difference after reload"] = round(worst, 4); info["animations in file"] = len(clips)
            if worst > .02: bad.append("the motion or direction changed in the FBX")
        win.scene = sc; bpy.data.scenes.remove(tmp)
        for kind, old in zip(kinds, before):
            for x in [x for x in kind if x not in old]: kind.remove(x)
        return {"file": path, "problems": bad, **info}

    def keys(self):
        """Every rotation in the loop, to compare two creatures of one kind."""
        out = {}
        for f in range(0, self.frames, 6):
            self.scene.frame_set(f)
            for pb in self.arm.pose.bones: out[f, pb.name] = tuple(round(x, 5) for x in (*pb.rotation_quaternion, *pb.location))
        self.scene.frame_set(0); return out

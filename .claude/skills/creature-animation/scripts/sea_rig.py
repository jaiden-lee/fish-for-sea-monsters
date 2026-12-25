"""Rigs a stud-modeling creature with an armature, gives it a flowing swim loop and exports it for Roblox.

Use from Blender, with the model's .blend open:
    g = {}; exec(open(r"<repo>/.claude/skills/creature-animation/scripts/sea_rig.py").read(), g)
    rig = g["SeaRig"]("Button", "Fish", out_dir)
    rig.build(); rig.swim(); rig.preview(folder); report = rig.export()

export() writes one file, <name>.fbx, with the model and its animation inside. The animation is called <name>Swim.
The model's own scene is only read. The rig goes in a new scene called <name>_Animated.
Every creature of one kind gets the same bones, facing the same way, and the same keys,
so one animation uploaded to Roblox plays on all of them.
"""
import bpy, math, os
import numpy as np
from mathutils import Vector, Matrix, Quaternion

FPS = 30
MAX_TRIANGLES = 1200      # the hard limit, unless the model's scene says otherwise: stud_blocks.py sets it higher for Secret and Forgotten creatures
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def smooth(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)


def part_name(o): return o.name.split(".")[0]      # Blender adds .001 when two creatures share a file


def around(count):      # tentacles: directions spread evenly in a circle, starting front right
    return [Vector((math.cos(a), math.sin(a), 0)) for a in (math.tau * (i + .5) / count for i in range(count))]


def stroke(x): return math.sin(x + .4 * math.sin(x))      # like a sine, but it swings one way faster than it comes back
def feather(x): return .5 - .5 * math.cos(x)                # 0 during the push, 1 while the fin comes forward
def clap(x): return -feather(x - .6 * math.sin(x))          # 0 is open as modeled, then a gentle close and open


# Moving parts come in four shapes. A move is (axis, degrees, phase), plus its own wave if it needs one. A later phase moves later.
def pulse(x): return .5 - .5 * math.cos(x + .7 * (1 - math.cos(x)))       # 0 relaxed, 1 squeezed: in during a third of the beat, then a slow glide back


def path(beats, *stops):
    """A wave for one-off moments in a longer loop, such as a lid that opens once. stops: (beat, value), in order. It eases from each
    stop to the next, and from the last back to the first. Set the kind's `beats` to the same number."""
    def wave(x):
        t = x / math.tau % beats; after = [*stops, (stops[0][0] + beats, stops[0][1])]
        if t < stops[0][0]: t += beats
        for (a, v), (b, w) in zip(after, after[1:]):
            if t <= b: return v + (w - v) * smooth((t - a) / (b - a) if b > a else 1)
    wave.steady = True; return wave


def spin(beats, turns=1):
    """A wave that keeps turning the same way: use it with 360 degrees. turns: whole turns in one loop."""
    wave = lambda x: x / math.tau / beats * turns; wave.steady = True; return wave


def limb(part, parent, facing, moves, bones=3, lag=.8, delay=0.):
    """A chain, for wings and tentacles. moves: (axis, degrees at the base, degrees added per bone, phase)."""
    return dict(part=part, shape="limb", facing=Vector(facing), wave=math.sin, bones=[
        dict(name=f"{part}{j + 1}", parent=f"{part}{j}" if j else parent, moves=[(a, d + add * j, p + delay + lag * j) for a, d, add, p in moves]) for j in range(bones)])


def ripple(part, parent, facing, degrees, lag=.9, delay=1.):
    """A thin fin along the back or belly. Its rays stand in a row, and a wave runs through them from front to back.
    degrees: how far each ray leans to the side, front ray first. Front rays are stiff, back rays are loose."""
    facing = Vector(facing)
    return dict(part=part, shape="ripple", facing=facing, wave=math.sin, bones=[
        dict(name=f"{part}{j + 1}", parent=parent, moves=[(Y if facing.z > .5 or facing.x < -.5 else -Y, d, delay + lag * j)]) for j, d in enumerate(degrees)])


def hinge(part, parent, facing, moves, slides=()):
    """One stiff piece that turns at its origin: a jaw, a pincer, a shell lid. moves: (axis, degrees, phase, wave).
    slides: (axis, studs, phase, wave), for a piece that also moves in and out, such as a coin or a button."""
    return dict(part=part, shape="hinge", facing=Vector(facing), wave=math.sin, bones=[dict(name=part, parent=parent, moves=moves, slides=slides)])


def pair(make, part, parent, facing, moves, **more):
    """A right and a left limb or hinge that mirror each other. Write the moves for the right side."""
    f = Vector(facing); flip = [(a, *([-d for d in r[:-1]] + [r[-1]] if a != X else r)) if make is limb else (a, r[0] if a == X else -r[0], *r[1:]) for a, *r in moves]
    left = parent.replace("Right", "Left"); return [make("Right" + part, parent, f, moves, **more), make("Left" + part, left, Vector((-f.x, f.y, f.z)), flip, **more)]


def ring(part, parent, axis, first, tilt, count, levels):
    """One round skin that opens and closes, for a jellyfish bell or a webbed cloak. `count` chains of bones fan out from the part's
    origin, around `axis`. Chain 1 points along `first`, and tilt is how many degrees each one leans toward the axis.
    levels: (degrees, phase, wave) for each bone in a chain, inner one first. More degrees closes the ring."""
    axis = Vector(axis).normalized(); a = Vector(first); a = (a - axis * a.dot(axis)).normalized(); b = axis.cross(a); out = []
    for i in range(count):
        q = math.tau * i / count; side = a * math.cos(q) + b * math.sin(q); d = side * math.cos(math.radians(tilt)) + axis * math.sin(math.radians(tilt))
        out.append(dict(part=part, shape="hinge", ring=(axis, a, b, count), facing=d, wave=math.sin, bones=[
            dict(name=f"{part}{i + 1}{'ABCD'[j]}", parent=f"{part}{i + 1}{'ABCD'[j - 1]}" if j else parent, moves=[(side.cross(axis), *move)]) for j, move in enumerate(levels)]))
    return out


def paddles(part, parent, row=22, twist=32, lift=5, bend=(13, 20), lag=(.8, 1.35), apart=.3):
    """A pair of side fins that row like oars. The fin pushes back fast and broadside, then tilts its top edge
    forward and slices back slowly.
    The top edge leads and the bottom edge trails, so the fin curls like cloth. apart: how far out of step the two sides are."""
    out = []
    for name, m, late in (("Right", 1, 0), ("Left", -1, apart)):
        n = name + part; length = Vector((.75 * m, -.66, 0)).normalized()
        out.append(dict(part=n, shape="paddle", facing=X * m, wave=lambda x: -stroke(x), bones=[
            dict(name=n + "1", parent=parent, moves=[(Z, row * m, late), (length, -twist * m, late, feather), (Y, -lift * m, late + .8)]),
            dict(name=n + "Top", parent=n + "1", moves=[(Z, bend[0] * m, late + lag[0])]),
            dict(name=n + "Bottom", parent=n + "1", moves=[(Z, bend[1] * m, late + lag[1])])]))
    return out


MOUTH = [hinge("Jaw", "Head", Y, [(X, -7, 0, feather)]), *pair(limb, "Whisker", "Head", X, [(Z, 8, 6, 0), (Y, 6, 5, 1)], bones=2),
         limb("Lure", "Head", Z, [(X, 6, 5, 0), (Y, 7, 6, .7)])]

# Every part except Head, Torso and Tail is optional, so a kind can list more parts than most creatures have.
# spine: bones from nose to tail. wave: how many S-curves fit on the body. turn: degrees at the nose, middle and tail tip.
# axis: what the body bends around. Z bends side to side like a fish, X bends up and down like a slug or a dolphin.
# head: extra moves for the head. lobes: how much later the top and bottom of the tail fin move than its middle.
# seconds: one tail beat. beats: whole beats in the loop, 2 if left out. bob: studs. roll: degrees.
KINDS = {
    "Fish": dict(spine=["Head", "Body", "Spine1", "Spine2", "Tail", "TailTip"], wave=1.0, turn=(6, 12, 38), lobes=(.5, .75), seconds=1.2, bob=.07, roll=3,
        fins=[ripple("DorsalFin", "Spine1", Z, (6, 14, 24)), ripple("BellyFin", "Spine1", -Z, (8, 18)), *paddles("Fin", "Body"),
              ripple("BackFin", "Spine2", Z, (10, 20), delay=1.7), ripple("AnalFin", "Spine2", -Z, (10, 20), delay=1.7),
              *pair(limb, "Pelvic", "Body", -Z, [(X, 8, 6, .5), (Y, -6, -4, 1.2)], bones=2),
              *pair(limb, "RearPelvic", "Spine2", -Z, [(X, 7, 5, 1.6), (Y, -6, -4, 2.2)], bones=2), *MOUTH]),
    "Serpent": dict(spine=["Head", "Body"] + [f"Spine{i}" for i in range(1, 8)] + ["Tail", "TailTip"], wave=1.35, turn=(9, 26, 42), lobes=(.5, .75), seconds=1.8, bob=.08, roll=4,
        fins=[ripple("DorsalFin", "Spine1", Z, (6, 14, 24)), *paddles("Fin", "Body"), *MOUTH]),
    "Ray": dict(spine=["Head", "Body", "Tail", "TailTip"], wave=.7, turn=(1, 2, 16), lobes=None, seconds=2.2, bob=.18, roll=0,
        fins=pair(limb, "Wing", "Body", X, [(Y, 11, 7, 0), (X, 3, 2, 1.5)])),
    "Kraken": dict(spine=["Head", "Body"], wave=.5, turn=(3, 2, 2), lobes=None, seconds=2.6, bob=.2, roll=2,
        fins=[limb(f"Tentacle{i + 1}", "Body", d, [(Z.cross(d), 9, 5, 0), (Z, 6, 4, 1.5)], bones=4, lag=.75, delay=i * .8) for i, d in enumerate(around(8))]),
    # Front flippers beat like wings, back flippers steer one after the other. The shell never bends.
    "Turtle": dict(spine=["Head", "Body"], wave=0, turn=(0, 0, 0), head=[(X, 4, 1.2), (Z, 4, .4)], lobes=None, seconds=1.7, bob=.12, roll=2,
        fins=[*pair(limb, "Flipper", "Body", X, [(Y, -17, -6, 0), (X, 9, 3, 1.4), (Z, 7, 3, .8)], lag=.7),
              limb("RightBackFlipper", "Body", X, [(Z, 9, 5, 0), (Y, -5, -3, 1)], bones=2), limb("LeftBackFlipper", "Body", -X, [(Z, 9, 5, 0), (Y, 5, 3, 1)], bones=2),
              limb("Tail", "Body", -Y, [(Z, 6, 5, 0)], bones=2)]),
    # Legs step in turn. Claws, pincers and eye stalks sway. Leg 1 is the front one.
    "Crab": dict(spine=["Head", "Body"], wave=0, turn=(0, 0, 0), lobes=None, seconds=1.1, bob=.06, roll=2,
        fins=[*(limb(f"{side}Leg{i + 1}", "Body", X * m, [(Z, 11 * m, 3 * m, i * 1.6 + late), (Y, -7 * m, -7 * m, i * 1.6 + late + 1.57)], bones=2, lag=.5)
                for side, m, late in (("Right", 1, 0), ("Left", -1, math.pi)) for i in range(4)),
              *pair(limb, "Claw", "Body", Y, [(X, 5, 4, .6), (Z, 5, 3, 0)], bones=2), *pair(hinge, "Pincer", "RightClaw2", Y, [(X, -13, .4, feather)]),
              *pair(limb, "Eye", "Body", Z, [(Y, 5, 4, .5), (X, 4, 3, 1.2)], bones=2), *pair(limb, "Whisker", "Body", Y, [(Z, 7, 6, 0), (X, 5, 5, 1)], bones=2)]),
    # The lid is modeled open and claps slowly. Its origin is the hinge at the back.
    "Clam": dict(spine=["Head", "Body"], wave=0, turn=(0, 0, 0), lobes=None, seconds=2.0, bob=.15, roll=2,
        fins=[hinge("TopShell", "Body", Y, [(X, 16, 0, clap)]), hinge("Pearl", "Body", Z, [(Y, 5, .8), (X, 4, 0)])]),
    # Arm1 points forward (+Y). The rest go counterclockwise, seen from above.
    "Star": dict(spine=["Head", "Body"], wave=0, turn=(0, 0, 0), lobes=None, seconds=2.2, bob=.12, roll=2,
        fins=[limb(f"Arm{i + 1}", "Body", d, [(-Z.cross(d), 6, 7, 0), (Z, 3, 3, 1.3)], lag=.7, delay=i * math.tau / 5)
              for i, d in enumerate(Vector((-math.sin(math.tau * k / 5), math.cos(math.tau * k / 5), 0)) for k in range(5))]),
    # The body bends up and down and the side frills ripple from front to back.
    "Slug": dict(spine=["Head", "Body", "Spine1", "Spine2", "Tail", "TailTip"], axis=X, wave=1.0, turn=(3, 6, 14), lobes=None, seconds=1.8, bob=.06, roll=2,
        fins=[ripple("RightFrill", "Body", X, (14, 18, 20), lag=1.4), ripple("LeftFrill", "Body", -X, (14, 18, 20), lag=1.4),
              *pair(limb, "Feeler", "Head", Z, [(X, 6, 7, .4), (Y, 5, 5, 0)], bones=2), limb("Gills", "Spine1", Z, [(X, 5, 7, 1), (Y, 5, 6, 0)], bones=2)]),
}
# A round, stiff fish: only the tail and the fins do the work.
KINDS["Puffer"] = {**KINDS["Fish"], "turn": (3, 3, 32), "roll": 5, "bob": .1}
# A crab with a tail that flicks up and down.
KINDS["Lobster"] = {**KINDS["Crab"], "spine": ["Head", "Body", "Tail", "TailTip"], "axis": X, "wave": .4, "turn": (1, 1, 16), "seconds": 1.3}

# A jellyfish: the bell squeezes in and glides open, the body rises after each squeeze, and the ribbons trail late.
KINDS["Jellyfish"] = dict(spine=["Head", "Body"], wave=0, turn=(0, 0, 0), lobes=None, seconds=2.4, bob=.12, roll=2, rise=(.55, 1.3, pulse),
    fins=[*ring("Bell", "Body", -Z, Y, 25, 8, [(12, 0, pulse), (15, .45, pulse)]),
          *[limb(f"Ribbon{i + 1}", "Body", -Z, [(X, 3, 6, .4), (Y, 5, 4, 1.7), (Z, 3, 2, 1)], bones=4, lag=.95, delay=1.2 + (i * 1.9) % 2.6) for i in range(8)]])


class SeaRig:
    def __init__(self, name, kind, out_dir):
        """kind: a name from KINDS, or a dict like the ones in it for a creature that needs its own."""
        self.name, self.kind, self.out = name, kind if isinstance(kind, str) else name, out_dir; self.spec = kind if isinstance(kind, dict) else KINDS[kind]; self.clip = name + "Swim"
        self.source = [o for o in bpy.data.scenes[name].objects if o.type == "MESH" and o.parent and o.parent.name == name]
        self.parts = {part_name(o): o for o in self.source}; assert self.source, "no parts found: build the model with stud-modeling first"
        self.fins = [dict(f) for f in self.spec["fins"] if f["part"] in self.parts]    # a creature may leave fins out
        known = {f["part"] for f in self.spec["fins"]} | {"Head", "Torso", "Tail"}
        self.wide = {}
        self.unused = [p for p in self.parts if p not in known]                    # these follow the spine only

    # ---- fit the bones to this creature
    def _fit(self):
        pts = [o.location + v.co for o in self.source for v in o.data.vertices]; self.pts = pts
        self.lo = Vector(min(p[k] for p in pts) for k in range(3)); self.hi = Vector(max(p[k] for p in pts) for k in range(3))
        names = self.spec["spine"]; length = self.hi.y - self.lo.y
        head = self.parts["Head"].location.y if "Head" in self.parts else self.hi.y - length / 3
        mid = [n for n in names if n not in ("Head", "Tail", "TailTip")]
        tail = self.parts["Tail"].location.y if "Tail" in names and "Tail" in self.parts else self.lo.y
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
        if self.spec["lobes"]:                                                    # top and bottom of the tail fin
            tail = [o.location.z + v.co.z for o in [self.parts["Tail"]] for v in o.data.vertices]; self.tail_z = ((min(tail) + max(tail)) / 2, (max(tail) - min(tail)) / 2)
            for n, up in (("TailTop", 1), ("TailBottom", -1)):
                self.bones.append((n, "Tail", Vector((0, cuts[-2], self.tail_z[0] + up * self.tail_z[1] * .6)), -Y, cuts[-2] - cuts[-1]))
        for f in self.fins:
            o = self.parts[f["part"]]; rel = [v.co for v in o.data.vertices]; assert rel, f"{f['part']} has no blocks: make it thicker, or use smaller blocks"; mean = sum(rel, Vector()) / len(rel)
            f["at"] = o.location.copy(); f["dir"] = f["facing"] if f["shape"] in ("ripple", "hinge") else mean.normalized()
            f["len"] = max(.05, max(p.dot(f["dir"]) for p in rel)); f["names"] = [b["name"] for b in f["bones"]]; f["parent"] = f["bones"][0]["parent"]; n = len(f["names"])
            f["up"] = (Z - f["dir"] * Z.dot(f["dir"])).normalized(); up = [p.dot(f["up"]) for p in rel]; f["mid"] = ((min(up) + max(up)) / 2, (max(up) - min(up)) / 2)
            f["front"], f["back"] = max(p.y for p in rel), min(p.y for p in rel)
            for j, b in enumerate(f["bones"]):
                step = f["len"] / n; at = f["at"] + f["dir"] * step * j
                if f["shape"] == "ripple": at = f["at"] + Y * (f["front"] + (f["back"] - f["front"]) * (j + .5) / n); step = f["len"]
                if f["shape"] == "paddle":
                    step = f["len"] / 2; at = f["at"] + (f["dir"] * step + f["up"] * (f["mid"][0] + f["mid"][1] * (.5 if j == 1 else -.5)) if j else Vector())
                self.bones.append((b["name"], b["parent"], at, f["facing"], step))

    # ---- skin weights come from position alone, so parts never pull apart
    @staticmethod
    def _along(d, cuts, names):
        """Blend between the middles of neighboring bones. At most two bones per point."""
        mids = [(a + b) / 2 for a, b in zip(cuts, cuts[1:])]
        if d <= mids[0]: return {names[0]: 1.}
        for i in range(len(mids) - 1):
            if d < mids[i + 1]: t = smooth((d - mids[i]) / (mids[i + 1] - mids[i])); return {names[i]: 1 - t, names[i + 1]: t}
        return {names[-1]: 1.}

    def _ring(self, chains, part, p):
        """A round skin blends between the two nearest chains, so it squeezes smoothly without seams."""
        axis, a, b, count = chains[0]["ring"]; at = chains[0]["at"]; flat = lambda v: v - axis * v.dot(axis)
        if part not in self.wide: self.wide[part] = max(flat(v.co).length for v in self.parts[part].data.vertices)
        rel = flat(p - at); turn = math.atan2(rel.dot(b), rel.dot(a)) / math.tau * count % count
        i = int(turn) % count; t = smooth(turn - int(turn)); n = len(chains[0]["names"]); w = {}
        x = rel.length / self.wide[part] * n; j = min(int(x), n); k = x - int(x) if j < n else 0       # 0 is the parent, then each bone of the chain
        for share, chain in ((1 - t, chains[i]), (t, chains[(i + 1) % count])):
            names = [chain["parent"]] + chain["names"]
            for name, v in ((names[j], share * (1 - k)), (names[min(j + 1, n)], share * k)): w[name] = w.get(name, 0) + v
        w = {q: v for q, v in w.items() if v > .001}; total = sum(w.values()); return {q: v / total for q, v in w.items()}

    def _weights(self, part, p):
        chains = [f for f in self.fins if f["part"] == part and "ring" in f]
        if chains: return self._ring(chains, part, p)
        cuts = [-c for c in self.cuts]
        near = 2 * cuts[1] - min(cuts[2], cuts[1] + (cuts[1] - cuts[0]))            # keep the face stiff, so eyes don't bend
        w = self._along(-p.y, [near] + cuts[1:], self.spec["spine"])
        if part == "Tail" and self.spec["lobes"] and "TailTip" in w:
            h = (p.z - self.tail_z[0]) / self.tail_z[1]; share = w["TailTip"] * smooth((abs(h) - .1) / .8)
            w["TailTip"] -= share; w["TailTop" if h > 0 else "TailBottom"] = share
        f = next((f for f in self.fins if f["part"] == part), None)
        if f:
            rel = p - f["at"]; d = rel.dot(f["dir"]) / f["len"]; names = f["names"]; n = len(names)
            if f["shape"] == "hinge": return {names[0]: 1.}
            if f["parent"] not in self.spec["spine"]: w = {f["parent"]: 1.}         # grows out of another limb
            if f["shape"] == "ripple":                                              # bends more toward the edge instead of hinging
                hold = smooth(d / .95); own = self._along((f["front"] - rel.y) / (f["front"] - f["back"]), [i / n for i in range(n + 1)], names)
            elif f["shape"] == "paddle":                                            # a stiff base, then a loose top and bottom edge
                hold = smooth(d / .3); tip = smooth((d - .3) / .65); low = smooth(.5 - (rel.dot(f["up"]) - f["mid"][0]) / f["mid"][1] * .6)
                own = {names[0]: 1 - tip, names[1]: tip * (1 - low), names[2]: tip * low}
            else: hold = smooth(d / .3); own = self._along(d, [i / n for i in range(n + 1)], names)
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
            for x in [x for x in kind if not x.users or x.name in (self.clip, f"{self.kind}_Swim")]: kind.remove(x)
        sc = self.scene = bpy.data.scenes.new(label); src = bpy.data.scenes[self.name]; sc.world = src.world
        sc.view_settings.view_transform = "Standard"; sc.render.engine = "BLENDER_WORKBENCH"; sc.display.shading.light = "STUDIO"; sc.display.shading.color_type = "TEXTURE"; sc.display.shading.show_cavity = True; sc.render.fps = FPS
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
        s = self.spec; names = s["spine"]; bend = s.get("axis", Z); beat = math.tau * speed_beats * u; swell = strength * (1 + .08 * math.sin(math.tau * u))
        turn = {}; slide = {}; a, b, c = s["turn"]
        for i, n in enumerate(names):                                             # a wave that travels from nose to tail and grows
            t = i / (len(names) - 1); size = a + (b - a) * smooth(t * 2) if t < .5 else b + (c - b) * ((t - .5) * 2) ** 1.4
            turn[n] = math.radians(size) * swell * math.sin(beat - math.tau * s["wave"] * t)
        q = {"Body": Quaternion(bend, turn["Body"]) @ Quaternion(Y, math.radians(s["roll"]) * swell * math.sin(beat - 1.1))
                     @ Quaternion(X, math.radians(1.5) * swell * math.sin(math.tau * u))}
        for i, n in enumerate(names):
            if n != "Body": q[n] = Quaternion(bend, turn[n] - turn["Body" if n == "Head" else names[i - 1]])
        for axis, degrees, late in s.get("head", ()): q["Head"] = q["Head"] @ Quaternion(axis, math.radians(degrees) * swell * math.sin(beat - late))
        if s["lobes"]:                                                            # the tail fin's edges trail its middle
            for n, late in zip(("TailTop", "TailBottom"), s["lobes"]):
                q[n] = Quaternion(Z, math.radians(c) * swell * math.sin(beat - math.tau * s["wave"] - late) - turn["Tail"])
        for f in self.fins:
            for b in f["bones"]:
                r = Quaternion()
                for axis, degrees, late, *own in b["moves"]:
                    wave = (own or [f["wave"]])[0]; r = r @ Quaternion(axis, math.radians(degrees) * (1 if hasattr(wave, "steady") else swell) * wave(beat - late))
                q[b["name"]] = r
                if b.get("slides"): slide[b["name"]] = sum((Vector(axis) * studs * wave(beat - late) for axis, studs, late, wave in b["slides"]), Vector())
        move = Vector((-.05 * swell * math.sin(beat - .4), 0, s["bob"] * strength * math.sin(math.tau * u - .6)))
        if "rise" in s: studs, late, wave = s["rise"]; move.z += studs * strength * (wave(beat - late) - .5)      # lifts once per beat
        return q, move, slide

    def swim(self, beats=None, strength=1., seconds=None):
        """A loop of `beats` tail beats. Keep the defaults for the shared animation."""
        beats = beats or self.spec.get("beats", 2); assert beats == int(beats), "a loop needs whole beats"
        self.frames = round((seconds or self.spec["seconds"]) * beats * FPS); sc = self.scene
        act = bpy.data.actions.new(self.clip); self.arm.animation_data_create().action = act; last = {}
        rest = {b.name: b.matrix_local.to_quaternion() for b in self.arm.data.bones}
        for pb in self.arm.pose.bones: pb.rotation_mode = "QUATERNION"
        for fr in range(self.frames + 1):                                         # the last key equals the first, as Roblox loops need
            q, move, slide = self._pose((fr % self.frames) / self.frames, beats, strength)
            for n, r in q.items():
                pb = self.arm.pose.bones[n]; r = rest[n].inverted() @ r @ rest[n]
                if n in last and r.dot(last[n]) < 0: r.negate()
                last[n] = r; pb.rotation_quaternion = r; pb.keyframe_insert("rotation_quaternion", frame=fr)
            for n, v in slide.items(): pb = self.arm.pose.bones[n]; pb.location = rest[n].inverted() @ v; pb.keyframe_insert("location", frame=fr)
            pb = self.arm.pose.bones["Body"]; pb.location = rest["Body"].inverted() @ move; pb.keyframe_insert("location", frame=fr)
        sc.frame_start, sc.frame_end = 0, self.frames - 1; sc.frame_set(0)
        return {"frames": self.frames, "seconds": self.frames / FPS}

    # ---- look at it
    def _skin(self, frame):
        self.scene.frame_set(frame); e = self.mesh.evaluated_get(self.scene.view_layers[0].depsgraph); m = e.to_mesh()
        out = [e.matrix_world @ v.co for v in m.vertices]; e.to_mesh_clear(); return out

    def _points(self, frame):
        """Like _skin, but as a numpy array, which long loops need."""
        self.scene.frame_set(frame); e = self.mesh.evaluated_get(self.scene.view_layers[0].depsgraph); m = e.to_mesh(); out = np.empty(len(m.vertices) * 3, np.float32)
        m.vertices.foreach_get("co", out); e.to_mesh_clear(); w = np.array(e.matrix_world); return out.reshape(-1, 3) @ w[:3, :3].T.astype(np.float32) + w[:3, 3].astype(np.float32)

    def preview(self, folder, views=("top", "three_quarter"), step=2, frames=None):
        """Numbered pictures of the loop, <view>_000.png and so on. Turn them into a GIF or video to judge the motion."""
        sc = self.scene; d = self.hi - self.lo; w = max(d.y, d.x * 1.33, d.z * 1.33) * 1.3; mid = (self.lo + self.hi) / 2; self.cam.data.ortho_scale = w; self.cam.data.clip_end = w * 10
        for v in views:
            d = Vector({"top": (0, 0, 1), "side": (-1, 0, 0), "front": (0, 1, 0), "three_quarter": (-1, 1.1, .6), "back": (-1, -1.2, .7)}[v]).normalized()
            self.cam.location = mid + d * w * 4; self.cam.rotation_euler = (0, 0, -math.pi / 2) if v == "top" else (-d).to_track_quat("-Z", "Y").to_euler()
            for i, fr in enumerate(frames or range(0, self.frames, step)):
                sc.frame_set(fr); sc.render.filepath = os.path.join(folder, f"{v}_{i:03d}.png"); bpy.ops.render.render(write_still=True, scene=sc.name)
        sc.frame_set(0)

    # ---- check and export
    def check(self):
        bad = []; me = self.mesh.data
        for v in me.vertices:
            w = [g.weight for g in v.groups]
            if not 1 <= len(w) <= 4 or abs(sum(w) - 1) > .001: bad.append("a vertex needs 1 to 4 bones with weights that add up to 1"); break
        tris = sum(len(p.vertices) - 2 for p in me.polygons)
        most = bpy.data.scenes[self.name].get("max_triangles", MAX_TRIANGLES)
        if tris > most: bad.append(f"{tris} triangles, the hard limit is {most}")
        if any((s - 1).magnitude > 1e-4 if isinstance(s, Vector) else abs(s - 1) > 1e-4 for o in (self.arm, self.mesh) for s in o.scale): bad.append("scale isn't 1")
        shots = [self._points(f) for f in range(self.frames + 1)]; n = self.frames
        size = lambda v: np.sqrt((v * v).sum(-1))
        if size(shots[0] - shots[n]).max() > 1e-4: bad.append("the loop doesn't close")
        # biggest change of speed from one frame to the next, at the seam and everywhere else
        jolt = [float(size((shots[(f + 1) % n] - 2 * shots[f] + shots[(f - 1) % n])[::7]).max()) for f in range(n)]
        if jolt[0] > 1.05 * max(jolt[1:]): bad.append("the loop jumps at the seam")
        ends = np.array([e.vertices[:] for e in me.edges]); rest = np.array([v.co[:] for v in me.vertices]); a, b = ends.T
        ratio = np.max([size(s[a] - s[b]) for s in shots[::4]], axis=0) / np.maximum(1e-6, size(rest[a] - rest[b])); stretch, spot = float(ratio.max()), int(a[ratio.argmax()])
        where = ", ".join(self.mesh.vertex_groups[g.group].name for g in me.vertices[spot].groups)
        if stretch > 1.8: bad.append(f"blocks stretch {stretch:.2f}x at {where}: lower the angles, or make that part longer or thinner")
        self.scene.frame_set(0); return bad, {"most stretch": round(stretch, 2), "stretch at": where, "biggest jolt": round(max(jolt), 3), "jolt at seam": round(jolt[0], 3)}

    def export(self):
        """Writes <name>.fbx (mesh, bones, texture and one animation), loads it back and compares the motion."""
        path = os.path.join(self.out, f"{self.name}.fbx"); bad, info = self.check(); sc = self.scene; win = bpy.context.window_manager.windows[0]; win.scene = sc
        shots = {f: self._skin(f) for f in range(0, self.frames + 1, max(1, self.frames // 8))}; sc.frame_end = self.frames; sc.frame_set(0)
        label = sc.name; sc.name = self.clip                                      # the FBX names its animation after the scene
        with bpy.context.temp_override(window=win, scene=sc, view_layer=sc.view_layers[0]):
            for o in sc.objects: o.select_set(o in (self.arm, self.mesh))
            sc.view_layers[0].objects.active = self.arm
            bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"ARMATURE", "MESH"}, axis_forward="-Z", axis_up="Y",
                apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", bake_space_transform=False, mesh_smooth_type="FACE", use_triangles=True,
                use_mesh_modifiers=False, path_mode="COPY", embed_textures=True, add_leaf_bones=False, use_armature_deform_only=False,
                bake_anim=True, bake_anim_use_all_bones=True, bake_anim_use_nla_strips=False, bake_anim_use_all_actions=False,
                bake_anim_force_startend_keying=True, bake_anim_step=1, bake_anim_simplify_factor=0)
        sc.name = label; sc.frame_end = self.frames - 1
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
            info["motion difference after reload"] = round(worst, 4); info["animations in file"] = [a.name for a in clips]
            if len(clips) != 1 or self.clip not in clips[0].name: bad.append(f"the file should hold one animation called {self.clip}")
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

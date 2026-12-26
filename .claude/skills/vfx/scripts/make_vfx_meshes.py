"""Models every 3D piece of the VFX bank from square blocks, in its own hidden Blender, and puts them in one FBX.

    python .claude/skills/vfx/scripts/make_vfx_meshes.py --out FOLDER [--only SplashCrown,Vortex]

Makes VfxKit.fbx, _meshes.png to look at, and meshes.json with the triangles, size and Origin of each piece.
Pieces have no texture and no color: the effect picks the color, so one mesh fits every rarity and region.
They are about 10 studs wide, Y up in Roblox. Origin is where the effect happens, as a share of the size from the middle of the mesh.
To add one, write a function with @piece that returns blocks. Stay under 500 triangles. Then run studio_vfx_kit.luau again.
"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); BLENDER = os.environ.get("BLENDER", r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")

if "--inside" not in sys.argv:
    a = sys.argv[1:]; out = os.path.abspath(a[a.index("--out") + 1]); os.makedirs(out, exist_ok=True)
    r = subprocess.run([BLENDER, "--background", "--factory-startup", "--python-exit-code", "1", "--python", os.path.abspath(__file__), "--", "--inside", out, a[a.index("--only") + 1] if "--only" in a else "-"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode: print((r.stdout + r.stderr)[-3000:]); sys.exit(1)
    print(open(os.path.join(out, "meshes.json")).read()); sys.exit()

import bpy, bmesh, random
from math import cos, pi, sin, tau
from mathutils import Matrix, Vector
out, only = sys.argv[sys.argv.index("--inside") + 1:][:2]; PIECES = {}
def piece(f): PIECES[f.__name__] = f; return f


# A block is (middle, size, turn, taper): turn is a rotation matrix, taper how wide the top is next to the bottom.
def block(at, size, turn=None, taper=1.): return (Vector(at), Vector(size), turn or Matrix.Identity(3), taper)
def around(angle, r, z, size, lean=0., taper=1., twist=0.):
    """On a circle, facing out (its Y). lean tips the top outward."""
    t = Matrix.Rotation(angle - pi / 2, 3, "Z") @ Matrix.Rotation(-lean, 3, "X") @ Matrix.Rotation(twist, 3, "Y"); return block((cos(angle) * r, sin(angle) * r, z), size, t, taper)
def ring(n, r, z, deep, high, lean=0.): return [around(tau * i / n, r, z, (2 * r * sin(pi / n) * 1.04, deep, high), lean) for i in range(n)]


@piece
def RippleRing(): return ring(20, 4.7, 0, .6, .3)
@piece
def ShockRing(): return ring(20, 4.6, .5, .3, 1.5, .75) + ring(20, 4.1, .05, .8, .25)      # a wall that leans out
CROWN = [4.6, 3.1, 3.9, 2.6, 5, 3.3, 4.2, 2.8, 4.7, 3, 4.4, 2.7]
def crown_tip(i): h = CROWN[i]; return Vector((0, 3 + sin(.42) * h, cos(.42) * h))
@piece
def SplashCrown():
    b = ring(12, 2.9, .6, .7, 1.3, .42)
    for i, h in enumerate(CROWN): b.append(around(tau * i / 12, 3 + sin(.42) * h / 2, cos(.42) * h / 2, (1.35, .7, h), .42, .5))
    return b
@piece
def CrownFoam():                                                                    # goes on SplashCrown, same Origin
    b = []
    for i in range(12):
        t = crown_tip(i); s = .85 + .3 * (i % 3 == 0); b.append(around(tau * i / 12, t.y, t.z, (s, s, s), .42 + i, 1, i))
        if i % 2 == 0: b.append(around(tau * (i + .3) / 12, t.y + .9, t.z + 1, (.5, .5, .5), i))
    return b + ring(12, 3.2, .1, .9, .5)
@piece
def WaterColumn():
    r = random.Random(3); b = []
    for i in range(9): w = [5.4, 4.2, 3.4, 3, 2.8, 2.8, 3.1, 3.7, 4.4][i]; b.append(block((r.uniform(-.2, .2), r.uniform(-.2, .2), i * 1.5 + .75), (w, w, 1.56), Matrix.Rotation(i * .35, 3, "Z")))
    return b
@piece
def ColumnFoam():                                                                   # goes on WaterColumn, same Origin
    r = random.Random(8); b = [around(tau * i / 9, 2.9, .5 + .3 * (i % 2), (1.7, 1.5, 1.2 + .5 * (i % 3)), i) for i in range(9)]
    return b + [around(tau * i / 8, 2.3 + .4 * (i % 2), 13.6 + r.uniform(-.5, .8), (1.7, 1.7, 1.7), i * .7) for i in range(8)] + [block((0, 0, 14.6), (2.4, 2.4, 1.8), Matrix.Rotation(.4, 3, "Z"))]
@piece
def Vortex():                                                                       # a whirlpool: three arms that run in and down
    b = []
    for arm in range(3):
        for i in range(12): t = i / 11; r = 5 * (1 - t) ** .85 + .45; b.append(around(tau * arm / 3 + t * 4.4, r, -t * 4.2, (.55 + 1.75 * (1 - t), .95 * (1 - t) + .25, .35), 0, 1))
    return b
@piece
def Swoosh():                                                                       # a flat crescent. Spin it around its middle
    n = 16; b = []
    for i in range(n): t = (i + .5) / n; w = sin(pi * t ** .7) * 2.6 + .12; b.append(around(t * 3.7, 4.9 - w / 2, 0, (1.18, w, .3)))
    return b
@piece
def Helix():                                                                        # two ribbons that climb around something
    b = []
    for arm in range(2):
        for i in range(18): t = i / 17; b.append(around(pi * arm + t * 7.5, 3.6, t * 10, (1.6, .25, .35 + 1.1 * sin(pi * t)), 0))
    return b
@piece
def SpikeBurst():                                                                   # a 3D comic hit
    g = (1 + 5 ** .5) / 2; dirs = [Vector(v).normalized() for a in (-1, 1) for c in (-g, g) for v in ((0, a, c), (a, c, 0), (c, 0, a))]; b = [block((0, 0, 0), (2.4,) * 3, Matrix.Rotation(.6, 3, "X"))]
    for i, d in enumerate(dirs): h = 5 if i % 2 else 3.6; b.append(block(d * h / 2, (1.5, 1.5, h), d.to_track_quat("Z", "Y").to_matrix(), .06))
    return b
@piece
def RayFan():                                                                       # flat light rays around a middle, facing Y. Goes behind something
    b = []
    for i in range(12): h = 5 if i % 2 else 3.7; t = Matrix.Rotation(tau * i / 12, 3, "Y"); b.append(block(t @ Vector((0, 0, h / 2 + .6)), (1.5 if i % 2 else .9, .06, h), t @ Matrix.Rotation(pi, 3, "Y"), .25))
    return b
@piece
def Shard(): return [block((0, 0, 2.6), (2, 2, 4.8), None, .05), block((0, 0, -.9), (2, 2, 2.2), Matrix.Rotation(pi, 3, "X"), .05)]
@piece
def ShardRing():                                                                    # crystals or rocks that shoot out of the ground
    r = random.Random(6); return [around(tau * i / 10, 3.5, h / 2 * .85, (1.4, 1.2, h), .5, .1, r.uniform(-.25, .25)) for i, h in enumerate([5, 3, 4.2, 2.6, 4.8, 3.4, 4.4, 2.8, 5.2, 3.2])]
@piece
def Lightning():
    pts = [(0, 10), (1.5, 8.2), (-.6, 7.3), (1, 5.2), (-1.3, 4.2), (.5, 2.2), (0, 0)]; b = []
    for (x, z), (u, w) in zip(pts, pts[1:]): d = Vector((u - x, 0, w - z)); m = Vector(((x + u) / 2, 0, (z + w) / 2)); b.append(block(m, (.55, .55, d.length + .4), d.to_track_quat("Z", "Y").to_matrix(), .8))
    for x, z, u, w in ((-.6, 7.3, -2.6, 5.8), (1, 5.2, 2.7, 3.4)): d = Vector((u - x, 0, w - z)); b.append(block(((x + u) / 2, 0, (z + w) / 2), (.35, .35, d.length), d.to_track_quat("Z", "Y").to_matrix(), .3))
    return b
@piece
def FoamBall(): return [block((0, 0, 0), s) for s in ((10, 6, 6), (6, 10, 6), (6, 6, 10), (8, 8, 5), (8, 5, 8), (5, 8, 8))]      # a ball in steps. Also a bubble or a blast
@piece
def Droplet(): return [block((0, 0, z), (w, w, h)) for z, w, h in ((-.9, 1.6, .5), (-.3, 2.2, .8), (.4, 1.7, .7), (1, 1.1, .6), (1.5, .5, .6))]


def build(name, blocks):
    bm = bmesh.new()
    for at, size, turn, taper in blocks:
        v = []
        for z in (-1, 1):
            for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)): k = taper if z > 0 else 1; v.append(bm.verts.new(at + turn @ Vector((x * size.x / 2 * k, y * size.y / 2 * k, z * size.z / 2))))
        for f in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.uv_layers.new(name="UV"); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o


for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
info, objs = {}, []
for name, f in PIECES.items():
    if only != "-" and name not in only.split(","): continue
    o = build(name, f()); vs = [v.co for v in o.data.vertices]; lo, hi = [Vector([g(v[i] for v in vs) for i in range(3)]) for g in (min, max)]; size, mid = hi - lo, (hi + lo) / 2
    n = len(o.data.polygons); assert n <= 500, f"{name} has {n} triangles"
    # Blender (x, y, z) is Roblox (x, z, -y). The importer turns that half around, which is (-x, z, y).
    info[name] = dict(triangles=n, size=[round(size.x, 3), round(size.z, 3), round(size.y, 3)], origin=[round(mid.x / size.x, 4), round(-mid.z / size.z, 4), round(-mid.y / size.y, 4)]); objs.append(o)
json.dump(info, open(os.path.join(out, "meshes.json"), "w"), indent=1)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.fbx(filepath=os.path.join(out, "VfxKit.fbx"), use_selection=True, object_types={"MESH"}, apply_scale_options="FBX_SCALE_ALL", bake_anim=False, add_leaf_bones=False)

# picture
wide = 5
for i, o in enumerate(objs): o.location = (i % wide * 16, 0, -(i // wide) * 17 - (o.dimensions.z / 2 if min(v.co.z for v in o.data.vertices) > -1 else 0)); m = bpy.data.materials.new(o.name); m.diffuse_color = [(.1, .75, .8, 1), (.95, .98, 1, 1), (1, .65, .1, 1), (.55, .3, .95, 1)][i % 4]; o.data.materials.append(m); o.rotation_euler = (.45, 0, .3)
s = bpy.context.scene; cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); bpy.context.collection.objects.link(cam); s.camera = cam; rows = (len(objs) + wide - 1) // wide
cam.data.type = "ORTHO"; cam.data.ortho_scale = max(wide * 16, rows * 17 * 1.25); cam.location = ((wide - 1) * 8, -100, -(rows - 1) * 8.5); cam.rotation_euler = (pi / 2, 0, 0)
s.render.engine = "BLENDER_WORKBENCH"; s.display.shading.light = "STUDIO"; s.display.shading.color_type = "MATERIAL"; s.display.shading.show_cavity = True; s.render.resolution_x, s.render.resolution_y = 1250, 1000; s.render.filepath = os.path.join(out, "_meshes.png"); bpy.ops.render.render(write_still=True)

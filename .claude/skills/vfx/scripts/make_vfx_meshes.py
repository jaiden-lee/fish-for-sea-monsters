"""Models every 3D piece of the VFX bank as smooth, single surfaces, in its own hidden Blender, and puts them in one FBX.

    python .claude/skills/vfx/scripts/make_vfx_meshes.py --out FOLDER [--only SplashCrown,Vortex]

Makes VfxKit.fbx, _meshes.png to look at, and meshes.json with the triangles, size and Origin of each piece.
Pieces have no texture and no color: the effect picks the color, so one mesh fits every rarity and region.
They are about 10 studs wide, Y up in Roblox. Origin is where the effect happens, as a share of the size from the middle of the mesh.
To add one, write a function with @piece that returns closed surfaces from spin, sweep, ball or cloud. Never build a round shape from
overlapping boxes: every corner shows, and see-through ones show their overlaps. Stay under 900 triangles. Then run studio_vfx_kit.luau again.
"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); BLENDER = os.environ.get("BLENDER", r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")

if "--inside" not in sys.argv:
    a = sys.argv[1:]; out = os.path.abspath(a[a.index("--out") + 1]); os.makedirs(out, exist_ok=True)
    r = subprocess.run([BLENDER, "--background", "--factory-startup", "--python-exit-code", "1", "--python", os.path.abspath(__file__), "--", "--inside", out, a[a.index("--only") + 1] if "--only" in a else "-"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode: print((r.stdout + r.stderr)[-3000:]); sys.exit(1)
    print(open(os.path.join(out, "meshes.json")).read()); sys.exit()

import bpy, bmesh, random
from math import cos, exp, pi, sin, tau
from mathutils import Matrix, Vector
out, only = sys.argv[sys.argv.index("--inside") + 1:][:2]; PIECES = {}
def piece(f): PIECES[f.__name__] = f; return f


# A surface is (points, faces, sharp). sharp keeps flat sides, for crystals. The others are shaded round.
def loft(rows, closed=False, sharp=False):
    """Skin over rows of points, each a loop. closed joins the last row to the first. Otherwise the ends come together in a point."""
    n = len(rows[0]); p = [Vector(v) for row in rows for v in row]; f = []
    for a in range(len(rows) if closed else len(rows) - 1):
        b = (a + 1) % len(rows); f += [(a * n + i, a * n + (i + 1) % n, b * n + (i + 1) % n, b * n + i) for i in range(n)]
    if not closed:
        for a, turn in ((0, -1), (len(rows) - 1, 1)): p.append(sum((Vector(v) for v in rows[a]), Vector()) / n); f += [(a * n + i, a * n + (i + 1) % n, len(p) - 1)[::turn] for i in range(n)]
    return p, f, sharp
def spin(profile, n=48, warp=None):
    """Turns a closed outline of (radius, height) around the middle. warp(angle, r, z) can bend it, for lobes and waves."""
    rows = []
    for i in range(n): a = tau * i / n; rows.append([(cos(a) * r, sin(a) * r, z) for r, z in ((warp(a, r, z) if warp else (r, z)) for r, z in profile)])
    return loft(rows, True)
def stack(profile, n=16, warp=None, sharp=False):
    """Like a vase: (radius, height) from the bottom to the top, closed at both ends."""
    rows = []
    for r, z in profile: rows.append([(cos(a) * k, sin(a) * k, h) for a, (k, h) in ((tau * i / n, warp(tau * i / n, r, z) if warp else (r, z)) for i in range(n))])
    return loft(rows, sharp=sharp)
def sweep(path, side, wide, thick, sharp=False):
    """A ribbon along a path. side(t) is the way it's wide, and wide(t) and thick(t) are half of its size there. 4 points around, so it's thin at the edges."""
    rows = []; n = len(path) - 1
    for i, p in enumerate(path):
        t = i / n; p = Vector(p); along = (Vector(path[min(i + 1, n)]) - Vector(path[max(i - 1, 0)])).normalized(); s = Vector(side(t)); s = (s - along * s.dot(along)).normalized(); up = along.cross(s)
        rows.append([p + s * wide(t), p + up * thick(t), p - s * wide(t), p - up * thick(t)])
    return loft(rows, sharp=sharp)
def move(s, at, turn=None): return [(turn @ v if turn else v) + Vector(at) for v in s[0]], s[1], s[2]
def ball(at, r, detail=2, squash=1.):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=detail, radius=r); s = [Vector((v.co.x, v.co.y, v.co.z * squash)) + Vector(at) for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces], False; bm.free(); return s
def cloud(at, balls, detail=3):
    """Round puffs that melt into one surface: a ball that is pushed out to the farthest of the balls (middle, radius) in every direction."""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=detail, radius=1); p = []
    for v in bm.verts:
        d = v.co.normalized(); far = []
        for c, r in balls: c = Vector(c); k = d.dot(c); q = k * k - c.length_squared + r * r; far.append(k + q ** .5 if q > 0 else 0)
        p.append(d * max(far) + Vector(at))
    s = p, [tuple(v.index for v in f.verts) for f in bm.faces], False; bm.free(); return s
def puffs(seed, n, reach, small, big):
    r = random.Random(seed); g = pi * (3 - 5 ** .5); b = [((0, 0, 0), reach + small * .45)]
    for i in range(n): z = 1 - 2 * (i + .5) / n; k = (1 - z * z) ** .5; b.append((Vector((cos(g * i) * k, sin(g * i) * k, z)) * reach, r.uniform(small, big)))
    return b
def frill(r, wide, high, lobes, n):
    """A ring of foam with round bumps."""
    def warp(a, q, z): k = abs(cos(a * lobes / 2)) ** .6; return r + (q - r) * (.75 + .35 * k), z * (.6 + .5 * k)
    return spin([(r + wide, 0), (r + wide * .6, high * .8), (r - wide * .4, high), (r - wide, 0)], n, warp)


@piece
def RippleRing(): return [spin([(5, 0), (4.72, .15), (4.35, 0), (4.72, -.15)], 56)]                 # a soft flat ring
@piece
def ShockRing(): return [spin([(5.2, 1.3), (4.75, .75), (4.45, 0), (3.7, 0), (4.2, .45), (4.75, 1.05)], 56)]      # a wave that leans out, one surface
LOBES = 9
def crest(a): return (.5 + .5 * cos(a * LOBES)) ** 1.25 * (1 + .28 * sin(a * 2 + 1) + .14 * sin(a * 5))
def tip(i): a = tau * i / LOBES; return a, crest(a)
@piece
def SplashCrown():                                                                  # a bowl of water that ends in round fingers
    def warp(a, r, z): k = z / 5; h = z * (.42 + .62 * crest(a)); return r + (.35 * k * crest(a)), h
    return [spin([(3.1, 0), (3.35, 1.7), (3.95, 3.6), (4.75, 5), (3.6, 3.6), (2.8, 1.5), (2.5, 0)], 54, warp)]
@piece
def CrownFoam():                                                                    # goes on SplashCrown, same Origin
    b = []
    for i in range(LOBES): a, c = tip(i); r, z = 4.75 + .4 * c, 5 * (.42 + .62 * c) + .15; s = .5 + .2 * (i % 3 == 0); b.append(ball((cos(a) * r, sin(a) * r, z), s, 2, 1.15))
    return b + [frill(3.3, .75, .8, 6, 22)]
@piece
def WaterColumn():                                                                  # thin in the middle, with soft folds that turn
    p = [(3, 0), (2.3, .8), (1.75, 2.2), (1.45, 4.2), (1.3, 6.5), (1.3, 8.8), (1.5, 10.8), (1.9, 12.4), (1.7, 13.4), (.9, 14)]
    return [stack(p, 24, lambda a, r, z: (r * (1 + .09 * sin(a * 4 + z * .55)), z))]
@piece
def ColumnFoam():                                                                   # goes on WaterColumn, same Origin
    return [cloud((0, 0, 13.8), puffs(8, 11, 1.7, 1, 1.45)), frill(3.1, 1.1, 1.5, 9, 45)]
@piece
def Vortex():                                                                       # a whirlpool: three arms that run in and down
    b = []
    for arm in range(3):
        path = [];
        for i in range(25): t = i / 24; r = 5 * (1 - t) ** .85 + .3; a = tau * arm / 3 + t * 4.8; path.append((cos(a) * r, sin(a) * r, -t * 4.2))
        b.append(sweep(path, lambda t, arm=arm: (cos(tau * arm / 3 + t * 4.8), sin(tau * arm / 3 + t * 4.8), .25), lambda t: .02 + .75 * sin(pi * min(t * 1.9, 1) ** .7 / 2) * (1 - t) ** .8, lambda t: .02 + .16 * (1 - t)))
    return b
@piece
def Swoosh():                                                                       # a flat crescent. Spin it around its middle
    path = [(cos(a) * 4, sin(a) * 4, 0) for a in (3.7 * i / 36 for i in range(37))]
    return [sweep(path, lambda t: (cos(t * 3.7), sin(t * 3.7), 0), lambda t: .02 + 1.05 * sin(pi * t ** .75), lambda t: .02 + .14 * sin(pi * t ** .75))]
@piece
def Helix():                                                                        # two ribbons that climb around something
    b = []
    for arm in range(2): b.append(sweep([(cos(pi * arm + t * 7.5) * 3.7, sin(pi * arm + t * 7.5) * 3.7, t * 10) for t in (i / 40 for i in range(41))], lambda t: (0, 0, 1), lambda t: .02 + .7 * sin(pi * t) ** .8, lambda t: .02 + .13 * sin(pi * t)))
    return b
@piece
def SpikeBurst():                                                                   # a 3D comic hit
    g = (1 + 5 ** .5) / 2; dirs = [Vector(v).normalized() for a in (-1, 1) for c in (-g, g) for v in ((0, a, c), (a, c, 0), (c, 0, a))]; b = [ball((0, 0, 0), 1.25, 2)]
    for i, d in enumerate(dirs): h = 5 if i % 2 else 3.6; b.append(move(stack([(.85, .6), (.42, h * .45), (.02, h)], 8), (0, 0, 0), d.to_track_quat("Z", "Y").to_matrix()))
    return b
@piece
def RayFan():                                                                       # flat light rays around a middle, facing Y. Goes behind something
    b = []
    for i in range(12): h = 5.6 if i % 2 else 4.3; w = .8 if i % 2 else .5; t = Matrix.Rotation(tau * i / 12, 3, "Y"); b.append(move(sweep([(0, 0, .6), (0, 0, h - w * .5), (0, 0, h)], lambda t: (1, 0, 0), lambda t, w=w: .1 if t == 0 else w * (1 if t < 1 else .45), lambda t: .03), (0, 0, 0), t))
    return b
def crystal(r, h, low): return stack([(r * .02, -low), (r, 0), (r * .8, h * .62), (r * .02, h)], 6, sharp=True)
@piece
def Shard(): return [crystal(1, 5, 2)]
@piece
def ShardRing():                                                                    # crystals or rocks that shoot out of the ground
    b = []
    for i, h in enumerate([5, 3, 4.2, 2.6, 4.8, 3.4, 4.4, 2.8, 5.2, 3.2]): a = tau * i / 10; b.append(move(crystal(.62 + h * .04, h, .6), (cos(a) * 3.3, sin(a) * 3.3, 0), Matrix.Rotation(a - pi / 2, 3, "Z") @ Matrix.Rotation(-.5, 3, "X")))
    return b
@piece
def Lightning():                                                                    # one bent piece with clean corners, and two side arms
    def arm(pts, w): return sweep([(x, 0, z) for x, z in pts], lambda t: (1, 0, .35), lambda t: .02 + w * (1 - t) ** .6, lambda t: .02 + w * .6 * (1 - t) ** .6, True)
    return [arm([(0, 0), (.5, 2.2), (-1.3, 4.2), (1, 5.2), (-.6, 7.3), (1.5, 8.2), (0, 10.4)][::-1], .5), arm([(-.6, 7.3), (-1.7, 6.7), (-2.6, 5.4)], .3), arm([(1, 5.2), (2, 4.5), (2.7, 3)], .3)]
@piece
def FoamBall(): return [cloud((0, 0, 0), puffs(4, 10, 3, 1.7, 2.4))]                 # a soft puff of foam
@piece
def Puff(): return [cloud((0, 0, 0), puffs(4, 7, 3, 2.2, 2.7), 2)]                      # the same with few triangles, to throw many
@piece
def Droplet(): return [stack([(.5, -1.35), (1, -.95), (1.15, -.35), (.95, .35), (.55, 1.05), (.2, 1.75), (.02, 2.3)], 10)]
@piece
def Star():                                                                         # a puffy star with four points. A sparkle in 3D
    rim = [(cos(tau * i / 16) * k, 0, sin(tau * i / 16) * k) for i, k in ((i, [2.4, 1.05, .8, 1.05][i % 4]) for i in range(16))]
    p = [Vector(v) for v in rim] + [Vector((0, .62, 0)), Vector((0, -.62, 0))]; return [(p, [(i, (i + 1) % 16, 16) for i in range(16)] + [((i + 1) % 16, i, 17) for i in range(16)], False)]
@piece
def SpeedLine(): return [stack([(.02, -5), (.32, -2.4), (.5, 1.8), (.34, 4), (.02, 5)], 6)]          # a long needle, thick in front (up)


def build(name, surfaces):
    bm = bmesh.new()
    for points, faces, sharp in surfaces:
        v = [bm.verts.new(p) for p in points]; new = [bm.faces.new([v[i] for i in f]) for f in faces]
        for f in new: f.smooth = not sharp
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.uv_layers.new(name="UV"); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o


for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
info, objs = {}, []
for name, f in PIECES.items():
    if only != "-" and name not in only.split(","): continue
    o = build(name, f()); vs = [v.co for v in o.data.vertices]; lo, hi = [Vector([g(v[i] for v in vs) for i in range(3)]) for g in (min, max)]; size, mid = hi - lo, (hi + lo) / 2
    n = len(o.data.polygons); assert n <= 900, f"{name} has {n} triangles"
    # Blender (x, y, z) is Roblox (x, z, -y). The importer turns that half around, which is (-x, z, y).
    info[name] = dict(triangles=n, size=[round(size.x, 3), round(size.z, 3), round(size.y, 3)], origin=[round(mid.x / size.x, 4), round(-mid.z / size.z, 4), round(-mid.y / size.y, 4)]); objs.append(o)
json.dump(info, open(os.path.join(out, "meshes.json"), "w"), indent=1)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.fbx(filepath=os.path.join(out, "VfxKit.fbx"), use_selection=True, object_types={"MESH"}, apply_scale_options="FBX_SCALE_ALL", bake_anim=False, add_leaf_bones=False, mesh_smooth_type="OFF")

# picture
wide = 5
for i, o in enumerate(objs): o.location = (i % wide * 16, 0, -(i // wide) * 17 - (o.dimensions.z / 2 if min(v.co.z for v in o.data.vertices) > -1 else 0)); m = bpy.data.materials.new(o.name); m.diffuse_color = [(.1, .75, .8, 1), (.95, .98, 1, 1), (1, .65, .1, 1), (.55, .3, .95, 1)][i % 4]; o.data.materials.append(m); o.rotation_euler = (.45, 0, .3)
s = bpy.context.scene; cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); bpy.context.collection.objects.link(cam); s.camera = cam; rows = (len(objs) + wide - 1) // wide
cam.data.type = "ORTHO"; cam.data.ortho_scale = max(wide * 16, rows * 17 * 1.25); cam.location = ((wide - 1) * 8, -100, -(rows - 1) * 8.5); cam.rotation_euler = (pi / 2, 0, 0)
s.render.engine = "BLENDER_WORKBENCH"; s.display.shading.light = "STUDIO"; s.display.shading.color_type = "MATERIAL"; s.display.shading.show_cavity = True; s.render.resolution_x, s.render.resolution_y = 1250, 1000; s.render.filepath = os.path.join(out, "_meshes.png"); bpy.ops.render.render(write_still=True)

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
import numpy as np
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
def tube(path, radius, sides=8, closed=False):
    """A round hose along a path. radius(t) is how thick it is there. closed makes a loop."""
    rows = []; n = len(path); path = [Vector(p) for p in path]; up = Vector((.13, .97, .21))
    for i, p in enumerate(path):
        a, b = (path[(i + 1) % n], path[i - 1]) if closed else (path[min(i + 1, n - 1)], path[max(i - 1, 0)]); along = (a - b).normalized(); s = (up - along * up.dot(along)).normalized(); w = along.cross(s); up = s if not closed else up
        rows.append([p + (s * cos(tau * k / sides) + w * sin(tau * k / sides)) * radius(i / (n - (0 if closed else 1))) for k in range(sides)])
    return loft(rows, closed)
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


# Sculpting. A form is a function that tells for every point how far it is outside. q is (|x|, y, z).
def egg(q, at, r, lean=0.):
    """An egg shape. lean turns it around Y, so it slants."""
    x, y, z = (q[i] - at[i] for i in range(3)); c, s = cos(lean), sin(lean); x, z = x * c - z * s, x * s + z * c
    a = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2); b = np.sqrt((x / r[0] ** 2) ** 2 + (y / r[1] ** 2) ** 2 + (z / r[2] ** 2) ** 2); return a * (a - 1) / (b + 1e-9)
def rod(q, a, b, ra, rb):
    """From a to b, with round ends."""
    d = [b[i] - a[i] for i in range(3)]; t = np.clip(sum((q[i] - a[i]) * d[i] for i in range(3)) / sum(v * v for v in d), 0, 1)
    return np.sqrt(sum((q[i] - a[i] - d[i] * t) ** 2 for i in range(3))) - ra - (rb - ra) * t
def melt(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)      # joins two. k is how soft the seam is
def cut(a, b, k): return -melt(-a, b, k)                                             # takes b away from a
def front(form, x, z):
    """How far forward the surface is there."""
    y = np.arange(-5, 1, .01); return float(y[np.argmax(form((abs(x) + 0 * y, y, z + 0 * y)) < 0)])
def sculpt(form, triangles, cell=.09):
    """Skin over a form, then simplified to about that many triangles."""
    g = [np.arange(-3.6, 3.6 + cell, cell), np.arange(-4.4, 3.2, cell), np.arange(-3.2, 4.2, cell)]; X, Y, Z = np.meshgrid(*g, indexing="ij"); d = form((np.abs(X), Y, Z)); s = d < 0
    n = tuple(k - 1 for k in d.shape); total = np.zeros(n + (3,)); count = np.zeros(n); corner = lambda o, m=d: m[o[0]:o[0] + n[0], o[1]:o[1] + n[1], o[2]:o[2] + n[2]]
    for axis in range(3):
        for j in range(4):
            o = [0, 0, 0]; o[(axis + 1) % 3] = j & 1; o[(axis + 2) % 3] = j >> 1; e = list(o); e[axis] = 1; p, r = corner(o), corner(e); hit = (p < 0) != (r < 0); t = np.where(hit, p / np.where(hit, p - r, 1), 0)
            for k in range(3): total[..., k] += np.where(hit, o[k] + (t if k == axis else 0), 0)
            count += hit
    cells = np.argwhere(count > 0); ids = np.full(n, -1); ids[tuple(cells.T)] = np.arange(len(cells)); at = total[tuple(cells.T)] / count[tuple(cells.T)][:, None]
    points = [tuple(g[k][0] + (c[k] + v[k]) * cell for k in range(3)) for c, v in zip(cells, at)]; faces = []
    for axis in range(3):
        u, w = (axis + 1) % 3, (axis + 2) % 3; lo = [slice(None)] * 3; hi = [slice(None)] * 3; lo[axis] = slice(0, -1); hi[axis] = slice(1, None)
        for c in np.argwhere(s[tuple(lo)] != s[tuple(hi)]):
            f = []
            for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)): e = c.copy(); e[u] -= a; e[w] -= b; f.append(int(ids[tuple(e)]))
            faces.append(f if s[tuple(c)] else f[::-1])
    me = bpy.data.meshes.new("Sculpt"); me.from_pydata(points, [], faces); o = bpy.data.objects.new("Sculpt", me); bpy.context.collection.objects.link(o)
    m = o.modifiers.new("Soft", "SMOOTH"); m.factor, m.iterations = .5, 3
    m = o.modifiers.new("Few", "DECIMATE"); m.ratio = triangles / (2 * len(faces)); m.use_symmetry, m.symmetry_axis = True, "X"; m.use_collapse_triangulate = True
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); f = [tuple(p.vertices) for p in e.polygons]; same = [frozenset(t) for t in f]
    r = [v.co.copy() for v in e.vertices], [t for t in f if same.count(frozenset(t)) == 1], False      # simplifying can leave two faces on top of each other
    bpy.data.objects.remove(o, do_unlink=True); return r
def ribbon(path, wide, thick):
    """A soft flat tongue along a path."""
    rows = []; n = len(path) - 1
    for i, p in enumerate(path): t = i / n; w = wide * (1 - .55 * max(0, t - .7) / .3) ; rows.append([Vector(p) + Vector((cos(a) * w, 0, sin(a) * thick - (.07 if abs(cos(a)) < .1 and sin(a) > 0 else 0))) for a in (tau * k / 10 for k in range(10))])
    return loft(rows)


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


# For the big catches, played by src/Client/CatchShow.luau
@piece
def Shell():                                                                        # half of a giant clam, open side up. Origin is the hinge, and it reaches along Y
    rows = []
    for i in range(33):
        a = (i / 32 * 2 - 1) * 1.3; rim = 10 * (1 - .16 * abs(a / 1.3) ** 2.2) * (1 + .035 * cos(a * 17)); ridge = 1 + .1 * cos(a * 17); deep = 3.6 * cos(a * .98) ** .6
        def at(t, up): return sin(a) * (rim * t + .5) * .8, cos(a) * rim * t, -deep * ridge * sin(pi * min(t * .98 + .02, 1)) ** .7 + up + .5 * t
        rows.append([at(t, 0) for t in (0, .12, .32, .58, .82, 1)] + [at(t, .55) for t in (.97, .8, .56, .3, .1)])
    return [loft(rows)]
@piece
def Cocoon():                                                                       # one giant crystal to hide something in
    return [stack([(.05, -8), (2.6, -4.6), (3.9, -1), (3.7, 2.4), (2.2, 5.8), (.05, 9)], 8, lambda a, r, z: (r * (1 + .1 * sin(a * 3 + 1)), z + .5 * sin(a * 2 + z)), True)]
@piece
def OrbitRing():                                                                    # a slim ring with six gems
    def warp(a, r, z): k = 1 + 2.4 * abs(cos(a * 3)) ** 26; return 5 + (r - 5) * k, z * k
    return [spin([(5.16, 0), (5, .16), (4.84, 0), (5, -.16)], 108, warp)]
@piece
def Corona():                                                                       # flat flames around a black sun
    def warp(a, r, z): k = .5 + .5 * sin(a * 9 + .9 * sin(a * 2)); m = .5 + .5 * cos(a * 16); return (r if r < 3.2 else 3.35 + (r - 3.35) * (.2 + .75 * k ** 2 + .35 * m ** 3)), z
    return [spin([(6.6, 0), (3.6, .1), (2.9, 0), (3.6, -.1)], 108, warp)]
@piece
def Globe(): return [stack([(5 * sin(pi * i / 14), -5 * cos(pi * i / 14)) for i in range(1, 14)], 28)]      # a smooth ball
@piece
def ChainLink():                                                                    # reaches along Z
    p = [(cos(a) * 1.1, 0, sin(a) * 1.1 + (.9 if sin(a) > 0 else -.9)) for a in (tau * (i + .5) / 14 for i in range(14))]; return [tube(p, lambda t: .36, 5, True)]
@piece
def BigHook():                                                                      # hangs from its eye
    p = [(0, 0, -.6 - i * .75) for i in range(9)] + [(2.6 - cos(a) * 2.6, 0, -6.9 - sin(a) * 2.6) for a in (pi * i / 14 for i in range(1, 15))] + [(5.2, 0, -5.9), (5.1, 0, -4.9)]
    return [tube(p, lambda t: .5 if t < .8 else .5 * (1 - (t - .8) / .2) ** .6 + .02, 8), move(stack([(.02, -.2), (.5, .1), (.3, .9), (.02, 1.7)], 6), (4.95, 0, -6), Matrix.Rotation(-2.5, 3, "Y")), tube([(cos(a) * .8, 0, sin(a) * .8 + .3) for a in (tau * i / 14 for i in range(14))], lambda t: .28, 6, True)]
@piece
def TideWave():                                                                     # a ring of water that curls to the middle
    def warp(a, r, z): k = 1 + .1 * sin(a * 5) + .06 * sin(a * 11 + 1); return r, z * k
    return [spin([(6.4, 0), (5.7, 1.2), (5.2, 2.7), (4.4, 3.7), (3.5, 3.5), (3.2, 2.9), (4, 3), (4.5, 2)], 50, warp)]
@piece
def LightCone(): return [stack([(.5, 0), (1.5, 4), (4, 14)], 28)]                    # a beam that gets wider to the top
@piece
def Crack():                                                                        # jagged lines from a middle, facing Y, for breaking glass
    r = random.Random(3); b = []
    for i in range(11):
        a = tau * i / 11 + r.uniform(-.15, .15); far = r.uniform(6, 10); p = [(cos(a + r.uniform(-.16, .16)) * far * t, 0, sin(a + r.uniform(-.16, .16)) * far * t) for t in (.02, .2, .42, .66, 1)]; b.append(sweep(p, lambda t, a=a: (-sin(a), 0, cos(a)), lambda t: .02 + .2 * (1 - t), lambda t: .02, True))
        if i % 2: q = Vector(p[2]); c = a + 1.1; b.append(sweep([q, q + Vector((cos(c), 0, sin(c))) * 1.4, q + Vector((cos(c + .5), 0, sin(c + .5))) * 2.8], lambda t, c=c: (-sin(c), 0, cos(c)), lambda t: .02 + .11 * (1 - t), lambda t: .02, True))
    return b
@piece
def Pane(): return [loft([[(-3, y, -2.2), (2.6, y, -1.4), (1.4, y, 3), (-1.6, y, 2)] for y in (-.12, .12)], sharp=True)]     # a splinter of flat glass
# The lion is sculpted: soft shapes that melt together, like clay. It looks along -Y, and |x| makes both halves the same.
# Its pieces share one Origin, except the ones on the jaw, which have JAW, the hinge.
JAW = Vector((0, -.55, -1.2)); EYE = 1.0, -1.78, .98
def slant(u, v): return u * .95 + v * .31, v * .95 - u * .31                           # the eyes go up to the outside
def lion_head(q):
    x, y, z = q; d = egg(q, (0, .35, .75), (2.05, 2.15, 1.95))                         # skull
    d = melt(d, egg(q, (1.25, -.75, .15), (1.05, 1.25, .8)), .5)                       # cheekbones
    d = melt(d, egg(q, (1.2, -.55, -.75), (.95, 1.2, .75)), .5)                        # jowls
    d = melt(d, rod(q, (0, -1.35, 1.6), (0, -2.95, .3), .62, .56), .45)                # the wide bridge of the nose
    d = melt(d, egg(q, (.3, -2.3, -.45), (.85, .95, .62)), .4)                         # under the muzzle
    d = melt(d, rod(q, (.36, -2.24, 1.36), (1.66, -1.4, 2.0), .33, .3), .26)          # brow
    d = cut(d, egg(q, (1.02, -2.2, .9), (.72, .5, .5), -.32), .25)                     # eye sockets
    d = melt(d, egg(q, EYE, (.62, .6, .6)), .14)                                       # eyelids around the eye, open like an almond
    u, v = slant(x - EYE[0], z - EYE[2]); d = np.where(y < EYE[1], cut(d, (np.abs(v) - .33 * (1 - (u / .56) ** 2)) * .8, .04), d)
    d = cut(d, rod(q, (0, -1.95, 2.35), (0, -.9, 2.95), .1, .16), .3)                  # a soft fold on the forehead
    ear = cut(egg(q, (1.72, .1, 2.6), (.78, .42, .82), .45), egg(q, (1.76, -.32, 2.66), (.5, .4, .54), .45), .12)
    return melt(d, ear, .25)
def lion_pads(q):
    d = egg(q, (.58, -2.84, -.62), (.8, .76, .58)); d = melt(d, egg(q, (0, -2.6, -.5), (.6, .7, .5)), .12)
    return cut(d, rod(q, (0, -3.7, -.5), (0, -3.5, -1.3), .05, .05), .14)
def lion_jaw(q):
    d = melt(egg(q, (0, -2.45, -1.56), (.84, .66, .42)), rod(q, (.5, -2.1, -1.55), (1.1, -.5, -1.2), .42, .5), .35)
    d = melt(d, egg(q, (0, -1.4, -1.8), (1.05, 1.3, .35)), .3); d = melt(d, egg(q, (0, -2.6, -1.98), (.55, .45, .42)), .3)     # below, and the chin
    return cut(d, egg(q, (0, -1.6, -1.06), (.66, 1.2, .42)), .12)                    # hollow, for the tongue
def lion_nose(q):
    d = melt(egg(q, (.28, -3.4, .07), (.54, .38, .3)), egg(q, (0, -3.42, -.24), (.3, .3, .3)), .2)
    return cut(d, egg(q, (.4, -3.8, -.05), (.17, .2, .11), .5), .06)
def fang(x, y, z, high, r, up):
    return tube([(x * (1 + .1 * t), y + .32 * high * t * t, z + (high * t - .3 * (1 - t)) * (1 if up else -1)) for t in (0, .3, .55, .8, 1)], lambda t: r * (1 - t) ** .75 + .012, 5)
@piece
def LionHead(): return [sculpt(lion_head, 1400)]
@piece
def LionMuzzle():                                                                   # the light parts: muzzle, and inside the ears
    return [sculpt(lion_pads, 520)] + [move(ball((0, 0, 0), .44, 2, 1.15), (s * 1.76, -.02, 2.64), Matrix.Rotation(s * .45, 3, "Y") @ Matrix.Diagonal((1, .45, 1))) for s in (-1, 1)]
@piece
def LionJaw(): return [move(sculpt(lion_jaw, 620), -JAW)]                             # Origin is the hinge
@piece
def LionTongue():                                                                   # on the jaw
    p = [(0, -.6, -1.3), (0, -1.2, -1.28), (0, -1.8, -1.22), (0, -2.25, -1.22), (0, -2.55, -1.3)]; return [move(ribbon(p, .46, .12), -JAW)]
@piece
def LionMouth(): return [move(ball((0, 0, 0), 1, 2), (0, -1.5, -1.12), Matrix.Diagonal((.86, 1.3, .42)))]      # the dark inside
@piece
def LionFangs():                                                                    # upper teeth. Only the two long ones show when it's closed
    return [fang(s * x, y, -1.02, h, r, False) for s in (-1, 1) for x, y, h, r in ((.68, -2.95, .66, .19), (.36, -3.0, .22, .11), (.12, -3.04, .2, .11), (.92, -2.35, .26, .14), (1, -1.95, .22, .15))]
@piece
def LionFangsLow():                                                                 # on the jaw
    return [move(fang(s * x, y, -1.24, h, r, True), -JAW) for s in (-1, 1) for x, y, h, r in ((.44, -2.68, .44, .15), (.14, -2.74, .13, .1), (.76, -2.1, .2, .13), (.9, -1.65, .2, .13))]
@piece
def LionEyes(): return [ball((s * EYE[0], EYE[1], EYE[2]), .55, 2) for s in (-1, 1)]
@piece
def LionFace():                                                                     # the dark parts: nose, pupils, rims of the eyes, lips
    b = [sculpt(lion_nose, 220, .07)]; skin = lambda q: np.minimum(lion_head(q), lion_pads(q))
    for s in (-1, 1):
        b.append(move(ball((0, 0, 0), .15, 2, 1.5), (s * (EYE[0] - .06), EYE[1] - .53, EYE[2]), Matrix.Diagonal((1, .4, 1))))
        rim = []                                                                      # on the edge of the lids, thicker on top
        for i in range(14):
            a = tau * i / 14; u = .54 * cos(a); v = .32 * (1 - cos(a) ** 2) * (1 if sin(a) > 0 else -1); x, z = u * .95 - v * .31, v * .95 + u * .31; rim.append((s * (EYE[0] + x), EYE[1] - max(.0, .61 ** 2 - x * x - z * z) ** .5, EYE[2] + z))
        b.append(tube(rim, lambda t: .05 + .035 * max(0, sin(tau * t)), 4, True))
        b.append(tube([(s * x, front(skin, x, z), z) for x, z in ((.56, .74), (.52, .6), (.52, .44), (.56, .3))], lambda t: .06 * (1 - t) + .012, 5))      # the line below the eye
        b.append(tube([(s * x, front(skin, x, z) - .01, z) for x, z in ((.02, -.35), (.03, -.6), (.1, -.86), (.34, -1.04), (.62, -1.08), (.95, -.94))], lambda t: .055 * (1 - t * .6), 5))
        b += [ball((s * x, front(skin, x, z), z), .055, 1) for x, z in ((.62, -.42), (.92, -.5), (.75, -.68))]
    return b
def lock(side):
    """One lock of hair: wide and flat, with a ridge, that curls to one side and ends in a point. It lies back along +Y."""
    rows = []
    for i in range(9):
        t = i / 8; c = Vector((side * (.15 * sin(t * 3) + 1.15 * t ** 2.4), .35 * sin(t * 2.6), 4.5 * t - .5 * t ** 3)); w = .95 * sin(pi * (.24 + .76 * t)) ** .8 + .03; turn = Matrix.Rotation(side * .75 * t ** 1.6, 3, "Y")
        rows.append([c + turn @ Vector((x * w, y * w, 0)) for x, y in ((-1, .05), (-.5, -.27), (-.12, -.12), (.4, -.34), (1, .05), (0, .3))])
    return loft(rows)
@piece
def ManeLock(): return [lock(1)]                                                      # the mane is made of many. This one curls to +X
@piece
def ManeLockLeft(): return [lock(-1)]                                                 # and this one to -X
@piece
def Spout():                                                                        # twisted water. Turn it, and the water runs up
    p = [(3.1, 0), (2.4, .5), (1.8, 1.3), (1.4, 2.5), (1.2, 3.9), (1.1, 5.4), (1.05, 6.9), (1.08, 8.3), (1.2, 9.6), (1.5, 10.8), (1.9, 11.6), (1.2, 12.1)]
    return [stack(p, 30, lambda a, r, z: (r * (1 + .3 * cos(a * 3 + z * .85) + .05 * cos(a * 6 + z * 1.7 + 1)), z))]
@piece
def SpoutLace():                                                                    # three ribbons of foam around Spout, same Origin
    b = []
    for arm in range(3):
        def at(t, arm=arm): z = 11.4 * t; r = 1.12 + 1.9 * exp(-z * .95) + .55 * t ** 6 + .3; a = tau * arm / 3 - z * .283 * 1.35; return cos(a) * r, sin(a) * r, z
        b.append(sweep([at(i / 26) for i in range(27)], lambda t: (0, 0, 1), lambda t: .03 + .42 * sin(pi * t) ** .6, lambda t: .03 + .13 * sin(pi * t)))
    return b
@piece
def SpoutTop():                                                                     # arcs of water that fall over to all sides. Origin is on top of Spout
    b = [ball((0, 0, .5), 1.55, 2, .95)]
    for i in range(7):
        far = 3.7 if i % 2 else 2.9; high = 5.4 if i % 2 else 6.4; p = []
        for k in range(9): t = k / 8; a = tau * i / 7 + .7 * t; r = .5 + far * t; p.append((cos(a) * r, sin(a) * r, .5 + high * t - (high + 3) * t * t))
        b.append(tube(p, lambda t: .1 + .62 * (1 - t) ** .8 + .16 * sin(pi * t), 6))
    return b
@piece
def SpoutFoam(): return [frill(3.4, 1.25, 1.5, 9, 45)]                                # around the bottom of Spout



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
    n = len(o.data.polygons); assert n <= (1500 if name == "LionHead" else 1000 if name == "LionFace" else 900), f"{name} has {n} triangles"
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

# Things that bend have bones, and each is a file and an upload of its own. Tentacle grows up from its base, and its suckers look along +X.
if only == "-" or "Tentacle" in only.split(","):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    LONG, BONES = 15., 10; b = [tube([(0, 0, LONG * i / 32) for i in range(33)], lambda t: 1.2 * (1 - t) ** .7 + .07, 9)]
    for i in range(1, 9):
        z = LONG * (.1 + .086 * i); r = 1.2 * (1 - z / LONG) ** .7 + .07
        for s in (-1, 1): b.append(move(ball((0, 0, 0), .44 * r + .06, 1), (r * .82, s * r * .45, z)))
    o = build("Tentacle", b); n = len(o.data.polygons); assert n <= 1200, n
    arm = bpy.data.objects.new("TentacleRig", bpy.data.armatures.new("TentacleRig")); bpy.context.collection.objects.link(arm); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="EDIT"); last = None
    for i in range(BONES):
        e = arm.data.edit_bones.new(f"B{i + 1}"); e.head = (0, 0, LONG * i / BONES); e.tail = (0, 0, LONG * (i + 1) / BONES); e.parent = last; last = e
    bpy.ops.object.mode_set(mode="OBJECT"); groups = [o.vertex_groups.new(name=f"B{i + 1}") for i in range(BONES)]
    for v in o.data.vertices:
        k = max(0, min(BONES - 1.001, v.co.z / LONG * BONES - .5)); i = int(k); groups[i].add([v.index], 1 - k + i, "REPLACE"); groups[i + 1].add([v.index], k - i, "REPLACE")
    o.parent = arm; o.modifiers.new("Rig", "ARMATURE").object = arm; bpy.ops.object.select_all(action="SELECT"); print("Tentacle", n)
    bpy.ops.export_scene.fbx(filepath=os.path.join(out, "VfxTentacle.fbx"), use_selection=True, object_types={"ARMATURE", "MESH"}, axis_forward="-Z", axis_up="Y", apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", bake_space_transform=False, mesh_smooth_type="OFF", use_mesh_modifiers=False, add_leaf_bones=False, use_armature_deform_only=False, bake_anim=False)

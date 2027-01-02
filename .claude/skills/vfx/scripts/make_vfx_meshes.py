"""Models every 3D piece of the VFX bank as smooth, single surfaces, in its own hidden Blender, and puts them in one FBX.

    python .claude/skills/vfx/scripts/make_vfx_meshes.py --out FOLDER [--only SplashCrown,Vortex]

Makes VfxKit.fbx, _meshes.png to look at, and meshes.json with the triangles, size and Origin of each piece.
Pieces have no color: the effect picks it, so one mesh fits every rarity and region. The solid ones in SHOWN and the water in WATER get square studs.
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
from math import atan2, cos, exp, pi, sin, tau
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
def sculpt(form, triangles, cell=.09, mirror=True):
    """Skin over a form, then simplified to about that many triangles. mirror makes both halves the same."""
    g = [np.arange(-3.6, 3.6 + cell, cell), np.arange(-4.4, 3.2, cell), np.arange(-3.2, 4.2, cell)]; X, Y, Z = np.meshgrid(*g, indexing="ij"); d = form((np.abs(X) if mirror else X, Y, Z)); s = d < 0; assert not any(s.take(e, k).any() for k in range(3) for e in (0, -1)), "the form is bigger than the space for it"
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
def TideCrown(): return SplashCrown()                                               # the same with small studs, for a giant one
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
# Half of a giant clam, open side up. Its straight back edge is the hinge and the Origin, and it reaches along Y. The rim is an odd wave: the other
# half is this one turned over, so the two fit into each other without a gap. Don't change one side of it only.
def shell_loop(s, deep, up):
    """One loop around the shell: s is 0 in the middle and 1 at the rim. deep is how far down the bowl goes."""
    loop = []
    for i in range(48):
        a = tau * i / 48; c, k = cos(a), sin(a); y = 4.6 + (5.4 * k if k > 0 else -4.6 * abs(k) ** .45); x = 7 * (abs(c) ** .8 if k < 0 else abs(c)) * (1 if c > 0 else -1)
        px, py = x * s, 4.6 + (y - 4.6) * s; front = max(0, min(1, py / 5)); front = front * front * (3 - 2 * front); ridge = -sin(atan2(px, py + 2.5) * pi * 2.5 / 1.05); fold = abs(ridge) ** .7      # 5 folds that spread from the hinge
        loop.append((px, 4.6 + (y - 4.6) * s * (1 + .12 * front * (fold - .5)), -deep * (1 - s ** 2.6) ** .5 * (1 + .34 * (fold - .6) * front) + .95 * front * ridge * s ** 6 + up * (1 - s ** 6)))
    return loop
@piece
def Shell(): return [loft([shell_loop(s, 3.9, 0) for s in (.22, .45, .68, .86, .97, 1)] + [shell_loop(s, 3.9, .5) for s in (.93, .75, .4)])]
@piece
def ShellInside(): return [loft([shell_loop(s, 3.5, .5) for s in (.4, .72, .9)] + [shell_loop(s, 3.5, .8) for s in (.91, .8, .62, .4, .2)])]     # the pearly lining, same Origin
@piece
def Coral():                                                                        # round branches that fork, standing on its Origin
    def branch(a, b, bow, w): a, b = Vector(a), Vector(b); return tube([a.lerp(b, t) + Vector(bow) * sin(pi * t) for t in (0, .35, .7, .93, 1)], lambda t: w * (1.1 - .25 * t) * (1 if t < .9 else .72 if t < .97 else .2), 7)
    return [branch(*v) for v in (((0, 0, -.4), (.3, 0, 6.2), (-.4, .2, 0), .72), ((0, 0, 1.4), (-2.7, .3, 4.9), (-.7, 0, -.5), .56), ((.1, 0, 2.2), (2.6, -.4, 5.4), (.7, 0, -.5), .54), ((-1.7, .1, 2.9), (-3.5, -.6, 3.6), (0, 0, -.35), .4), ((1.9, -.2, 3.6), (3.6, .5, 4.1), (0, 0, -.35), .4), ((0, 0, 1), (.4, 2.3, 4), (0, .6, -.4), .5), ((.1, 0, 1.8), (-.5, -2.2, 4.4), (0, -.6, -.4), .48))]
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
# Scenery for a far background. The four pieces of an island share one Origin, in the middle of its ground.
def coast(a): return 1 + .13 * cos(a * 3 + .5) + .07 * cos(a * 5 + 2)
@piece
def IsleRock():                                                                     # hangs down to a crooked point
    p = [(.15, -9.5), (.9, -8), (1.5, -6.6), (2.5, -5.2), (2.9, -4), (4.1, -2.7), (4.5, -1.5), (5.1, -.5), (4.9, .2)]
    return [stack(p, 24, lambda a, r, z: (r * coast(a + z * .12) * (1 + .05 * cos(a * 7 + z * .8)), z + .12 * cos(a * 4 + z)))]
@piece
def IsleGrass():                                                                    # hangs over the edge a bit
    p = [(4.7, -.5), (5.35, -.35), (5.6, .1), (5.2, .55), (4, .9), (2, 1.15), (.1, 1.2)]
    return [stack(p, 30, lambda a, r, z: (r * coast(a), z - (.55 * abs(cos(a * 5 + 1)) + .25 * abs(cos(a * 4)) if z < 0 else 0)))]
@piece
def IsleTrunk():
    b = [tube([(-.9, 0, .8), (-.6, .1, 1.7), (-.1, .1, 2.7), (0, -.1, 3.8), (.3, 0, 5)], lambda t: .3 + .55 * (1 - t) ** 2, 8)]
    for end, start in (((2.2, .3, 5), (-.1, 0, 2.9)), ((-2, .5, 5.2), (0, 0, 3.4)), ((.3, -1.7, 5.3), (0, 0, 3.7))): a, c = Vector(start), Vector(end); m = (a + c) / 2 + Vector((0, 0, -.35)); b.append(tube([a, m, c], lambda t: .32 - .14 * t, 6))
    for i in range(4): a = tau * i / 4 + .4; b.append(tube([(-.8 + cos(a) * .3, sin(a) * .3, 1.5), (-.8 + cos(a) * 1, sin(a) * 1, 1.05), (-.8 + cos(a) * 1.8, sin(a) * 1.8, .8)], lambda t: .3 * (1 - t) + .04, 6))
    return b
@piece
def IsleBloom():                                                                    # the top of a cherry tree
    leaves = [(0, 0, 1.3, 1.55), (-1.5, .3, .5, 1.2), (1.5, -.2, .55, 1.3), (.2, 1.3, .4, 1.15), (-.2, -1.4, .3, 1.2), (2.6, .3, -.2, .8), (-2.5, 0, -.3, .75), (.9, .5, 2.2, .85), (-.9, -.5, 2, .8)]
    def form(q):
        d = 9 + 0 * q[0]
        for x, y, z, r in leaves: d = melt(d, egg(q, (x, y, z), (r, r, r * .85)), .1)
        return d
    return [move(sculpt(form, 860, .1, False), (.2, 0, 5.5))]
@piece
def CloudBank():                                                                    # long and puffy, with a flat bottom
    puff = [(-2.6, .1, -.45, .75), (-1.75, -.1, .05, 1.05), (-.6, .1, .55, 1.35), (.65, -.05, .3, 1.2), (1.6, .1, 0, .95), (2.5, 0, -.4, .7)]
    def form(q):
        d = egg(q, puff[0][:3], (puff[0][3],) * 3)
        for x, y, z, r in puff[1:]: d = melt(d, egg(q, (x, y, z), (r, r * .8, r)), .12)
        return cut(d, q[2] + .75, .25)
    return [sculpt(form, 560, .09, False)]
@piece
def WindCurl():                                                                     # a gust: a long ribbon that rolls up in front (+Y in Roblox)
    path = [(-.5 * sin(t * 5), 0, -5 + 7 * t) for t in (i / 14 for i in range(15))]; x, _, z = path[-1]
    for i in range(1, 27): a = 4.9 * i / 26; r = 1.9 * (1 - .62 * i / 26); path.append((x + 1.9 - r * cos(a) - (1.9 - r) * .5, 0, z + r * sin(a)))
    return [sweep(path, lambda t: (0, 1, 0), lambda t: .04 + .62 * sin(pi * t ** .8) ** .7, lambda t: .04 + .2 * sin(pi * t ** .9) ** .8)]
@piece
def Snowflake():                                                                    # six chunky arms with two twigs each, flat, facing Y
    b = []
    for k in range(6):
        turn = Matrix.Rotation(tau * k / 6, 3, "Y"); limb = lambda r, h: stack([(r * .8, 0), (r, h * .7), (.02, h)], 4, sharp=True)
        b.append(move(limb(.36, 3.4), (0, 0, 0), turn))
        for s in (-1, 1): b.append(move(limb(.27, 1.35), turn @ Vector((0, 0, 1.75)), turn @ Matrix.Rotation(s * .95, 3, "Y")))
    return b
@piece
def SeaArch():                                                                      # rock with a hole, worn by water. Origin is on the water
    legs = [(-2.2, 0, -2.6, 1.1), (-2, .1, -.8, .95), (-1.75, 0, .9, 1), (-.9, 0, 2.2, 1.05), (.5, .1, 2.6, .8), (1.7, 0, 1.7, .75), (2.2, 0, .2, .62), (2.35, 0, -1.4, .75), (2.4, 0, -2.6, .95)]
    def form(q):
        d = 9 + 0 * q[0]
        for a, b in zip(legs, legs[1:]): d = melt(d, rod(q, a[:3], b[:3], a[3], b[3]), .25)
        d = melt(d, egg(q, (-1.2, 0, 2.9), (1.5, 1.1, .75)), .35)
        return cut(d + .035 * np.sin(q[2] * 6 + q[0]), q[2] + 2.8, .1)
    return [move(sculpt(form, 760, .09, False), (0, 0, 2.6))]
@piece
def MoonMarks():                                                                    # flat craters all over a Globe of the same size
    r = random.Random(5); b = []; g = pi * (3 - 5 ** .5)
    for i in range(13):
        z = 1 - 2 * (i + .5) / 13; k = (1 - z * z) ** .5; d = Vector((cos(g * i) * k, sin(g * i) * k, z)); s = r.uniform(.45, 1.25); b.append(move(stack([(s, -.5), (s, .03)], 16), d * (25 - s * s) ** .5, d.to_track_quat("Z", "X").to_matrix()))
    return b
@piece
def Planet(): return [stack([(5 * sin(pi * i / 11), -5 * cos(pi * i / 11)) for i in range(1, 11)], 22)]     # a small studded planet. Same size and Origin as Globe, so MoonMarks fit on it
@piece
def PlanetBig(): return Globe()                                                     # a giant planet with studs, rounder
@piece
def Meteor():                                                                       # a lump of rock with flat sides, few triangles, to use many of
    r = random.Random(11); p, f, _ = ball((0, 0, 0), 1, 2); hills = [(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(), r.uniform(-.28, .3)) for _ in range(9)]
    return [([v * 4.4 * (1 + sum(h * max(0, v.dot(d)) ** 3 for d, h in hills)) * Vector((1.15, .9, .95)).dot(Vector((abs(v.x), abs(v.y), abs(v.z))).normalized()) ** .5 for v in p], f, True)]
@piece
def Cog():                                                                          # a gear wheel with 12 teeth and 4 spokes, lying flat
    def teeth(a, r, z): return (r + (.95 if round(a / tau * 48) % 4 < 2 else 0) if r > 4 else r), z
    p, f, _ = spin([(4.5, -.6), (4.5, .6), (3.4, .6), (3.4, -.6)], 48, teeth); b = [(p, f, True), stack([(1.1, -.8), (1.1, .8)], 10, sharp=True)]
    for k in range(2): b.append(move(loft([[(x, y, z) for x, z in ((-3.7, -.38), (3.7, -.38), (3.7, .38), (-3.7, .38))] for y in (-.5, .5)], sharp=True), (0, 0, 0), Matrix.Rotation(pi / 2 * k + .4, 3, "Z")))
    return b
@piece
def Feather():                                                                      # a broad wing feather with its tip up, 2.8 wide. It bows to the front (-Z in Roblox), so both wings can use it
    rows = []
    for z, w, d in ((-5, .12, .08), (-4.2, .2, .12), (-3.5, .85, .17), (-2, 1.2, .21), (0, 1.38, .22), (1.6, 1.4, .21), (1.9, 1.16, .2), (2.9, 1.25, .19), (4, .95, .16), (4.7, .5, .12), (5, .1, .06)):
        y = .55 * (z / 5) ** 2 - .2; rows.append([(w, y, z), (.16, y + d, z), (-.16, y + d, z), (-w, y, z), (-.16, y - d * 1.25, z), (.16, y - d * 1.25, z)])
    return [loft(rows)]
@piece
def Column():                                                                       # a temple column that broke off at the bottom. Upside down it's a stump on its base. 16 tall, Origin in the middle
    def flute(a, r, z):
        k = 1 if z > 5.6 else 1 - .09 * abs(cos(a * 4)) ** 3
        return r * k, z + ((.9 * sin(a * 2 + 1) + .6 * cos(a * 5)) * max(0, (-6.2 - z) / 1.8) if z < -6.2 else 0)
    shaft = stack([(.9, -8), (1.45, -7.6), (1.55, -6), (1.5, -1), (1.4, 4), (1.36, 5.5), (1.75, 5.8), (1.75, 6.2), (1.45, 6.5), (2.1, 7.2)], 16, flute)
    def slab(low, high, w): return stack([(w * 2 ** .5 - .2, low), (w * 2 ** .5, low + .12), (w * 2 ** .5, high - .12), (w * 2 ** .5 - .2, high)], 4, None, True)
    turned = Matrix.Rotation(pi / 4, 3, "Z")
    return [shaft, move(slab(7, 8, 2.15), (0, 0, 0), turned)]
@piece
def StudBank(): return CloudBank()                                                  # the same cloud with studs, for clouds close to a scene


# Solid things have the square studs of the game, small and the same size on every model (asked for by Kai). Light and glass stay
# smooth, and water is in WATER below. One stud is STUD units in a cutscene, where the fish is 10 units long. SHOWN is how many times its own size CatchShow usually
# shows a mesh, so change it when that changes. studio_vfx_kit.luau puts the picture Studs on them, which lies over the color.
STUD = .8
SHOWN = dict(Shell=1.5, ShellInside=1.5, Coral=1.5, Tentacle=1.55, LionHead=4.08, LionMuzzle=4.08, LionJaw=4.08, ManeLock=4.6, ManeLockLeft=4.6, ChainLink=1.13, IsleRock=1.25, IsleGrass=1.25, IsleTrunk=1.55, IsleBloom=1.6, SeaArch=2.9, Planet=.32, PlanetBig=3.8, Meteor=.45, Cog=2.2, Feather=1, Column=1.5, StudBank=3.4)
FACING = dict(Shell=(.2, .2, 1), ShellInside=(.2, .2, 1), LionHead=(1, 2.4, .6), LionMuzzle=(.6, 4, .4), LionJaw=(.7, 1.6, 1), ManeLock=(.3, 1, .1), ManeLockLeft=(.3, 1, .1), Cog=(1, 1, 1.4), Feather=(.3, 2, .3))      # the side that counts most, for a model that is seen from one side
def lay_studs(bm, size, facing):
    """Lays the picture flat on every side, like wrapping a box. Neighbors agree on a side first, so the seams are clean. The picture is 2 x 2 studs."""
    uv = bm.loops.layers.uv.new("UV"); bm.faces.index_update(); n = [f.normal.copy() for f in bm.faces]; near = [{g.index for e in f.edges for g in e.link_faces} for f in bm.faces]
    for _ in range(6): n = [sum((n[j] for j in g), Vector()).normalized() for g in near]
    for f in bm.faces:
        d = [abs(v) * w for v, w in zip(n[f.index], facing)]; k = d.index(max(d)); a, b = ((1, 2), (0, 2), (0, 1))[k]
        for l in f.loops: l[uv].uv = l.vert.co[a] / size / 2, l.vert.co[b] / size / 2


# Water has the studs of the map's water too (asked for by Kai), from the picture StudWave: 12 x 12 studs, dark at the bottom and white at the
# top. It wraps around the piece: how many studs go around, and which part of the picture's height it shows. Pick the number of studs so
# they end up about as big as those next to it in the scene. Never smooth, or it looks like the texture didn't load.
def share(v, lo, hi): return (v.z - lo.z) / (hi.z - lo.z)
WATER = dict(SplashCrown=(24, .05, .95), WaterColumn=(9, 0, 1), CrownFoam=(28, .84, .99), ColumnFoam=(12, .84, .99), RippleRing=(90, .84, .99), ShockRing=(90, .76, 1), Spout=(9, .05, .9), SpoutLace=(9, .84, .99), SpoutTop=(12, .4, 1), SpoutFoam=(20, .8, 1), TideWave=(168, 0, .97), TideCrown=(96, 0, 1), LiveCrown=(24, .05, .95))
TALL = dict(SplashCrown=lambda a: 5 * (.42 + .62 * crest(a)), TideCrown=lambda a: 5 * (.42 + .62 * crest(a)), LiveCrown=lambda a: 6.4 * (.36 + .64 * (.5 + .5 * cos(a * LOBES)) ** 1.5 * (1 + .2 * sin(a * 2 + 1) + .14 * sin(a * 5))))      # how high it is there, so every finger has a white tip
def lay_water(bm, name):
    uv = bm.loops.layers.uv.active; around, low, high = WATER[name]; vs = [v.co for v in bm.verts]; lo, hi = [Vector([g(v[i] for v in vs) for i in range(3)]) for g in (min, max)]; far = max(v.xy.length for v in vs); near = min(v.xy.length for v in vs) if name == "TideWave" else 0      # lying waves count from the outside to the lip
    for f in bm.faces:
        m = f.calc_center_median(); a0 = atan2(m.y, m.x)
        for l in f.loops:
            v = l.vert.co; a = atan2(v.y, v.x) if v.xy.length > .05 else a0; a = a0 + (a - a0 + pi) % tau - pi
            k = min(1, v.z / TALL[name](a)) if name in TALL else (far - v.xy.length) / (far - near) if name in ("SpoutTop", "TideWave") else share(v, lo, hi)
            if name == "Spout": a += .283 * v.z                                       # along its ridges
            l[uv].uv = a / tau * around / 12, low + (high - low) * k


def build(name, surfaces):
    bm = bmesh.new()
    for points, faces, sharp in surfaces:
        v = [bm.verts.new(p) for p in points]; new = [bm.faces.new([v[i] for i in f]) for f in faces]
        for f in new: f.smooth = not sharp
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=bm.faces); bm.normal_update()
    lay_studs(bm, STUD / SHOWN.get(name, 1), FACING.get(name, (1, 1, 1)))
    if name in WATER: lay_water(bm, name)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o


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

# Things that bend have bones, and each is a file and an upload of its own.
def rigged(name, surfaces, bones, weigh, limit=1200):
    """bones is a list of (name, head, tail, parent). weigh(point) gives {bone: share}."""
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    o = build(name, surfaces); n = len(o.data.polygons); assert n <= limit, n
    if name == "Swell":                                                             # flat, with 36 studs for the whole picture, like the sea of the map
        uv = o.data.uv_layers.active.data
        for l in o.data.loops: p = o.data.vertices[l.vertex_index].co; uv[l.index].uv = p.x / SEA_STUD / 36, p.y / SEA_STUD / 36
    arm = bpy.data.objects.new(name + "Rig", bpy.data.armatures.new(name + "Rig")); bpy.context.collection.objects.link(arm); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="EDIT")
    for b, head, tail, parent in bones: e = arm.data.edit_bones.new(b); e.head, e.tail = head, tail; e.parent = arm.data.edit_bones[parent] if parent else None
    bpy.ops.object.mode_set(mode="OBJECT"); groups = {b[0]: o.vertex_groups.new(name=b[0]) for b in bones}
    for v in o.data.vertices:
        for b, share in weigh(v.co).items():
            if share > .001: groups[b].add([v.index], share, "ADD")
    o.parent = arm; o.modifiers.new("Rig", "ARMATURE").object = arm; bpy.ops.object.select_all(action="SELECT"); print(name, n)
    bpy.ops.export_scene.fbx(filepath=os.path.join(out, f"Vfx{name}.fbx"), use_selection=True, object_types={"ARMATURE", "MESH"}, axis_forward="-Z", axis_up="Y", apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", bake_space_transform=False, mesh_smooth_type="OFF", use_mesh_modifiers=False, add_leaf_bones=False, use_armature_deform_only=False, bake_anim=False)
def between(k, count):
    """Shares k between the two nearest of count steps."""
    k = max(0, min(count - 1.001, k)); i = int(k); return (i, 1 - k + i), (i + 1, k - i)

# Tentacle grows up from its base, and its suckers look along +X.
if only == "-" or "Tentacle" in only.split(","):
    LONG, BONES = 15., 10; b = [tube([(0, 0, LONG * i / 32) for i in range(33)], lambda t: 1.2 * (1 - t) ** .7 + .07, 9)]
    for i in range(1, 9):
        z = LONG * (.1 + .086 * i); r = 1.2 * (1 - z / LONG) ** .7 + .07
        for s in (-1, 1): b.append(move(ball((0, 0, 0), .44 * r + .06, 1), (r * .82, s * r * .45, z)))
    rigged("Tentacle", b, [(f"B{i + 1}", (0, 0, LONG * i / BONES), (0, 0, LONG * (i + 1) / BONES), f"B{i}" if i else None) for i in range(BONES)],
        lambda v: {f"B{i + 1}": k for i, k in between(v.z / LONG * BONES - .5, BONES)})

# LiveCrown is a splash that can curl over: a thin bowl of water with 9 long fingers, and three bones in each, from F1_1 at its foot to F1_3 at its tip.
if only == "-" or "LiveCrown" in only.split(","):
    HIGH, FOOT = 6.4, 2.5; reach = lambda a: (.5 + .5 * cos(a * LOBES)) ** 1.5 * (1 + .2 * sin(a * 2 + 1) + .14 * sin(a * 5))
    def bowl(a, r, z): c = reach(a); k = z / HIGH; return r + .5 * k * c, z * (.36 + .64 * c)
    side = [(k, FOOT + 1.9 * k ** 1.5) for k in (0, .2, .4, .6, .8, .95)]; thick = lambda k: .55 * (1 - k) ** .8 + .16
    crown = spin([(r + thick(k) / 2, k * HIGH) for k, r in side] + [(r - thick(k) / 2, k * HIGH + .25 * k) for k, r in side[::-1] if k not in (.2,)], 54, bowl)
    at = lambda i, k: (lambda a, r: Vector((cos(a) * r, sin(a) * r, HIGH * k * (.36 + .64 * reach(a)))))(tau * i / LOBES, FOOT + 1.9 * k ** 1.5 + .5 * k)
    bones = [("Root", (0, 0, 0), (0, 0, 1), None)]
    for i in range(LOBES):
        for j in range(3): bones.append((f"F{i + 1}_{j + 1}", at(i, j / 3), at(i, (j + 1) / 3), f"F{i + 1}_{j}" if j else "Root"))
    def weigh(v):
        a = atan2(v.y, v.x) % tau; f = a / tau * LOBES; i = int(f); f -= i; f = f * f * (3 - 2 * f); w = {}; k = v.z / (HIGH * (.36 + .64 * reach(a))) * 3 - .5
        if k < -.3: return {"Root": 1}
        for lobe, share in ((i, 1 - f), ((i + 1), f)):
            for j, part in between(k, 3): b = f"F{lobe % LOBES + 1}_{j + 1}"; w[b] = w.get(b, 0) + share * part
        return w
    rigged("LiveCrown", [crown], bones, weigh)

# Swell is a round piece of sea. stage:sea in CatchShow lifts and tilts its bones, W0 in the middle and then W1_1 to W9_8 in rings, so the
# water itself swells and rolls. Its side is held by Root and goes down a bit, under the flat sea around it.
SEA_STUD, SEA_RINGS = 1.4, [0, 4, 8, 12, 16, 21, 27, 34, 42, 52]
if only == "-" or "Swell" in only.split(","):
    far = [.1, 2, 4, 6, 8, 10, 12, 14, 16, 18.5, 21, 24, 27, 30.5, 34, 38, 42, 47, 52, 58, 64]
    sheet = [[(cos(tau * i / 40) * r, sin(tau * i / 40) * r, -.6 if r == 64 else 0) for i in range(40)] for r in far]; points, faces, _ = loft(sheet); faces = [f for f in faces if len(f) == 4 or len(points) - 2 in f]
    bones = [("Root", (0, 0, -3), (0, 0, -2), None), ("W0", (0, 0, 0), (0, 0, 1), "Root")] + [(f"W{k}_{i + 1}", (cos(tau * i / 8) * r, sin(tau * i / 8) * r, 0), (cos(tau * i / 8) * r, sin(tau * i / 8) * r, 1), "Root") for k, r in enumerate(SEA_RINGS) if k for i in range(8)]
    def weigh(v):
        r = v.xy.length; w = {}; a = atan2(v.y, v.x) % tau / tau * 8; i = int(a); a -= i
        if r > 52: return {"Root": min(1, (r - 52) / 12), **{b: q * (1 - min(1, (r - 52) / 12)) for b, q in ((f"W9_{i % 8 + 1}", 1 - a), (f"W9_{(i + 1) % 8 + 1}", a))}}
        k = max(j for j, x in enumerate(SEA_RINGS) if x <= r + 1e-4); up = 0 if k == 9 else (r - SEA_RINGS[k]) / (SEA_RINGS[k + 1] - SEA_RINGS[k])
        for ring, q in ((k, 1 - up), (k + 1, up)):
            if q <= 0: continue
            if not ring: w["W0"] = q; continue
            for b, z in ((i, 1 - a), (i + 1, a)): n = f"W{ring}_{b % 8 + 1}"; w[n] = w.get(n, 0) + q * z
        return w
    rigged("Swell", [(points, faces, False)], bones, weigh, 1700)

"""Two faces in exactly the same place flicker in the game, because they take turns being in front. This finds them and lifts one a bit.

    lift(faces, gap)     faces: a list of (corners, color). gap: how far apart they end up, in the units of the model.

Returns {number of the face: its new corners}. Only flat faces that look the same way and overlap count. The biggest one stays where it is.
A lifted face gets corners of its own, so nothing else bends. Lift by 0.15 studs for scenery seen from far away, and 0.04 for things close by.
"""
from collections import defaultdict
from itertools import product


def _overlap(a, b):
    """The area two flat outlines share. Both turn the same way."""
    area = lambda p: sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))) / 2
    if area(a) < 0: a = a[::-1]
    if area(b) < 0: b = b[::-1]
    for i in range(len(b)):
        (x, y), (u, v) = b[i], b[(i + 1) % len(b)]; side = lambda p: (u - x) * (p[1] - y) - (v - y) * (p[0] - x); out = []
        for j in range(len(a)):
            p, q = a[j], a[(j + 1) % len(a)]; s, t = side(p), side(q)
            if s >= 0: out.append(p)
            if s * t < 0: k = s / (s - t); out.append((p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k))
        a = out
        if len(a) < 3: return 0
    return abs(area(a))


def pairs(faces, gap):
    """Every two faces closer than gap that overlap, as {face: [others]}, and how each face lies: (normal, distance, area)."""
    lies, groups, alias = {}, defaultdict(list), {}
    for n, (c, color) in enumerate(faces):
        k = sum(((c[i] - c[0]).cross(c[i + 1] - c[0]) for i in range(1, len(c) - 1)), c[0] * 0)
        if k.length < 1e-6: continue
        area = k.length / 2; k = k.normalized(); a = max(range(3), key=lambda i: abs(k[i])); u, v = [i for i in range(3) if i != a]; flat = [(p[u], p[v]) for p in c]; xs, ys = zip(*flat); lies[n] = (k, k.dot(c[0]), area)
        keys = list(product(*({round(x * 100 - .2), round(x * 100 + .2)} for x in k))); key = next((alias[q] for q in keys if q in alias), keys[0]); alias.update({q: key for q in keys if q not in alias})      # so nearly the same direction is never split up
        groups[key].append((min(xs), max(xs), min(ys), max(ys), k.dot(c[0]), n, flat, color))
    near = defaultdict(list); edge = gap / 2
    for group in groups.values():
        rows = defaultdict(list)
        for f in group: rows[int(f[4] // gap)].append(f)
        for row, fs in rows.items():
            both = sorted([(f, True) for f in fs] + [(f, False) for f in rows.get(row + 1, ())], key=lambda t: t[0][0]); live = []
            for f, own in both:
                live = [t for t in live if t[0][1] > f[0] + edge]
                for g, mine in live:
                    if not (own or mine) or min(f[3], g[3]) - max(f[2], g[2]) < edge or abs(f[4] - g[4]) >= gap * .9 or f[7] == g[7] and f[7][0] == "*": continue
                    if _overlap(f[6], g[6]) > edge * edge * 4: near[f[5]].append(g[5]); near[g[5]].append(f[5])
                live.append((f, own))
    return near, lies


def lift(faces, gap):
    faces, new = list(faces), {}
    for _ in range(5):                                                                 # again, because a lifted face can land on another one
        near, lies = pairs(faces, gap); at = {}; moved = 0
        for n in sorted(near, key=lambda n: (-lies[n][2], n)):
            k, start, _ = lies[n]; d = start
            for o in sorted(at[o] for o in near[n] if o in at):
                if abs(d - o) < gap * .9: d = o + gap
            at[n] = d
            if d != start: new[n] = [p + k * (d - start) for p in faces[n][0]]; faces[n] = (new[n], faces[n][1]); moved += 1
        if not moved: break
    return new

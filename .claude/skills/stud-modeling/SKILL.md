---
name: stud-modeling
description: Step-by-step workflow for building flat, voxel-like Roblox models with a drawn square-stud texture in Blender and exporting them as FBX. Use for every model, creature or prop in this game, whether modeling, texturing, polishing or exporting.
---

# Stud-Style Roblox Model Workflow

When asked to build a stud-style Roblox model, creature, or prop, follow this exact multi-step pipeline:

## 1. Planning & Scale Setup
- Before placing parts, output a brief structural plan listing the sub-assemblies.
- Always have a standard Roblox character dummy (5 studs tall) next to the model for scale comparison. The script below adds one in Blender. It is not exported.
- For a sea creature, open its sheet in `docs/concept_art/fish/` and trace the side, front and top views.

## 2. Geometry Rules
- **Flat and square:** build only from square and rectangular blocks with sharp edges and flat faces. A few simple 45-degree wedges are fine, but the script only makes blocks.
- **Never use:** sphere, icosphere, cylinder or torus primitives, `SUBSURF` or `BEVEL` modifiers, or smooth shading.
- **No LEGO look:** never model raised studs or any other bumps, and never use round studs. Studs are square and drawn in the texture.
- **No brick seams:** no lines or gaps between blocks, and no hollow undersides. Parts are solid.
- **Grid:** keep every block of a part on one grid. Use 0.5 or 1 stud blocks for props and big creatures, and 0.25 for small creatures that need the detail.
- **Triangle limit:** 300 to 800 for the whole model, and up to 1,200 for complex ones. It counts for creatures, props and map models. Only Secret and Forgotten creatures get more, about 1,500 to 3,000, and nothing ever goes over 3,000. The full table is under "Triangle limits" in `docs/agents/STYLE_GUIDE.md`. `m.check()` fails anything over 1,200, or over 2,500 for a Secret and 3,000 for a Forgotten one (`m.tier`).
- **Where triangles go:** on the outline first (head, fins, tail, horns), then the face, then the one thing people remember. Keep flat body areas to big blocks. When a model has to shrink, redraw it with bigger blocks and never thin it out evenly.
- **Detail without triangles:** paint it with block colors and the stud texture. No smooth shading, bevels or normal maps, because the look is flat square blocks.
- **Plan for the limit first:** every visible block face costs 2 triangles, so 800 triangles is 400 faces, and a separate block costs 12. Start with big blocks and add small ones only where they matter most, such as the face. Leave out blocks nobody sees.
- **Ways to save triangles**, all used in `creature-animation/creatures/Button.py` (696): blocks of about 0.6 studs on a 5-stud creature, head and body as one grid so no faces hide between them, fins one block thick, and eyes painted onto corner blocks of the head with one small white glint.
- **Curves:** make them in steps, like stairs, with as few blocks as still read well. Round eyes and fins are stepped blocks too.
- **Detailed but flat:** add detail with block color, stepped layers and thin square plates, such as fin rays, tips, bands, scales and eye rims. Remove stray single blocks.
- **Proportions:** bold, readable silhouettes, oversized heads, chunky fins and limbs. No thin, fragile strips.
- **Overlapping faces:** two colors in the same plane at the same spot flicker in the game. The script pushes them apart by a hair on its own, and reports any it can't fix.
- **Tilted parts:** side fins and eye plates can be turned as a whole. Their blocks stay square.
- **Moving parts:** one separate mesh per articulated part (such as `Head`, `Torso`, `Tail`, `LeftFin`), with its origin where it should rotate. The whole model's bottom center sits at `0, 0, 0`, which the script does.

## 3. Texture Rules
- One shared texture per model, 512 x 512, made by the script. Each color has one tile with a **square stud** drawn on it: sharp corners, a light top-left edge and a dark bottom-right edge. No circles or rounded corners.
- Every block face shows one whole stud, on all sides, at the same scale across the model.
- **Studs are small and the same size on things seen together (asked for by Kai).** A bigger model gets more studs, never bigger ones. When a model is shown at another scale, work out its studs for the size it's shown at.
- Map studs with UVs, as the script does. Blender's `Box` projection and procedural shaders don't export to Roblox.
- Eyes and mouths are plain, with no studs.
- Take colors from the creature's sheet. Add a slightly darker shade of a color for detail, such as `OrangeDeep`.
- **Glow:** at most one `Neon` color. Neon can't come from the texture, so make the glowing part its own mesh and set its material in Studio.

## 4. Build It With the Script
Use [`scripts/stud_blocks.py`](scripts/stud_blocks.py) in Blender. It makes the blocks, texture, lighting, dummy and FBX. [`Button.py`](../creature-animation/creatures/Button.py) is a full example, and [`scripts/shapes.py`](scripts/shapes.py) has helpers for bodies, fins, eyes and mouths.

```python
g = {"OUT": r"C:\path\to\save\folder"}
exec(open(r"<repo>/.claude/skills/stud-modeling/scripts/stud_blocks.py").read(), g)
exec(open(r"<repo>/.claude/skills/stud-modeling/scripts/shapes.py").read(), g)
exec(open(r"<repo>/.claude/skills/creature-animation/creatures/Button.py").read(), g)
m = g["m"]
m.build()                    # makes a scene named after the model
m.render(r"C:\some\folder")  # side, front, top, three_quarter, back, scale
problems = m.check()         # for a creature: check the mesh, then go on to creature-animation
result = m.export()          # only for things that don't move: writes the FBX and checks it
```

- Pick the block size from the triangle limit, not from the size of the creature. Blocks of 0.25 studs on a 6-stud creature gave Button 4,784 triangles, which is far too many.
- Face the model toward Blender +Y with Z up. That becomes -Z forward in Roblox.
- `build()` replaces the scene with the model's name. Save a copy first if someone edited it by hand.

## 5. Self-Critique Loop (Mandatory)
- After the initial block-out, look at the renders from the front, side, top, back and 3/4 angles, next to the concept art.
- Critique proportions, part intersections, silhouette, stray blocks and symmetry. Check that every stud is square and whole. Check that nothing pokes through the eyes.
- Run at least 2–3 polish passes before finishing.
- **Leave no pictures behind (Kai's rule):** test pictures and videos are only for checking. Render to a temp folder and delete them when the model is done. The texture is inside the FBX and the `.blend`, so it needs no PNG.

## 6. Export for Roblox
**Creatures:** don't use `m.export()`. Save the `.blend`, then follow the [creature-animation skill](../creature-animation/SKILL.md), which writes one `<name>.fbx` with the animation inside. The rest of this section is for things that don't move.

**No inside-out faces, unless on purpose (Kai's rule).** Roblox only draws the front of a face, so an inside-out piece has holes or disappears. An upload can't use Kai's importer preset, so the file itself has to be right. Check every separate piece, not the whole mesh: one flipped piece hides in the total. `inside_out()` in [`rods/make_rods.py`](rods/make_rods.py) does this on the finished FBX. Be extra careful with faces typed in by hand, such as tubes.

Use `.fbx`. Roblox recommends it, and it can carry the texture inside the file. `m.export()` uses these settings:

| Blender FBX setting | Value |
| --- | --- |
| Path Mode | Copy, with Embed Textures on |
| Apply Scalings | FBX Units Scale |
| Forward / Up | -Z Forward / Y Up |
| Apply Transform | On |
| Object Types | Mesh only |
| Triangulate Faces | On (keep clean quads in Blender) |
| Add Leaf Bones, Bake Animation | Off |

It also checks our triangle limit and Roblox's rules: watertight, one material per mesh, UVs between 0 and 1, flat shading and no modifiers. Then it imports the FBX back into Blender and compares it. Fix everything listed in `problems` before handing it over.

In Studio's 3D importer, keep the defaults: Scale Unit `Studs`, World Forward `Front`, World Up `Top`. In the preview, check the size, that the texture shows and that the model faces forward. If Kai imports by hand, the preset is "mainimport", which also flips inside-out faces. Leave each part's Color white, and don't put a stud material on it, because the texture already has both.

The creature-animation skill needs the part names listed there, so use them while modeling.

Ask before importing into the shared Studio place.

## 7. Fishing Rods
All 15 rods come from [`rods/rods.py`](rods/rods.py), one short block of code per rod. The sheets are in `docs/concept_art/rods/`.

```powershell
python .claude/skills/stud-modeling/rods/make_rods.py --out <folder> --pictures <temp folder>
```

- It writes `AllRods.fbx` with every rod, `Bobbers.fbx` with the bobber of each one, `RodLine.fbx` with the string, and `rods.json`. `problems` must be empty. Try one rod with `--only Surge`.
- A rod is a `Body` that stays still, a `Reel` that turns with the crank, and extra pieces such as `Halo1`. Each has its own pivot. A color that starts with `*` glows and becomes its own Neon mesh.
- **All rods share one string.** It bends with a chain of 7 bones, and `RodLineSway` is its looping animation. Upload that animation once and replace it when it changes.
- **Every rod has its own bobber, and they get cooler in shop order (asked for by Kai).** They are in [`rods/bobbers.py`](rods/bobbers.py), one short block of code each. Every one takes the idea and colors of its rod, such as an acorn for Canopy and a black hole for Event Horizon.
  - All of them keep the glowing coral `*Tip`, so players always find their hook.
  - Simple ones come first, then more shapes, then glow, and from Afterglow up pieces that turn (`Spin1` and `Spin2`).
  - Limit 1,200 triangles. Paint glowing spots only on blocks at the outside, or the hidden ones leave holes inside.
  - The same model hangs on the rod and sinks after a throw. `RodMotion` keeps it on the last bone of the string and turns its pieces (`BobberMoves`). `CastCutscene` moves it in a throw, and `CastLine.FloatScale` sets its size there.
- A bone that moves no part of the mesh is dropped by the importer. That's why the bobber follows `Line7`.
- The string hangs straight down when the rod leans 40 degrees forward, as in the hand. If that angle changes in `BackpackService`, change `LEAN` too.
- **In Studio now:** `AllRods` is asset 107109999767686, `RodLine` 119751006165084, `Bobbers` 130007238499599 and the sway animation 126663549186674. They belong to the group.
- Uploading an FBX file with `open_cloud_invoke` works once the user has approved its folder, even if `get_permissions` lists none. It leaves out the animation, so [`rods/studio_rod_sway.luau`](rods/studio_rod_sway.luau) makes the sway again.
- To change an uploaded model, send the new file with PATCH to `/assets/v1/assets/<ID>` instead of uploading a second one, then insert it again. If the bones stay the same, the sway animation still fits.
- With all three files in Workspace, run [`rods/studio_rods.luau`](rods/studio_rods.luau). It sorts the pieces into `ReplicatedStorage.ToolModels.Rods`, each with its `Line` and `Bobber`. Without `AllRods` in Workspace it only replaces the strings and bobbers.
- In the game, `src/Shared/RodModel.luau` makes a rod and `src/Client/RodMotion.local.luau` turns the reel and moves the glow.

## 8. Anchor Stations
The 20 stations come from [`stations/stations.py`](stations/stations.py), one short block of code each, after [Kai's picture](../../../docs/concept_art/training/anchor-stations.png).

```powershell
python .claude/skills/stud-modeling/stations/make_stations.py --out <folder> --pictures <temp folder>
```

- It takes about 20 seconds. `--only Dockside` does one, and `VIEW=game` as an environment variable draws them from the real training camera. `problems` must be empty.
- Shared pieces, such as `base`, `drum`, `arm` and `anchor`, keep all of them the same size, so ropes, hitboxes and the animation always fit. Only colors and the crane itself change.
- **Better means a stronger shape, then glow, then parts that spin.** You should know each one from its outline: a moon, a clock, a lightning bolt.
- Every station uses the same texture. Glowing pieces are their own mesh, because Neon can't come from the texture. Light Neon colors turn white in the game, so use deep ones.
- Limit 1,200 triangles. The script leaves out faces that are hidden inside other pieces, which saves about 10%.
- **In Studio now:** the FBX is asset 91334795490141 of the group. To change it, send the new file with PATCH, insert it as `AnchorStationsImport`, and run [`stations/studio_stations.luau`](stations/studio_stations.luau).
- **Nothing may cut into anything else (asked for by Kai).** Keep a station inside X -12 to 2.8 and below Y 12.4, seen from `StandSpot`. That space is free at all six ponds. The pier, pad, rim and signs are fitted around it by `studio_connect_map.luau`. Overlap queries skip the map's meshes, so look at every pond from the back too.
- A new station needs an entry in `Anchors` in `GameConfig` and in `Palette.Stations`, both with the name of its model.
- Load models ahead with `ContentProvider:PreloadAsync`, or a new one stays invisible for about a second.

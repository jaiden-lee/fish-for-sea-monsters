---
name: creature-animation
description: Rig and animate fish, sea monsters and other creatures in Blender for Roblox, with an armature, a looping S-curve swim and delayed fins and tail. Use after stud-modeling whenever a creature should swim or move, or when reusing a swim on another creature.
---

# Creature Animation Workflow

Use this after the [stud-modeling skill](../stud-modeling/SKILL.md). It takes the finished model, adds bones, makes a looping swim and exports an FBX for Roblox. The model itself isn't changed.

## 1. Pick the Kind
Creatures of one kind get the same bones and the same keys, so **one uploaded animation plays on all of them**. Always try an existing kind first.

| Kind | Use for | Bones | Parts it reads |
| --- | --- | --- | --- |
| `Fish` | Most fish and sharks | 20 or more | `Head`, `Torso`, `Tail`, `DorsalFin`, `BellyFin`, `LeftFin`, `RightFin` |
| `Puffer` | Round fish that hardly bend | 20 or more | The same as `Fish` |
| `Serpent` | Eels, serpents, wyrms | up to 23 | The same, without `BellyFin` |
| `Ray` | Rays and anything with wide wings | 11 | `Head`, `Torso`, `Tail`, `LeftWing`, `RightWing` |
| `Kraken` | Krakens and octopuses | 35 | `Head`, `Torso`, `Tentacle1` to `Tentacle8` |

| `Turtle` | Turtles | 15 | `Head`, `Torso`, `RightFlipper`, `RightBackFlipper`, `Tail`, and the left ones |
| `Crab` | Crabs | up to 33 | `Head`, `Torso`, `RightLeg1` to `RightLeg4`, `RightClaw`, `RightPincer`, `RightEye`, `RightWhisker`, and the left ones |
| `Lobster` | Lobsters and shrimp | up to 35 | The same as `Crab`, plus `Tail` |
| `Clam` | Clams and mussels | 5 | `Torso` (the bottom shell), `TopShell`, `Pearl` |
| `Star` | Starfish | 18 | `Head`, `Torso`, `Arm1` to `Arm5` |
| `Jellyfish` | Jellyfish | up to 51 | `Bell`, `Torso`, `Ribbon1` to `Ribbon8` |
| `Slug` | Sea slugs | 19 | `Head`, `Torso`, `Tail`, `RightFrill`, `RightFeeler`, `Gills`, and the left ones |

- `Fish` and `Serpent` can also have a `Jaw`, a `Lure` and a `RightWhisker` and `LeftWhisker`. `Fish` can also have a `BackFin` (second back fin), an `AnalFin`, a `RightPelvic` and `LeftPelvic`, and for sharks a `RightRearPelvic` and `LeftRearPelvic`.
- If a back fin hangs over the tail, put its origin well inside the body. Otherwise its lower part follows the tail and stretches.
- Fins, wings and tentacles are optional. A missing one is skipped, and the shared animation still works. Share the animation from the creature with the most parts, because a part that wasn't in the first creature stays still.
- `Jellyfish`: model the `Bell` as one part, fully open, with its origin on the middle line near the top. Start each ribbon within 70% of the bell's radius and below the rim, or the squeeze cuts it. Raise `rise` for a much bigger one.
- `ring` makes any round skin open and close, such as a webbed cloak (`creatures/Velvet.py`).
- Put a `Ray` wing's origin at the wing's average Y. Otherwise it flaps at a slant and creases at the front.
- `Tentacle1` starts at the front right (+X, a little toward +Y). The rest go around counterclockwise, seen from above.
- Name the parts this way while modeling, and put each part's origin at its joint. Limbs should be fairly straight in the model.
- Add a new kind only when no existing one fits, as one entry in `KINDS` in the script. Use as few bones as the motion needs, and build it from the fin shapes in section 3.
- A crest along a long body belongs in `Torso`, so it bends with the body.
- A shape no kind fits gets its own: set `KIND` in the creature file to a function that takes the rig tools and returns an entry like the ones in `KINDS`, such as `KIND = lambda r: dict(spine=["Head", "Body"], ...)`. If more creatures could use it, move it into `KINDS`.

## 2. Motion Rules
- **S-curve:** a wave travels from nose to tail. It starts small at the head and grows toward the tail. The tail never swings as one stiff piece.
- **Delayed secondary motion:** fins move later than the body, and loose edges and tips move later and wider than the base, so they trail behind (`lag` and `delay`).
- **Sides:** left and right fins mirror each other, slightly out of step. Tentacles each start at a different time.
- **Life:** add a small bob, a little roll and a slightly uneven beat. Keep them small, because the game also moves the fish.
- **Loop:** every motion is a sine that repeats a whole number of times, and the last key equals the first. No hard stops.
- **Stiff face:** eyes and mouths must not bend.
- **Size sets the speed:** big creatures beat slower (`seconds`).

## 3. Fin Rules
Each fin moves the way a real one does. Never swing a fin as one stiff plate, and never flap it edge-on.

| Fin | Script shape | Motion | Bones |
| --- | --- | --- | --- |
| Side fins | `paddles` | **Row like oars, forward and back.** A fast push back with the flat side, then the top edge tilts forward and the fin slices back slowly. The bottom edge trails the top edge | Base, top edge, bottom edge |
| Back and belly fins | `ripple` | **A wave runs from front to back.** The front is stiff and the back is loose. The base stays on the body and the bend grows toward the edge | 2 to 3 in a row |
| Tail fin | `lobes` | Sweeps with the S-curve. The top and bottom edges trail the middle, so it cups the water | Middle, top, bottom |
| Wings and tentacles | `limb` | Slow flaps or curls that travel from base to tip | 3 or 4 in a chain |

- Model side fins as upright paddles that point out and back. A fin lying flat would row edge-on.
- Side fins must not push into the body at the end of the push. If they do, lower `row`.

## 4. Build It With the Script
Use [`scripts/sea_rig.py`](scripts/sea_rig.py) with the creature's `.blend` open. Keep one creature per file.

```python
g = {}
exec(open(r"<repo>/.claude/skills/creature-animation/scripts/sea_rig.py").read(), g)
rig = g["SeaRig"]("Button", "Fish", r"C:\path\to\save\folder")
rig.build()                       # bones and skin weights, in a new scene: Button_Animated
rig.swim()                        # the loop
rig.preview(r"C:\some\folder", views=("three_quarter", "top", "side"), step=1)
result = rig.export()             # writes Button.fbx with the ButtonSwim animation inside, and checks it
```

- `build()` replaces the `<name>_Animated` scene. Save a copy first if someone edited it by hand.
- `build()` lists `unused parts`. Those only follow the body.
- `swim(beats, strength, seconds)` can make a calmer or faster version. For the shared animation, keep the defaults. In the game, change the speed with `AnimationTrack:AdjustSpeed()` instead.
- To tune a kind, change its numbers in `KINDS`. That changes the swim of every creature of that kind, so upload the shared animation again.

## 5. Self-Critique Loop (Mandatory)
- Make a video of the preview and look at frames from the top, side, back and 3/4 view:

```
ffmpeg -framerate 30 -stream_loop 3 -i top_%03d.png -pix_fmt yuv420p swim.mp4
```

- **From the top:** is there a clear S? Does the tail tip trail the tail? Do the side fins row forward and back without cutting into the body?
- **From the 3/4 view:** does the back fin ripple from front to back?
- **From the back:** do the fin edges trail? Are there gaps where fins meet the body?
- **Everywhere:** do the eyes stay flat? Do blocks look torn or overstretched? Does the loop restart without a jump?
- Do at least 2 passes, then show the video before calling it done.

## 6. Make Many Creatures
Each creature is one file, `creatures/<Name>.py`, with no spaces in the name. One command builds it in a hidden Blender, so several can run at once and the open Blender window isn't touched.

```
python .claude/skills/creature-animation/scripts/make_creature.py Button --work <temp folder> --fast
```

- [`creatures/Button.py`](creatures/Button.py) is the example to copy: 696 triangles, with `slices`, `drawn` and `drawn_flat`. The shape helpers are in [`shapes.py`](../stud-modeling/scripts/shapes.py).
- It writes `model.png` (the concept art above the model), `more.png`, `swim.png`, `report.json`, the FBX and the `.blend`. `--fast` skips `swim.png`, `--video` adds `swim.mp4`, and `--publish <folder>` copies the FBX and `.blend` there if every check passed.
- **Leave no pictures behind (Kai's rule):** test pictures and videos are only for checking. Write them to a temp folder and delete them when the creature is done.
- **Subagents:** give each one 2 or 3 creatures. They edit only their own creature files, never the shared scripts, git or the open Blender. The main session looks at every picture, publishes and commits.
- **Secret and Forgotten creatures:** the rarest catches get more. They get about 1,500 to 3,000 triangles, more the rarer they are, for a richer outline, a better face and more moving parts. They also have a kind of their own and a signature move that only they have, inside a loop of 3 to 6 beats. Set `beats` in the kind, and use `path()` for one-off moments, `spin()` for things that keep turning, and `slides` on a `hinge` for pieces that move in and out. Then `swim.png` shows the whole loop.
- **Triangle limit:** 300 to 800 per creature, up to 1,200 for complex ones, and more only for Secret (2,500 at most) and Forgotten ones (3,000 at most). A creature over its limit doesn't pass the checks. `make_creature.py` finds the tier in `Creature-index.csv`. See "Triangle limits" in `docs/agents/STYLE_GUIDE.md` and "Plan for the limit first" in the stud-modeling skill.
- **Simple or complex:** a plain fish, shark, clam or turtle stays at or under 800. Only creatures with many limbs, heads, spikes or moving parts go up to 1,200.
- **What got creatures sent back:** checkerboard patterns, fins whose blocks touch only at their corners, colors in loose patches, whiskers and arms that look like legs, the feature that makes the creature special being too small, a body that is one long box, a face hidden by the creature's own hook, whiskers or fins, and a stiff stump that sticks out behind a bending tail. Use solid fins, separate spots and clean bands.
- **Size (placeholder):** about 6 to 8 studs long in the Coral Reef, 7 to 10 in the Kelp Forest, 9 to 13 in the Sunken City, 11 to 16 in the Midnight Zone, 14 to 20 in the Abyss, 18 to 26 in the Volcanic Trench, 24 to 34 in the Void and 30 to 45 below that.

## 7. Export for Roblox
**One file per creature:** `rig.export()` writes `<name>.fbx` with the mesh, bones, texture and swim inside. Don't hand over a second file without the animation.

**Clear names:** the animation is called `<name>Swim`, such as `ButtonSwim`, in Blender and in the file. Name any other motion the same way, such as `ButtonIdle`.

The script loads the file back and compares the motion frame by frame. Fix everything in `problems` before handing it over.

It follows Roblox's rules:
- 1 to 4 bones per vertex, adding up to 1.
- A `Root` bone at `0, 0, 0` that moves no vertices, and all scales at 1.
- One animation per FBX. This is Roblox's limit, so only a second motion gets its own file, named after its animation, such as `ButtonIdle.fbx`.
- One mesh within our triangle limit (3,000 at the very most, Roblox allows 20,000), so Studio gets one MeshPart holding all the bones.

The settings match the stud-modeling skill, except that `ARMATURE` and Bake Animation are on (every frame, Simplify 0) and Apply Transform is off, because it breaks bones.

**In Studio.** Importing Button worked on December 25, 2026. Playing one animation on several creatures hasn't been tried in Studio yet.
1. Import `<name>.fbx` with the 3D importer. Rig Type should be `Custom`. Check the size, direction and texture.
2. If the animation didn't come in with the model, open the Animation Editor on the model and use Import > From File with the same FBX.
3. Turn on Looping, then upload it once, as described under Uploaded animations. If the creature already has an ID there, replace that one.
4. For the next creature of the same kind, import only its model and use the same ID.
5. A creature has no Humanoid, so it needs an `AnimationController` with an `Animator` inside to play it.

**Don't import many files at once.** On December 25, 2026, 87 files gave 58 models or fewer, and 60 gave 21. The importer uploads everything, then Roblox refuses its permission requests with "429 Too Many Requests", and those models never appear. Every retry uploads new copies. Import about 5 at a time.

**If models went missing, rebuild them instead of importing again.** Studio's log in `%LOCALAPPDATA%/Roblox/logs` lists the animation, mesh and texture ID of each one after "Failed to grant experience access". The mesh keeps its skeleton:
1. Make the part with `AssetService:CreateMeshPartAsync`, and read its bones from `CreateEditableMeshAsync` with `GetBones`, `GetBoneName`, `GetBoneParent` and `GetBoneCFrame`. The bone CFrames are relative to the mesh, so convert each one to its parent.
2. Put the texture in a `SurfaceAppearance`, and add an `AnimationController` with an `Animator`.
3. The mesh's head points to +Z, so turn the part's `PivotOffset` by 180 degrees. Then the model faces -Z.

All 87 creatures were made this way. The game uses the ones in `ReplicatedStorage.FishModels`, and `ServerStorage.Creatures` has spare copies. Their `MeshId` and `TextureId` are in the CSV below, so they never need importing again unless the model changes.

**Grey texture for the mutations.** Every new creature needs one, or Gold and Diamond look weak on it. All 87 have theirs, so don't upload those again. In Edit mode, through the Studio MCP:
1. Load its `ColorMap` with `AssetService:CreateEditableImageAsync` and make every pixel grey. With `l = 0.35 r + 0.5 g + 0.15 b` from 0 to 1: below 0.16 use `1.2 l`, so eyes stay dark, and above that `0.62 + 0.38 * min((l - 0.16) / 0.6, 1)`.
2. Look at it first, with `CreateSurfaceAppearanceAsync` and a tint. Pictures can't be replaced once they are on Roblox.
3. Upload it with `CreateAssetAsync` as `<Name>Grey` to the group. Put the ID in `GreyTextureId` in the CSV, and a `SurfaceAppearance` with the creature's name in `ReplicatedStorage.FishSkins`.

**Playing it.** Put an `Animation` named `<Name>Swim` with the ID in the model's `AnimationController`, next to the `Animator`, and give it the `LoopAnimation` tag. `src/Client/LoopAnimations.local.luau` then loops it for every such model in Workspace, copies too. All 87 creatures have this. It only runs in a playtest, not in edit mode.

**Uploaded animations.** An animation only plays in the live game once it's uploaded. All IDs are in [`docs/agents/creature-animations.csv`](../../../docs/agents/creature-animations.csv).

**One animation per creature, never a duplicate:**
- Look in the CSV first. If the creature has an `AnimationId`, replace that animation when it's broken or bad. Only upload a new one when it has none, and add it to the CSV right away.
- Only use `AnimationId`. `UnusedDuplicates` lists 90 extra copies from the first upload. Boiler's `118925073814007` is even an older version that doesn't fit its model.
- After an import, check the group's animations for a copy named `<Name>_<Name>Swim`. Most likely Studio's importer makes these by itself. If there is one and the creature has no ID yet, use that copy instead of uploading another.
- After an upload, load the ID with `AnimationClipProvider:GetAnimationClipAsync` to check that it works. Button's first upload was broken and nobody noticed.


- The owner is the group Angree Games (647954370), because it owns the game. The name is `<Name>Swim`.
- After an import, Studio keeps the animation in `ServerStorage.RBX_ANIMSAVES.<Name>.<Name>Swim`. If a creature is there twice, use the last one. **Delete that folder once the animation is uploaded and checked:** every server loads it, and nothing in the game uses it. On January 2, 2027 it had grown to 389 copies, about 1.85 million objects.
- Upload with `AssetService:CreatePlatformContentAsync(clip, Enum.AssetType.Animation, { Name, Description, CreatorId, CreatorType = Enum.AssetCreatorType.Group })` through the Studio MCP.
- To replace one, pass only `{ UpdateTarget = "rbxassetid://<id>" }`. The ID stays the same, so scripts don't change.
- **Things that keep turning (`spin`) can jump at 180°.** Roblox's own playback did this to the ring of The First Tide, although every key was right: up to 13° back and forth for 5 frames, once per loop. The FBX and the preview don't show it.
  - To check, compare the bone's `Transform` with the keys every frame in a playtest. Charybdis, LastCast, Locksmith, PaperTiger, Starjaw and TheFerryman also turn that far, and they play fine.
  - To fix it, delete that bone's `Pose` in every keyframe where it's within 6° of 180°, then replace the animation. Roblox glides over the gap. Only do this to a bone with no bones below it that turns at a steady speed. It made PaperTiger's fins worse.
  - TheFirstTide was fixed this way on December 25, 2026, only in the uploaded animation. Its FBX can't hold the fix, so **do it again after uploading that one from the file**. A re-import already brought the jump back once.

Ask before importing into the shared Studio place or publishing an animation.

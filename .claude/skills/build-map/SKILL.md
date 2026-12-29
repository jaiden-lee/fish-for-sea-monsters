---
name: build-map
description: Build a Roblox map, or a big piece of one, with exact hitboxes. Splits it into meshes, hitboxes, plain Studio parts and moving parts, models it in Blender, uploads it and assembles it in Studio. Use for islands, docks, buildings, scenery, water, waterfalls and anything players walk on. For a single prop with no hitbox work, use stud-modeling.
---

# Build a map

One Python file describes the map as square blocks. The scripts make three things from it, so they always match:

- **Meshes** for how it looks, in one FBX.
- **Hitboxes**, one invisible Part for every solid block.
- **The layout**, one RBXM with the hitboxes, the plain parts and a marker where each mesh goes.

[`maps/beacon_falls.py`](maps/beacon_falls.py) is the example to copy.

## 1. Sort the map first

Before modeling, list everything in the map and give each thing one row of this table. One object often splits into several rows: a lantern is a mesh, plus hitboxes, plus a glowing part.

| What it is | Where it's made | Hitbox |
| --- | --- | --- |
| Land, cliffs, stairs, paths | Blender, `Ground` | One box per group of columns with the same height |
| Docks, shops, props, rocks, tree trunks | Blender, `kit.piece` with solid blocks | One box per block |
| Leaves, flowers, rope | Blender, blocks with `solid=False` | None. Players walk through |
| Seas, ponds | Flat sheets with bones, `water.sheet` | None. One invisible floor below, so players wade |
| Rivers, waterfalls | Rows of stud slabs that follow a path, `MapWaterRow` | None. The river bed below is solid |
| Foam | Studio parts, `kit.native` | None |
| Glowing things | Studio parts with `material="Neon"` | None |
| Player colors, numbers | Studio parts, so a script can recolor them | Its own shape |
| Ladders | `TrussPart`, with the `MapLadder` tag | Its own shape |
| Anything that moves | Its own mesh or part with a `Map...` tag | None, see step 4 |

## 2. Rules for exact hitboxes

- **Never let Roblox guess a hitbox from a mesh.** Meshes have `CanCollide` off and the boxes do the work. Hull fills holes such as doorways, and PreciseConvexDecomposition is only close.
- **Split a complex shape into boxes.** An arch is two posts and a beam. A leaning palm is seven turned blocks. A curve is stairs of blocks.
- If a shape can't be made from boxes, split it into convex pieces, each its own MeshPart with `CollisionFidelity` Hull. Hull is exact only for convex shapes. The scripts don't do this for you.
- A step players walk up is at most 1.5 studs. Leave 6 studs of headroom.
- Players must be able to get out of every place they can fall into. Add steps or ladders.
- **Players stay out of the water, except in the pens (asked for by Kai).** After every change to the map, run [`scripts/studio_water_walls.luau`](scripts/studio_water_walls.luau). It puts invisible walls along the shore.
- **Invisible walls block clicks on signs behind them.** Give them their own collision group that only "Players" hits, like `WaterWalls`.
- `make_map.py` shoots about 25,000 rays at the picture and at the hitboxes. Both must be hit at the same spot.

## No flicker

Two faces in exactly the same place take turns being in front, and flicker. Kai calls this clipping.

- `lift` in [`no_flicker.py`](../stud-modeling/scripts/no_flicker.py) finds them and moves the smaller one out a bit. `export_ready.py` and `make_stations.py` use it by themselves. Use it in every new script that puts blocks together.
- Scenery far away needs a gap of 0.15 studs, and things close by 0.05.
- Swapping one model for a copy in the same place flickers too. Move one of them a little.

## Mountains and islands on the horizon

[`maps/far_isles.py`](maps/far_isles.py) makes them with `make_map.py far_isles`. They are one mesh around the whole map, so low graphics never hides it. Their studs are 4 times as big, so they still show from far away. The back sides are left out, and nobody can reach them, so there are no hitboxes.

- In Studio it's `Workspace.Map.FarIsles`, at (700, 25, 0) + (-5.355, 94, -7.391), turned by 180°.
- After changing it, or a fishing layer, cast in a playtest with `/catch Epic`, `Legendary`, `Mythic`, `Secret` and the three Forgotten ones, at `/depth 45` and `/depth 8000`. The map must never show in a cutscene (asked for by Kai).

**Uploaded models:** replace these with a `PATCH`, never a second upload.

| Model | ID | Model | ID |
| --- | --- | --- | --- |
| `FarIsles` | 89055647167655 | `5_TheAbyss` | 97299360381514 |
| `1_CoralReef` | 130339313256536 | `6_VolcanicTrench` | 81511794017435 |
| `2_KelpForest` | 131532168439015 | `7_TheVoid` | 86104942497819 |
| `3_SunkenCity` | 102449082903391 | `8_Unknown` | 73827156492884 |
| `4_MidnightZone` | 80069867724824 | | |

`insert_asset` turns a model toward the camera. Turn it back first: `model:PivotTo(mesh.CFrame.Rotation:Inverse() * model:GetPivot())`.

## 3. Build it

```powershell
python .claude/skills/build-map/scripts/make_map.py beacon_falls --out C:\Users\kaiwe\Documents\GameModels\FishiModels\BeaconFalls
```

It takes about 20 seconds. `--fast` skips the pictures, and `--only spawn,aerial` makes just those.

- Coordinates are Roblox's: X east, Y up, Z south. The water surface is Y 0.
- 1,200 triangles at most per piece. Cut land into sectors, and place one piece many times instead of modeling it again.
- All pieces share one texture with up to 36 colors. Take them from `Palette.Map` and `docs/agents/STYLE_GUIDE.md`. A color used with `solid=False` can't also be on a solid block of the same piece.
- Studs are drawn, one every 2 studs. Blocks show only whole studs, and faces thinner than 1.2 studs show none.
- Check the colors under both lights, `midday` and `afternoon`. Set `light` in `VIEWS`. It's only a rough guess of Roblox's light, so check again in Studio.
- Look at every picture next to the concept art. Fix, rebuild and look again, 2 or 3 times.
- `problems` in `report.json` must be empty.
- **Leave no pictures behind (Kai's rule):** test pictures and videos are only for checking. Delete them from the output folder when the work is done, for maps and layers. Textures need no PNG either: they are inside the FBX and the `.blend`, and the scripts remove the file. Pictures in `docs/concept_art/` stay.

## 4. Moving parts

`src/Client/MapMotion.local.luau` moves everything with a tag, on each player's own screen. Its numbers are `MapMotion` in `src/Shared/GameConfig.luau`.

| Tag | Moves |
| --- | --- |
| `MapPalm` | Sways around its middle, so center the crown on the trunk |
| `MapFloat`, `MapFoam` | Bobs up and down |
| `MapWaterRow` | Follows `Path`, then starts over. Needs `Row`, `Rows` and `X` |
| `MapFlowers` | Plants that lean in the wind, held at the bottom |
| `MapWater` | A sheet of water. Its `Flow` bones sway and rise |
| `MapFish`, `MapShadow` | Swims in the hole |

**Water** is stud style and calm, never realistic:

- A sheet's picture is square studs in patches of blue, white and grey, made by `stud_water`. Its bones bend the picture a little. Bones named `Edge` hold it still at the shore.
- Roblox has no custom shaders, so a real flow map isn't possible. Bending the sheet with bones is the closest thing.
- A river is one path with rows of slabs, from inside the rock to below the water. Both ends must be hidden. The number of rows must be a multiple of the kinds of row, so the streaks line up.
- Never put a solid disc under a deep hole. It hides the bottom.

- **Never move something players can stand on or bump into**, because its hitbox would stay behind.
- Use bones and an FBX animation only for things that bend, such as creatures. See the creature-animation skill.

## 5. Put it in Studio

The shared place is live and uploads are permanent, so only do this when the user asked for it.

1. The output folder must be approved: Roblox Studio > Start Page > Background agents > Permissions > Local file access. Only the user can do this. Never copy the files elsewhere to get around it.
2. Upload `<Name>_Kit.fbx`, `<Name>_Water.fbx` and `<Name>_Layout.rbxm` with `open_cloud_invoke`, as in the `rbx-import-asset` Roblox skill. The creator is the group. Insert all three into Workspace. Open Cloud doesn't take `.rbxmx`, so `rbxm.py` writes the binary format. Or the user does it by hand: File > Import 3D for the two FBX files, and right-click Workspace > Insert from File for the layout, which arrives as a model named `<Name>`. If Studio doesn't have that option, build the layout with `execute_luau` instead: send each piece's hitboxes once plus the list of places, read the land's hitboxes from the top faces of its meshes, and compare the totals with the layout file.
3. Set the values at the top of [`scripts/studio_assemble.luau`](scripts/studio_assemble.luau) and run it with `execute_luau`. `problems` must be empty. It also fixes two things the importer does: it turns every mesh around by 180°, and it puts the bones of all water sheets together in one `RootPart`.
4. Put a new map next to the old one. Replace the old one only after the other person agrees, because scripts look for `Map.Ponds` and `Map.FishingHole`.

## 6. Check it in Studio

- Compare screenshots with the pictures from Blender. Something off-center, such as the lighthouse, must be on the right side.
- Water is as see-through as the `Transparency` of its sheet. Start with `clear` in `studio_assemble.luau`. Any number above 0 also shows the see-through spots of the picture. A `SurfaceAppearance` isn't needed.
- Put an invisible `Ramp` (`shape="Wedge"`) over stairs. Exact steps feel bumpy to walk on.
- Roblox's camera ignores invisible hitboxes, so `MapCamera.local.luau` stops it at the `Island` and `Lighthouse` groups. Add new cliffs and buildings there.
- After Beacon Falls was built, moved or scaled, run [`scripts/studio_connect_map.luau`](scripts/studio_connect_map.luau). It puts the ponds, training spots, cast areas, shops and spawn of the game in the right place.
- `SHRINK` in `studio_assemble.luau` makes single things smaller, together with their hitboxes. Players look small next to shops when the whole map is scaled up, so check those first.
- **Only want another size? Don't build it again.** Use `ScaleTo` on the model in Studio, then run `studio_connect_map.luau`. Build again only when some parts should change and others not, and put the same change in the map's file.
- `SCALE` in `studio_assemble.luau` makes the whole map bigger. Paths and movement follow by themselves.
- **Keep lag low.** Measure in a playtest with `SceneAnalysisService:GetTriangleCompositionAsync()`, from the spawn, a dock and above. Beacon Falls needs about 50,000 triangles and 80 draw calls. Shadows are off in the whole game for now, so don't turn them on for a map.
- Things that move cost script time. Tag only what players notice, and leave out small extras like vines. `MapMotion` already skips what's behind the camera.
- **Test the lowest graphics level in a playtest:** set `settings().Rendering.QualityLevel` to `Level01`, wait a few seconds, take pictures, and set it back to `Automatic`. Parts whose nearest edge is more than about 500 studs away aren't drawn there. Big scenery that must always show needs one mesh that goes around the island, like the rings in `src/Client/FarSea.local.luau`.
- An endless sea is `FarSea.local.luau`. It uses the `SeaWater` and `SeaFloor` meshes and the picture of the map, so a new map needs the same names.
- A `Texture` on top of a part starts at the corner with the highest X and Z, and is turned by 180°. Turn the part by 180° to line it up with a mesh. A `BlockMesh` stretches it.
- Dark flat things under water need Neon, and floors under water need Fabric. Smooth plastic reflects the sky and looks silver.
- Turn on **Show Decomposition Geometry**, or make the `Hitboxes` folders see-through red for a moment.
- Write what could be better in `docs/agents/MAP_NOTES.md`.
- Playtest: walk the whole path, every dock, every stair and out of the water. Look at it on a phone-sized screen.

## 7. Underwater fishing layers

The eight layers under the fishing hole are not part of the island. Players only see them through the fishing camera, so they have no hitboxes. Sizes, depths and water colors are in [`maps/layers/layers.json`](maps/layers/layers.json), and [`maps/layers/coral_reef.py`](maps/layers/coral_reef.py) is the example to copy.

```powershell
python .claude/skills/build-map/scripts/make_layer.py coral_reef --out <temp folder>
```

It takes about 15 seconds. `--only top,middle` makes just those pictures. `scripts/contact_sheet.py FOLDER CoralReef` puts them all on one `CoralReef_sheet.jpg`. All layers share one folder (asked for by Kai), so every file starts with the name of its layer. Kai wants every layer saved only once, so use a temp folder here and delete it when done. The finished files are the ones in `Layers/Ready`, see below.

- **The view:** the line hangs down the middle and the camera hangs in front of it (+Z), looking toward -Z while fishing. The landmark goes there, at the back. The camera also circles the fish, so **every layer is finished all the way around** (asked for by Kai). Nothing may be inside `layer.clear` of the line or between it and the camera. The kit checks this.
- **Scale:** model in units of about the same size for every layer. Studio makes a layer `scale` times bigger, so deep layers have bigger rocks, studs and things.
- **Rock:** use `Rock`, cubes on a grid that you fill and carve with noise. It leaves out faces that the camera can't see. Keep `layer.radius(y)` as the rough shape of the walls, so the opening at the top and bottom fits the neighbor layers.
- **Things:** make each once with `layer.piece` and place it many times with `rock.spots`. Use `solid=False` on every block.
- **Three distances:** a few big things near the camera at the sides, the main scene behind the line, and a huge simple shape far back. Quiet, plain water around the hook, so the bobber, the dice and a black fish shape stay easy to read.
- **One landmark per layer** that players remember, seen from most depths. Never a second one at the front (+Z). Give the front its own ledges and plants, and copy only floating things with `layer.echo`.
- **Never use `Lure` (`#FF7466`)** or something close to it as an accent. It only means the bobber.
- **Glow** is `layer.native(..., material="Neon")`, small and only from the Midnight Zone down. Lamps are fine higher up.
- **Limits per layer:** aim for under 60,000 triangles, and fewer at the front than at the back. A camera looks at one half at a time, so the kit also stops you at 45,000 in one half. All limits are `LIMITS` in `layer_kit.py`.
- **Save triangles:** `rock.prune()` drops loose cubes. Rock steps in multiples of 8 units are the cheapest.
- **Openings:** keep solid rock all around in the top and bottom 10%, so nobody sees past the join.
- **Nothing leaves its layer.** Plants, smoke, chains and cracks end below the top and above the bottom, or they stick through the next layer's floor and walls. A chain starts behind the rock at the top, not above it.
- **Save the biggest surprise for the end.** Only the giant in Unknown opens an eye.

After changing any layer, test how they fit together. Build all eight into the same temp folder first:

```powershell
python .claude/skills/build-map/scripts/stack_layers.py <temp folder>
```

It takes about 25 seconds and stacks all of them at their real size. `holes` must be 0 at every join, which is checked from 8 sides. `open` says how much of a layer's wall is missing: it must be 0 too. The Void and Unknown have gaps in their rock, so `layer.shell` puts a closed dark box around them. Look at `stack.png` and the `join_` pictures too, not only at the numbers. Then copy the new sheets to `docs/concept_art/map/fishing-layers/`.

### Put the layers in Studio

Kai wants to import files that are complete, with nothing to assemble. This makes them, in about 35 seconds:

```powershell
python .claude/skills/build-map/scripts/export_ready.py --out C:\Users\kaiwe\Documents\GameModels\FishiModels\Layers
```

- `Ready/AllLayers.fbx` is the whole stack, at its real size and in its place under Beacon Falls. `Ready/1_CoralReef.fbx` and so on are single layers, which also land in their place.
- **To import:** File > Import, pick the file, tick **Anchored** and **Insert Using Scene Position**, leave **Merge Meshes** off, then Import. Without Anchored, Roblox deletes everything below -500 studs as soon as somebody presses Play. Anchored parts stay, tested down to -4,600.
- Still parts are joined into a few big meshes, back and front apart, so the half behind the camera isn't drawn. Fish schools, jellyfish and the 14 biggest plants of each layer are separate, so they can move later.
- An FBX can't hold Neon glow or see-through parts. Glow is a bright flat color and the light rays are left out, until [`scripts/studio_finish_layers.luau`](scripts/studio_finish_layers.luau) adds them. Always run it after an import: the eight single files landed at the wrong heights and unanchored, and it puts them right. `python scripts/finish_layers.py <ready.json> > <temp file>` fills in its numbers. Each layer is `PersistentPerPlayer`, so it always loads as a whole.
- `StreamingEnabled` is on in this place, so the game must send a layer before the camera goes there. `FishingService` does that for every layer a player can reach (`Model:AddPersistentPlayer`), and `src/Client/LayerLoader.luau` then loads its meshes and textures.

Tags say what moves. `src/Client/LayerMotion.local.luau` moves it, with the numbers in `LayerMotion` in `GameConfig`.

| Tag | Moves |
| --- | --- |
| `LayerSway`, `LayerHang` | Bends softly, held at the bottom or the top |
| `LayerFloat` | Drifts up and down |
| `LayerSpin` | Turns slowly around Y |
| `LayerPulse` | Glow that fades in and out |
| `LayerRay` | Light from above that drifts. May cross the middle |
| `LayerFish` | Tiny fish, faces -Z. Fish with the same `School` swim together |
| `GiantLid` | The open eyelid of the giant in Unknown, so it can blink |

Parts of one layer with the same number in the attribute `Together`, such as a jellyfish or the anchor, must move as one.

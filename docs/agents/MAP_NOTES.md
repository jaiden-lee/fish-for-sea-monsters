# Beacon Falls: what to improve in Studio

Last updated: December 27, 2026

The map comes from the [build-map skill](../../.claude/skills/build-map/SKILL.md). Change shapes in [`beacon_falls.py`](../../.claude/skills/build-map/maps/beacon_falls.py), and movement in `MapMotion` in `src/Shared/GameConfig.luau`. If you change a shape by hand in Studio, write it here, or the next build will undo it.

## Status

- **In Studio since December 25, 2026**, as `Workspace.Map.BeaconFalls`. The middle of the hole is at (700, 25, 0), and the game uses it since December 26. The old ponds, shops and hole are in `Workspace.Map.OldTestMap`, and nothing uses them.
- Its scale is 1 since December 26, 2026. It was 1.35 before. Kai wanted the smaller island back, with pens at least as big as at 1.35. So the pens in `beacon_falls.py` have 12 sides, are 84 studs wide and stand 158 studs from the middle. `MapMotion` and the far sea read the scale from the model, so `BeaconFalls:ScaleTo()` changes the size of everything at once, pens too. Run `studio_connect_map.luau` after it.
- The stalls are 21% smaller than in `beacon_falls.py`, because Kai found the shops too big, twice. A stall is about 10 studs tall. Their hitboxes shrank with them. The numbers are `SHRINK` in [`studio_assemble.luau`](../../.claude/skills/build-map/scripts/studio_assemble.luau), so a new build does the same.
- `src/Client/MapMotion.local.luau` moves it, and `src/Client/MapCamera.local.luau` keeps the camera out of rocks. Their numbers are `MapMotion` in `GameConfig`.
- Invisible parts named `Ramp` lie over both stairs and the step in each pen, so walking there is smooth.
- The files are on Kai's computer, in `Documents/GameModels/FishiModels/BeaconFalls`. `make_map.py` makes them again anywhere.
- Tested in Studio: hitboxes match what you see, except the ramps and the rope wraps on posts, which stick out a little on purpose. The path, both stairs and all six pens can be walked without getting stuck or jumping. The movement script takes about 0.8 ms per frame on Kai's laptop, at 60 FPS.
- The map is light to draw: about 44,000 triangles in all. Shadows used to cost more than twice that, and they are off in the whole game for now (`GlobalShadows` in Lighting).
- The light is bright midday, see the values in [`STYLE_GUIDE.md`](STYLE_GUIDE.md). Checked at the lowest graphics level in Studio, not on a real phone.
- `Workspace.Map.BlockClouds` has 25 clouds from 72 copies of one white block (`PenFloat`), in a ring around the island. They were made in Studio, not by the build script.
- **The sea runs to the horizon.** `src/Client/FarSea.local.luau` makes 35 still parts around the moving water, only while the camera is within 440 studs of the hole, so it never floods the old test map. You only see it in a playtest. Its numbers are `MapMotion.FarSea`. On the lowest graphics level, the far water is plain blue without studs. Once the old map is gone, `ShowDistance` can go.
- **Mountains and islands on the horizon** since December 27, 2026: `Workspace.Map.FarIsles`, one mesh of 19,888 triangles in a ring 560 to 840 studs from the hole, made by [`far_isles.py`](../../.claude/skills/build-map/maps/far_isles.py). It costs less than 1 FPS on Kai's laptop. If the scale of the map changes, scale it too.
- The lighthouse has a glowing lamp but no turning light beam. Kai didn't like it, so it was removed.
- Movement skips what's behind the camera. Plants, floats and foam move every frame near the camera, and every second frame farther away.

## Check first

- [ ] **See-through water.** It's the `Transparency` of each part in `WaterSheets`: the hole is 0.12, the sea 0.15 and the pens 0.25. Higher is clearer.
- [ ] **Bobber.** Is it easy to see in the hole? Casting works on this map now.
- [ ] **Speed on a phone.** Not tested. The map moves about 230 parts and 140 bones, minus what's behind the camera. If it's too much, lower `SmoothDistance` and `SmallDistance` first.

## Could be better

- [ ] Waterfall: soft mist where it lands, with a `ParticleEmitter`, and sound.
- [ ] Shore: a thin line of foam blocks where the sea meets the rocks.
- [ ] Clouds: on the lowest graphics level, most of them disappear, because Roblox doesn't draw parts more than about 500 studs away there.
- [ ] Edge of the sea: the invisible floor players wade on ends 432 studs from the middle of the hole, and past it they fall. Now that the sea looks endless, more of them will walk there. An invisible wall would stop them.
- [ ] A crab under a dock, and birds. The block clouds could drift slowly.
- [ ] Players stand on an invisible floor in the hole, even where it looks deep. Swimming would fit better.

## What the game added

[`studio_connect_map.luau`](../../.claude/skills/build-map/scripts/studio_connect_map.luau) makes the ponds, training spots, billboards, green cast areas, shop signs and spawn. It reads where the pens, docks and stalls are, so **run it again after moving, scaling or building the map again**. Don't move those parts by hand, because the next run puts them back.

- It needs these names in `BeaconFalls`: `Station1` to `Station6` with `PenFloor`, `CastDeck`, `PenPost` and `ToeStripe`, `Market` with `RodStall`, `BlueStall` and `Arch`, and `WaterSheets` with `PenWater` and `SeaFloor`.
- Keep the grass free next to each pen, where the training spot is: on the left when you look at the pen, and on the right at stations 3 and 6. The numbers are at the top of the script.
- Signs, piers and shops keep their size at any scale of the map. The fish limit sign of pond 6 is turned, so the lighthouse stairs stay free.
- [ ] Delete `OldTestMap` and the old green ground, once nobody wants them anymore.

## Fishing layers

**In Studio as full circles since December 25, 2026**, as `Workspace.Map.FishingLayers`, right under the hole of Beacon Falls. The top is at Y -250 and the bottom at -4,606. Every cast goes into them since December 26. `FishingLayers` has the attribute `Center`, the middle of the shaft, which the casting scripts read.

- Replaced on December 27, 2026 with versions without flickering surfaces.
- Each layer is one model, such as `3_SunkenCity`, with the attributes `Top`, `Height` and `Scale`. Everything is anchored and can't be touched.
- `src/Client/LayerMotion.local.luau` moves plants, fish schools, jellyfish, glow and light rays, and the giant blinks. Its numbers are `LayerMotion` in `GameConfig`. A layer rests unless the camera is in it.
- Tested in a playtest with the camera going all the way around: every layer loads whole, moves and runs at about 60 FPS on Kai's laptop. Not tested on a phone.
- The Void and Unknown have a closed dark box around them, so no sky shows through their gaps.
- **Loading:** Roblox doesn't load the deep layers by itself, because they're far from the player. `Player:RequestStreamAroundAsync` loads a whole layer in under 0.1 seconds in Studio, but it's unloaded again soon after. So `FishingService` keeps the layers of a cast loaded with `Player:AddReplicationFocus`, and lets go after it.
- Gold and orange glow is 20% darker than in Blender, or it turns plain yellow.

To do:

- [x] Cast into them. Tested with real casts in all eight, at about 60 FPS on Kai's laptop.
- [x] Give each layer its own light. See [the style guide](STYLE_GUIDE.md#light-in-each-region-proposed).
- [ ] Delete the old shaft, `Map.FishingHole.Shaft`, once nobody wants it anymore. Nothing uses it.
- [ ] Check that the dice are easy to read in front of the stone giant's mouth, near the bottom of Sunken City.

## From the art direction, not built

These need the map to be connected to fishing first:

- Rings and splashes for a cast and a bite.
- A rare catch that jumps where everyone can see it.
- The shared event with the lighthouse, the giant fin and bonus catches. It isn't in the design doc yet.
- The "Krillion" color reference was mentioned but not in the files, so the colors come from the written list.

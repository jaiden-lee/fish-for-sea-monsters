# Beacon Falls: what to improve in Studio

Last updated: December 25, 2026

The map comes from the [build-map skill](../../.claude/skills/build-map/SKILL.md). Change shapes in [`beacon_falls.py`](../../.claude/skills/build-map/maps/beacon_falls.py), and movement in `MapMotion` in `src/Shared/GameConfig.luau`. If you change a shape by hand in Studio, write it here, or the next build will undo it.

## Status

- **In Studio since December 25, 2026**, as `Workspace.Map.BeaconFalls`. The middle of the hole is at (700, 22, 0), next to the old test map, which is unchanged and still the one the game uses.
- It's scaled to 1.25, because Kai asked for it bigger twice. `MapMotion` reads the scale from the model, so `BeaconFalls:ScaleTo()` is all it takes to change it.
- `src/Client/MapMotion.local.luau` moves it, and `src/Client/MapCamera.local.luau` keeps the camera out of rocks. Their numbers are `MapMotion` in `GameConfig`.
- Invisible parts named `Ramp` lie over both stairs and the step in each pen, so walking there is smooth.
- The files are on Kai's computer, in `Documents/GameModels/FishiModels/BeaconFalls`. `make_map.py` makes them again anywhere.
- Tested in Studio: hitboxes match what you see, except the ramps and the rope wraps on posts, which stick out a little on purpose. The path, both stairs and all six pens can be walked without getting stuck or jumping. The movement script takes about 1 ms per frame on Kai's laptop, at 60 FPS.

## Check first

- [ ] **See-through water.** It's the `Transparency` of each part in `WaterSheets`: the hole is 0.12, the sea 0.15 and the pens 0.25. Higher is clearer.
- [ ] **Bobber.** Is it easy to see in the hole? Try it when casting works on this map.
- [ ] **Speed on a phone.** Not tested. The map moves about 230 parts and 140 bones, the slow ones every second frame. If it's too much, lower `SmallDistance` first.

## Could be better

- [ ] Glare: from some angles the sun makes sand and wood bright white. Less `EnvironmentSpecularScale` or `Bloom` in Lighting would help, but that changes the whole game, so decide together.
- [ ] Waterfall: soft mist where it lands, with a `ParticleEmitter`, and sound.
- [ ] Shore: a thin line of foam blocks where the sea meets the rocks.
- [ ] Sea: the edge of the round sea shows from high up. Fog or a bigger sheet would hide it.
- [ ] Sky and light: the art direction wants bright midday, and the game has late afternoon. Decide which. In Blender, midday keeps the water bright blue, and a warm afternoon light turns it duller and more teal. Compare `aerial.png` and `aerial_afternoon.png`.
- [ ] Clouds, a crab under a dock, and birds.
- [ ] Players stand on an invisible floor in the hole, even where it looks deep. Swimming would fit better.

## Before it replaces the old map

- [ ] Cast from the docks. Scripts look for `Map.FishingHole`.
- [ ] Turn the six pens into ponds. Scripts look for `Map.Ponds`.
- [ ] Find a place for the training spots.
- [ ] Move the spawn between the stalls.
- [ ] Decide what the blue stall is for. It could sell anchors.

## From the art direction, not built

These need the map to be connected to fishing first:

- Rings and splashes for a cast and a bite.
- A rare catch that jumps where everyone can see it.
- The shared event with the lighthouse, the giant fin and bonus catches. It isn't in the design doc yet.
- Coral, kelp, shipwreck and crystals inside the hole, for the depth regions.
- The "Krillion" color reference was mentioned but not in the files, so the colors come from the written list.

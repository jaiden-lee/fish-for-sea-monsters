# Beacon Falls: what to improve in Studio

Last updated: December 25, 2026

The map comes from the [build-map skill](../../.claude/skills/build-map/SKILL.md). Change shapes in [`beacon_falls.py`](../../.claude/skills/build-map/maps/beacon_falls.py), and movement in `MapMotion` in `src/Shared/GameConfig.luau`. If you change a shape by hand in Studio, write it here, or the next build will undo it.

## Status

- **Halfway into Studio.** On December 25, 2026, Kai imported the two FBX files by hand. The layout, `BeaconFalls_Layout.rbxmx`, isn't in yet, so nothing is assembled. The files are on Kai's computer, in `Documents/GameModels/FishiModels/BeaconFalls`. The steps are in the skill under "Put it in Studio".
- `MapMotion`, `GameConfig` and `Palette` are in Studio. `MapMotion` waits until `Workspace.Map.BeaconFalls` exists.
- Tested in Studio: the bones bend the water, and the floor and shapes show through it.
- Tested outside Studio: hitboxes match the picture on about 25,000 rays, all pieces are under 1,200 triangles, and the river loops without a jump.
- Never tried yet: `MapMotion.local.luau` in a playtest, and `studio_assemble.luau`.

## Check first

- [ ] **Water in the hole.** Is the middle dark enough, and is the bobber easy to see? Its colors are the `StudWaterDeep` line in `beacon_falls.py`.
- [ ] **See-through water.** Kai wants to tune this. It's the `Transparency` of each part in `WaterSheets`: the hole starts at 0.2, the sea at 0.15 and the pens at 0.25. Higher is clearer.
- [ ] **Water movement.** `Bend` and `Rise` under `Water` set how much it moves. Keep it calm.
- [ ] **Waterfalls.** Do the slabs start inside the rock and end under the water? `River.Speed` sets how fast they run.
- [ ] **Speed on a phone.** The map moves about 150 parts and 140 bones. If it's slow, lower `ShowDistance` or skip the pens' water first.

## Could be better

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

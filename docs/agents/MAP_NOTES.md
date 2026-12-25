# Beacon Falls: what to improve in Studio

Last updated: December 25, 2026

The map comes from the [build-map skill](../../.claude/skills/build-map/SKILL.md). Change shapes in [`beacon_falls.py`](../../.claude/skills/build-map/maps/beacon_falls.py), and movement in `MapMotion` in `src/Shared/GameConfig.luau`. If you change a shape by hand in Studio, write it here, or the next build will undo it.

## Status

- **In Studio since December 25, 2026**, as `Workspace.Map.BeaconFalls`. The middle of the hole is at (700, 22, 0), next to the old test map, which is unchanged and still the one the game uses.
- `src/Client/MapMotion.local.luau` moves it. All its numbers are `MapMotion` in `GameConfig`.
- The files are on Kai's computer, in `Documents/GameModels/FishiModels/BeaconFalls`. `make_map.py` makes them again anywhere.
- Tested in Studio: hitboxes match what you see on about 18,000 rays, except the rope wraps on posts, which stick out 0.15 studs on purpose. In a playtest, everything moves at 60 FPS on Kai's laptop, and the lighthouse stairs, bridges, a dock, its ladder, the steps out of the sea and a pen all work. Getting out of a pen takes a jump.

## Check first

- [ ] **See-through water.** It's the `Transparency` of each part in `WaterSheets`: the hole is 0.12, the sea 0.15 and the pens 0.25. Higher is clearer.
- [ ] **Bobber.** Is it easy to see in the hole? Try it when casting works on this map.
- [ ] **Speed on a phone.** Not tested. The map moves about 230 parts and 140 bones. If it's slow, lower `ShowDistance` or skip the pens' water first.
- [ ] A step inside each pen, so players can walk out without jumping.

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

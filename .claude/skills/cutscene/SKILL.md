---
name: cutscene
description: Plan, build, time and test animated scenes in this game, such as the catch animations per rarity, reveals, camera moves and big moments. Covers beats, camera, smooth slow-then-fast timing, moving models and transitions without pauses. Use with the vfx skill, which makes the effects and meshes that a scene plays.
---

# Cutscenes

The [`vfx` skill](../vfx/SKILL.md) makes the pieces: meshes, bits and bursts. This one puts them in order, moves the camera and decides the rhythm. Always read both, and [`stud-modeling`](../stud-modeling/SKILL.md) and [`creature-animation`](../creature-animation/SKILL.md) for a new model or a creature that moves.

| What | Where |
| --- | --- |
| The scene of every rare catch | `src/Client/CatchShow.luau`. Its top explains the units |
| Camera, shake, light and reveal | `src/Client/CastCutscene.luau` |
| Timing and rhythm | `CatchShow` in `src/Shared/GameConfig.luau` |
| Meshes, and meshes with bones | `ReplicatedStorage.VfxMeshes` and `VfxRigs` in Studio |

## 1. Plan the beats

Write this down before any code, with a time for each:

1. **Hook:** something is different, 0 to 1 second.
2. **Build-up:** it grows two or three times, each stronger than the last. Never the same strength twice.
3. **Hold:** a short, still moment right before the hit.
4. **Hit:** one big shape, sound, shake and zoom at the same moment.
5. **Settle:** everything slows down, and the fish is clear to see.

- One idea per scene that you can say in a sentence: "small clams give a big one their pearls", "tentacles crush a crystal".
- Rarer means another idea, place and rhythm, not only more bits. Epic is 2 to 3 seconds, Legendary 4, Mythic to Divine 5, Celestial 5 to 6, Eternal 6, Secret 6 to 7, Forgotten 8 to 9.
- Don't show the rarity early, and never change what the server decided.
- Check `GAME_DESIGN.md` for a reveal idea of that creature first.

## 2. How a scene is built

A scene is a function in `SHOWS`, named after a rarity or a creature. It makes its pieces and returns:

| Field | What it is |
| --- | --- |
| `Length` | Seconds, before the rhythm |
| `Hits` | The big moments, `{ time, strength }`. Time bends around them |
| `Cues` | Things that happen once: sounds, shakes and effects |
| `Update(t)` | Puts everything where it belongs at time `t` |
| `After(t)` | What stays around the catch for a moment |
| `Leave` | Goes to the empty place, for a scene that was skipped before it did |

**`Update` only depends on `t`.** Never add to a position every frame. That way it's smooth at any frame rate, can be slowed down, and can be looked at in any moment.

Everything is measured in units, and the fish is 10 of them, so a scene fits a tiny shrimp and a whale.

## 3. Rhythm: slow, then fast

- **`Hits` does the speed.** Time slows down right before a hit, rushes through it and settles, on one smooth curve. Strength 1 is a big moment, and 0.4 a small one. Use one to three strong ones per scene.
- **Every movement gets an ease.** `Quint Out` for a hit or an arrival, `Quad In` for something that falls or is pulled, `Back Out` for something that pops up, `Sine InOut` for the camera. Never `Linear`, except for spinning.
- **Overlap.** The next movement starts before the last one ends, by 0.1 to 0.3 seconds. A gap where nothing moves looks like lag.
- **Follow through.** Parts farther from the middle move a bit later, like a whip. Give every one its own delay.
- **Something always moves a little,** also in a hold: breathing, swaying, drifting.
- Mix speeds. A slow turn next to a fast flicker looks alive. All at one speed looks like a machine.

## 4. Models that move

One solid mesh that only gets bigger looks stiff. Choose one of these:

| It should | Do this | Example |
| --- | --- | --- |
| Flow up or down | Model it like a screw and turn it. The ridges seem to run along it. Turn the layers at different speeds | `Spout`, `SpoutLace`, `SpoutTop` |
| Bend and curl | Bones, with a wave that runs from the base to the tip. `stage:rig` and `stage:putRig` | `Tentacle` |
| Ripple, like hair or grass | Many copies of one small piece, each with its own delay | `ManeLock`, 60 times |
| Open, bite or talk | Its own mesh with the hinge as its `Origin` | `LionJaw`, `Shell` |
| Splash | Two or three copies that start 0.2 seconds apart and turn against each other, plus thrown drops | `SplashCrown` |

- **Water looks like the map's water (asked for by Kai),** with its studs and colors, in every scene. `stage:sea(tint)` makes a sea and returns what moves it: a height, and `wave(distance, angle)`, how high the water stands there. Use that for swells and rings that roll away, so the sea itself moves. A plain ball looked like it hadn't loaded.
- Something that breaks out of a swell starts on top of it, not at the flat sea below, or its points poke through too early.
- Never squash round things flat to make them go away. Shrink them evenly, sink them or fade them.
- Test a turning part in both directions. The wrong one makes the water run down.

**Studs (asked for by Kai):** every solid model has the square studs of the game: rock, trees, shells, skin and hair. Glass, crystals, light and small bits stay smooth. Studs are small and the same size on every model, 0.8 units, also on a giant one. Add the mesh, and how big the scene shows it, to `SHOWN` in `make_vfx_meshes.py` and `STUDDED` in `studio_vfx_kit.luau`.

### A world behind it

An empty background makes a big moment feel small. The First Tide is the example:

- **Three distances:** islands at 45 to 60 units, rocks at 80 to 95, and clouds, moon, stars and lights at 100 to 150. Farther things are more the color of the haze.
- **All the way around,** because the camera circles the catch.
- **Everything moves, slowly.** Clouds drift, islands float, and pictures slide with `stage:sea` and `stage:ribbon` (sea, waterfalls, northern lights).
- **It takes part in the story.** The sea is still before the drop lands, and the islands rise with the creature.
- Fog in the color of the sky (`Lighting.FogColor`) makes the horizon soft.
- **No flat skies (asked for by Kai).** Pass a cloud color to `stage:void`, and it paints faint studded clouds on the sky.
- Things that never move are placed once, not every frame. Big pale things need a darker color, or the light washes out their studs.
- Keep the middle calm, so the fish stays the clearest thing.

## 5. Sound

- **Every movement you see has a sound at the same moment:** cracks, creaks, chains, splashes, wind. Use `Sfx.play(name, volume, speed)` in a cue.
- **Each step of a build-up sounds deeper and louder** than the last. A break has three parts: a crack, the smash, and pieces that fall.
- Skip the silence at the start of a recording with `From` in `Sounds.luau`, or it comes late. Measure how loud it is: the first glass sound was nearly silent, and nobody heard it.
- Silence right before a hit makes it louder. The fight before the white flash is the example: three pulls that get stronger, no music, 0.3 seconds of quiet, then a hit, a splash and the catch tune at once. It's short, without a riser or drone: Allison found those buzzing and too much suspense.
- **A big hit is several sounds at once:** a deep one, one with a sharp start, and water or sparkle on top. Put them in `Sounds.Moments` and play them with `Sfx.moment`. A limiter keeps them from crackling.
- **The payoff must be louder than the build-up.** Measure both with an `AudioAnalyzer` (`RmsLevel`). The catch once felt weak because it was only half as loud as the bite.
- One nice sound isn't enough for a big moment (Allison's feedback). Layer a deep hit, the tune and something wet. Keep it low: Allison finds high-pitched sounds annoying.

## 6. Camera

- `stage:look(yaw, height, half, aim, near)`: `half` is how many units fit between the middle and the top of the screen.
- **Keep `near` at 1.5 or more when something circles the fish.** Close up, a thin ring fills half the screen.
- One slow move at a time, and push in before a hit. Pull back on the hit, so it feels big.
- Put rings and wings of light **behind** the fish with `stage:behind`. Nothing thick may cross it.
- The black bars and the text cover the top and bottom. Keep faces out of there.

## 7. Transitions

- **Never freeze.** The scene keeps moving until the screen is fully white. It once stopped 0.25 seconds before that, and it looked like lag.
- Cut between places only behind white, or when something breaks the picture.
- Everything leaves softly: bits fade out in their last third, and what stays around the catch goes after `StayTime`.
- Make models and clones while the screen is white, never in the middle of a move.
- Keep effects short. If you still see the last one when the next beat starts, cut its `Life`.
- Never more than two flashes in a second. With Reduce Motion, use `stage.calm` for spins and shakes.

## 8. Test it

1. **Look at still moments:** start, before the hit, hit, right after, and the reveal. Freeze the time and take a picture of each. Check them next to each other.
2. **Then play it for real,** at full speed and never frozen, with the test commands in Studio: `/catch Mythic` or `/catch KrillLion`, then cast. Stills don't show rhythm.
3. Measure the frame times of a whole cast. Look for single long frames, because those are the pauses that players feel.
4. Skip it early and late. Leave and die in the middle. Nothing may stay in `Workspace`, and the light has to come back.
5. Try a very small fish, a very big one, a shallow region and a deep one.
6. Phone-sized screen, and Reduce Motion.
7. **Several new scenes at once:** give each one to its own agent, which only writes its own `SHOWS` function. The main session plays every scene, sends back what isn't right and commits.
8. If someone else is playing in Studio, wait. Freezing or stopping their playtest looks like a bug to them.

## 9. Things that went wrong before

- **Light rays showed their blunt ends.** Make them so long that they end outside the picture.

- **Neon in a light color turns white, and orange, gold or lime turn yellow.** Mix the color with `Ink` by 0.25 to 0.45, or use `SmoothPlastic` for big things.
- **A beam of light hid the fish,** because even a faint cone is solid in front of it. Put it at `stage:behind(14)`.
- **Flat meshes stood on their edge.** `Corona`, `RippleRing` and `OrbitRing` lie flat. Turn them with `turn(-90, 0, 0)` to face the camera. `RayFan` already does.
- **A closed shape was shown from its side,** so nobody understood it. Look from the front while it's closed.
- **A glowing ring covered the fish.** The camera was inside it. See `near` above.
- **A dark fish in front of a dark sky** can't be seen. Give it some `heat`.
- **You could see through the closed clam.** The halves met at one point and were moved apart so they wouldn't cross. Model halves with a straight hinge and rims that fit into each other, and put a light inside.
- **The color of a mutation showed too early.** `stage.glow` is the mutation's color, so don't use it for something that always has its own color, like the golden clam.
- **The island showed in the empty place** after a deep cast, because that place was counted from the hook. It's now always at `VoidHeight`. Test every scene from the deepest region too.
- **Effects didn't play in the empty place,** because they check how far away the camera is. `stage:void` moves the camera along.

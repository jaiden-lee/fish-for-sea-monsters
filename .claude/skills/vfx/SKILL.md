---
name: vfx
description: Make visual effects for this game, such as splashes, bursts, trails, rings, sparkles, rarity reveals, auras and ambient bits, from a shared bank of smooth Blender models and pictures. Use for every new effect or change to one, and when adding a picture or mesh to the bank.
---

# Visual effects

An effect is **data, not code**: a list of layers in `src/Shared/Effects.luau`. One small player, `src/Client/Vfx.luau`, plays them all on each player's own screen.

| What | Where |
| --- | --- |
| Every effect, and the IDs of the pictures | `src/Shared/Effects.luau`. Its top explains every setting of a layer |
| The player | `src/Client/Vfx.luau` |
| The meshes | `ReplicatedStorage.VfxMeshes` in Studio |
| Distances and other numbers | `Vfx` in `src/Shared/GameConfig.luau` |
| Scripts that make the bank | [`scripts/`](scripts/) |

```lua
Vfx.play("CastSplash", position)
Vfx.play("DiceHit", position, { Scale = 2, Color = gold, Parent = folder })
local bubbles = Vfx.start("Thrash", hook)   -- keeps going
bubbles.stop()
```

## 1. Plan it first

1. Look at the moment in the game. What should the player feel, and what must stay readable? How long is it on screen, and how far is the camera?
2. Look for an effect you can reuse with another `Scale`, `Color` or `Amount`. Then for pieces of the bank below. Only then make a new piece.
3. Write down the three beats:
   - **Build-up**, 0 to 0.4 seconds: water pulled in, a swirl, a short dark moment. Only for big moments.
   - **Hit**, 0.1 to 0.3 seconds: one big clear shape, at full size almost at once.
   - **Fade**, 0.4 to 2 seconds: rings, bits and sparkles that slow down and shrink.

If the design doc doesn't have the moment, ask before adding it.

## 2. What makes it look good

- **One main shape,** seen in the first 0.1 seconds: a crown, spikes or a ring. Bits alone look like dust.
- **Blender models carry the effect.** They catch light and look solid from every side. Pictures only add speed lines, bubbles and small sparkles.
- **Three sizes:** one big shape, a few medium ones and many small ones.
- **Fast, then slow.** Meshes use `Ease = Style.Quint`. Bits get a high `Speed` with `Drag = 3`.
- **Stagger it.** Start the second ring 0.08 to 0.2 seconds later, with `At`. Never play everything at the same moment.
- **Leave softly and soon.** Bits fade by themselves near the end of their life. Kai found effects that stay too long, or stop suddenly, worse than small ones.
- **Change speed smoothly.** `Vfx.setPace` slows down everything thrown for a moment, right before a hit. See the [`cutscene` skill](../cutscene/SKILL.md) for whole scenes.
- **Water never stands still (asked for by Kai).** It shoots up, curls over and falls back into the surface. One mesh that only grows and fades looks static. Use the `LiveCrown` rig for a big splash and `Steps` for a small one, let a jet rise from the middle as the crown falls, and throw drops at different speeds.
- **Shrink to nothing.** End `Size` at 0 instead of only fading. See-through bits look muddy.
- **Vary it.** Life, speed, size and spin are ranges, so no two bits are the same.
- **Two or three colors:** one main color, `Pearl` or `Foam` for light, and one accent. All from `Palette.luau`.
- **Weather is calm (asked for by Kai).** Few thin, see-through raindrops. Too many, or a dark grey picture, is too much at once.
- **Glow is for rewards.** `Neon` and a high `Glow` everywhere makes nothing special.
- **Rarer means another shape and timing,** not just more bits. See the `Catch…` effects: Common is one ring, Mythic breathes in first.
- **Water looks like the map's water (asked for by Kai).** Water and foam meshes have its square studs and its blue, white and grey patches. Never plain and smooth, because that looks like the texture didn't load. See "How to give water its studs" below.
- **Water and white rings are a bit see-through.** They come up softly and fade out, and are never fully solid. Use `WAVE`, `FAINT`, `WET` and `FOAMY` in `Effects.luau`.
- **Smooth and round, but still a cartoon.** Clean curves, simple shapes and flat colors. The shapes of effects are round, and studs are only drawn on them. No realistic water or smoke.

## 3. The bank

**Reach for a mesh first.** Kai asked for this: effects made of Blender models look much better than flat pictures or Roblox parts. Pictures are for small, thin or see-through things.

| Mesh | Looks like | Triangles |
| --- | --- | --- |
| `SplashCrown` and `CrownFoam` | Bowl of water with pointed fingers, and round drops on their tips. Give both the same sizes and no `Turn` | 756, 896 |
| `WaterColumn` and `ColumnFoam` | Water shooting up, and its puffy cap | 480, 680 |
| `RippleRing` | Soft flat ring | 448 |
| `ShockRing` | Wave that leans out | 672 |
| `Vortex` | Whirlpool with three arms | 600 |
| `Swoosh` | Flat crescent. Turn it for a swing | 296 |
| `Helix` | Two ribbons that climb around something | 656 |
| `SpikeBurst` | 3D comic hit | 656 |
| `RayFan` | Flat light rays | 288 |
| `ShardRing` | Crystals shooting out of the ground | 480 |
| `Lightning` | Bolt with two arms | 104 |
| `FoamBall` | One big puff of foam | 320 |
| `WindCurl` | A gust with a rolled end | 328 |
| `Snowflake` | A thick snowflake | 432 |

Made for the catch animations in `CatchShow.luau`, but free to use anywhere:

| Mesh | Looks like |
| --- | --- |
| `Spout`, `SpoutLace`, `SpoutTop`, `SpoutFoam` | A twisted waterspout, its foam ribbons, the water that falls over, and foam around the bottom. Turn them at different speeds and it flows |
| `LiveCrown`, in `VfxRigs` | A splash with 9 fingers that curl over, white at their tips. Play it with `Rig`, `Size`, `Lift` and `Curl` | 1,080 |
| `Tentacle`, in `VfxRigs` | A tentacle with 10 bones. See "A piece that bends" below |
| `TideWave` | A ring of water that curls to the middle |
| `TideCrown` | `SplashCrown` with small studs, for a giant splash. Origin and size are the same |
| `Swell`, in `VfxRigs` | A round piece of sea with 73 bones, which `stage:sea` in `CatchShow.luau` bends into hills and rolling waves |
| `OrbitRing`, `Corona`, `LightCone` | A slim ring with gems, flames around a black sun, a beam of light |
| `Globe` | A smooth ball. It also shows from the inside, as a sky |
| `Crack`, `Pane` | Breaking glass and its splinters |
| `Shell`, `ShellInside`, `Cocoon` | Half a giant clam with its hinge as the origin, its pearly lining, and a giant crystal. Two halves turned over fit without a gap |
| `Coral` | Round branches that fork, standing on its origin |
| `ChainLink`, `BigHook` | A chain and a hook |
| `Lion…` and `ManeLock` | A lion's head with a jaw that opens, and one lock of its mane |
| `IsleRock`, `IsleGrass`, `IsleTrunk`, `IsleBloom` | A floating island with a cherry tree, in four colors. They share one origin |
| `StudCloud` | A cloud of three studded blocks, 10 studs long. A Model made of the map's own cloud blocks, so it isn't in the kit. Color its `SurfaceAppearance`s. **Use this one above water** |
| `StudBank`, `Column`, `Feather`, `Cog`, `Planet`, `PlanetBig`, `Meteor` | Studded things for a background: a cloud, a broken marble column, a feather, a gear, a small and a giant planet, a rock in space |
| `SeaArch`, `CloudBank`, `MoonMarks` | A rock arch, a long cloud, and craters for a `Globe` of the same size |

These are light enough to throw many of, with a `Count`:

| Mesh | Looks like | Triangles |
| --- | --- | --- |
| `Droplet` | Water drop. `Along = true, Angle = { 180, 180 }` | 140 |
| `Puff` | Small puff of foam | 80 |
| `Star` | Puffy star with four points | 32 |
| `Shard` | Crystal | 48 |
| `SpeedLine` | Long needle | 60 |

All pictures are white with smooth edges, so any color works. Their top is up.

| Picture | Looks like | Good for |
| --- | --- | --- |
| `Ring` | Wave that fades inward | Shockwaves toward the camera |
| `Bubble` | Round bubble with a shine | Everything under water |
| `Mist` | Cartoon cloud | Behind splashes, waterfalls |
| `Impact` | Comic hit with spikes | Bites, landings |
| `Streak` | Speed line | Speed, bursts. `Along = true` |
| `Bolt` | Lightning | Electric creatures, Mythics |
| `Sparkle` | Twinkling star | Small ones around the 3D stars |
| `Flare` | Big star with long points | One flash at a hit |
| `Glow` | Soft round light | Fireflies, auras |
| `Rays` | Light rays | Behind a reward |
| `Ember` | Glowing dot | Lava, gold dust |
| `Swirl` | Spiral | Water pulled in |
| `Wisp` | Ghostly flame | Ghosts, Unknown |
| `Shard`, `Leaf`, `Snowflake` | Crystal, leaf, snowflake | Small things that drift by |

**Pictures that slide:** `SeaLight` (light on water), `Falling` (a waterfall) and `Aurora` repeat without a seam. Use them on a `Beam` or a `Texture`, or with `stage:sea` and `stage:ribbon` in `CatchShow.luau`. The top of a picture points along the beam. Draw a new one with `tile`, or an empty border shows as a line.

**Water of the map:** `StudSea` is the same picture as the sea on the map. `StudWave` is for pieces that stand up: dark at the bottom, white at the top. `StudFall` is for falling water and slides on a `Beam`.

**`StudSky`** is clouds made of square studs, for an empty sky of any color. `stage:void` wraps it around the whole scene: give it the color of the clouds and how see-through they are, from 0.5 to 0.75.

**`Studs`** lies over the color of solid models. See below.

### How to model a smooth piece

- **One closed surface, never a row of boxes.** The first shockwave was 20 boxes in a circle. Every corner showed, and where see-through boxes overlapped they were darker.
- Use the helpers in `make_vfx_meshes.py`: `spin` for rings and waves, `stack` for drops and columns, `sweep` for ribbons, `tube` for hoses, `cloud` for foam.
- Big rings need about 56 steps around to look round. Small thrown pieces need 6 to 10.
- Shade it smooth. Only crystals and lightning keep flat sides (`sharp`).
- Give it a shape that's thick in the middle and thin at the ends, so it looks like it moves.
- **A piece that bends** needs bones, made with `rigged` in `make_vfx_meshes.py`. The splash is `VfxLiveCrown.fbx`, model `80588311304337`. The tentacle is `VfxTentacle.fbx`, one mesh with bones `B1` to `B10`. It's model `72388851872286`, replaced with a `PATCH` like the kit. Insert it in `ServerStorage` as `VfxTentacle`, and `studio_vfx_kit.luau` puts it in `ReplicatedStorage.VfxRigs`.
- **Soft shapes, such as a face, a cloud or a rock,** are sculpted: melt `egg` and `rod` together with `melt`, take parts away with `cut`, and give the form to `sculpt`. Keep it inside its space, or it stops with an error.
- **Solid things get square studs, small and the same size on every model (asked for by Kai).** One stud is `STUD` = 0.8 units, where the fish is 10 units long. Never pick a size for one model. Write in `SHOWN` how many times its own size the scene shows the mesh, and the script works out the rest. Change it when the scene's size changes. Give it a side in `FACING` if it's seen from one side, so the studs don't break up there. Then add it to `STUDDED` in `studio_vfx_kit.luau`. Glass, crystals, light and small bits stay smooth, and water has its own rule below. Neon can't have studs.
- **How to give water its studs:** add the mesh to `WATER` in `make_vfx_meshes.py` and in `studio_vfx_kit.luau`. The numbers are how many studs go around, and which part of `StudWave`'s height it shows: about 0.05 to 0.95 for water, 0.84 to 0.99 for foam. Pick as many studs as it takes to match the size of those next to it. Keep white for the tips, or the studs disappear. A wave that lies flat counts from its outer edge to its lip, not by height, or its studs get stretched.
- **A sea that swells** is one mesh with bones, never a ball that grows out of a flat sheet. Copy `Swell`. Its model is `109645162668813`.
- No Roblox `Part`, such as a `Ball` or a block, in an effect. The one exception is the flat sheet of `stage:sea`.

## 4. Add a new piece

Work in a temporary folder and delete it afterwards. The scripts can always make everything again.

1. **Picture:** add a function with `@picture` to [`make_vfx_textures.py`](scripts/make_vfx_textures.py). **Mesh:** add one with `@piece` to [`make_vfx_meshes.py`](scripts/make_vfx_meshes.py), with 900 triangles at most, and 150 for one that is thrown.
2. Make only the new one and look at it:

   ```powershell
   python .claude/skills/vfx/scripts/make_vfx_textures.py --out <folder> --only Name --sheet
   python .claude/skills/vfx/scripts/make_vfx_meshes.py --out <folder> --only Name
   ```

3. Upload it with `open_cloud_invoke` to the group. **Meshes:** always make the whole kit and replace model `130363549167818` with a `PATCH`, never a second upload. **Pictures** can't be replaced on Roblox, so look at them well before uploading. They need the type `Image`, not `Decal`. Uploads are permanent, so only do it when the user agreed. The folder must be approved in Studio under Local file access. Only the user can do that.
4. **Picture:** put its ID in `Effects.Pictures`. **Mesh:** insert the model in `ServerStorage` as `VfxKit`, add its origin from `meshes.json` to [`studio_vfx_kit.luau`](scripts/studio_vfx_kit.luau), and run that.
5. Add it to the tables above.

## 5. Test it

1. Start a playtest and run [`studio_vfx_preview.luau`](scripts/studio_vfx_preview.luau) on the Client. It plays one effect at five moments next to each other, so one screenshot shows all of it. Look, change, look again, 2 or 3 times.
2. Then see it in the real moment, with the real camera. An effect that looks good alone can still hide the fish or the text.
3. Cut it short: leave, die or skip in the middle. Nothing may stay behind in `Workspace.Vfx`.
4. Compare the frame time during the effect with the time before it. Only write down what you measured.
5. Check it on a phone-sized screen, and with Reduce Motion.

## 6. Keep it fast

- Up to about 60 bits for a normal effect and 150 for a Mythic. Up to 6 big meshes, about 30 thrown ones, and one light for Legendary and Mythic only.
- No more than `MaxThrown` meshes fly at once. They share one connection and no physics.
- Mark layers that aren't needed far away with `Extra`, and bright flashes with `Flash`. Reduce Motion leaves those out.
- Never more than two flashes in a second.
- **Anything there can be many of,** such as pond fish and what floats around them, asks `src/Client/Sight.luau` how often to move: every frame up close, less often far away, and hardly at all out of view. Move them together with `Workspace:BulkMoveTo`, never with `PivotTo` one by one. Pause their emitters with `set` from `Vfx.start`, and set a `Size` only when it changes.
- **Whatever starts when something enters Workspace has to stop when it leaves.** A held fish comes and goes with every cast, and its animation and sparkles once piled up.
- Test with six full ponds of 20 fish in a storm. On January 2, 2027 that went from 32.5 to 24.1 ms per frame in Studio, and clear weather without extra fish took about 20.
- **Phones come first (asked for by Kai),** because most players use one. `src/Client/Power.luau` says if this is a phone or a slow device. `Vfx` then throws fewer bits, things far away stop moving sooner, and big water moves less often. Ask `Power.isLight()` in anything new that is heavy.
- Effects run on the client only. The server sends what happened, never the effect. Rarity always comes from the server.

### Weather and things around a fish

- `src/Client/WeatherSky.local.luau` plays the weather. What falls comes out of a flat box that moves along with the camera, so few bits are enough. Test it with `/weather Rain`.
- `src/Client/FishAuras.local.luau` puts pieces around every fish with the `AuraFish` tag. A new weather mutation needs a builder there, and `Aura<Name>` and `Catch<Name>` in `Effects`.
- `Vfx` skips effects more than 150 studs away, divided by their `Scale`. Give something far away a big `Scale` and small sizes.
- **Next to the map, match the map (asked for by Kai):** smooth clouds looked wrong beside its studded ones.
- A model that was made smaller remembers its scale, and `ScaleTo` starts from the original. The first clouds came out 15 times too big. Put the parts in a new Model.

## 7. Save it

Commit, pull and push before a big change and again after it, and save the place with `save_place`.

## 8. Things that went wrong before

- **Pictures flew sideways.** `VelocityParallel` lines up the side of a picture, not its top. `Along` already turns it by -90 degrees.
- **The first splash was empty.** Loading a plain ID ahead fails, so `Vfx` loads a Decal. A picture can still be missing for some minutes after its upload.
- **The preview camera jumped back.** `execute_luau` resets the camera when it ends, so the preview script holds it with `BindToRenderStep`.
- **A reveal was invisible** behind the white flash. Wait for it with `EffectDelay` in `CatchReveal`.
- **A ring covered the whole screen in every new region.** It stood still, and the camera fell through it. Give a mesh `On`, the part it should move along with, whenever the camera moves past. Leave out thin lines right next to the camera too (`LineGap`).
- **Bits stayed behind a moving part.** Move it with `CFrame`. Changing `Position` doesn't take welded parts along.
- **A wrong name stopped the whole cast.** `Vfx` now only warns, so read the console after a test.

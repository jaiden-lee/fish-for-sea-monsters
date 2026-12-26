---
name: vfx
description: Make visual effects for this game, such as splashes, bursts, trails, rings, sparkles, rarity reveals, auras and ambient bits, from a shared bank of pixel pictures and Blender meshes. Use for every new effect or change to one, and when adding a picture or mesh to the bank.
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
- **Mix meshes and pictures.** Meshes give depth and fit the block style. Pictures give speed and sparkle.
- **Three sizes:** one big shape, a few medium ones and many small ones.
- **Fast, then slow.** Meshes use `Ease = Style.Quint`. Bits get a high `Speed` with `Drag = 3`.
- **Stagger it.** Start the second ring 0.08 to 0.2 seconds later, with `At`. Never play everything at the same moment.
- **Shrink to nothing.** End `Size` at 0 instead of only fading. See-through bits look muddy.
- **Vary it.** Life, speed, size and spin are ranges, so no two bits are the same.
- **Two or three colors:** one main color, `Pearl` or `Foam` for light, and one accent. All from `Palette.luau`.
- **Glow is for rewards.** `Neon` and a high `Glow` everywhere makes nothing special.
- **Rarer means another shape and timing,** not just more bits. See the `Catch…` effects: Common is one ring, Mythic breathes in first.
- **Stay square.** Pixel blocks and stepped shapes, never smooth smoke or realistic water.

## 3. The bank

All pictures are white, so any color works. Their top is up.

| Picture | Looks like | Good for |
| --- | --- | --- |
| `Foam` | Chunky white blocks | Splashes, spray |
| `Drop` | Water drop | Splashes. `Along = true, Angle = { 180, 180 }` |
| `Bubble` | Square-edged bubble | Everything under water |
| `Mist` | Soft block cloud | Behind splashes, waterfalls |
| `Splash` | Burst that breaks up (moves) | Small, cheap splash |
| `Ripple` | Ring that breaks up (moves) | Small, cheap ripple. `Flat = true` |
| `Ring` | Clean pixel ring | Shockwaves toward the camera |
| `Impact` | Comic hit with spikes | Bites, landings |
| `Streak` | Speed line | Speed, bursts. `Along = true` |
| `Slash` | Crescent | Claws, tails, swings |
| `Bolt` | Lightning | Electric creatures, Mythics |
| `Sparkle` | Twinkling star | Rewards |
| `Flare` | Big star with long points | One flash at a hit |
| `Glow` | Soft round light. The only smooth one | Fireflies, auras |
| `Rays` | Light rays | Behind a reward |
| `Ember` | Small glowing square | Lava, gold dust |
| `Swirl` | Spiral | Water pulled in |
| `Wisp` | Ghostly flame | Ghosts, Unknown |
| `Shard` | Crystal | Ice, crystals |
| `Leaf` | Leaf | Kelp, palms |
| `Flow`, `Tail` | Strips | Textures for a Beam or a Trail |

| Mesh | Looks like | Triangles |
| --- | --- | --- |
| `SplashCrown` and `CrownFoam` | Crown of water, and the foam on its tips | 288, 360 |
| `WaterColumn` and `ColumnFoam` | Water shooting up, and its foam cap | 108, 216 |
| `RippleRing` | Flat ring | 240 |
| `ShockRing` | Ring with a wall that leans out | 480 |
| `Vortex` | Whirlpool with three arms | 432 |
| `Swoosh` | Flat crescent. Turn it for a swing | 192 |
| `Helix` | Two ribbons that climb around something | 432 |
| `SpikeBurst` | 3D comic hit | 156 |
| `RayFan` | Flat light rays | 144 |
| `Shard`, `ShardRing` | Crystal, and crystals shooting out of the ground | 24, 120 |
| `Lightning` | Bolt | 96 |
| `FoamBall`, `Droplet` | Round shapes in steps | 72, 60 |

## 4. Add a new piece

Work in a temporary folder and delete it afterwards. The scripts can always make everything again.

1. **Picture:** add a function with `@picture` to [`make_vfx_textures.py`](scripts/make_vfx_textures.py). **Mesh:** add one with `@piece` to [`make_vfx_meshes.py`](scripts/make_vfx_meshes.py), with 500 triangles at most.
2. Make only the new one and look at it:

   ```powershell
   python .claude/skills/vfx/scripts/make_vfx_textures.py --out <folder> --only Name --sheet
   python .claude/skills/vfx/scripts/make_vfx_meshes.py --out <folder> --only Name
   ```

3. Upload it with `open_cloud_invoke` to the group. Pictures need the type `Image`, not `Decal`. Uploads are permanent, so upload each piece once, and only when the user agreed. The folder must be approved in Studio under Local file access. Only the user can do that.
4. **Picture:** put its ID in `Effects.Pictures`. **Mesh:** insert the FBX in `ServerStorage` as `VfxKit`, add its origin from `meshes.json` to [`studio_vfx_kit.luau`](scripts/studio_vfx_kit.luau), and run that.
5. Add it to the tables above.

## 5. Test it

1. Start a playtest and run [`studio_vfx_preview.luau`](scripts/studio_vfx_preview.luau) on the Client. It plays one effect at five moments next to each other, so one screenshot shows all of it. Look, change, look again, 2 or 3 times.
2. Then see it in the real moment, with the real camera. An effect that looks good alone can still hide the fish or the text.
3. Cut it short: leave, die or skip in the middle. Nothing may stay behind in `Workspace.Vfx`.
4. Compare the frame time during the effect with the time before it. Only write down what you measured.
5. Check it on a phone-sized screen, and with Reduce Motion.

## 6. Keep it fast

- Up to about 60 bits for a normal effect and 150 for a Mythic. Up to 6 meshes, and one light for Legendary and Mythic only.
- Mark layers that aren't needed far away with `Extra`, and bright flashes with `Flash`. Reduce Motion leaves those out.
- Never more than two flashes in a second.
- Effects run on the client only. The server sends what happened, never the effect. Rarity always comes from the server.

## 7. Things that went wrong before

- **Pictures flew sideways.** `VelocityParallel` lines up the side of a picture, not its top. `Along` already turns it by -90 degrees.
- **The first splash was empty.** Loading a plain ID ahead fails, so `Vfx` loads a Decal. A picture can still be missing for some minutes after its upload.
- **The preview camera jumped back.** `execute_luau` resets the camera when it ends, so the preview script holds it with `BindToRenderStep`.
- **A reveal was invisible** behind the white flash. Wait for it with `EffectDelay` in `CatchReveal`.
- **Bits stayed behind a moving part.** Move it with `CFrame`. Changing `Position` doesn't take welded parts along.
- **A wrong name stopped the whole cast.** `Vfx` now only warns, so read the console after a test.

# Style guide

Last updated: January 1, 2027

How the game looks: colors, menus, sea creatures, 3D models and the map. Read this before making anything a player can see.

- **Decided:** agreed. Ask before changing it.
- **Proposed:** a starting point. Use it, and tune it if it looks wrong in the game.

Every color lives in `src/Shared/Palette.luau`. This file says what each one is for. When you change a color or a rule, update both in the same commit.

## The look in three rules

1. **Soft on top, dark at the bottom** (decided). The surface is warm and pastel. The water gets darker in every region.
2. **Coral is the bobber** (decided). `Lure` stays the same color at every depth, so you always find the hook. Menus have [their own colors](#menus).
3. **Cartoony, low fidelity, Roblox studs** (decided). Simple chunky shapes and flat colors. No realistic textures.

The concept art shows what things are and where they go. This guide decides the colors and style of menus, the map and water. For which creature a fish is and its main colors, its own image still wins.

## Colors

### Main colors (decided)

For the world and the cutscenes. Menus use [their own](#menus).

| Name | Hex | Use |
| --- | --- | --- |
| `Lure` | `#FF7466` | The glowing tip of every bobber |
| `Pearl` | `#FFF6E9` | Fishing line, light details |
| `Butter` | `#FFD66B` | Warm lights, monster eyes |
| `Glow` | `#C8FFD4` | Glowing lights and glowing monster eyes |
| `Ink` | `#14183A` | Dark shapes, black bars in cutscenes |

### Water

The color at the top of each region. For the throw meter and the training bar.

| Region | Hex | Text on it |
| --- | --- | --- |
| 1. Coral Reef | `#5FE3DC` | `Ink` |
| 2. Kelp Forest | `#2FC3CB` | `Ink` |
| 3. Sunken City | `#17857F` | `Pearl` |
| 4. Midnight Zone | `#1D5F93` | `Pearl` |
| 5. The Abyss | `#3A2C86` | `Pearl` |
| 6. Volcanic Trench | `#141B4F` | `Pearl` |
| 7. The Void | `#4A1420` | `Pearl` |
| 8. Unknown | `#160C33` | `Pearl` |

All proposed. They come from the [fishing layers](GAME_DESIGN.md#fishing-layers), and replaced the old six regions on December 26, 2026. They are `Palette.Water`. `Bottom` (`#02161C`) is the very bottom of Unknown.

### Light in each region (proposed)

Kai asked on December 25, 2026 for lighting that fits the mood of each region.

| Region | Mood | Shade | Fog | Lamp on the hook |
| --- | --- | --- | --- | --- |
| 1. Coral Reef | Sunny and cheerful | `#A6CFD6` | `#6FE6E0` | none |
| 2. Kelp Forest | Soft green forest light | `#6FA58C` | `#2FA88F` | none |
| 3. Sunken City | Teal dusk with golden lamps | `#6A9A9C` | `#17646C` | `#FFC46B` |
| 4. Midnight Zone | Deep blue night, pink and mint glow | `#9A92DC` | `#2A3C96` | `#FFB8F0` |
| 5. The Abyss | Cold and lonely violet-grey | `#9A96AE` | `#35305E` | `#A8F2FF` |
| 6. Volcanic Trench | Dark red, lit by lava | `#BC8E84` | `#5E2418` | `#FFA65A` |
| 7. The Void | Purple space around a bright eclipse | `#A892CC` | `#2E1B50` | `#CFE9FF` |
| 8. Unknown | Eerie sea-green gloom | `#7FB8AA` | `#14483F` | `#A6FFDA` |

- The colors are `Palette.WaterLight`, and the strengths are `RegionLights` in `src/Shared/GameConfig.luau`. The light fades from one region to the next as the hook falls.
- Keep the fog lighter than `Ink`, or nobody sees the dark fish before it bites. In dark regions it also has a faint `Glow` outline (`FishOutline`).
- Under water, the Atmosphere is taken away and plain fog is used. An Atmosphere mixes the day sky into the distance, and that made the deep regions milky grey-blue.

### Rarity (decided)

| Common | Uncommon | Rare | Epic | Legendary | Mythic |
| --- | --- | --- | --- | --- | --- |
| `#D5DEE3` | `#6CC45A` | `#4FA3E8` | `#B884F5` | `#FFC233` | `#FF5F57` |

Proposed, for the tiers above Mythic, in order:

| Ascended | Divine | Celestial | Eternal | Secret | Forgotten |
| --- | --- | --- | --- | --- | --- |
| `#FF8A2B` | `#FFF0A6` | `#7C86FF` | `#C4FF45` | `#2EF2D0` | `#FF4FA8` |

These are for text. Cards and pictures use a deeper version, `Palette.Ui.Rarity`. For Common that's slate, `#5C7482`. Always write the rarity name too, so it never depends on color alone.

### Mutations (proposed)

| Gold | Frozen | Jade | Ruby | Diamond | Rainbow |
| --- | --- | --- | --- | --- | --- |
| `#FFC93C` | `#A6DCFF` | `#3FD98A` | `#FF3B5C` | `#D6F6FF` | `#FF9BE8` |

From the weather, for the text and the effects around the fish. They never change the fish itself:

| Rainy | Windy | Snowy | Lightning | Starry |
| --- | --- | --- | --- | --- |
| `#5CB8FF` | `#A8F0D0` | `#F2FAFF` | `#FFE94A` | `#C9A2FF` |

In a name, each word has its own color, and the kind of fish is white. All but Rainbow give the fish their color, with dark parts a bit darker. Text about a mutation uses it too. A Rainbow fish gets every color, so its hex is only for text.

### Weather (proposed)

Each weather tints the picture, the far sky and its clouds. They are `Palette.Weather`, and the strengths are `WeatherSky` in `GameConfig`. The timer is only an icon and the time, without a box: `Gray` while waiting, and in the mutation's text color while it's there. Its card of details is `Panel`, or the color of the weather while it's there: Rain `#2C6E9E`, Wind `#2F7F6B`, Snow `#5F86AD`, Thunder `#4B4A8F` and Stars `#6B3FA0`.

- **Clouds are studded blocks,** the same as the map's own, also the little ones over a fish.
- **Bright and calm, never bleak (asked for by Kai).** Colors stay strong, also in a storm. Few raindrops, thin and see-through, and soft lightning.

### World (proposed)

| Name | Hex | Use |
| --- | --- | --- |
| `Sky` | `#FFD8C9` | Sunset sky near the horizon. Not used since the lighting became midday |
| `Foam` | `#DFF7EE` | Bubbles, splashes, ripples, waterfalls |
| `PondWater` | `#4FC3C9` | Water in player ponds |
| `Sand` | `#FFE3B0` | Paths and beach |
| `Grass` | `#8CCB7A` | Island |
| `Leaf` | `#1F837F` | Palms, kelp |
| `Wood` | `#C98A5A` | Dock tops, fences |
| `WoodDark` | `#7C4726` | Posts, rods, trims |
| `CoralPink` | `#F27FA5` | Coral, the starter worm |

### Player colors (proposed)

One per player, on their cast spot, training spot and pond posts: Blue `#5B9BE8`, Red `#E85D5D`, Yellow `#F4C95D`, Green `#62C07A`, Purple `#A77BE0`, Orange `#F59A55`, Pink `#FF86B8`.

### Beacon Falls map (proposed)

From Kai's art direction, then made more vibrant on December 25, 2026, because Kai wanted stronger colors. They are `Palette.Map`, and only for this map. They replace the World colors there.

| Name | Hex | Name | Hex |
| --- | --- | --- | --- |
| `Shallows` | `#2BE8E0` | `Leaf` | `#12A56E` |
| `OpenWater` | `#0A93D6` | `Cliff` | `#4C80AB` |
| `DeepWater` | `#053A78` | `Sand` | `#FFDC82` |
| `Falls` | `#4FE6F5` | `Planks` | `#E48F43` |
| `Foam` | `#F5FFFA` | `Beacon` | `#FFCE38` |
| `Grass` | `#8EE03C` | `Lantern` | `#FFAA2B` |
| `Beam` | `#C06E2E` | `BeamDark` | `#8E4A24` |
| `Rope` | `#F5D084` | `Stone` | `#A2C0D4` |
| `Iron` | `#4A5590` | `IronLight` | `#7480BD` |

The last six are for things the game adds to the map: training spots, billboards and shop signs.

## Menus

Restyled on December 25, 2026, from Allison's UI guide and screenshots of Snipe For Animals: chunky outlines, square studs and bouncy buttons. **The colors are Allison's pick: dark old ship wood, with one deep color for each menu.** The guide's own bright candy colors are not used.

Decided:

- **Font:** Fredoka One for everything.
- **Wood:** every panel and card is dark brown, in every menu.
- **One color per menu**, on its header and its own buttons. Selling is always red.
- **Deep colors, not bright ones.** No aqua on the wood, no purple or brown for the index, and no cream or porcelain boxes and buttons. Allison didn't like them.
- The x2 button is `Blue`, and Leave is always `Red`.
- **Flat:** one color per box and per text, no gradients. The only exceptions are the rainbow luck number and the shine that slides over headers and buttons.
- **Outlines:** every panel, card, button and bar has a thick, almost black brown outline (`#1F0E06`), and a thin lighter line inside it.
- **Studs:** the same square studs as the map and the creatures, on every panel, header, card and button. They are faint, so text stays easy to read.
- **Buttons** sit on a hard, darker shadow, grow and tilt under the mouse, and press down onto their shadow. The `UiButton` tag does this.

Which shade each menu has, and everything below, is proposed. The code for these is `Palette.Ui`:

| Fill | Hex | Use |
| --- | --- | --- |
| `Panel` | `#4A2713` | Every panel |
| `Card` | `#6B3C20` | Cards on a panel |
| `Well` | `#2A1409` | Sunk-in parts: empty bars, the search box, "Best for" |
| `Wood` | `#A9652F` | X buttons, Equipped, and the rod's hotbar slot |
| `Red` | `#C2302B` | Sell shop: header, Sell, Sell all. Also Leave, "NEW!", the throw marker, and the Shop button for Robux (asked for by Kai), with a white shopping cart |
| `Green` | `#2E8B45` | Rod shop header, every button that costs doubloons, Equip. Also the Market button and the rod message |
| `Orange` | `#D06A1C` | My Creatures: button, header, Pick up, Equip best. Also the fish limit sign and the Plot button |
| `Navy` | `#24508F` | Index: button, header, regions, progress bars |
| `Blue` | `#2F63AB` | Training: sign, depth bar, x2 and the training message |
| `Gold` | `#FFC928` | Money and rewards: Welcome Back |
| `Gray` | `#8A7565` | Can't be used now. It shakes "no" when tapped |

- **Text** is white with a thick dark outline, and small details are `#FFDDA8`. On `Gold` it's dark brown without an outline. Money is `Gold`. What a fish earns is green, `Palette.Ui.Income` (`#9BF25A`), in the hotbar, the backpack and over a held fish, as in Allison's screenshots.
- **Fish and rods:** their card or picture has their rarity color.
- **Hotbar:** the held item has a white outline, and the slot a fish would drop into has a `Gold` one.
- A new menu gets its own color. Reuse one only for something that belongs together, like the fish limit and My Creatures.

Also proposed:

- A big panel in the middle of the screen pops open, and the world behind it blurs.
- A slow band of light slides over the most important buttons.
- Coins fly to the money when fish are sold. A red amount floats up when money is spent.
- "NEW!" shows on the Index button after a first catch, until the index is opened.
- The throw meter is one flat color, the water of the chosen region. The region is picked with the depth stat, a button in the chosen region's water color. It expands into a wood panel with a `Blue` header, where each button has its region's water color, or `Gray` when it isn't reached yet. The chosen one has a white outline.
- **Launch:** speed lines are `Foam`, sparks are `Foam` puffs and `Butter` stars, and the hook's tail goes from `Pearl` to `Lure`. The hook is bigger than normal until it stops, so it's easy to follow.
- **Dice scene:** black bars and dark edges are `Ink`, the flash is white, and "Something bit!" is `Gold`. The fish is all `Ink`, and its outline lights up in `Glow` right before it bites, in every region. The new models have no separate eyes to light up.
- **Catch reveal:** the bars stay `Ink`. The name is white or its mutation color, the rarity has its text color, money is `Gold`, and the size is white. The light rays are the mutation or rarity color, mixed half with white. Keep the middle of the screen free for the fish.
- **Flashes:** only single ones, never more than two in a second, because fast flashing can cause seizures. With Reduce Motion on, shakes and flashes are weaker, and menus don't tilt, spin or throw coins.
- Luck text is white and turns `Gold` with more luck. From x200 the final number is a pastel rainbow. Dice are pixel art: silver dice are white and light grey, gold dice are `Gold`, and both have dark brown dots and outlines.
- The circle that shows where a fish will go is player Orange, see-through.
- **Red text says no** (asked for by Kai), such as "Not your plot!". It has the Mythic text red, the thick dark outline and a small pop.
- Doubloons are a round gold coin with a dark brown edge. Copy a `Money` row that `Kit.money` made, and set it with `src/Shared/CoinText.luau`.
- The two signs in front of a pond are `BeamDark` boards in a `Beam` frame, on copies of the map's pen posts, with a colored header.
- Everything you tap is at least 44 px tall on a phone, and the main button is bigger.
- **Everything around the edge of the screen has one scale (asked for by Kai),** `UiStyle.hudScale()`, so no button looks too big next to the others. On touch screens nothing goes at the bottom left or right, because the thumbstick and jump button are there.
- The icons and textures are drawn by `make_ui_art.py` in the [`roblox-ui` skill](../../.claude/skills/roblox-ui/SKILL.md), in flat colors with a dark brown outline, and saved in `docs/concept_art/ui/`. No emoji, because they look different on every device.

## Visual effects (proposed)

Kai asked for these on December 26, 2026. Follow the [`vfx` skill](../../.claude/skills/vfx/SKILL.md).

- **Smooth Blender models (asked for by Kai):** shockwaves, splashes, drops and stars are round, clean shapes, each one single surface. No Roblox parts, and nothing round built from boxes. Only the map and the creatures are square.
- **Solid models in cutscenes have square studs too (asked for by Kai):** the clam, tentacles, lion, chains, islands and rocks. The shapes stay smooth and the studs are drawn on them, small and the same size on every model. Crystals, light and glow have none.
- **Still a cartoon:** simple shapes and flat colors. No realistic smoke or water.
- **One big clear shape first,** then rings and bits that slow down and shrink.
- **Water looks like the map's water (asked for by Kai):** square studs in patches of blue, white and grey, with white tips and foam, and a bit see-through. This goes for splashes, spouts, waves and the sea in cutscenes. Thin rings and mist are `Foam`. **Light** is `Pearl`, and the accent `Butter`.
- **Catches** use the rarity or mutation color with `Pearl`. Rarer means another shape and timing, not only more bits.
- **Glowing colors are mixed with `Ink` first,** by a quarter to almost half, or orange, gold and lime all turn yellow. Beams of light stay behind the fish.
- **Catch animations** go from Epic to Forgotten, each with its own idea. Movement is slow before a hit and fast through it, nothing freezes, and everything fades or shrinks away softly. Follow the [`cutscene` skill](../../.claude/skills/cutscene/SKILL.md).
- **Glow and lights** are for bites and rewards, and for small things in dark regions.
- Never cover the fish or the text for more than a moment.

## Sea creatures (proposed)

- **Shape:** one big simple shape first, then fins and a tail. You should know what it is from its outline.
- **Colors:** three at most: body, lighter belly, darker fins. Take them from the color swatches on the creature's sheet in `docs/concept_art/fish/`.
- **Eyes:** big and round, made of flat square blocks. White with an `Ink` pupil for friendly fish. `Butter` or `Glow` for monsters.
- **Rarer means bigger and stranger**, not more detailed. Add one thing people remember, like Captain Kraken's hat.
- **Scary but cute.** Big teeth and grins are fine. No blood or gore.
- **Glow:** only the Midnight Zone and deeper, plus Mythics, and lamps above it. Use Neon on small parts like eyes, spots and lures.

The colors of each creature are on its sheet and in its texture. They are not in `Palette.luau`.

## 3D models (proposed)

- **Triangle limit (decided):** see [Triangle limits](#triangle-limits). Nothing ever goes over 3,000, because more would lag. The whole creature counts, with fins and eyes.
- Build from flat, square blocks with sharp edges. Make curves in steps, with as few blocks as still read well. No thin, fragile details, since most players are on phones.
- Material is Plastic or SmoothPlastic. Neon only for glow, and for the tip of a bobber so it stays bright in dark water.
- Models made in Blender use flat colors with square studs drawn on them, in one shared texture per model. No other image textures.
- Follow the workflow in [`.claude/skills/stud-modeling/SKILL.md`](../../.claude/skills/stud-modeling/SKILL.md) for every model.
- Creatures swim with a flowing S-curve, and their fins and tail trail behind. Side fins row like oars, and back fins ripple. Follow [`.claude/skills/creature-animation/SKILL.md`](../../.claude/skills/creature-animation/SKILL.md).
- Studs go on ground, docks, shops, plants, water and sea creatures. On the map, one square stud every 2 studs.
- Studs on models are square with sharp corners, never round. They are always drawn in the texture, never raised, so models don't look like LEGO. The six old fish were still smooth.
- The 87 creatures from the new concept art were all remade at 1,200 or fewer on December 25, 2026. The 15 Secret and Forgotten ones were then upgraded to 1,680 to 2,940. `Button.py` in `.claude/skills/creature-animation/creatures/` is the example to follow.
- **Fishing rods (proposed):** the 15 rods are 936 to 1,188 triangles, plus 116 for the string they share. Every rod has its own bobber of 412 to 1,184 triangles, in its own colors and idea, and they get cooler with every rod (asked for by Kai). All of them keep a glowing `Lure` tip. The reel turns, the string sways on bones, and rarer rods have a glowing part that pulses. Follow section 7 of the stud-modeling skill.
- Fish models face forward (-Z), and their name matches `Fish` in `GameConfig`.

### Triangle limits

Decided: 300 to 800 for normal creatures, 1,200 at most for complex ones, about 1,500 to 3,000 for Secret and Forgotten ones, and rarer means more. The steps in between are proposed.

| Creature | Triangles | Hard limit |
| --- | --- | --- |
| Simple (a plain fish, shark, clam or turtle) | 300 to 800 | 800 |
| Complex (many limbs, heads, spikes or moving parts) | 800 to 1,200 | 1,200 |
| Secret, Coral Reef and Kelp Forest | 1,600 to 1,900 | 2,500 |
| Secret, Sunken City and Midnight Zone | 1,800 to 2,000 | 2,500 |
| Secret, The Abyss and Volcanic Trench | 2,000 to 2,200 | 2,500 |
| Secret, The Void and Unknown | 2,200 to 2,500 | 2,500 |
| Forgotten: Krill Lion, The First Tide, Last Cast | about 2,700, 2,900 and 2,950 | 3,000 |

## Map (proposed)

- Positions and sizes come from `docs/concept_art/map/layout-a.jpg`.
- **Keep triangles low on the map too (decided).** Use the limits for normal creatures for each map model, such as a palm, rock or fence: 300 to 800, and never over 1,200. Use plain Parts where they do the job, and copies of one model instead of many different ones.
- **Water is stud style too (decided by Kai).** Square studs in patches of different blues, with a few white and grey ones. It moves calmly: it sways and rises a little, and never looks realistic.
- The sea has no visible edge (asked for by Kai). It runs to the horizon and fades into the haze.
- **Mountains and islands on the horizon** have the colors and studs of the map, with studs 4 times as big, so they still show from far away. Leave open sea between them.
- The water in the hole is darker and clearer than the sea, with less white, so a bobber and a dark shape are easy to see.
- Waterfalls and rivers are rows of stud slabs that slide along a path and start over out of sight.
- Warm island, cool water. The hole is the darkest thing on the map (`BoneTrench`), so it's the first thing you notice.
- Keep `Lure` off the scenery, so it always points at something to do.
- Leave open space around cast spots, ponds and shops. Put decoration at the edges.
- **Lighting is a bright, clear midday with vibrant colors, and nothing looks shiny (decided by Kai).** It must look just as good on low graphics, so the look comes from color settings, not from reflections or shadows. Underwater, every region has [its own light](#light-in-each-region-proposed).
- **The sky is cartoony (decided by Kai):** a strong blue with white stud-block clouds. No realistic `Clouds` object.
- **No shadows for now (decided by Kai, to keep lag low).** `GlobalShadows` in Lighting is off, and lights cast no shadows.
- Current lighting, since December 25, 2026:

| Where | Values |
| --- | --- |
| Lighting | ClockTime 14, GeographicLatitude 35, Brightness 2.3, Ambient `#686C8E`, OutdoorAmbient `#949DBC`, ColorShift_Top `#3A2A10`, EnvironmentDiffuseScale 0.5, EnvironmentSpecularScale 0 |
| Atmosphere | Density 0.2, Offset 0.38, Haze 0, Glare 0, Color `#D6FDF7`, Decay `#BDE8FF` |
| `Grade` (ColorCorrection) | Saturation 0.22, Contrast 0.08, Brightness 0.02, TintColor `#FFFCF5` |
| Bloom | Intensity 0.35, Size 20, Threshold 2 |
| `DepthOfField` | FarIntensity 0.6, NearIntensity 0, FocusDistance 50, InFocusRadius 170 |

- To make colors stronger or weaker, change Saturation in `Grade` only. Above 0.28 the grass turns neon.
- The shade is a bit blue and darker than the sun side, so blocks have clear sides without shadows.
- Map meshes are `Fabric`, because smooth plastic shows a white spot where the sun hits it. The weave doesn't show on our textured meshes. It does show on players and plain parts, so leave those alone.
- **The horizon is soft (asked for by Kai):** the far sea fades into the color of the sky, and a weak camera focus (`DepthOfField`) softens things more than about 220 studs away. Kai found Density 0.27 too hazy, and FarIntensity 1 with InFocusRadius 140 too strong.
- Keep Haze at 0. More of it puts a grey-blue band above the sea and dulls the sky. Color sets what the far sea fades to: the lighter it is, the less you see the horizon line, but above `#DEFFF8` it turns pinkish.
- The underwater cutscene has [its own light](#light-in-each-region-proposed) and puts everything back afterwards. If it should change another Lighting or effect property, save it in `_setWaterLighting` in `src/Client/CastCutscene.luau` first.
- To go back to the first midday: Atmosphere Density 0.26, Offset 0, Haze 1.4, Color `#BDE8FF`, Decay `#8FD0F5`, and `DepthOfField` off.
- To go back to the old late afternoon: ClockTime 15.6, GeographicLatitude 0, Brightness 3, Ambient `#7A6E80`, OutdoorAmbient `#A89AA0`, ColorShift_Top `#4A2E1C`, both Environment scales 1. Atmosphere: Color and Decay `Sky`, Density 0.24, Offset 0.25, Haze 1.2, Glare 0.4. Bloom: 1, 24, 2. No `Grade`.

The colors inside the fishing layers are in [`layers.json`](../../.claude/skills/build-map/maps/layers/layers.json).

Above water: the green cast areas are player Green. Everything else on the map uses [its own colors](#beacon-falls-map-proposed), and post caps have the color of their station.

**Marker for a spot players can use (proposed):** a glowing gold ring (`Palette.Marker`, `#FFB000`, or the blue `Palette.MarkerOnYellow`, `#1E6BFF`, on a yellow pad) where they stand, and a badge with an icon and a short word over it, in the color of its menu, such as `Blue` for training. On sand the ring is blue too. When the spot is out of view, the badge waits at the side of the screen with a < or >. Never use it on scenery. It's at the player's own training spot, and in the tutorial at the spot of the current step. There, blue arrows (`Palette.MarkerOnYellow`) on the ground lead to it, and a small `Panel` box under the teleport buttons has one line of text.

Training spot, in the style of the map (asked for by Allison): the pier is a copy of the map's dock, and the hole is pure black with a `Stone` rim. The 20 anchor stations have their own colors from [Kai's picture](../concept_art/training/anchor-stations.png). The rope and the pad are `Palette.Stations`, and the rest is in the models. The rope has two colors that take turns, so you can see it move. Glow starts at Afterglow, the ninth. Use deep colors for Neon, because light ones turn white.

## Still to decide

- [ ] Final water colors for the eight regions.

## What matches so far

Menus, map and lighting in Studio were recolored on December 24, 2026. Anything new should follow this guide from the start.

# Fish for Sea Monsters: game design

Last updated: December 24, 2026

This file is the source of truth for how the game works. If the code and this file disagree, ask the team which one is right, then fix the other.

**The gameplay loop is final.** That is the five steps under [Core loop](#core-loop). The points under [Decided](#decided) are settled or close to it, as each one says. The rest of this file is not fully planned yet.

- **Final** means it's settled. Don't change it without asking.
- **Decided** means the team agreed. Don't change it without asking. Some items are only "sort of finalized", and say so.
- **Proposed** means it's a starting point. Tune it freely, then update this file.
- **Placeholder** means it only stands in until the real version is designed. Use it to build and test, but expect it to be replaced. The regions, which fish are in each region, and every number in this file are placeholders.

## Art style

The concept art does **not** show the real art style. The game should be cartoony and low fidelity, and follow the Roblox stud design. Colors and style rules are in [`STYLE_GUIDE.md`](STYLE_GUIDE.md), which also says what is still to decide.

## Using the concept art

Use the images for what things are, where they go and what a screen contains, not for the art style.

Images are in `docs/concept_art/`, stored in Git LFS. Each section below says which image to open. Paths are written from the top of the repo.

- Open only the images your task needs.
- **Numbers and rules:** this text wins over any image.
- **Which creature a fish is, and its colors:** its own sheet in `docs/concept_art/fish/` wins over every other picture. See [New creature art](#new-creature-art).
- **Don't build these, they're only decoration:** the purple monster in the hole ([`docs/concept_art/key-art.jpg`](../concept_art/key-art.jpg) and the map images), and the recolored monsters in other players' pens. The Kraken is blue, even though it's red in the pen image.

Mood only, not the art style: [`docs/concept_art/key-art.jpg`](../concept_art/key-art.jpg)

Original canvas, which only the owner can open until they share it: https://claude.ai/artifact/QsdJVceYU7HUW3U4ykzXbo

## The game in one line

Fish down into a giant hole in the ocean, catch weirder and bigger sea monsters, and show them off in your pen.

It's a collection game in the style of Snipe For Animals and Throw Food For Animals. Two similar fishing games already exist (Cast For Sea Monsters and Fish For Sea Animals), and in both you cast *far*. What makes ours different:

1. Everyone fishes *down* into one shared hole.
2. Every fish you catch becomes a bait.

## Decided

- One giant hole in the middle of the map. This is not a placeholder. Deeper regions have rarer fish.
- Map is Layout A: a ring island around the hole, with player pens on the outside. This high-level layout is sort of finalized. How it is designed and built in detail is not.
- **Rods** increase training speed. **Bait** increases luck.
- Every fish in the game is its own bait. Catching a fish unlocks its bait in the bait shop, and you then buy it there. This bait system is sort of finalized.
- The bait shop is grouped by region.

## Core loop

**Final.** The regions, fish and numbers used in it are placeholders.

**Look at:** [`docs/concept_art/screens/fishing.jpg`](../concept_art/screens/fishing.jpg) for the main screen: camera angle, money, depth bar, current bait and the Train and Fish buttons.

1. **Train:** reel up the anchor to raise your Depth.
2. **Fish:** drop your line. Your Depth decides the region, and your bait decides your luck.
3. **Keep or sell:** put the catch in your pen to earn money every second, or sell it.
4. **Buy:** get a new bait, a better rod or more pen space.
5. **Go deeper:** reach the next region and repeat.

### Casting (prototype)

How a cast works. The flow is Allison's idea. How it's built, and all numbers, can be tuned.

1. Walk onto the green area at the end of the dock. The timing minigame starts by itself.
2. A marker moves up and down a meter. Tap to stop it. Higher means deeper, and the top is the player's max depth.
3. A cutscene shows the throw, then follows the hook down through the water to that depth.
4. A dark shape bites, the line is pulled up, and the catch is shown above the player.
5. The player picks "Fish again" or "Leave". After leaving, they have to step off the green area before it starts again.

**Depth:** every cast uses one shaft in the middle of the hole, hidden under the map in `Workspace.Map.FishingHole.Shaft`. It has one layer per region, stacked top to bottom. The camera, hook and rod only exist on the player's own screen, so casts never get in each other's way. To add a region, add a `Layer<number>` below the last one, with a `Bounds` part that fills it, and an entry in `Regions` in `src/Shared/GameConfig.luau`.

**Hardcoded for now:** max depth is 300 m, and the first three regions start at 0, 100 and 200 m instead of the depths in the fish table, so that one cast can reach all three. This changes once the Depth stat exists. Letting players choose a shallower depth comes later.

Fish models are in `ReplicatedStorage.FishModels`. They face forward (-Z), and each name matches its entry in `Fish` in `GameConfig`.

### First minute (proposed)

| Time | What happens |
| --- | --- |
| 0 to 10 s | Player spawns at their cast spot with one big Fish button |
| 10 to 20 s | First catch, always a Minnow |
| 20 to 35 s | Player walks it to their pen and sees money tick up |
| 35 to 50 s | "New bait unlocked!" points at the bait shop |
| 50 to 60 s | Player tries training and sees the bar for the next region |

## Bait

**Decided:** catch a fish, its bait unlocks, buy it in the shop.

**Look at:**

- [`docs/concept_art/screens/bait-shop.jpg`](../concept_art/screens/bait-shop.jpg) for the shop layout, region tabs, and the Equip, price and "Catch it first" buttons.
- [`docs/concept_art/screens/bait-shop-after-buying.jpg`](../concept_art/screens/bait-shop-after-buying.jpg) for the Equipped state and a price the player can't afford.
- [`docs/concept_art/screens/fishing.jpg`](../concept_art/screens/fishing.jpg) for the "New bait unlocked!" popup and the current bait panel.

**Proposed details:**

- Buy each bait once. It never runs out.
- One bait is equipped at a time. "Equip best" picks the highest luck the player owns.
- Everyone starts with a free Worm (1x luck).
- Fish that haven't been caught show as a black shape named "???".
- Regions the player hasn't reached show the depth they need.
- Catching a fish does not use it up. The player still keeps or sells it.

## Fish

**Placeholder:** the regions and which fish are in each one are not final.

Six regions with six fish each, one per rarity. To add a region, add six fish.

**The table below is the old roster, and it has no images anymore.** The new concept art shows different creatures, listed under [New creature art](#new-creature-art). The team hasn't decided which of them replace these fish, or their regions and rarities. Ask before adding, renaming or removing a fish. For the six fish already in the game, use the colors in [`STYLE_GUIDE.md`](STYLE_GUIDE.md).

| Region | Depth | Common | Uncommon | Rare | Epic | Legendary | Mythic |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1. Sunny Shallows | 0 m | Minnow | Coral Snapper | Lemon Tang | Swordfish | Manta Ray | Baby Serpent |
| 2. Kelp Tangle | 150 m | Kelp Guppy | Puffer | Leaf Eel | Reef Shark | Hammerhead | Kelp Serpent |
| 3. Wreck Graveyard | 1,500 m | Blue Tuna | Barrel Puffer | Silver Eel | Saw Shark | Giant Crab | Captain Kraken |
| 4. Jelly Glow | 12,000 m | Glow Guppy | Glow Jelly | Moon Jelly | Neon Ray | Queen Jelly | Star Whale |
| 5. Bone Trench | 100,000 m | Bonefish | Fang Fish | Viper Eel | Ghost Shark | Skull Crab | Kraken |
| 6. The Red Deep | 1,000,000 m | Ember Fish | Lava Puffer | Magma Eel | Fire Ray | Lava Shark | Red Leviathan |

Names, depths and numbers are all placeholders.

### New creature art

Added December 24, 2026. 72 creatures on 24 sheets, three per sheet. Each creature has a side, front and top view, its main colors, and a suggested size.

- Every creature with its size and a short description: [`Creature-index.csv`](../concept_art/fish/Creature-index.csv)
- To browse them all, open `docs/concept_art/fish/Bestiary.html` in a web browser.
- The areas, depths and sizes on the sheets are suggestions, not decisions. They don't match the regions above.

| Area on the sheet | Depth on the sheet | Sheet 1 | Sheet 2 | Sheet 3 |
| --- | --- | --- | --- | --- |
| Coral Reef | 0 m | [Pip, Button, Peach Snap](../concept_art/fish/01-Coral-Reef-0m/01-03.png) | [Skipper, Coconut, Pom Pom](../concept_art/fish/01-Coral-Reef-0m/04-06.png) | [Fanfare, Lime Pop, Sundae](../concept_art/fish/01-Coral-Reef-0m/07-09.png) |
| Kelp Forest | 50 m | [Bluebell, Ribbon, Pickle](../concept_art/fish/02-Kelp-Forest-50m/10-12.png) | [Flicker, Kite, Tangle](../concept_art/fish/02-Kelp-Forest-50m/13-15.png) | [Whisker, Scissor, Sawgrass](../concept_art/fish/02-Kelp-Forest-50m/16-18.png) |
| Sunken City | 150 m | [Gilt, Compass, Urchin King](../concept_art/fish/03-Sunken-City-150m/19-21.png) | [Lockpick, Relic, Cathedral](../concept_art/fish/03-Sunken-City-150m/22-24.png) | [Gargoyle, Chariot, Vaultkeeper](../concept_art/fish/03-Sunken-City-150m/25-27.png) |
| Midnight Zone | 400 m | [Dome, Sugar Moon, Velvet](../concept_art/fish/04-Midnight-Zone-400m/28-30.png) | [Strobe, Chandelier, Shroud](../concept_art/fish/04-Midnight-Zone-400m/31-33.png) | [Lanternjaw, Night Nurse, Thimble Kraken](../concept_art/fish/04-Midnight-Zone-400m/34-36.png) |
| The Abyss | 800 m | [Pillbox, Lance, Rustwalker](../concept_art/fish/05-The-Abyss-800m/37-39.png) | [Chisel, Harpsong, Sickle](../concept_art/fish/05-The-Abyss-800m/40-42.png) | [Ripper, Undertow, Widow Kraken](../concept_art/fish/05-The-Abyss-800m/43-45.png) |
| Volcanic Trench | 1,500 m | [Matchstick, Bellows, Kiln](../concept_art/fish/06-Volcanic-Trench-1500m/46-48.png) | [Boiler, Tongs, Cinderback](../concept_art/fish/06-Volcanic-Trench-1500m/49-51.png) | [Furnace, Brass Makara, Pyre Drake](../concept_art/fish/06-Volcanic-Trench-1500m/52-54.png) |
| The Void | 3,000 m | [Glitch, Parasol, Monolith](../concept_art/fish/07-The-Void-3000m/55-57.png) | [Veilwing, Hollow, Star Chain](../concept_art/fish/07-The-Void-3000m/58-60.png) | [Charybdis, Eclipse Kraken, Glass Wyrm](../concept_art/fish/07-The-Void-3000m/61-63.png) |
| Unknown | 5,000 m | [Tollkeeper, Bone Choir, Cataclysm](../concept_art/fish/08-Unknown-5000m/64-66.png) | [Scylla, Worldcoil, Island Kraken](../concept_art/fish/08-Unknown-5000m/67-69.png) | [The Deep One, Tide Emperor, Endless](../concept_art/fish/08-Unknown-5000m/70-72.png) |

### How each region looks

**Look at:** [`docs/concept_art/regions/all-regions.jpg`](../concept_art/regions/all-regions.jpg) for all six in order. For one region, open its own image:

| Region | Image | What to include |
| --- | --- | --- |
| 1. Sunny Shallows | [`docs/concept_art/regions/1-sunny-shallows.jpg`](../concept_art/regions/1-sunny-shallows.jpg) | Bright turquoise water, coral, small fish |
| 2. Kelp Tangle | [`docs/concept_art/regions/2-kelp-tangle.jpg`](../concept_art/regions/2-kelp-tangle.jpg) | Green-blue water, tall kelp |
| 3. Wreck Graveyard | [`docs/concept_art/regions/3-wreck-graveyard.jpg`](../concept_art/regions/3-wreck-graveyard.jpg) | Deep blue water, a sunken ship, rocky ledges |
| 4. Jelly Glow | [`docs/concept_art/regions/4-jelly-glow.jpg`](../concept_art/regions/4-jelly-glow.jpg) | Purple water lit by glowing jellyfish |
| 5. Bone Trench | [`docs/concept_art/regions/5-bone-trench.jpg`](../concept_art/regions/5-bone-trench.jpg) | Dark navy water, giant rib bones |
| 6. The Red Deep | [`docs/concept_art/regions/6-the-red-deep.jpg`](../concept_art/regions/6-the-red-deep.jpg) | Dark red water, glowing embers |

## Numbers (placeholder)

None of these numbers are final. Keep them easy to change.

### Fish and bait

Region 1 values:

| | Common | Uncommon | Rare | Epic | Legendary | Mythic |
| --- | --- | --- | --- | --- | --- | --- |
| Income per second | $1 | $3 | $8 | $25 | $90 | $400 |
| Bait luck | 1.25x | 1.5x | 2x | 3x | 4x | 6x |
| Bait price | $300 | $900 | $2.4K | $7.5K | $27K | $120K |
| Catch chance at 1x luck | the rest | 25% | 8% | 2% | 0.4% | 0.1% |

Each region deeper:

- income and bait price x10
- bait luck x2
- catch chances divided by 2 (every rarity except Common)

Rules behind the table:

- Bait price = 300 seconds of that fish's income.
- Sell price = 10 seconds of that fish's income.
- Real chance = catch chance x bait luck. Roll Mythic first, then Legendary, and so on. If nothing hits, it's Common.

Example: Reef Shark is Epic in region 2, so it earns $250 per second. Its bait costs $75K and gives 6x luck.

A Mythic's bait is slightly better than the Common bait two regions deeper, so a lucky catch really does help.

### Rods

Players crank twice per second.

| Rod | Depth per crank | Price |
| --- | --- | --- |
| Twig | 1 | Free |
| Bamboo | 2 | $100 |
| Dock | 4 | $2K |
| Iron | 7 | $40K |
| Reef | 12 | $500K |
| Shipwreck | 20 | $6M |
| Storm | 35 | $60M |
| Glow | 60 | $800M |
| Bone | 100 | $8B |
| Leviathan | 180 | $60B |

### Pen space

| Fish slots | Price |
| --- | --- |
| 6 | Free |
| 8 | $2K |
| 10 | $100K |
| 12 | $8M |
| 14 | $600M |

### Expected pace

From a simple simulation, not real players. It assumes half the time is spent training, each cast takes 9 seconds, and money is spent as soon as possible. It leaves out offline income.

| Milestone | Typical time |
| --- | --- |
| Region 2 | 2 minutes |
| Region 3 | 8 minutes |
| First Epic | 10 minutes |
| First Legendary | 22 minutes |
| Region 4 | 24 minutes |
| First Mythic | 1 hour |
| Region 5 | 1 hour 10 minutes |
| Region 6 | 3 hours 45 minutes |

Region 6 comes fast, so plan the next regions early.

## Map (Layout A)

**Look at:**

- [`docs/concept_art/map/layout-a.jpg`](../concept_art/map/layout-a.jpg) for the top-down plan with measurements. Use this one for positions, but the detailed design is not final.
- [`docs/concept_art/map/birds-eye.jpg`](../concept_art/map/birds-eye.jpg) for how it looks in 3D, with each part labeled.
- [`docs/concept_art/map/cast-and-training-spot.jpg`](../concept_art/map/cast-and-training-spot.jpg) for a close-up of the cast spot, anchor crane, waterfall and bridge.
- [`docs/concept_art/map/bait-shop-building.jpg`](../concept_art/map/bait-shop-building.jpg) for the shop building. The rod shop is the same building in red.

Sizes are placeholders. Default walk speed is 16 studs per second.

| Part | Size |
| --- | --- |
| Hole | 120 studs wide |
| Ring island | 200 studs wide, outer edge to outer edge |
| Whole map | about 330 studs wide |
| Pen | 60 x 60 studs |
| Cast spot to pen | about 4 seconds of walking |

- 6 players per server, each with a cast spot, a training spot and a pen in a line.
- Rod shop and bait shop sit on small docks on opposite sides of the ring. Both also open from a menu button.
- Six water channels with bridges cut through the ring, and waterfalls pour into the hole.

## Pens (proposed)

**Look at:** [`docs/concept_art/pens/monster-pen.jpg`](../concept_art/pens/monster-pen.jpg) for the fence, water, sign, price labels and how big monsters stick out.

- Fish in your pen earn money every second.
- Open pens with ankle-deep water and rope fences. No glass tanks.
- Every fish rides high at the surface, so most of its body shows. Small fish are scaled up.
- Each fish keeps its own slot but moves around it. Small fish swim in a circle and hop. Big ones sway in place.
- Heads, fins and tentacles can stick out past the ropes. Only the base has to fit the slot.
- Make small fish chunky and have them jump, so they're easy to see.
- Turn off collisions on fish so players can't get stuck.

### Collection (prototype)

Players see the pen called a "pond".

- Players carry their fish in a hotbar with 10 slots and a backpack. This is Allison's design, and it replaces Roblox's own backpack.
- The fishing rod is always in slot 1 and can't be moved. For now it's only for looks: casting still starts from the green area.
- A catch goes into the first free hotbar slot, or into the backpack when the hotbar is full.
- The ` key and the backpack button in the top bar open and close the backpack.
- Empty hotbar slots only show while the backpack is open. The other slots keep their own numbers and close the gap.
- Players drag fish between hotbar slots and in and out of the backpack. Dropping one on another swaps them.
- Clicking an item or pressing its number holds it. The hotbar hides while fishing.
- To place the fish they're holding, players click or tap a spot in their own pond, from inside it or close by. An orange circle follows the mouse to show where it will go. There are no fixed spots.
- **My Creatures** is a panel on the right side of the screen. A tab on its edge slides it in and out. It lists the fish in the pond, best earner first, and works from anywhere on the map.
  - Pick up moves a fish to the inventory. That is the only way to take one out of the pond.
  - Equip best fills the pond with the highest-earning fish from the pond and inventory together. The rest go to the inventory.
  - Sell doesn't do anything yet.
- A pond holds 6 fish for now. The sizes and prices are `Pond.Space` in `src/Shared/GameConfig.luau`, from [Pen space](#pen-space).
- Every fish has its own ID, a size and a mutation, which it keeps wherever it moves. Size and mutation don't do anything yet.
- Every model in `Workspace.Map.Ponds` is a pond. There are two for now. To add one, copy a pond there, move it, and change its `OwnerColor` attribute and its post caps. Each player gets one free pond. When there are more players than ponds, the rest wait until one is free.
- The server owns the inventory and what is placed. Each client draws and moves the fish itself.
- A fish's size, height in the water and movement are its `Pond` entry in `src/Shared/GameConfig.luau`.

### Income and signs (prototype)

This is Allison's design. The numbers are placeholders.

- The money is called doubloons and shows as gold coins.
- Every fish in a pond earns doubloons each second, from the [Fish and bait](#fish-and-bait) table. Its name, rarity and doubloons per second float above it.
- Above each pond: the owner's name, their avatar picture and what the whole pond earns.
- Two billboards stand at the front of each pond: the fish limit upgrade and the training upgrade. They don't do anything yet.
- The bottom left of the screen shows the player's depth with an anchor, and their doubloons below it. On touch screens it sits higher, above the thumbstick. It hides while fishing.
- The money is the `Doubloons` attribute on the Player, which only the server changes.

### Saving (prototype)

What to save, ProfileStore and the 8 hours are Allison's decisions. The code is `src/Server/PlayerData.luau`, which also explains how to save something new.

| Saved | Notes |
| --- | --- |
| Doubloons | |
| Max depth | The same for everyone until training exists |
| Every fish a player owns | Its own ID, type, size, mutation, and whether it's in the pond or the bag |
| Fish caught | How many of each type, size and mutation, for a collection page later |
| Pond fish limit | |
| Rods owned and equipped | Everyone has Twig for now |
| Baits owned and equipped | Everyone has Worm for now. A bait can only be bought after catching its fish. Baits have no mutations |
| Tutorial finished | Always no for now |
| Last time played | For offline rewards |

- Not saved: hotbar order, and where a fish is in the pond. When a player joins, their placed fish go to random spots in their pond.
- Doubloons per second is worked out from the placed fish, so it stays right when fish values change.
- **Offline rewards:** the pond keeps earning at the full rate while its owner is away, for 8 hours at most. They get it when they join, with a short message if they were away for a minute or more.
- A catch is saved as the player's from the moment the line is thrown, even if they leave during the cutscene.
- While a save is loading, the player can't fish and the screen shows "..." for depth and doubloons.
- A save is only open in one server at a time. Joining a second server closes the first one.
- The player list shows Depth and Earning.
- Playtests in Studio have their own saves, separate from the real game. They are only kept when "Enable Studio Access to API Services" is on in the experience's settings.

## Making money (proposed)

- Sell fixed-price items: rod skins, pen themes, 2x training, extra pen slots, private servers.
- **Don't sell cash for Robux at launch.** Bait changes the odds of a random catch, so paid cash could bring casts under Roblox's paid random item rules, which require showing exact odds and restricting some players. Check Roblox's current policy first.
- Never sell a fix for a problem the game created.
- No fake countdowns.

## Open questions

- [ ] Final name. "Fish for Sea Monsters" is very close to two existing games.
- [ ] Can players choose a shallower region? They need a way to go back for fish they missed.
- [ ] Is reeling in a quick minigame or just a timer?
- [ ] Can players steal or trade fish?
- [ ] Do we add mutations (giant, golden, glowing) at launch or later?
- [ ] Do we add rebirths?

## First version to build

Build this in small, separate steps, and test each one before starting the next.

Region 1 only, with grey-box art. The images to use for layout and content, not art style, are [`docs/concept_art/map/layout-a.jpg`](../concept_art/map/layout-a.jpg), [`docs/concept_art/screens/fishing.jpg`](../concept_art/screens/fishing.jpg), [`docs/concept_art/screens/bait-shop.jpg`](../concept_art/screens/bait-shop.jpg) and [`docs/concept_art/regions/1-sunny-shallows.jpg`](../concept_art/regions/1-sunny-shallows.jpg).

- [ ] Very basic map to prototype on: a part you can fish in and an example pen, with no functionality. It doesn't have to look good.
- [x] Cast, wait, catch (prototype, see [Casting](#casting-prototype))
- [ ] Train with the starter rod and one upgrade
- [ ] Six fish and their six baits
- [ ] Bait shop with unlock, buy and equip
- [ ] Pen with six slots and income
- [x] Saving (prototype, see [Saving](#saving-prototype))

Play this with friends before building region 2.

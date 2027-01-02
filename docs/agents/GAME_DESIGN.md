# Fish for Sea Monsters: game design

Last updated: January 1, 2027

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
- **Which creature a fish is, and its colors:** its own sheet in `docs/concept_art/fish/` wins over every other picture. See [Creature sheets](#creature-sheets).
- **Don't build these, they're only decoration:** the purple monster in the hole ([`docs/concept_art/key-art.jpg`](../concept_art/key-art.jpg) and the map images), and the recolored monsters in other players' pens. The Kraken is blue, even though it's red in the pen image.

Mood only, not the art style: [`docs/concept_art/key-art.jpg`](../concept_art/key-art.jpg)

Original canvas, which only the owner can open until they share it: https://claude.ai/artifact/QsdJVceYU7HUW3U4ykzXbo

## The game in one line

Fish down into a giant hole in the ocean, catch weirder and bigger sea monsters, and show them off in your pen.

It's a collection game in the style of Snipe For Animals and Throw Food For Animals. Two similar fishing games already exist (Cast For Sea Monsters and Fish For Sea Animals), and in both you cast *far*. What makes ours different:

1. Everyone fishes *down* into one shared hole.
2. Your best catch is your bait.

## Decided

- One giant hole in the middle of the map. This is not a placeholder. Deeper regions have rarer fish.
- **Eight regions**, one per [fishing layer](#fishing-layers), with the 72 creatures of the [creature sheets](#creature-sheets). Kai's decision from December 26, 2026. They replaced the old six regions and their fish.
- Map is Layout A: a ring island around the hole, with player pens on the outside. This high-level layout is sort of finalized. How it is designed and built in detail is not.
- **Training is idle.** The player stands at the training spot and Depth goes up by itself. See [Training](#training).
- **Better anchors** make training faster. Rods don't.
- **There is no bait shop.** The bait is always the best (rarest) fish the player has collected. See [Bait](#bait).
- There are two shop buildings: the rod shop, and the sell shop, which Allison added on December 25, 2026. See [Shops](#shops-prototype).

## Core loop

**Final.** The regions, fish and numbers used in it are placeholders.

**Look at:** [`docs/concept_art/screens/fishing.jpg`](../concept_art/screens/fishing.jpg) for the main screen: camera angle, money, depth bar, current bait and the Train and Fish buttons. Ignore its "New bait unlocked!" popup.

1. **Train:** stand at the training spot. Your Depth goes up by itself, using your anchor.
2. **Fish:** drop your line in any region your Depth reaches. Your rod gives you [luck](#luck).
3. **Keep or sell:** put the catch in your pen to earn money every second, or sell it.
4. **Buy:** get a better anchor, a better rod or more pen space.
5. **Go deeper:** reach the next region and repeat.

### Casting (prototype)

How a cast works. The flow is Allison's idea. How it's built, and all numbers, can be tuned.

1. Walk onto the green area at the end of any of the six docks. Everyone can use every dock. The timing minigame starts by itself.
2. A marker moves up and down a meter. Tap to stop it. Higher means deeper. **It only covers one region** (asked for by Kai on December 27, 2026), from its top to its bottom, or to the player's own Depth when that's less. The region is picked before fishing. See below.
3. The player leans back, swings the rod far, and the hook shoots off to the middle of the hole with the camera racing after it. The line bends behind the hook, then hangs down to it when it lands in the water, where the bobber dips and pops up once. After that it falls through every region on the way to that depth and stops with a jolt. See the launch below.
4. The hook stops and the scene turns cinematic: black bars, darker water and a slow zoom. The rod's dice roll in front, while a black shape of the fish circles behind the hook.
5. The dice land one by one and the [luck](#luck) number climbs. Every landing shakes the scene, stronger with more luck, and the fish comes closer. A tap lands all dice at once.
6. The fish stares at the hook, lunges and bites, and the screen flashes. It always has the normal size of its kind, so players can guess what it is but not how big.
7. The fish fights for 1.3 seconds and pulls three times, each time harder, while the camera closes in a bit. Then the whole screen turns white and quiet, and the catch is revealed right there in the water. It grows to its real size and shows its mutation. See the reveal below.
8. One click anywhere continues. The player is back on the dock, out of fishing, with the catch in their hand. They have to step off the green area before it starts again.

**The launch:** Allison asked for much more impact on December 26, 2026, like the shot in Snipe For Animals: a very fast camera, particles around the hook and a far swing. The details are proposed. A cast always starts at the top (asked for by Kai), and the name of each region shows as the hook enters it. The drop takes 0.6 seconds more for every region, so about 5.6 seconds to the very bottom. The code is `src/Client/CastLaunch.luau`, and its numbers are `CastLaunch` in `src/Shared/GameConfig.luau`.

**Visual effects (proposed):** Kai asked for a bank of effects on December 26, 2026. All of them are in `src/Shared/Effects.luau`, and the [`vfx` skill](../../.claude/skills/vfx/SKILL.md) explains how to make more.

- **Cast:** the rod leaves a swoosh, and the hook a trail. It hits the water with a big crown of water that curls over and falls back, a jet from the middle and spreading rings.
- **On the way down:** bubbles, and small things that drift by in each region, such as leaves or embers.
- **Bite:** a comic burst, rings and bubbles. While a Legendary or Mythic fights, the water is pulled in.
- **Catch:** every rarity has its own effect, from one ring for a Common to a pulled-in swirl, shockwaves and lightning for a Mythic, and bigger ones above that. They show after the white flash.
- **Rare catches:** from Epic up, an animation plays first. See the catch animations below.
- **Ponds:** a small splash when a fish is placed.

**The white flash (Allison's pick):** after the luck scene, right before the catch shows, still underwater. It stays fully white for 0.3 seconds, without music, and covers the whole screen, also next to a notch. It's `FlashGui` in `StarterGui`.

**Catch animations (proposed):** Kai asked for these on December 26, 2026: smooth, and more dramatic with every rarity. They play after the bite, as black shapes and light. The white flash and the reveal come after them. A tap skips one after a second. The code is `src/Client/CatchShow.luau`, its numbers are `CatchShow` in `src/Shared/GameConfig.luau`, and the [`cutscene` skill](../../.claude/skills/cutscene/SKILL.md) explains how to make more.

| Rarity | What happens |
| --- | --- |
| Epic | Ribbons of light wind up around the fish and burst |
| Legendary | A giant clam rises on its own reef. Three small clams give it their pearls, and it opens on golden light |
| Mythic | Tentacles curl around a crystal with the fish inside, and crush it |
| Ascended | It climbs to a sun while the dark sky turns pink, past floating islands and broken columns. Rings fall past it and become steps below it, then shoot up around it |
| Divine | High over the clouds, two big wings of studded feathers are closed around it, between the ruins of a temple. They open wide under a halo |
| Celestial | It's the dark sun of a little world, with a belt of rocks, comets and a giant ringed planet far behind. The planets line up, fall into it, and it lights up |
| Eternal | A giant clock counts to twelve while the fish grows up. Around it, gears turn and the trees on floating islands grow up too. Then time runs backwards and breaks |
| Secret | The water breaks like glass. The fish is in an empty place, with rings of light |
| Forgotten | Each creature has its own, from the ideas under [Secret and Forgotten](#secret-and-forgotten-creatures-proposed): Krill Lion's golden lion, The First Tide's rising world, with floating islands on a moonlit sea, and Last Cast's eclipse and chains |

**In deep regions the two most common rarities play their animation faster** (proposed), 1.6 and 1.3 times, because players see them so often: Legendary and Mythic in the last three regions. The numbers are `CatchShow.StepSpeed`.

**The reveal:** this is Allison's design, from a screenshot of Snipe For Animals. It's still part of the cutscene, with black bars and light rays behind the fish. The fish stays still, and the camera circles it. The name and rarity are above it, its earnings and size below it, and "Click to continue" is in the bottom bar. Doing it underwater, at the depth of the catch, is proposed, so the region is the backdrop. The numbers are `CatchReveal` in `src/Shared/GameConfig.luau`, and the texts are `Reveal` in `CinemaGui`.

**The dice scene:** `src/Client/LuckScene.luau` plays the water, fish and camera, and `src/Client/LuckRoll.luau` plays the dice. Their numbers are `LuckScene` and `Luck` in `src/Shared/GameConfig.luau`. The bars and the flash are `CinemaGui` in `StarterGui`. With Roblox's Reduce Motion setting, shakes and flashes are much weaker.

**Depth:** casts use the eight [fishing layers](#fishing-layers) in `Workspace.Map.FishingLayers`. The camera, hook and rod only exist on the player's own screen, so casts never get in each other's way. Every region a player can reach loads soon after they join, and a new one when they unlock it, so it's ready before the first cast. The hook falls through the middle, and everything around it grows a bit in deeper regions, because the creatures there are bigger. The numbers are `Regions`, `CastLaunch` and `LayerView` in `src/Shared/GameConfig.luau`.

**Limit:** a cast never goes below 8,000 m, the bottom of Unknown, even with more Depth.

**Picking a region (asked for by Kai on December 27, 2026):** the depth stat in the corner of the normal screen is a button that shows the chosen region. Clicking it expands a panel with all eight regions in their water colors, with their depths. The throw screen only has the meter, in the color of the region, so it stays uncluttered. How it works is proposed:

- Picking a region closes the panel. It also closes when fishing or training starts, or a shop or the backpack opens.
- It starts at the deepest region the player has reached, and again when training opens a new one. Otherwise it keeps their choice until they leave the game.
- Regions they haven't reached are grey and say how deep to go, such as "Reach 400 m". Tapping one shakes it.
- The hook still starts at the top and falls through every region on the way.
- The server checks that the player has reached the region.

Fish models are in `ReplicatedStorage.FishModels`, and all scripts take them from there. `ServerStorage.Creatures` has the first versions, which nothing uses. They face forward (-Z), and each name matches its entry in `Fish` in `GameConfig`.

### Luck

**Decided:** luck comes from the rod's dice, like in Snipe For Animals. It affects which fish you get as well as mutations, so a better rod means better fish. The dice roll underwater, before the bite, while a dark fish circles the hook. In later regions the same luck gives worse odds, so players have to upgrade their rod. Bait gives no luck.

**Asked for by Kai on December 27, 2026:**

- The odds get better all the way down a region. The top of the next one is a lot harder again, with fewer rare fish and mutations, even with the same luck.
- So every region is harder than the last. A great rod in Coral Reef often gives its best fish, a Mythic, also with a mutation. In deep water the best ones, such as an Eternal, are very hard to get.
- Secrets are very, very rare, and Forgotten ones even more, in every region and with every rod.

**Proposed:** all the numbers here.

- **Luck = all dice times each other.** Dice of 3, 6 and 6 give x108. Silver dice roll 1 to 6. Gold dice roll 3 to 6, so they never roll badly.
- **Power = luck / the luck the region needs x a depth bonus.** The bonus is 1 at the top of a region and 3 at its bottom. Power below 1 is softened (to the power of 0.7), so a weak rod isn't completely hopeless. Players only see their luck number.

| Region | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Luck needed | 3 | 7 | 15 | 30 | 65 | 130 | 280 | 600 |

- **Every region has six steps of rarity,** from its most common to its rarest. Which rarities those are is under [Rarities](#rarities). The chances go by step, so the same numbers work in every region.
- Every step and mutation has a weight, and weight x power ^ growth is its share. Rarer ones have a higher growth, so luck and depth help them most. Bigger sizes get more likely too, but only a little.

| Step in the region | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- |
| Weight | 1 | 0.35 | 0.09 | 0.017 | 0.003 | 0.0005 |
| Growth | 0 | 0.35 | 0.5 | 0.65 | 0.8 | 1.15 |

The weights of sizes, mutations and weather mutations are in `FishSize`, `Mutations` and `WeatherMutations` in `src/Shared/GameConfig.luau`.

Chance of the rarest step (Mythic in region 1, Eternal in region 8), at the top and the bottom of a region, for four of the [15 rods](#rods):

| Rod | Region 1 | 2 | 3 | 5 | 8 |
| --- | --- | --- | --- | --- | --- |
| Dockside | 0.04% to 0.12% | 0.02% to 0.05% | 0.01% to 0.03% | 0.004% to 0.009% | 0.0007% to 0.002% |
| Regalia | 0.5% to 1.4% | 0.25% to 0.7% | 0.13% to 0.35% | 0.03% to 0.09% | 0.006% to 0.01% |
| Foundry | 2.9% to 6.6% | 1.5% to 3.5% | 0.8% to 2% | 0.2% to 0.6% | 0.03% to 0.07% |
| First Light | 21% to 35% | 13% to 24% | 8% to 16% | 2.7% to 6.2% | 0.4% to 1.1% |

With the best rod, Unknown gives (asked for by Kai, so it isn't always the same): 45% to 34% Legendary, 36% to 40% Mythic, 14% to 18% Ascended, 4% to 6% Divine and 1% to 1.8% Celestial.

Chance of any mutation, without Frozen and the others from the [weather](#weather-prototype):

| Rod | Region 1 | 2 | 3 | 5 | 8 |
| --- | --- | --- | --- | --- | --- |
| Dockside | 2.6% to 4.1% | 1.9% to 2.8% | 1.5% to 2.1% | 0.9% to 1.3% | 0.4% to 0.6% |
| Regalia | 8% to 13% | 6% to 9% | 4% to 7% | 2.2% to 3.4% | 1% to 1.5% |
| Foundry | 20% to 29% | 14% to 22% | 10% to 16% | 5% to 9% | 2.1% to 3.3% |
| First Light | 50% to 63% | 40% to 53% | 32% to 44% | 19% to 28% | 8% to 12% |

The rarest ones, Colossal and Diamond, and the chance of Rainy while it rains and Starry in a Star Shower:

| Rod | Colossal, region 1 | Colossal, region 8 | Diamond, region 1 | Diamond, region 8 | Rainy, region 1 | Rainy, region 8 | Starry, region 1 | Starry, region 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Dockside | 0.05% to 0.07% | 0.01% to 0.02% | 0.04% to 0.08% | 0.005% to 0.007% | 60% to 63% | 49% to 51% | 36% to 39% | 26% to 28% |
| Regalia | 0.11% to 0.15% | 0.03% | 0.2% to 0.3% | 0.01% to 0.02% | 67% to 70% | 54% to 57% | 43% to 46% | 30% to 32% |
| Foundry | 0.2% to 0.3% | 0.04% to 0.06% | 0.6% to 0.9% | 0.03% to 0.06% | 73% to 75% | 59% to 62% | 49% to 53% | 35% to 37% |
| First Light | 0.5% to 0.7% | 0.1% to 0.14% | 1.8% to 2.4% | 0.16% to 0.3% | 79% to 81% | 67% to 70% | 58% to 61% | 42% to 46% |

A pond with the best 6 of 200 catches earns about this much per second, from a simulation. It counts one weather an hour. One lucky Colossal can earn far more. Deeper is always better for money, even with a weak rod:

| Rod | Region 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Dockside | 1K | 2.1K | 4.8K | 12K | 28K | 71K | 178K | 462K |
| Regalia | 5.8K | 9.5K | 18K | 34K | 72K | 167K | 385K | 897K |
| Foundry | 25K | 42K | 69K | 125K | 214K | 444K | 866K | 1.8M |
| First Light | 185K | 339K | 610K | 1.1M | 1.9M | 3.5M | 5.7M | 11M |

**How it works now (prototype):**

- There are 15 rods, listed under [Rods](#rods). Everyone has Dockside. The others are sold in the [rod shop](#shops-prototype). In Studio, type `/rod Regalia` in the chat to use any rod without buying it (names without spaces, such as `/rod FirstLight`), `/money 50000` to set your doubloons, or `/depth 5000` to set your Depth. To see a [catch animation](#casting-prototype), type `/catch Mythic` or `/catch KrillLion` and cast. More words choose how it looks, such as `/catch Pip Colossal Ruby Lightning`. `/give Pip Huge Diamond` puts a fish right into the inventory. `/weather Rain`, `Wind`, `Snow`, `Thunder` or `Stars` starts that [weather](#weather-prototype) for 10 minutes, and `/weather off` stops it. You keep what you catch. None of them work in the real game.
- The server rolls the dice and the catch. The rules are in `src/Shared/Luck.luau`, and the numbers are `Luck`, `Rods`, `CatchChance` and `LuckNeeded` in `Regions`, all in `src/Shared/GameConfig.luau`.

### Tutorial (prototype)

Allison asked for this on December 29, 2026, and agreed with the plan. It gives new players a head start in everything, so they want to go on. It takes about 3 minutes, and has no skip button.

| Step | What happens |
| --- | --- |
| 1. First cast | Always a Pip |
| 2. Place it in the pond | $550, only once |
| 3. Buy a rod | Surge, $400 |
| 4. Buy an anchor | Bamboo, $150 |
| 5. Train | Until Kelp Forest opens, about 30 seconds. The x2 button shows right away |
| 6. Lucky cast | Six gold dice and always a Lime Pop, a Legendary |
| 7. Place it in the pond | Then the game sends them to Kelp Forest |

- **Only what they need (asked for by Kai):** Shop, Index, Plot, Market, My Creatures and the weather timer stay hidden until the tutorial is over.
- One line of text says what to do. At the pond it says "Tap the water to put your Pip in!". Arrows on the ground, a glowing ring and a floating icon show where, and only for the current step.
- **No depth in the text (asked for by Allison):** it says "Reach Kelp Forest". The step ends when the player can really fish there, at 50 m. The training bar counts training, not meters, and ends at 60.
- The whole tutorial is in Coral Reef, also after Kelp Forest opens. The region changes when it's over.
- The Lime Pop from the tutorial can never be sold, and until the tutorial is over nothing can.
- Every step is saved, so players go on where they left. Anyone who had caught a fish before there was a tutorial skips it.
- **To test it in Studio,** type `/tutorial` in the chat, then stop and press Play again: you start as a new player, and stopping halfway works too. `/tutorial off` goes back to your own save, which never changes.
- The code is `Tutorial` in `src/Server`, and `TutorialGuide` and `TutorialController` in `src/Client`. The numbers are `Tutorial` in `src/Shared/GameConfig.luau`.

## Training

The first version is built (see [How it works now](#how-it-works-now-prototype)). This is Allison's design, from December 25, 2026.

**Decided:**

- Training is idle, so players can leave it running. An animation plays, and Depth goes up by a set amount every few moments.
- Players buy better anchors on the training billboard in front of their pond. There is no anchor shop. A better anchor gives more Depth each time. See [Anchors](#anchors).
- An x2 button pops up often. Tapping it makes gains come twice as often for 6 seconds, and the animation plays twice as fast. Each gain stays the same size (asked for by Allison on December 29, 2026), so +3 every 3 seconds becomes +3 every 1.5 seconds, not +6. This rewards players who are paying attention. Other sizes, such as x1.5 and x3, can come later.
- Training starts when a player steps on the platform, with no prompt. The camera is fixed on the anchor until they press Leave.

**How it looks (Allison's pick):** the player stands on land and pulls a rope over a wheel. Since December 27, 2026 the wheel hangs on a crane, and every anchor has its own (Kai's design). The anchor drops into a round black hole in the ground, goes out of sight, then comes back out, over and over. The hole is flat black, so nobody can see inside. It needs no water, and it isn't the fishing hole.

**Look at**, for the idea and layout only: [`black-hole-1-down.png`](../concept_art/training/black-hole-1-down.png) and [`black-hole-2-up.png`](../concept_art/training/black-hole-2-up.png).

Not chosen: [slamming onto a stone pad](../concept_art/training/a-on-land.png), [a winch at the fishing hole](../concept_art/training/b-at-the-hole.png), and [lifting the anchor overhead](../concept_art/training/c-lift-it.png).

**Proposed details:**

- Training counts once every 3 seconds, and the [anchor](#anchors) decides how much.
- **Training isn't the same as meters (asked for by Kai).** Every region needs much more of it than the last, and always takes longer, even with better anchors. Depth goes up evenly while a region's bar fills. The numbers are proposed:

| Region | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Training to get through it | 60 | 270 | 1,800 | 13K | 100K | 580K | 4.6M | 38M |

- **Depth stops at 8,000 m,** the bottom of Unknown (asked for by Kai). After that the x2 button doesn't show.
- The x2 button shows after a gap of 3 to 7 seconds and waits 4 seconds for a tap.
- Players have to stay at the training spot, so they can't train and fish at the same time.
- Roblox disconnects players after about 20 minutes with no input, so idle training stops there.

### How it works now (prototype)

- Every pond has its own `TrainingSpot` inside its model in `Workspace.Map.Ponds`: a small pier next to the pond, made from a copy of the map's own dock.
- **Marker (asked for by Allison on December 29, 2026):** a glowing ring lies on the pad, and an anchor icon with "Train" floats over it, so players see that they can use it. They only see it at their own pond, and it hides while they fish or train. How it looks is proposed. The code is `src/Client/SpotMarker.local.luau`, and the numbers are `SpotMarker` in `src/Shared/GameConfig.luau`.
- **Stations:** the crane next to the player shows the owner's anchor, and everyone sees it. The drum and crank turn with the rope, the anchor swings, and later ones glow and have parts that spin. Better ones have a thicker, fancier rope, and the pad has their color. The models are `ReplicatedStorage.AnchorStations`, and `src/Client/TrainingAnchor.local.luau` shows and moves them. How they are made is in section 8 of the [stud-modeling skill](../../.claude/skills/stud-modeling/SKILL.md).
- Only the pond's owner can train there, and players without a pond can't train yet.
- Everyone sees the anchors of the others move. The camera, screen and x2 button are each player's own, and an x2 only speeds up that player's anchor.
- The black hole is a flat black shape on the platform. The anchor passes through it into the ground. To make it feel deep, the rope keeps running for 54 studs, and the camera tilts down after the anchor.
- To change the view, move the invisible `CameraSpot` part in the model. `StandSpot` is where the player stands, `Grip` is where they hold the rope, and `AnchorTop` is where the anchor hangs.
- The screen shows the next region, a bar with the training for it, such as "36 / 200", the gains, the x2 button and Leave.
- The server raises Depth, picks when the x2 button shows and checks that the player is at the spot.
- New players start at 25 m, halfway through region 1. The numbers are `Training`, `Anchors`, `NewPlayer` and `TrainingNeeded` in `Regions`, all in `src/Shared/GameConfig.luau`. Only Depth is saved, and `FishingMath` turns training into it.

## Bait

Not built yet. This replaces the old bait shop, where every fish unlocked a bait to buy. This is Allison's design, from December 25, 2026.

**Decided:**

- The bait is automatically the best (rarest) fish the player has collected. There is nothing to buy or equip.
- It's only for looks and gives no luck.
- It shows on the rod without mutations, and at normal size or scaled down, so a giant fish never looks giant on the rod.

**Proposed details:**

- It's a small miniature of that fish on the hook.
- "Best" is the kind with the highest base income, ignoring size and mutation.
- It counts the best fish *ever* caught, so selling or placing that fish doesn't change it.
- Everyone starts with a Worm until their first catch.

## Fish

**Decided by Kai on December 26, 2026:** the 72 creatures from the [creature sheets](#creature-sheets) are the fish of the game, nine in each region. Rarities and numbers are proposed.

- In each region, the smallest creature on the sheets is the most common and the biggest is the rarest. The first three steps have 2 creatures each and the last three 1. Two fish of the same rarity share its chance.
- The six old fish, such as Minnow and Captain Kraken, are out of the game, and the ones players owned disappear. Their models are kept in `ServerStorage.OldFishModels`.
- The 15 [Secret and Forgotten creatures](#secret-and-forgotten-creatures-proposed) can be caught too since December 27, 2026 (asked for by Kai). They are very rare.

### Rarities

**Asked for by Kai on January 1, 2027:** common rarities drop out as you go down, and new ones come in above Mythic. Secret and Forgotten stay the rarest. Which region starts where, and the four new names, are proposed.

**The order, from most common to rarest:** Common, Uncommon, Rare, Epic, Legendary, Mythic, Ascended, Divine, Celestial, Eternal, Secret, Forgotten.

| Region | Step 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- |
| 1. Coral Reef | Common | Uncommon | Rare | Epic | Legendary | Mythic |
| 2. Kelp Forest | Common | Uncommon | Rare | Epic | Legendary | Mythic |
| 3. Sunken City | Uncommon | Rare | Epic | Legendary | Mythic | Ascended |
| 4. Midnight Zone | Rare | Epic | Legendary | Mythic | Ascended | Divine |
| 5. The Abyss | Epic | Legendary | Mythic | Ascended | Divine | Celestial |
| 6. Volcanic Trench | Legendary | Mythic | Ascended | Divine | Celestial | Eternal |
| 7. The Void | Legendary | Mythic | Ascended | Divine | Celestial | Eternal |
| 8. Unknown | Legendary | Mythic | Ascended | Divine | Celestial | Eternal |

- Every region also has its Secrets, and a Forgotten can come from any depth.
- **The chances and the money didn't change.** Step 1 is as common as a Common always was, it only has a cooler name and effects. So a Legendary from Unknown is easy to get there, and one from Coral Reef is not.
- The order is `RarityOrder` and the steps are `Rarities` in `Regions`, in `src/Shared/GameConfig.luau`.

### Fish in each region

| Region | Depth | Step 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1. Coral Reef | 0 m | Pip, Button | Peach Snap, Skipper | Coconut, Pom Pom | Fanfare | Lime Pop | Sundae |
| 2. Kelp Forest | 50 m | Bluebell, Ribbon | Pickle, Flicker | Kite, Tangle | Whisker | Scissor | Sawgrass |
| 3. Sunken City | 150 m | Gilt, Compass | Urchin King, Lockpick | Relic, Cathedral | Gargoyle | Chariot | Vaultkeeper |
| 4. Midnight Zone | 400 m | Dome, Sugar Moon | Velvet, Strobe | Chandelier, Shroud | Lanternjaw | Night Nurse | Thimble Kraken |
| 5. The Abyss | 800 m | Pillbox, Lance | Rustwalker, Chisel | Harpsong, Sickle | Ripper | Undertow | Widow Kraken |
| 6. Volcanic Trench | 1,500 m | Matchstick, Bellows | Kiln, Boiler | Tongs, Cinderback | Furnace | Brass Makara | Pyre Drake |
| 7. The Void | 3,000 m | Glitch, Parasol | Monolith, Veilwing | Hollow, Star Chain | Charybdis | Eclipse Kraken | Glass Wyrm |
| 8. Unknown | 5,000 m | Tollkeeper, Bone Choir | Cataclysm, Scylla | Worldcoil, Island Kraken | The Deep One | Tide Emperor | Endless |

The list the game uses is `Fish` in `src/Shared/GameConfig.luau`.

### Creature sheets

Added December 24, 2026. The first 72 creatures, on 24 sheets, three per sheet. Each creature has a side, front and top view, its main colors, and a suggested size.

- Every creature with its size and a short description: [`Creature-index.csv`](../concept_art/fish/Creature-index.csv)
- To browse them all, open `docs/concept_art/fish/Bestiary.html` in a web browser.
- The game uses the areas and depths on the sheets. The sizes are only suggestions.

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

### Secret and Forgotten creatures (proposed)

Added December 25, 2026. Kai made them catchable on December 27, 2026: very rare, and worth a lot. The numbers are proposed. 15 more creatures in two new tiers above Mythic, on 5 sheets in `docs/concept_art/fish/09-Secret-and-Forgotten/`. They are in `Creature-index.csv` too, but not in `Bestiary.html`.

**Secret:** each area has a combined 1 in 15,000 chance, split equally between its Secrets.

**Where each Secret lives:** this table decides, not the pictures. Ignore the sheet titles, such as "Shallows", "Deep Water" and "Beyond", and which creatures share a sheet. For example, Locksmith is on the "Shallows" sheet but lives in Sunken City.

| Area | Creature | Size | Chance per catch | Reveal idea |
| --- | --- | --- | --- | --- |
| Coral Reef | [Reef Royal](../concept_art/fish/09-Secret-and-Forgotten/73-75-Secret.png) | 0.9 m | 1 in 30,000 | Tiny coral branches bloom around the hook |
| Coral Reef | [Paper Tiger](../concept_art/fish/09-Secret-and-Forgotten/82-84-Secret.png) | 4 m | 1 in 30,000 | A paper square folds into a shark |
| Kelp Forest | [Mossback](../concept_art/fish/09-Secret-and-Forgotten/73-75-Secret.png) | 3 m | 1 in 30,000 | Amber fruit illuminates the kelp |
| Kelp Forest | [Hitchhiker](../concept_art/fish/09-Secret-and-Forgotten/82-84-Secret.png) | 2 m | 1 in 30,000 | Yellow boots march out of the bucket |
| Sunken City | [Locksmith](../concept_art/fish/09-Secret-and-Forgotten/73-75-Secret.png) | 7 m | 1 in 30,000 | The safe clicks open |
| Sunken City | [Jackpot](../concept_art/fish/09-Secret-and-Forgotten/82-84-Secret.png) | 1 m | 1 in 30,000 | Coin scales chime in sequence |
| Midnight Zone | [Blackout](../concept_art/fish/09-Secret-and-Forgotten/76-78-Secret.png) | 12 m | 1 in 15,000 | Nearby lights go dark before the jelly pulses |
| The Abyss | [Wreckbite](../concept_art/fish/09-Secret-and-Forgotten/76-78-Secret.png) | 28 m | 1 in 15,000 | A ghost sail rises through the surface |
| Volcanic Trench | [Sunforge](../concept_art/fish/09-Secret-and-Forgotten/76-78-Secret.png) | 42 m | 1 in 15,000 | Hammer strikes send out steam rings |
| The Void | [Starjaw](../concept_art/fish/09-Secret-and-Forgotten/79-81-Secret.png) | 90 m | 1 in 15,000 | Nearby stars spiral into the shell |
| Unknown | [The Ferryman](../concept_art/fish/09-Secret-and-Forgotten/79-81-Secret.png) | 220 m | 1 in 30,000 | A lighthouse sweeps the dock |
| Unknown | [False Hook](../concept_art/fish/09-Secret-and-Forgotten/79-81-Secret.png) | 0.6 m | 1 in 30,000 | A second bobber blinks and sprouts arms |

**Forgotten:** can be caught at every depth, including the starting area. **They get likelier the deeper the hook is, but stay the rarest catch everywhere** (asked for by Kai on December 30, 2026). The chances in this table are at the very top, with x200 luck.

| Creature | Size | Chance per catch | Special catch animation |
| --- | --- | --- | --- |
| [Krill Lion](../concept_art/fish/09-Secret-and-Forgotten/85-87-Forgotten.png) | 0.07 m | 1 in 1,000,000 | A huge golden lion shape appears underwater, then shrinks into a tiny golden shrimp. "You're one in a Krillion." |
| [The First Tide](../concept_art/fish/09-Secret-and-Forgotten/85-87-Forgotten.png) | 350 m | 1 in 2,000,000 | The ocean goes perfectly still, then a whole miniature world rises from the water. |
| [Last Cast](../concept_art/fish/09-Secret-and-Forgotten/85-87-Forgotten.png) | 700 m | 1 in 4,000,000 | A solar eclipse begins, chains rise from the depths, and the creature reels the *player* in. |

- Krill Lion is big now, about 22 studs in a pond, because that's cooler for players (asked for by Kai). It was tiny before. The size in the table is only from the sheet.
- Ideas for Forgotten creatures only: a server-wide announcement, an animated inventory background, a unique name tag and special pond effects.

**How it works (proposed):**

- **Secret:** [luck](#luck) and depth raise the chance only a little (growth 0.2). With too little luck for the region they drop as fast as those of the rarest step, so a Secret is never more likely than that.
- **Forgotten:** the chance grows evenly from region to region, to 5 times as much at the very bottom. More luck helps too (growth 0.45), but what the region needs doesn't count. So deeper is always better, with every rod. The numbers are `CatchChance.Forgotten` in `src/Shared/GameConfig.luau`.
- On average, a Forgotten is always rarer than a Secret or the rarest step from the same depth. It's closest with Dockside in Unknown, where a Secret is 1.6 times as likely. Check that again after changing any of these numbers.
- A Secret earns $3,000 per second in region 1 and 3 times more in every region deeper, so $6.6M in Unknown. That's about 6 times the rarest step of the same region.
- A Forgotten earns the same wherever it's caught: Krill Lion $10M, The First Tide $20M and Last Cast $50M per second.
- The [index](#creature-index-prototype) shows Secrets in their region, and the Forgotten ones in a last section, "Any depth".

How often a cast gives one, on average:

| Rod | Secret, region 1 | Secret, region 4 | Secret, region 8 | Any Forgotten, region 1 | Any Forgotten, region 4 | Any Forgotten, region 8 |
| --- | --- | --- | --- | --- | --- | --- |
| Dockside | 1 in 14,000 | 45,000 | 360,000 | 1 in 3,300,000 | 1,800,000 | 810,000 |
| Foundry | 1 in 5,100 | 8,100 | 16,000 | 1 in 390,000 | 210,000 | 94,000 |
| First Light | 1 in 2,800 | 4,500 | 8,200 | 1 in 101,000 | 55,000 | 24,000 |

### Fishing layers

Kai's direction from December 25, 2026: eight layers under the fishing hole, one for each area on the [creature sheets](#creature-sheets), with the same names and depths. Each one is bigger than the one above and looks like its own world. All eight are in Studio under Beacon Falls, as `Workspace.Map.FishingLayers`, and they move. **Every cast goes into them** since December 26, 2026.

**Look at:** [`all-layers.jpg`](../concept_art/map/fishing-layers/all-layers.jpg) for all eight, [`stack.png`](../concept_art/map/fishing-layers/stack.png) for how they fit together, and one sheet per layer in the same folder, such as [`3-sunken-city.jpg`](../concept_art/map/fishing-layers/3-sunken-city.jpg).

They are separate from the island. When the hook hits the water, the camera moves to the top layer and follows it down.

| Layer | Depth | Height in studs | Width in studs |
| --- | --- | --- | --- |
| 1. Coral Reef | 0 to 50 m | 140 | 200 |
| 2. Kelp Forest | 50 to 150 m | 200 | 230 |
| 3. Sunken City | 150 to 400 m | 320 | 270 |
| 4. Midnight Zone | 400 to 800 m | 396 | 320 |
| 5. The Abyss | 800 to 1,500 m | 532 | 380 |
| 6. Volcanic Trench | 1,500 to 3,000 m | 776 | 450 |
| 7. The Void | 3,000 to 5,000 m | 900 | 530 |
| 8. Unknown | 5,000 to 8,000 m | 1,092 | 620 |

What players see in each one. The landmarks are proposed, and only scenery:

| Layer | Landmark | Around it |
| --- | --- | --- |
| 1. Coral Reef | Sand shelves full of big, bright corals | Light from above, small yellow fish |
| 2. Kelp Forest | A cave arch between giant kelp | Leafy shelves, light from above |
| 3. Sunken City | A temple with a golden sun, and a sleeping stone giant below it | Shipwreck, treasure, lamps, a sea king statue |
| 4. Midnight Zone | A colossal pink jellyfish | Glowing mushrooms, small jellyfish |
| 5. The Abyss | The skeleton of a sea monster, with a light in one eye | Violet crystals, anglerfish, a huge anchor |
| 6. Volcanic Trench | A volcano with two streams of lava | Glowing cracks, chimneys, tube worms |
| 7. The Void | A black eclipse with a broken gold ring | Floating islands, stars, a ringed planet |
| 8. Unknown | A sleeping giant that has one eye open | A glowing gate, chains, ruins |

- They fit on top of each other with no gaps. A script checks this.
- They are full circles (asked for by Kai), so the camera can turn all the way around. The landmark is only on one side.
- Each has 50,000 to 65,000 triangles, and a camera sees about half of them at once. They run at about 60 FPS on Kai's laptop. Phones aren't tested.
- **Height follows the meters.** It's 20 x the square root of the meters a layer covers. With the same number of studs for every meter, the last layer would be 60 times as tall as the first.
- **It fits the new map.** The opening at the top is 168 studs wide, and the hole of Beacon Falls is 120. Together the layers are 4,356 studs tall.
- The end of Unknown at 8,000 m is proposed. The sheets only say where it starts.
- Sizes and water colors are in [`layers.json`](../../.claude/skills/build-map/maps/layers/layers.json). How to build one is in section 7 of the [build-map skill](../../.claude/skills/build-map/SKILL.md).

**Still to do:** test on a phone, and see if the [luck](#luck) and income of each layer feel right.

## Numbers (placeholder)

None of these numbers are final. Keep them easy to change.

### Fish income and chances

Region 1 values:

| Step in the region | 1 | 2 | 3 | 4 | 5 | 6 | Secret |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Income per second | $2 | $5 | $14 | $40 | $130 | $500 | $3,000 |
| Chance when power is 1 | 68% | 24% | 6.2% | 1.2% | 0.2% | 0.03% | 0.007% |

Each region deeper:

- income x3
- about twice as much [luck](#luck) needed for the same chances

Rules behind the table:

- **Every fish sells for 10 minutes of its income,** whatever its rarity (asked for by Allison on December 29, 2026). Rare fish still sell for more, because they earn more. Before that the time went up with rarity, from 10 minutes for a Common to 8 hours for a Secret (asked for by Kai on December 27), so one Lime Pop sold for $936K and paid for everything in the first three regions. The number is `Shops.SellSeconds` in `src/Shared/GameConfig.luau`.
- The Forgotten ones are rolled first, then Secret. If neither hits, the six steps of the region share the rest, as explained under [Luck](#luck).

Example: Whisker is step 4 in region 2 (Epic), so it earns $120 per second and sells for $72K.

### Anchors

**Decided:** they're sold on the training billboard, and each one costs a lot more than the last.

**Asked for by Kai on December 27, 2026:** there are 20 anchors, and each one feels like a big upgrade. The numbers are proposed. Each gives about 1.6 times as much training as the last and costs about 2 to 3 times as much, and more for the first ones.

**Every anchor is a whole [station](#how-it-works-now-prototype)** with its own crane, anchor and rope. Names and looks are Kai's: [`anchor-stations.png`](../concept_art/training/anchor-stations.png).

| | Anchor | Training every 3 seconds | Price |
| --- | --- | --- | --- |
| 1 | Dockside | 1 | Free |
| 2 | Bamboo | 2 | $150 |
| 3 | Lifeguard | 3 | $1.8K |
| 4 | Marina | 5 | $9K |
| 5 | Canopy | 8 | $40K |
| 6 | Driftglass | 13 | $140K |
| 7 | Salvage | 20 | $430K |
| 8 | Regalia | 32 | $1.3M |
| 9 | Afterglow | 50 | $3.3M |
| 10 | Moonrise | 80 | $8M |
| 11 | Pressure | 130 | $22M |
| 12 | Rift | 200 | $65M |
| 13 | Foundry | 320 | $180M |
| 14 | Glacier | 500 | $400M |
| 15 | Tempest | 800 | $850M |
| 16 | Magma | 1,300 | $2B |
| 17 | Supernova | 2,000 | $4B |
| 18 | Void | 3,200 | $8B |
| 19 | Event Horizon | 5,000 | $15B |
| 20 | First Light | 8,000 | $28B |

The numbers are `Anchors` in `src/Shared/GameConfig.luau`. Saves use the place in that list, so add new ones only at the end.

### Rods

**Look at**, for shapes and colors: [1 to 3](../concept_art/rods/Rods-01-03.png), [4 to 6](../concept_art/rods/Rods-04-06.png), [7 to 9](../concept_art/rods/Rods-07-09.png), [10 to 12](../concept_art/rods/Rods-10-12.png) and [13 to 15](../concept_art/rods/Rods-13-15.png). They are Kai's 15 rods.

Better rods have more and better dice, which give more [luck](#luck). Luck comes only from the dice. The effects on a rod are only for looks.

**Proposed:** the prices and the dice. After the first two, each rod costs about 3 to 6 times as much as the last.

| Rod | Meant to be bought in | Price | Dice | Average luck |
| --- | --- | --- | --- | --- |
| Dockside | 1. Coral Reef | Free | 1 silver | x3.5 |
| Surge | 1. Coral Reef | $400 | 1 gold | x4.5 |
| Eclipse | 2. Kelp Forest | $4K | 2 silver | x12 |
| Canopy | 3. Sunken City | $25K | 1 gold, 1 silver | x16 |
| Driftglass | 3. Sunken City | $110K | 2 gold | x20 |
| Salvage | 4. Midnight Zone | $400K | 3 silver | x43 |
| Regalia | 4. Midnight Zone | $1.5M | 1 gold, 2 silver | x55 |
| Afterglow | 5. The Abyss | $5M | 2 gold, 1 silver | x71 |
| Moonrise | 5. The Abyss | $17M | 3 gold | x91 |
| Pressure | 6. Volcanic Trench | $60M | 1 gold, 3 silver | x193 |
| Rift | 6. Volcanic Trench | $200M | 2 gold, 2 silver | x248 |
| Foundry | 7. The Void | $650M | 4 gold | x410 |
| Supernova | 8. Unknown | $2.2B | 2 gold, 3 silver | x868 |
| Event Horizon | 8. Unknown | $8B | 5 gold | x1,845 |
| First Light | 8. Unknown | $28B | 6 gold | x8,304 |

- The region is only a hint for the pace. Players can buy and use any rod anywhere. The card in the [rod shop](#shops-prototype) shows the same region, worked out from the dice.
- Early rods are cheap next to what a good pond earns. Test the prices with real players.
- Regalia and Foundry have the dice of the old test rods Reef and Leviathan. Old saves get the new rod with the same dice: Twig became Dockside, Reef became Regalia and Leviathan became Foundry.
- The numbers are `Rods` in `src/Shared/GameConfig.luau`.

### Pen space

**Decided:** everyone starts with 6 fish slots. Each purchase on the fish limit billboard gives 1 more, up to 20, and costs a lot more than the last.

**Proposed:** the first costs $1.5K, and each one after that costs 3.3 times as much. All 14 together cost about $12B.

| Fish slots | 7 | 8 | 9 | 10 | 12 | 14 | 16 | 18 | 20 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Price | $1.5K | $5K | $16K | $54K | $590K | $6.4M | $70M | $760M | $8.3B |

The numbers are `Upgrades.FishLimit` in `src/Shared/GameConfig.luau`.

### Expected pace

**Asked for by Kai on December 27, 2026:** getting to the end takes many hours of real play, up to a few days, but the start is fast, so nobody gives up.

From a simple simulation on December 29, 2026, not real players. It has the weather and today's selling prices. It assumes half the time is spent training and half fishing, 25 seconds for each cast, x2 now and then, always buying the cheapest upgrade, and selling what doesn't fit in the pond. It leaves out offline income.

| End of region | Time played | Anchor | Rod |
| --- | --- | --- | --- |
| 1. Coral Reef | 2 minutes | 2 | 1 |
| 2. Kelp Forest | 8 minutes | 4 | 3 |
| 3. Sunken City | 24 minutes | 6 | 5 |
| 4. Midnight Zone | 1 hour | 9 | 7 |
| 5. The Abyss | 2 hours 20 minutes | 11 | 10 |
| 6. Volcanic Trench | 4 hours 40 minutes | 14 | 11 |
| 7. The Void | 9 hours 40 minutes | 17 | 13 |
| 8. Unknown, 8,000 m | 18 hours 30 minutes | 20 | 15 |

- Lucky players need about 16 hours and unlucky ones 20.
- Selling what doesn't fit in the pond brings in about 4% of all money. Selling every fish and keeping none in the pond is as fast for the first hour, but takes about 43 hours in the end.

## Map (Layout A)

**Look at:**

- [`docs/concept_art/map/layout-a.jpg`](../concept_art/map/layout-a.jpg) for the top-down plan with measurements. Use this one for positions, but the detailed design is not final.
- [`docs/concept_art/map/birds-eye.jpg`](../concept_art/map/birds-eye.jpg) for how it looks in 3D, with each part labeled.
- [`docs/concept_art/map/cast-and-training-spot.jpg`](../concept_art/map/cast-and-training-spot.jpg) for a close-up of the cast spot, anchor crane, waterfall and bridge.
- [`docs/concept_art/map/bait-shop-building.jpg`](../concept_art/map/bait-shop-building.jpg) for the shop building. The rod shop is the same building in red. There is no bait shop anymore.

### Beacon Falls

Kai's art direction for Layout A, from December 25, 2026: a sunny lagoon with two waterfalls and a lighthouse in the north. **The game uses it since December 26, 2026** (asked for by Allison). The old test map is deleted. What's left to do is in [`MAP_NOTES.md`](MAP_NOTES.md).

How the game uses it. Which stall is which shop, and where things stand, is proposed:

- The six pens are the ponds. Each has its two billboards at its entrance and its training spot on a pier next to it.
- The red stall is the rod shop and the blue one the sell shop.
- Players spawn in front of their own pond (asked for by Kai on December 27, 2026), also after they die, and cast from the docks. Without a free pond they start between the stalls. The code is in `TravelService`.
- After a change to the map, run [`studio_connect_map.luau`](../../.claude/skills/build-map/scripts/studio_connect_map.luau) again. It puts all of this in the right place and never changes the map itself.

**Look at:** [`spawn-view.png`](../concept_art/map/beacon-falls/spawn-view.png), [`aerial.png`](../concept_art/map/beacon-falls/aerial.png), [`blueprint.png`](../concept_art/map/beacon-falls/blueprint.png) for measurements, and [`depth-study.png`](../concept_art/map/beacon-falls/depth-study.png) for ideas for the [fishing layers](#fishing-layers).

- Six stations, one every 60 degrees, starting in the east and going clockwise. Each has an 18 x 12 dock, a round 84-stud pen, a number and a color: orange, pink, yellow, blue, purple, red.
- A 14-stud sand path goes all the way around, over two bridges. Stairs lead up to the lighthouse.
- The map's own spawn is in the south, between two stalls, and looks over the hole at the waterfalls. Players only start there without a pond. The red stall is the rod shop and the blue one the sell shop.
- Mountains and islands stand all around on the horizon (asked for by Kai on December 27, 2026). Only for looks, and nobody can reach them.
- A dark shape crosses the hole now and then, and a school of tiny fish flees from it. Only for looks.
- **Players can't step into the hole, the streams or the sea, only into the pens** (asked for by Kai on December 27, 2026). Invisible walls along the shore stop them: `Workspace.Map.WaterWalls`, made by [`studio_water_walls.luau`](../../.claude/skills/build-map/scripts/studio_water_walls.luau). Anyone who gets into the water anyway returns to the spawn (`src/Server/WaterGuard.server.luau`).
- The hole is 120 studs wide and the island 200. Kai went back to this size on December 26, 2026, after trying it 35% bigger, but wanted to keep the pens at least as big as they were then. They are now 11% wider than that.
- Palms and flowers lean in a wind that rolls over the island, and the water flows calmly.
- It's built by the [build-map skill](../../.claude/skills/build-map/SKILL.md). To change it, edit [`beacon_falls.py`](../../.claude/skills/build-map/maps/beacon_falls.py).

### Sizes

Sizes are placeholders. Default walk speed is 16 studs per second.

| Part | Size |
| --- | --- |
| Hole | 120 studs wide |
| Ring island | 200 studs wide, outer edge to outer edge |
| Whole map | about 400 studs wide |
| Pen | round, 84 studs wide |
| Cast spot to pen | about 4 seconds of walking |

- 6 players per server, each with a cast spot, a training spot and a pen in a line.
- The rod shop sits on a small dock on the ring. It also opens from a menu button. The images also show a bait shop, which we no longer have.
- Six water channels with bridges cut through the ring, and waterfalls pour into the hole.

## Pens (proposed)

**Look at:** [`docs/concept_art/pens/monster-pen.jpg`](../concept_art/pens/monster-pen.jpg) for the fence, water, sign, price labels and how big monsters stick out.

- Fish in your pen earn money every second.
- Open pens with ankle-deep water and rope fences. No glass tanks.
- Every fish rides high at the surface, so most of its body shows. Small fish are scaled up.
- Every fish swims in a circle around its own slot, and none of them hop (asked for by Kai on December 27, 2026). Bigger ones swim wider and slower circles, and big ones near the fence move toward the middle so they stay inside. The numbers are `Pond` in `src/Shared/GameConfig.luau`. To keep full servers fast, fish far away move a bit less often, and fish out of view pause (`Sight` in `GameConfig`).
- Heads, fins and tentacles can stick out past the ropes. Only the base has to fit the slot.
- Make small fish chunky, so they're easy to see.
- Turn off collisions on fish so players can't get stuck.

### Collection (prototype)

Players see the pen called a "pond".

- Players carry their fish in a hotbar with 10 slots and a backpack. This is Allison's design, and it replaces Roblox's own backpack.
- The fishing rod is always in slot 1 and can't be moved. For now it's only for looks: casting still starts from the green area.
- A catch goes into the first free hotbar slot, or into the backpack when the hotbar is full. Either way, the player holds it after the reveal. The backpack has no limit.
- The ` key and the backpack button in the top bar open and close the backpack.
- Empty hotbar slots only show while the backpack is open. The other slots keep their own numbers and close the gap.
- **What an item shows (asked for by Allison, from screenshots of Snipe For Animals):**
  - A hotbar slot has the fish's income per second at the top and its mutation at the bottom. With a mutation from the weather too, that is one per line.
  - A backpack card has its mutation at the top left, then its picture, name and income per second.
  - Over a fish in a hand float its mutation, name, size and income per second. Proposed: other players see it too.
- Players drag fish between hotbar slots and in and out of the backpack. Dropping one on another swaps them.
- Clicking an item or pressing its number holds it. The hotbar hides while fishing.
- **Big fish are held up over the head with both arms, as big as in the pond** (asked for by Kai on January 1, 2027), so others see how massive they are. That's every fish of at least 12 studs, which is proposed. Smaller ones are in the hand, almost at their middle. The camera never changes for it. The fish never turns see-through, from any angle (asked for by Kai on January 2, 2027). The numbers start with `Held` in `Backpack` in `GameConfig`. The code is `BackpackService` and `src/Client/HeldPose.local.luau`, and the fish hides while its owner fishes or trains.
- To place the fish they're holding, players click or tap a spot in their own pond, from inside it or close by. An orange circle follows the mouse to show where it will go. There are no fixed spots.
- Trying it in any other pond, also a free one, shows "Not your plot!" in red for a moment (asked for by Kai).
- **My Creatures** is a panel on the right side of the screen. A square button on its edge, in the exact middle of the screen height (asked for by Kai), slides it in and out. It lists the fish in the pond, best earner first, and works from anywhere on the map.
  - Pick up moves a fish to the inventory. That is the only way to take one out of the pond.
  - Equip best fills the pond with the highest-earning fish from the pond and inventory together. The rest go to the inventory.
  - It has no Sell button. Fish are only sold at the [sell shop](#shops-prototype).
- A pond holds 6 fish at first, and up to 20 with [upgrades](#pen-space).
- Every fish has its own ID, a size, a mutation and maybe a weather mutation, which it keeps wherever it moves. See [Sizes and mutations](#sizes-and-mutations-prototype).
- Every model in `Workspace.Map.Ponds` is a pond. There are six, one at each pen of [Beacon Falls](#beacon-falls). Each player gets one free pond. When there are more players than ponds, the rest wait until one is free.
- The server owns the inventory and what is placed. Each client draws and moves the fish itself.
- **Deeper and rarer fish are bigger in the pond** (asked for by Kai on December 27, 2026). A Common from region 1 is 8 studs long and a Mythic 16, and every region deeper makes them 8% bigger, so a Mythic from Unknown is 27. The three Forgotten ones are 22, 36 and 42. The numbers are proposed: `PondSize` in `src/Shared/GameConfig.luau`. A Common is step 1 here, and a Mythic step 6.
- A fish's height in the water is its `Pond` entry in `src/Shared/GameConfig.luau`. `Longest` there gives it its own length.

### Sizes and mutations (prototype)

Allison asked for both on December 25, 2026. Kai asked for much bigger sizes, more gems and [weather mutations](#weather-prototype) on December 27, and that everything can stack. The numbers and the order are **proposed**. They are `FishSize`, `Mutations`, `WeatherMutations` and `Rainbow` in `src/Shared/GameConfig.luau`, and the rules are in `src/Shared/FishTraits.luau`.

**Stacking:** a fish has a size, up to one mutation and up to one weather mutation. They are rolled apart and multiply each other. A Colossal (75) Ruby Lightning Pip earns 2 x 75 x 6 x 5 = $4,500 per second instead of $2. [Luck](#luck), the region and the depth count in all three rolls.

**Size** is a number with one decimal, and its name comes from the number. Every step is a lot rarer, bigger and worth more.

| | Normal | Big | Huge | Gigantic | Colossal |
| --- | --- | --- | --- | --- | --- |
| Size, and how many times as much it earns | 1 to 1.9 | 2.5 to 4 | 6 to 9 | 16 to 26 | 50 to 100 |
| Share of catches, when power is 1 | 90% | 8% | 1.5% | 0.27% | 0.045%, 1 in 2,200 |
| How many times as long the model is | 1 to 1.3 | 1.4 to 1.6 | 1.9 to 2.2 | 2.7 to 3.2 | 4.1 to 5.2 |

- A fish in a pond is never longer than 60 studs. In the reveal it's never bigger than the camera has room for.
- The number only shows for Big and up. So does the name, except in the reveal of a catch, which also says "Normal".
- Fish from before keep their number and what they earn. Some have another size name now.

**Mutations** are what the fish is made of. Most fish have none.

| | Gold | Frozen | Jade | Ruby | Diamond | Rainbow |
| --- | --- | --- | --- | --- | --- | --- |
| Weight, next to 1 for none | 2% | 12%, only in Snowfall | 0.3% | 0.12% | 0.04% | 0.015% |
| Earns | x2 | x3 | x4 | x6 | x12 | x20 |
| Look | Gold | Icy blue, see-through | Green, twinkles | Red, twinkles | Icy white, twinkles most | One color at a time, fading smoothly through the rainbow |

- A script recolors the normal model (`src/Shared/FishModel.luau`), so no fish needs its own gold or frozen model. Eyes, mouths and teeth keep their colors.
- **Every creature has a grey copy of its texture** in `ReplicatedStorage.FishSkins` (Kai agreed on December 28, 2026). A mutation swaps to it and tints it, so the whole fish turns gold, jade, ruby or diamond, and the studs and dark eyes stay. Tinting the normal texture only multiplies, which gave Gold fish green fins.
- **A new creature** needs its texture in a `SurfaceAppearance`, not in `TextureID`, and a grey copy. How to make one is in section 7 of the [creature-animation skill](../../.claude/skills/creature-animation/SKILL.md). Without one, the tint still works but looks weak.
- The black shape in the cutscene always has the normal size. The real size and the mutations stay a surprise until the reveal.

### Weather (prototype)

Kai asked for weather events on December 27, 2026: one every hour, a timer, and mutations that stack. Which kinds there are, and all numbers, are proposed.

- It starts at every full hour, at the same moment in every server, and always lasts 15 minutes (asked for by Kai on December 28, 2026). Nothing is sent: `src/Shared/Weather.luau` works it out from the clock.
- Every 9 hours have each kind twice and the Star Shower once, in a random order.
- **Its mutation only comes during that weather, and then it's likely** (asked for by Kai on December 28, 2026), even with a weak rod. It comes on top of everything else. Luck and region still help a bit.
- **Frozen only comes during Snowfall** (asked for by Kai on December 28, 2026). It's a normal mutation, so it can stack with Snowy, but not with Gold or Ruby. Proposed: about 11% of catches with Dockside and 15% with First Light in region 1, and 6% and 14% in region 8.

| Weather | Mutation | Chance when power is 1 | Earns | Around the fish |
| --- | --- | --- | --- | --- |
| Rain | Rainy | 60% | x2 | A little rain cloud |
| Windstorm | Windy | 55% | x2.5 | Gusts that circle it, and leaves |
| Snowfall | Snowy | 50% | x3 | A little snow cloud |
| Thunderstorm | Lightning | 44% | x5 | A dark cloud that zaps it |
| Star Shower | Starry | 35% | x10 | Three stars that circle it |

- **Timer (Kai's design):** only the weather's icon with the time next to it, right above the My Creatures button. It's grey while the weather is on its way, and in color while it's there. Pointing at it, or tapping it on a phone, shows more: which weather it is, which fish it brings and what they earn. It hides while fishing and training.
- **What players see:** the light changes, studded clouds move in, and it rains, snows or blows. Lightning and falling stars only hit the hole and the open sea. Plants bend more in the wind. Under water there is no weather, so it never shows in a cutscene.
- **Calm and bright, never bleak** (asked for by Kai on January 1, 2027): only a few thin raindrops, soft lightning, and the colors of the island stay strong.
- **Catch:** the reveal adds an effect for the weather mutation, on top of the one for the rarity.
- The code is `WeatherSky`, `WeatherController` and `FishAuras` in `src/Client/`. The numbers are `Weather`, `WeatherMutations`, `WeatherSky`, `FishAuras` and `WeatherTimer` in `GameConfig`.

### Shops (prototype)

Allison asked for both on December 25, 2026, with screenshots of the sell and gun shops from Snipe For Animals.

**Decided:** both are physical shops. Stepping in opens the panel, and leaving closes it. Players can't sell what they have equipped. The rod shop shows which region each rod is best for.

**Proposed details:**

- After closing a panel with the X, it opens again once the player steps out and back in.
- **Sell shop:** lists the fish in the hotbar and backpack, most valuable first. Players sell one, or everything with Sell all. "Equipped" covers both fish in the pond, which aren't in the list, and the fish in the player's hand, which shows "In hand".
- **Rod shop:** one card per rod with its dice, cheapest first. A new rod is equipped right away.
- **Best for:** the deepest region where the rod's average [luck](#luck) is at least what the region needs at its top. It's worked out from the dice, so it follows any change to them.
- A rod's rarity is only for looks. Every rod has its own model and its own bobber. The bobbers get cooler with every rod, from a plain red and white one to one with wings and a halo, and the same bobber flies and sinks in a cast (asked for by Kai).
- **Rod models:** they come from the [`stud-modeling` skill](../../.claude/skills/stud-modeling/SKILL.md) and are in `ReplicatedStorage.ToolModels.Rods`. `src/Shared/RodModel.luau` makes a rod, and `src/Client/RodMotion.local.luau` turns its reel and moves its glowing parts. The numbers are `RodMotion` and, for the line in a cast, `CastLine` in `GameConfig`.
- The server checks that the player is in the shop. The code is `ShopService` and `ShopController`, and the numbers are `Shops` and `Rods` in `src/Shared/GameConfig.luau`.
- The shops are at the two stalls of the map, and their signs and pads are in `Workspace.Map.Shops`. The invisible `Zone` part is where the panel opens.

### Income and signs (prototype)

This is Allison's design. The numbers are placeholders.

- The money is called doubloons and shows as gold coins.
- Every fish in a pond earns doubloons each second, from the [Fish income and chances](#fish-income-and-chances) table. Its size and mutation multiply that. Its name, rarity, size and doubloons per second float above it.
- Above the middle of each pond: the owner's name, their avatar picture and what the whole pond earns. It's drawn on the screen over the pond, so water, fish and scenery never hide it (asked for by Kai). It hides while fishing and training.
- Two billboards stand at the front of each pond: the fish limit upgrade and the training upgrade. Only the pond's owner can buy, by clicking or tapping the button within 40 studs. It's grey when they don't have enough doubloons, and always at free ponds and the ponds of others (asked for by Allison on December 29, 2026).
- The bottom left of the screen shows the player's depth with an anchor, and their doubloons below it. On touch screens they are at the top left, far from the thumbstick (asked for by Kai). The depth is also the button to [pick a region](#casting-prototype), in `RegionController`. It hides while fishing, but not while training.
- The money is the `Doubloons` attribute on the Player, which only the server changes.

### Teleport buttons (prototype)

Allison asked for these on December 26, 2026. The details are proposed.

- Two buttons at the top center of the screen, up in the bar with Roblox's own buttons (asked for by Kai). On an upright phone they are below it, on the right. **Plot** brings players to the entrance of their own pond, and **Market** to the place between the two stalls. Market is a proposed name: it was called Shop until the [shop for Robux](#shop-and-index-buttons-prototype) got a button with that name.
- They hide while fishing and training. Plot is grey for players without a pond.
- The server moves the player, once per second at most. The code is `TravelService`, `Travel` and `TravelController`, and the numbers are `Travel` in `src/Shared/GameConfig.luau`.

### Shop and Index buttons (prototype)

Allison asked for these on December 27, 2026, from a screenshot of Snipe For Animals.

- They are in the middle of the left side of the screen, one above the other. On small phones they are side by side, so the thumbstick never covers them. They hide while fishing and training.
- **Shop** is red with a shopping cart (asked for by Kai) and will sell things for Robux. There is no shop yet, so the button only says "Soon!".
- **Index** opens the [Creature Index](#creature-index-prototype).
- The code is `MenuController`, and the numbers are `Menu` in `src/Shared/GameConfig.luau`.

### "You can now buy" message (prototype)

Allison asked for this on December 27, 2026, from a screenshot of Snipe For Animals.

- A message slides in at the top when the player can afford a better rod, or their next training upgrade.
- **GET** teleports them. For a rod it's into the rod shop, which opens and scrolls to that rod. For training it's to the training sign in front of their own pond. They still press the buy button there.
- **Proposed details:** it shows for 10 seconds, with a bar that runs out. It only shows the best rod they can afford, and never one that is worse than a rod they own. It comes once, and again only if they spend the money on something else first. It waits while they fish, train or have a big panel open.
- The code is `NoticeController`, and the numbers are `Notices` in `src/Shared/GameConfig.luau`.

### Creature Index (prototype)

Allison asked for an index like the one in Snipe For Animals, on December 25, 2026. The details are proposed.

- The Index button on the left of the screen opens and closes it.
- It shows every kind of fish by region, most common first. It never shows sizes or mutations.
- Fish the player hasn't caught are black shapes named "???". A fish counts as found once it was ever caught, even if it's gone now.
- Each region has a progress bar and a percentage, and there's one bar for everything. Tapping a fish shows it bigger on the right.
- Rarity names and colors can be turned off with `Index.ShowRarity` in `src/Shared/GameConfig.luau`.
- New fish and regions in `GameConfig` show up by themselves.
- Not built: the rewards and the Mystery and Special tabs from Snipe For Animals.

### Sound (prototype)

Allison asked for music and sound effects like the ones in Snipe For Animals, on December 25, 2026. Which sounds we use is **proposed**.

- **Don't copy audio from other games.** Ours comes from Roblox's Creator Store: music from APM, and effects from Pro Sound Effects and Roblox.
- **To swap a sound,** change its `Id` in `src/Shared/Sounds.luau`, which lists every sound, its volume and when it plays. To play one, use `src/Client/Sfx.luau`.
- They were picked by name, description and measured loudness. Nobody has listened to them all yet.
- **Music (Allison's pick):** "Classic Easter" by AXS Music, over and over. It gets quieter while fishing.
- **Throwing:** a whoosh, a boom as the hook shoots off with the reel spinning, a splash with a boom, then another whoosh and bubbles on the way down, and a boom when it stops. An underwater hum plays until the player is back at the surface.
- **Dice:** they rattle until the last one lands. Each one sounds higher than the last, and hits harder with more [luck](#luck).
- **Bite and reveal:** deep pulses while the fish stares, then a lunge, a bite with a boom, and bubbles while it fights. Each of its three pulls has a splash and a boom, louder and deeper every time (Kai asked for a more satisfying catch on December 30, 2026). The reel is off, because Allison is trying it without one. The music stops for this. In the white flash there's only a whoosh as the fish is pulled up. Then the catch lands with a huge hit, a deep blast, a splash, water shooting up, a sparkle and a short, happy tune. It's the loudest moment of a cast, and louder the rarer it is. Epic and up have a bigger tune, a big whoosh and chimes, and Mythic and up also thunder and falling glass. Big and larger fish get a heavy thump as they grow. Coins ring as the money shows, and a splash plays back on the dock. The layers are `Moments` in `src/Shared/Sounds.luau`, and the details are proposed. **Allison's pick:** the original catch tune, after trying a trumpet, a sword and chimes. For the fight, Allison didn't like the first reel, which sounded like a rope, high-pitched reels, thuds that sounded like wood, a buzzing riser or too much suspense.
- **After a catch the sounds fade out softly** (asked for by Kai on January 1, 2027), over 1.4 seconds, instead of stopping at once. The number is `Sounds.LeaveFade`, and `Fade` of one sound sets how it ends by itself.
- **Catch animations:** every movement has its own sound, such as cracks that grow until the glass breaks, a creaking clam, crunching tentacles, rushing water, a growl and roar, and chains.
- **Weather:** rain, wind, thunder that comes later when it's far away, and chimes for falling stars.
- **Training:** the anchor's chain and pulley, a soft sound for every gain, and one when the x2 button shows. Players only hear their own.
- **Menus:** buttons, panels, buying, selling, and a small splash when a fish goes into the pond.
- **Decided:** no walking or jumping sounds. Roblox's own are turned off for everyone, landing too.

### Saving (prototype)

What to save, ProfileStore and the 8 hours are Allison's decisions. The code is `src/Server/PlayerData.luau`, which also explains how to save something new.

| Saved | Notes |
| --- | --- |
| Doubloons | |
| Max depth | Starts at 25 m and goes up by training, to 8,000 m at most |
| Every fish a player owns | Its own ID, type, size, mutation, weather mutation, whether it's in the pond or the bag, and if it can't be sold |
| Fish caught | How many of each type, size name and mutation. The [index](#creature-index-prototype) uses it |
| Pond fish limit | |
| Anchor level | Everyone starts at 1, and 20 is the last |
| Rods owned and equipped | Everyone starts with Dockside |
| Baits owned and equipped | Left over from the old bait shop. Everyone has Worm. The new [bait](#bait) is only for looks and can come from "Fish caught" instead |
| Tutorial | The current step, and if it's finished |
| Last time played | For offline rewards |

- Not saved: hotbar order, and where a fish is in the pond. When a player joins, their placed fish go to random spots in their pond.
- Doubloons per second is worked out from the placed fish, so it stays right when fish values change.
- **Offline rewards:** the pond keeps earning at 1/5 of the normal rate while its owner is away, for 8 hours at most (asked for by Kai on December 27, 2026; it was the full rate). They get it when they join, with a short message if they were away for a minute or more. The rest of the UI hides until they close it (asked for by Kai).
- A catch is saved as the player's from the moment the line is thrown, even if they leave during the cutscene.
- While a save is loading, the player can't fish and the screen shows "..." for depth and doubloons.
- A save is only open in one server at a time. Joining a second server closes the first one.
- The player list shows Depth and Earning.
- Playtests in Studio have their own saves, separate from the real game. They are only kept when "Enable Studio Access to API Services" is on in the experience's settings.

## Making money (proposed)

Ideas for offers, prices and where they show, asked for by Kai on December 30, 2026: [`MONETIZATION.md`](MONETIZATION.md). Nothing in it is agreed yet.

- Sell fixed-price items: rod skins, pen themes, 2x training, extra pen slots, private servers.
- **Don't sell cash for Robux at launch.** Rods change the odds of a random catch, so paid cash could bring casts under Roblox's paid random item rules, which require showing exact odds and restricting some players. Check Roblox's current policy first.
- Never sell a fix for a problem the game created.
- No fake countdowns.

## Open questions

- [ ] Final name. "Fish for Sea Monsters" is very close to two existing games.
- [ ] Are the [luck](#luck) numbers, and the dice and prices of the 15 [rods](#rods), right for eight regions?
- [ ] Is reeling in a quick minigame or just a timer?
- [ ] Can players steal or trade fish?
- [ ] Are the first [sizes and mutations](#sizes-and-mutations-prototype) right? Allison hasn't confirmed them yet.
- [ ] Do we add rebirths?

## First version to build

Build this in small, separate steps, and test each one before starting the next.

The first version was region 1 only, with grey-box art. The images to use for layout and content, not art style, are [`docs/concept_art/map/layout-a.jpg`](../concept_art/map/layout-a.jpg), [`docs/concept_art/screens/fishing.jpg`](../concept_art/screens/fishing.jpg) and [`docs/concept_art/regions/1-sunny-shallows.jpg`](../concept_art/regions/1-sunny-shallows.jpg).

- [ ] Very basic map to prototype on: a part you can fish in and an example pen, with no functionality. It doesn't have to look good.
- [x] Cast, wait, catch (prototype, see [Casting](#casting-prototype))
- [x] Idle training with the x2 button (prototype, see [Training](#training))
- [x] Anchors to buy (prototype, see [Anchors](#anchors))
- [x] Fish: 87 in eight regions (prototype, see [Fish](#fish))
- [x] Rod shop (prototype, see [Shops](#shops-prototype))
- [x] Sell shop (prototype, see [Shops](#shops-prototype))
- [ ] Best catch as bait
- [ ] Pen with six slots and income
- [x] Saving (prototype, see [Saving](#saving-prototype))

Play this with friends before adding more.

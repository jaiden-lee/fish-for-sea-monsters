--!strict
-- Every balance number lives here. All values are placeholders.
-- Colors live in Palette.

local Palette = require(script.Parent.Palette)

export type Region = {
	Name: string,
	StartDepth: number, -- meters
	Water: Color3, -- water color at the top of the region
	LuckNeeded: number, -- the luck that gives the normal chances here. Less makes everything good rarer
}

export type Fish = {
	Name: string,
	Region: number, -- index in Regions
	Rarity: string,
	Pond: PondLook,
}

-- How a fish looks in a pond.
export type PondLook = {
	Scale: number, -- size compared to its model, so small fish can be made chunky
	Sink: number, -- how much of its height is under the water, from 0 to 1
	Motion: "Swim" | "Loiter", -- Swim circles its spot and hops, Loiter sways in place
}

export type Rod = {
	Name: string,
	Rarity: string, -- only for looks, the color of its card in the rod shop
	Price: number, -- doubloons
	Dice: { string }, -- keys in Luck.Dice, in the order they roll
}

export type Mutation = {
	Chance: number, -- from 0 to 1, for every catch at the normal chances
	Income: number, -- times the normal doubloons
	Material: Enum.Material,
	Reflectance: number,
	Transparency: number,
}

local GameConfig = {}

GameConfig.Fishing = {
	-- A perfect throw reaches the player's own Depth, but never deeper than this,
	-- because the shaft ends here until more regions are built.
	MaxDepth = 300, -- meters
	MinDepth = 10, -- meters, reached with the worst throw

	MeterSweepTime = 0.85, -- seconds for the marker to go from bottom to top

	-- Server checks
	MinSecondsBetweenCasts = 4,
	ZoneTolerance = 6, -- studs a player may be outside the green area, to allow for lag

	-- Cutscene timing, in seconds
	FightTime = 0.9, -- how long the black shape shakes on the hook, so players can guess what it is
	FlashTime = 0.08, -- how fast the screen turns white before and after the reveal
	FlashHoldTime = 0.2, -- how long it stays fully white before the reveal
}

-- The throw and the plunge. Zooms are in degrees, and weaker with Reduce Motion, like the shakes.
GameConfig.CastLaunch = {
	WindUpTime = 0.6,
	SwingBack = 85, -- degrees the rod goes behind the player
	SwingForward = 80,
	LeanBack = 16, -- degrees the player leans
	LeanForward = 24,
	WindUpZoom = 16,
	SwingTime = 0.09,

	ReleaseShake = 1.3,
	ReleaseSparks = 30,
	FlightTime = 0.6,
	FlightZoom = 28,
	FlightShake = 0.3,
	ArcHeight = 20, -- studs
	ChaseSpeed = 9, -- how fast the camera catches up with the hook
	HookSize = 1.5, -- the bobber, so it's easy to follow
	TrailTime = 0.3,

	SplashShake = 2,
	SplashSparks = 44,
	DiveTime = 0.28, -- until the screen is white
	ClearTime = 0.35,

	MinPlungeTime = 0.6,
	MaxPlungeTime = 2, -- at the deepest depth
	FullPlungeDepth = 45, -- meters. Shallower casts look less steep
	PlungeZoom = 32,
	BrakeShake = 1.4,
	BrakeBubbles = 34,
	BrakeTime = 0.45,

	Lines = 40, -- speed lines around the hook
	LineInner = 4, -- studs from the hook
	LineOuter = 18,
	LineReach = 45, -- studs in front of the hook and behind it
	LineWidth = 0.14,
	LineLength = 13,
	FullSpeed = 110, -- studs per second for the longest lines
}

-- Luck is all dice of the rod times each other. It shows as one big number.
-- src/Shared/Luck.luau turns it into a much smaller boost, which every chance is multiplied by.
GameConfig.Luck = {
	Dice = {
		Silver = { Min = 1, Max = 6 },
		Gold = { Min = 3, Max = 6 }, -- never rolls badly
	} :: { [string]: { Min: number, Max: number } },

	-- Boost is 1 at the region's LuckNeeded and goes up by this much every time luck doubles.
	-- In region 1, x6 is 2.3, x108 is 4.4 and x1,296 is 6.2.
	BoostPerDoubling = 0.5,

	-- The dice on the screen, in seconds. LuckRoll in src/Client plays them.
	FirstDieTime = 1.1, -- until the first die lands
	TimePerDie = 0.7, -- between dice. Keep it over 0.4, so the screen never flashes 3 times a second
	LastDieExtraTime = 0.45, -- the last of several dice makes players wait
	FinalTime = 1.1, -- how long the finished luck stays
	SkippedFinalTime = 0.5,
	DropTime = 0.4, -- how long a die takes to jump in from below
	DropDelay = 0.08, -- between dice jumping in
	LeaveTime = 0.25,
	FaceTime = 0.06, -- how long a rolling die shows one number
	CountTime = 0.25, -- how long the luck number climbs after a die lands
	PopSize = 0.35, -- how much a die and the number grow when it lands
	RollTilt = 12, -- degrees a rolling die tips to each side
	RollTiltSpeed = 16,
	TenseTime = 0.35, -- a die swells and shakes harder for this long before it lands
	FullStrengthLuck = 1296, -- effects are strongest from this luck on
	RainbowLuck = 200, -- the finished number turns rainbow from here on
}

-- The scene around the dice: a dark fish circles the hook, and comes closer with every die.
-- Effects take a strength from 0 to 1, which grows with luck. "Per strength" is added on top.
GameConfig.LuckScene = {
	-- Camera and screen
	EnterTime = 0.7, -- the black bars slide in before the dice appear
	FieldOfView = 58,
	StareFieldOfView = 48,
	CameraDistance = 24, -- studs from the hook
	CloseCameraDistance = 20, -- when the last die has landed
	Darkness = 0.1,
	WhiteFadeTime = 0.45, -- how long a flash takes to clear

	-- The circling fish. "Far" is before the first die lands and "near" after the last.
	RiseTime = 1.6, -- it comes up from below
	RiseFrom = -34, -- studs under the hook
	FarWidth = 21, -- studs to each side of the hook
	NearWidth = 9, -- plus half the fish
	FarBack = 20, -- studs behind the hook
	NearBack = 7, -- plus half the fish
	CircleDepth = 4,
	CircleSpeed = 1, -- radians per second
	DartSpeed = 3.2, -- extra right after a die lands
	WiggleAngle = 9, -- degrees
	WiggleSpeed = 7,

	-- Every time a die lands
	Hit = { Shake = 0.25, ShakePerStrength = 0.8, Zoom = 3, ZoomPerStrength = 7, White = 0.08, WhitePerStrength = 0.2, Bubbles = 6, BubblesPerStrength = 14, Wave = 8, WavePerStrength = 16 },

	-- The end: it stares at the hook, backs off and lunges
	StareTime = 0.8,
	StareDistance = 9, -- studs between its mouth and the hook
	WindUpTime = 0.28,
	WindUpDistance = 4,
	LungeTime = 0.16,
	Bite = { Shake = 1.8, Zoom = 14, White = 0.9, Bubbles = 34, Wave = 34 },

	ReducedMotion = 0.25, -- shake, zoom and flashes are this much weaker with Roblox's Reduce Motion setting
}

-- The end of a cast: the catch hangs still in the water it came from, and the camera circles it.
GameConfig.CatchReveal = {
	ClearTime = 0.6, -- seconds the flash takes to fade
	GrowTime = 0.6, -- a big fish starts at its normal size and grows to its real one
	StartAngle = 35, -- degrees from its nose
	TurnSpeed = 22, -- degrees per second
	CameraHeight = 0.18, -- a share of the distance
	Distance = { Base = 6, PerStud = 1.15, Max = 36 }, -- PerStud is for every stud of its longest side
	FieldOfView = { Min = 42, Max = 78 },
	ViewPerHeight = 1.35, -- higher makes tall fish smaller on the screen
	ViewPerLength = 0.8, -- the same for long fish
	StartDistance = 1.5, -- the camera starts this many times as far away
	ArriveTime = 0.9,
	RaysSize = 2.6, -- times the camera distance
	RaysSpeed = 14, -- degrees per second
	Sparkles = 18,
	LineDelay = 0.14, -- seconds between the lines of text
	ContinueDelay = 0.35, -- before a click counts, so a tap that was meant for the dice doesn't close it
}

-- What the rod shop sells, cheapest first. The region each one is best for comes from its dice.
-- Saves use the key, so don't rename it.
GameConfig.Rods = {
	Twig = { Name = "Twig", Rarity = "Common", Price = 0, Dice = { "Silver" } },
	Reef = { Name = "Reef", Rarity = "Rare", Price = 50e3, Dice = { "Gold", "Silver", "Silver" } },
	Leviathan = { Name = "Leviathan", Rarity = "Mythic", Price = 5e6, Dice = { "Gold", "Gold", "Gold", "Gold" } },
} :: { [string]: Rod }

-- The normal chance of each rarity, before the boost. Rolled from top to bottom,
-- and skipped when the region has no fish of that rarity. If nothing hits, it's Common.
GameConfig.CatchChance = {
	RarestFirst = {
		{ Rarity = "Mythic", Chance = 0.001 },
		{ Rarity = "Legendary", Chance = 0.004 },
		{ Rarity = "Epic", Chance = 0.02 },
		{ Rarity = "Rare", Chance = 0.08 },
		{ Rarity = "Uncommon", Chance = 0.25 },
	},
}

-- Standing at the training spot raises Depth by itself.
GameConfig.Training = {
	DepthPerGain = 1, -- meters for every anchor level. The starter anchor is level 1
	GainEvery = 1, -- seconds

	-- The x2 button that pops up while training.
	Boost = {
		Multiplier = 2,
		LastsFor = 5, -- seconds of faster training after a tap
		StaysFor = 4, -- seconds the button waits for a tap
		MinGap = 3, -- seconds without a button, picked at random between these two
		MaxGap = 7,
	},

	-- Server checks
	MinSecondsBetweenStarts = 0.5,
	ZoneTolerance = 6, -- studs a player may be outside the training spot, to allow for lag

	-- One round of the anchor, in seconds. A boost plays it faster by its Multiplier.
	DropTime = 1.8,
	DeepTime = 0.5,
	PullTime = 3.6,
	TopTime = 0.35,

	Travel = 54, -- studs the anchor goes down. It's out of sight after about 7
	PullSlowdown = 1.4, -- how much the pull slows down near the top. 1 is a steady speed
	PullLength = 6, -- studs of rope for one pull with both hands. Travel must be a multiple of it
	CameraSpeed = 6,
	CameraDip = 7, -- degrees the camera tilts down into the hole while the anchor is deep
	CameraLean = 3, -- studs it moves closer at the same time
	GainFloatTime = 0.9, -- seconds a "+1" floats up
}

GameConfig.Backpack = {
	HotbarSlots = 10, -- slot 1 is always the rod
	MinSecondsBetweenActions = 0.05,
	HeldSize = 3.5, -- studs, the longest side of a size 1 fish in a player's hand
	DragDistance = 8, -- pixels to move before a press becomes a drag
	TouchHoldTime = 0.2, -- seconds a finger rests on a scrolling list before it drags
	WidthPerScreenHeight = 0.71, -- width of the full hotbar, compared to the screen height
	MinTouchSlot = 44, -- pixels, so slots are easy to tap
	TouchControlsWidth = 270, -- pixels kept free for the thumbstick and jump button
}

GameConfig.Pond = {
	PlaceReach = 15, -- studs outside the pond where its owner can still place fish
	EdgeMargin = 6, -- studs a fish keeps from the fence
	OwnerSignHeight = 17, -- studs from the water to the middle of the owner display
	OwnerSignSide = 12, -- studs to the right of the entrance, so the buttons at the top don't cover it
	MarkerTransparency = 0.25, -- of the circle that shows where a fish will go

	-- Server checks
	MinSecondsBetweenActions = 0.2,
	LagTolerance = 6, -- studs a player may be too far away

	-- Movement. Every fish stays around its own spot.
	SwimRadius = 4, -- studs
	SwimSpeed = 0.7, -- radians per second around the spot
	HopEvery = 7, -- seconds
	HopTime = 0.9,
	HopHeight = 4,
	LoiterRadius = 0.8,
	LoiterTurn = 18, -- degrees to each side
	BobHeight = 0.25,
	DropTime = 0.5, -- how long a placed fish takes to fall in
	DropHeight = 12,
}

-- The signs in front of each pond. Every purchase gives one more, and the next one
-- costs PriceGrowth times as much. Without a Max it never ends.
GameConfig.Upgrades = {
	FishLimit = { FirstPrice = 500, PriceGrowth = 2.5, Max = 20 }, -- fish slots in the pond
	Training = { FirstPrice = 250, PriceGrowth = 2 } :: { FirstPrice: number, PriceGrowth: number, Max: number? }, -- anchor levels

	-- Server checks
	Reach = 40, -- studs from the sign
	MinSecondsBetweenActions = 0.2,
}

-- Every fish gets a size from Min to Max. A size 3 fish earns 3 times as much.
GameConfig.FishSize = {
	Min = 1,
	Max = 10,
	Rareness = 15, -- higher makes big fish rarer. The boost lowers it
	ModelGrowth = 0.25, -- 1 makes the model as many times bigger as its size, 0 not at all

	-- Smallest first. Saves count catches by these names, so don't rename them.
	-- With these numbers: 86%, 7%, 3%, 3% and 1% of catches at the normal chances.
	Names = {
		{ Name = "Normal", From = 1 },
		{ Name = "Big", From = 2 },
		{ Name = "Huge", From = 4 },
		{ Name = "Giant", From = 6 },
		{ Name = "Colossal", From = 8.5 },
	},
}

-- What a fish can turn out as, on top of its kind and size. Fish without one are "None".
-- To add one, add it here and its color in Palette. Saves use the key, so don't rename it.
GameConfig.Mutations = {
	Gold = { Chance = 0.02, Income = 2, Material = Enum.Material.Metal, Reflectance = 0.15, Transparency = 0 },
	Frozen = { Chance = 0.005, Income = 3, Material = Enum.Material.Ice, Reflectance = 0, Transparency = 0.35 },
	Rainbow = { Chance = 0.001, Income = 5, Material = Enum.Material.SmoothPlastic, Reflectance = 0, Transparency = 0 },
} :: { [string]: Mutation }

-- How the colors of a Rainbow fish move.
GameConfig.Rainbow = {
	CycleTime = 4, -- seconds for one part to go through every color
	Step = 0.09, -- how different two parts next to each other are, from 0 to 1
	Saturation = 0.6,
	UpdateEvery = 0.07, -- seconds
}

-- What a new player starts with. Bait never does anything, it's only for looks.
GameConfig.NewPlayer = {
	Doubloons = 0,
	MaxDepth = 25, -- meters, raised by training
	PondFishLimit = 6,
	AnchorLevel = 1,
	Rod = "Twig",
	Bait = "Worm",
}

-- A pond keeps earning while its owner is away.
GameConfig.Offline = {
	MaxSeconds = 8 * 60 * 60,
	MinSecondsToShow = 60, -- a shorter time away still pays, but without the message
}

-- Doubloons per second for a fish in a pond. Each region deeper earns more.
GameConfig.Income = {
	ByRarity = { Common = 1, Uncommon = 3, Rare = 8, Epic = 25, Legendary = 90, Mythic = 400 } :: { [string]: number },
	RegionMultiplier = 3, -- with 10, a weak rod earned the most in the deepest region
}

-- The depth and doubloons on the screen.
GameConfig.Stats = {
	FullSizeScreenHeight = 800, -- pixels, smaller screens get smaller text
	MinScale = 0.6,
	TouchBottom = 0.5, -- how far down the screen it ends on touch screens, above the thumbstick
}

-- The sell shop and the rod shop. Each is a model in Workspace.Map.Shops.
GameConfig.Shops = {
	SellSeconds = 60, -- a fish sells for this many seconds of its income

	-- Server checks
	MinSecondsBetweenActions = 0.1,
	ZoneTolerance = 6, -- studs a player may be outside the shop, to allow for lag
}

-- The buttons at the top of the screen that bring players to their pond and to the shops.
GameConfig.Travel = {
	MinSecondsBetween = 1, -- checked on the server
	LoadTime = 3, -- seconds to wait at most for the map around the new place
	ArriveTime = 1, -- seconds the camera waits at most for the player to be there
	ArriveDistance = 10, -- studs from the place that count as being there
	FullSizeScreenHeight = 800, -- pixels, smaller screens get smaller buttons
	MinScale = 0.6,
}

-- The My Creatures panel.
GameConfig.Creatures = {
	FullSizeScreenHeight = 800, -- pixels, smaller screens get a smaller panel
	MinScale = 0.6,
	MinTouchScale = 0.88, -- so the buttons are at least 44 pixels tall
	MaxHeight = 640, -- pixels at full size
	ScreenMargin = 12, -- pixels
	NarrowScreenWidth = 1100, -- pixels, narrower screens don't fit this and the backpack
	SlideTime = 0.25, -- seconds
	HiddenGap = 6, -- pixels past the edge of the screen when closed, to hide the outline
}

-- The Creature Index.
GameConfig.Index = {
	ShowRarity = true, -- false hides the rarity names and colors
}

-- Top to bottom. Each region uses the layer with the same number in
-- Workspace.Map.FishingHole.Shaft. The depths are squeezed so that one
-- hardcoded cast can reach all three. The real depths are in GAME_DESIGN.md.
GameConfig.Regions = {
	{ Name = "Sunny Shallows", StartDepth = 0, Water = Palette.Water.SunnyShallows, LuckNeeded = 1 },
	{ Name = "Kelp Tangle", StartDepth = 100, Water = Palette.Water.KelpTangle, LuckNeeded = 10 },
	{ Name = "Wreck Graveyard", StartDepth = 200, Water = Palette.Water.WreckGraveyard, LuckNeeded = 100 },
} :: { Region }

GameConfig.DeepestWater = Palette.Water.WreckBottom -- color at the bottom of the last region

-- Each key matches a model in ReplicatedStorage.FishModels.
GameConfig.Fish = {
	Minnow = {
		Name = "Minnow", Region = 1, Rarity = "Common",
		Pond = { Scale = 1.7, Sink = 0.2, Motion = "Swim" },
	},
	BabySerpent = {
		Name = "Baby Serpent", Region = 1, Rarity = "Mythic",
		Pond = { Scale = 1, Sink = 0.2, Motion = "Loiter" },
	},
	KelpGuppy = {
		Name = "Kelp Guppy", Region = 2, Rarity = "Common",
		Pond = { Scale = 1.6, Sink = 0.2, Motion = "Swim" },
	},
	ReefShark = {
		Name = "Reef Shark", Region = 2, Rarity = "Epic",
		Pond = { Scale = 1, Sink = 0.2, Motion = "Loiter" },
	},
	BlueTuna = {
		Name = "Blue Tuna", Region = 3, Rarity = "Common",
		Pond = { Scale = 1.2, Sink = 0.2, Motion = "Swim" },
	},
	CaptainKraken = {
		Name = "Captain Kraken", Region = 3, Rarity = "Mythic",
		Pond = { Scale = 1, Sink = 0.1, Motion = "Loiter" },
	},
} :: { [string]: Fish }

GameConfig.RarityColors = Palette.Rarity

-- The parts of the Beacon Falls map that move. Studs, seconds and degrees.
GameConfig.MapMotion = {
	ShowDistance = 500, -- from the middle of the hole to the camera. Nothing moves farther away
	SmallDistance = 240, -- from the camera. Flowers, floats, foam and the water in pens stop moving farther away
	SmoothDistance = 130, -- from the camera. Plants, floats and foam move every frame up to here, and every second frame farther away
	Wind = { Length = 130, Mix = 0.12 }, -- a gust rolls over the island in waves this long. Mix makes plants differ a little
	Palm = { Sway = 3.5, Time = 4.5 },
	Flowers = { Sway = 6, Time = 3.2 },
	Float = { Rise = 0.25, Time = 3.2 },
	Foam = { Rise = 0.35, Time = 0.9 },
	River = { Speed = 6 }, -- the slabs of both rivers and waterfalls
	Water = { Rise = 0.4, RiseTime = 5, Bend = 1.5, BendTime = 9, WaveLength = 70 }, -- flowing, but calm on purpose
	FarSea = { -- the still water that runs to the horizon. All but the last two are for a map of scale 1
		InnerRadius = 289, -- it starts between these two, under the edge of SeaWater, which has a radius of 320
		OuterRadius = 314,
		Reach = 1428, -- how far the studs go. More than 1462 is too big for one part
		Depth = 0.43, -- below the surface, so the waves of SeaWater never dip under it
		Rings = { Count = 3, InnerRadius = 214, Drop = 0.2 }, -- plain water behind and below the studs, all the way to the horizon. Each ring is 3.2 times as wide as the last and a little lower
		RingDepth = 5.2, -- below the surface, right under SeaFloor
		Tile = 72, -- the size of the stud picture, the same as STUDS_PER_TILE in water_kit.py
		Transparency = 0.1, -- of the stud picture
		FarFoam = 0.06, -- how much white is in the plain water
		ShowDistance = 440, -- studs from the middle of the hole to the camera. The old test map is farther away
		CheckTime = 0.25,
	},
	Beam = { TurnTime = 14 },
	Camera = { Radius = 0.4, EaseOut = 6 }, -- keeps the camera out of rocks. A higher EaseOut moves it back faster
	School = { Radius = 27, Height = -1.2, LapTime = 34, FleeAt = 24, FleeBy = 11, Wiggle = 14, WiggleTime = 0.7 },
	Shadow = { First = 2, Every = 50, CrossTime = 11, Reach = 44, FadeAt = 0.15, Swing = 2.6, SwingTime = 2.4, SwingLength = 38 }, -- it swims in an S-curve, and the tail swings most
}

-- What moves in the underwater layers, Workspace.Map.FishingLayers. Only for looks. Times are in seconds.
-- Studs are for the first layer. Deeper ones are built bigger, so there they are multiplied by the Scale of the layer.
GameConfig.LayerMotion = {
	Near = 60, -- studs above or below a layer where it already moves
	Sway = { Angle = 4, Reach = 2.5, Time = 6 }, -- plants. Reach is the farthest the end of a tall one moves
	Float = { Rise = 1.2, Side = 0.5, Time = 7 }, -- jellyfish, islands, smoke and embers
	Fish = { Long = 11, Wide = 4, Rise = 1, LapTime = 26 }, -- each school swims in a long loop
	Ray = { Side = 3, Time = 14 },
	Pulse = { Dim = 0.35, Time = 5 }, -- glowing things get this much darker and brighter again
	SpinTime = 60, -- one turn of the planet's ring
	Blink = { Every = 9, Time = 1.1, Move = Vector3.new(0, -19, 12) }, -- the giant's eyelid closes and opens
}

return GameConfig

--!strict
-- Every balance number lives here. All values are placeholders.
-- Colors live in Palette.

local Palette = require(script.Parent.Palette)

export type RegionLight = {
	Colors: { Shade: Color3, Fog: Color3, Tint: Color3, Sun: Color3, Lamp: Color3 },
	Sun: number, -- brightness of the sun
	FogStart: number, -- studs from the camera
	FogEnd: number,
	Saturation: number,
	Contrast: number,
	Bloom: number, -- how much glowing things shine
	Lamp: number, -- brightness of the light on the hook and the fish. 0 is off
	FishOutline: number, -- transparency of the outline of the dark fish. 1 is none
}

export type Region = {
	Name: string,
	Layer: string, -- its model in Workspace.Map.FishingLayers
	StartDepth: number, -- meters
	Room: number, -- studs around the fishing line without scenery
	Water: Color3, -- water color at the top of the region
	LuckNeeded: number, -- the luck that gives the normal chances here. Less makes everything good rarer
	TrainingNeeded: number, -- training to get from its top to its bottom, see Anchors
}

export type Fish = {
	Name: string,
	Region: number?, -- index in Regions. Without one it's caught at every depth
	Rarity: string,
	Chance: number?, -- its own normal chance, instead of the one of its rarity
	Income: number?, -- its own doubloons per second, instead of the ones of its rarity and region
	Pond: PondLook,
}

-- How a fish looks in a pond.
export type PondLook = {
	Longest: number?, -- studs, its own length instead of the one from PondSize
	Sink: number, -- how much of its height is under the water, from 0 to 1
	Motion: "Swim" | "Loiter", -- Swim circles its spot and hops, Loiter sways in place
}

export type Rod = {
	Name: string,
	Rarity: string, -- only for looks, the color of its card in the rod shop
	Price: number, -- doubloons
	Dice: { string }, -- keys in Luck.Dice, in the order they roll
}

-- How one piece of a rod moves. Without Swing it keeps turning.
export type RodMove = {
	Axis: Vector3, -- what it turns around
	Speed: number, -- turns a second, or swings a second
	Swing: number?, -- degrees to each side
	Bob: number?, -- studs up and down
}

export type RodGlow = {
	Speed: number, -- times a second
	Dim: number, -- how much darker it gets, from 0 to 1
	Late: number?, -- how much later each next glowing piece is, from 0 to 1, so the light travels
	Flicker: boolean?, -- uneven, like a flame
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
	-- A perfect throw reaches the player's own Depth, but never deeper than this, the bottom of the last region.
	MaxDepth = 8000, -- meters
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
	FlightTime = 0.6,
	FlightZoom = 28,
	FlightShake = 0.3,
	ArcHeight = 20, -- studs
	ChaseSpeed = 9, -- how fast the camera catches up with the hook
	HookSize = 1.5, -- the bobber, so it's easy to follow
	HookRestSize = 1.2, -- after it stops, for the dice
	TrailTime = 0.3,

	SplashShake = 2,
	DiveTime = 0.5, -- until the screen is white
	ClearTime = 0.35,

	-- The hook falls through every region on the way. Seconds are MinPlungeTime + PlungeTimePerRegion for each one.
	MinPlungeTime = 0.6,
	PlungeTimePerRegion = 0.6,
	PlungeSlowdown = 1.6, -- how much it slows down on the way. 1 is a steady speed
	FullPlungeDepth = 45, -- studs. Shorter ones look less steep
	PlungeZoom = 32,
	BrakeShake = 1.4,
	BrakeAmount = 2, -- times the normal bubbles
	BrakeTime = 0.45,

	Lines = 40, -- speed lines around the hook
	LineInner = 4, -- studs from the hook
	LineOuter = 18,
	LineGap = 3.5, -- lines closer to the camera than this don't show. At twice as far they are at full strength
	LineReach = 45, -- studs in front of the hook and behind it
	LineWidth = 0.24,
	LineLength = 13,
	FullSpeed = 110, -- studs per second for the longest lines
}

-- The fishing line in a cast, and the bobber on it. A bow is how far the middle of the line is from straight, as a share
-- of its length. With Reduce Motion it swings less and settles without bouncing.
GameConfig.CastLine = {
	Segments = 40, -- straight pieces it's drawn with
	Bounce = 2.2, -- times per second it swings back and forth
	Damping = 0.38, -- 0 never settles, 1 doesn't bounce
	Lag = 0.8, -- how much the middle stays behind when the line moves. 0 is nothing, 1 is everything
	MaxBow = 0.3,

	HangLength = 3, -- studs between the rod and the hook before the throw
	HangBow = 0.08,
	HangLag = 0.7, -- how much the hook stays behind when the rod moves
	HangSwing = 2.2, -- studs it can swing to the side. Less than HangLength
	FlyBow = 0.13, -- up, while the hook flies
	WaterSag = 0.05, -- down, when the hook is in the water
	DeepBow = 0.015, -- to the side, under water
	DeepSway = 1.2, -- how fast it sways there

	FloatScale = 1.4, -- how big the bobber is next to HookSize
	FloatTurnSpeed = 12, -- how fast it turns after the line
	FloatSway = 9, -- degrees it rocks under water
	FloatSpin = 0.1, -- turns a second under water, so you see all its sides

	-- The bobber dips and pops up once before it sinks. ExtraDiveTime comes on top of DiveTime in CastLaunch.
	ExtraDiveTime = 0.35,
	BobTime = 0.4, -- seconds
	DipDepth = 1.3, -- studs
	PopHeight = 0.8,

	-- Turns of the reel per second. Below 0 is backwards, which lets the line out.
	ReelWindUp = -0.6,
	ReelOut = -9,
	ReelIn = 10,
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
	Hit = { Shake = 0.25, ShakePerStrength = 0.8, Zoom = 3, ZoomPerStrength = 7, White = 0.08, WhitePerStrength = 0.2, Bubbles = 0.4, BubblesPerStrength = 0.9, Effect = 0.7, EffectPerStrength = 1.1 },

	-- The end: it stares at the hook, backs off and lunges
	StareTime = 0.8,
	StareDistance = 9, -- studs between its mouth and the hook
	WindUpTime = 0.28,
	WindUpDistance = 4,
	LungeTime = 0.16,
	Bite = { Shake = 1.8, Zoom = 14, White = 0.55 },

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
	EffectDelay = 0.2, -- the burst of its rarity waits until the flash is nearly gone
	EffectPerStud = 0.1, -- how big that burst is, for every stud of the fish's longest side
	Shine = { Rare = "ShineSoft", Epic = "ShineSoft", Legendary = "ShineStrong", Mythic = "ShineStrong", Secret = "ShineStrong", Forgotten = "ShineStrong" } :: { [string]: string }, -- stays around the fish
	PullsWater = { Legendary = true, Mythic = true, Secret = true, Forgotten = true } :: { [string]: boolean }, -- while it fights
	LineDelay = 0.14, -- seconds between the lines of text
	ContinueDelay = 0.35, -- before a click counts, so a tap that was meant for the dice doesn't close it
}

-- The animation between the white flash and the reveal, for Epic and rarer. The animations and their timing are in
-- src/Client/CatchShow.luau. One unit there is a tenth of the fish.
GameConfig.CatchShow = {
	Speed = 1.15, -- how fast all of them play
	-- Time bends around every hit: it slows down right before it, rushes through it and settles.
	SlowTo = 0.6, -- how much slower at the slowest moment, as a share
	SlowTime = 0.17, -- how wide that dip is
	RushBy = 0.5, -- how much faster right after
	RushTime = 0.22,
	SlowestSpeed = 0.25,
	LongestFrame = 0.05, -- seconds. After a stutter it goes on from where it was, instead of jumping ahead
	ClearTime = 0.5, -- seconds the first flash takes to fade
	WhiteTime = 0.24, -- how fast the screen turns white at the end, while the animation keeps moving
	HoldTime = 0.04, -- and how long it stays white
	StayTime = 1.8, -- how long the things around the catch stay
	GoTime = 1.4, -- and how long they take to go away
	SkipAfter = 1, -- a tap skips it from this second on, so a tap that was meant for the dice doesn't
	CameraUnits = 20, -- from the camera to the fish
	VoidHeight = 3000, -- studs above the sea. Secret and Forgotten play in an empty place up there, however deep the cast is
	VoidRoom = 340, -- studs the camera may be away there
	VoidSize = 160, -- times 10 studs is how wide that place is
	VoidSun = 1.4,
}

-- What the rod shop sells, cheapest first. The region each one is best for comes from its dice.
-- Saves use the key, so don't rename it.
GameConfig.Rods = {
	Dockside = { Name = "Dockside", Rarity = "Common", Price = 0, Dice = { "Silver" } },
	Surge = { Name = "Surge", Rarity = "Common", Price = 250, Dice = { "Gold" } },
	Eclipse = { Name = "Eclipse", Rarity = "Uncommon", Price = 750, Dice = { "Silver", "Silver" } },
	Canopy = { Name = "Canopy", Rarity = "Uncommon", Price = 2e3, Dice = { "Gold", "Silver" } },
	Driftglass = { Name = "Driftglass", Rarity = "Uncommon", Price = 6e3, Dice = { "Gold", "Gold" } },
	Salvage = { Name = "Salvage", Rarity = "Rare", Price = 18e3, Dice = { "Silver", "Silver", "Silver" } },
	Regalia = { Name = "Regalia", Rarity = "Rare", Price = 50e3, Dice = { "Gold", "Silver", "Silver" } },
	Afterglow = { Name = "Afterglow", Rarity = "Rare", Price = 125e3, Dice = { "Gold", "Gold", "Silver" } },
	Moonrise = { Name = "Moonrise", Rarity = "Epic", Price = 320e3, Dice = { "Gold", "Gold", "Gold" } },
	Pressure = { Name = "Pressure", Rarity = "Epic", Price = 800e3, Dice = { "Gold", "Silver", "Silver", "Silver" } },
	Rift = { Name = "Rift", Rarity = "Epic", Price = 2e6, Dice = { "Gold", "Gold", "Silver", "Silver" } },
	Foundry = { Name = "Foundry", Rarity = "Legendary", Price = 5e6, Dice = { "Gold", "Gold", "Gold", "Gold" } },
	Supernova = { Name = "Supernova", Rarity = "Legendary", Price = 17.5e6, Dice = { "Gold", "Gold", "Silver", "Silver", "Silver" } },
	EventHorizon = { Name = "Event Horizon", Rarity = "Mythic", Price = 60e6, Dice = { "Gold", "Gold", "Gold", "Gold", "Gold" } },
	FirstLight = { Name = "First Light", Rarity = "Mythic", Price = 200e6, Dice = { "Gold", "Gold", "Gold", "Gold", "Gold", "Gold" } },
} :: { [string]: Rod }

-- How rods move, only for looks. RodMotion in src/Client plays it. The names of the pieces come from Blender.
GameConfig.RodMotion = {
	LazySpeed = 0.12, -- turns a second of the reel while the rod is only held
	SpeedChange = 6, -- how fast the reel reaches another speed. Higher is faster
	BobSpeed = 0.4, -- times a second
	MaxDistance = 120, -- studs from the camera. Rods farther away stand still
	Moves = {
		Pressure = { Needle = { Axis = Vector3.xAxis, Speed = 0.3, Swing = 55 } },
		EventHorizon = { Ring1 = { Axis = Vector3.yAxis, Speed = 0.3 }, Ring2 = { Axis = Vector3.yAxis, Speed = -0.22 } },
		FirstLight = {
			Crystal = { Axis = Vector3.yAxis, Speed = 0.2, Bob = 0.07 },
			Halo1 = { Axis = Vector3.yAxis, Speed = 0.15 },
			Halo2 = { Axis = Vector3.yAxis, Speed = -0.15 },
		},
	} :: { [string]: { [string]: RodMove } },
	-- The turning pieces of a bobber, the same for all rods. See bobbers.py in the stud-modeling skill.
	BobberMoves = {
		Spin1 = { Axis = Vector3.yAxis, Speed = 0.35 },
		Spin2 = { Axis = Vector3.yAxis, Speed = -0.25 },
	} :: { [string]: RodMove },
	Glow = {
		Eclipse = { Speed = 0.25, Dim = 0.25 },
		Afterglow = { Speed = 0.6, Dim = 0.5, Late = 0.35 },
		Moonrise = { Speed = 0.3, Dim = 0.4 },
		Pressure = { Speed = 0.3, Dim = 0.2 },
		Rift = { Speed = 1.6, Dim = 0.55, Flicker = true },
		Foundry = { Speed = 0.9, Dim = 0.35, Flicker = true },
		EventHorizon = { Speed = 0.4, Dim = 0.35, Late = 0.2 },
		FirstLight = { Speed = 0.35, Dim = 0.2, Late = 0.3 },
	} :: { [string]: RodGlow },
}

-- The normal chance of each rarity, before the boost. Rolled from top to bottom,
-- and skipped when the region has no fish of that rarity. If nothing hits, it's Common.
-- Fish with their own Chance are rolled before all of these.
GameConfig.CatchChance = {
	RarestFirst = {
		{ Rarity = "Secret", Chance = 0.0001 },
		{ Rarity = "Mythic", Chance = 0.001 },
		{ Rarity = "Legendary", Chance = 0.004 },
		{ Rarity = "Epic", Chance = 0.02 },
		{ Rarity = "Rare", Chance = 0.08 },
		{ Rarity = "Uncommon", Chance = 0.25 },
	},
}

-- Standing at the training spot raises Depth by itself.
GameConfig.Training = {
	GainEvery = 3, -- seconds

	-- The x2 button that pops up while training.
	Boost = {
		Multiplier = 2,
		LastsFor = 6, -- seconds of faster training after a tap. A multiple of GainEvery, so every tap doubles as many gains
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

	-- How the anchor stations move
	RopeWidth = { 0.34, 0.5 }, -- studs, for the first and the last anchor
	RopeBeads = 1.5, -- how much thicker every second piece of rope is for the last anchor. 1 is a plain rope
	DrumTurn = 0.45, -- radians the drum turns for every stud of rope, and the wheel at the tip
	WheelTurn = 0.7,
	Sway = 4, -- degrees the anchor swings
	SwaySpeed = 1.6,
	GlowSpeed = 2.2, -- the glowing parts get darker and lighter
	GlowDim = 0.3, -- how much darker, from 0 to 1
	IdleDistance = 200, -- studs from the camera. Stations nobody uses stand still when they're farther away
	NewScale = 0.7, -- size of the effect when a new station shows
	SwapTime = 0.3, -- seconds the old station stays after that
}

-- Every anchor in order. Gain is the training it gives every GainEvery seconds. How much training a region
-- needs is TrainingNeeded in Regions. That grows faster than Gain, so every region takes longer than the last.
-- Saves use the position in this list, so only add new ones at the end.
-- Each has a model with its name, without spaces, in ReplicatedStorage.AnchorStations, and colors in Palette.Stations.
GameConfig.Anchors = {
	{ Name = "Dockside", Gain = 1, Price = 0 },
	{ Name = "Bamboo", Gain = 2, Price = 250 },
	{ Name = "Lifeguard", Gain = 3, Price = 700 },
	{ Name = "Marina", Gain = 5, Price = 2000 },
	{ Name = "Canopy", Gain = 8, Price = 6000 },
	{ Name = "Driftglass", Gain = 13, Price = 16e3 },
	{ Name = "Salvage", Gain = 20, Price = 45e3 },
	{ Name = "Regalia", Gain = 32, Price = 120e3 },
	{ Name = "Afterglow", Gain = 50, Price = 350e3 },
	{ Name = "Moonrise", Gain = 80, Price = 1e6 },
	{ Name = "Pressure", Gain = 130, Price = 2.7e6 },
	{ Name = "Rift", Gain = 200, Price = 7.5e6 },
	{ Name = "Foundry", Gain = 320, Price = 20e6 },
	{ Name = "Glacier", Gain = 500, Price = 60e6 },
	{ Name = "Tempest", Gain = 800, Price = 160e6 },
	{ Name = "Magma", Gain = 1300, Price = 450e6 },
	{ Name = "Supernova", Gain = 2000, Price = 1.3e9 },
	{ Name = "Void", Gain = 3200, Price = 3.5e9 },
	{ Name = "Event Horizon", Gain = 5000, Price = 10e9 },
	{ Name = "First Light", Gain = 8000, Price = 28e9 },
} :: { { Name: string, Gain: number, Price: number } }

GameConfig.Backpack = {
	HotbarSlots = 10, -- slot 1 is always the rod
	MinSecondsBetweenActions = 0.05,
	HeldSize = 3.5, -- studs, the longest side of a fish in a player's hand, if it's HeldFrom studs long in a pond
	HeldFrom = 8,
	HeldGrowth = 0.5, -- how much bigger fish grow in the hand too. 0 is not at all, 1 is just as much
	HeldRise = 0.2, -- how far the middle of the fish is above the hand, as a share of its height
	HeldForward = 0.1, -- and in front of it, as a share of its length
	DragDistance = 8, -- pixels to move before a press becomes a drag
	TouchHoldTime = 0.2, -- seconds a finger rests on a scrolling list before it drags
	WidthPerScreenHeight = 0.9, -- width of the full hotbar, compared to the screen height
	MinTouchSlot = 54, -- pixels, so slots are easy to tap
	TouchControlsWidth = 230, -- pixels kept free for the thumbstick and jump button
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

-- The signs in front of each pond. The training sign sells Anchors.
GameConfig.Upgrades = {
	FishLimit = { FirstPrice = 500, PriceGrowth = 2.5, Max = 20 }, -- fish slots in the pond. Every next one costs PriceGrowth times as much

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

-- How long a normal sized fish is in a pond, in studs. Rarer and deeper is bigger.
GameConfig.PondSize = {
	ByRarity = { Common = 8, Uncommon = 9, Rare = 10.5, Epic = 12, Legendary = 14, Mythic = 16, Secret = 18 } :: { [string]: number },
	RegionGrowth = 1.08, -- times bigger for every region deeper
	Max = 60, -- also for the biggest sizes. A pond is 84 studs wide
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
	Rod = "Dockside",
	Bait = "Worm",
}

-- A pond keeps earning while its owner is away.
GameConfig.Offline = {
	MaxSeconds = 8 * 60 * 60,
	MinSecondsToShow = 60, -- a shorter time away still pays, but without the message
}

-- Doubloons per second for a fish in a pond. Each region deeper earns more.
GameConfig.Income = {
	ByRarity = { Common = 1, Uncommon = 3, Rare = 8, Epic = 25, Legendary = 90, Mythic = 400, Secret = 2500 } :: { [string]: number },
	RegionMultiplier = 3, -- with 10, a weak rod earned the most in the deepest region
}

-- The depth and doubloons on the screen.
GameConfig.Stats = {
	FullSizeScreenHeight = 800, -- pixels, smaller screens get smaller text
	MinScale = 0.6,
	TouchTop = 0.02, -- how far down the screen it starts on touch screens, far from the thumbstick
}

-- The Shop and Index buttons on the left of the screen.
GameConfig.Menu = {
	FullSizeScreenHeight = 800, -- pixels, smaller screens get smaller buttons
	MinScale = 0.6,
	Middle = 0.5, -- how far down the screen their middle is
	TouchMiddle = 0.46, -- higher on touch screens, to stay away from the thumbstick
	SoonTime = 1.5, -- seconds the Shop button says "Soon!", until there is a shop
}

-- The message at the top when a better rod or the next training upgrade can be bought.
GameConfig.Notices = {
	ShowTime = 10, -- seconds
	FirstDelay = 4, -- seconds after joining
	Gap = 1, -- seconds between two messages
	SlideTime = 0.3,
	FullSizeScreenHeight = 800, -- pixels, smaller screens get a smaller message
	MinScale = 0.7,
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
	SignDistance = 9, -- studs in front of the training sign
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

-- Top to bottom. Every region has a layer with its own scenery in Workspace.Map.FishingLayers.
GameConfig.Regions = {
	{ Name = "Coral Reef", Layer = "1_CoralReef", StartDepth = 0, Room = 40, Water = Palette.Water.CoralReef, LuckNeeded = 1, TrainingNeeded = 60 },
	{ Name = "Kelp Forest", Layer = "2_KelpForest", StartDepth = 50, Room = 42, Water = Palette.Water.KelpForest, LuckNeeded = 3, TrainingNeeded = 200 },
	{ Name = "Sunken City", Layer = "3_SunkenCity", StartDepth = 150, Room = 46, Water = Palette.Water.SunkenCity, LuckNeeded = 9, TrainingNeeded = 1000 },
	{ Name = "Midnight Zone", Layer = "4_MidnightZone", StartDepth = 400, Room = 50, Water = Palette.Water.MidnightZone, LuckNeeded = 27, TrainingNeeded = 7000 },
	{ Name = "The Abyss", Layer = "5_TheAbyss", StartDepth = 800, Room = 56, Water = Palette.Water.TheAbyss, LuckNeeded = 81, TrainingNeeded = 50e3 },
	{ Name = "Volcanic Trench", Layer = "6_VolcanicTrench", StartDepth = 1500, Room = 64, Water = Palette.Water.VolcanicTrench, LuckNeeded = 243, TrainingNeeded = 300e3 },
	{ Name = "The Void", Layer = "7_TheVoid", StartDepth = 3000, Room = 72, Water = Palette.Water.TheVoid, LuckNeeded = 729, TrainingNeeded = 1.6e6 },
	{ Name = "Unknown", Layer = "8_Unknown", StartDepth = 5000, Room = 84, Water = Palette.Water.Unknown, LuckNeeded = 2187, TrainingNeeded = 9e6 },
} :: { Region }

-- The light and mood of each region, in the same order as Regions. Only for looks.
-- Keep the fog lighter than Palette.Ink, or nobody sees the dark fish that circles the hook.
GameConfig.RegionLights = {
	{ Colors = Palette.WaterLight.CoralReef, Sun = 2.4, FogStart = 60, FogEnd = 420, Saturation = 0.2, Contrast = 0.05, Bloom = 0.35, Lamp = 0, FishOutline = 1 },
	{ Colors = Palette.WaterLight.KelpForest, Sun = 2, FogStart = 30, FogEnd = 300, Saturation = 0.12, Contrast = 0.08, Bloom = 0.45, Lamp = 0, FishOutline = 1 },
	{ Colors = Palette.WaterLight.SunkenCity, Sun = 0.9, FogStart = 40, FogEnd = 330, Saturation = 0.08, Contrast = 0.1, Bloom = 0.7, Lamp = 1.6, FishOutline = 1 },
	{ Colors = Palette.WaterLight.MidnightZone, Sun = 0.4, FogStart = 40, FogEnd = 420, Saturation = 0.12, Contrast = 0.05, Bloom = 1, Lamp = 1.4, FishOutline = 0.6 },
	{ Colors = Palette.WaterLight.TheAbyss, Sun = 0.3, FogStart = 40, FogEnd = 420, Saturation = -0.05, Contrast = 0.06, Bloom = 1, Lamp = 1.4, FishOutline = 0.45 },
	{ Colors = Palette.WaterLight.VolcanicTrench, Sun = 0.4, FogStart = 50, FogEnd = 480, Saturation = 0.05, Contrast = 0.04, Bloom = 1, Lamp = 1.4, FishOutline = 1 },
	{ Colors = Palette.WaterLight.TheVoid, Sun = 0.4, FogStart = 80, FogEnd = 900, Saturation = 0, Contrast = 0.06, Bloom = 0.9, Lamp = 1.3, FishOutline = 0.25 },
	{ Colors = Palette.WaterLight.Unknown, Sun = 0.3, FogStart = 60, FogEnd = 620, Saturation = 0, Contrast = 0.04, Bloom = 1.1, Lamp = 1.4, FishOutline = 0.6 },
} :: { RegionLight }

-- One region's light fades into the next over this share of its depth, on both sides of the border.
GameConfig.RegionLightFade = 0.15

-- Effects that are far away show less. In studs from the camera, for an effect with a Scale of 1.
-- The effects themselves are in src/Shared/Effects.luau.
GameConfig.Vfx = {
	LessFrom = 60, -- without the Extra layers
	HideFrom = 150, -- not at all
	MaxThrown = 80, -- thrown models at once, such as drops and stars. New ones are left out above that
	PondFishStuds = 4, -- a pond fish this long makes a splash with a Scale of 1
}

-- How a cast fits in a layer. Deeper layers and their fish are bigger, so there the hook, camera
-- distances and effects are multiplied by the region's Room / NormalRoom.
GameConfig.LayerView = {
	NormalRoom = 40, -- all other numbers of the cutscene are made for this much room
	EndMargin = 26, -- studs the hook stays away from the top and bottom of a layer
	LoadTime = 6, -- seconds to wait for a layer to load
	FocusTime = 180, -- seconds the server keeps it loaded at most
}

-- Each key matches a model in ReplicatedStorage.FishModels. Saves use it, so don't rename it.
GameConfig.Fish = {
	-- Coral Reef
	Pip = { Name = "Pip", Region = 1, Rarity = "Common", Pond = { Sink = 0.2, Motion = "Swim" } },
	Button = { Name = "Button", Region = 1, Rarity = "Common", Pond = { Sink = 0.2, Motion = "Swim" } },
	PeachSnap = { Name = "Peach Snap", Region = 1, Rarity = "Uncommon", Pond = { Sink = 0.2, Motion = "Swim" } },
	Skipper = { Name = "Skipper", Region = 1, Rarity = "Uncommon", Pond = { Sink = 0.2, Motion = "Swim" } },
	Coconut = { Name = "Coconut", Region = 1, Rarity = "Rare", Pond = { Sink = 0.2, Motion = "Loiter" } },
	PomPom = { Name = "Pom Pom", Region = 1, Rarity = "Rare", Pond = { Sink = 0.2, Motion = "Loiter" } },
	Fanfare = { Name = "Fanfare", Region = 1, Rarity = "Epic", Pond = { Sink = 0.2, Motion = "Loiter" } },
	LimePop = { Name = "Lime Pop", Region = 1, Rarity = "Legendary", Pond = { Sink = 0.2, Motion = "Loiter" } },
	Sundae = { Name = "Sundae", Region = 1, Rarity = "Mythic", Pond = { Sink = 0.2, Motion = "Loiter" } },

	-- Kelp Forest
	Bluebell = { Name = "Bluebell", Region = 2, Rarity = "Common", Pond = { Sink = 0.2, Motion = "Swim" } },
	Ribbon = { Name = "Ribbon", Region = 2, Rarity = "Common", Pond = { Sink = 0.2, Motion = "Swim" } },
	Pickle = { Name = "Pickle", Region = 2, Rarity = "Uncommon", Pond = { Sink = 0.2, Motion = "Swim" } },
	Flicker = { Name = "Flicker", Region = 2, Rarity = "Uncommon", Pond = { Sink = 0.2, Motion = "Swim" } },
	Kite = { Name = "Kite", Region = 2, Rarity = "Rare", Pond = { Sink = 0.2, Motion = "Loiter" } },
	Tangle = { Name = "Tangle", Region = 2, Rarity = "Rare", Pond = { Sink = 0.2, Motion = "Loiter" } },
	Whisker = { Name = "Whisker", Region = 2, Rarity = "Epic", Pond = { Sink = 0.2, Motion = "Loiter" } },
	Scissor = { Name = "Scissor", Region = 2, Rarity = "Legendary", Pond = { Sink = 0.2, Motion = "Loiter" } },
	Sawgrass = { Name = "Sawgrass", Region = 2, Rarity = "Mythic", Pond = { Sink = 0.2, Motion = "Loiter" } },

	-- Sunken City
	Gilt = { Name = "Gilt", Region = 3, Rarity = "Common", Pond = { Sink = 0.2, Motion = "Swim" } },
	Compass = { Name = "Compass", Region = 3, Rarity = "Common", Pond = { Sink = 0.2, Motion = "Swim" } },
	UrchinKing = { Name = "Urchin King", Region = 3, Rarity = "Uncommon", Pond = { Sink = 0.2, Motion = "Swim" } },
	Lockpick = { Name = "Lockpick", Region = 3, Rarity = "Uncommon", Pond = { Sink = 0.2, Motion = "Swim" } },
	Relic = { Name = "Relic", Region = 3, Rarity = "Rare", Pond = { Sink = 0.2, Motion = "Loiter" } },
	Cathedral = { Name = "Cathedral", Region = 3, Rarity = "Rare", Pond = { Sink = 0.2, Motion = "Loiter" } },
	Gargoyle = { Name = "Gargoyle", Region = 3, Rarity = "Epic", Pond = { Sink = 0.2, Motion = "Loiter" } },
	Chariot = { Name = "Chariot", Region = 3, Rarity = "Legendary", Pond = { Sink = 0.2, Motion = "Loiter" } },
	Vaultkeeper = { Name = "Vaultkeeper", Region = 3, Rarity = "Mythic", Pond = { Sink = 0.2, Motion = "Loiter" } },

	-- Midnight Zone
	Dome = { Name = "Dome", Region = 4, Rarity = "Common", Pond = { Sink = 0.2, Motion = "Swim" } },
	SugarMoon = { Name = "Sugar Moon", Region = 4, Rarity = "Common", Pond = { Sink = 0.2, Motion = "Swim" } },
	Velvet = { Name = "Velvet", Region = 4, Rarity = "Uncommon", Pond = { Sink = 0.2, Motion = "Swim" } },
	Strobe = { Name = "Strobe", Region = 4, Rarity = "Uncommon", Pond = { Sink = 0.2, Motion = "Swim" } },
	Chandelier = { Name = "Chandelier", Region = 4, Rarity = "Rare", Pond = { Sink = 0.2, Motion = "Loiter" } },
	Shroud = { Name = "Shroud", Region = 4, Rarity = "Rare", Pond = { Sink = 0.2, Motion = "Loiter" } },
	Lanternjaw = { Name = "Lanternjaw", Region = 4, Rarity = "Epic", Pond = { Sink = 0.2, Motion = "Loiter" } },
	NightNurse = { Name = "Night Nurse", Region = 4, Rarity = "Legendary", Pond = { Sink = 0.2, Motion = "Loiter" } },
	ThimbleKraken = { Name = "Thimble Kraken", Region = 4, Rarity = "Mythic", Pond = { Sink = 0.2, Motion = "Loiter" } },

	-- The Abyss
	Pillbox = { Name = "Pillbox", Region = 5, Rarity = "Common", Pond = { Sink = 0.2, Motion = "Swim" } },
	Lance = { Name = "Lance", Region = 5, Rarity = "Common", Pond = { Sink = 0.2, Motion = "Swim" } },
	Rustwalker = { Name = "Rustwalker", Region = 5, Rarity = "Uncommon", Pond = { Sink = 0.2, Motion = "Swim" } },
	Chisel = { Name = "Chisel", Region = 5, Rarity = "Uncommon", Pond = { Sink = 0.2, Motion = "Swim" } },
	Harpsong = { Name = "Harpsong", Region = 5, Rarity = "Rare", Pond = { Sink = 0.2, Motion = "Loiter" } },
	Sickle = { Name = "Sickle", Region = 5, Rarity = "Rare", Pond = { Sink = 0.2, Motion = "Loiter" } },
	Ripper = { Name = "Ripper", Region = 5, Rarity = "Epic", Pond = { Sink = 0.2, Motion = "Loiter" } },
	Undertow = { Name = "Undertow", Region = 5, Rarity = "Legendary", Pond = { Sink = 0.2, Motion = "Loiter" } },
	WidowKraken = { Name = "Widow Kraken", Region = 5, Rarity = "Mythic", Pond = { Sink = 0.2, Motion = "Loiter" } },

	-- Volcanic Trench
	Matchstick = { Name = "Matchstick", Region = 6, Rarity = "Common", Pond = { Sink = 0.2, Motion = "Swim" } },
	Bellows = { Name = "Bellows", Region = 6, Rarity = "Common", Pond = { Sink = 0.2, Motion = "Swim" } },
	Kiln = { Name = "Kiln", Region = 6, Rarity = "Uncommon", Pond = { Sink = 0.2, Motion = "Swim" } },
	Boiler = { Name = "Boiler", Region = 6, Rarity = "Uncommon", Pond = { Sink = 0.2, Motion = "Swim" } },
	Tongs = { Name = "Tongs", Region = 6, Rarity = "Rare", Pond = { Sink = 0.2, Motion = "Loiter" } },
	Cinderback = { Name = "Cinderback", Region = 6, Rarity = "Rare", Pond = { Sink = 0.2, Motion = "Loiter" } },
	Furnace = { Name = "Furnace", Region = 6, Rarity = "Epic", Pond = { Sink = 0.2, Motion = "Loiter" } },
	BrassMakara = { Name = "Brass Makara", Region = 6, Rarity = "Legendary", Pond = { Sink = 0.2, Motion = "Loiter" } },
	PyreDrake = { Name = "Pyre Drake", Region = 6, Rarity = "Mythic", Pond = { Sink = 0.2, Motion = "Loiter" } },

	-- The Void
	Glitch = { Name = "Glitch", Region = 7, Rarity = "Common", Pond = { Sink = 0.2, Motion = "Swim" } },
	Parasol = { Name = "Parasol", Region = 7, Rarity = "Common", Pond = { Sink = 0.2, Motion = "Swim" } },
	Monolith = { Name = "Monolith", Region = 7, Rarity = "Uncommon", Pond = { Sink = 0.2, Motion = "Swim" } },
	Veilwing = { Name = "Veilwing", Region = 7, Rarity = "Uncommon", Pond = { Sink = 0.2, Motion = "Swim" } },
	Hollow = { Name = "Hollow", Region = 7, Rarity = "Rare", Pond = { Sink = 0.2, Motion = "Loiter" } },
	StarChain = { Name = "Star Chain", Region = 7, Rarity = "Rare", Pond = { Sink = 0.2, Motion = "Loiter" } },
	Charybdis = { Name = "Charybdis", Region = 7, Rarity = "Epic", Pond = { Sink = 0.2, Motion = "Loiter" } },
	EclipseKraken = { Name = "Eclipse Kraken", Region = 7, Rarity = "Legendary", Pond = { Sink = 0.2, Motion = "Loiter" } },
	GlassWyrm = { Name = "Glass Wyrm", Region = 7, Rarity = "Mythic", Pond = { Sink = 0.2, Motion = "Loiter" } },

	-- Unknown
	Tollkeeper = { Name = "Tollkeeper", Region = 8, Rarity = "Common", Pond = { Sink = 0.2, Motion = "Swim" } },
	BoneChoir = { Name = "Bone Choir", Region = 8, Rarity = "Common", Pond = { Sink = 0.2, Motion = "Swim" } },
	Cataclysm = { Name = "Cataclysm", Region = 8, Rarity = "Uncommon", Pond = { Sink = 0.2, Motion = "Swim" } },
	Scylla = { Name = "Scylla", Region = 8, Rarity = "Uncommon", Pond = { Sink = 0.2, Motion = "Swim" } },
	Worldcoil = { Name = "Worldcoil", Region = 8, Rarity = "Rare", Pond = { Sink = 0.2, Motion = "Loiter" } },
	IslandKraken = { Name = "Island Kraken", Region = 8, Rarity = "Rare", Pond = { Sink = 0.2, Motion = "Loiter" } },
	TheDeepOne = { Name = "The Deep One", Region = 8, Rarity = "Epic", Pond = { Sink = 0.2, Motion = "Loiter" } },
	TideEmperor = { Name = "Tide Emperor", Region = 8, Rarity = "Legendary", Pond = { Sink = 0.2, Motion = "Loiter" } },
	Endless = { Name = "Endless", Region = 8, Rarity = "Mythic", Pond = { Sink = 0.2, Motion = "Loiter" } },

	-- Secret. Those in one region share its chance.
	ReefRoyal = { Name = "Reef Royal", Region = 1, Rarity = "Secret", Pond = { Sink = 0.2, Motion = "Loiter" } },
	PaperTiger = { Name = "Paper Tiger", Region = 1, Rarity = "Secret", Pond = { Sink = 0.2, Motion = "Loiter" } },
	Mossback = { Name = "Mossback", Region = 2, Rarity = "Secret", Pond = { Sink = 0.2, Motion = "Loiter" } },
	Hitchhiker = { Name = "Hitchhiker", Region = 2, Rarity = "Secret", Pond = { Sink = 0.2, Motion = "Loiter" } },
	Locksmith = { Name = "Locksmith", Region = 3, Rarity = "Secret", Pond = { Sink = 0.2, Motion = "Loiter" } },
	Jackpot = { Name = "Jackpot", Region = 3, Rarity = "Secret", Pond = { Sink = 0.2, Motion = "Loiter" } },
	Blackout = { Name = "Blackout", Region = 4, Rarity = "Secret", Pond = { Sink = 0.2, Motion = "Loiter" } },
	Wreckbite = { Name = "Wreckbite", Region = 5, Rarity = "Secret", Pond = { Sink = 0.2, Motion = "Loiter" } },
	Sunforge = { Name = "Sunforge", Region = 6, Rarity = "Secret", Pond = { Sink = 0.2, Motion = "Loiter" } },
	Starjaw = { Name = "Starjaw", Region = 7, Rarity = "Secret", Pond = { Sink = 0.2, Motion = "Loiter" } },
	TheFerryman = { Name = "The Ferryman", Region = 8, Rarity = "Secret", Pond = { Sink = 0.2, Motion = "Loiter" } },
	FalseHook = { Name = "False Hook", Region = 8, Rarity = "Secret", Pond = { Sink = 0.2, Motion = "Loiter" } },

	-- Forgotten. They live at every depth, so they have their own chance and income.
	KrillLion = { Name = "Krill Lion", Rarity = "Forgotten", Chance = 1 / 250e3, Income = 10e6, Pond = { Longest = 22, Sink = 0.2, Motion = "Loiter" } },
	TheFirstTide = { Name = "The First Tide", Rarity = "Forgotten", Chance = 1 / 500e3, Income = 20e6, Pond = { Longest = 36, Sink = 0.2, Motion = "Loiter" } },
	LastCast = { Name = "Last Cast", Rarity = "Forgotten", Chance = 1 / 1e6, Income = 50e6, Pond = { Longest = 42, Sink = 0.2, Motion = "Loiter" } },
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

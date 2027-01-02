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
	LuckNeeded: number, -- the luck that gives the normal chances at its top. Less makes everything good rarer
	TrainingNeeded: number, -- training to get from its top to its bottom, see Anchors
	Rarities: { string }, -- its six rarities, from step 1, the most common, to step 6. Chances, income and size in the pond go by step
}

export type Fish = {
	Name: string,
	Region: number?, -- index in Regions. Without one it's caught at every depth
	Rarity: string,
	Chance: number?, -- its own normal chance, before the choice between the rarities
	Income: number?, -- its own doubloons per second, instead of the ones of its rarity and region
	Pond: PondLook,
}

-- How a fish looks in a pond.
export type PondLook = {
	Longest: number?, -- studs, its own length instead of the one from PondSize
	Sink: number, -- how much of its height is under the water, from 0 to 1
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

-- One of several things a fish can turn out as.
export type Chance = {
	Weight: number, -- how likely it is at the normal chances, next to 1 for none of them
	Growth: number, -- how fast luck raises that. See CatchChance
}

export type SizeStep = Chance & {
	Name: string,
	From: number, -- the smallest and biggest number with this name
	To: number,
}

export type Mutation = Chance & {
	Income: number, -- times the normal doubloons
	Material: Enum.Material,
	Reflectance: number,
	Transparency: number,
	Twinkle: number?, -- small sparkles around it each second
	Weather: string?, -- key in Weather.Kinds. It only comes while that weather is there
}

export type WeatherMutation = Chance & {
	Income: number, -- times the normal doubloons
}

export type WeatherKind = {
	Name: string,
	Mutation: string, -- key in WeatherMutations
}

local GameConfig = {}

GameConfig.Fishing = {
	-- A perfect throw reaches the player's own Depth, but never deeper than this, the bottom of the last region.
	MaxDepth = 8000, -- meters
	MinDepth = 10, -- meters, reached with the worst throw

	MeterSweepTime = 0.85, -- seconds for the marker to go from bottom to top

	-- Server checks
	MinSecondsBetweenCasts = 6,
	ZoneTolerance = 6, -- studs a player may be outside the green area, to allow for lag

	-- Cutscene timing, in seconds
	FightTime = 1.3, -- how long the black shape fights on the hook, so players can guess what it is
	Tugs = { 0.45, 0.8, 1.1 }, -- when it pulls, in seconds. Each pull is stronger than the last
	TugShake = 0.8, -- of the last pull
	FightZoom = 0.85, -- how far the camera closes in by the end, as a share of the view
	FlashTime = 0.08, -- how fast the screen turns white before and after the reveal
	FlashHoldTime = 0.3, -- how long it stays fully white and quiet before the reveal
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
-- src/Shared/Luck.luau turns it into power, which decides every chance.
GameConfig.Luck = {
	Dice = {
		Silver = { Min = 1, Max = 6 },
		Gold = { Min = 3, Max = 6 }, -- never rolls badly
	} :: { [string]: { Min: number, Max: number } },

	-- Power is luck / LuckNeeded of the region, times this at the very bottom of the region and less above that.
	-- So a region gets better all the way down, and the top of the next one is a lot harder again.
	BottomMultiplier = 3,
	WeakPower = 0.7, -- softens power below 1, so a weak rod in deep water isn't completely hopeless. 1 is not at all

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
	-- How hard the catch hits: how loud, and how much the camera shakes
	Impact = { Common = 0.92, Uncommon = 0.96, Rare = 1, Epic = 1.15, Legendary = 1.25, Mythic = 1.35, Ascended = 1.38, Divine = 1.42, Celestial = 1.45, Eternal = 1.48, Secret = 1.5, Forgotten = 1.5 } :: { [string]: number },
	ImpactShake = 1.6,
	ImpactZoom = 12, -- degrees
	MusicBack = 2.5, -- seconds until the music returns
	EffectDelay = 0.2, -- the burst of its rarity waits until the flash is nearly gone
	EffectPerStud = 0.1, -- how big that burst is, for every stud of the fish's longest side
	Shine = { Rare = "ShineSoft", Epic = "ShineSoft", Legendary = "ShineStrong", Mythic = "ShineStrong", Ascended = "ShineStrong", Divine = "ShineStrong", Celestial = "ShineStrong", Eternal = "ShineStrong", Secret = "ShineStrong", Forgotten = "ShineStrong" } :: { [string]: string }, -- stays around the fish
	PullsWater = { Legendary = true, Mythic = true, Ascended = true, Divine = true, Celestial = true, Eternal = true, Secret = true, Forgotten = true } :: { [string]: boolean }, -- while it fights
	LineDelay = 0.14, -- seconds between the lines of text
	LongestShare = 0.8, -- of the room around the fishing line. A bigger fish shows smaller, or the camera would be inside it
	ContinueDelay = 0.35, -- before a click counts, so a tap that was meant for the dice doesn't close it
}

-- The animation between the white flash and the reveal, for Epic and rarer. The animations and their timing are in
-- src/Client/CatchShow.luau. One unit there is a tenth of the fish.
GameConfig.CatchShow = {
	Speed = 1.15, -- how fast all of them play
	StepSpeed = { 1.6, 1.3 }, -- times as fast for the two most common rarities of a region, because deep down those have one in every cast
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
	Surge = { Name = "Surge", Rarity = "Common", Price = 400, Dice = { "Gold" } },
	Eclipse = { Name = "Eclipse", Rarity = "Uncommon", Price = 4e3, Dice = { "Silver", "Silver" } },
	Canopy = { Name = "Canopy", Rarity = "Uncommon", Price = 25e3, Dice = { "Gold", "Silver" } },
	Driftglass = { Name = "Driftglass", Rarity = "Uncommon", Price = 110e3, Dice = { "Gold", "Gold" } },
	Salvage = { Name = "Salvage", Rarity = "Rare", Price = 400e3, Dice = { "Silver", "Silver", "Silver" } },
	Regalia = { Name = "Regalia", Rarity = "Rare", Price = 1.5e6, Dice = { "Gold", "Silver", "Silver" } },
	Afterglow = { Name = "Afterglow", Rarity = "Rare", Price = 5e6, Dice = { "Gold", "Gold", "Silver" } },
	Moonrise = { Name = "Moonrise", Rarity = "Epic", Price = 17e6, Dice = { "Gold", "Gold", "Gold" } },
	Pressure = { Name = "Pressure", Rarity = "Epic", Price = 60e6, Dice = { "Gold", "Silver", "Silver", "Silver" } },
	Rift = { Name = "Rift", Rarity = "Epic", Price = 200e6, Dice = { "Gold", "Gold", "Silver", "Silver" } },
	Foundry = { Name = "Foundry", Rarity = "Legendary", Price = 650e6, Dice = { "Gold", "Gold", "Gold", "Gold" } },
	Supernova = { Name = "Supernova", Rarity = "Legendary", Price = 2.2e9, Dice = { "Gold", "Gold", "Silver", "Silver", "Silver" } },
	EventHorizon = { Name = "Event Horizon", Rarity = "Mythic", Price = 8e9, Dice = { "Gold", "Gold", "Gold", "Gold", "Gold" } },
	FirstLight = { Name = "First Light", Rarity = "Mythic", Price = 28e9, Dice = { "Gold", "Gold", "Gold", "Gold", "Gold", "Gold" } },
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

-- What a cast catches. Power comes from the luck and the depth, see Luck. It's 1 at the normal chances.
GameConfig.CatchChance = {
	-- The steps of a region, from its most common rarity to its rarest. Region.Rarities says which rarity each one is.
	-- Every step has Weight * power ^ Growth, and its chance is its share of all of them together.
	-- A high Growth means that luck and depth change it a lot.
	BySteps = {
		{ Weight = 1, Growth = 0 },
		{ Weight = 0.35, Growth = 0.35 },
		{ Weight = 0.09, Growth = 0.5 },
		{ Weight = 0.017, Growth = 0.65 },
		{ Weight = 0.003, Growth = 0.8 },
		{ Weight = 0.0005, Growth = 1.15 },
	} :: { Chance },

	-- Rolled before those. Luck hardly helps a Secret, so it stays very rare in every region and with every rod.
	Secret = 1 / 15e3, -- all Secrets of a region together. The Forgotten ones have their own Chance in Fish
	RarestGrowth = 0.2, -- for power above 1. Below 1 it's 1, so a Secret is never more likely than the rarest step

	-- The Forgotten ones get likelier all the way down, with every rod. What the region needs doesn't count for them.
	-- Their Chance in Fish is at the very top, with NormalLuck. Keep them rarer than a Secret, also with the first rod in the last region.
	Forgotten = {
		NormalLuck = 200,
		LuckGrowth = 0.45,
		DeepestBoost = 5, -- times as likely at the very bottom as at the very top. Every region adds the same share
	},
}

-- Standing at the training spot raises Depth by itself.
GameConfig.Training = {
	GainEvery = 3, -- seconds

	-- The x2 button that pops up while training.
	Boost = {
		Multiplier = 2, -- how many times as often gains come. They stay the same size
		LastsFor = 6, -- seconds of faster training after a tap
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
	IdleDistance = 120, -- studs from the camera. Stations nobody uses stand still when they're farther away
	IdleEvery = 1 / 30, -- seconds between moves of a station nobody uses
	NewScale = 0.7, -- size of the effect when a new station shows
	SwapTime = 0.3, -- seconds the old station stays after that
}

-- The glowing ring and the floating "Train" at the player's own training spot, so they see that they can use it.
GameConfig.SpotMarker = {
	RingWidth = 5.4, -- studs. The pad is 8.4 x 6
	RingHeight = 0.3,
	RingPulse = 0.05, -- how much it grows and shrinks
	WaveTime = 1.8, -- seconds the second ring takes to rise and fade
	WaveHeight = 2.2, -- studs
	LabelHeight = 9, -- studs over the pad, to the middle of the label
	LabelNearest = 30, -- studs. Closer than this it doesn't get bigger on the screen
	LabelFarthest = 75, -- studs. Farther than this it doesn't get smaller
	BobHeight = 0.35, -- studs
	BobSpeed = 2.4, -- radians per second
}

-- Every anchor in order. Gain is the training it gives every GainEvery seconds. How much training a region
-- needs is TrainingNeeded in Regions. That grows faster than Gain, so every region takes longer than the last.
-- Saves use the position in this list, so only add new ones at the end.
-- Each has a model with its name, without spaces, in ReplicatedStorage.AnchorStations, and colors in Palette.Stations.
GameConfig.Anchors = {
	{ Name = "Dockside", Gain = 1, Price = 0 },
	{ Name = "Bamboo", Gain = 2, Price = 150 },
	{ Name = "Lifeguard", Gain = 3, Price = 1800 },
	{ Name = "Marina", Gain = 5, Price = 9000 },
	{ Name = "Canopy", Gain = 8, Price = 40e3 },
	{ Name = "Driftglass", Gain = 13, Price = 140e3 },
	{ Name = "Salvage", Gain = 20, Price = 430e3 },
	{ Name = "Regalia", Gain = 32, Price = 1.3e6 },
	{ Name = "Afterglow", Gain = 50, Price = 3.3e6 },
	{ Name = "Moonrise", Gain = 80, Price = 8e6 },
	{ Name = "Pressure", Gain = 130, Price = 22e6 },
	{ Name = "Rift", Gain = 200, Price = 65e6 },
	{ Name = "Foundry", Gain = 320, Price = 180e6 },
	{ Name = "Glacier", Gain = 500, Price = 400e6 },
	{ Name = "Tempest", Gain = 800, Price = 850e6 },
	{ Name = "Magma", Gain = 1300, Price = 2e9 },
	{ Name = "Supernova", Gain = 2000, Price = 4e9 },
	{ Name = "Void", Gain = 3200, Price = 8e9 },
	{ Name = "Event Horizon", Gain = 5000, Price = 15e9 },
	{ Name = "First Light", Gain = 8000, Price = 28e9 },
} :: { { Name: string, Gain: number, Price: number } }

GameConfig.Backpack = {
	HotbarSlots = 10, -- slot 1 is always the rod
	MinSecondsBetweenActions = 0.05,
	HeldOverhead = 12, -- studs. A fish at least this long in a pond is just as big over the player's head, held up with both arms
	HeldSize = 3.5, -- studs, the longest side of a smaller fish, in the hand, if it's HeldFrom studs long in a pond
	HeldFrom = 8,
	HeldGrowth = 0.5, -- how much bigger fish grow in the hand too. 0 is not at all, 1 is just as much
	HeldGap = 0.15, -- studs between a player's head and the fish over it
	HeldRise = 0.2, -- in the hand: how far the middle of the fish is above the hand, as a share of its height
	HeldForward = 0.1, -- and in front of it, as a share of its length
	HeldLabelGap = 0.3, -- studs between the fish in a hand and the text over it
	DragDistance = 8, -- pixels to move before a press becomes a drag
	TouchHoldTime = 0.2, -- seconds a finger rests on a scrolling list before it drags
	WidthPerScreenHeight = 0.9, -- width of the full hotbar, compared to the screen height
	MinTouchSlot = 54, -- pixels, so slots are easy to tap
	TouchControlsWidth = 230, -- pixels kept free for the thumbstick and jump button
}

GameConfig.Pond = {
	PlaceReach = 15, -- studs outside the pond where its owner can still place fish
	EdgeMargin = 6, -- studs a fish keeps from the fence
	OwnerSignHeight = 21, -- studs from the water to the middle of the owner display, which floats over the middle of the pond
	OwnerSignScale = 2.2, -- times its size in StarterGui
	OwnerSignNearest = 70, -- studs. Closer than this it doesn't get bigger on the screen
	OwnerSignFarthest = 150, -- studs. Farther than this it doesn't get smaller
	OffScreenX = 0.22, -- where a sign goes when its place is out of view, as a share of the screen from the middle
	OffScreenY = 0.6,
	WarningTime = 1.6, -- seconds that "Not your plot!" shows
	MarkerTransparency = 0.25, -- of the circle that shows where a fish will go

	-- Server checks
	MinSecondsBetweenActions = 0.2,
	LagTolerance = 6, -- studs a player may be too far away

	-- Movement. Every fish swims in a circle around its own spot, and bigger ones in a wider circle.
	SwimRadius = 4, -- studs, the smallest circle
	SwimRadiusPerLength = 0.35, -- times the length of the fish
	SwimSpeed = 3.5, -- studs per second
	SwimMargin = 2, -- studs between a swimming fish and the fence
	BobHeight = 0.25,
	DropTime = 0.5, -- how long a placed fish takes to fall in
	DropHeight = 12,
}

-- The signs in front of each pond. The training sign sells Anchors.
GameConfig.Upgrades = {
	FishLimit = { FirstPrice = 1500, PriceGrowth = 3.3, Max = 20 }, -- fish slots in the pond. Every next one costs PriceGrowth times as much

	-- Server checks
	Reach = 40, -- studs from the sign
	MinSecondsBetweenActions = 0.2,
}

-- Every fish gets a size, which is a number. A size 3 fish earns 3 times as much.
-- Its size, its mutation and its weather mutation are rolled apart, so any of them can come together.
GameConfig.FishSize = {
	Min = 1,
	ModelGrowth = 0.36, -- 1 makes the model as many times bigger as its size, 0 not at all. Size 100 is 5.2 times as big

	-- Smallest first. The first name is the normal one, and the others are each a lot rarer than the last.
	-- Saves count catches by these names, so don't rename them. "Giant" is an old one.
	Names = {
		{ Name = "Normal", From = 1, To = 1.9, Weight = 1, Growth = 0 },
		{ Name = "Big", From = 2.5, To = 4, Weight = 0.09, Growth = 0.16 },
		{ Name = "Huge", From = 6, To = 9, Weight = 0.017, Growth = 0.22 },
		{ Name = "Gigantic", From = 16, To = 26, Weight = 0.003, Growth = 0.28 },
		{ Name = "Colossal", From = 50, To = 100, Weight = 0.0005, Growth = 0.34 },
	} :: { SizeStep },
}

-- How long a normal sized fish is in a pond, in studs. Rarer and deeper is bigger.
GameConfig.PondSize = {
	BySteps = { 8, 9, 10.5, 12, 14, 16 }, -- from the most common rarity of a region to its rarest
	Secret = 18,
	RegionGrowth = 1.08, -- times bigger for every region deeper
	Max = 60, -- also for the biggest sizes. A pond is 84 studs wide
}

-- What a fish can turn out as, on top of its kind and size. Fish without one are "None".
-- To add one, add it here and its color in Palette. Saves use the key, so don't rename it.
GameConfig.Mutations = {
	Gold = { Weight = 0.02, Growth = 0.45, Income = 2, Material = Enum.Material.Metal, Reflectance = 0.15, Transparency = 0 },
	Frozen = { Weight = 0.12, Growth = 0.15, Income = 3, Material = Enum.Material.Ice, Reflectance = 0, Transparency = 0.35, Weather = "Snow" },
	Jade = { Weight = 0.003, Growth = 0.54, Income = 4, Material = Enum.Material.SmoothPlastic, Reflectance = 0, Transparency = 0, Twinkle = 2 },
	Ruby = { Weight = 0.0012, Growth = 0.57, Income = 6, Material = Enum.Material.SmoothPlastic, Reflectance = 0, Transparency = 0, Twinkle = 3 },
	Diamond = { Weight = 0.0004, Growth = 0.6, Income = 12, Material = Enum.Material.SmoothPlastic, Reflectance = 0, Transparency = 0, Twinkle = 6 },
	Rainbow = { Weight = 0.00015, Growth = 0.62, Income = 20, Material = Enum.Material.SmoothPlastic, Reflectance = 0, Transparency = 0 },
} :: { [string]: Mutation }

-- What a fish can get on top of all that, but only while its weather is there. Then it's likely, with any rod.
-- Weight 1 is half of all catches when power is 1. Saves use the key, so don't rename it.
-- Their effects are Aura<key> and Catch<key> in Effects.
GameConfig.WeatherMutations = {
	Rainy = { Weight = 1.5, Growth = 0.12, Income = 2 },
	Windy = { Weight = 1.2, Growth = 0.12, Income = 2.5 },
	Snowy = { Weight = 1, Growth = 0.12, Income = 3 },
	Lightning = { Weight = 0.8, Growth = 0.12, Income = 5 },
	Starry = { Weight = 0.55, Growth = 0.12, Income = 10 },
} :: { [string]: WeatherMutation }

-- The weather comes at the start of every hour, the same in every server. src/Shared/Weather.luau works it out from the clock.
GameConfig.Weather = {
	Every = 3600, -- seconds from one start to the next
	LastsFor = 900, -- seconds it stays
	-- Every round has all of these once, in a random order, so nobody waits days for one of them.
	Round = { "Rain", "Rain", "Wind", "Wind", "Snow", "Snow", "Thunder", "Thunder", "Stars" },
	Kinds = {
		Rain = { Name = "Rain", Mutation = "Rainy" },
		Wind = { Name = "Windstorm", Mutation = "Windy" },
		Snow = { Name = "Snowfall", Mutation = "Snowy" },
		Thunder = { Name = "Thunderstorm", Mutation = "Lightning" },
		Stars = { Name = "Star Shower", Mutation = "Starry" },
	} :: { [string]: WeatherKind },
}

-- What the weather looks like on the screen. Studs and seconds.
export type SkyLook = {
	Brightness: number, -- of the whole picture, 0 is normal
	Saturation: number, -- of the colors, 0 is normal
	Density: number, -- of the air. 0.2 is a clear day
	Haze: number, -- greys the sky, 0 is a clear day
	Clouds: number,
	Wind: number, -- times as much sway of the plants, and as fast clouds
	Falls: string?, -- the effect that falls around the camera
	Hits: string?, -- the small effect where it lands
	Amount: number?, -- times as much of both
	MomentEvery: number, -- between two gusts, bolts or falling stars
	Sound: string?,
	Volume: number?,
}
GameConfig.WeatherSky = {
	ChangeTime = 4, -- how long it takes to come and to go
	CloudEvery = 1 / 30, -- seconds between two moves of the clouds
	UnderWater = 6, -- studs below the surface where it's gone
	ShowDistance = 900, -- from the middle of the hole
	FallWide = 80, -- the square around the camera where things fall
	FallHeight = 34, -- above the camera
	HitEvery = 0.11,
	BoltScale = 3,
	FlashBrightness = 0.1,
	FlashTime = 0.5,
	SoundSpeed = 260, -- studs a second, so thunder from far away comes later
	StarSize = 7,
	StarTime = 1.3,
	Cloud = { MinWide = 90, MaxWide = 160, MinRadius = 170, MaxRadius = 380, MinHeight = 95, MaxHeight = 150, Speed = 0.6 }, -- Speed is degrees a second around the island
	Kinds = {
		Rain = { Brightness = 0, Saturation = -0.03, Density = 0.23, Haze = 0.4, Clouds = 9, Wind = 1.2, Falls = "RainFall", Hits = "RainHit", Amount = 0.3, MomentEvery = 0, Sound = "RainLoop", Volume = 0.4 },
		Wind = { Brightness = 0, Saturation = 0, Density = 0.22, Haze = 0.2, Clouds = 7, Wind = 2.5, Falls = "WindFall", Amount = 0.7, MomentEvery = 1.6, Sound = "WindLoop", Volume = 0.5 },
		Snow = { Brightness = 0.01, Saturation = -0.03, Density = 0.23, Haze = 0.5, Clouds = 9, Wind = 0.7, Falls = "SnowFall", Amount = 0.7, MomentEvery = 0, Sound = "WindLoop", Volume = 0.2 },
		Thunder = { Brightness = -0.01, Saturation = -0.05, Density = 0.26, Haze = 0.7, Clouds = 12, Wind = 1.8, Falls = "RainFall", Hits = "RainHit", Amount = 0.45, MomentEvery = 9, Sound = "RainLoop", Volume = 0.55 },
		Stars = { Brightness = -0.03, Saturation = 0, Density = 0.25, Haze = 0.5, Clouds = 5, Wind = 0.8, Falls = "StarFall", MomentEvery = 2 },
	} :: { [string]: SkyLook },
}

-- How often things move that are only for looks, such as fish in ponds. See Sight in src/Client. Distances are studs from the camera.
-- The lighter version for phones and slow computers. See src/Client/Power.luau.
GameConfig.Power = {
	Amount = 0.6, -- times as many bits in effects and weather
	StartAfter = 15, -- seconds after joining before a computer is checked
	CheckTime = 5, -- seconds of each check
	SlowBelow = 40, -- frames per second
	SlowChecks = 3, -- this many slow checks in a row make it light
	Nearer = 0.55, -- times the distances in Sight and MapMotion where things start to move less often
}

GameConfig.Sight = {
	Near = 80, -- closer than this they move every frame
	Far = 160,
	MiddleEvery = 1 / 30, -- seconds between moves from Near to Far
	FarEvery = 1 / 15, -- and farther away
	UnseenEvery = 0.25, -- and out of view
	Margin = 8, -- studs around a thing that count as in view, for its name and its shadow on the water
	PauseEvery = 0.1, -- seconds between looking which swim animations can pause
}

-- What floats around a fish with a mutation from the weather. Lengths are shares of the fish's length.
GameConfig.FishAuras = {
	Cloud = { Long = 0.6, Above = 0.16 }, -- Above is from its back to the middle of the cloud
	LabelRise = 0.3, -- its name in the pond goes this much higher, to make room for the cloud
	WindSpeed = 2.6, -- how fast the gusts circle it
	StarSpeed = 1.1,
	BitsDistance = 110, -- studs from the camera. Farther away there are no drops, flakes or sparkles, the same as the names of the fish
	ZapEvery = 2.2, -- seconds between two bolts from a cloud
}

-- The weather icon and timer on the right of the screen.
GameConfig.WeatherTimer = {
	AboveButton = 50, -- from the middle of the My Creatures button to the bottom of this, at full size
	StartPop = 1.5, -- it jumps to this many times its size when the weather starts
	WaitingTransparency = 0.35, -- of the grey icon and time, while the weather isn't there yet
	DetailsPop = 0.7, -- how big the details are when they start to open
	TapTime = 5, -- seconds the details stay after a tap on a touch screen
}

-- How the color of a Rainbow fish fades. RainbowFish in src/Client does it.
GameConfig.Rainbow = {
	CycleTime = 7, -- seconds to go through every color
	Saturation = 0.6,
	NearDistance = 60, -- studs from the camera. Closer fish change every frame
	FarEvery = 0.08, -- seconds between changes for the others, and in menus
	RefreshEvery = 0.5, -- seconds between looking up which ones are on the screen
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

-- What new players do first. Tutorial in src/Server decides when a step is done, and TutorialGuide in src/Client shows it.
-- Saves use the place of a step in Steps, so don't move them.
GameConfig.Tutorial = {
	Steps = { "Catch", "Place", "Rod", "Anchor", "Train", "Lucky", "PlaceLucky" },
	FirstFish = "Pip",
	Bonus = 550, -- doubloons for placing it. Pays for the rod and the second anchor
	Rod = "Surge",
	LuckyFish = "LimePop", -- can't be sold
	LuckyDiceRod = "FirstLight", -- the lucky cast rolls the dice of this rod
	FirstBoostGap = 1, -- seconds until the first x2 button
	PlaceAt = 0.6, -- where the marker for placing a fish is, from the entrance of the pond to its middle

	TapTextAt = 52, -- studs from the middle of their pond where the text says to tap the water
	FinishTime = 30, -- seconds that it shows the way to the next region at the end
	TextGap = 8, -- pixels under the teleport buttons
	MinTextHeight = 34, -- pixels
	TrainingTextAt = 0.76, -- share of the screen height, while training

	-- On the ground, from the player to the spot. In studs.
	Arrows = {
		Count = 8,
		Gap = 6,
		Speed = 7, -- studs per second
		First = 3, -- how far from the player they start
		Last = 4, -- and how far from the spot they end
		Length = 3.4, -- wide enough to show next to the character
		Thick = 0.9,
		Bend = 42, -- degrees
		PathRadius = 78, -- of the round path, from the middle of the hole
		StraightBelow = 14, -- degrees around the hole. Closer spots don't need the path
	},
}

-- A pond keeps earning while its owner is away.
GameConfig.Offline = {
	MaxSeconds = 8 * 60 * 60,
	Rate = 1 / 5, -- of what it earns while they play
	MinSecondsToShow = 60, -- a shorter time away still pays, but without the message
}

-- Doubloons per second for a fish in a pond. Each region deeper earns more.
GameConfig.Income = {
	BySteps = { 2, 5, 14, 40, 130, 500 }, -- from the most common rarity of a region to its rarest
	Secret = 3000,
	RegionMultiplier = 3,
}

-- Everything around the edge of the screen has one scale, so it always fits together. UiStyle.hudScale works it out.
GameConfig.Hud = {
	FullSizeScreen = Vector2.new(1000, 800), -- pixels. Smaller screens get smaller buttons, and bigger ones bigger
	MinScale = 0.6, -- every button is at least 44 pixels tall at this
	MaxScale = 1.4,
}

-- The Shop and Index buttons on the left of the screen.
GameConfig.Menu = {
	LowestStack = 0.48, -- if their middle has to be lower than this share of the screen, they go side by side
	StatsGap = 0.02, -- at least this far below the money, as a share of the screen height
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
	SellSeconds = 600, -- every fish sells for this many seconds of its income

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
	HomeDelay = 0.1, -- seconds after spawning, when Roblox is done moving the character itself
	HomeWait = 20, -- seconds to wait at most for a save and a free pond
	TopbarGap = 8, -- pixels to stay away from the backpack button in the top bar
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

-- From the most common to the rarest. Secret and Forgotten are above all of these, and have their own rules.
GameConfig.RarityOrder = { "Common", "Uncommon", "Rare", "Epic", "Legendary", "Mythic", "Ascended", "Divine", "Celestial", "Eternal", "Secret", "Forgotten" }

-- The six rarities of a region, from its most common one.
local function steps(first: string): { string }
	local from = table.find(GameConfig.RarityOrder, first) :: number
	return table.move(GameConfig.RarityOrder, from, from + 5, 1, {})
end

-- Top to bottom. Every region has a layer with its own scenery in Workspace.Map.FishingLayers.
GameConfig.Regions = {
	{ Name = "Coral Reef", Layer = "1_CoralReef", StartDepth = 0, Room = 40, Water = Palette.Water.CoralReef, LuckNeeded = 3, TrainingNeeded = 60, Rarities = steps("Common") },
	{ Name = "Kelp Forest", Layer = "2_KelpForest", StartDepth = 50, Room = 42, Water = Palette.Water.KelpForest, LuckNeeded = 7, TrainingNeeded = 270, Rarities = steps("Common") },
	{ Name = "Sunken City", Layer = "3_SunkenCity", StartDepth = 150, Room = 46, Water = Palette.Water.SunkenCity, LuckNeeded = 15, TrainingNeeded = 1800, Rarities = steps("Uncommon") },
	{ Name = "Midnight Zone", Layer = "4_MidnightZone", StartDepth = 400, Room = 50, Water = Palette.Water.MidnightZone, LuckNeeded = 30, TrainingNeeded = 13e3, Rarities = steps("Rare") },
	{ Name = "The Abyss", Layer = "5_TheAbyss", StartDepth = 800, Room = 56, Water = Palette.Water.TheAbyss, LuckNeeded = 65, TrainingNeeded = 100e3, Rarities = steps("Epic") },
	{ Name = "Volcanic Trench", Layer = "6_VolcanicTrench", StartDepth = 1500, Room = 64, Water = Palette.Water.VolcanicTrench, LuckNeeded = 130, TrainingNeeded = 580e3, Rarities = steps("Legendary") },
	{ Name = "The Void", Layer = "7_TheVoid", StartDepth = 3000, Room = 72, Water = Palette.Water.TheVoid, LuckNeeded = 280, TrainingNeeded = 4.6e6, Rarities = steps("Legendary") },
	{ Name = "Unknown", Layer = "8_Unknown", StartDepth = 5000, Room = 84, Water = Palette.Water.Unknown, LuckNeeded = 600, TrainingNeeded = 38e6, Rarities = steps("Legendary") },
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
	Pip = { Name = "Pip", Region = 1, Rarity = "Common", Pond = { Sink = 0.2 } },
	Button = { Name = "Button", Region = 1, Rarity = "Common", Pond = { Sink = 0.2 } },
	PeachSnap = { Name = "Peach Snap", Region = 1, Rarity = "Uncommon", Pond = { Sink = 0.2 } },
	Skipper = { Name = "Skipper", Region = 1, Rarity = "Uncommon", Pond = { Sink = 0.2 } },
	Coconut = { Name = "Coconut", Region = 1, Rarity = "Rare", Pond = { Sink = 0.2 } },
	PomPom = { Name = "Pom Pom", Region = 1, Rarity = "Rare", Pond = { Sink = 0.2 } },
	Fanfare = { Name = "Fanfare", Region = 1, Rarity = "Epic", Pond = { Sink = 0.2 } },
	LimePop = { Name = "Lime Pop", Region = 1, Rarity = "Legendary", Pond = { Sink = 0.2 } },
	Sundae = { Name = "Sundae", Region = 1, Rarity = "Mythic", Pond = { Sink = 0.2 } },

	-- Kelp Forest
	Bluebell = { Name = "Bluebell", Region = 2, Rarity = "Common", Pond = { Sink = 0.2 } },
	Ribbon = { Name = "Ribbon", Region = 2, Rarity = "Common", Pond = { Sink = 0.2 } },
	Pickle = { Name = "Pickle", Region = 2, Rarity = "Uncommon", Pond = { Sink = 0.2 } },
	Flicker = { Name = "Flicker", Region = 2, Rarity = "Uncommon", Pond = { Sink = 0.2 } },
	Kite = { Name = "Kite", Region = 2, Rarity = "Rare", Pond = { Sink = 0.2 } },
	Tangle = { Name = "Tangle", Region = 2, Rarity = "Rare", Pond = { Sink = 0.2 } },
	Whisker = { Name = "Whisker", Region = 2, Rarity = "Epic", Pond = { Sink = 0.2 } },
	Scissor = { Name = "Scissor", Region = 2, Rarity = "Legendary", Pond = { Sink = 0.2 } },
	Sawgrass = { Name = "Sawgrass", Region = 2, Rarity = "Mythic", Pond = { Sink = 0.2 } },

	-- Sunken City
	Gilt = { Name = "Gilt", Region = 3, Rarity = "Uncommon", Pond = { Sink = 0.2 } },
	Compass = { Name = "Compass", Region = 3, Rarity = "Uncommon", Pond = { Sink = 0.2 } },
	UrchinKing = { Name = "Urchin King", Region = 3, Rarity = "Rare", Pond = { Sink = 0.2 } },
	Lockpick = { Name = "Lockpick", Region = 3, Rarity = "Rare", Pond = { Sink = 0.2 } },
	Relic = { Name = "Relic", Region = 3, Rarity = "Epic", Pond = { Sink = 0.2 } },
	Cathedral = { Name = "Cathedral", Region = 3, Rarity = "Epic", Pond = { Sink = 0.2 } },
	Gargoyle = { Name = "Gargoyle", Region = 3, Rarity = "Legendary", Pond = { Sink = 0.2 } },
	Chariot = { Name = "Chariot", Region = 3, Rarity = "Mythic", Pond = { Sink = 0.2 } },
	Vaultkeeper = { Name = "Vaultkeeper", Region = 3, Rarity = "Ascended", Pond = { Sink = 0.2 } },

	-- Midnight Zone
	Dome = { Name = "Dome", Region = 4, Rarity = "Rare", Pond = { Sink = 0.2 } },
	SugarMoon = { Name = "Sugar Moon", Region = 4, Rarity = "Rare", Pond = { Sink = 0.2 } },
	Velvet = { Name = "Velvet", Region = 4, Rarity = "Epic", Pond = { Sink = 0.2 } },
	Strobe = { Name = "Strobe", Region = 4, Rarity = "Epic", Pond = { Sink = 0.2 } },
	Chandelier = { Name = "Chandelier", Region = 4, Rarity = "Legendary", Pond = { Sink = 0.2 } },
	Shroud = { Name = "Shroud", Region = 4, Rarity = "Legendary", Pond = { Sink = 0.2 } },
	Lanternjaw = { Name = "Lanternjaw", Region = 4, Rarity = "Mythic", Pond = { Sink = 0.2 } },
	NightNurse = { Name = "Night Nurse", Region = 4, Rarity = "Ascended", Pond = { Sink = 0.2 } },
	ThimbleKraken = { Name = "Thimble Kraken", Region = 4, Rarity = "Divine", Pond = { Sink = 0.2 } },

	-- The Abyss
	Pillbox = { Name = "Pillbox", Region = 5, Rarity = "Epic", Pond = { Sink = 0.2 } },
	Lance = { Name = "Lance", Region = 5, Rarity = "Epic", Pond = { Sink = 0.2 } },
	Rustwalker = { Name = "Rustwalker", Region = 5, Rarity = "Legendary", Pond = { Sink = 0.2 } },
	Chisel = { Name = "Chisel", Region = 5, Rarity = "Legendary", Pond = { Sink = 0.2 } },
	Harpsong = { Name = "Harpsong", Region = 5, Rarity = "Mythic", Pond = { Sink = 0.2 } },
	Sickle = { Name = "Sickle", Region = 5, Rarity = "Mythic", Pond = { Sink = 0.2 } },
	Ripper = { Name = "Ripper", Region = 5, Rarity = "Ascended", Pond = { Sink = 0.2 } },
	Undertow = { Name = "Undertow", Region = 5, Rarity = "Divine", Pond = { Sink = 0.2 } },
	WidowKraken = { Name = "Widow Kraken", Region = 5, Rarity = "Celestial", Pond = { Sink = 0.2 } },

	-- Volcanic Trench
	Matchstick = { Name = "Matchstick", Region = 6, Rarity = "Legendary", Pond = { Sink = 0.2 } },
	Bellows = { Name = "Bellows", Region = 6, Rarity = "Legendary", Pond = { Sink = 0.2 } },
	Kiln = { Name = "Kiln", Region = 6, Rarity = "Mythic", Pond = { Sink = 0.2 } },
	Boiler = { Name = "Boiler", Region = 6, Rarity = "Mythic", Pond = { Sink = 0.2 } },
	Tongs = { Name = "Tongs", Region = 6, Rarity = "Ascended", Pond = { Sink = 0.2 } },
	Cinderback = { Name = "Cinderback", Region = 6, Rarity = "Ascended", Pond = { Sink = 0.2 } },
	Furnace = { Name = "Furnace", Region = 6, Rarity = "Divine", Pond = { Sink = 0.2 } },
	BrassMakara = { Name = "Brass Makara", Region = 6, Rarity = "Celestial", Pond = { Sink = 0.2 } },
	PyreDrake = { Name = "Pyre Drake", Region = 6, Rarity = "Eternal", Pond = { Sink = 0.2 } },

	-- The Void
	Glitch = { Name = "Glitch", Region = 7, Rarity = "Legendary", Pond = { Sink = 0.2 } },
	Parasol = { Name = "Parasol", Region = 7, Rarity = "Legendary", Pond = { Sink = 0.2 } },
	Monolith = { Name = "Monolith", Region = 7, Rarity = "Mythic", Pond = { Sink = 0.2 } },
	Veilwing = { Name = "Veilwing", Region = 7, Rarity = "Mythic", Pond = { Sink = 0.2 } },
	Hollow = { Name = "Hollow", Region = 7, Rarity = "Ascended", Pond = { Sink = 0.2 } },
	StarChain = { Name = "Star Chain", Region = 7, Rarity = "Ascended", Pond = { Sink = 0.2 } },
	Charybdis = { Name = "Charybdis", Region = 7, Rarity = "Divine", Pond = { Sink = 0.2 } },
	EclipseKraken = { Name = "Eclipse Kraken", Region = 7, Rarity = "Celestial", Pond = { Sink = 0.2 } },
	GlassWyrm = { Name = "Glass Wyrm", Region = 7, Rarity = "Eternal", Pond = { Sink = 0.2 } },

	-- Unknown
	Tollkeeper = { Name = "Tollkeeper", Region = 8, Rarity = "Legendary", Pond = { Sink = 0.2 } },
	BoneChoir = { Name = "Bone Choir", Region = 8, Rarity = "Legendary", Pond = { Sink = 0.2 } },
	Cataclysm = { Name = "Cataclysm", Region = 8, Rarity = "Mythic", Pond = { Sink = 0.2 } },
	Scylla = { Name = "Scylla", Region = 8, Rarity = "Mythic", Pond = { Sink = 0.2 } },
	Worldcoil = { Name = "Worldcoil", Region = 8, Rarity = "Ascended", Pond = { Sink = 0.2 } },
	IslandKraken = { Name = "Island Kraken", Region = 8, Rarity = "Ascended", Pond = { Sink = 0.2 } },
	TheDeepOne = { Name = "The Deep One", Region = 8, Rarity = "Divine", Pond = { Sink = 0.2 } },
	TideEmperor = { Name = "Tide Emperor", Region = 8, Rarity = "Celestial", Pond = { Sink = 0.2 } },
	Endless = { Name = "Endless", Region = 8, Rarity = "Eternal", Pond = { Sink = 0.2 } },

	-- Secret. Those in one region share its chance.
	ReefRoyal = { Name = "Reef Royal", Region = 1, Rarity = "Secret", Pond = { Sink = 0.2 } },
	PaperTiger = { Name = "Paper Tiger", Region = 1, Rarity = "Secret", Pond = { Sink = 0.2 } },
	Mossback = { Name = "Mossback", Region = 2, Rarity = "Secret", Pond = { Sink = 0.2 } },
	Hitchhiker = { Name = "Hitchhiker", Region = 2, Rarity = "Secret", Pond = { Sink = 0.2 } },
	Locksmith = { Name = "Locksmith", Region = 3, Rarity = "Secret", Pond = { Sink = 0.2 } },
	Jackpot = { Name = "Jackpot", Region = 3, Rarity = "Secret", Pond = { Sink = 0.2 } },
	Blackout = { Name = "Blackout", Region = 4, Rarity = "Secret", Pond = { Sink = 0.2 } },
	Wreckbite = { Name = "Wreckbite", Region = 5, Rarity = "Secret", Pond = { Sink = 0.2 } },
	Sunforge = { Name = "Sunforge", Region = 6, Rarity = "Secret", Pond = { Sink = 0.2 } },
	Starjaw = { Name = "Starjaw", Region = 7, Rarity = "Secret", Pond = { Sink = 0.2 } },
	TheFerryman = { Name = "The Ferryman", Region = 8, Rarity = "Secret", Pond = { Sink = 0.2 } },
	FalseHook = { Name = "False Hook", Region = 8, Rarity = "Secret", Pond = { Sink = 0.2 } },

	-- Forgotten. They live at every depth, so they have their own chance and income.
	KrillLion = { Name = "Krill Lion", Rarity = "Forgotten", Chance = 1 / 1e6, Income = 10e6, Pond = { Longest = 22, Sink = 0.2 } },
	TheFirstTide = { Name = "The First Tide", Rarity = "Forgotten", Chance = 1 / 2e6, Income = 20e6, Pond = { Longest = 36, Sink = 0.2 } },
	LastCast = { Name = "Last Cast", Rarity = "Forgotten", Chance = 1 / 4e6, Income = 50e6, Pond = { Longest = 42, Sink = 0.2 } },
} :: { [string]: Fish }

GameConfig.RarityColors = Palette.Rarity

-- The parts of the Beacon Falls map that move. Studs, seconds and degrees.
GameConfig.MapMotion = {
	ShowDistance = 500, -- from the middle of the hole to the camera. Nothing moves farther away
	SmallDistance = 240, -- from the camera. Flowers, floats, foam and the water in pens stop moving farther away
	SmoothDistance = 90, -- from the camera. Everything but the fish moves every frame up to here
	FarDistance = 150, -- every second frame up to here, and every fourth farther away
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

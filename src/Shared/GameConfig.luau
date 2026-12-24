--!strict
-- Every balance number lives here. All values are placeholders.

export type Region = {
	Name: string,
	StartDepth: number, -- meters
	Water: Color3, -- water color at the top of the region
}

export type Fish = {
	Name: string,
	Region: number, -- index in Regions
	Rarity: string,
	Weight: number, -- chance compared to the other fish in the same region
}

local GameConfig = {}

GameConfig.Fishing = {
	-- Stands in for the player's Depth stat until training exists.
	MaxDepth = 300, -- meters, reached with a perfect throw
	MinDepth = 10, -- meters, reached with the worst throw

	MeterSweepTime = 0.85, -- seconds for the marker to go from bottom to top

	-- Server checks
	MinSecondsBetweenCasts = 4,
	ZoneTolerance = 6, -- studs a player may be outside the green area, to allow for lag

	-- Cutscene timing, in seconds
	WindUpTime = 0.45,
	ThrowTime = 0.18,
	FlightTime = 1.1,
	MinSinkTime = 1.5,
	MaxSinkTime = 5,
	WaitForBiteTime = 0.7,
	BiteTime = 1.3,
	ReelTime = 0.8,
	LeapTime = 0.9,

	CastDistance = 30, -- studs from the player to where the hook lands
}

-- Top to bottom. Each region uses the layer with the same number in
-- Workspace.Map.FishingHole.Shaft. The depths are squeezed so that one
-- hardcoded cast can reach all three. The real depths are in GAME_DESIGN.md.
GameConfig.Regions = {
	{ Name = "Sunny Shallows", StartDepth = 0, Water = Color3.fromRGB(70, 225, 240) },
	{ Name = "Kelp Tangle", StartDepth = 100, Water = Color3.fromRGB(25, 160, 170) },
	{ Name = "Wreck Graveyard", StartDepth = 200, Water = Color3.fromRGB(25, 85, 190) },
} :: { Region }

GameConfig.DeepestWater = Color3.fromRGB(28, 65, 150) -- color at the bottom of the last region

-- Each key matches a model in ReplicatedStorage.FishModels.
GameConfig.Fish = {
	Minnow = { Name = "Minnow", Region = 1, Rarity = "Common", Weight = 2 },
	BabySerpent = { Name = "Baby Serpent", Region = 1, Rarity = "Mythic", Weight = 1 },
	KelpGuppy = { Name = "Kelp Guppy", Region = 2, Rarity = "Common", Weight = 2 },
	ReefShark = { Name = "Reef Shark", Region = 2, Rarity = "Epic", Weight = 1 },
	BlueTuna = { Name = "Blue Tuna", Region = 3, Rarity = "Common", Weight = 2 },
	CaptainKraken = { Name = "Captain Kraken", Region = 3, Rarity = "Mythic", Weight = 1 },
} :: { [string]: Fish }

GameConfig.RarityColors = {
	Common = Color3.fromRGB(225, 230, 235),
	Uncommon = Color3.fromRGB(110, 230, 110),
	Rare = Color3.fromRGB(90, 170, 255),
	Epic = Color3.fromRGB(200, 120, 255),
	Legendary = Color3.fromRGB(255, 190, 50),
	Mythic = Color3.fromRGB(255, 95, 95),
} :: { [string]: Color3 }

return GameConfig

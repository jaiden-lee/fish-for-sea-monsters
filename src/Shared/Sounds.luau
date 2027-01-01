--!strict
-- Every sound in the game. To swap one, change its Id, and listen if its Volume still fits.
-- They all come from Roblox's Creator Store: music from APM, and effects from Pro Sound Effects
-- and Roblox. The effects were picked by name, description and loudness, not by ear.
-- docs/agents/GAME_DESIGN.md says when each one plays. src/Client/Sfx.luau plays them.

export type Sound = {
	Id: number,
	Volume: number, -- some recordings are very quiet, so these differ a lot
	Speed: number?, -- also changes the pitch. 1 if left out
	Vary: number?, -- picks a slightly different speed every time, by at most this much
	Low: number?, -- Hz. Takes out everything higher, so it sounds softer
	From: number?, -- seconds. Skips silence at the start
	To: number?, -- seconds. Stops, or loops, here
	Fade: number?, -- seconds. The end gets softer for this long, so it doesn't stop all at once
}

local Sounds = {}

Sounds.Music = {
	Volume = 1, -- of all music
	SceneVolume = 0.35, -- while fishing, so the cutscene is easy to hear
	FadeTime = 0.8, -- seconds
	-- They play in this order, over and over.
	Tracks = {
		{ Id = 1836009208, Volume = 0.27 }, -- Classic Easter by AXS Music. Allison's pick
	} :: { Sound },
}

-- Many loud sounds at once never go over this, so they don't crackle. In decibels.
Sounds.Loudest = -1

-- Closing a cutscene fades everything that still plays for this long, in seconds.
Sounds.LeaveFade = 1.4

Sounds.Effects = {
	-- Menus
	Hover = { Id = 10066931761, Volume = 0.35 },
	Click = { Id = 15675059323, Volume = 0.4, Vary = 0.04 },
	Refuse = { Id = 15675075163, Volume = 0.8, Speed = 0.8 }, -- "you can't do that"
	Open = { Id = 15674975792, Volume = 0.3, Speed = 1.2 },
	Close = { Id = 15674975792, Volume = 0.2, Speed = 0.9 },
	Coins = { Id = 127645268874265, Volume = 1.4 }, -- fish were sold
	Spend = { Id = 17208380755, Volume = 1 }, -- something was bought
	Travel = { Id = 9120740884, Volume = 0.5, Speed = 1.4 }, -- a quick whoosh, to the pond or the shops
	Notice = { Id = 9125644775, Volume = 1.4, Speed = 1.15, From = 0.12 }, -- something new can be bought

	-- Pond
	Place = { Id = 9119481281, Volume = 1.8, Vary = 0.1 }, -- a small splash

	-- Training. Gain plays every second, so keep it soft
	Gain = { Id = 9126073064, Volume = 0.7, From = 0.1, Vary = 0.02 },
	AnchorDrop = { Id = 9113760230, Volume = 0.45, From = 0.15 }, -- a rattling chain
	AnchorPull = { Id = 9113463271, Volume = 0.3 }, -- a pulley and creaking wood
	BoostShow = { Id = 9126073001, Volume = 2.5, Speed = 1.3, From = 0.1 },
	BoostTake = { Id = 9125644775, Volume = 2, From = 0.12 }, -- a sparkly chime

	-- Throwing
	Aim = { Id = 15675037413, Volume = 0.7 }, -- the timing meter shows up
	Lock = { Id = 9117183955, Volume = 0.5 }, -- the tap that stops the marker
	Throw = { Id = 9120740884, Volume = 0.6, Speed = 1.25 },
	LineOut = { Id = 9114452629, Volume = 1, From = 0.28 }, -- the reel spins, higher and higher
	Splash = { Id = 9120585252, Volume = 0.9, From = 0.14 },
	Underwater = { Id = 9120358049, Volume = 1.2, From = 0.3, To = 9.2 }, -- loops
	Bubbles = { Id = 9120311209, Volume = 0.9, From = 0.1, To = 4.5 }, -- loops while the hook sinks

	-- Luck dice. LuckRoll makes DieLand higher and DieBoom louder with more luck
	SceneStart = { Id = 9125989548, Volume = 1.2, From = 0.4 }, -- a low whoosh as the black bars slide in
	DiceRoll = { Id = 9114074418, Volume = 3.5, To = 2.8 }, -- loops until the last die lands
	DieLand = { Id = 15675043410, Volume = 0.6 },
	DieBoom = { Id = 9126009571, Volume = 0.5 },
	LuckDone = { Id = 9119447936, Volume = 4.5, From = 0.3 }, -- shimmering chimes

	-- Bite
	Stare = { Id = 9119855716, Volume = 1.1, From = 0.3 }, -- deep and pulsing, like a heartbeat
	Lunge = { Id = 9120740884, Volume = 0.7, From = 0.08 },
	Bite = { Id = 9119055432, Volume = 0.6, From = 0.06 }, -- a shark's teeth
	BiteBoom = { Id = 9125401226, Volume = 1 },
	Fight = { Id = 9125558763, Volume = 1, From = 0.04 }, -- a burst of bubbles while the fish thrashes
	ReelIn = { Id = 9114451373, Volume = 0, Speed = 0.5, Low = 1200 }, -- a low, soft reel. Off while Allison tries it without. Volume 2 turns it on
	Reel = { Id = 9114449412, Volume = 1 }, -- a rope, only for the chains of Last Cast

	-- The animation of a special catch, CatchShow. It plays many of the others too, higher or lower
	Rise = { Id = 9125805094, Volume = 0.6 }, -- a tone that climbs, 4 seconds
	RiseLong = { Id = 9125804776, Volume = 0.6 }, -- the same in 6.5 seconds
	Thunder = { Id = 9126082854, Volume = 0.8 },
	Crack = { Id = 9114031754, Volume = 0.9, From = 0.03, Vary = 0.05 }, -- one sharp crack in glass
	IceCrack = { Id = 9114858583, Volume = 0.8, From = 0.17, To = 0.95, Vary = 0.05 }, -- a heavy crack in ice
	IceCracks = { Id = 9114858761, Volume = 1, From = 0.15 }, -- cracks that keep spreading, 6 seconds
	Shatter = { Id = 9114031948, Volume = 0.85, From = 0.36 }, -- a window breaks
	Shards = { Id = 9114601620, Volume = 1, From = 1.1 }, -- bits of glass fall down
	Creak = { Id = 9126232049, Volume = 1.3, From = 0.2, Vary = 0.04 },
	Crunch = { Id = 9113660936, Volume = 0.8, From = 0.03 },
	Clunk = { Id = 9125665221, Volume = 1.5, From = 0.13 }, -- heavy metal
	Sweep = { Id = 9125357282, Volume = 0.9, From = 1 }, -- a big, airy whoosh
	Surge = { Id = 9120607006, Volume = 0.8, From = 0.42 }, -- a wave rushes in
	Geyser = { Id = 9120558177, Volume = 0.7, From = 0.65, To = 4.5, Fade = 1.8 }, -- water shoots up
	Growl = { Id = 9125470377, Volume = 1.6, From = 0.05 },
	Roar = { Id = 9120031442, Volume = 1 }, -- a lion with thunder
	Blast = { Id = 9120704346, Volume = 0.8, From = 0.28 }, -- a deep explosion

	-- Weather. The loops get their volume from WeatherSky in GameConfig. It also plays Thunder and Notice
	RainLoop = { Id = 9112854469, Volume = 0 },
	WindLoop = { Id = 6110983692, Volume = 0 },
	StarLand = { Id = 9119447936, Volume = 2.5, Speed = 1.3, From = 0.3 }, -- shimmering chimes

	-- Showing the catch
	CatchHit = { Id = 1835331298, Volume = 0.35, From = 0.08, Fade = 2 }, -- Clobber Fest Hit: a huge, deep hit
	Catch = { Id = 9040476898, Volume = 0.5, Fade = 0.7 }, -- Early Bird: a short, happy tropical tune. Allison's pick
	LinePop = { Id = 9117848644, Volume = 0.35, From = 0.14 }, -- each line of text
	CatchRare = { Id = 1836860398, Volume = 0.35, Fade = 1.5 }, -- Winning Spirit: for the rarities below
} :: { [string]: Sound }

-- Big moments are several sounds on top of each other: a deep one to feel, one with a clear start, and water.
-- Sfx.moment plays them. Volume and Speed multiply the numbers above, and Delay is in seconds.
export type Layer = { Name: string, Volume: number?, Speed: number?, Delay: number? }

Sounds.Moments = {
	Bite = {
		{ Name = "Bite" },
		{ Name = "BiteBoom" },
		{ Name = "Blast", Volume = 0.35, Speed = 1.25 },
		{ Name = "Splash", Volume = 0.5, Speed = 0.75 },
	},
	-- Every pull in the fight. Louder and deeper each time
	Tug = {
		{ Name = "BiteBoom", Volume = 1.1, Speed = 0.9 },
		{ Name = "Splash", Volume = 1.1, Speed = 1.15 },
		{ Name = "Lunge", Volume = 0.9, Speed = 0.8 },
	},
	-- The fish is pulled up, as the screen turns white
	Haul = {
		{ Name = "Throw", Volume = 1.4, Speed = 0.8 },
		{ Name = "Surge", Volume = 0.9, Speed = 1.3 },
	},
	-- The catch shows. It has to hit harder than the bite, or the end feels weak. On top of it come the tune and the lines of text
	Catch = {
		{ Name = "CatchHit", Volume = 1.5 },
		{ Name = "Blast", Volume = 1.5, Speed = 0.9 },
		{ Name = "BiteBoom", Volume = 0.9, Speed = 0.8 },
		{ Name = "Splash", Volume = 1.4, Speed = 0.85 },
		{ Name = "Geyser", Speed = 1.3, Delay = 0.06 },
		{ Name = "BoostTake", Volume = 0.8, Delay = 0.2 }, -- with the burst of its rarity
	},
	CatchEpic = {
		{ Name = "Sweep", Volume = 0.8, Speed = 1.1 },
		{ Name = "LuckDone", Volume = 0.7, Delay = 0.25 },
	},
	CatchMythic = {
		{ Name = "Thunder", Volume = 0.9, Speed = 0.9 },
		{ Name = "Shards", Volume = 0.7, Delay = 0.3 },
	},
	-- A fish that isn't of normal size grows, right after the hit
	Grow = {
		{ Name = "BiteBoom", Volume = 0.8, Speed = 0.65, Delay = 0.22 },
		{ Name = "Clunk", Volume = 0.3, Speed = 0.6, Delay = 0.22 },
	},
	-- Back on the dock with the catch in hand
	Surface = {
		{ Name = "Splash", Volume = 0.6, Speed = 1.2 },
		{ Name = "Throw", Volume = 0.6, Speed = 1.1 },
	},
} :: { [string]: { Layer } }

-- What plays on top of Catch.
Sounds.CatchExtras = {
	Epic = { "CatchEpic" },
	Legendary = { "CatchEpic" },
	Mythic = { "CatchEpic", "CatchMythic" },
	Ascended = { "CatchEpic", "CatchMythic" },
	Divine = { "CatchEpic", "CatchMythic" },
	Celestial = { "CatchEpic", "CatchMythic" },
	Eternal = { "CatchEpic", "CatchMythic" },
	Secret = { "CatchEpic", "CatchMythic" },
	Forgotten = { "CatchEpic", "CatchMythic" },
} :: { [string]: { string } }

Sounds.RareCatches = { Epic = true, Legendary = true, Mythic = true, Ascended = true, Divine = true, Celestial = true, Eternal = true, Secret = true, Forgotten = true } :: { [string]: boolean }

return Sounds

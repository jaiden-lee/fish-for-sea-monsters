--!strict
-- Every sound in the game. To swap one, change its Id, and listen if its Volume still fits.
-- They all come from Roblox's Creator Store: music from APM, and effects from Pro Sound Effects
-- and Roblox. All of them were picked by name, description and loudness, not by ear.
-- docs/agents/GAME_DESIGN.md says when each one plays. src/Client/Sfx.luau plays them.

export type Sound = {
	Id: number,
	Volume: number, -- some recordings are very quiet, so these differ a lot
	Speed: number?, -- also changes the pitch. 1 if left out
	Vary: number?, -- picks a slightly different speed every time, by at most this much
	From: number?, -- seconds. Skips silence at the start
	To: number?, -- seconds. Stops, or loops, here
}

local Sounds = {}

Sounds.Music = {
	Volume = 1, -- of all music
	SceneVolume = 0.35, -- while fishing, so the cutscene is easy to hear
	FadeTime = 0.8, -- seconds
	-- They play in this order, over and over.
	Tracks = {
		{ Id = 1837464924, Volume = 0.5 }, -- Calypso Honey: steel drums and guitar, playful
		{ Id = 1837465295, Volume = 0.55 }, -- Marimba Paradise: relaxed and summery
		{ Id = 9047134822, Volume = 0.2 }, -- Tropical Breeze: Hawaiian
	} :: { Sound },
}

Sounds.Effects = {
	-- Menus
	Hover = { Id = 10066931761, Volume = 0.35 },
	Click = { Id = 15675059323, Volume = 0.4, Vary = 0.04 },
	Refuse = { Id = 15675075163, Volume = 0.8, Speed = 0.8 }, -- "you can't do that"
	Open = { Id = 15674975792, Volume = 0.3, Speed = 1.2 },
	Close = { Id = 15674975792, Volume = 0.2, Speed = 0.9 },
	Coins = { Id = 127645268874265, Volume = 1.4 }, -- fish were sold
	Spend = { Id = 17208380755, Volume = 1 }, -- something was bought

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
	Reel = { Id = 9114449412, Volume = 1 },

	-- Showing the catch
	Catch = { Id = 9040476898, Volume = 0.5 }, -- Early Bird: a short, happy tropical tune
	LinePop = { Id = 9117848644, Volume = 0.25, From = 0.14 }, -- each line of text
	CatchRare = { Id = 1836860398, Volume = 0.35 }, -- Winning Spirit: for the rarities below
} :: { [string]: Sound }

Sounds.RareCatches = { Epic = true, Legendary = true, Mythic = true } :: { [string]: boolean }

return Sounds

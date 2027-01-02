--!strict
-- Every visual effect in the game, and the pictures and meshes they are made of. src/Client/Vfx.luau plays them.
-- .claude/skills/vfx/SKILL.md explains how to make a good one, and shows what every picture and mesh looks like.
--
-- An effect is a list of layers that play together:
--   Bits   flat pictures that fly out. Count throws them all at once, Rate keeps them coming until the effect is stopped
--   Mesh   a 3D piece from Blender that grows From one size To another and fades. Sizes are times the size it was modeled at.
--          With a Count, that many are thrown instead, with the settings of Bits. Size is then the studs of its longest side
--          With Steps it goes through a list of sizes instead, such as up and back down
--   Rig    a splash with bones from ReplicatedStorage.VfxRigs, whose fingers curl over
--   Light  a lamp that flashes and goes out
-- Sizes are studs and times are seconds, for a Scale of 1. "Main" is the color given to Vfx.play.

local Palette = require(script.Parent:WaitForChild("Palette"))

export type Color = Color3 | string
export type Layer = {
	At: number?, -- seconds after the effect starts
	Extra: boolean?, -- only up close. Leave the most important layers without it
	Flash: boolean?, -- left out with Roblox's Reduce Motion setting
	Color: Color?, -- white if left out
	ColorEnd: Color?, -- Bits change to it

	Bits: string?, -- a name in Effects.Pictures
	Count: number?,
	Rate: number?, -- each second
	Life: { number }?, -- shortest and longest
	Size: { number }?, -- from start to end, with any number of steps between
	Vary: number?, -- how much sizes differ
	Clear: { number }?, -- 0 is solid and 1 is invisible, from start to end. Also for a Mesh
	Speed: { number }?, -- slowest and fastest. Below 0 flies to the middle
	Spread: number?, -- degrees around straight up. 180 is every direction
	Gravity: number?, -- studs per second, down. Below 0 floats up
	Drag: number?, -- how fast it slows down. 3 is quick
	Radius: number?, -- they start anywhere in a ball this big, instead of in one spot
	Surface: boolean?, -- only from the outside of that ball
	Along: boolean?, -- its top points where it flies, for streaks. A Droplet also needs an Angle of 180, so its tip is behind
	Flat: boolean?, -- lies on its side, like a ripple on water. Needs a Speed, a tiny one is fine
	Angle: { number }?, -- degrees
	Spin: { number }?, -- degrees per second
	Glow: number?, -- 1 adds light to what's behind it, 0 covers it
	Forward: number?, -- studs closer to the camera. Below 0 is behind

	Mesh: string?, -- a name in ReplicatedStorage.VfxMeshes
	From: { number }?, -- wide, high, deep
	To: { number }?,
	Time: number?,
	Ease: Enum.EasingStyle?, -- of the growing. It always starts fast and ends slow
	Turn: number?, -- degrees around its middle, less than 180
	Tilt: number?, -- degrees it leans
	Rise: number?, -- studs it moves up
	Neon: boolean?,
	Steps: { { number } }?, -- instead of From and To, in one soft curve and with the same time between all of them. Not with Rise

	Rig: string?, -- a name in ReplicatedStorage.VfxRigs. Also uses Size (times its own size), Time, Turn and Clear
	Lift: { number }?, -- how high it is, from start to end. Below 0 it's under water
	Curl: { number }?, -- degrees its fingers bend out, from start to end

	Light: number?, -- range in studs
	Power: number?,
}

local Effects = {}

-- Made by .claude/skills/vfx/scripts/make_vfx_textures.py. Frames is how many there are in a row.
-- Animated ones play once. The others pick one of their looks for every bit.
Effects.Pictures = {
	Bubble = { Id = 122709155297804, Frames = 2 },
	Mist = { Id = 136261157078586, Frames = 2 },
	Ring = { Id = 73412283149481, Frames = 1 },
	Impact = { Id = 84808744622692, Frames = 2 },
	Streak = { Id = 83857726581891, Frames = 1 },
	Bolt = { Id = 115446389831934, Frames = 2 },
	Sparkle = { Id = 105191524219582, Frames = 2, Twinkles = true },
	Flare = { Id = 104256805126046, Frames = 1 },
	Glow = { Id = 134062868309167, Frames = 1 },
	Rays = { Id = 126063737760519, Frames = 1 },
	Ember = { Id = 117052763390043, Frames = 2 },
	Swirl = { Id = 127840588583764, Frames = 1 },
	Wisp = { Id = 88101254254166, Frames = 2 },
	Shard = { Id = 115788682357232, Frames = 2 },
	Leaf = { Id = 138965164726542, Frames = 2 },
	Snowflake = { Id = 90759554549289, Frames = 2 },
	-- These repeat without a seam, for a Beam or a Texture that slides.
	SeaLight = { Id = 73012024362805, Frames = 1 },
	Falling = { Id = 73662399632680, Frames = 1 },
	Aurora = { Id = 77680925598836, Frames = 1 },
	StudSky = { Id = 109071016785664, Frames = 1 }, -- clouds of square studs for a sky of any color
	-- Water with the studs and colors of the map's water. StudWave is already on the water meshes.
	StudSea = { Id = 129480189277705, Frames = 1 }, -- the same picture as the sea of the map
	StudFall = { Id = 71571840253538, Frames = 1 },
} :: { [string]: { Id: number, Frames: number, Animated: boolean?, Twinkles: boolean? } }

local FOAM, WATER, SEA = Palette.Map.Foam, Palette.Map.Shallows, Palette.Map.OpenWater
local PEARL, BUTTER = Palette.Pearl, Palette.Butter
local RAIN, STARRY = Palette.Mutation.Rainy, Palette.Mutation.Starry
local Style = Enum.EasingStyle

-- How see-through water is over its life. Rings are never solid: they come up softly, and are gone before they stop growing.
local WAVE = { 0.85, 0.52, 0.65, 0.85, 1 }
local FAINT = { 0.95, 0.68, 0.8, 0.92, 1 } -- a second ring
local WET = { 0.35, 0.28, 0.33, 0.6, 1 } -- a body of water. Kai wants to see through it a bit
local FOAMY = { 0.32, 0.22, 0.28, 0.6, 1 }

Effects.List = {
	-- Casting ---------------------------------------------------------------

	-- Straight up is where the rod swings to.
	RodSwing = {
		{ Mesh = "Swoosh", From = { 1.1, 1, 1.1 }, To = { 1.7, 0.5, 1.7 }, Time = 0.26, Turn = -110, Color = PEARL, Clear = { 0.25, 1 }, Neon = true },
	},
	-- The hook shoots off. Straight up is where it goes.
	CastRelease = {
		{ Bits = "Impact", Count = 1, Life = { 0.16, 0.16 }, Size = { 3, 8, 6 }, Clear = { 0, 0.2, 1 }, Color = PEARL, Glow = 0.6, Flash = true },
		{ Mesh = "ShockRing", From = { 0.1, 0.5, 0.1 }, To = { 1.1, 0.8, 1.1 }, Time = 0.35, Ease = Style.Quint, Color = FOAM, Clear = WAVE },
		{ Bits = "Streak", Count = 16, Life = { 0.2, 0.4 }, Size = { 3, 2, 0 }, Speed = { 40, 95 }, Spread = 24, Drag = 3, Along = true, Color = FOAM, Glow = 0.5 },
		{ Bits = "Sparkle", Count = 12, Life = { 0.35, 0.7 }, Size = { 1.1, 0.7, 0 }, Speed = { 12, 34 }, Spread = 60, Drag = 3, Spin = { -200, 200 }, Color = BUTTER, Glow = 0.5, Extra = true },
	},
	-- Follows the flying hook.
	HookTrail = {
		{ Bits = "Mist", Rate = 32, Life = { 0.25, 0.5 }, Size = { 0.6, 1.1, 0 }, Speed = { 1, 5 }, Spread = 180, Gravity = 6, Spin = { -90, 90 }, Color = FOAM },
		{ Bits = "Sparkle", Rate = 22, Life = { 0.3, 0.6 }, Size = { 0.9, 0.5, 0 }, Speed = { 1, 5 }, Spread = 180, Color = BUTTER, Glow = 0.6, Extra = true },
	},
	-- The hook crashes into the sea. A crown of water shoots up, curls over and falls back, and then a jet rises from the middle.
	-- Only on screen for less than a second, so it's all fast.
	CastSplash = {
		{ Rig = "LiveCrown", Time = 0.9, Size = { 0.5, 1.15, 1.35, 1.45, 1.55 }, Lift = { -6, 0.3, 0.6, -1, -4.5 }, Curl = { -45, -10, 25, 75, 120 }, Turn = 25, Color = WATER, Clear = WET },
		{ Rig = "LiveCrown", At = 0.1, Time = 0.8, Size = { 0.3, 0.75, 0.95, 1.05, 1.1 }, Lift = { -6, 0.6, 1.5, -0.6, -5 }, Curl = { -50, -25, 5, 55, 110 }, Turn = -35, Color = WATER, Clear = WET, Extra = true },
		{ Mesh = "WaterColumn", At = 0.2, Steps = { { 0.6, 0.02, 0.6 }, { 0.95, 0.5, 0.95 }, { 0.75, 0.8, 0.75 }, { 0.8, 0.65, 0.8 }, { 1.3, 0.02, 1.3 } }, Time = 0.7, Turn = 90, Color = SEA, Clear = WET },
		{ Mesh = "ColumnFoam", At = 0.2, Steps = { { 0.6, 0.02, 0.6 }, { 0.95, 0.5, 0.95 }, { 0.85, 0.8, 0.85 }, { 0.95, 0.65, 0.95 }, { 1.4, 0.02, 1.4 } }, Time = 0.7, Turn = -90, Color = FOAM, Clear = FOAMY },
		{ Mesh = "ShockRing", From = { 0.4, 0.6, 0.4 }, To = { 4.2, 0.5, 4.2 }, Time = 0.5, Ease = Style.Quint, Color = FOAM, Clear = WAVE },
		{ Mesh = "RippleRing", At = 0.08, From = { 0.5, 1, 0.5 }, To = { 5.5, 0.4, 5.5 }, Time = 0.9, Color = FOAM, Clear = FAINT },
		{ Mesh = "RippleRing", At = 0.2, From = { 0.5, 1, 0.5 }, To = { 4.2, 0.4, 4.2 }, Time = 0.9, Color = FOAM, Clear = FAINT, Extra = true },
		{ Mesh = "Droplet", Angle = { 180, 180 }, Count = 12, Life = { 0.5, 0.9 }, Size = { 1.9, 1.7, 0.2 }, Vary = 0.5, Speed = { 28, 66 }, Spread = 38, Gravity = 90, Along = true, Color = WATER },
		-- The tips of the crown let go of these.
		{ Mesh = "Droplet", At = 0.2, Angle = { 180, 180 }, Count = 12, Radius = 5, Life = { 0.4, 0.7 }, Size = { 1.3, 1.1, 0.1 }, Vary = 0.5, Speed = { 14, 38 }, Spread = 60, Gravity = 90, Along = true, Color = FOAM, Extra = true },
		{ Mesh = "Puff", Count = 12, Life = { 0.5, 0.9 }, Size = { 1.2, 1.9, 0 }, Vary = 0.4, Speed = { 16, 44 }, Spread = 55, Gravity = 80, Spin = { -240, 240 }, Color = FOAM },
		{ Bits = "Mist", Count = 7, Life = { 0.5, 0.9 }, Size = { 3, 7, 8 }, Speed = { 6, 14 }, Spread = 80, Drag = 3, Clear = { 0.35, 0.6, 1 }, Color = FOAM, Extra = true },
	},

	-- Under water -----------------------------------------------------------

	BubbleBurst = {
		{ Bits = "Bubble", Count = 16, Life = { 0.6, 1.2 }, Size = { 0.4, 1.3, 1.1 }, Vary = 0.4, Speed = { 10, 26 }, Spread = 180, Drag = 3, Gravity = -9, Clear = { 0, 0.1, 1 }, Color = FOAM },
	},
	-- Faces the camera. 10 studs wide.
	WaterPulse = {
		{ Bits = "Ring", Count = 1, Life = { 0.45, 0.45 }, Size = { 1, 8, 10 }, Clear = { 0.1, 0.45, 1 }, Color = FOAM },
	},
	-- Behind the hook on the way down.
	PlungeTrail = {
		{ Bits = "Bubble", Rate = 40, Life = { 0.3, 0.7 }, Size = { 0.5, 1.3, 0.8 }, Vary = 0.4, Speed = { 2, 12 }, Spread = 180, Clear = { 0, 0.2, 1 }, Color = FOAM },
		{ Bits = "Sparkle", Rate = 18, Life = { 0.3, 0.5 }, Size = { 1.1, 0.7, 0 }, Speed = { 1, 8 }, Spread = 180, Color = BUTTER, Glow = 0.5, Extra = true },
	},
	-- Rise past the hook for as long as it waits.
	WaterBubbles = {
		{ Bits = "Bubble", Rate = 8, Life = { 2.2, 3.6 }, Size = { 0.3, 0.9, 1 }, Vary = 0.35, Radius = 17, Speed = { 0, 1 }, Gravity = -3, Clear = { 1, 0.15, 0.15, 1 }, Color = FOAM },
	},
	-- It stops with a jolt.
	HookBrake = {
		{ Mesh = "ShockRing", From = { 0.3, 1.2, 0.3 }, To = { 2, 0.4, 2 }, Time = 0.5, Ease = Style.Quint, Color = FOAM, Clear = WAVE },
		{ Mesh = "RippleRing", At = 0.09, From = { 0.3, 1, 0.3 }, To = { 2.6, 0.5, 2.6 }, Time = 0.7, Color = FOAM, Clear = FAINT },
		{ Bits = "Streak", Count = 12, Life = { 0.25, 0.45 }, Size = { 2.6, 1.8, 0 }, Speed = { -12, -40 }, Spread = 35, Drag = 3, Along = true, Color = FOAM, Extra = true },
	},
	-- A die lands. Main gets more golden with more luck.
	DiceHit = {
		{ Bits = "Ring", Count = 1, Life = { 0.4, 0.4 }, Size = { 1, 9, 12 }, Clear = { 0, 0.4, 1 }, Color = "Main", Glow = 0.4 },
		{ Bits = "Ring", At = 0.08, Count = 1, Life = { 0.4, 0.4 }, Size = { 0.5, 6, 8 }, Clear = { 0.2, 0.6, 1 }, Color = FOAM, Extra = true },
		{ Bits = "Sparkle", Count = 10, Life = { 0.4, 0.8 }, Size = { 1.2, 0.8, 0 }, Speed = { 12, 28 }, Spread = 180, Drag = 3, Spin = { -160, 160 }, Color = "Main", Glow = 0.5 },
	},
	-- The fish hits the hook.
	Bite = {
		{ Mesh = "SpikeBurst", From = { 0.4, 0.4, 0.4 }, To = { 2.1, 2.1, 2.1 }, Time = 0.24, Ease = Style.Quint, Turn = 40, Color = PEARL, Clear = { 0, 1 }, Neon = true, Flash = true },
		{ Bits = "Impact", Count = 2, Life = { 0.18, 0.28 }, Size = { 6, 15, 12 }, Clear = { 0, 0.1, 1 }, Angle = { 0, 360 }, Color = BUTTER, Glow = 0.4, Forward = 2, Flash = true },
		{ Bits = "Ring", Count = 1, Life = { 0.4, 0.4 }, Size = { 2, 18, 24 }, Clear = { 0, 0.35, 1 }, Color = FOAM },
		{ Bits = "Ring", At = 0.1, Count = 1, Life = { 0.45, 0.45 }, Size = { 1, 12, 17 }, Clear = { 0.1, 0.5, 1 }, Color = BUTTER },
		{ Bits = "Streak", Count = 18, Life = { 0.2, 0.4 }, Size = { 4, 3, 0 }, Speed = { 35, 80 }, Spread = 180, Drag = 3, Along = true, Color = PEARL, Glow = 0.4 },
		{ Bits = "Bubble", Count = 22, Life = { 0.6, 1.2 }, Size = { 0.6, 1.8, 1.4 }, Vary = 0.6, Speed = { 12, 36 }, Spread = 180, Drag = 3, Gravity = -9, Clear = { 0, 0.1, 1 }, Color = FOAM },
	},
	-- It fights on the hook.
	Thrash = {
		{ Bits = "Bubble", Rate = 34, Life = { 0.4, 0.8 }, Size = { 0.4, 1.3, 1 }, Vary = 0.4, Speed = { 6, 20 }, Spread = 180, Drag = 2, Gravity = -12, Clear = { 0, 0.1, 1 }, Color = FOAM },
		{ Bits = "Streak", Rate = 16, Life = { 0.15, 0.3 }, Size = { 2.6, 1.6, 0 }, Speed = { 16, 36 }, Spread = 180, Along = true, Color = PEARL, Extra = true },
	},
	-- Only a Legendary or Mythic: the water is pulled in while it fights.
	PullIn = {
		{ Bits = "Swirl", Rate = 5, Life = { 0.7, 0.7 }, Size = { 22, 12, 1 }, Clear = { 1, 0.45, 0.2 }, Spin = { 260, 320 }, Color = FOAM, Forward = -4 },
		{ Bits = "Streak", Rate = 40, Life = { 0.35, 0.5 }, Size = { 0, 2.6, 1 }, Radius = 14, Surface = true, Speed = { -34, -26 }, Along = true, Clear = { 0.6, 0, 0.4 }, Color = PEARL },
	},

	-- The catch, by rarity. Scale fits the fish: about 1 for a body of 10 studs. ------

	CatchCommon = {
		{ Bits = "Ring", Count = 1, Life = { 0.5, 0.5 }, Size = { 3, 13, 16 }, Clear = { 0.2, 0.6, 1 }, Color = FOAM, Forward = -4 },
		{ Bits = "Bubble", Count = 14, Life = { 0.8, 1.5 }, Size = { 0.4, 1.2, 1 }, Vary = 0.4, Speed = { 8, 20 }, Spread = 180, Drag = 3, Gravity = -7, Clear = { 0, 0.1, 1 }, Color = FOAM },
	},
	CatchUncommon = {
		{ Bits = "Ring", Count = 1, Life = { 0.5, 0.5 }, Size = { 3, 14, 17 }, Clear = { 0.1, 0.5, 1 }, Color = "Main", Forward = -4 },
		{ Bits = "Ring", At = 0.12, Count = 1, Life = { 0.5, 0.5 }, Size = { 2, 10, 12 }, Clear = { 0.2, 0.6, 1 }, Color = FOAM, Forward = -4 },
		{ Bits = "Sparkle", Count = 12, Life = { 0.6, 1.1 }, Size = { 1.3, 0.9, 0 }, Speed = { 10, 24 }, Spread = 180, Drag = 3, Spin = { -120, 120 }, Color = "Main", Glow = 0.4 },
		{ Bits = "Bubble", Count = 12, Life = { 0.8, 1.5 }, Size = { 0.4, 1.2, 1 }, Vary = 0.4, Speed = { 8, 20 }, Spread = 180, Drag = 3, Gravity = -7, Clear = { 0, 0.1, 1 }, Color = FOAM, Extra = true },
	},
	CatchRare = {
		{ Mesh = "RippleRing", From = { 0.4, 1, 0.4 }, To = { 2.4, 1, 2.4 }, Time = 0.7, Ease = Style.Quint, Tilt = 12, Color = "Main", Clear = WAVE, Neon = true },
		{ Bits = "Ring", At = 0.1, Count = 1, Life = { 0.5, 0.5 }, Size = { 3, 16, 20 }, Clear = { 0.1, 0.5, 1 }, Color = "Main", Forward = -4 },
		{ Bits = "Streak", Count = 20, Life = { 0.3, 0.55 }, Size = { 3.4, 2.4, 0 }, Speed = { 30, 60 }, Spread = 180, Drag = 3, Along = true, Color = "Main", Glow = 0.4 },
		{ Mesh = "Star", Count = 6, Life = { 0.7, 1.1 }, Size = { 0.6, 2, 0 }, Vary = 0.3, Speed = { 16, 30 }, Spread = 180, Drag = 3, Spin = { -240, 240 }, Color = "Main", Neon = true },
		{ Bits = "Sparkle", Count = 12, Life = { 0.7, 1.4 }, Size = { 1.4, 1, 0 }, Speed = { 12, 28 }, Spread = 180, Drag = 3, Spin = { -120, 120 }, Color = PEARL, Glow = 0.4 },
	},
	CatchEpic = {
		{ Mesh = "RippleRing", From = { 0.4, 1.2, 0.4 }, To = { 2.6, 1, 2.6 }, Time = 0.7, Ease = Style.Quint, Tilt = 16, Color = "Main", Clear = WAVE, Neon = true },
		{ Mesh = "RippleRing", At = 0.14, From = { 0.4, 1.2, 0.4 }, To = { 2.2, 1, 2.2 }, Time = 0.7, Ease = Style.Quint, Tilt = -20, Color = PEARL, Clear = FAINT, Neon = true },
		{ Mesh = "Helix", From = { 1.7, 0.2, 1.7 }, To = { 2.3, 1.5, 2.3 }, Time = 1, Turn = 170, Rise = -5, Color = "Main", Clear = { 0.1, 1 }, Neon = true },
		{ Bits = "Flare", Count = 1, Life = { 0.35, 0.35 }, Size = { 4, 22, 16 }, Clear = { 0, 0.2, 1 }, Color = PEARL, Glow = 0.7, Forward = -4, Flash = true },
		{ Bits = "Streak", Count = 26, Life = { 0.35, 0.6 }, Size = { 4, 3, 0 }, Speed = { 35, 70 }, Spread = 180, Drag = 3, Along = true, Color = "Main", Glow = 0.4 },
		{ Mesh = "Star", At = 0.05, Count = 9, Life = { 0.56, 0.98 }, Size = { 0.6, 2.3, 0 }, Vary = 0.35, Speed = { 18, 36 }, Spread = 180, Drag = 3, Spin = { -260, 260 }, Color = "Main", Neon = true },
		{ Bits = "Sparkle", At = 0.1, Count = 14, Life = { 0.56, 1.12 }, Size = { 1.6, 1.1, 0 }, Speed = { 14, 30 }, Spread = 180, Drag = 3, Spin = { -120, 120 }, Color = PEARL, Glow = 0.4 },
	},
	CatchLegendary = {
		{ Mesh = "SpikeBurst", From = { 0.6, 0.6, 0.6 }, To = { 3.4, 3.4, 3.4 }, Time = 0.35, Ease = Style.Quint, Turn = 35, Color = PEARL, Clear = { 0.1, 1 }, Neon = true, Flash = true },
		{ Mesh = "ShockRing", From = { 0.4, 1.5, 0.4 }, To = { 3.8, 0.8, 3.8 }, Time = 0.8, Ease = Style.Quint, Color = "Main", Clear = WAVE, Neon = true },
		{ Mesh = "RippleRing", At = 0.16, From = { 0.4, 1.4, 0.4 }, To = { 3, 1, 3 }, Time = 0.8, Ease = Style.Quint, Tilt = 22, Color = PEARL, Clear = FAINT, Neon = true },
		{ Mesh = "ColumnFoam", At = 0.05, From = { 1.6, 0.2, 1.6 }, To = { 3, 1.6, 3 }, Time = 0.8, Rise = -8, Color = "Main", Clear = { 0.1, 1 }, Turn = 60, Extra = true },
		{ Bits = "Rays", Count = 2, Life = { 1.54, 1.96 }, Size = { 8, 40, 44 }, Clear = { 0.3, 0.5, 1 }, Angle = { 0, 360 }, Spin = { -24, 24 }, Color = "Main", Glow = 0.8, Forward = -8 },
		{ Bits = "Streak", Count = 34, Life = { 0.4, 0.7 }, Size = { 5, 3.6, 0 }, Speed = { 40, 85 }, Spread = 180, Drag = 3, Along = true, Color = "Main", Glow = 0.4 },
		{ Mesh = "Star", At = 0.05, Count = 14, Life = { 0.77, 1.33 }, Size = { 0.8, 2.8, 0 }, Vary = 0.35, Speed = { 22, 44 }, Spread = 180, Drag = 2.5, Gravity = 4, Spin = { -260, 260 }, Color = "Main", Neon = true },
		{ Bits = "Sparkle", At = 0.1, Count = 20, Life = { 0.84, 1.68 }, Size = { 2, 1.3, 0 }, Speed = { 18, 38 }, Spread = 180, Drag = 2.5, Gravity = 5, Spin = { -120, 120 }, Color = "Main", ColorEnd = PEARL, Glow = 0.5 },
		{ Light = 50, Power = 5, Time = 0.8, Color = "Main" },
	},
	-- Breathes in first, then everything at once, then a slow second wave.
	CatchMythic = {
		{ Bits = "Swirl", Count = 2, Life = { 0.45, 0.45 }, Size = { 34, 18, 2 }, Clear = { 0.6, 0.1, 0 }, Spin = { 380, 460 }, Color = "Main", Forward = -5 },
		{ Bits = "Streak", Count = 34, Life = { 0.35, 0.42 }, Size = { 0, 3.4, 2 }, Radius = 18, Surface = true, Speed = { -48, -40 }, Along = true, Color = PEARL },
		{ Mesh = "SpikeBurst", At = 0.4, From = { 0.6, 0.6, 0.6 }, To = { 4.4, 4.4, 4.4 }, Time = 0.4, Ease = Style.Quint, Turn = 50, Color = PEARL, Clear = { 0, 1 }, Neon = true, Flash = true },
		{ Mesh = "ShockRing", At = 0.4, From = { 0.4, 2, 0.4 }, To = { 5, 1, 5 }, Time = 0.9, Ease = Style.Quint, Color = "Main", Clear = FAINT, Neon = true },
		{ Mesh = "ShockRing", At = 0.56, From = { 0.4, 2, 0.4 }, To = { 3.8, 1, 3.8 }, Time = 0.9, Ease = Style.Quint, Tilt = 28, Color = PEARL, Clear = FAINT, Neon = true },
		{ Mesh = "Helix", At = 0.4, From = { 2, 0.2, 2 }, To = { 3, 2.2, 3 }, Time = 1.3, Turn = 175, Rise = -9, Color = "Main", Clear = { 0, 1 }, Neon = true },
		{ Mesh = "ShardRing", At = 0.42, From = { 1.2, 0.2, 1.2 }, To = { 3, 2, 3 }, Time = 0.9, Ease = Style.Quint, Rise = -6, Color = "Main", Clear = { 0, 1 }, Extra = true },
		{ Bits = "Rays", At = 0.4, Count = 3, Life = { 1.82, 2.38 }, Size = { 8, 52, 58 }, Clear = { 0.2, 0.45, 1 }, Angle = { 0, 360 }, Spin = { -30, 30 }, Color = "Main", Glow = 0.8, Forward = -8 },
		{ Bits = "Bolt", At = 0.42, Count = 9, Life = { 0.12, 0.4 }, Size = { 9, 7 }, Radius = 9, Surface = true, Speed = { 1, 6 }, Angle = { 0, 360 }, Color = PEARL, Glow = 0.8, Flash = true },
		{ Bits = "Streak", At = 0.4, Count = 44, Life = { 0.45, 0.8 }, Size = { 6, 4, 0 }, Speed = { 45, 100 }, Spread = 180, Drag = 3, Along = true, Color = "Main", Glow = 0.4 },
		{ Mesh = "Star", At = 0.42, Count = 18, Life = { 0.91, 1.68 }, Size = { 0.8, 3.2, 0 }, Vary = 0.4, Speed = { 26, 56 }, Spread = 180, Drag = 2.2, Spin = { -280, 280 }, Color = PEARL, Neon = true },
		{ Mesh = "Shard", At = 0.42, Count = 10, Life = { 0.56, 0.91 }, Size = { 1, 3.4, 0 }, Vary = 0.3, Speed = { 30, 62 }, Spread = 180, Drag = 2.5, Along = true, Color = "Main", Neon = true, Extra = true },
		{ Bits = "Ember", At = 0.45, Count = 28, Life = { 0.98, 2.1 }, Size = { 1.3, 1, 0 }, Vary = 0.5, Speed = { 14, 40 }, Spread = 180, Drag = 2, Gravity = -4, Spin = { -180, 180 }, Color = "Main", ColorEnd = BUTTER, Glow = 0.5 },
		{ Mesh = "RippleRing", At = 1, From = { 0.6, 1.4, 0.6 }, To = { 4.5, 1, 4.5 }, Time = 1.4, Color = "Main", Clear = FAINT, Neon = true, Extra = true },
		{ Light = 60, At = 0.4, Power = 7, Time = 1.1, Color = "Main" },
	},

	-- It rises: rings and a column of light go up, and the sparks keep climbing.
	CatchAscended = {
		{ Mesh = "ShockRing", From = { 0.5, 2, 0.5 }, To = { 4.6, 1, 4.6 }, Time = 0.8, Ease = Style.Quint, Color = "Main", Clear = WAVE, Neon = true },
		{ Mesh = "OrbitRing", From = { 1, 1.5, 1 }, To = { 2.4, 1, 2.4 }, Time = 1.1, Rise = 9, Turn = 90, Color = "Main", Clear = { 0, 0.3, 1 }, Neon = true },
		{ Mesh = "OrbitRing", At = 0.18, From = { 1, 1.5, 1 }, To = { 2, 1, 2 }, Time = 1.1, Rise = 9, Turn = -90, Color = BUTTER, Clear = { 0, 0.3, 1 }, Neon = true },
		{ Mesh = "Helix", From = { 1.8, 0.3, 1.8 }, To = { 2.6, 2.6, 2.6 }, Time = 1.1, Turn = 175, Rise = -9, Color = "Main", Clear = { 0.1, 1 }, Neon = true },
		{ Bits = "Flare", Count = 1, Life = { 0.35, 0.35 }, Size = { 6, 34, 24 }, Clear = { 0, 0.2, 1 }, Color = PEARL, Glow = 0.8, Forward = -4, Flash = true },
		{ Bits = "Rays", Count = 3, Life = { 1.8, 2.3 }, Size = { 8, 52, 58 }, Clear = { 0.25, 0.5, 1 }, Angle = { 0, 360 }, Spin = { -24, 24 }, Color = "Main", Glow = 0.8, Forward = -8 },
		{ Bits = "Streak", Count = 44, Life = { 0.5, 0.9 }, Size = { 6, 4, 0 }, Speed = { 45, 95 }, Spread = 70, Drag = 2.5, Along = true, Color = "Main", Glow = 0.5 },
		{ Mesh = "Star", At = 0.05, Count = 20, Life = { 1, 1.9 }, Size = { 0.8, 3, 0 }, Vary = 0.4, Speed = { 20, 50 }, Spread = 120, Drag = 2, Gravity = -12, Spin = { -260, 260 }, Color = BUTTER, Neon = true },
		{ Bits = "Ember", At = 0.1, Count = 36, Life = { 1.2, 2.6 }, Size = { 1.4, 1, 0 }, Vary = 0.5, Speed = { 8, 30 }, Spread = 180, Drag = 2, Gravity = -10, Color = "Main", ColorEnd = BUTTER, Glow = 0.6 },
		{ Light = 60, Power = 6, Time = 1.1, Color = "Main" },
	},
	-- Soft and bright: a cross of light, slow rings, and feathers of light that float down.
	CatchDivine = {
		{ Bits = "Flare", Count = 1, Life = { 0.6, 0.6 }, Size = { 6, 46, 34 }, Clear = { 0, 0.2, 1 }, Color = PEARL, Glow = 0.8, Forward = -4, Flash = true },
		{ Mesh = "RippleRing", From = { 0.4, 2, 0.4 }, To = { 5, 1, 5 }, Time = 1.2, Ease = Style.Quint, Color = "Main", Clear = WAVE, Neon = true },
		{ Mesh = "RippleRing", At = 0.2, From = { 0.4, 2, 0.4 }, To = { 4.2, 1, 4.2 }, Time = 1.2, Ease = Style.Quint, Tilt = 30, Color = BUTTER, Clear = FAINT, Neon = true },
		{ Mesh = "RippleRing", At = 0.4, From = { 0.4, 2, 0.4 }, To = { 3.6, 1, 3.6 }, Time = 1.2, Ease = Style.Quint, Tilt = -30, Color = PEARL, Clear = FAINT, Neon = true },
		{ Bits = "Rays", Count = 4, Life = { 2.2, 3 }, Size = { 8, 56, 62 }, Clear = { 0.15, 0.45, 1 }, Angle = { 0, 360 }, Spin = { -16, 16 }, Color = "Main", Glow = 0.9, Forward = -8 },
		{ Mesh = "SpeedLine", At = 0.05, Count = 22, Life = { 1.4, 2.6 }, Size = { 1, 3.4, 3, 0 }, Vary = 0.35, Speed = { 16, 38 }, Spread = 180, Drag = 2.6, Gravity = 5, Spin = { -90, 90 }, Color = PEARL, Neon = true },
		{ Bits = "Sparkle", At = 0.1, Count = 44, Life = { 1.2, 2.8 }, Size = { 1.8, 1.3, 0 }, Radius = 5, Speed = { 6, 30 }, Spread = 180, Drag = 2, Gravity = 2, Spin = { -90, 90 }, Color = "Main", ColorEnd = PEARL, Glow = 0.7 },
		{ Light = 60, Power = 7, Time = 1.5, Color = "Main" },
	},
	-- A new star: pulled in, then rings like orbits and stars that fly out far.
	CatchCelestial = {
		{ Bits = "Swirl", Count = 2, Life = { 0.3, 0.3 }, Size = { 34, 18, 2 }, Clear = { 0.6, 0.1, 0 }, Spin = { 380, 460 }, Color = "Main", Forward = -5 },
		{ Mesh = "SpikeBurst", At = 0.25, From = { 0.6, 0.6, 0.6 }, To = { 4.6, 4.6, 4.6 }, Time = 0.45, Ease = Style.Quint, Turn = 50, Color = PEARL, Clear = { 0, 1 }, Neon = true, Flash = true },
		{ Mesh = "OrbitRing", At = 0.25, From = { 0.4, 1.5, 0.4 }, To = { 3, 1, 3 }, Time = 1.2, Ease = Style.Quint, Tilt = 20, Turn = 120, Color = "Main", Clear = { 0, 0.3, 1 }, Neon = true },
		{ Mesh = "OrbitRing", At = 0.35, From = { 0.4, 1.5, 0.4 }, To = { 4, 1, 4 }, Time = 1.3, Ease = Style.Quint, Tilt = -28, Turn = -120, Color = BUTTER, Clear = { 0, 0.3, 1 }, Neon = true },
		{ Mesh = "RippleRing", At = 0.3, From = { 0.5, 1.5, 0.5 }, To = { 5.6, 1, 5.6 }, Time = 1.2, Ease = Style.Quint, Color = "Main", Clear = WAVE, Neon = true },
		{ Bits = "Rays", At = 0.25, Count = 3, Life = { 2, 2.6 }, Size = { 8, 54, 60 }, Clear = { 0.2, 0.5, 1 }, Angle = { 0, 360 }, Spin = { -30, 30 }, Color = "Main", Glow = 0.8, Forward = -8 },
		{ Mesh = "Star", At = 0.28, Count = 28, Life = { 1.1, 2.2 }, Size = { 0.6, 3.2, 0 }, Vary = 0.5, Speed = { 28, 68 }, Spread = 180, Drag = 1.9, Spin = { -280, 280 }, Color = PEARL, Neon = true },
		{ Bits = "Sparkle", At = 0.3, Count = 44, Life = { 1.2, 3 }, Size = { 1.8, 1.2, 0 }, Radius = 8, Speed = { 4, 30 }, Spread = 180, Drag = 2, Color = "Main", ColorEnd = PEARL, Glow = 0.7 },
		{ Light = 60, At = 0.25, Power = 7, Time = 1.3, Color = "Main" },
	},
	-- Three rings like ticks of a clock, each bigger, and splinters of time all around.
	CatchEternal = {
		{ Mesh = "SpikeBurst", From = { 0.6, 0.6, 0.6 }, To = { 4.8, 4.8, 4.8 }, Time = 0.45, Ease = Style.Quint, Turn = 60, Color = PEARL, Clear = { 0, 1 }, Neon = true, Flash = true },
		{ Mesh = "ShockRing", From = { 0.4, 2, 0.4 }, To = { 3.4, 1, 3.4 }, Time = 0.8, Ease = Style.Quint, Color = "Main", Clear = WAVE, Neon = true },
		{ Mesh = "ShockRing", At = 0.28, From = { 0.4, 2, 0.4 }, To = { 4.8, 1, 4.8 }, Time = 0.9, Ease = Style.Quint, Color = BUTTER, Clear = FAINT, Neon = true },
		{ Mesh = "ShockRing", At = 0.56, From = { 0.4, 2, 0.4 }, To = { 6.2, 1, 6.2 }, Time = 1.1, Ease = Style.Quint, Color = "Main", Clear = WAVE, Neon = true },
		{ Mesh = "ShardRing", At = 0.05, From = { 1.2, 0.2, 1.2 }, To = { 3.2, 2.2, 3.2 }, Time = 1, Ease = Style.Quint, Rise = -6, Color = "Main", Clear = { 0, 1 }, Extra = true },
		{ Bits = "Rays", Count = 4, Life = { 2.2, 3 }, Size = { 8, 58, 64 }, Clear = { 0.15, 0.45, 1 }, Angle = { 0, 360 }, Spin = { -40, 40 }, Color = "Main", Glow = 0.8, Forward = -8 },
		{ Mesh = "Shard", At = 0.05, Count = 24, Life = { 0.9, 1.8 }, Size = { 1, 3.4, 0 }, Vary = 0.4, Speed = { 28, 66 }, Spread = 180, Drag = 2, Along = true, Color = "Main", Neon = true },
		{ Mesh = "Star", At = 0.28, Count = 20, Life = { 1.1, 2.2 }, Size = { 0.8, 3.2, 0 }, Vary = 0.4, Speed = { 24, 60 }, Spread = 180, Drag = 1.9, Spin = { -280, 280 }, Color = PEARL, Neon = true },
		{ Bits = "Ember", At = 0.1, Count = 44, Life = { 1.3, 3 }, Size = { 1.4, 1, 0 }, Vary = 0.5, Speed = { 10, 42 }, Spread = 180, Drag = 1.9, Color = "Main", ColorEnd = PEARL, Glow = 0.6 },
		{ Light = 60, Power = 8, Time = 1.5, Color = "Main" },
	},

	CatchSecret = {
		{ Mesh = "SpikeBurst", From = { 0.6, 0.6, 0.6 }, To = { 5, 5, 5 }, Time = 0.45, Ease = Style.Quint, Turn = 60, Color = PEARL, Clear = { 0, 1 }, Neon = true, Flash = true },
		{ Mesh = "OrbitRing", From = { 0.4, 2, 0.4 }, To = { 5, 1.5, 5 }, Time = 1.1, Ease = Style.Quint, Turn = 90, Color = "Main", Clear = { 0, 1 }, Neon = true },
		{ Mesh = "OrbitRing", At = 0.12, From = { 0.4, 2, 0.4 }, To = { 4.2, 1.5, 4.2 }, Time = 1.1, Ease = Style.Quint, Tilt = 50, Turn = -90, Color = BUTTER, Clear = { 0, 1 }, Neon = true },
		{ Mesh = "OrbitRing", At = 0.24, From = { 0.4, 2, 0.4 }, To = { 3.6, 1.5, 3.6 }, Time = 1.1, Ease = Style.Quint, Tilt = -50, Turn = 90, Color = PEARL, Clear = { 0, 1 }, Neon = true },
		{ Bits = "Rays", Count = 3, Life = { 2.1, 2.8 }, Size = { 8, 54, 60 }, Clear = { 0.2, 0.5, 1 }, Angle = { 0, 360 }, Spin = { -30, 30 }, Color = "Main", Glow = 0.8, Forward = -8 },
		{ Mesh = "Star", At = 0.05, Count = 26, Life = { 1.05, 2.1 }, Size = { 0.8, 3, 0 }, Vary = 0.4, Speed = { 26, 60 }, Spread = 180, Drag = 2, Spin = { -280, 280 }, Color = BUTTER, Neon = true },
		{ Bits = "Streak", Count = 44, Life = { 0.45, 0.8 }, Size = { 6, 4, 0 }, Speed = { 45, 100 }, Spread = 180, Drag = 3, Along = true, Color = "Main", Glow = 0.4 },
		{ Bits = "Sparkle", At = 0.1, Count = 40, Life = { 1.05, 2.45 }, Size = { 1.8, 1.3, 0 }, Speed = { 12, 40 }, Spread = 180, Drag = 2, Spin = { -120, 120 }, Color = "Main", ColorEnd = PEARL, Glow = 0.6 },
		{ Light = 60, Power = 7, Time = 1.2, Color = "Main" },
	},
	CatchForgotten = {
		{ Mesh = "SpikeBurst", From = { 0.6, 0.6, 0.6 }, To = { 6, 6, 6 }, Time = 0.5, Ease = Style.Quint, Turn = 70, Color = PEARL, Clear = { 0, 1 }, Neon = true, Flash = true },
		{ Mesh = "ShockRing", From = { 0.4, 2.5, 0.4 }, To = { 7, 1, 7 }, Time = 1.2, Ease = Style.Quint, Color = "Main", Clear = WAVE, Neon = true },
		{ Mesh = "ShockRing", At = 0.18, From = { 0.4, 2.5, 0.4 }, To = { 5.5, 1, 5.5 }, Time = 1.2, Ease = Style.Quint, Tilt = 35, Color = BUTTER, Clear = FAINT, Neon = true },
		{ Mesh = "ShockRing", At = 0.36, From = { 0.4, 2.5, 0.4 }, To = { 4.5, 1, 4.5 }, Time = 1.2, Ease = Style.Quint, Tilt = -35, Color = PEARL, Clear = FAINT, Neon = true },
		{ Mesh = "Helix", At = 0.1, From = { 1.2, 0.2, 1.2 }, To = { 1.7, 2.6, 1.7 }, Time = 1.2, Turn = 175, Rise = -12, Color = "Main", Clear = { 0.35, 1 }, Neon = true },
		{ Bits = "Rays", Count = 4, Life = { 2.45, 3.5 }, Size = { 8, 62, 70 }, Clear = { 0.1, 0.4, 1 }, Angle = { 0, 360 }, Spin = { -30, 30 }, Color = "Main", Glow = 0.8, Forward = -8 },
		{ Mesh = "Star", At = 0.05, Count = 34, Life = { 1.12, 2.38 }, Size = { 0.8, 3.4, 0 }, Vary = 0.4, Speed = { 28, 70 }, Spread = 180, Drag = 1.8, Spin = { -280, 280 }, Color = BUTTER, Neon = true },
		{ Mesh = "Pane", Count = 18, Life = { 0.84, 1.68 }, Size = { 1, 3, 0 }, Vary = 0.5, Speed = { 30, 70 }, Spread = 180, Drag = 2, Spin = { -360, 360 }, Color = "Main", Clear = { 0.2, 0.6 }, Neon = true, Extra = true },
		{ Bits = "Streak", Count = 50, Life = { 0.5, 0.9 }, Size = { 7, 5, 0 }, Speed = { 50, 120 }, Spread = 180, Drag = 3, Along = true, Color = "Main", Glow = 0.4 },
		{ Bits = "Ember", At = 0.1, Count = 50, Life = { 1.4, 3.15 }, Size = { 1.4, 1, 0 }, Vary = 0.5, Speed = { 10, 45 }, Spread = 180, Drag = 1.8, Gravity = -3, Color = "Main", ColorEnd = BUTTER, Glow = 0.6 },
		{ Light = 60, Power = 9, Time = 1.6, Color = "Main" },
	},

	-- Weather. The first four keep going, and fall out of a flat box above the camera. ------

	RainFall = {
		{ Bits = "Streak", Rate = 240, Life = { 0.55, 0.75 }, Size = { 2.6 }, Vary = 0.4, Clear = { 0.5, 0.35, 0.6 }, Speed = { -92, -76 }, Along = true, Color = RAIN:Lerp(FOAM, 0.6) },
	},
	SnowFall = {
		{ Bits = "Snowflake", Rate = 42, Life = { 6, 8 }, Size = { 0.6 }, Vary = 0.3, Clear = { 1, 0, 0, 0, 0.1, 1 }, Speed = { -8, -5 }, Spread = 12, Spin = { -50, 50 }, Color = FOAM, Glow = 0.2 },
	},
	WindFall = {
		{ Bits = "Leaf", Rate = 12, Life = { 1.8, 2.8 }, Size = { 0, 1.1, 1.1, 0 }, Vary = 0.4, Speed = { 30, 46 }, Spread = 8, Gravity = 2, Spin = { -260, 260 }, Color = Palette.Map.Grass, ColorEnd = Palette.Map.Leaf },
		{ Bits = "Streak", Rate = 16, Life = { 0.8, 1.2 }, Size = { 2, 4.5, 2 }, Clear = { 1, 0.6, 1 }, Speed = { 52, 74 }, Along = true, Color = FOAM },
	},
	StarFall = {
		{ Bits = "Sparkle", Rate = 26, Life = { 4, 6 }, Size = { 0, 1, 0.7, 0 }, Vary = 0.4, Speed = { -9, -5 }, Spread = 20, Spin = { -60, 60 }, Color = STARRY, ColorEnd = BUTTER, Glow = 0.6 },
	},
	-- A drop lands on the ground or the water.
	RainHit = {
		{ Bits = "Ring", Count = 1, Life = { 0.4, 0.55 }, Size = { 0.3, 1.8, 2.4 }, Clear = { 0.3, 0.5, 1 }, Speed = { 0.01, 0.01 }, Flat = true, Color = FOAM },
		{ Bits = "Streak", Count = 2, Life = { 0.15, 0.28 }, Size = { 0.7, 0.4, 0 }, Speed = { 5, 10 }, Spread = 45, Gravity = 40, Along = true, Color = RAIN, Extra = true },
	},
	-- A roll of wind blows by. Straight up is where it goes.
	Gust = {
		{ Mesh = "WindCurl", Count = 1, Life = { 1.5, 2.1 }, Size = { 5, 10, 12 }, Vary = 0.3, Speed = { 36, 50 }, Drag = 0.4, Along = true, Clear = { 1, 0.5, 0.45, 0.6, 1 }, Color = FOAM },
	},
	-- Lightning hits the sea.
	StormBolt = {
		{ Mesh = "Lightning", From = { 1.7, 4.7, 1.7 }, To = { 1.8, 4.7, 1.8 }, Time = 0.45, Turn = 8, Clear = { 0, 0, 0.7, 0.05, 0.5, 1 }, Color = "Main", Neon = true },
		{ Bits = "Flare", Count = 1, Life = { 0.3, 0.3 }, Size = { 6, 20, 10 }, Clear = { 0.1, 0.4, 1 }, Color = PEARL, Glow = 0.8, Flash = true },
		{ Mesh = "ShockRing", From = { 0.4, 1.5, 0.4 }, To = { 2, 1, 2 }, Time = 0.8, Ease = Style.Quint, Color = FOAM, Clear = WAVE },
		{ Mesh = "SplashCrown", Steps = { { 0.2, 0.05, 0.2 }, { 0.5, 0.6, 0.5 }, { 0.65, 0.45, 0.65 }, { 0.8, 0.05, 0.8 } }, Time = 0.9, Color = WATER, Clear = WET },
		{ Mesh = "Droplet", Angle = { 180, 180 }, Count = 10, Life = { 0.7, 1.1 }, Size = { 0.9, 0.7, 0.1 }, Vary = 0.5, Speed = { 14, 27 }, Spread = 40, Gravity = 30, Along = true, Color = WATER, Extra = true },
	},
	StarTrail = {
		{ Bits = "Glow", Rate = 60, Life = { 0.35, 0.6 }, Size = { 8, 4, 0 }, Clear = { 0.4, 0.6, 1 }, Color = "Main", Glow = 0.8 },
		{ Bits = "Sparkle", Rate = 40, Life = { 0.6, 1.3 }, Size = { 2.6, 1.6, 0 }, Vary = 0.4, Speed = { 1, 6 }, Spread = 180, Color = BUTTER, ColorEnd = "Main", Glow = 0.6 },
	},
	StarLand = {
		{ Mesh = "RippleRing", From = { 0.3, 1, 0.3 }, To = { 3.6, 0.6, 3.6 }, Time = 0.9, Ease = Style.Quint, Color = "Main", Clear = WAVE, Neon = true },
		{ Mesh = "Star", Count = 7, Life = { 0.7, 1.2 }, Size = { 0.6, 2, 0 }, Vary = 0.4, Speed = { 14, 30 }, Spread = 60, Gravity = 26, Drag = 1, Spin = { -260, 260 }, Color = BUTTER, Neon = true },
		{ Bits = "Sparkle", Count = 18, Life = { 0.6, 1.4 }, Size = { 1.8, 1.2, 0 }, Speed = { 8, 26 }, Spread = 80, Drag = 2, Color = "Main", Glow = 0.6 },
	},

	-- Around a fish with that mutation, for as long as it's there. A Scale of 1 is for a fish of 10 studs. The first three come out of its little cloud.

	AuraRainy = {
		{ Bits = "Streak", Rate = 22, Life = { 0.3, 0.42 }, Size = { 0.9 }, Vary = 0.2, Clear = { 0, 0.1, 0.6 }, Speed = { -17, -13 }, Along = true, Color = "Main" },
	},
	AuraSnowy = {
		{ Bits = "Snowflake", Rate = 8, Life = { 1, 1.5 }, Size = { 0.2, 0.8, 0.8, 0 }, Vary = 0.2, Speed = { -5, -3 }, Spread = 25, Spin = { -90, 90 }, Color = "Main", Glow = 0.2 },
	},
	AuraLightning = {
		{ Bits = "Bolt", Rate = 2.5, Life = { 0.12, 0.25 }, Size = { 2.6, 2 }, Speed = { -1, -0.5 }, Angle = { -30, 30 }, Color = "Main", Glow = 0.5 },
		{ Bits = "Ember", Rate = 5, Life = { 0.4, 0.8 }, Size = { 0.5, 0.3, 0 }, Speed = { -9, -4 }, Spread = 40, Color = "Main", Glow = 0.6 },
	},
	AuraWindy = {
		{ Bits = "Leaf", Rate = 4, Life = { 0.8, 1.3 }, Size = { 0, 0.8, 0 }, Speed = { 3, 7 }, Spread = 90, Spin = { -260, 260 }, Color = Palette.Map.Grass, ColorEnd = Palette.Map.Leaf },
	},
	AuraStarry = {
		{ Bits = "Sparkle", Rate = 9, Life = { 0.8, 1.5 }, Size = { 0, 1.1, 0 }, Vary = 0.4, Speed = { 1, 3 }, Spread = 180, Color = "Main", ColorEnd = BUTTER, Glow = 0.6 },
	},
	-- A little bolt from the cloud to the fish. It plays at the fish.
	FishZap = {
		{ Mesh = "Lightning", From = { 0.35, 0.34, 0.5 }, To = { 0.4, 0.34, 0.5 }, Time = 0.28, Clear = { 0, 0.1, 0.6, 0, 1 }, Color = "Main", Neon = true },
		{ Bits = "Sparkle", Count = 6, Life = { 0.25, 0.5 }, Size = { 1, 0.6, 0 }, Speed = { 8, 18 }, Spread = 90, Drag = 3, Color = "Main", Glow = 0.6 },
	},
	-- Twinkles on Jade, Ruby and Diamond.
	AuraGem = {
		{ Bits = "Sparkle", Rate = 1, Life = { 0.5, 0.9 }, Size = { 0, 1.5, 0 }, Vary = 0.3, Speed = { 0, 0.5 }, Color = PEARL, ColorEnd = "Main", Glow = 0.6, Forward = 1.5 },
	},

	-- The catch has a mutation from the weather. On top of the effect of its rarity.
	CatchRainy = {
		{ Mesh = "SplashCrown", Steps = { { 0.6, 0.05, 0.6 }, { 1.4, 1.2, 1.4 }, { 1.8, 0.9, 1.8 }, { 2.1, 0.05, 2.1 } }, Time = 1, Color = "Main", Clear = WET },
		{ Mesh = "RippleRing", At = 0.1, From = { 0.4, 1, 0.4 }, To = { 3, 0.6, 3 }, Time = 0.9, Ease = Style.Quint, Color = FOAM, Clear = FAINT },
		{ Mesh = "Droplet", Angle = { 180, 180 }, Count = 16, Life = { 0.8, 1.3 }, Size = { 1.6, 1.3, 0.1 }, Vary = 0.4, Speed = { 18, 40 }, Spread = 70, Gravity = 40, Along = true, Color = "Main" },
	},
	CatchWindy = {
		{ Mesh = "Vortex", From = { 0.6, 0.6, 0.6 }, To = { 2.2, 1, 2.2 }, Time = 0.9, Turn = 175, Color = "Main", Clear = WAVE },
		{ Mesh = "WindCurl", Count = 7, Life = { 0.8, 1.3 }, Size = { 2, 5, 5 }, Vary = 0.3, Speed = { 18, 32 }, Spread = 180, Drag = 1.5, Along = true, Clear = { 0.4, 0.2, 0.5 }, Color = "Main" },
		{ Bits = "Leaf", Count = 18, Life = { 0.9, 1.6 }, Size = { 1.2, 1.2, 0 }, Vary = 0.3, Speed = { 14, 34 }, Spread = 180, Drag = 1.6, Spin = { -300, 300 }, Color = Palette.Map.Grass, ColorEnd = Palette.Map.Leaf },
	},
	CatchSnowy = {
		{ Mesh = "ShardRing", From = { 1, 0.2, 1 }, To = { 2.4, 1.4, 2.4 }, Time = 0.9, Ease = Style.Quint, Rise = -5, Color = Palette.Mutation.Frozen, Clear = { 0.1, 1 } },
		{ Mesh = "Snowflake", Count = 8, Life = { 0.9, 1.5 }, Size = { 0.8, 3, 0 }, Vary = 0.3, Speed = { 16, 34 }, Spread = 180, Drag = 2, Spin = { -200, 200 }, Color = "Main" },
		{ Bits = "Snowflake", Count = 26, Life = { 1.2, 2.4 }, Size = { 0.4, 1.2, 0 }, Vary = 0.4, Speed = { 8, 26 }, Spread = 180, Drag = 2, Gravity = 2, Spin = { -120, 120 }, Color = "Main", Glow = 0.3 },
	},
	CatchLightning = {
		{ Mesh = "Lightning", At = 0.12, From = { 1.2, 2.2, 1.2 }, To = { 1.4, 2.2, 1.4 }, Time = 0.5, Clear = { 0, 0, 0.7, 0.05, 0.6, 1 }, Color = "Main", Neon = true },
		{ Mesh = "ShockRing", At = 0.12, From = { 0.4, 1.2, 0.4 }, To = { 3.6, 0.8, 3.6 }, Time = 0.7, Ease = Style.Quint, Color = "Main", Clear = WAVE, Neon = true },
		{ Bits = "Bolt", At = 0.12, Count = 8, Life = { 0.15, 0.45 }, Size = { 6, 4 }, Radius = 8, Surface = true, Speed = { 1, 5 }, Angle = { 0, 360 }, Color = "Main", Glow = 0.5 },
		{ Bits = "Ember", At = 0.12, Count = 24, Life = { 0.6, 1.3 }, Size = { 1, 0.7, 0 }, Speed = { 16, 44 }, Spread = 180, Drag = 2, Gravity = 12, Color = PEARL, ColorEnd = "Main", Glow = 0.6 },
	},
	CatchStarry = {
		{ Mesh = "OrbitRing", From = { 0.5, 1.4, 0.5 }, To = { 3.4, 1, 3.4 }, Time = 1, Ease = Style.Quint, Tilt = 24, Turn = 90, Color = "Main", Clear = { 0.1, 1 }, Neon = true },
		{ Mesh = "Star", Count = 16, Life = { 0.9, 1.7 }, Size = { 0.6, 2.4, 0 }, Vary = 0.4, Speed = { 18, 42 }, Spread = 180, Drag = 2, Spin = { -260, 260 }, Color = BUTTER, Neon = true },
		{ Bits = "Sparkle", Count = 34, Life = { 1, 2.2 }, Size = { 1.7, 1.2, 0 }, Speed = { 10, 34 }, Spread = 180, Drag = 2, Color = "Main", ColorEnd = PEARL, Glow = 0.6 },
	},

	-- Parts of the animations in CatchShow. A Scale of 1 is for a fish of 10 studs. -----

	ShowBubbles = {
		{ Bits = "Bubble", Count = 40, Life = { 0.9, 2.2 }, Size = { 0.4, 1.3, 1 }, Vary = 0.5, Radius = 6, Speed = { 2, 9 }, Spread = 40, Gravity = -9, Clear = { 0, 0.1, 1 }, Color = FOAM },
	},
	-- One heartbeat.
	ShowBeat = {
		{ Bits = "Ring", Count = 1, Life = { 0.45, 0.45 }, Size = { 8, 24, 30 }, Clear = { 0.1, 0.5, 1 }, Color = "Main", Forward = -5 },
		{ Mesh = "RippleRing", From = { 1.6, 1, 1.6 }, To = { 3.4, 0.6, 3.4 }, Time = 0.6, Ease = Style.Quint, Color = PEARL, Clear = WAVE, Neon = true },
		{ Bits = "Sparkle", Count = 12, Life = { 0.4, 0.8 }, Size = { 1.3, 0.9, 0 }, Radius = 6, Surface = true, Speed = { 8, 20 }, Drag = 3, Color = "Main", Glow = 0.5 },
	},
	-- Right before the white flash.
	ShowBurst = {
		{ Mesh = "SpikeBurst", From = { 1, 1, 1 }, To = { 3.8, 3.8, 3.8 }, Time = 0.35, Ease = Style.Quint, Turn = 40, Color = PEARL, Clear = { 0, 0.8 }, Neon = true },
		{ Mesh = "ShockRing", From = { 0.8, 1.5, 0.8 }, To = { 4.5, 0.8, 4.5 }, Time = 0.4, Ease = Style.Quint, Color = "Main", Clear = WAVE, Neon = true },
		{ Bits = "Streak", Count = 40, Life = { 0.25, 0.45 }, Size = { 5, 4, 0 }, Speed = { 50, 110 }, Spread = 180, Drag = 2, Along = true, Color = "Main", Glow = 0.4 },
	},
	-- Light leaks out of the clam.
	ShowLeak = {
		{ Bits = "Streak", Count = 18, Life = { 0.25, 0.5 }, Size = { 4, 3, 0 }, Radius = 5, Speed = { 25, 60 }, Spread = 90, Drag = 3, Along = true, Color = BUTTER, Glow = 0.6 },
		{ Bits = "Bubble", Count = 16, Life = { 0.6, 1.3 }, Size = { 0.5, 1.4, 1 }, Vary = 0.5, Radius = 6, Speed = { 6, 18 }, Spread = 90, Drag = 2, Gravity = -9, Clear = { 0, 0.1, 1 }, Color = FOAM },
		{ Mesh = "Star", Count = 5, Life = { 0.6, 1 }, Size = { 0.4, 1.8, 0 }, Speed = { 15, 34 }, Spread = 90, Drag = 3, Spin = { -260, 260 }, Color = BUTTER, Neon = true },
	},
	ShowOpen = {
		{ Mesh = "ShockRing", From = { 0.5, 1.5, 0.5 }, To = { 5, 0.7, 5 }, Time = 0.8, Ease = Style.Quint, Color = PEARL, Clear = WAVE, Neon = true },
		{ Mesh = "RippleRing", At = 0.12, From = { 0.5, 1.5, 0.5 }, To = { 4, 1, 4 }, Time = 0.9, Ease = Style.Quint, Color = "Main", Clear = FAINT, Neon = true },
		{ Mesh = "Star", Count = 20, Life = { 1, 2 }, Size = { 0.6, 2.4, 0 }, Vary = 0.4, Speed = { 24, 56 }, Spread = 100, Drag = 2.2, Gravity = 6, Spin = { -280, 280 }, Color = BUTTER, Neon = true },
		{ Bits = "Streak", Count = 30, Life = { 0.35, 0.7 }, Size = { 6, 4, 0 }, Speed = { 40, 95 }, Spread = 120, Drag = 3, Along = true, Color = "Main", Glow = 0.5 },
		{ Bits = "Sparkle", At = 0.1, Count = 30, Life = { 0.9, 2 }, Size = { 1.6, 1.1, 0 }, Speed = { 10, 36 }, Spread = 180, Drag = 2, Color = PEARL, Glow = 0.5 },
	},
	-- Lightning hits the crystal.
	ShowStrike = {
		{ Bits = "Flare", Count = 1, Life = { 0.22, 0.22 }, Size = { 8, 30, 20 }, Clear = { 0, 0.2, 1 }, Color = PEARL, Glow = 0.8, Forward = 2, Flash = true },
		{ Mesh = "RippleRing", From = { 0.4, 1, 0.4 }, To = { 3.6, 0.6, 3.6 }, Time = 0.5, Ease = Style.Quint, Color = PEARL, Clear = WAVE, Neon = true },
		{ Bits = "Bolt", Count = 6, Life = { 0.1, 0.3 }, Size = { 7, 5 }, Radius = 7, Surface = true, Speed = { 1, 5 }, Angle = { 0, 360 }, Color = PEARL, Glow = 0.8, Flash = true },
		{ Mesh = "Shard", Count = 7, Life = { 0.5, 0.9 }, Size = { 0.8, 1.8, 0 }, Speed = { 25, 50 }, Spread = 110, Drag = 1.5, Gravity = 40, Along = true, Color = "Main", Neon = true },
		{ Bits = "Ember", Count = 20, Life = { 0.5, 1.1 }, Size = { 1, 0.7, 0 }, Speed = { 15, 45 }, Spread = 120, Drag = 2, Gravity = 20, Color = PEARL, ColorEnd = "Main", Glow = 0.6 },
	},
	-- Everything flies to the middle, right before a big moment.
	ShowInhale = {
		{ Bits = "Streak", Count = 40, Life = { 0.3, 0.45 }, Size = { 0, 3.4, 1.5 }, Radius = 17, Surface = true, Speed = { -46, -36 }, Along = true, Color = PEARL },
		{ Bits = "Streak", At = 0.2, Count = 40, Life = { 0.3, 0.45 }, Size = { 0, 3.4, 1.5 }, Radius = 17, Surface = true, Speed = { -46, -36 }, Along = true, Color = "Main" },
		{ Bits = "Ring", Count = 1, Life = { 0.6, 0.6 }, Size = { 44, 22, 1 }, Clear = { 0.9, 0.3, 0 }, Color = "Main", Forward = -3 },
	},
	-- The crystal breaks.
	ShowShatter = {
		{ Mesh = "Shard", Count = 34, Life = { 0.8, 1.6 }, Size = { 2, 4.4, 0 }, Vary = 0.5, Radius = 4, Speed = { 30, 80 }, Spread = 180, Drag = 1.4, Gravity = 14, Spin = { -400, 400 }, Color = "Main", Clear = { 0.1, 0.3 }, Neon = true },
		{ Mesh = "Pane", Count = 16, Life = { 0.7, 1.4 }, Size = { 1.5, 3, 0 }, Vary = 0.5, Radius = 4, Speed = { 25, 70 }, Spread = 180, Drag = 1.4, Gravity = 14, Spin = { -500, 500 }, Color = PEARL, Clear = { 0.2, 0.4 }, Extra = true },
		{ Mesh = "ShockRing", From = { 0.8, 2, 0.8 }, To = { 6, 1, 6 }, Time = 0.8, Ease = Style.Quint, Color = "Main", Clear = WAVE, Neon = true },
		{ Mesh = "ShockRing", At = 0.08, From = { 0.8, 2, 0.8 }, To = { 5, 1, 5 }, Time = 0.8, Ease = Style.Quint, Tilt = 35, Color = PEARL, Clear = FAINT, Neon = true },
		{ Bits = "Streak", Count = 44, Life = { 0.3, 0.6 }, Size = { 7, 5, 0 }, Speed = { 50, 120 }, Spread = 180, Drag = 2, Along = true, Color = PEARL, Glow = 0.4 },
	},
	-- A ring of the gate locks. Straight up is toward the camera.
	ShowLock = {
		{ Mesh = "RippleRing", From = { 1, 2, 1 }, To = { 1.5, 1, 1.5 }, Time = 0.6, Ease = Style.Quint, Color = PEARL, Clear = WAVE, Neon = true },
		{ Bits = "Sparkle", Count = 24, Life = { 0.4, 0.9 }, Size = { 1, 0.7, 0 }, Radius = 5, Surface = true, Speed = { 4, 14 }, Drag = 2, Color = BUTTER, Glow = 0.6 },
	},
	-- Stars all around, for as long as an animation and its reveal take.
	ShowStars = {
		{ Bits = "Sparkle", Count = 90, Life = { 5, 12 }, Size = { 0, 0.9, 0.9, 0 }, Vary = 0.5, Radius = 42, Speed = { 0, 0.4 }, Color = PEARL, ColorEnd = "Main", Glow = 0.7 },
		{ Bits = "Ember", Count = 60, Life = { 6, 14 }, Size = { 0, 0.35, 0.35, 0 }, Vary = 0.2, Radius = 42, Speed = { 0, 0.4 }, Color = PEARL, Glow = 0.7 },
	},
	-- The picture itself falls apart. Straight up is toward the camera, and a Scale of 1 is a screen 20 studs high.
	ShowWorldBreak = {
		{ Mesh = "Pane", Count = 46, Life = { 0.9, 1.9 }, Size = { 7, 6, 3, 0 }, Vary = 0.5, Radius = 15, Speed = { 6, 34 }, Spread = 100, Drag = 0.5, Gravity = 26, Spin = { -260, 260 }, Color = "Main", Clear = { 0.25, 0.35, 0.6 } },
		{ Bits = "Streak", Count = 40, Life = { 0.3, 0.6 }, Size = { 5, 4, 0 }, Radius = 8, Speed = { 30, 80 }, Spread = 100, Drag = 2, Along = true, Color = PEARL, Glow = 0.5 },
		{ Bits = "Shard", Count = 30, Life = { 0.8, 1.8 }, Size = { 1.4, 1, 0 }, Vary = 0.5, Radius = 12, Speed = { 6, 24 }, Spread = 180, Gravity = 22, Spin = { -300, 300 }, Color = PEARL, Glow = 0.4, Extra = true },
	},
	-- Glowing dust that floats up.
	ShowEmbers = {
		{ Bits = "Ember", Count = 60, Life = { 1.5, 4 }, Size = { 0, 0.7, 0.5, 0 }, Vary = 0.3, Radius = 12, Speed = { 0, 4 }, Gravity = -2, Color = "Main", ColorEnd = BUTTER, Glow = 0.7 },
	},
	-- Straight up is where it roars.
	ShowRoar = {
		{ Mesh = "ShockRing", From = { 0.4, 2, 0.4 }, To = { 5, 3, 5 }, Time = 0.9, Ease = Style.Quint, Color = PEARL, Clear = WAVE, Neon = true },
		{ Mesh = "ShockRing", At = 0.2, From = { 0.4, 2, 0.4 }, To = { 5, 3, 5 }, Time = 0.9, Ease = Style.Quint, Color = "Main", Clear = FAINT, Neon = true },
		{ Bits = "Streak", Count = 50, Life = { 0.4, 0.8 }, Size = { 5, 4, 0 }, Radius = 6, Surface = true, Speed = { 40, 90 }, Drag = 2, Along = true, Color = "Main", Glow = 0.5 },
		{ Bits = "Ember", Count = 50, Life = { 0.8, 2 }, Size = { 1, 0.7, 0 }, Vary = 0.4, Speed = { 20, 70 }, Spread = 70, Drag = 1.6, Color = "Main", ColorEnd = BUTTER, Glow = 0.6 },
	},
	-- One drop on still water.
	ShowDrop = {
		{ Mesh = "SplashCrown", Steps = { { 0.05, 0.02, 0.05 }, { 0.2, 0.26, 0.2 }, { 0.27, 0.26, 0.27 }, { 0.36, 0.01, 0.36 } }, Time = 0.6, Color = FOAM, Clear = WET },
		{ Mesh = "Droplet", Count = 5, Angle = { 180, 180 }, Life = { 0.4, 0.8 }, Size = { 0.6, 0.5, 0.1 }, Speed = { 8, 16 }, Spread = 25, Gravity = 24, Along = true, Color = PEARL },
	},
	-- The sea breaks open.
	ShowTide = {
		{ Mesh = "ShockRing", From = { 1, 1.5, 1 }, To = { 8, 1, 8 }, Time = 1.2, Ease = Style.Quint, Color = FOAM, Clear = WAVE },
		{ Mesh = "Droplet", Count = 40, Angle = { 180, 180 }, Life = { 1, 2 }, Size = { 2.4, 2, 0.2 }, Vary = 0.5, Radius = 9, Speed = { 26, 60 }, Spread = 50, Gravity = 36, Along = true, Color = "Main" },
		{ Mesh = "Puff", Count = 26, Life = { 0.9, 1.7 }, Size = { 2, 3.6, 0 }, Vary = 0.4, Radius = 11, Speed = { 16, 44 }, Spread = 60, Gravity = 34, Spin = { -200, 200 }, Color = FOAM },
		{ Bits = "Mist", Count = 14, Life = { 0.9, 1.8 }, Size = { 6, 14, 16 }, Radius = 12, Speed = { 4, 12 }, Spread = 90, Drag = 2, Clear = { 0.4, 0.65, 1 }, Color = FOAM, Extra = true },
	},

	-- Drops and mist that fall off the top of a water spout. It lasts.
	SpoutSpray = {
		{ Bits = "Ember", Rate = 26, Life = { 0.6, 1.1 }, Size = { 0.7, 0.5, 0 }, Vary = 0.3, Speed = { 6, 15 }, Spread = 75, Gravity = 26, Color = FOAM },
		{ Bits = "Mist", Rate = 7, Life = { 0.6, 1 }, Size = { 2, 5, 6 }, Speed = { 2, 7 }, Spread = 80, Drag = 1, Gravity = 8, Clear = { 0.5, 0.7, 1 }, Color = FOAM },
	},

	-- Petals of the cherry trees on The First Tide's islands, drifting by.
	ShowPetals = {
		{ Bits = "Leaf", Rate = 16, Life = { 4, 7 }, Size = { 0, 0.32, 0.32, 0 }, Vary = 0.35, Radius = 16, Speed = { 0.4, 1.6 }, Gravity = 0.3, Angle = { 0, 360 }, Spin = { -90, 90 }, Color = "Main" },
	},

	-- Around the catch for as long as it shows.
	ShineSoft = {
		{ Bits = "Sparkle", Rate = 4, Life = { 0.7, 1.2 }, Size = { 0, 1.2, 0 }, Radius = 6, Surface = true, Speed = { 0, 1 }, Color = "Main", Glow = 0.5 },
	},
	ShineStrong = {
		{ Bits = "Sparkle", Rate = 9, Life = { 0.7, 1.3 }, Size = { 0, 1.7, 0 }, Radius = 7, Surface = true, Speed = { 0, 1 }, Color = "Main", Glow = 0.5 },
		{ Bits = "Ember", Rate = 7, Life = { 1.4, 2.4 }, Size = { 0, 0.8, 0 }, Vary = 0.3, Radius = 7, Speed = { 0, 1 }, Gravity = -3, Color = "Main", ColorEnd = PEARL, Glow = 0.5 },
	},

	-- What drifts through the water of each region, around the hook. The names are the Layer of a region, without its number. --

	CoralReef = {
		{ Bits = "Bubble", Rate = 5, Life = { 2, 3.5 }, Size = { 0.3, 0.7, 0.8 }, Vary = 0.3, Radius = 16, Speed = { 0, 1 }, Gravity = -2.5, Clear = { 1, 0.2, 1 }, Color = FOAM },
	},
	KelpForest = {
		{ Bits = "Leaf", Rate = 4, Life = { 3, 5 }, Size = { 0.8, 1 }, Vary = 0.4, Radius = 18, Speed = { 0.5, 2 }, Spread = 180, Gravity = 0.5, Spin = { -60, 60 }, Clear = { 1, 0, 0, 1 }, Color = Palette.Map.Grass, ColorEnd = Palette.Map.Leaf },
	},
	SunkenCity = {
		{ Bits = "Ember", Rate = 6, Life = { 2.5, 4 }, Size = { 0, 0.5, 0.5, 0 }, Vary = 0.2, Radius = 17, Speed = { 0.2, 1 }, Spread = 180, Color = Palette.Map.Beacon, Glow = 0.4 },
	},
	MidnightZone = {
		{ Bits = "Glow", Rate = 7, Life = { 2, 3.5 }, Size = { 0, 1.3, 0 }, Vary = 0.5, Radius = 17, Speed = { 0.2, 1.4 }, Spread = 180, Color = Palette.WaterLight.MidnightZone.Lamp, ColorEnd = Palette.Glow, Glow = 1 },
	},
	TheAbyss = {
		{ Bits = "Shard", Rate = 4, Life = { 2.5, 4 }, Size = { 0, 0.9, 0 }, Vary = 0.4, Radius = 18, Speed = { 0.2, 1 }, Spread = 180, Spin = { -40, 40 }, Color = Palette.Rarity.Epic, ColorEnd = Palette.WaterLight.TheAbyss.Lamp, Glow = 0.3 },
	},
	VolcanicTrench = {
		{ Bits = "Ember", Rate = 11, Life = { 1.4, 2.6 }, Size = { 0.8, 0.6, 0 }, Vary = 0.4, Radius = 17, Speed = { 0.5, 2 }, Spread = 60, Gravity = -4, Spin = { -90, 90 }, Color = Palette.Butter, ColorEnd = Palette.Lure, Glow = 0.6 },
	},
	TheVoid = {
		{ Bits = "Sparkle", Rate = 7, Life = { 1.2, 2.4 }, Size = { 0, 1.1, 0 }, Vary = 0.5, Radius = 19, Speed = { 0, 0.5 }, Color = Palette.WaterLight.TheVoid.Lamp, ColorEnd = Palette.Rarity.Epic, Glow = 0.7 },
	},
	Unknown = {
		{ Bits = "Wisp", Rate = 5, Life = { 1.8, 3 }, Size = { 0.4, 1.8, 0.3 }, Vary = 0.5, Radius = 17, Speed = { 0.5, 2 }, Spread = 40, Gravity = -2, Clear = { 1, 0.25, 1 }, Color = Palette.WaterLight.Unknown.Lamp, Glow = 0.6 },
	},

	-- Ponds. Scale is 1 for a fish of 4 studs. ------------------------------------

	PondSplash = {
		{ Mesh = "SplashCrown", Steps = { { 0.12, 0.02, 0.12 }, { 0.3, 0.32, 0.3 }, { 0.38, 0.3, 0.38 }, { 0.48, 0.01, 0.48 } }, Time = 0.5, Turn = 25, Color = Palette.World.PondWater, Clear = WET },
		{ Mesh = "WaterColumn", At = 0.12, Steps = { { 0.08, 0.01, 0.08 }, { 0.12, 0.24, 0.12 }, { 0.1, 0.25, 0.1 }, { 0.18, 0.01, 0.18 } }, Time = 0.45, Color = FOAM, Clear = WET, Extra = true },
		{ Mesh = "RippleRing", From = { 0.15, 0.4, 0.15 }, To = { 0.85, 0.3, 0.85 }, Time = 0.7, Color = FOAM, Clear = WAVE },
		{ Mesh = "Droplet", Angle = { 180, 180 }, Count = 5, Life = { 0.35, 0.6 }, Size = { 0.7, 0.6, 0.1 }, Vary = 0.3, Speed = { 9, 17 }, Spread = 32, Gravity = 45, Along = true, Color = FOAM, Extra = true },
	},
} :: { [string]: { Layer } }

return Effects

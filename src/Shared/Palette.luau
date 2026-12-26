--!strict
-- Every shared color lives here. docs/agents/STYLE_GUIDE.md says what each one is for.
-- When you change one, update the guide in the same commit.

local hex = Color3.fromHex

local Palette = {}

Palette.Lure = hex("#FF7466") -- "look here": bobber and main button
Palette.Pearl = hex("#FFF6E9")
Palette.Butter = hex("#FFD66B") -- money
Palette.Glow = hex("#C8FFD4")
Palette.Ink = hex("#14183A")
Palette.Muted = hex("#5A5F8C")
Palette.Card = hex("#2B3266") -- cards on an Ink panel

-- Color at the top of each region.
Palette.Water = {
	SunnyShallows = hex("#7FDCD0"),
	KelpTangle = hex("#35A7A0"),
	WreckGraveyard = hex("#1F6F95"),
	WreckBottom = hex("#2A4B94"), -- bottom of region 3 until region 4 is built
	JellyGlow = hex("#4B3592"),
	BoneTrench = hex("#2A2A6B"),
	TheRedDeep = hex("#4A1420"),
}

Palette.Rarity = {
	Common = hex("#E4E7F2"),
	Uncommon = hex("#8FE3C0"),
	Rare = hex("#6FC3FF"),
	Epic = hex("#C79BFF"),
	Legendary = Palette.Butter,
	Mythic = Palette.Lure,
} :: { [string]: Color3 }

-- Gold and Frozen fish are this color. Text about a mutation is too.
Palette.Mutation = {
	Gold = hex("#FFC93C"),
	Frozen = hex("#A6DCFF"),
	Rainbow = hex("#FF9BE8"), -- only the text, the fish gets every color
} :: { [string]: Color3 }

Palette.World = {
	Sky = hex("#FFD8C9"),
	Foam = hex("#DFF7EE"),
	PondWater = hex("#4FC3C9"),
	Sand = hex("#FFE3B0"),
	Grass = hex("#8CCB7A"),
	Leaf = hex("#1F837F"),
	Wood = hex("#C98A5A"),
	WoodDark = hex("#7C4726"),
	CoralPink = hex("#F27FA5"),
}

-- The Beacon Falls map. The same colors are in .claude/skills/build-map/maps/beacon_falls.py.
Palette.Map = {
	Shallows = hex("#2BE8E0"),
	OpenWater = hex("#0A93D6"),
	DeepWater = hex("#053A78"),
	Falls = hex("#4FE6F5"),
	Foam = hex("#F5FFFA"),
	Grass = hex("#8EE03C"),
	Leaf = hex("#12A56E"),
	Cliff = hex("#4C80AB"),
	Sand = hex("#FFDC82"),
	Planks = hex("#E48F43"),
	Beacon = hex("#FFCE38"),
	Lantern = hex("#FFAA2B"),
}

Palette.Player = {
	Blue = hex("#5B9BE8"),
	Red = hex("#E85D5D"),
	Yellow = hex("#F4C95D"),
	Green = hex("#62C07A"),
	Purple = hex("#A77BE0"),
	Orange = hex("#F59A55"),
	Pink = hex("#FF86B8"),
}

-- Menus are filled from Top to Bottom, and Shadow is the hard edge below. Light fills get Ink text.
export type Fill = { Top: Color3, Bottom: Color3, Shadow: Color3, IsLight: boolean? }

-- For buttons and headers: the color itself, a little lighter at the top.
local function fill(color: Color3, isLight: boolean?): Fill
	return {
		Top = color:Lerp(Palette.Pearl, 0.15),
		Bottom = color,
		Shadow = color:Lerp(Palette.Ink, 0.5),
		IsLight = isLight,
	}
end

-- For cards of a rarity or a region: the color itself, a little darker at the bottom.
function Palette.cardFill(color: Color3): Fill
	return { Top = color, Bottom = color:Lerp(Palette.Ink, 0.2), Shadow = color:Lerp(Palette.Ink, 0.55) }
end

Palette.Ui = {
	Outline = Palette.Ink,
	TextOutline = Palette.Ink,
	Text = Palette.Pearl,
	TextShade = Palette.World.Sky, -- the bottom of titles, and small text

	Fills = {
		Lure = fill(Palette.Lure, true), -- the main button
		Cream = fill(Palette.Pearl, true), -- the other buttons
		Gold = fill(Palette.Butter, true), -- buying, money, My Creatures
		Green = fill(Palette.Player.Green), -- sell all, equip best, progress, rod shop
		Red = fill(Palette.Player.Red), -- close, sell
		Blue = fill(Palette.Player.Blue), -- index, equipped, pick up
		Gray = fill(Palette.Muted), -- can't be used now
		Panel = { Top = Palette.Ink:Lerp(Palette.Card, 0.4), Bottom = Palette.Ink, Shadow = Palette.Ink },
		Card = fill(Palette.Card),
		Well = { Top = Palette.Ink, Bottom = Palette.Ink, Shadow = Palette.Ink }, -- sunk in: bars and boxes
	} :: { [string]: Fill },

	Rarity = {} :: { [string]: Fill },
}
for name, color in Palette.Rarity do
	Palette.Ui.Rarity[name] = Palette.cardFill(color)
end

return Palette

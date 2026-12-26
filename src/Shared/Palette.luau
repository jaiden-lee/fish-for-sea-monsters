--!strict
-- Every shared color lives here. docs/agents/STYLE_GUIDE.md says what each one is for.
-- When you change one, update the guide in the same commit.

local hex = Color3.fromHex

local Palette = {}

Palette.Lure = hex("#FF7466") -- "look here": the bobber
Palette.Pearl = hex("#FFF6E9")
Palette.Butter = hex("#FFD66B")
Palette.Glow = hex("#C8FFD4")
Palette.Ink = hex("#14183A")

-- Color at the top of each region.
Palette.Water = {
	CoralReef = hex("#5FE3DC"),
	KelpForest = hex("#2FC3CB"),
	SunkenCity = hex("#17857F"),
	MidnightZone = hex("#1D5F93"),
	TheAbyss = hex("#3A2C86"),
	VolcanicTrench = hex("#141B4F"),
	TheVoid = hex("#4A1420"),
	Unknown = hex("#160C33"),
	Bottom = hex("#02161C"), -- the end of the last region
}

Palette.Rarity = {
	Common = hex("#D5DEE3"),
	Uncommon = hex("#6CC45A"),
	Rare = hex("#4FA3E8"),
	Epic = hex("#B884F5"),
	Legendary = hex("#FFC233"),
	Mythic = hex("#FF5F57"),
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
	Beam = hex("#C06E2E"),
	BeamDark = hex("#8E4A24"),
	Rope = hex("#F5D084"),
	Stone = hex("#A2C0D4"),
	Iron = hex("#4A5590"),
	IronLight = hex("#7480BD"), -- only on training anchors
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

-- Menus are flat: one color per box, and Shadow is the hard edge below a button.
-- Light fills have dark text without an outline, the others have outlined white text.
export type Fill = { Color: Color3, Shadow: Color3, Text: Color3, IsLight: boolean? }

local BARK = hex("#1F0E06")
local WHITE = hex("#FFFFFF")

local function fill(color: Color3, isLight: boolean?): Fill
	return {
		Color = color,
		Shadow = color:Lerp(BARK, 0.45),
		Text = if isLight then BARK else WHITE,
		IsLight = isLight,
	}
end

-- Every menu is dark ship wood with one deep accent color of its own, on its header and its buttons.
Palette.Ui = {
	Outline = BARK,
	TextOutline = BARK,
	Text = WHITE,
	TextShade = hex("#FFDDA8"), -- small text
	Rim = hex("#A5683C"), -- the line inside the outline of a panel

	Fills = {
		-- Wood
		Panel = fill(hex("#4A2713")),
		Card = fill(hex("#6B3C20")),
		Well = fill(hex("#2A1409")), -- sunk in: bars and boxes
		Wood = fill(hex("#A9652F")), -- close buttons, the equipped rod, and the slot of the rod
		-- Accents
		Red = fill(hex("#C2302B")), -- selling, leaving, and "NEW!"
		Green = fill(hex("#2E8B45")), -- the rod shop, everything that buys, and equip
		Orange = fill(hex("#D06A1C")), -- My Creatures and the fish limit
		Navy = fill(hex("#24508F")), -- the index
		Blue = fill(hex("#2F63AB")), -- training and its x2
		-- Any menu
		Gold = fill(hex("#FFC928"), true), -- money and rewards
		Gray = fill(hex("#8A7565")), -- can't be used now
	} :: { [string]: Fill },

	Rarity = {} :: { [string]: Fill }, -- deeper than the text, so cards match the accents
}
for name, color in Palette.Rarity do
	local hue, saturation, brightness = color:ToHSV()
	Palette.Ui.Rarity[name] = fill(Color3.fromHSV(hue, math.min(saturation * 1.2, 1), brightness * 0.82))
end
Palette.Ui.Rarity.Common = fill(hex("#5C7482")) -- slate, so every fish stands out on it

return Palette

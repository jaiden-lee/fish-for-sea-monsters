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
Palette.Marker = hex("#FFB000") -- the glowing ring at a spot that players can use
Palette.MarkerOnYellow = hex("#1E6BFF") -- the same ring on a yellow pad, where gold would not show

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

-- The light in each region. Shade is the color of the shade, Fog of what's far away, Tint covers the whole
-- picture, Sun is added where the sun hits, and Lamp shines on the hook and the fish.
Palette.WaterLight = {
	CoralReef = { Shade = hex("#A6CFD6"), Fog = hex("#6FE6E0"), Tint = hex("#FFFBEF"), Sun = hex("#3A2A10"), Lamp = hex("#FFFFFF") },
	KelpForest = { Shade = hex("#6FA58C"), Fog = hex("#2FA88F"), Tint = hex("#FBFFE8"), Sun = hex("#6A5A14"), Lamp = hex("#FFFFFF") },
	SunkenCity = { Shade = hex("#6A9A9C"), Fog = hex("#17646C"), Tint = hex("#FFF1D8"), Sun = hex("#5A3C10"), Lamp = hex("#FFC46B") },
	MidnightZone = { Shade = hex("#9A92DC"), Fog = hex("#2A3C96"), Tint = hex("#F6EFFF"), Sun = hex("#000000"), Lamp = hex("#FFB8F0") },
	TheAbyss = { Shade = hex("#9A96AE"), Fog = hex("#35305E"), Tint = hex("#EEF0FF"), Sun = hex("#000000"), Lamp = hex("#A8F2FF") },
	VolcanicTrench = { Shade = hex("#BC8E84"), Fog = hex("#5E2418"), Tint = hex("#FFEFE2"), Sun = hex("#000000"), Lamp = hex("#FFA65A") },
	TheVoid = { Shade = hex("#A892CC"), Fog = hex("#2E1B50"), Tint = hex("#F6F0FF"), Sun = hex("#000000"), Lamp = hex("#CFE9FF") },
	Unknown = { Shade = hex("#7FB8AA"), Fog = hex("#14483F"), Tint = hex("#EAFFF4"), Sun = hex("#000000"), Lamp = hex("#A6FFDA") },
}

Palette.Rarity = {
	Common = hex("#D5DEE3"),
	Uncommon = hex("#6CC45A"),
	Rare = hex("#4FA3E8"),
	Epic = hex("#B884F5"),
	Legendary = hex("#FFC233"),
	Mythic = hex("#FF5F57"),
	-- Proposed
	Ascended = hex("#FF8A2B"),
	Divine = hex("#FFF0A6"),
	Celestial = hex("#7C86FF"),
	Eternal = hex("#C4FF45"),
	Secret = hex("#2EF2D0"),
	Forgotten = hex("#FF4FA8"),
} :: { [string]: Color3 }

-- Fish with one of the first five are this color. Text about a mutation is too.
Palette.Mutation = {
	Gold = hex("#FFC93C"),
	Frozen = hex("#A6DCFF"),
	Jade = hex("#3FD98A"),
	Ruby = hex("#FF3B5C"),
	Diamond = hex("#D6F6FF"),
	Rainbow = hex("#FF9BE8"), -- only the text, the fish gets every color
	-- From the weather. The text and the effects around the fish
	Rainy = hex("#5CB8FF"),
	Windy = hex("#A8F0D0"),
	Snowy = hex("#F2FAFF"),
	Lightning = hex("#FFE94A"),
	Starry = hex("#C9A2FF"),
} :: { [string]: Color3 }

-- What each weather does to the light: Tint covers the whole picture, Sky is the color far away, and Cloud the clouds.
Palette.Weather = {
	Rain = { Tint = hex("#F0F6FF"), Sky = hex("#BFE4FA"), Cloud = hex("#CFDFF0") },
	Wind = { Tint = hex("#F2FBEF"), Sky = hex("#CDEFE6"), Cloud = hex("#F2FBFF") },
	Snow = { Tint = hex("#F2F8FF"), Sky = hex("#DDEBFA"), Cloud = hex("#DCE8F5") },
	Thunder = { Tint = hex("#DDE2F8"), Sky = hex("#A3B4E0"), Cloud = hex("#8C99C8") },
	Stars = { Tint = hex("#E0D2FF"), Sky = hex("#B49CF0"), Cloud = hex("#B8A4F0") },
}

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
	Income = hex("#9BF25A"), -- what a fish earns, in the hotbar, the backpack and over the player's hand
	Rim = hex("#A5683C"), -- the line inside the outline of a panel
	fillOf = fill, -- for a color from outside the menus, such as the water of a region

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
		-- The weather, only while it's there
		Rain = fill(hex("#2C6E9E")),
		Wind = fill(hex("#2F7F6B")),
		Snow = fill(hex("#5F86AD")),
		Thunder = fill(hex("#4B4A8F")),
		Stars = fill(hex("#6B3FA0")),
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

-- The anchor stations: two colors of rope that take turns, and the pad the player stands on. With Glow the first color of the rope glows.
-- Every other color is in the models, see the stud-modeling skill.
Palette.Stations = {
	Dockside = { Rope = hex("#EBC98A"), Rope2 = hex("#B98A4E"), Pad = hex("#F0808A"), Glow = false },
	Bamboo = { Rope = hex("#E8D28C"), Rope2 = hex("#6E9A22"), Pad = hex("#A6E06A"), Glow = false },
	Lifeguard = { Rope = hex("#FFF6E9"), Rope2 = hex("#E0333A"), Pad = hex("#E85D5D"), Glow = false },
	Marina = { Rope = hex("#FFF6E9"), Rope2 = hex("#2467D6"), Pad = hex("#4C8DF0"), Glow = false },
	Canopy = { Rope = hex("#EBC98A"), Rope2 = hex("#5E9A3C"), Pad = hex("#9BD98A"), Glow = false },
	Driftglass = { Rope = hex("#7DF0F0"), Rope2 = hex("#B9C3D1"), Pad = hex("#4FE0E6"), Glow = false },
	Salvage = { Rope = hex("#C4622D"), Rope2 = hex("#6B5A55"), Pad = hex("#E8693A"), Glow = false },
	Regalia = { Rope = hex("#F2C23A"), Rope2 = hex("#137A54"), Pad = hex("#1FA873"), Glow = false },
	Afterglow = { Rope = hex("#FF3FA4"), Rope2 = hex("#2E2A66"), Pad = hex("#FF5DB4"), Glow = true },
	Moonrise = { Rope = hex("#FFB93D"), Rope2 = hex("#7C82D9"), Pad = hex("#B49CF0"), Glow = true },
	Pressure = { Rope = hex("#F5B731"), Rope2 = hex("#3B5A9A"), Pad = hex("#F5C731"), Glow = false },
	Rift = { Rope = hex("#4DF5C0"), Rope2 = hex("#30343F"), Pad = hex("#4DF5C0"), Glow = true },
	Foundry = { Rope = hex("#FFA51F"), Rope2 = hex("#8E4822"), Pad = hex("#E8743A"), Glow = true },
	Glacier = { Rope = hex("#7AD4FA"), Rope2 = hex("#4FA6E0"), Pad = hex("#A9E2FA"), Glow = true },
	Tempest = { Rope = hex("#FFD91F"), Rope2 = hex("#2A2C36"), Pad = hex("#FFD91F"), Glow = true },
	Magma = { Rope = hex("#FF6A1A"), Rope2 = hex("#3B2B2E"), Pad = hex("#E8503A"), Glow = true },
	Supernova = { Rope = hex("#FFB52E"), Rope2 = hex("#C92A2F"), Pad = hex("#D9343A"), Glow = true },
	Void = { Rope = hex("#B565FF"), Rope2 = hex("#33254F"), Pad = hex("#9A4FE8"), Glow = true },
	EventHorizon = { Rope = hex("#C06BFF"), Rope2 = hex("#1D1638"), Pad = hex("#A65BF0"), Glow = true },
	FirstLight = { Rope = hex("#FFC23D"), Rope2 = hex("#E9C8FF"), Pad = hex("#F6D9FF"), Glow = true },
} :: { [string]: { Rope: Color3, Rope2: Color3, Pad: Color3, Glow: boolean } }

return Palette

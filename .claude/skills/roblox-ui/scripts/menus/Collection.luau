--!strict
-- My Creatures and the Creature Index.

return function(Kit: any, UiStyle: any, Palette: any): { ScreenGui }
	local Ui = Palette.Ui

	-- My Creatures -------------------------------------------------------------
	-- CreaturesController places the big parts, because this panel is shorter on small screens.
	local creatures = Kit.gui("CreaturesGui", 5)
	creatures.Enabled = false
	local panel = Kit.panel(creatures, 420, 640)
	panel.Shape:Destroy()
	local top = Kit.group(panel, "Top", 0, 0, 420, 98, { ZIndex = 3 })
	Kit.header(top, 58, "Gold", "My Creatures", false)
	Kit.icon(top.Header, "Icon", 352, 2, 54, "Fish", { Rotation = -8 })
	Kit.text(top, "Heading", 20, 67, 124, 24, "On your plot", { Align = "Left" })
	Kit.text(top, "Count", 154, 67, 120, 24, "0/6", { Align = "Left", Color = Ui.TextShade })
	Kit.list(panel, "List", 8, 96, 404, 464, 10)
	Kit.text(panel, "Empty", 20, 130, 380, 24, "No creatures here yet", { Props = { Visible = false } })
	Kit.button(panel, "EquipBest", 14, 568, 392, 58, "Green", "Equip best", { Sweep = true, Props = { ZIndex = 4 } })
	local tab = Kit.button(panel, "Tab", -66, 280, 56, 76, "Red", nil, { Round = 14 })
	Kit.icon(tab.Face, "Icon", 4, 2, 48, "Fish")
	Kit.text(tab.Face, "Arrow", 8, 44, 40, 28, "<", { Stroke = 0.1 })

	local creatureCard = Kit.fishCard(creatures, 392, 112, 146)
	Kit.button(creatureCard, "PickUp", 266, 32, 114, 48, "Blue", "Pick up", { Pad = 3, Props = { ZIndex = 4 } })

	-- Creature Index -----------------------------------------------------------
	local index = Kit.gui("IndexGui", 8)
	index.Enabled = false
	local book = Kit.panel(index, 920, 580)
	Kit.header(book, 64, "Blue", "Creature Index", true)
	Kit.icon(book.Header, "Icon", 318, 1, 60, "Book", { Rotation = 6 })
	Kit.list(book, "List", 10, 70, 674, 450, 14)
	Kit.bar(book, "Total", 16, 532, 662, 34, "Green")

	local selected = Kit.box(book, "Selected", 696, 80, 210, 486, "Card", { Round = 18, Outline = 3, StudTransparency = 0.88 })
	local square = Kit.box(selected, "Square", 12, 12, 186, 186, Ui.Rarity.Common, { Round = 16, Outline = 3, Tile = 24, Props = { ZIndex = 3 } })
	local rays = Kit.make("ImageLabel", square, "Rays", 3, 3, 180, 180, { BackgroundTransparency = 1, Image = UiStyle.Images.Rays, ImageTransparency = 0.6, ZIndex = 2 })
	rays:AddTag("UiSpin")
	Kit.pop(Kit.picture(square, 5, 5, 176))
	Kit.text(selected, "CreatureName", 8, 212, 194, 38, "???", { Fill = Kit.TITLE, Stroke = 0.1 })
	Kit.text(selected, "Rarity", 8, 254, 194, 28, "Common", { Stroke = 0.1 })
	Kit.text(selected, "Heading", 8, 312, 194, 22, "Lives in", { Color = Ui.TextShade })
	local home = Kit.box(selected, "Region", 14, 342, 182, 62, "Blue", { Round = 14, Outline = 3, Shine = true, Props = { ZIndex = 3 } })
	Kit.text(home, "Label", 8, 8, 166, 46, "", { Stroke = 0.1, Props = { TextWrapped = true } })
	Kit.icon(selected, "Icon", 75, 414, 60, "Bubble", { ImageTransparency = 0.6, Rotation = 10 })

	-- IndexController sets how tall a region is, from its number of rows.
	local region = Kit.group(index, "RegionTemplate", 0, 0, 660, 172, { Visible = false })
	region.Size = UDim2.fromScale(0.985, 1)
	Kit.shape(region, Enum.DominantAxis.Width)
	local tile = Kit.box(region, "Tile", 0, 0, 140, 172, "Blue", { Round = 16, Outline = 3, Shine = true, Props = { ZIndex = 3 } })
	Kit.text(tile, "RegionName", 8, 16, 124, 70, "Region", { Stroke = 0.1, Max = 30, Props = { TextWrapped = true } })
	Kit.text(tile, "Percent", 8, 122, 124, 34, "0%", { Stroke = 0.1, Fill = Kit.TITLE })
	local cards = Kit.group(region, "Cards", 152, 0, 508, 128)
	local grid = Instance.new("UIGridLayout")
	grid.Name = "Grid"
	grid.SortOrder = Enum.SortOrder.LayoutOrder
	grid.Parent = cards
	Kit.bar(region, "Progress", 152, 142, 508, 28, "Green")

	local card = Kit.make("TextButton", index, "CardTemplate", 0, 0, 118, 128, { BackgroundTransparency = 1, Visible = false })
	card:AddTag("UiButton")
	local face = Kit.box(card, "Face", 0, 0, 118, 128, Ui.Rarity.Common, { Round = 14, Outline = 3, Tile = 22 })
	Kit.pop(face)
	Kit.border(face, "SelectedOutline", 4, Ui.Text, "Outer", { ZIndex = 5, Enabled = false })
	Kit.picture(face, 15, 18, 88)
	Kit.text(face, "CreatureName", 5, 5, 108, 21, "???", { Stroke = 0.1, Props = { ZIndex = 4 } })
	Kit.text(face, "Rarity", 5, 103, 108, 19, "Common", { Stroke = 0.1, Props = { ZIndex = 4 } })

	return { creatures, index }
end

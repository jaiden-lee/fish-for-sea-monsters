--!strict
-- Depth and doubloons, the Shop and Index buttons, the hotbar and backpack, and the layer for flying coins.

return function(Kit: any, UiStyle: any, Palette: any): { ScreenGui }
	local Ui = Palette.Ui
	local gold = Ui.Fills.Gold.Color

	-- Depth and doubloons -----------------------------------------------------
	-- The depth is a button that expands into Regions, to pick where to fish. RegionController paints both.
	local stats = Kit.gui("StatsGui", 4) -- over the Shop and Index buttons
	local root = Kit.root(stats, "Root", 290, 142, 0.014, 0.98, Vector2.new(0, 1))

	local depth = Kit.button(root, "Depth", 0, 0, 250, 76, "Navy", nil, { Round = 18 })
	Kit.icon(depth.Face, "Icon", 8, 10, 56, "Anchor")
	Kit.text(depth.Face, "Label", 72, 6, 134, 38, "...", { Align = "Left", Stroke = 0.1 })
	Kit.text(depth.Face, "Small", 72, 43, 134, 25, "", { Align = "Left", Color = Ui.TextShade, Stroke = 0.1 })
	Kit.text(depth.Face, "Arrow", 206, 20, 36, 36, ">", { Stroke = 0.1 })

	local regions = Kit.box(root, "Regions", 0, 0, 372, 430, "Panel", {
		Round = 22, Outline = 5, Rim = 2.5, RimColor = Ui.Rim, RimTransparency = 0, Tile = 32, StudTransparency = 0.9,
		Props = { Active = true, Visible = false, ZIndex = 8 },
	})
	Kit.shape(regions)
	Kit.pop(regions)
	Kit.header(regions, 58, "Blue", "Fish in...", false)
	local grid = Kit.group(regions, "Grid", 8, 66, 356, 356, { ZIndex = 3 })
	local cells = Instance.new("UIGridLayout")
	cells.CellSize = UDim2.fromScale(0.5, 0.25)
	cells.CellPadding = UDim2.new()
	cells.SortOrder = Enum.SortOrder.LayoutOrder
	cells.Parent = grid
	local region = Kit.button(grid, "RegionTemplate", 0, 0, 168, 79, "Gray", nil, { Pad = 5, Round = 16, Props = { Visible = false } })
	Kit.text(region.Face, "Label", 8, 10, 152, 34, "", { Stroke = 0.1 })
	Kit.text(region.Face, "Small", 8, 45, 152, 23, "", { Color = Ui.TextShade, Stroke = 0.1 })

	local money = Kit.group(root, "Money", 0, 88, 290, 52)
	Kit.pop(Kit.icon(money, "Icon", 0, 0, 52, "Coins"))
	Kit.text(money, "Amount", 60, 4, 230, 44, "...", { Align = "Left", Color = gold, Stroke = 0.1 })
	Kit.text(root, "SpentTemplate", 170, 90, 120, 40, "", { Align = "Left", Color = Palette.Rarity.Mythic, Stroke = 0.1, Props = { Visible = false, ZIndex = 6 } })

	-- Shop and Index ----------------------------------------------------------
	local menu = Kit.gui("MenuGui", 3)
	local buttons = Kit.root(menu, "Root", 124, 236, 0.012, 0.5, Vector2.new(0, 0.5))
	for order, look in { { "Shop", "Red", "Cart", 5 }, { "Index", "Navy", "Book", -6 } } do
		local button = Kit.button(buttons, look[1] .. "Button", 4, 18 + (order - 1) * 118, 98, 94, look[2], nil, { Round = 20, Sweep = true })
		Kit.icon(button.Face, "Icon", 12, -17, 74, look[3], { Rotation = look[4] })
		Kit.text(button.Face, "Label", 4, 57, 90, 33, look[1], { Stroke = 0.1 })
	end
	local badge = Kit.box(buttons.IndexButton, "NewBadge", 62, -12, 56, 26, "Red", { Round = 9, Outline = 3, Rim = 2, Studs = false, Props = { Rotation = 4, ZIndex = 5, Visible = false } })
	Kit.text(badge, "Label", 4, 3, 48, 20, "NEW!", { Stroke = 0.1 })
	Kit.pop(badge)

	-- Hotbar and backpack -----------------------------------------------------
	local backpack = Kit.gui("BackpackGui", 4)
	local bag = Kit.root(backpack, "Root", 716, 416, 0.5, 0.985, Vector2.new(0.5, 1))
	local hotbar = Kit.group(bag, "Hotbar", 0, 348, 716, 68)
	local layout = Instance.new("UIListLayout")
	layout.FillDirection = Enum.FillDirection.Horizontal
	layout.HorizontalAlignment = Enum.HorizontalAlignment.Center
	layout.VerticalAlignment = Enum.VerticalAlignment.Center
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Padding = UDim.new(8 / 716, 0)
	layout.Parent = hotbar

	local panel = Kit.box(bag, "Panel", 0, 0, 716, 336, "Panel", {
		Round = 20, Outline = 4, Rim = 2, RimColor = Ui.Rim, RimTransparency = 0, StudTransparency = 0.9,
		Props = { Visible = false, Active = true },
	})
	Kit.pop(panel)
	Kit.text(panel, "Title", 18, 9, 220, 34, "Backpack", { Align = "Left", Stroke = 0.1 })
	Kit.text(panel, "Count", 210, 16, 150, 22, "", { Align = "Left", Color = Ui.TextShade })
	local searchBox = Kit.box(panel, "SearchBox", 430, 10, 220, 34, "Well", { Round = 12, Outline = 3, RimTransparency = 0.75, Studs = false })
	local search = Kit.make("TextBox", searchBox, "Search", 12, 5, 196, 24, {
		BackgroundTransparency = 1, Font = Enum.Font.FredokaOne, Text = "", TextScaled = true, ClearTextOnFocus = false,
		PlaceholderText = "Search...", PlaceholderColor3 = Ui.Fills.Gray.Color, TextColor3 = Ui.Text, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 3,
	})
	local limit = Instance.new("UITextSizeConstraint")
	limit.MaxTextSize = 90
	limit.Parent = search
	local close = Kit.button(panel, "Close", 664, 8, 40, 38, "Wood", nil, { Pad = 21, Round = 10, Props = { ZIndex = 5 } })
	Kit.icon(close.Face, "Icon", 9, 8, 22, "Close")

	local list = Kit.list(panel, "List", 10, 54, 696, 272, 0)
	list.Layout:Destroy()
	local grid = Instance.new("UIGridLayout")
	grid.Name = "Grid"
	grid.CellSize = UDim2.fromScale(0.153, 1)
	grid.CellPadding = UDim2.fromScale(0.0125, 0.032)
	grid.SortOrder = Enum.SortOrder.LayoutOrder
	grid.Parent = list
	local cell = Instance.new("UIAspectRatioConstraint")
	cell.AspectRatio = 106 / 108
	cell.Parent = grid

	-- Both are copied into the lists above, so their sizes are for there.
	local function item(name: string, w: number, h: number, round: number): any
		local button = Kit.make("TextButton", backpack, name, 0, 0, w, h, { BackgroundTransparency = 1, Visible = false })
		button:AddTag("UiButton")
		local face = Kit.box(button, "Face", 0, 0, w, h, "Panel", { Round = round, Outline = 3, Rim = 2, RimTransparency = 0.6, Tile = 20 })
		Kit.pop(face)
		Kit.border(face, "HeldOutline", 4, Ui.Text, "Outer", { ZIndex = 5, Enabled = false })
		return button
	end
	local slot = item("SlotTemplate", 64, 64, 14)
	slot.Size = UDim2.fromScale(64 / 716, 64 / 68)
	Kit.shape(slot)
	Kit.border(slot.Face, "DropOutline", 5, gold, "Outer", { ZIndex = 6, Enabled = false })
	Kit.picture(slot.Face, 3, 5, 58)
	Kit.text(slot.Face, "Number", 5, 2, 20, 20, "1", { Align = "Left", Stroke = 0.1, Props = { ZIndex = 5 } })
	Kit.text(slot.Face, "Income", 17, 3, 45, 15, "", { Align = "Right", Color = Ui.Income, Stroke = 0.12, Props = { ZIndex = 5 } })
	Kit.text(slot.Face, "MutationAbove", 3, 34, 58, 14, "", { Stroke = 0.12, Props = { ZIndex = 5 } })
	Kit.text(slot.Face, "Mutation", 3, 47, 58, 14, "", { Stroke = 0.12, Props = { ZIndex = 5 } })

	local card = item("CardTemplate", 106, 108, 16)
	Kit.picture(card.Face, 20, 4, 66)
	Kit.text(card.Face, "Mutation", 6, 4, 94, 17, "", { Align = "Left", Stroke = 0.1, Props = { ZIndex = 4 } })
	Kit.text(card.Face, "MutationBelow", 6, 20, 94, 17, "", { Align = "Left", Stroke = 0.1, Props = { ZIndex = 4 } })
	Kit.text(card.Face, "FishName", 3, 63, 100, 24, "", { Stroke = 0.1, Props = { ZIndex = 4 } })
	local earns = Kit.money(card.Face, "Money", 3, 86, 100, 18)
	earns.ZIndex = 4
	earns.Amount.TextColor3 = Ui.Income

	-- Coins that fly to the doubloons -----------------------------------------
	local effects = Kit.gui("EffectsGui", 20)
	Kit.icon(effects, "CoinTemplate", 0, 0, 36, "Coin", { Visible = false })

	return { stats, menu, backpack, effects }
end

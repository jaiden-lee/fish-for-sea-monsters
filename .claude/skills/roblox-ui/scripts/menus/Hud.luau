--!strict
-- The index button, depth and doubloons, the hotbar and backpack, and the layer for flying coins.

return function(Kit: any, UiStyle: any, Palette: any): { ScreenGui }
	local Ui = Palette.Ui
	local gold = Ui.Fills.Gold

	-- Depth and doubloons -----------------------------------------------------
	local stats = Kit.gui("StatsGui", 3)
	local root = Kit.root(stats, "Root", 290, 218, 0.014, 0.975, Vector2.new(0, 1))

	local index = Kit.button(root, "IndexButton", 4, 4, 88, 84, "Blue", nil, { Round = 18, Sweep = true })
	Kit.icon(index.Face, "Book", 13, -14, 62, "Book", { Rotation = -6 })
	Kit.text(index.Face, "Label", 4, 50, 80, 30, "Index", { Stroke = 0.1 })
	local badge = Kit.box(index, "NewBadge", 56, -12, 56, 26, "Lure", { Round = 9, Outline = 3, Rim = 2, Studs = false, Props = { Rotation = 4, ZIndex = 5, Visible = false } })
	Kit.text(badge, "Label", 4, 3, 48, 20, "NEW!", { Stroke = 0.1 })
	Kit.pop(badge)

	local depth = Kit.group(root, "Depth", 0, 106, 290, 52)
	Kit.icon(depth, "Icon", 0, 0, 52, "Anchor")
	Kit.text(depth, "Amount", 60, 4, 230, 44, "...", { Align = "Left", Fill = { Top = Palette.Pearl, Bottom = Palette.Water.SunnyShallows, Shadow = Palette.Ink }, Stroke = 0.1 })

	local money = Kit.group(root, "Money", 0, 164, 290, 52)
	Kit.pop(Kit.icon(money, "Icon", 0, 0, 52, "Coins"))
	Kit.text(money, "Amount", 60, 4, 230, 44, "...", { Align = "Left", Fill = gold, Stroke = 0.1 })
	Kit.text(root, "SpentTemplate", 170, 166, 120, 40, "", { Align = "Left", Color = Ui.Fills.Red.Top, Stroke = 0.1, Props = { Visible = false, ZIndex = 6 } })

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
		Round = 20, Outline = 4, Rim = 2, RimColor = Palette.Muted, RimTransparency = 0, StudTransparency = 0.9,
		Props = { BackgroundTransparency = 0.15, Visible = false, Active = true },
	})
	Kit.pop(panel)
	Kit.text(panel, "Title", 18, 9, 220, 34, "Backpack", { Align = "Left", Fill = Kit.TITLE, Stroke = 0.1 })
	Kit.text(panel, "Count", 210, 16, 150, 22, "", { Align = "Left", Color = Ui.TextShade })
	local searchBox = Kit.box(panel, "SearchBox", 430, 10, 220, 34, "Well", { Round = 12, Outline = 3, RimTransparency = 0.75, Studs = false })
	local search = Kit.make("TextBox", searchBox, "Search", 12, 5, 196, 24, {
		BackgroundTransparency = 1, Font = Enum.Font.FredokaOne, Text = "", TextScaled = true, ClearTextOnFocus = false,
		PlaceholderText = "Search...", PlaceholderColor3 = Ui.Fills.Gray.Top, TextColor3 = Ui.Text, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 3,
	})
	local limit = Instance.new("UITextSizeConstraint")
	limit.MaxTextSize = 90
	limit.Parent = search
	local close = Kit.button(panel, "Close", 664, 8, 40, 38, "Red", nil, { Pad = 21, Round = 10, Props = { ZIndex = 5 } })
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
	Kit.border(slot.Face, "DropOutline", 5, Palette.Lure, "Outer", { ZIndex = 6, Enabled = false })
	Kit.picture(slot.Face, 3, 5, 58)
	Kit.text(slot.Face, "Number", 5, 2, 20, 20, "1", { Align = "Left", Stroke = 0.1, Props = { ZIndex = 5 } })

	local card = item("CardTemplate", 106, 108, 16)
	Kit.picture(card.Face, 19, 0, 68)
	Kit.text(card.Face, "FishName", 3, 61, 100, 25, "", { Stroke = 0.1, Props = { ZIndex = 4 } })
	Kit.text(card.Face, "Info", 3, 85, 100, 19, "", { Stroke = 0.1, Color = Ui.TextShade, Props = { ZIndex = 4 } })

	-- Coins that fly to the doubloons -----------------------------------------
	local effects = Kit.gui("EffectsGui", 20)
	Kit.icon(effects, "CoinTemplate", 0, 0, 36, "Coin", { Visible = false })

	return { stats, backpack, effects }
end

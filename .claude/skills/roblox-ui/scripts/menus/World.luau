--!strict
-- The labels over fish and ponds, and the two upgrade signs in front of every pond.
-- The signs are parts of the map, so their screens are filled in place.

local Workspace = game:GetService("Workspace")

return function(Kit: any, _: any, Palette: any): { ScreenGui }
	local Ui = Palette.Ui

	local collection = Kit.gui("CollectionGui", 4)
	local function billboard(name: string, width: number, height: number, distance: number): any
		local gui = Instance.new("BillboardGui")
		gui.Name = name
		gui.Size = UDim2.fromScale(width, height) -- studs
		gui.MaxDistance = distance
		gui.LightInfluence = 0
		gui.Enabled = false
		gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
		gui.Parent = collection
		Kit.setDesign(gui, width * 40, height * 40)
		return gui
	end

	local fish = billboard("FishLabel", 9, 3.6, 110)
	Kit.text(fish, "Title", 0, 0, 360, 60, "", { Max = 100, Stroke = 0.1 })
	Kit.text(fish, "Subtitle", 0, 60, 360, 36, "", { Max = 100, Stroke = 0.1 })
	Kit.money(fish, "Money", 0, 97, 360, 47)

	-- Over the fish in a player's hand. The lines are at the bottom, so there's no gap without a mutation.
	local held = billboard("HeldLabel", 6, 2.8, 80)
	local lines = Kit.group(held, "Lines", 0, 0, 240, 112)
	local stack = Instance.new("UIListLayout")
	stack.SortOrder = Enum.SortOrder.LayoutOrder
	stack.HorizontalAlignment = Enum.HorizontalAlignment.Center
	stack.VerticalAlignment = Enum.VerticalAlignment.Bottom
	stack.Parent = lines
	Kit.text(lines, "Mutation", 0, 0, 240, 23, "", { Max = 100, Stroke = 0.1, Props = { LayoutOrder = 1 } })
	Kit.text(lines, "Title", 0, 0, 240, 36, "", { Max = 100, Stroke = 0.1, Props = { LayoutOrder = 2 } })
	Kit.text(lines, "SizeName", 0, 0, 240, 23, "", { Max = 100, Stroke = 0.1, Props = { LayoutOrder = 3 } })
	local earns = Kit.money(lines, "Money", 0, 0, 240, 28)
	earns.LayoutOrder = 4
	earns.Amount.TextColor3 = Ui.Income

	-- Over the player's own training spot. SpotMarker shows it.
	local spot = billboard("SpotLabel", 6.5, 6.5, 300)
	local badge = Kit.box(spot, "Badge", 46, 0, 168, 168, "Blue", { Round = 44, Outline = 10, Rim = 6, Tile = 24, StudTransparency = 0.85 })
	Kit.icon(badge, "Icon", 17, 17, 134, "Anchor", { Rotation = -8 })
	Kit.text(spot, "Title", 0, 180, 260, 78, "Train", { Max = 100, Stroke = 0.1 })

	local sign = billboard("OwnerSign", 16, 11, 300)
	Kit.text(sign, "Title", 0, 0, 640, 84, "", { Max = 100, Stroke = 0.1 })
	local avatar = Kit.make("ImageLabel", sign, "Avatar", 212, 100, 216, 216, { BackgroundColor3 = Ui.Fills.Blue.Color, ZIndex = 3 })
	Kit.shape(avatar)
	Kit.corner(avatar, 108)
	Kit.border(avatar, "Outline", 16, Ui.Outline, "Outer")
	Kit.border(avatar, "Ring", 9, Ui.Text, "Outer", { ZIndex = 2 })
	Kit.money(sign, "Money", 0, 334, 640, 104)

	Kit.text(collection, "PlaceHint", 260, 566, 760, 42, "", { Stroke = 0.1, Props = { Visible = false } })
	-- Below the teleport buttons and the messages at the top.
	local notYours = Kit.text(collection, "NotYours", 340, 232, 600, 76, "Not your plot!", { Color = Palette.Rarity.Mythic, Stroke = 0.1, Props = { Visible = false } })
	Kit.pop(notYours)

	for _, pond in (Workspace :: any).Map.Ponds:GetChildren() do
		for name, look in { FishLimitSign = { "Fish limit", "Orange", "Fish" }, TrainingSign = { "Training", "Blue", "Anchor" } } do
			local gui = pond[name].Board.Gui
			local upgrade = gui.Button:GetAttribute("Upgrade")
			gui:ClearAllChildren()
			Kit.setDesign(gui, 416, 216)
			gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
			Kit.box(gui, "Back", 10, 10, 396, 196, "Panel", { Round = 20, Outline = 5, Rim = 3, Tile = 30, StudTransparency = 0.88 })
			local header = Kit.box(gui, "Header", 10, 10, 396, 56, look[2], { Round = 20, Outline = 5, Rim = 3, Tile = 28, Props = { ZIndex = 2 } })
			Kit.icon(header, "Icon", 6, -8, 70, look[3], { Rotation = -8 })
			Kit.text(gui, "Title", 86, 17, 300, 42, look[1], { Stroke = 0.1, Props = { ZIndex = 3 } })
			Kit.text(gui, "Amount", 24, 72, 368, 56, "", { Max = 60, Stroke = 0.1, Props = { ZIndex = 3 } })
			local button = Kit.button(gui, "Button", 88, 134, 240, 58, "Green", nil, { Sweep = true, Props = { ZIndex = 4 } })
			Kit.money(button.Face, "Money", 10, 8, 220, 42)
			button:SetAttribute("Upgrade", upgrade)
			button:AddTag("UpgradeButton")
		end
	end

	return { collection }
end

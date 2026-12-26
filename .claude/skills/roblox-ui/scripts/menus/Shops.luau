--!strict
-- The sell shop, the rod shop and the Welcome Back message.

return function(Kit: any, UiStyle: any, Palette: any): { ScreenGui }
	local Ui = Palette.Ui

	-- Sell shop ----------------------------------------------------------------
	local sell = Kit.gui("SellGui", 8)
	sell.Enabled = false
	local panel = Kit.panel(sell, 540, 500)
	Kit.header(panel, 64, "Red", "Sell Fish", true)
	Kit.icon(panel.Header, "Icon", 196, 3, 56, "Coins", { Rotation = -6 })
	local value = Kit.box(panel, "Value", 16, 78, 508, 86, "Card", { Round = 16, Outline = 3, Shine = true, StudTransparency = 0.88, Props = { ZIndex = 3 } })
	Kit.text(value, "Heading", 16, 10, 220, 24, "Backpack value", { Align = "Left" })
	Kit.money(value, "Money", 16, 38, 230, 38, "Left")
	Kit.button(value, "SellAll", 262, 12, 232, 58, "Green", "Sell all", { Pad = 8, Sweep = true, Props = { ZIndex = 4 } })
	Kit.text(panel, "Heading", 20, 172, 96, 24, "Backpack", { Align = "Left" })
	Kit.text(panel, "Count", 124, 172, 100, 24, "0", { Align = "Left", Color = Ui.TextShade })
	Kit.list(panel, "List", 8, 198, 524, 294, 10)
	Kit.text(panel, "Empty", 20, 300, 500, 28, "No fish in your backpack", { Props = { Visible = false } })

	local fishCard = Kit.fishCard(sell, 512, 112, 220)
	Kit.money(fishCard, "Price", 366, 10, 134, 34)
	Kit.button(fishCard, "Sell", 368, 48, 130, 50, "Red", "Sell", { Pad = 13, Props = { ZIndex = 4 } })

	-- Rod shop -----------------------------------------------------------------
	local rods = Kit.gui("RodShopGui", 8)
	rods.Enabled = false
	local shop = Kit.panel(rods, 640, 500)
	Kit.header(shop, 64, "Green", "Rod Shop", true)
	Kit.icon(shop.Header, "Icon", 200, 3, 56, "Bobber", { Rotation = 12 })
	Kit.list(shop, "List", 12, 72, 616, 376, 14, "X")
	local hint = Kit.group(shop, "Hint", 20, 454, 600, 34, { ZIndex = 3 })
	Kit.icon(hint, "Left", 4, 0, 34, "Clover", { Rotation = -10 })
	Kit.text(hint, "Label", 46, 4, 508, 26, "Better dice = rarer, bigger fish and more mutations!", { Color = Palette.Glow })
	Kit.icon(hint, "Right", 562, 0, 34, "Clover", { Rotation = 10 })

	local card = Kit.box(rods, "CardTemplate", 0, 0, 240, 356, Ui.Rarity.Common, { Round = 18, Outline = 3.5, StudTransparency = 0.8 })
	card.Size = UDim2.fromScale(1, 0.965)
	card.Visible = false
	Kit.shape(card, Enum.DominantAxis.Height)
	Kit.border(card, "EquippedOutline", 5, Ui.Text, "Inner", { ZIndex = 5, Enabled = false })
	Kit.text(card, "RodName", 10, 8, 220, 36, "Rod", { Fill = Kit.TITLE, Stroke = 0.1 })
	Kit.text(card, "Rarity", 10, 44, 220, 22, "Common", { Stroke = 0.1 })
	local rays = Kit.make("ImageLabel", card, "Rays", 45, 58, 150, 150, { BackgroundTransparency = 1, Image = UiStyle.Images.Rays, ImageTransparency = 0.6, ZIndex = 2 })
	rays:AddTag("UiSpin")
	Kit.picture(card, 56, 68, 128)
	local best = Kit.box(card, "BestFor", 12, 198, 216, 32, "Blue", { Round = 10, Outline = 3, Studs = false, Props = { ZIndex = 3 } })
	Kit.text(best, "Label", 6, 5, 204, 22, "Best for", { Stroke = 0.1 })
	local dice = Kit.group(card, "Dice", 12, 238, 216, 46, { ZIndex = 3 })
	local layout = Instance.new("UIListLayout")
	layout.FillDirection = Enum.FillDirection.Horizontal
	layout.HorizontalAlignment = Enum.HorizontalAlignment.Center
	layout.VerticalAlignment = Enum.VerticalAlignment.Center
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Padding = UDim.new(0.03, 0)
	layout.Parent = dice
	local buy = Kit.button(card, "Buy", 14, 292, 212, 50, "Gold", "Equip", { Pad = 13, Props = { ZIndex = 4 } })
	Kit.money(buy.Face, "Money", 10, 8, 192, 34, "Center", true)

	-- A die that shows a 6.
	local die = Kit.icon(rods, "DieTemplate", 0, 0, 44, "DieGold", { Visible = false })
	die.Size = UDim2.fromScale(1, 0.96)
	for name, place in { Dot1 = { 12, 10 }, Dot3 = { 26, 10 }, Dot4 = { 12, 18 }, Dot6 = { 26, 18 }, Dot7 = { 12, 26 }, Dot9 = { 26, 26 } } do
		Kit.make("Frame", die, name, place[1], place[2], 6, 6, { BackgroundColor3 = Ui.Outline, ZIndex = 4 })
	end

	-- Welcome back -------------------------------------------------------------
	local welcome = Kit.gui("WelcomeBackGui", 10)
	welcome.Enabled = false
	local message = Kit.panel(welcome, 460, 330)
	Kit.header(message, 64, "Blue", "Welcome back!", false)
	local glow = Kit.make("ImageLabel", message, "Rays", 90, 50, 280, 280, { BackgroundTransparency = 1, Image = UiStyle.Images.Rays, ImageTransparency = 0.65, ImageColor3 = Ui.Fills.Gold.Top, ZIndex = 2 })
	Kit.shape(glow)
	glow:AddTag("UiSpin")
	Kit.text(message, "Details", 20, 84, 420, 26, "")
	Kit.icon(message, "Icon", 180, 108, 100, "Coins")
	Kit.money(message, "Money", 30, 196, 400, 52)
	Kit.button(message, "Close", 130, 256, 200, 56, "Lure", "OK", { Pulse = true, Sweep = true, Props = { ZIndex = 4 } })

	return { sell, rods, welcome }
end

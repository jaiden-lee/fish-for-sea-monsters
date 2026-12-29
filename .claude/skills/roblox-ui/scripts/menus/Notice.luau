--!strict
-- The message at the top of the screen when something new can be bought.
-- It covers the teleport buttons while it shows. NoticeController fills it in.

return function(Kit: any, UiStyle: any, Palette: any): { ScreenGui }
	local Ui = Palette.Ui
	local gui = Kit.gui("NoticeGui", 7)
	gui.Enabled = false

	local w, h = 460, 204
	local panel = Kit.box(gui, "Panel", 0, 0, w, h, "Panel", {
		Round = 22, Outline = 5, Rim = 2.5, RimColor = Ui.Rim, RimTransparency = 0, Tile = 32, StudTransparency = 0.9,
	})
	panel.AnchorPoint = Vector2.new(0.5, 0)
	panel.Position = UDim2.fromScale(0.5, 0.015)
	panel.Active = true
	panel:SetAttribute("Design", Vector2.new(w, h))
	Kit.shape(panel)
	Kit.pop(panel)
	Kit.header(panel, 58, "Green", "New rod!", true)

	local square = Kit.box(panel, "Square", 16, 72, 104, 104, Ui.Rarity.Common, { Round = 14, Outline = 3, Tile = 22, Props = { ZIndex = 3 } })
	local rays = Kit.make("ImageLabel", square, "Rays", 2, 2, 100, 100, { BackgroundTransparency = 1, Image = UiStyle.Images.Rays, ImageTransparency = 0.6, ZIndex = 2 })
	rays:AddTag("UiSpin")
	Kit.picture(square, 4, 4, 96)
	Kit.icon(square, "Icon", 12, 12, 80, "Anchor")

	Kit.text(panel, "Heading", 136, 67, 300, 21, "You can now buy", { Align = "Left", Color = Ui.TextShade })
	Kit.text(panel, "ItemName", 136, 88, 300, 34, "", { Align = "Left", Stroke = 0.1 })
	Kit.money(panel, "Money", 136, 136, 150, 38, "Left")
	Kit.button(panel, "Get", 300, 131, 142, 50, "Green", "GET", { Pad = 7, Pulse = true, Sweep = true, Props = { ZIndex = 4 } })
	local time = Kit.bar(panel, "Time", 16, 188, 428, 8, "Orange")
	time.Amount:Destroy()

	return { gui }
end

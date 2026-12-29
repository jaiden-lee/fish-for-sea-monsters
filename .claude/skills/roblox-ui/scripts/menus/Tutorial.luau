--!strict
-- The line of text at the top that tells new players what to do. TutorialController fills it in.

return function(Kit: any, _: any, Palette: any): { ScreenGui }
	local Ui = Palette.Ui
	local gui = Kit.gui("TutorialGui", 6, "DeviceSafeInsets")
	gui.Enabled = false

	local w, h = 660, 58
	local panel = Kit.box(gui, "Panel", 0, 0, w, h, "Panel", {
		Round = 18, Outline = 4, Rim = 2.5, RimColor = Ui.Rim, RimTransparency = 0, Tile = 28, StudTransparency = 0.9,
	})
	panel.AnchorPoint = Vector2.new(0.5, 0)
	panel:SetAttribute("Design", Vector2.new(w, h))
	Kit.shape(panel)
	Kit.pop(panel)
	Kit.text(panel, "Step", 14, 15, 54, 28, "", { Color = Ui.TextShade })
	Kit.text(panel, "Line", 76, 11, 568, 36, "", { Align = "Left", Stroke = 0.1 })
	return { gui }
end

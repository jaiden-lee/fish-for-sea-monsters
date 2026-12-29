--!strict
-- The weather on the right: only an icon and a timer, with a card of details next to it.
-- WeatherController fills it in, and puts it above the My Creatures button.

return function(Kit: any, _: any, Palette: any): { ScreenGui }
	local gui = Kit.gui("WeatherGui", 3)
	local size = Vector2.new(124, 74) -- taller than it looks, so it's easy to tap
	-- The whole thing is a button, so a tap works anywhere on it.
	local root = Kit.make("TextButton", gui, "Root", 0, 0, size.X, size.Y, { BackgroundTransparency = 1 })
	root.AnchorPoint, root.Position = Vector2.new(1, 1), UDim2.fromScale(0.99, 0.5)
	root:SetAttribute("Design", size)
	Kit.shape(root)
	Kit.pop(root)
	Kit.icon(root, "Icon", 0, 11, 52, "Rain", { Rotation = -6 })
	Kit.text(root, "Time", 54, 21, 70, 32, "59:59", { Stroke = 0.12 })

	local details = Kit.box(root, "Details", -282, 0, 270, 144, "Panel", { Round = 16, Outline = 4, Props = { Visible = false } })
	Kit.pop(details)
	Kit.text(details, "Title", 16, 10, 238, 36, "Thunderstorm", { Align = "Left", Stroke = 0.1 })
	Kit.text(details, "When", 16, 47, 238, 26, "Coming next", { Align = "Left", Color = Palette.Ui.TextShade })
	Kit.text(details, "Fish", 16, 76, 238, 27, "Catch Lightning fish", { Align = "Left", Props = { RichText = true } })
	Kit.text(details, "Earns", 16, 106, 238, 27, "They earn x5", { Align = "Left", Color = Palette.Ui.Fills.Gold.Color })
	return { gui }
end

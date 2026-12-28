--!strict
-- The weather timer at the top center, under the teleport buttons. WeatherController fills it in and gives it the color of the weather.

return function(Kit: any, _: any, _: any): { ScreenGui }
	local gui = Kit.gui("WeatherGui", 3)
	local root = Kit.root(gui, "Root", 236, 54, 0.5, 0.17, Vector2.new(0.5, 0))
	local size = Vector2.new(236, 54)
	local box = Kit.box(gui, "Box", 0, 0, size.X, size.Y, "Panel", { Round = 16, Outline = 4 })
	-- The box is the root itself, so its color and its pop take everything along.
	box.Name, box.AnchorPoint, box.Position, box.Size = "Root", root.AnchorPoint, root.Position, root.Size
	box:SetAttribute("Design", size)
	root:Destroy()
	Kit.shape(box)
	Kit.pop(box)
	Kit.icon(box, "Icon", 2, 1, 52, "Rain", { Rotation = -6 })
	Kit.text(box, "Title", 58, 5, 108, 26, "Thunderstorm", { Align = "Left" })
	Kit.text(box, "Small", 58, 31, 108, 17, "starts in", { Align = "Left", Color = Color3.fromHex("#FFDDA8") })
	Kit.text(box, "Time", 168, 11, 62, 32, "59:59", { Stroke = 0.1 })
	return { gui }
end

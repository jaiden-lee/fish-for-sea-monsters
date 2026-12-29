--!strict
-- The two teleport buttons at the top center: to the player's own pond, and to the two stalls.
-- The second one says Market, because the button on the left for Robux is called Shop.

return function(Kit: any, _: any, _: any): { ScreenGui }
	local gui = Kit.gui("TravelGui", 3, "DeviceSafeInsets") -- up into the top bar
	local root = Kit.root(gui, "Root", 204, 108, 0.5, 0.003, Vector2.new(0.5, 0))
	for index, look in { { "Plot", "Orange", "Pond", "Plot" }, { "Shop", "Green", "Shop", "Market" } } do
		local button = Kit.button(root, look[1], 4 + (index - 1) * 108, 18, 88, 84, look[2], nil, { Round = 18 })
		Kit.icon(button.Face, "Icon", 13, -14, 62, look[3], { Rotation = if index == 1 then -6 else 6 })
		Kit.text(button.Face, "Label", 4, 50, 80, 30, look[4], { Stroke = 0.1 })
	end
	return { gui }
end

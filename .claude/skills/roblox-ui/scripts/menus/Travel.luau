--!strict
-- The two teleport buttons at the top center: to the player's own pond, and to the shops.

return function(Kit: any, _: any, _: any): { ScreenGui }
	local gui = Kit.gui("TravelGui", 3)
	local root = Kit.root(gui, "Root", 204, 108, 0.5, 0.01, Vector2.new(0.5, 0))
	for index, look in { { "Plot", "Orange", "Pond" }, { "Shop", "Green", "Shop" } } do
		local button = Kit.button(root, look[1], 4 + (index - 1) * 108, 18, 88, 84, look[2], nil, { Round = 18 })
		Kit.icon(button.Face, "Icon", 13, -14, 62, look[3], { Rotation = if index == 1 then -6 else 6 })
		Kit.text(button.Face, "Label", 4, 50, 80, 30, look[1], { Stroke = 0.1 })
	end
	return { gui }
end

--!strict
-- Puts everything push.sh copied into its real place in Studio: changed scripts first, then the
-- menus you name, which replace the ones in StarterGui. Run it in Edit mode with:
--   require(game.ServerScriptService.Server.UiBuildTemp:Clone().install)({ "Hud", "Shops" })

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterGui = game:GetService("StarterGui")
local StarterPlayer = game:GetService("StarterPlayer")

local temp = script.Parent :: any
local PLACES = {
	Client = StarterPlayer.StarterPlayerScripts:FindFirstChild("Client"),
	Shared = ReplicatedStorage:FindFirstChild("Shared"),
}

return function(menus: { string }): string
	local log = {}
	for folder, place in PLACES :: any do
		for _, copy in temp[folder]:GetChildren() do
			local isLocal = string.sub(copy.Name, -7) == "__local"
			local name = string.gsub(copy.Name, "__local$", "")
			local target = place:FindFirstChild(name)
			if not target then
				target = Instance.new(if isLocal then "LocalScript" else "ModuleScript")
				target.Name = name
				target.Parent = place
			end
			if target.Source ~= copy.Source then
				target.Source = copy.Source
				table.insert(log, name)
			end
		end
	end

	-- Copies, because Studio remembers what a module returned the first time.
	local palette = require((PLACES.Shared :: any).Palette:Clone()) :: any
	local style = require((PLACES.Client :: any).UiStyle:Clone()) :: any
	local kit = (require(temp.UiKit) :: any)(palette, style)
	for _, menu in menus do
		for _, gui in (require(temp.Menus[menu]) :: any)(kit, style, palette) do
			local old = StarterGui:FindFirstChild(gui.Name)
			if old then
				old:Destroy()
			end
			gui.Parent = StarterGui
			table.insert(log, gui.Name)
		end
	end
	return table.concat(log, ", ")
end

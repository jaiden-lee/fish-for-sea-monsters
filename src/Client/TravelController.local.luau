--!strict
-- The Plot and Market buttons at the top of the screen. Travel moves the player.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local GameConfig = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("GameConfig"))
local MyPond = require(script.Parent:WaitForChild("MyPond"))
local Travel = require(script.Parent:WaitForChild("Travel"))
local UiStyle = require(script.Parent:WaitForChild("UiStyle"))

local settings = GameConfig.Travel
local player = Players.LocalPlayer
local ponds = ReplicatedStorage:WaitForChild("Ponds")
local gui = player:WaitForChild("PlayerGui"):WaitForChild("TravelGui") :: any
local root = gui:WaitForChild("Root")
local plotButton = root:WaitForChild("Plot")
local shopButton = root:WaitForChild("Shop")

local function refresh()
	root.Visible = not player:GetAttribute("InScene")
	-- Grey while they wait for a free pond.
	UiStyle.paint(plotButton, if MyPond.get() then "Orange" else "Gray")
end

local function resize()
	local scale = math.clamp(gui.AbsoluteSize.Y / settings.FullSizeScreenHeight, settings.MinScale, 1.4)
	UiStyle.size(root, root:GetAttribute("Design").Y * scale)
end

plotButton.Activated:Connect(function()
	Travel.go(plotButton, "Plot")
end)
shopButton.Activated:Connect(function()
	Travel.go(shopButton, "Shop")
end)
player:GetAttributeChangedSignal("InScene"):Connect(refresh)
for _, pond in ponds:GetChildren() do
	pond:GetAttributeChangedSignal("OwnerId"):Connect(refresh)
end
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(resize)
resize()
refresh()

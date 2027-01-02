--!strict
-- The Plot and Market buttons in the top bar, in line with Roblox's own buttons. Travel moves the player.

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
local backpackButton = player.PlayerGui:WaitForChild("TopbarGui"):WaitForChild("BackpackButton") :: GuiObject
local top = root.Position

local function refresh()
	root.Visible = not UiStyle.isExtraHidden()
	-- Grey while they wait for a free pond.
	UiStyle.paint(plotButton, if MyPond.get() then "Orange" else "Gray")
end

local function resize()
	local scale = UiStyle.hudScale()
	local design: Vector2 = root:GetAttribute("Design")
	UiStyle.size(root, design.Y * scale)
	-- On a narrow screen, such as an upright phone, they don't fit next to the other buttons and go below them, on the right.
	local left = gui.AbsolutePosition.X + (gui.AbsoluteSize.X - design.X * scale) / 2
	local other = backpackButton.AbsolutePosition + backpackButton.AbsoluteSize + Vector2.one * settings.TopbarGap
	local isNarrow = left < other.X
	root.AnchorPoint = Vector2.new(if isNarrow then 1 else 0.5, 0)
	root.Position = if isNarrow then UDim2.new(1, 0, 0, other.Y - gui.AbsolutePosition.Y) else top
end

plotButton.Activated:Connect(function()
	Travel.go(plotButton, "Plot")
end)
shopButton.Activated:Connect(function()
	Travel.go(shopButton, "Shop")
end)
player:GetAttributeChangedSignal("InScene"):Connect(refresh)
player:GetAttributeChangedSignal("InWelcome"):Connect(refresh)
player:GetAttributeChangedSignal("TutorialStep"):Connect(refresh)
for _, pond in ponds:GetChildren() do
	pond:GetAttributeChangedSignal("OwnerId"):Connect(refresh)
end
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(resize)
backpackButton:GetPropertyChangedSignal("AbsolutePosition"):Connect(resize)
resize()
refresh()

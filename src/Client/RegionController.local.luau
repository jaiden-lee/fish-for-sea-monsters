--!strict
-- The depth stat is also the button that picks a region to fish in. It expands into the Regions panel.
-- The choice is the FishingRegion attribute of the player, only on their own screen. FishingController sends it
-- with every cast, and the server checks that they reached it.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CoinText = require(Shared:WaitForChild("CoinText"))
local FishingMath = require(Shared:WaitForChild("FishingMath"))
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local Palette = require(Shared:WaitForChild("Palette"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local UiStyle = require(script.Parent:WaitForChild("UiStyle"))

local player = Players.LocalPlayer
local gui = player:WaitForChild("PlayerGui"):WaitForChild("StatsGui") :: any
local root = gui:WaitForChild("Root")
local depthButton = root:WaitForChild("Depth")
local panel = root:WaitForChild("Regions")
local grid = panel:WaitForChild("Grid")

local OPEN_FROM = 0.4 -- how big the panel is when it starts to expand
local GAP = 0.06 -- between the button and the panel, as a share of the height of Root

local closedOrder = gui.DisplayOrder
local buttons: { any } = {} -- in the order of GameConfig.Regions
local deepest = 0 -- the last region the player can reach
local isOpen = false

local function chosen(): number
	return player:GetAttribute("FishingRegion") :: number? or 1
end

local function paint(button: any, fill: any)
	UiStyle.paint(button, fill)
	button.Face.Small.TextColor3 = Palette.Ui.TextShade
end

local function refresh()
	local region = GameConfig.Regions[chosen()]
	paint(depthButton, Palette.Ui.fillOf(region.Water))
	depthButton.Face.Small.Text = region.Name
	for index, button in buttons do
		local top = GameConfig.Regions[index].StartDepth
		local nextRegion = GameConfig.Regions[index + 1]
		local bottom = if nextRegion then nextRegion.StartDepth else GameConfig.Fishing.MaxDepth
		local canReach = index <= deepest
		paint(button, if canReach then Palette.Ui.fillOf(GameConfig.Regions[index].Water) else "Gray")
		button.Face.Outline.Color = if index == chosen() then Palette.Ui.Text else Palette.Ui.Outline
		button.Face.Small.Text = if canReach
			then `{CoinText.format(top)} to {CoinText.format(bottom)} m`
			else `Reach {CoinText.format(top)} m`
	end
end

local function setOpen(open: boolean)
	if open == isOpen then
		return
	end
	isOpen = open
	panel.Visible = open
	gui.DisplayOrder = if open then closedOrder + 2 else closedOrder -- over the hotbar, which it touches on phones
	depthButton.Face.Arrow.Rotation = if open then -90 else 90
	Sfx.play(if open then "Open" else "Close")
	if open then
		UiStyle.pop(panel, OPEN_FROM)
	end
end

-- Starts at the deepest region, and again whenever training opens a new one. Otherwise it keeps their choice.
local function checkDepth()
	local depth = player:GetAttribute("MaxDepth") :: number?
	local reached = if depth then FishingMath.regionAt(depth) else 0 -- nil until their save is loaded
	if reached ~= deepest and reached > 0 then
		deepest = reached
		player:SetAttribute("FishingRegion", reached)
		refresh()
	end
end

for index, region in GameConfig.Regions do
	local button = grid.RegionTemplate:Clone()
	button.Name = `Region{index}`
	button.LayoutOrder = index
	button.Face.Label.Text = region.Name
	button.Visible = true
	button.Parent = grid
	button.Activated:Connect(function()
		if index > deepest then
			UiStyle.refuse(button)
			return
		end
		player:SetAttribute("FishingRegion", index)
		refresh()
		setOpen(false)
	end)
	buttons[index] = button
end

depthButton.Activated:Connect(function()
	if player:GetAttribute("InScene") then
		UiStyle.refuse(depthButton) -- the stats also show while training
	elseif deepest > 0 then
		setOpen(not isOpen)
	end
end)

player:GetAttributeChangedSignal("MaxDepth"):Connect(checkDepth)
player:GetAttributeChangedSignal("InScene"):Connect(function()
	setOpen(false)
end)
player:GetAttributeChangedSignal("BackpackOpen"):Connect(function()
	if player:GetAttribute("BackpackOpen") then
		setOpen(false)
	end
end)
player:GetAttributeChangedSignal("OpenShop"):Connect(function()
	if player:GetAttribute("OpenShop") ~= "" then
		setOpen(false)
	end
end)

-- It expands down from the button.
panel.AnchorPoint = Vector2.zero
panel.Position = UDim2.fromScale(0, depthButton.Position.Y.Scale + depthButton.Size.Y.Scale / 2 + GAP)
depthButton.Face.Arrow.Rotation = 90
refresh()
checkDepth()

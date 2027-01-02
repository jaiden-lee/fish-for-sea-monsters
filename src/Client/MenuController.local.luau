--!strict
-- Places the Shop and Index buttons on the left of the screen. IndexController opens the index.
-- The Shop button is only there for later: there is no shop for Robux yet.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local GameConfig = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("GameConfig"))
local UiStyle = require(script.Parent:WaitForChild("UiStyle"))

local settings = GameConfig.Menu
local player = Players.LocalPlayer
local gui = player:WaitForChild("PlayerGui"):WaitForChild("MenuGui") :: any
local root = gui:WaitForChild("Root")
local shopButton = root:WaitForChild("ShopButton")
local indexButton = root:WaitForChild("IndexButton")
local belowShop = indexButton.Position
local nextToShop = shopButton.Position + UDim2.fromScale((belowShop.Y.Scale - shopButton.Position.Y.Scale) * root:GetAttribute("Design").Y / root:GetAttribute("Design").X, 0)
local stats = player.PlayerGui:WaitForChild("StatsGui"):WaitForChild("Root") :: GuiObject

local function refresh()
	root.Visible = not UiStyle.isExtraHidden()
end

local function resize()
	local screen = gui.AbsoluteSize.Y
	local scale = UiStyle.hudScale()
	local height = root:GetAttribute("Design").Y * scale
	UiStyle.size(root, height)
	-- Phones have the money above these, and no room in the middle. There they are right below the money, and side by side, away from the thumbstick.
	local statsBottom = (stats.AbsolutePosition.Y + stats.AbsoluteSize.Y - gui.AbsolutePosition.Y) / screen
	local isBelowStats = stats.AnchorPoint.Y == 0
	local highest = if isBelowStats then statsBottom + settings.StatsGap + height / 2 / screen else 0
	root.Position = UDim2.fromScale(root.Position.X.Scale, math.max(UiStyle.middle(gui), highest))
	indexButton.Position = if highest > settings.LowestStack then nextToShop else belowShop
end

local presses = 0
shopButton.Activated:Connect(function()
	presses += 1
	local mine = presses
	shopButton.Face.Label.Text = "Soon!"
	task.wait(settings.SoonTime)
	if presses == mine then
		shopButton.Face.Label.Text = "Shop"
	end
end)

player:GetAttributeChangedSignal("InScene"):Connect(refresh)
player:GetAttributeChangedSignal("InWelcome"):Connect(refresh)
player:GetAttributeChangedSignal("TutorialStep"):Connect(refresh)
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(resize)
stats:GetPropertyChangedSignal("AbsoluteSize"):Connect(resize)
stats:GetPropertyChangedSignal("AbsolutePosition"):Connect(resize)
resize()
refresh()

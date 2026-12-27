--!strict
-- Places the Shop and Index buttons on the left of the screen. IndexController opens the index.
-- The Shop button is only there for later: there is no shop for Robux yet.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local GameConfig = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("GameConfig"))
local UiStyle = require(script.Parent:WaitForChild("UiStyle"))

local settings = GameConfig.Menu
local player = Players.LocalPlayer
local gui = player:WaitForChild("PlayerGui"):WaitForChild("MenuGui") :: any
local root = gui:WaitForChild("Root")
local shopButton = root:WaitForChild("ShopButton")

local function refresh()
	root.Visible = not player:GetAttribute("InScene")
end

local function resize()
	local isTouch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	root.Position = UDim2.fromScale(root.Position.X.Scale, if isTouch then settings.TouchMiddle else settings.Middle)
	local scale = math.clamp(gui.AbsoluteSize.Y / settings.FullSizeScreenHeight, settings.MinScale, 1.4)
	UiStyle.size(root, root:GetAttribute("Design").Y * scale)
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
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(resize)
UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(resize)
resize()
refresh()

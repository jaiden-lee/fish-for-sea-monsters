--!strict
-- The depth and doubloons at the bottom left of the screen.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CoinText = require(Shared:WaitForChild("CoinText"))
local GameConfig = require(Shared:WaitForChild("GameConfig"))

local player = Players.LocalPlayer
local gui = player:WaitForChild("PlayerGui"):WaitForChild("StatsGui") :: any
local root = gui:WaitForChild("Root")
local settings = GameConfig.Stats

local desktopPosition = root.Position

local function refresh()
	-- Both are nil until the player's save is loaded.
	local doubloons = player:GetAttribute("Doubloons") :: number?
	local depth = player:GetAttribute("MaxDepth") :: number?
	root.Money.Amount.Text = if doubloons then CoinText.format(doubloons) else "..."
	root.Depth.Amount.Text = if depth then `{CoinText.format(depth)} m` else "..."
	root.Visible = not player:GetAttribute("InScene") or player:GetAttribute("IsTraining") == true
end

-- On a touch screen the thumbstick is at the bottom left, so this moves up.
local function resize()
	local isTouch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	root.Position = if isTouch
		then UDim2.new(desktopPosition.X, UDim.new(settings.TouchBottom, 0))
		else desktopPosition
	root.Scale.Scale = math.clamp(gui.AbsoluteSize.Y / settings.FullSizeScreenHeight, settings.MinScale, 1)
end

player:GetAttributeChangedSignal("Doubloons"):Connect(refresh)
player:GetAttributeChangedSignal("MaxDepth"):Connect(refresh)
player:GetAttributeChangedSignal("InScene"):Connect(refresh)
player:GetAttributeChangedSignal("IsTraining"):Connect(refresh)
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(resize)
UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(resize)
resize()
refresh()

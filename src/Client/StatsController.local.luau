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
	root.Money.Amount.Text = CoinText.format(player:GetAttribute("Doubloons") :: number? or 0)
	-- Everyone has the same depth until training exists.
	root.Depth.Amount.Text = `{CoinText.format(GameConfig.Fishing.MaxDepth)} m`
	root.Visible = not player:GetAttribute("IsFishing")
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
player:GetAttributeChangedSignal("IsFishing"):Connect(refresh)
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(resize)
UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(resize)
resize()
refresh()

--!strict
-- The depth and doubloons at the bottom left of the screen. RegionController makes the depth a button.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CoinText = require(Shared:WaitForChild("CoinText"))
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local UiStyle = require(script.Parent:WaitForChild("UiStyle"))

local player = Players.LocalPlayer
local gui = player:WaitForChild("PlayerGui"):WaitForChild("StatsGui") :: any
local root = gui:WaitForChild("Root")
local settings = GameConfig.Stats
local SPENT_TIME = 1.2 -- seconds

local ROOT_HEIGHT = root:GetAttribute("Design").Y
local desktopPosition = root.Position

local showMoney = UiStyle.counter(function(amount)
	root.Money.Amount.Text = CoinText.format(amount)
end)
local showDepth = UiStyle.counter(function(meters)
	root.Depth.Face.Label.Text = `{CoinText.format(meters)} m`
end)

local function refresh()
	-- Both are nil until the player's save is loaded.
	local doubloons = player:GetAttribute("Doubloons") :: number?
	local depth = player:GetAttribute("MaxDepth") :: number?
	if doubloons then
		showMoney(doubloons)
	else
		root.Money.Amount.Text = "..."
	end
	if depth then
		showDepth(depth)
	else
		root.Depth.Face.Label.Text = "..."
	end
	root.Visible = not player:GetAttribute("InScene") or player:GetAttribute("IsTraining") == true
end

-- A red "-500" that floats away when something was bought.
local lastMoney: number? = nil
local function showSpent()
	local money = player:GetAttribute("Doubloons") :: number?
	local spent = (lastMoney or 0) - (money or 0)
	lastMoney = money
	if spent <= 0 then
		return
	end
	Sfx.play("Spend")
	UiStyle.pop(root.Money.Icon, 1.3)
	local label = root.SpentTemplate:Clone()
	label.Name = "Spent"
	label.Text = `-{CoinText.format(spent)}`
	label.Visible = true
	label.Parent = root
	UiStyle.tween(label, SPENT_TIME, Enum.EasingStyle.Quad, { Position = label.Position - UDim2.fromScale(0, 0.2) })
	UiStyle.tween(label.Stroke, SPENT_TIME, Enum.EasingStyle.Quad, { Transparency = 1 })
	UiStyle.tween(label, SPENT_TIME, Enum.EasingStyle.Quad, { TextTransparency = 1 }).Completed:Once(function()
		label:Destroy()
	end)
end

-- On a touch screen the thumbstick is at the bottom left, so this moves to the top left.
local function resize()
	local isTouch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	root.AnchorPoint = Vector2.new(0, if isTouch then 0 else 1)
	root.Position = if isTouch
		then UDim2.new(desktopPosition.X, UDim.new(settings.TouchTop, 0))
		else desktopPosition
	UiStyle.size(root, ROOT_HEIGHT * math.clamp(gui.AbsoluteSize.Y / settings.FullSizeScreenHeight, settings.MinScale, 1.4))
end

player:GetAttributeChangedSignal("Doubloons"):Connect(function()
	showSpent()
	refresh()
end)
player:GetAttributeChangedSignal("MaxDepth"):Connect(refresh)
player:GetAttributeChangedSignal("InScene"):Connect(refresh)
player:GetAttributeChangedSignal("IsTraining"):Connect(refresh)
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(resize)
UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(resize)
resize()
refresh()

--!strict
-- Shows what the player's pond earned while they were away. They already have the
-- doubloons, so closing this doesn't do anything else.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CoinText = require(Shared:WaitForChild("CoinText"))
local GameConfig = require(Shared:WaitForChild("GameConfig"))

local player = Players.LocalPlayer
local gui = player:WaitForChild("PlayerGui"):WaitForChild("WelcomeBackGui") :: any
local panel = gui:WaitForChild("Panel")
local settings = GameConfig.Offline

-- 90 -> "1 min", 3600 -> "1 h", 12000 -> "3 h 20 min"
local function formatTime(seconds: number): string
	local hours = math.floor(seconds / 3600)
	local minutes = math.floor(seconds % 3600 / 60)
	if hours == 0 then
		return `{minutes} min`
	end
	return if minutes == 0 then `{hours} h` else `{hours} h {minutes} min`
end

local function show()
	local earnings = player:GetAttribute("OfflineEarnings") :: number? or 0
	local seconds = player:GetAttribute("OfflineSeconds") :: number? or 0
	if earnings <= 0 or seconds < settings.MinSecondsToShow then
		return
	end
	local most = if seconds >= settings.MaxSeconds then " (the most it can)" else ""
	panel.Details.Text = `Your pond earned this in {formatTime(seconds)}{most}`
	CoinText.setRow(panel.Money, CoinText.format(earnings))
	gui.Enabled = true
end

local function resize()
	panel.Scale.Scale = math.clamp(gui.AbsoluteSize.Y / settings.FullSizeScreenHeight, settings.MinScale, 1)
end

panel.Close.Activated:Connect(function()
	gui.Enabled = false
end)
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(resize)
-- The server sets this once, when the save is loaded.
player:GetAttributeChangedSignal("OfflineEarnings"):Connect(show)
resize()
show()

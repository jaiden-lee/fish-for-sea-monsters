--!strict
-- Shows what the player's pond earned while they were away. They already have the
-- doubloons, so closing this doesn't do anything else.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CoinText = require(Shared:WaitForChild("CoinText"))
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local UiStyle = require(script.Parent:WaitForChild("UiStyle"))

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

-- The rest of the UI hides while InWelcome is true.
local function setOpen(open: boolean)
	player:SetAttribute("InWelcome", open)
	UiStyle.setOpen(gui, open)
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
	setOpen(true)
end

panel.Close.Activated:Connect(function()
	player:SetAttribute("InWelcome", false) -- first, so the coins have doubloons to fly to
	UiStyle.flyCoins(panel.Close, 12)
	setOpen(false)
end)
-- Fishing and training need the whole screen.
player:GetAttributeChangedSignal("InScene"):Connect(function()
	if player:GetAttribute("InScene") then
		setOpen(false)
	end
end)
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
	UiStyle.fit(gui)
end)
-- The server sets this once, when the save is loaded.
player:GetAttributeChangedSignal("OfflineEarnings"):Connect(show)
show()

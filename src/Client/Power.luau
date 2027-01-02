--!strict
-- Says if this device needs the lighter version of everything that only moves for looks. Most players are on phones.
--
--   if Power.isLight() then
--
-- A device with a touch screen and no mouse is light from the start. Any other one becomes light when it can't keep up,
-- and stays that way, so nothing flickers between the two. The numbers are Power in GameConfig.
-- To try it in a playtest, set the attribute TestLight of Workspace to true before you press Play.

local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local settings = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("GameConfig")).Power

local Power = {}

local light = false

local function lighten()
	light = true
	-- These two go over the whole screen again, which is slow on phones. Far things still fade into the haze.
	for _, name in { "DepthOfField", "SunRays" } do
		local effect = Lighting:WaitForChild(name, 10)
		if effect and effect:IsA("PostEffect") then
			effect.Enabled = false
		end
	end
end

function Power.isLight(): boolean
	return light
end

-- How many times as many bits an effect gets.
function Power.amount(): number
	return if light then settings.Amount else 1
end

if (UserInputService.TouchEnabled and not UserInputService.MouseEnabled) or Workspace:GetAttribute("TestLight") then
	task.spawn(lighten)
else
	task.spawn(function()
		task.wait(settings.StartAfter) -- loading is always slow
		local slow = 0
		while not light do
			local frames, started = 0, os.clock()
			while os.clock() - started < settings.CheckTime do
				RunService.PreRender:Wait()
				frames += 1
			end
			slow = if frames / (os.clock() - started) < settings.SlowBelow then slow + 1 else 0
			if slow >= settings.SlowChecks then
				lighten()
			end
		end
	end)
end

return Power

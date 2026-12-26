--!strict
-- Chat commands for testing, only in Studio:
--   /rod Regalia  fishes with any rod without buying it. The names are the keys of Rods in GameConfig
--   /money 50000  sets doubloons
--   /depth 5000   sets how deep a perfect throw goes, in meters
--   /catch Mythic the next cast catches that rarity, or one fish, such as /catch KrillLion. Secret and
--                 Forgotten ones aren't in the game yet, so you see them but don't get them

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TextChatService = game:GetService("TextChatService")

if not RunService:IsStudio() then
	return
end

local GameConfig = require(ReplicatedStorage:WaitForChild("Shared").GameConfig)
local PlayerData = require(script.Parent:WaitForChild("PlayerData"))

local function addCommand(name: string, alias: string, run: (Player, string) -> ())
	local command = Instance.new("TextChatCommand")
	command.Name = name
	command.PrimaryAlias = alias
	command.Triggered:Connect(function(source: TextSource, text: string)
		local player = Players:GetPlayerByUserId(source.UserId)
		if player and PlayerData.get(player) then
			run(player, string.match(text, "^%S+%s+(%S+)") or "")
		end
	end)
	command.Parent = TextChatService
end

addCommand("TestRod", "/rod", function(player, wanted)
	for id in GameConfig.Rods do
		if string.lower(id) == string.lower(wanted) then
			PlayerData.equipRod(player, id)
			print(`{player.Name} now fishes with {id}`)
			return
		end
	end
	warn(`No rod called "{wanted}"`)
end)

-- FishingService uses this for the next cast, and only in Studio.
addCommand("TestCatch", "/catch", function(player, wanted)
	for _, list in { GameConfig.Fish, GameConfig.UpcomingFish } :: { any } do
		for id, fish in list do
			if string.lower(id) == string.lower(wanted) or string.lower(fish.Rarity) == string.lower(wanted) then
				player:SetAttribute("TestCatch", if string.lower(id) == string.lower(wanted) then id else fish.Rarity)
				return
			end
		end
	end
	warn(`No fish or rarity called "{wanted}"`)
end)

addCommand("TestMoney", "/money", function(player, wanted)
	local amount = tonumber(wanted)
	local data = PlayerData.get(player)
	if data and amount and amount >= 0 and amount < 1e15 then
		PlayerData.addDoubloons(player, math.floor(amount) - data.Doubloons)
	else
		warn(`"{wanted}" is not an amount of doubloons`)
	end
end)

addCommand("TestDepth", "/depth", function(player, wanted)
	local meters = tonumber(wanted)
	local data = PlayerData.get(player)
	if data and meters and meters >= 1 and meters < 1e9 then
		PlayerData.addDepth(player, math.floor(meters) - data.MaxDepth)
	else
		warn(`"{wanted}" is not a depth in meters`)
	end
end)

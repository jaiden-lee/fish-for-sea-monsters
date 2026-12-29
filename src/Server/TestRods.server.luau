--!strict
-- Chat commands for testing, only in Studio:
--   /rod Regalia  fishes with any rod without buying it. The names are the keys of Rods in GameConfig
--   /money 50000  sets doubloons
--   /depth 5000   sets how deep a perfect throw goes, in meters
--   /catch Mythic the next cast catches that rarity, or one fish, such as /catch KrillLion
--                 More words choose how it looks, in any order: /catch Pip Colossal Ruby Lightning
--   /give Pip     the same words, but the fish goes right into the inventory
--   /weather Rain that weather for 10 minutes, or for some seconds: /weather Rain 30. /weather off stops it
--   /tutorial     starts the tutorial as a new player in the next playtest, and /tutorial off goes back to your own
--                 save after that. Your own save never changes

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TextChatService = game:GetService("TextChatService")

if not RunService:IsStudio() then
	return
end

local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared.GameConfig)
local FishTraits = require(Shared.FishTraits)
local Weather = require(Shared.Weather)
local Inventory = require(script.Parent:WaitForChild("Inventory"))
local PlayerData = require(script.Parent:WaitForChild("PlayerData"))

local function addCommand(name: string, alias: string, run: (Player, string, string) -> ())
	local command = Instance.new("TextChatCommand")
	command.Name = name
	command.PrimaryAlias = alias
	command.Triggered:Connect(function(source: TextSource, text: string)
		local player = Players:GetPlayerByUserId(source.UserId)
		if player and PlayerData.get(player) then
			local first, rest = string.match(text, "^%S+%s+(%S+)(.*)")
			run(player, first or "", rest or "")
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

-- Finds the key in a list, whatever its capitals are.
local function keyOf(list: { [string]: any }, wanted: string): string?
	for key in list do
		if string.lower(key) == string.lower(wanted) then
			return key
		end
	end
	return nil
end

-- "Colossal Ruby Lightning" -> 75, "Ruby", "Lightning". Leaves out what isn't in it.
local function readLook(words: string): (number?, string?, string?)
	local size, mutation, weather = nil, nil, nil
	for word in string.gmatch(words, "%S+") do
		for _, step in GameConfig.FishSize.Names do
			if string.lower(step.Name) == string.lower(word) then
				size = (step.From + step.To) / 2
			end
		end
		mutation = keyOf(GameConfig.Mutations, word) or mutation
		weather = keyOf(GameConfig.WeatherMutations, word) or weather
	end
	return size, mutation, weather
end

addCommand("TestGive", "/give", function(player, wanted, rest)
	local id = keyOf(GameConfig.Fish, wanted)
	if not id then
		warn(`No fish called "{wanted}"`)
		return
	end
	local size, mutation, weather = readLook(rest)
	Inventory.addCatch(player, id, size or 1, mutation or FishTraits.NO_MUTATION, weather or FishTraits.NO_MUTATION)
end)

-- src/Shared/Weather.luau reads these.
addCommand("TestWeather", "/weather", function(_, wanted, rest)
	local kind = keyOf(GameConfig.Weather.Kinds, wanted)
	if not kind and string.lower(wanted) ~= "off" then
		warn(`No weather called "{wanted}"`)
		return
	end
	Workspace:SetAttribute("TestWeatherEnd", Weather.time() + (tonumber(rest) or 600))
	Workspace:SetAttribute("TestWeather", kind)
end)

-- FishingService uses these for the next cast, and only in Studio.
addCommand("TestCatch", "/catch", function(player, wanted, rest)
	local size, mutation, weather = readLook(rest)
	player:SetAttribute("TestSize", size)
	player:SetAttribute("TestMutation", mutation)
	player:SetAttribute("TestFishWeather", weather)
	for id, fish in GameConfig.Fish do
		if string.lower(id) == string.lower(wanted) or string.lower(fish.Rarity) == string.lower(wanted) then
			player:SetAttribute("TestCatch", if string.lower(id) == string.lower(wanted) then id else fish.Rarity)
			return
		end
	end
	warn(`No fish or rarity called "{wanted}"`)
end)

addCommand("TestTutorial", "/tutorial", function(player, wanted)
	local isOff = string.lower(wanted) == "off"
	PlayerData.setTestSave(player, if isOff then nil else `tutorial{os.time()}`)
	print(`Stop and press Play again to {if isOff then "play with your own save" else "start as a new player"}`)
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

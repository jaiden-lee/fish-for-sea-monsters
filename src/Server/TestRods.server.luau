--!strict
-- Only in Studio, until there is a rod shop: type "/rod Reef" in the chat to switch rods.
-- The names are the keys of Rods in GameConfig.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TextChatService = game:GetService("TextChatService")

if not RunService:IsStudio() then
	return
end

local GameConfig = require(ReplicatedStorage:WaitForChild("Shared").GameConfig)
local PlayerData = require(script.Parent:WaitForChild("PlayerData"))

local command = Instance.new("TextChatCommand")
command.Name = "TestRod"
command.PrimaryAlias = "/rod"
command.Triggered:Connect(function(source: TextSource, text: string)
	local player = Players:GetPlayerByUserId(source.UserId)
	local data = player and PlayerData.get(player)
	local wanted = string.lower(string.match(text, "^/rod%s+(%a+)") or "")
	for id in GameConfig.Rods do
		if data and string.lower(id) == wanted then
			data.EquippedRod = id
			print(`{source.Name} now fishes with {id}`)
			return
		end
	end
	warn(`No rod called "{wanted}"`)
end)
command.Parent = TextChatService

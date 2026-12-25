--!strict
-- The Depth and Earning columns in Roblox's player list.
-- They are texts, so they can be short, such as 412K.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CoinText = require(Shared.CoinText)
local PlayerData = require(script.Parent:WaitForChild("PlayerData"))

PlayerData.onLoad(function(player: Player)
	local folder = Instance.new("Folder")
	folder.Name = "leaderstats" -- Roblox looks for this exact name

	local function addColumn(name: string, attribute: string, unit: string)
		local column = Instance.new("StringValue")
		column.Name = name
		local function refresh()
			column.Value = CoinText.format(player:GetAttribute(attribute) :: number? or 0) .. unit
		end
		player:GetAttributeChangedSignal(attribute):Connect(refresh)
		refresh()
		column.Parent = folder
	end
	addColumn("Depth", "MaxDepth", " m")
	addColumn("Earning", "Earning", "/s")

	folder.Parent = player
end)

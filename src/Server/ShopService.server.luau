--!strict
-- The sell shop and the rod shop. Clients only ask, and only while they stand in the shop.
-- Selling pays for fish in the player's bag. Fish in the pond or in their hand are never sold.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared.GameConfig)
local FishingMath = require(Shared.FishingMath)
local FishTraits = require(Shared.FishTraits)
local Inventory = require(script.Parent:WaitForChild("Inventory"))
local PlayerData = require(script.Parent:WaitForChild("PlayerData"))

local settings = GameConfig.Shops
local shops = Workspace:WaitForChild("Map"):WaitForChild("Shops")
local lastAction: { [Player]: number } = {}

local function isInShop(player: Player, shopName: string): boolean
	local zone = (shops :: any)[shopName].Zone :: BasePart
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not root or not root:IsA("BasePart") or not humanoid or humanoid.Health <= 0 then
		return false
	end
	return FishingMath.isInZone(zone, root.Position, settings.ZoneTolerance)
end

-- True when the player may do something in this shop right now.
local function isAllowed(player: Player, shopName: string): boolean
	local now = os.clock()
	local previous = lastAction[player]
	if previous and now - previous < settings.MinSecondsBetweenActions then
		return false
	end
	lastAction[player] = now
	return PlayerData.get(player) ~= nil and isInShop(player, shopName)
end

local function sell(player: Player, fish: Folder): boolean
	if fish == Inventory.heldFish(player) then
		return false
	end
	if not PlayerData.sellFish(player, fish.Name, FishTraits.sellPriceOf(fish)) then
		return false
	end
	Inventory.take(player, fish)
	fish:Destroy()
	return true
end

local function addRemote(name: string, callback: (Player, unknown) -> boolean)
	local remote = Instance.new("RemoteFunction")
	remote.Name = name
	remote.OnServerInvoke = callback
	remote.Parent = ReplicatedStorage
end

addRemote("SellFish", function(player, fishName)
	if typeof(fishName) ~= "string" or not isAllowed(player, "SellShop") then
		return false
	end
	local fish = Inventory.folderOf(player):FindFirstChild(fishName)
	return fish ~= nil and sell(player, fish :: Folder)
end)

addRemote("SellAllFish", function(player)
	if not isAllowed(player, "SellShop") then
		return false
	end
	for _, fish in Inventory.folderOf(player):GetChildren() do
		sell(player, fish :: Folder)
	end
	return true
end)

-- A new rod is equipped right away.
addRemote("BuyRod", function(player, rodId)
	if typeof(rodId) ~= "string" or not GameConfig.Rods[rodId] or not isAllowed(player, "RodShop") then
		return false
	end
	if not PlayerData.buyRod(player, rodId, GameConfig.Rods[rodId].Price) then
		return false
	end
	PlayerData.equipRod(player, rodId)
	return true
end)

addRemote("EquipRod", function(player, rodId)
	if typeof(rodId) ~= "string" or not GameConfig.Rods[rodId] or not isAllowed(player, "RodShop") then
		return false
	end
	local data = PlayerData.get(player)
	if not data or not data.OwnedRods[rodId] then
		return false
	end
	PlayerData.equipRod(player, rodId)
	return true
end)

Players.PlayerRemoving:Connect(function(player)
	lastAction[player] = nil
end)

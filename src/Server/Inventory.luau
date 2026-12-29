--!strict
-- What every player carries. PlayerData saves it, but not where each fish was.
--
-- Every fish is a Folder, named with an id that no other fish ever has. It moves
-- between its owner's Inventory folder and their pond. These attributes are the fish:
--   FishId    key in GameConfig.Fish
--   Size      a number from 1 to 100
--   Mutation  key in GameConfig.Mutations, or "None"
--   Weather   key in GameConfig.WeatherMutations, or missing
--   Keep      true when it can't be sold, or missing
-- And these only say where it is while it's in the inventory:
--   Slot      its hotbar slot, or 0 when it's in the backpack
--   Order     where it comes in the backpack, lowest first
-- The Inventory folder's Held attribute is what's in the player's hand: an item
-- id, "Rod", or "" for nothing. The rod isn't an item, it always has slot 1.
-- Only the server's changes count, clients just read them.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared.GameConfig)
local PlayerData = require(script.Parent:WaitForChild("PlayerData"))

local FIRST_FISH_SLOT = 2 -- slot 1 is the rod
local LAST_SLOT = GameConfig.Backpack.HotbarSlots

local Inventory = {}

Inventory.ROD = "Rod"

local nextNumber = 0 -- for the backpack order

local function newNumber(): number
	nextNumber += 1
	return nextNumber
end

function Inventory.folderOf(player: Player): Folder
	local existing = player:FindFirstChild("Inventory")
	if existing then
		return existing :: Folder
	end
	local folder = Instance.new("Folder")
	folder.Name = "Inventory"
	folder:SetAttribute("Held", Inventory.ROD)
	folder.Parent = player
	return folder
end

local function itemInSlot(folder: Folder, slot: number): Instance?
	for _, item in folder:GetChildren() do
		if item:GetAttribute("Slot") == slot then
			return item
		end
	end
	return nil
end

-- Makes the Folder for a saved fish. It isn't anywhere yet.
function Inventory.makeFish(id: string, saved: PlayerData.Fish): Folder
	local fish = Instance.new("Folder")
	fish.Name = id
	fish:SetAttribute("FishId", saved.FishId)
	fish:SetAttribute("Size", saved.Size)
	fish:SetAttribute("Mutation", saved.Mutation)
	fish:SetAttribute("Weather", saved.Weather)
	fish:SetAttribute("Keep", saved.Keep)
	return fish
end

-- Fish go in the first free hotbar slot, or in the backpack when it's full.
function Inventory.add(player: Player, fish: Folder)
	local folder = Inventory.folderOf(player)
	local slot = 0
	for candidate = FIRST_FISH_SLOT, LAST_SLOT do
		if not itemInSlot(folder, candidate) then
			slot = candidate
			break
		end
	end
	fish:SetAttribute("Slot", slot)
	fish:SetAttribute("Order", newNumber())
	fish.Parent = folder
end

-- Gives the player a new fish. Returns its id, or nil when their data isn't loaded.
function Inventory.addCatch(player: Player, fishId: string, size: number, mutation: string, weather: string, keep: boolean?): string?
	local data = PlayerData.get(player)
	local id = PlayerData.addCatch(player, fishId, size, mutation, weather, keep)
	if not data or not id then
		return nil
	end
	Inventory.add(player, Inventory.makeFish(id, data.Fish[id]))
	return id
end

-- Moves a fish to a hotbar slot, or to the backpack with slot 0.
-- A fish that is already in that slot takes the place of the one that moved.
function Inventory.move(player: Player, itemId: string, slot: number): boolean
	local folder = Inventory.folderOf(player)
	local item = folder:FindFirstChild(itemId)
	if not item then
		return false
	end
	-- slot % 1 also refuses NaN and infinity.
	if slot ~= 0 and (slot % 1 ~= 0 or slot < FIRST_FISH_SLOT or slot > LAST_SLOT) then
		return false
	end
	local from = item:GetAttribute("Slot") :: number
	if from == slot then
		return true
	end
	if slot == 0 then
		item:SetAttribute("Order", newNumber())
	else
		local other = itemInSlot(folder, slot)
		if other then
			other:SetAttribute("Order", item:GetAttribute("Order"))
			other:SetAttribute("Slot", from)
		end
	end
	item:SetAttribute("Slot", slot)
	return true
end

-- Puts an item in the player's hand. Use Inventory.ROD for the rod, or "" for nothing.
function Inventory.hold(player: Player, itemId: string): boolean
	local folder = Inventory.folderOf(player)
	if itemId ~= "" and itemId ~= Inventory.ROD and not folder:FindFirstChild(itemId) then
		return false
	end
	folder:SetAttribute("Held", itemId)
	return true
end

-- The fish in the player's hand, or nil when it isn't a fish.
function Inventory.heldFish(player: Player): Folder?
	local folder = Inventory.folderOf(player)
	return folder:FindFirstChild(folder:GetAttribute("Held") :: string) :: Folder?
end

-- Takes a fish out of the player's inventory, and out of their hand if they hold it.
function Inventory.take(player: Player, fish: Folder)
	local folder = Inventory.folderOf(player)
	if folder:GetAttribute("Held") == fish.Name then
		folder:SetAttribute("Held", "")
	end
	fish.Parent = nil
	fish:SetAttribute("Slot", nil)
	fish:SetAttribute("Order", nil)
end

Players.PlayerAdded:Connect(Inventory.folderOf)
for _, player in Players:GetPlayers() do
	Inventory.folderOf(player)
end

PlayerData.onLoad(function(player, data)
	for _, id in PlayerData.fishIds(data, false) do
		Inventory.add(player, Inventory.makeFish(id, data.Fish[id]))
	end
end)

return Inventory

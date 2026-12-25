--!strict
-- What every player carries. Nothing is saved yet, so it's gone when they leave.
--
-- Each player has an Inventory folder. Every fish is a Folder in it, named with
-- its item id, with these attributes:
--   FishId  key in GameConfig.Fish
--   Slot    its hotbar slot, or 0 when it's in the backpack
--   Order   where it comes in the backpack, lowest first
-- The Inventory folder's Held attribute is what's in the player's hand: an item
-- id, "Rod", or "" for nothing. The rod isn't an item, it always has slot 1.
-- Only the server's changes count, clients just read them.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared.GameConfig)

local FIRST_FISH_SLOT = 2 -- slot 1 is the rod
local LAST_SLOT = GameConfig.Backpack.HotbarSlots

local Inventory = {}

Inventory.ROD = "Rod"

local nextNumber = 0 -- for item ids and the backpack order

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

-- New fish go in the first free hotbar slot, or in the backpack when it's full.
function Inventory.add(player: Player, fishId: string)
	local folder = Inventory.folderOf(player)
	local slot = 0
	for candidate = FIRST_FISH_SLOT, LAST_SLOT do
		if not itemInSlot(folder, candidate) then
			slot = candidate
			break
		end
	end
	local number = newNumber()
	local item = Instance.new("Folder")
	item.Name = `Fish{number}`
	item:SetAttribute("FishId", fishId)
	item:SetAttribute("Slot", slot)
	item:SetAttribute("Order", number)
	item.Parent = folder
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

-- The kind of fish in the player's hand, or nil when it isn't a fish.
function Inventory.heldFish(player: Player): string?
	local folder = Inventory.folderOf(player)
	local item = folder:FindFirstChild(folder:GetAttribute("Held") :: string)
	return if item then item:GetAttribute("FishId") :: string else nil
end

-- Takes the fish out of the player's hand and inventory. Returns what it was.
function Inventory.takeHeldFish(player: Player): string?
	local fishId = Inventory.heldFish(player)
	if not fishId then
		return nil
	end
	local folder = Inventory.folderOf(player)
	local item = folder:FindFirstChild(folder:GetAttribute("Held") :: string)
	folder:SetAttribute("Held", "")
	if item then
		item:Destroy()
	end
	return fishId
end

Players.PlayerAdded:Connect(Inventory.folderOf)
for _, player in Players:GetPlayers() do
	Inventory.folderOf(player)
end

return Inventory

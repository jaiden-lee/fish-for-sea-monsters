--!strict
-- Gives each player a pond, and decides which fish is in which spot.
--
-- Every model in Workspace.Map with a Slots folder is a pond. What's in them is
-- written to ReplicatedStorage.Ponds, and each client draws the fish from that.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared.GameConfig)
local Inventory = require(script.Parent:WaitForChild("Inventory"))

type Pond = {
	State: Folder, -- OwnerId attribute, 0 when free
	Slots: { Folder }, -- FishId attribute, nil when empty
	Discs: { BasePart }, -- the marked spots in the map
	Center: Vector3,
}

local ponds: { Pond } = {}
local lastAction: { [Player]: number } = {}

local function setFish(pond: Pond, index: number, fishId: string?)
	pond.Slots[index]:SetAttribute("FishId", fishId)
	pond.Discs[index].Transparency = if fishId then 1 else 0
end

local function addPond(model: Model, slots: Instance)
	local center, size = model:GetBoundingBox()
	local floor = model:FindFirstChild("Floor")
	local surface = if floor and floor:IsA("BasePart")
		then floor.Position.Y + floor.Size.Y / 2
		else center.Position.Y - size.Y / 2

	local state = Instance.new("Folder")
	state.Name = model.Name
	state:SetAttribute("OwnerId", 0)
	-- Ponds face -Z, so the sign goes above the entrance.
	state:SetAttribute("SignPosition", (center * CFrame.new(0, 7, -size.Z / 2)).Position)
	state:SetAttribute("Center", center.Position)

	local pond: Pond = { State = state, Slots = {}, Discs = {}, Center = center.Position }
	local index = 1
	while slots:FindFirstChild(`Slot{index}`) do
		local disc = slots:FindFirstChild(`Slot{index}`) :: BasePart
		local slot = Instance.new("Folder")
		slot.Name = `Slot{index}`
		-- At the water surface, facing the entrance.
		slot:SetAttribute("Home", CFrame.new(disc.Position.X, surface, disc.Position.Z) * center.Rotation)
		slot.Parent = state
		pond.Slots[index] = slot
		pond.Discs[index] = disc
		index += 1
	end
	table.insert(ponds, pond)
	return state
end

local function pondOf(player: Player): Pond?
	for _, pond in ponds do
		if pond.State:GetAttribute("OwnerId") == player.UserId then
			return pond
		end
	end
	return nil
end

-- With fewer ponds than players, the ones who joined last wait for a free pond.
local function giveFreePonds()
	local waiting = {}
	for _, player in Players:GetPlayers() do
		if not pondOf(player) then
			table.insert(waiting, player)
		end
	end
	for _, pond in ponds do
		if pond.State:GetAttribute("OwnerId") == 0 and waiting[1] then
			local player = table.remove(waiting, 1) :: Player
			pond.State:SetAttribute("OwnerId", player.UserId)
		end
	end
end

-- The player's pond, if they are alive, close enough and not asking too fast.
local function pondInReach(player: Player): Pond?
	local now = os.clock()
	local previous = lastAction[player]
	if previous and now - previous < GameConfig.Pond.MinSecondsBetweenActions then
		return nil
	end
	lastAction[player] = now

	local pond = pondOf(player)
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not pond or not root or not root:IsA("BasePart") or not humanoid or humanoid.Health <= 0 then
		return nil
	end
	if (root.Position - pond.Center).Magnitude > GameConfig.Pond.Reach then
		return nil
	end
	return pond
end

local function firstEmpty(pond: Pond): number?
	for index, slot in pond.Slots do
		if not slot:GetAttribute("FishId") then
			return index
		end
	end
	return nil
end

local placeRemote = Instance.new("RemoteFunction")
placeRemote.Name = "PlaceFish"

local pickUpRemote = Instance.new("RemoteFunction")
pickUpRemote.Name = "PickUpFish"

-- slotIndex is optional. Without it, the fish goes in the first empty spot.
placeRemote.OnServerInvoke = function(player: Player, fishId: unknown, slotIndex: unknown): boolean
	if typeof(fishId) ~= "string" or not GameConfig.Fish[fishId] then
		return false
	end
	if slotIndex ~= nil and typeof(slotIndex) ~= "number" then
		return false
	end
	local pond = pondInReach(player)
	if not pond then
		return false
	end
	local index = if slotIndex ~= nil then slotIndex :: number else firstEmpty(pond)
	local slot = index and pond.Slots[index]
	if not index or not slot or slot:GetAttribute("FishId") then
		return false
	end
	if not Inventory.take(player, fishId) then
		return false
	end
	setFish(pond, index, fishId)
	return true
end

pickUpRemote.OnServerInvoke = function(player: Player, slotIndex: unknown): boolean
	if typeof(slotIndex) ~= "number" then
		return false
	end
	local pond = pondInReach(player)
	local slot = pond and pond.Slots[slotIndex]
	local fishId = slot and slot:GetAttribute("FishId") :: string?
	if not pond or not fishId then
		return false
	end
	setFish(pond, slotIndex, nil)
	Inventory.add(player, fishId)
	return true
end

local pondsFolder = Instance.new("Folder")
pondsFolder.Name = "Ponds"
for _, model in Workspace:WaitForChild("Map"):GetChildren() do
	local slots = model:FindFirstChild("Slots")
	if model:IsA("Model") and slots then
		addPond(model, slots).Parent = pondsFolder
	end
end

Players.PlayerAdded:Connect(giveFreePonds)
Players.PlayerRemoving:Connect(function(player)
	lastAction[player] = nil
	local pond = pondOf(player)
	if pond then
		for index in pond.Slots do
			setFish(pond, index, nil)
		end
		pond.State:SetAttribute("OwnerId", 0)
	end
	task.defer(giveFreePonds) -- after the player is gone from the list
end)
giveFreePonds()

pondsFolder.Parent = ReplicatedStorage
placeRemote.Parent = ReplicatedStorage
pickUpRemote.Parent = ReplicatedStorage

--!strict
-- Gives each player a pond, decides which fish are in it, and pays for them.
--
-- Every model in Workspace.Map.Ponds is a pond. To add one, copy a pond there,
-- move it and change its OwnerColor attribute.
--
-- Each pond has a Folder in ReplicatedStorage.Ponds, and clients draw from that:
--   OwnerId    0 when free
--   Earning    doubloons per second, all its fish together
--   FishLimit  how many fish fit
--   Frame, Size, OwnerColor  where it is and how it looks
-- The fish in the pond are in there too. Inventory says what a fish is. In a pond
-- it also has X and Z attributes, for where it is right now (see PondMath).
--
-- PlayerData saves which fish are in the pond, but not where. The owner's Player also
-- has the Earning attribute, for the player list.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CoinText = require(Shared.CoinText)
local GameConfig = require(Shared.GameConfig)
local PondMath = require(Shared.PondMath)
local Inventory = require(script.Parent:WaitForChild("Inventory"))
local PlayerData = require(script.Parent:WaitForChild("PlayerData"))

type Pond = {
	Model: Instance,
	State: Folder,
	Frame: CFrame,
	Size: Vector3,
}

local ponds: { Pond } = {}
local lastAction: { [Player]: number } = {}

-- Shows the next size and its price on the sign in front of the pond.
local function setFishLimit(model: Instance, state: Folder, limit: number)
	state:SetAttribute("FishLimit", limit)
	local gui = (model :: any).FishLimitSign.Board.Gui
	for _, space in GameConfig.Pond.Space do
		if space.Fish > limit then
			gui.Amount.Text = `{limit} > {space.Fish}`
			CoinText.setRow(gui.Button.Money, CoinText.format(space.Price))
			gui.Button.Visible = true
			return
		end
	end
	gui.Amount.Text = `{limit} (max)`
	gui.Button.Visible = false
end

local function addPond(model: Instance): Folder
	local floor = model:WaitForChild("Floor") :: BasePart
	local frame = floor.CFrame * CFrame.new(0, floor.Size.Y / 2, 0)

	local state = Instance.new("Folder")
	state.Name = model.Name
	state:SetAttribute("OwnerId", 0)
	state:SetAttribute("Earning", 0)
	state:SetAttribute("Frame", frame)
	state:SetAttribute("Size", floor.Size)
	state:SetAttribute("OwnerColor", model:GetAttribute("OwnerColor"))
	setFishLimit(model, state, GameConfig.Pond.Space[1].Fish)

	table.insert(ponds, { Model = model, State = state, Frame = frame, Size = floor.Size })
	return state
end

local function ownerOf(pond: Pond): Player?
	return Players:GetPlayerByUserId(pond.State:GetAttribute("OwnerId") :: number)
end

local function updateEarning(pond: Pond)
	local total = 0
	for _, fish in pond.State:GetChildren() do
		total += PondMath.incomeOf(fish:GetAttribute("FishId") :: string)
	end
	pond.State:SetAttribute("Earning", total)
	local owner = ownerOf(pond)
	if owner then
		owner:SetAttribute("Earning", total)
	end
end

-- Without a position, the fish goes to a random spot. Positions aren't saved, so
-- that is how a player's fish go back in their pond when they join.
local function addFish(pond: Pond, fish: Folder, x: number?, z: number?)
	if not x or not z then
		x, z = PondMath.randomSpot(pond.Size)
	end
	fish:SetAttribute("X", x)
	fish:SetAttribute("Z", z)
	fish.Parent = pond.State
	updateEarning(pond)
end

local function pondOf(player: Player): Pond?
	for _, pond in ponds do
		if pond.State:GetAttribute("OwnerId") == player.UserId then
			return pond
		end
	end
	return nil
end

-- Gives a free pond to a player, with their saved fish in it.
local function claim(pond: Pond, player: Player, data: PlayerData.Data)
	pond.State:SetAttribute("OwnerId", player.UserId)
	setFishLimit(pond.Model, pond.State, data.PondFishLimit)
	for _, id in PlayerData.fishIds(data, true) do
		addFish(pond, Inventory.makeFish(id, data.Fish[id]))
	end
end

-- With fewer ponds than players, the ones who joined last wait for a free pond.
local function giveFreePonds()
	local waiting = {}
	for _, player in Players:GetPlayers() do
		if PlayerData.get(player) and not pondOf(player) then
			table.insert(waiting, player)
		end
	end
	for _, pond in ponds do
		if pond.State:GetAttribute("OwnerId") == 0 and waiting[1] then
			local player = table.remove(waiting, 1) :: Player
			claim(pond, player, PlayerData.get(player) :: PlayerData.Data)
		end
	end
end

local function tooFast(player: Player): boolean
	local now = os.clock()
	local previous = lastAction[player]
	if previous and now - previous < GameConfig.Pond.MinSecondsBetweenActions then
		return true
	end
	lastAction[player] = now
	return false
end

-- Where a living player stands, or nil.
local function standingAt(player: Player): CFrame?
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not root or not root:IsA("BasePart") or not humanoid or humanoid.Health <= 0 then
		return nil
	end
	return root.CFrame
end

local function moveToPond(player: Player, pond: Pond, fish: Folder, x: number?, z: number?)
	Inventory.take(player, fish)
	PlayerData.setInPond(player, fish.Name, true)
	addFish(pond, fish, x, z)
end

local function moveToInventory(player: Player, pond: Pond, fish: Folder)
	PlayerData.setInPond(player, fish.Name, false)
	fish.Parent = nil
	fish:SetAttribute("X", nil)
	fish:SetAttribute("Z", nil)
	updateEarning(pond)
	Inventory.add(player, fish)
end

-- Places the fish in the player's hand where they clicked. x and z are in the pond's Frame.
local placeRemote = Instance.new("RemoteFunction")
placeRemote.Name = "PlaceFish"
placeRemote.OnServerInvoke = function(player: Player, x: unknown, z: unknown): boolean
	-- x ~= x is only true for NaN.
	if typeof(x) ~= "number" or typeof(z) ~= "number" or x ~= x or z ~= z or tooFast(player) then
		return false
	end
	local pond = pondOf(player)
	local standing = standingAt(player)
	if not pond or not standing or not PlayerData.get(player) then
		return false
	end
	local reach = GameConfig.Pond.PlaceReach + GameConfig.Pond.LagTolerance
	if not PondMath.isInPond(pond.Frame, pond.Size, standing.Position, reach) then
		return false
	end
	if #pond.State:GetChildren() >= pond.State:GetAttribute("FishLimit") :: number then
		return false
	end
	local fish = Inventory.heldFish(player)
	if not fish then
		return false
	end
	moveToPond(player, pond, fish, PondMath.clampSpot(pond.Size, x, z))
	return true
end

-- Works from anywhere, because it's done from a menu.
local pickUpRemote = Instance.new("RemoteFunction")
pickUpRemote.Name = "PickUpFish"
pickUpRemote.OnServerInvoke = function(player: Player, fishName: unknown): boolean
	if typeof(fishName) ~= "string" or tooFast(player) then
		return false
	end
	local pond = pondOf(player)
	local fish = pond and pond.State:FindFirstChild(fishName) :: Folder?
	if not pond or not fish or not PlayerData.get(player) then
		return false
	end
	moveToInventory(player, pond, fish)
	return true
end

-- Fills the pond with the player's highest-earning fish. The rest go to the inventory.
local equipBestRemote = Instance.new("RemoteFunction")
equipBestRemote.Name = "EquipBest"
equipBestRemote.OnServerInvoke = function(player: Player): boolean
	if tooFast(player) then
		return false
	end
	local pond = pondOf(player)
	if not pond or not PlayerData.get(player) then
		return false
	end

	local all = pond.State:GetChildren()
	for _, fish in Inventory.folderOf(player):GetChildren() do
		table.insert(all, fish)
	end
	table.sort(all, function(a, b)
		local incomeA = PondMath.incomeOf(a:GetAttribute("FishId") :: string)
		local incomeB = PondMath.incomeOf(b:GetAttribute("FishId") :: string)
		if incomeA ~= incomeB then
			return incomeA > incomeB
		end
		-- Between equals, the ones already in the pond stay there.
		local inPondA, inPondB = a.Parent == pond.State, b.Parent == pond.State
		if inPondA ~= inPondB then
			return inPondA
		end
		return a.Name < b.Name
	end)

	local limit = pond.State:GetAttribute("FishLimit") :: number
	for index, fish in all do
		if index > limit and fish.Parent == pond.State then
			moveToInventory(player, pond, fish :: Folder)
		end
	end
	for index = 1, math.min(limit, #all) do
		if all[index].Parent ~= pond.State then
			moveToPond(player, pond, all[index] :: Folder)
		end
	end
	return true
end

local pondsFolder = Instance.new("Folder")
pondsFolder.Name = "Ponds"
local models = Workspace:WaitForChild("Map"):WaitForChild("Ponds"):GetChildren()
table.sort(models, function(a, b)
	return a.Name < b.Name
end)
for _, model in models do
	addPond(model).Parent = pondsFolder
end

PlayerData.onLoad(giveFreePonds)
Players.PlayerRemoving:Connect(function(player)
	lastAction[player] = nil
	local pond = pondOf(player)
	if pond then
		pond.State:ClearAllChildren()
		updateEarning(pond)
		pond.State:SetAttribute("OwnerId", 0)
		setFishLimit(pond.Model, pond.State, GameConfig.Pond.Space[1].Fish)
	end
	task.defer(giveFreePonds) -- after the player is gone from the list
end)

pondsFolder.Parent = ReplicatedStorage
placeRemote.Parent = ReplicatedStorage
pickUpRemote.Parent = ReplicatedStorage
equipBestRemote.Parent = ReplicatedStorage

-- Payday, every second.
while true do
	task.wait(1)
	for _, pond in ponds do
		local owner = ownerOf(pond)
		local earning = pond.State:GetAttribute("Earning") :: number
		if owner and earning > 0 then
			PlayerData.addDoubloons(owner, earning)
		end
	end
end

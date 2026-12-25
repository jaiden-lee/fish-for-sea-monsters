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
-- A player's money is the Doubloons attribute on the Player. Nothing is saved yet.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CoinText = require(Shared.CoinText)
local GameConfig = require(Shared.GameConfig)
local PondMath = require(Shared.PondMath)
local Inventory = require(script.Parent:WaitForChild("Inventory"))

type Pond = {
	State: Folder,
	Frame: CFrame,
	Size: Vector3,
}

local fishModels = ReplicatedStorage:WaitForChild("FishModels")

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

	table.insert(ponds, { State = state, Frame = frame, Size = floor.Size })
	return state
end

local function updateEarning(pond: Pond)
	local total = 0
	for _, fish in pond.State:GetChildren() do
		total += PondMath.incomeOf(fish:GetAttribute("FishId") :: string)
	end
	pond.State:SetAttribute("Earning", total)
end

-- Without a position, the fish goes to a random spot. Positions won't be saved, so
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

-- From the player to the middle of a fish they place, so big ones don't land on them.
local function placeDistance(fishId: string): number
	local model = fishModels:FindFirstChild(fishId) :: Model
	local size = model:GetExtentsSize() * GameConfig.Fish[fishId].Pond.Scale
	return GameConfig.Pond.PlaceGap + math.max(size.X, size.Z) / 2
end

-- Places the fish in the player's hand in front of them. The client sends nothing,
-- the server knows what they hold and where they stand.
local placeRemote = Instance.new("RemoteFunction")
placeRemote.Name = "PlaceFish"
placeRemote.OnServerInvoke = function(player: Player): boolean
	if tooFast(player) then
		return false
	end
	local pond = pondOf(player)
	local standing = standingAt(player)
	if not pond or not standing then
		return false
	end
	if not PondMath.isInPond(pond.Frame, pond.Size, standing.Position, GameConfig.Pond.LagTolerance) then
		return false
	end
	if #pond.State:GetChildren() >= pond.State:GetAttribute("FishLimit") :: number then
		return false
	end
	local fish = Inventory.takeHeldFish(player)
	if not fish then
		return false
	end
	local distance = placeDistance(fish:GetAttribute("FishId") :: string)
	addFish(pond, fish, PondMath.placeSpot(pond.Frame, pond.Size, standing, distance))
	return true
end

local pickUpRemote = Instance.new("RemoteFunction")
pickUpRemote.Name = "PickUpFish"
pickUpRemote.OnServerInvoke = function(player: Player, fishName: unknown): boolean
	if typeof(fishName) ~= "string" or tooFast(player) then
		return false
	end
	local pond = pondOf(player)
	local standing = standingAt(player)
	local fish = pond and pond.State:FindFirstChild(fishName) :: Folder?
	if not pond or not standing or not fish then
		return false
	end
	local spot = pond.Frame * Vector3.new(fish:GetAttribute("X") :: number, 0, fish:GetAttribute("Z") :: number)
	if (standing.Position - spot).Magnitude > GameConfig.Pond.PickUpDistance + GameConfig.Pond.LagTolerance then
		return false
	end
	fish.Parent = nil
	fish:SetAttribute("X", nil)
	fish:SetAttribute("Z", nil)
	updateEarning(pond)
	Inventory.add(player, fish)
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

local function onPlayer(player: Player)
	player:SetAttribute("Doubloons", 0)
	giveFreePonds()
end

Players.PlayerAdded:Connect(onPlayer)
for _, player in Players:GetPlayers() do
	onPlayer(player)
end
Players.PlayerRemoving:Connect(function(player)
	lastAction[player] = nil
	local pond = pondOf(player)
	if pond then
		pond.State:ClearAllChildren()
		updateEarning(pond)
		pond.State:SetAttribute("OwnerId", 0)
	end
	task.defer(giveFreePonds) -- after the player is gone from the list
end)

pondsFolder.Parent = ReplicatedStorage
placeRemote.Parent = ReplicatedStorage
pickUpRemote.Parent = ReplicatedStorage

-- Payday, every second.
while true do
	task.wait(1)
	for _, pond in ponds do
		local owner = Players:GetPlayerByUserId(pond.State:GetAttribute("OwnerId") :: number)
		local earning = pond.State:GetAttribute("Earning") :: number
		if owner and earning > 0 then
			owner:SetAttribute("Doubloons", owner:GetAttribute("Doubloons") :: number + earning)
		end
	end
end

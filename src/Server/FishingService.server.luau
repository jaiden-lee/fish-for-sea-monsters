--!strict
-- Decides what every cast catches. The client only sends how good the throw was.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared.GameConfig)
local FishingMath = require(Shared.FishingMath)
local FishTraits = require(Shared.FishTraits)
local Inventory = require(script.Parent:WaitForChild("Inventory"))
local PlayerData = require(script.Parent:WaitForChild("PlayerData"))

local castZone = Workspace:WaitForChild("Map"):WaitForChild("FishingHole"):WaitForChild("CastZone") :: BasePart

local random = Random.new()
local lastCast: { [Player]: number } = {}

local castRemote = Instance.new("RemoteFunction")
castRemote.Name = "CastLine"

local function rollFish(regionIndex: number): string?
	local total = 0
	for _, fish in GameConfig.Fish do
		if fish.Region == regionIndex then
			total += fish.Weight
		end
	end

	local roll = random:NextNumber() * total
	for id, fish in GameConfig.Fish do
		if fish.Region == regionIndex then
			roll -= fish.Weight
			if roll <= 0 then
				return id
			end
		end
	end
	return nil
end

local function isOnCastZone(player: Player): boolean
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not root or not root:IsA("BasePart") or not humanoid or humanoid.Health <= 0 then
		return false
	end
	return FishingMath.isInZone(castZone, root.Position, GameConfig.Fishing.ZoneTolerance)
end

-- Returns the catch, or nil when the cast isn't allowed.
castRemote.OnServerInvoke = function(player: Player, power: unknown): any
	-- power ~= power is only true for NaN.
	if typeof(power) ~= "number" or power ~= power then
		return nil
	end

	local now = os.clock()
	local previous = lastCast[player]
	if previous and now - previous < GameConfig.Fishing.MinSecondsBetweenCasts then
		return nil
	end
	if not isOnCastZone(player) then
		return nil
	end

	local data = PlayerData.get(player)
	if not data then
		return nil
	end
	local depth = FishingMath.depthFromPower(power, data.MaxDepth)
	local fishId = rollFish(FishingMath.regionAt(depth))
	if not fishId then
		return nil
	end

	-- The fish is theirs from here on, even if they leave before the cutscene ends.
	local size, mutation = FishTraits.rollSize(), FishTraits.rollMutation()
	if not Inventory.addCatch(player, fishId, size, mutation) then
		return nil
	end
	lastCast[player] = now
	return { FishId = fishId, Size = size, Mutation = mutation, Depth = depth }
end

Players.PlayerRemoving:Connect(function(player)
	lastCast[player] = nil
end)

castRemote.Parent = ReplicatedStorage

--!strict
-- Raises a player's Depth while they stand at the training spot of their own pond.
-- A player who waits for a free pond can't train yet.
-- The client only asks to start, to stop, and to take the x2 button when it shows.
--
-- Clients see these attributes on the Player:
--   IsTraining
--   BoostOffered  true while the x2 button may be tapped
--   BoostEnds     Workspace:GetServerTimeNow() when the current boost ends

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared.GameConfig)
local FishingMath = require(Shared.FishingMath)
local PlayerData = require(script.Parent:WaitForChild("PlayerData"))
local Tutorial = require(script.Parent:WaitForChild("Tutorial"))

local settings = GameConfig.Training
local boost = settings.Boost

local pondModels = Workspace:WaitForChild("Map"):WaitForChild("Ponds")
local ponds = ReplicatedStorage:WaitForChild("Ponds") -- made by PondService, which gives them to players

local random = Random.new()
-- Every visit gets its own session table, so loops from an earlier visit stop by themselves.
local sessions: { [Player]: {} } = {}
local lastStart: { [Player]: number } = {}

local trainRemote = Instance.new("RemoteEvent")
trainRemote.Name = "Train"
local boostRemote = Instance.new("RemoteEvent")
boostRemote.Name = "TakeBoost"

local function zoneOf(player: Player): BasePart?
	for _, pond in ponds:GetChildren() do
		if pond:GetAttribute("OwnerId") == player.UserId then
			return (pondModels :: any)[pond.Name].TrainingSpot.Zone
		end
	end
	return nil
end

local function isAtSpot(player: Player): boolean
	local zone = zoneOf(player)
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not zone or not root or not root:IsA("BasePart") or not humanoid or humanoid.Health <= 0 then
		return false
	end
	return FishingMath.isInZone(zone, root.Position, settings.ZoneTolerance)
end

local function stop(player: Player)
	sessions[player] = nil
	player:SetAttribute("IsTraining", false)
	player:SetAttribute("BoostOffered", false)
	player:SetAttribute("BoostEnds", 0)
end

local function boostEnds(player: Player): number
	return player:GetAttribute("BoostEnds") :: number? or 0
end

-- A boost makes the time between gains pass faster. The gains stay the same size.
local function gainLoop(player: Player, session: {})
	local trained = 0 -- seconds since the last gain, with boosted ones counting more
	while true do
		local dt = task.wait()
		if sessions[player] ~= session then
			return
		end
		local isBoosted = Workspace:GetServerTimeNow() < boostEnds(player)
		trained += dt * (if isBoosted then boost.Multiplier else 1)
		if trained < settings.GainEvery then
			continue
		end
		trained -= settings.GainEvery
		if not isAtSpot(player) then
			stop(player)
			return
		end
		local data = PlayerData.get(player)
		if not data then
			return
		end
		PlayerData.train(player, GameConfig.Anchors[data.AnchorLevel].Gain)
	end
end

local function boostLoop(player: Player, session: {})
	local gap = if Tutorial.stepOf(player) == "Train" then GameConfig.Tutorial.FirstBoostGap else nil
	while true do
		task.wait(gap or random:NextNumber(boost.MinGap, boost.MaxGap))
		gap = nil
		if sessions[player] ~= session then
			return
		end
		local data = PlayerData.get(player)
		if data and data.MaxDepth >= GameConfig.Fishing.MaxDepth then
			return -- there is nothing left to gain
		end
		player:SetAttribute("BoostOffered", true)
		task.wait(boost.StaysFor)
		if sessions[player] ~= session then
			return
		end
		player:SetAttribute("BoostOffered", false)
		-- The next gap starts when a boost they took is over.
		task.wait(math.max(0, boostEnds(player) - Workspace:GetServerTimeNow()))
	end
end

trainRemote.OnServerEvent:Connect(function(player: Player, wantsToTrain: unknown)
	if wantsToTrain ~= true then
		if sessions[player] then
			stop(player)
		end
		return
	end

	local now = os.clock()
	local previous = lastStart[player]
	if sessions[player] or (previous and now - previous < settings.MinSecondsBetweenStarts) then
		return
	end
	if not PlayerData.get(player) or not isAtSpot(player) then
		return
	end
	lastStart[player] = now

	local session = {}
	sessions[player] = session
	player:SetAttribute("BoostOffered", false)
	player:SetAttribute("BoostEnds", 0)
	player:SetAttribute("IsTraining", true)
	task.spawn(gainLoop, player, session)
	task.spawn(boostLoop, player, session)
end)

boostRemote.OnServerEvent:Connect(function(player: Player)
	if sessions[player] and player:GetAttribute("BoostOffered") then
		player:SetAttribute("BoostOffered", false)
		player:SetAttribute("BoostEnds", Workspace:GetServerTimeNow() + boost.LastsFor)
	end
end)

Players.PlayerRemoving:Connect(function(player)
	sessions[player] = nil
	lastStart[player] = nil
end)

trainRemote.Parent = ReplicatedStorage
boostRemote.Parent = ReplicatedStorage

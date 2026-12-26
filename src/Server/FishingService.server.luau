--!strict
-- Decides what every cast catches. The client only sends how good the throw was.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared.GameConfig)
local FishingMath = require(Shared.FishingMath)
local FishTraits = require(Shared.FishTraits)
local Luck = require(Shared.Luck)
local Inventory = require(script.Parent:WaitForChild("Inventory"))
local PlayerData = require(script.Parent:WaitForChild("PlayerData"))

local map = Workspace:WaitForChild("Map")
local castZones = map:WaitForChild("FishingHole"):WaitForChild("CastZones") -- one on every dock
local layers = map:WaitForChild("FishingLayers") -- its Center attribute is where the fishing line hangs

local random = Random.new()
local lastCast: { [Player]: number } = {}
local focuses: { [Player]: { BasePart } } = {} -- keep the layers of their cast loaded

local leaveLayerRemote = Instance.new("RemoteEvent")
leaveLayerRemote.Name = "LeaveLayer"

local castRemote = Instance.new("RemoteFunction")
castRemote.Name = "CastLine"

local function randomFish(regionIndex: number, rarity: string): string?
	local ids = {}
	for id, fish in GameConfig.Fish do
		if fish.Region == regionIndex and fish.Rarity == rarity then
			table.insert(ids, id)
		end
	end
	return if #ids > 0 then ids[random:NextInteger(1, #ids)] else nil
end

local function rollFish(regionIndex: number, boost: number): string?
	for _, step in GameConfig.CatchChance.RarestFirst do
		local id = randomFish(regionIndex, step.Rarity)
		if id and random:NextNumber() < step.Chance * boost then
			return id
		end
	end
	return randomFish(regionIndex, "Common")
end

-- The /catch command of TestRods picks the next fish, only in Studio. The second one is true for a fish that isn't in the game yet.
local function testFish(player: Player, regionIndex: number): (string?, boolean)
	local wanted = if RunService:IsStudio() then player:GetAttribute("TestCatch") :: string? else nil
	if not wanted then
		return nil, false
	end
	player:SetAttribute("TestCatch", nil)
	if GameConfig.Fish[wanted] or GameConfig.UpcomingFish[wanted] then
		return wanted, GameConfig.UpcomingFish[wanted] ~= nil
	end
	local upcoming = {}
	for id, fish in GameConfig.UpcomingFish do
		if fish.Rarity == wanted then
			table.insert(upcoming, id)
		end
	end
	if #upcoming > 0 then
		return upcoming[random:NextInteger(1, #upcoming)], true
	end
	return randomFish(regionIndex, wanted), false
end

local function leaveLayers(player: Player)
	local parts = focuses[player]
	focuses[player] = nil
	for _, focus in parts or {} do
		player:RemoveReplicationFocus(focus)
		focus:Destroy()
	end
end

-- The layers are far below the map, so Roblox only loads one while something there is a focus of the player.
local function addFocus(player: Player, position: Vector3): BasePart
	local focus = Instance.new("Part")
	focus.Name = "CastFocus"
	focus.Size = Vector3.one
	focus.Transparency = 1
	focus.Anchored = true
	focus.CanCollide = false
	focus.CanQuery = false
	focus.CanTouch = false
	focus.Position = position
	focus.Parent = Workspace
	player:AddReplicationFocus(focus)
	task.spawn(function()
		pcall(function()
			player:RequestStreamAroundAsync(position, GameConfig.LayerView.LoadTime)
		end)
	end)
	return focus
end

-- Loads every layer the hook falls through. Returns the middle of the top of each one, and the height of the last.
local function loadLayers(player: Player, depth: number): ({ Vector3 }, number)
	leaveLayers(player)
	local center = layers:GetAttribute("Center") :: Vector3
	local last, progress = FishingMath.regionProgress(depth)
	local tops, parts, height = {}, {}, 0
	for index = 1, last do
		local layer = layers:WaitForChild(GameConfig.Regions[index].Layer)
		height = layer:GetAttribute("Height") :: number
		tops[index] = Vector3.new(center.X, layer:GetAttribute("Top") :: number, center.Z)
		local position = if index == last
			then FishingMath.hookPosition(tops[index], height, index, progress)
			else tops[index] - Vector3.yAxis * height / 2
		parts[index] = addFocus(player, position)
	end
	focuses[player] = parts
	task.delay(GameConfig.LayerView.FocusTime, function()
		if focuses[player] == parts then
			leaveLayers(player)
		end
	end)
	return tops, height
end

local function isOnCastZone(player: Player): boolean
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not root or not root:IsA("BasePart") or not humanoid or humanoid.Health <= 0 then
		return false
	end
	return FishingMath.isInAnyZone(castZones, root.Position, GameConfig.Fishing.ZoneTolerance)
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

	local rodId = data.EquippedRod
	if not GameConfig.Rods[rodId] then
		rodId = GameConfig.NewPlayer.Rod -- a rod that isn't in the game anymore
	end
	local dice = Luck.rollDice(rodId)
	local region = FishingMath.regionAt(depth)
	local boost = Luck.boost(Luck.total(dice), region)

	local test, isPreview = testFish(player, region)
	local fishId = test or rollFish(region, boost)
	if not fishId then
		return nil
	end

	-- The fish is theirs from here on, even if they leave before the cutscene ends.
	local size, mutation = FishTraits.rollSize(boost), FishTraits.rollMutation(boost)
	if isPreview then
		size, mutation = 1, FishTraits.NO_MUTATION
	end
	local id = if isPreview then nil else Inventory.addCatch(player, fishId, size, mutation)
	if not id and not isPreview then
		return nil
	end
	lastCast[player] = now

	local layerTops, layerHeight = loadLayers(player, depth)
	return {
		Id = id,
		IsPreview = isPreview, -- only to look at, they don't get it
		FishId = fishId,
		Size = size,
		Mutation = mutation,
		Depth = depth,
		Rod = rodId,
		Dice = dice, -- what each die landed on
		LayerTops = layerTops, -- the client may not have loaded the layers yet
		LayerHeight = layerHeight,
	}
end

leaveLayerRemote.OnServerEvent:Connect(leaveLayers)
Players.PlayerRemoving:Connect(function(player)
	lastCast[player] = nil
	leaveLayers(player)
end)

leaveLayerRemote.Parent = ReplicatedStorage
castRemote.Parent = ReplicatedStorage

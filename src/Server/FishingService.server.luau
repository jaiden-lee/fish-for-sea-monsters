--!strict
-- Decides what every cast catches. The client only sends how good the throw was, and in which region.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared.GameConfig)
local FishingMath = require(Shared.FishingMath)
local FishTraits = require(Shared.FishTraits)
local Luck = require(Shared.Luck)
local Weather = require(Shared.Weather)
local Inventory = require(script.Parent:WaitForChild("Inventory"))
local PlayerData = require(script.Parent:WaitForChild("PlayerData"))
local Tutorial = require(script.Parent:WaitForChild("Tutorial"))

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

-- Without a region it looks in all of them.
local function randomFish(regionIndex: number?, rarity: string): string?
	local ids = {}
	for id, fish in GameConfig.Fish do
		if (not regionIndex or not fish.Region or fish.Region == regionIndex) and fish.Rarity == rarity then
			table.insert(ids, id)
		end
	end
	return if #ids > 0 then ids[random:NextInteger(1, #ids)] else nil
end

local function rollFish(regionIndex: number, luck: number, depth: number): string?
	local power = Luck.power(luck, depth)
	local forgottenBoost = Luck.forgottenBoost(luck, depth)
	local roll = random:NextNumber()
	for id, fish in GameConfig.Fish do
		if fish.Chance and (fish.Region == nil or fish.Region == regionIndex) then
			roll -= fish.Chance * forgottenBoost
			if roll < 0 then
				return id
			end
		end
	end
	local secret = randomFish(regionIndex, "Secret")
	if secret and random:NextNumber() < GameConfig.CatchChance.Secret * Luck.rarestBoost(power) then
		return secret
	end
	return randomFish(regionIndex, GameConfig.Regions[regionIndex].Rarities[Luck.rollStep(power)])
end

-- The /catch command of TestRods picks the next fish and how it looks, only in Studio.
local function testLook(player: Player, name: string): any
	local wanted = if RunService:IsStudio() then player:GetAttribute(name) else nil
	if wanted then
		player:SetAttribute(name, nil)
	end
	return wanted
end

local function testFish(player: Player, regionIndex: number): string?
	local wanted = if RunService:IsStudio() then player:GetAttribute("TestCatch") :: string? else nil
	if not wanted then
		return nil
	end
	player:SetAttribute("TestCatch", nil)
	return if GameConfig.Fish[wanted] then wanted else randomFish(regionIndex, wanted) or randomFish(nil, wanted)
end

local function leaveLayers(player: Player)
	local parts = focuses[player]
	focuses[player] = nil
	for _, focus in parts or {} do
		player:RemoveReplicationFocus(focus)
		focus:Destroy()
	end
end

-- The layers are far below the map. A focus down there loads one, and Roblox only moves thrown effects near a focus.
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

-- Every layer the player can reach is sent to them ahead, deepest first, and stays. LayerLoader gets its meshes and
-- textures then, so the first cast doesn't fall into an empty one. Needs PersistentPerPlayer on the layer.
local function sendLayers(player: Player)
	local depth = player:GetAttribute("MaxDepth") :: number? -- nil until their save is loaded
	if not depth then
		return
	end
	for index = FishingMath.regionAt(depth), 1, -1 do
		local layer = layers:WaitForChild(GameConfig.Regions[index].Layer) :: Model
		if not table.find(layer:GetPersistentPlayers(), player) then
			layer:AddPersistentPlayer(player)
		end
	end
end

local function onPlayerAdded(player: Player)
	player:GetAttributeChangedSignal("MaxDepth"):Connect(function()
		sendLayers(player)
	end)
	sendLayers(player)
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
castRemote.OnServerInvoke = function(player: Player, power: unknown, region: unknown): any
	-- power ~= power is only true for NaN.
	if typeof(power) ~= "number" or power ~= power then
		return nil
	end
	if typeof(region) ~= "number" or not GameConfig.Regions[region] then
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
	if Tutorial.stepOf(player) ~= "" then
		region = 1 -- also when training already opened the next one
	end
	if region > FishingMath.regionAt(data.MaxDepth) then
		return nil -- they haven't reached it yet
	end
	local depth = FishingMath.depthFromPower(power, data.MaxDepth, region)

	local rodId = data.EquippedRod
	if not GameConfig.Rods[rodId] then
		rodId = GameConfig.NewPlayer.Rod -- a rod that isn't in the game anymore
	end
	local special = Tutorial.nextCatch(player)
	local diceRod = if special and special.DiceRod then special.DiceRod else rodId
	local dice = Luck.rollDice(diceRod)
	local luck = Luck.total(dice)
	local catchPower = Luck.power(luck, depth)

	local fishId = if special then special.FishId else testFish(player, region) or rollFish(region, luck, depth)
	if not fishId then
		return nil
	end

	-- The fish is theirs from here on, even if they leave before the cutscene ends.
	local sky = Weather.kindNow()
	local size = testLook(player, "TestSize") or FishTraits.rollSize(catchPower)
	local mutation = testLook(player, "TestMutation") or FishTraits.rollMutation(sky, catchPower)
	local weather = testLook(player, "TestFishWeather") or FishTraits.rollWeather(sky, catchPower)
	if special then
		size, mutation, weather = GameConfig.FishSize.Min, FishTraits.NO_MUTATION, FishTraits.NO_MUTATION
	end
	local id = Inventory.addCatch(player, fishId, size, mutation, weather, special ~= nil and special.Keep)
	if not id then
		return nil
	end
	lastCast[player] = now

	local layerTops, layerHeight = loadLayers(player, depth)
	return {
		Id = id,
		FishId = fishId,
		Size = size,
		Mutation = mutation,
		Weather = weather,
		Depth = depth,
		Rod = diceRod, -- whose dice they are
		Dice = dice, -- what each die landed on
		LayerTops = layerTops, -- the client may not have loaded the layers yet
		LayerHeight = layerHeight,
	}
end

leaveLayerRemote.OnServerEvent:Connect(leaveLayers)
Players.PlayerAdded:Connect(onPlayerAdded)
for _, player in Players:GetPlayers() do
	task.spawn(onPlayerAdded, player)
end
Players.PlayerRemoving:Connect(function(player)
	lastCast[player] = nil
	leaveLayers(player)
end)

leaveLayerRemote.Parent = ReplicatedStorage
castRemote.Parent = ReplicatedStorage

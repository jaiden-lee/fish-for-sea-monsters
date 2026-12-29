--!strict
-- Teleports players to their own pond or to the shops. Clients only ask, with one of these:
--   Plot, Shop  the Arrive part of their pond, or the one between the two shops
--   Training    in front of the training sign of their pond
--   RodShop     inside the rod shop, so its panel opens
-- Players also start in front of their own pond, every time they spawn.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local GameConfig = require(ReplicatedStorage:WaitForChild("Shared").GameConfig)
local Tutorial = require(script.Parent:WaitForChild("Tutorial"))

local settings = GameConfig.Travel
local map = Workspace:WaitForChild("Map")
local pondModels = map:WaitForChild("Ponds")
local shops = map:WaitForChild("Shops")
local ponds = ReplicatedStorage:WaitForChild("Ponds") -- made by PondService, which gives them to players
local lastTrip: { [Player]: number } = {}

-- On the ground at a spot, facing something that may be higher.
local function facing(spot: Vector3, target: Vector3): CFrame
	return CFrame.lookAt(spot, Vector3.new(target.X, spot.Y, target.Z))
end

local function pondModelOf(player: Player): any
	for _, pond in ponds:GetChildren() do
		if pond:GetAttribute("OwnerId") == player.UserId then
			return (pondModels :: any)[pond.Name]
		end
	end
	return nil
end

-- Where they land and look.
local function placeOf(player: Player, name: unknown): CFrame?
	if name == "Shop" then
		return (shops :: any).Arrive.CFrame
	elseif name == "RodShop" then
		local shop = (shops :: any).RodShop
		return facing(shop.Pad.Position, shop.Board.Position)
	elseif name == "Plot" or name == "Training" then
		local model = pondModelOf(player)
		if model and name == "Training" then
			local board: BasePart = model.TrainingSign.Board
			local spot = board.Position + board.CFrame.LookVector * settings.SignDistance
			return facing(Vector3.new(spot.X, model.Arrive.Position.Y, spot.Z), board.Position)
		end
		return if model then model.Arrive.CFrame else nil
	end
	return nil
end

-- The character's root and Humanoid, when it may be moved right now.
local function movable(player: Player): (BasePart?, Humanoid?)
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not root or not root:IsA("BasePart") or not humanoid or humanoid.Health <= 0 or player:GetAttribute("IsTraining") then
		return nil, nil
	end
	return root, humanoid
end

local function moveTo(root: BasePart, humanoid: Humanoid, place: CFrame)
	humanoid.Sit = false
	root.AssemblyLinearVelocity = Vector3.zero
	local height = humanoid.HipHeight + root.Size.Y / 2 + 0.2;
	(root.Parent :: Model):PivotTo(place + Vector3.yAxis * height)
end

local travelRemote = Instance.new("RemoteFunction")
travelRemote.Name = "Travel"
-- Returns where they land and look, or nil when they stay where they are.
travelRemote.OnServerInvoke = function(player: Player, name: unknown): CFrame?
	local now = os.clock()
	if now - (lastTrip[player] or 0) < settings.MinSecondsBetween then
		return nil
	end
	local place = placeOf(player, name)
	if not place or not movable(player) then
		return nil
	end
	lastTrip[player] = now
	pcall(function()
		player:RequestStreamAroundAsync(place.Position, settings.LoadTime)
	end)

	local root, humanoid = movable(player) -- loading takes a moment, so look again
	if not root or not humanoid or not root.Parent then
		return nil
	end
	moveTo(root, humanoid, place)
	return place
end

-- Tells the client where they were put, so it can turn the camera.
local sentHomeRemote = Instance.new("RemoteEvent")
sentHomeRemote.Name = "SentHome"
sentHomeRemote.Parent = ReplicatedStorage

-- Right after joining, their save and pond are still loading, so they wait at the shops for a moment.
-- Without a free pond they stay there.
local function sendHome(player: Player, character: Model)
	local spawnedAt = os.clock()
	character:WaitForChild("HumanoidRootPart", settings.HomeWait)
	task.wait(settings.HomeDelay)
	local place = placeOf(player, "Plot")
	while not place and os.clock() - spawnedAt < settings.HomeWait do
		task.wait(0.1)
		place = placeOf(player, "Plot")
	end
	if not place or player.Character ~= character then
		return
	end
	if Tutorial.stepOf(player) == "Catch" then
		place *= CFrame.Angles(0, math.pi, 0) -- new players look at the dock, where they start
	end
	pcall(function()
		player:RequestStreamAroundAsync(place.Position, settings.LoadTime)
	end)
	local root, humanoid = movable(player)
	-- Someone who already used a teleport button stays where they went.
	if root and humanoid and root.Parent == character and (lastTrip[player] or 0) < spawnedAt then
		moveTo(root, humanoid, place)
		sentHomeRemote:FireClient(player, place)
	end
end

local function watchPlayer(player: Player)
	player.CharacterAdded:Connect(function(character)
		sendHome(player, character)
	end)
	if player.Character then
		task.spawn(sendHome, player, player.Character)
	end
end

Players.PlayerAdded:Connect(watchPlayer)
for _, player in Players:GetPlayers() do
	watchPlayer(player)
end
Players.PlayerRemoving:Connect(function(player)
	lastTrip[player] = nil
end)
travelRemote.Parent = ReplicatedStorage

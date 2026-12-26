--!strict
-- Teleports players to their own pond or to the shops. Clients only ask, with "Plot" or "Shop".
-- The Arrive part of each pond, and the one in Workspace.Map.Shops, is where they land and look.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local GameConfig = require(ReplicatedStorage:WaitForChild("Shared").GameConfig)

local settings = GameConfig.Travel
local map = Workspace:WaitForChild("Map")
local pondModels = map:WaitForChild("Ponds")
local shops = map:WaitForChild("Shops")
local ponds = ReplicatedStorage:WaitForChild("Ponds") -- made by PondService, which gives them to players
local lastTrip: { [Player]: number } = {}

local function placeOf(player: Player, name: unknown): BasePart?
	if name == "Shop" then
		return (shops :: any).Arrive
	elseif name == "Plot" then
		for _, pond in ponds:GetChildren() do
			if pond:GetAttribute("OwnerId") == player.UserId then
				return (pondModels :: any)[pond.Name].Arrive
			end
		end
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
	humanoid.Sit = false
	root.AssemblyLinearVelocity = Vector3.zero
	local height = humanoid.HipHeight + root.Size.Y / 2 + 0.2;
	(root.Parent :: Model):PivotTo(place.CFrame + Vector3.yAxis * height)
	return place.CFrame
end

Players.PlayerRemoving:Connect(function(player)
	lastTrip[player] = nil
end)
travelRemote.Parent = ReplicatedStorage

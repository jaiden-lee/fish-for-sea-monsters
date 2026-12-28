--!strict
-- Players can't walk into the water: Map.WaterWalls stops them at the shore, except at the pens.
-- The walls only stop the collision group "Players". Everything else ignores them, or they would block clicks on signs.
-- Anyone who gets past the walls anyway couldn't get back out, so they return to the spawn.

local Players = game:GetService("Players")
local Workspace = game:GetService("Workspace")

local CHECK_EVERY = 0.5 -- seconds
local WET = 1 -- studs below the sea

local map = Workspace:WaitForChild("Map")
local seaLevel = (map:WaitForChild("BeaconFalls") :: Model):GetPivot().Position.Y
local spawnPart = map:WaitForChild("MapSpawn") :: BasePart

local function joinGroup(part: Instance)
	if part:IsA("BasePart") then
		part.CollisionGroup = "Players"
	end
end

local function watchCharacter(character: Model)
	character.DescendantAdded:Connect(joinGroup)
	for _, part in character:GetDescendants() do
		joinGroup(part)
	end
end

local function watchPlayer(player: Player)
	player.CharacterAdded:Connect(watchCharacter)
	if player.Character then
		watchCharacter(player.Character)
	end
end

Players.PlayerAdded:Connect(watchPlayer)
for _, player in Players:GetPlayers() do
	watchPlayer(player)
end

while true do
	task.wait(CHECK_EVERY)
	for _, player in Players:GetPlayers() do
		local character = player.Character
		local root = character and character:FindFirstChild("HumanoidRootPart")
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		if not root or not root:IsA("BasePart") or root.Anchored or not humanoid or humanoid.Health <= 0 then
			continue
		end
		local height = humanoid.HipHeight + root.Size.Y / 2 -- of the root above the feet
		if root.Position.Y - height < seaLevel - WET then
			root.AssemblyLinearVelocity = Vector3.zero;
			(character :: Model):PivotTo(spawnPart.CFrame + Vector3.yAxis * (height + 0.2))
		end
	end
end

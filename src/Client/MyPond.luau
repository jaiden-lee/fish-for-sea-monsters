--!strict
-- Finds this player's own pond. PondService says what a pond is.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local player = Players.LocalPlayer
local ponds = ReplicatedStorage:WaitForChild("Ponds")
local pondModels = Workspace:WaitForChild("Map"):WaitForChild("Ponds")

local MyPond = {}

-- Nil while the player waits for a free pond.
function MyPond.get(): Instance?
	for _, pond in ponds:GetChildren() do
		if pond:GetAttribute("OwnerId") == player.UserId then
			return pond
		end
	end
	return nil
end

-- The training spot of this player's pond. Nil without a pond, or while the map loads.
function MyPond.trainingSpot(): Instance?
	local pond = MyPond.get()
	local model = pond and pondModels:FindFirstChild(pond.Name)
	return if model then model:FindFirstChild("TrainingSpot") else nil
end

-- "4/6"
function MyPond.countText(pond: Instance): string
	return `{#pond:GetChildren()}/{pond:GetAttribute("FishLimit")}`
end

function MyPond.isFull(pond: Instance): boolean
	return #pond:GetChildren() >= pond:GetAttribute("FishLimit") :: number
end

return MyPond

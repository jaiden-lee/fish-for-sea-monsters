--!strict
-- Moves the colors of every Rainbow fish this player can see: in ponds, hands and menus.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local FishModel = require(Shared:WaitForChild("FishModel"))
local GameConfig = require(Shared:WaitForChild("GameConfig"))

while true do
	task.wait(GameConfig.Rainbow.UpdateEvery)
	local shift = Workspace:GetServerTimeNow() / GameConfig.Rainbow.CycleTime % 1
	for _, model in CollectionService:GetTagged(FishModel.RAINBOW_TAG) do
		FishModel.setRainbow(model, shift)
	end
end

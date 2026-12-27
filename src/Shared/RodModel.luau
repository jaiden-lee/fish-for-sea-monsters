--!strict
-- Makes a fishing rod to hold, throw or show in a picture.
--
-- The models are in ReplicatedStorage.ToolModels.Rods, one per key of Rods in GameConfig. They come from Blender,
-- see "Fishing rods" in the stud-modeling skill. The pivot is the middle of the grip. Up runs along the pole,
-- the reel is at the front and the crank on the right. Everything is welded to the PrimaryPart.
-- src/Client/RodMotion.local.luau turns the reel and moves the glowing pieces of every rod with the tag.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local GameConfig = require(script.Parent:WaitForChild("GameConfig"))

local toolModels = ReplicatedStorage:WaitForChild("ToolModels")

local RodModel = {}

RodModel.TAG = "FishingRod"
RodModel.TIP = Vector3.new(0, 6.4, -0.1) -- where the string starts, from the pivot
RodModel.FLOAT_TOP = 0.84 -- where the string ties to ToolModels.Bobber, above its pivot. BOB_TOP in bobber.py

-- The plain rod from before, when a model is missing.
local function makePlain(withLine: boolean): Model
	local model = (toolModels:WaitForChild("Rod") :: Model):Clone()
	local grip = model:FindFirstChild("Grip") :: BasePart
	model.PrimaryPart = grip
	for _, name in if withLine then {} else { "Line", "LineTop", "Bobber" } do
		local part = model:FindFirstChild(name)
		if part then
			part:Destroy()
		end
	end
	for _, part in model:GetChildren() do
		if part:IsA("BasePart") and part ~= grip then
			local weld = Instance.new("WeldConstraint")
			weld.Part0 = grip
			weld.Part1 = part
			weld.Parent = part
		end
	end
	return model
end

-- A new rod. Without withLine it has no hanging string and bobber.
function RodModel.make(rodId: string?, withLine: boolean?): Model
	local rods = toolModels:FindFirstChild("Rods")
	local template = rods and (rods:FindFirstChild(rodId or "") or rods:FindFirstChild(GameConfig.NewPlayer.Rod))
	local model: Model
	if template then
		model = (template :: Model):Clone()
		local line = model:FindFirstChild("Line")
		if line and not withLine then
			line:Destroy()
		end
		model:AddTag(RodModel.TAG)
	else
		model = makePlain(withLine == true)
	end
	model.Name = rodId or GameConfig.NewPlayer.Rod
	for _, part in model:GetDescendants() do
		if part:IsA("BasePart") then
			part.Anchored = false
			part.CanCollide = false
			part.CanQuery = false
			part.CanTouch = false
			part.Massless = true
		end
	end
	return model
end

return RodModel

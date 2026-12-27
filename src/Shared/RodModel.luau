--!strict
-- Makes a fishing rod to hold, throw or show in a picture.
--
-- The models are in ReplicatedStorage.ToolModels.Rods, one per key of Rods in GameConfig. They come from Blender,
-- see "Fishing rods" in the stud-modeling skill. The pivot is the middle of the grip. Up runs along the pole,
-- the reel is at the front and the crank on the right. Everything is welded to the PrimaryPart.
-- Every rod has its own string (Line) and bobber (the Bobber model inside it).
-- src/Client/RodMotion.local.luau turns the reel and moves the glowing pieces of every rod with the tag.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local GameConfig = require(script.Parent:WaitForChild("GameConfig"))

local toolModels = ReplicatedStorage:WaitForChild("ToolModels")

local RodModel = {}

RodModel.TAG = "FishingRod"
RodModel.TIP = Vector3.new(0, 6.4, -0.1) -- where the string starts, from the pivot
RodModel.BOBBER_TAG = "FishingBobber"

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

local function findRod(rodId: string?): Instance?
	local rods = toolModels:FindFirstChild("Rods")
	return rods and (rods:FindFirstChild(rodId or "") or rods:FindFirstChild(GameConfig.NewPlayer.Rod))
end

local function makeLoose(model: Model)
	for _, part in model:GetDescendants() do
		if part:IsA("BasePart") then
			part.Anchored = false
			part.CanCollide = false
			part.CanQuery = false
			part.CanTouch = false
			part.Massless = true
		end
	end
end

-- Only the bobber of a rod, for the throw. Its PrimaryPart is anchored and the rest is welded to that.
-- The pivot is its middle, and the string ties on at its Top attribute, in studs above that at scale 1.
function RodModel.makeBobber(rodId: string?): Model
	local rod = findRod(rodId)
	local bobber = ((rod :: Instance):FindFirstChild("Bobber") :: Model):Clone()
	makeLoose(bobber)
	local body = bobber.PrimaryPart :: BasePart
	local joint = body:FindFirstChild("Joint")
	if joint then
		joint:Destroy()
	end
	body.Anchored = true
	bobber:AddTag(RodModel.BOBBER_TAG)
	return bobber
end

-- A new rod. Without withLine it has no hanging string and bobber.
function RodModel.make(rodId: string?, withLine: boolean?): Model
	local template = findRod(rodId)
	local model: Model
	if template then
		model = (template :: Model):Clone()
		for _, name in { "Line", "Bobber" } do
			local hanging = model:FindFirstChild(name)
			if hanging and not withLine then
				hanging:Destroy()
			elseif hanging and name == "Bobber" then
				hanging:AddTag(RodModel.BOBBER_TAG)
			end
		end
		model:AddTag(RodModel.TAG)
	else
		model = makePlain(withLine == true)
	end
	model.Name = rodId or GameConfig.NewPlayer.Rod
	makeLoose(model)
	return model
end

return RodModel

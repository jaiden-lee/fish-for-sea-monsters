--!strict
-- Fills a ViewportFrame with a picture of a fish or the rod.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local FishModel = require(Shared:WaitForChild("FishModel"))
local FishTraits = require(Shared:WaitForChild("FishTraits"))
local RodModel = require(Shared:WaitForChild("RodModel"))

local ItemPicture = {}

ItemPicture.ROD = "Rod"

-- kind is ItemPicture.ROD, a key in GameConfig.Fish, or nil for nothing.
-- mutation is the fish's, and can be left out. For a rod it's the key in GameConfig.Rods. Does nothing if the picture already shows it.
function ItemPicture.set(picture: any, kind: string?, mutation: string?)
	if picture:GetAttribute("Kind") == kind and picture:GetAttribute("Mutation") == mutation then
		return
	end
	picture:SetAttribute("Kind", kind)
	picture:SetAttribute("Mutation", mutation)
	for _, child in picture:GetChildren() do
		if child:IsA("Model") or child:IsA("Camera") then -- not the UIScale that makes it pop
			child:Destroy()
		end
	end
	if not kind then
		return
	end
	local isRod = kind == ItemPicture.ROD
	local model = if isRod
		then RodModel.make(mutation, true)
		else FishModel.make(kind, mutation or FishTraits.NO_MUTATION, 1) :: Model
	-- Center it, whatever its pivot is.
	local box = model:GetBoundingBox()
	model:PivotTo(CFrame.new(-box.Position) * model:GetPivot())
	model.Parent = picture

	local size = model:GetExtentsSize()
	local camera = Instance.new("Camera")
	camera.FieldOfView = 20
	if isRod then
		-- Seen from the side and turned, so it fills the square corner to corner.
		camera.CFrame = CFrame.lookAt(Vector3.new(size.Y * 2.35, 0, 0), Vector3.zero) * CFrame.Angles(0, 0, math.rad(45))
	else
		camera.CFrame = CFrame.lookAt(Vector3.new(-1, 0.35, -1).Unit * size.Magnitude * 2.3, Vector3.zero)
	end
	camera.Parent = picture
	picture.CurrentCamera = camera
end

return ItemPicture

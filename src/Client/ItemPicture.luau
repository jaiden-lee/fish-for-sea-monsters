--!strict
-- Fills a ViewportFrame with a picture of a fish or the rod.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local fishModels = ReplicatedStorage:WaitForChild("FishModels")
local rodModel = ReplicatedStorage:WaitForChild("ToolModels"):WaitForChild("Rod") :: Model

local ItemPicture = {}

ItemPicture.ROD = "Rod"

-- kind is ItemPicture.ROD, a key in GameConfig.Fish, or nil for nothing.
-- Does nothing if the picture already shows it.
function ItemPicture.set(picture: any, kind: string?)
	if picture:GetAttribute("Kind") == kind then
		return
	end
	picture:SetAttribute("Kind", kind)
	picture:ClearAllChildren()
	if not kind then
		return
	end
	local isRod = kind == ItemPicture.ROD
	local template = if isRod then rodModel else fishModels:WaitForChild(kind) :: Model
	local model = template:Clone()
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

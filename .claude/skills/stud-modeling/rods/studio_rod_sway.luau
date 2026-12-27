-- Makes RodLineSway again from its formula in make_rods.py, because uploading an FBX file leaves out its animation.
-- Run it with execute_luau in Edit, after RodLine.fbx is in Workspace. Returns the ID for ANIMATION in studio_rods.luau.
-- UPDATE is the ID of the uploaded sway, to replace it instead of making a second one. GROUP owns a new one.
-- With both empty it only puts the KeyframeSequence in ServerStorage, to look at it.
local UPDATE = "" -- "rbxassetid://..."
local GROUP = 0
local SECONDS, STEPS, LEAN = 4, 60, math.rad(40) -- the same as in make_rods.py

local mesh
for _, part in workspace:GetDescendants() do
	if part:IsA("MeshPart") and string.match(part.Name, "^RodLine") then
		mesh = part
	end
end
local names = { "Root", "Line1", "Line2", "Line3", "Line4", "Line5", "Line6", "Line7", "Bobber" }
local rests, at = {}, CFrame.identity -- how every bone is turned, seen from the mesh
local bone = mesh
for index, name in names do
	bone = bone[name]
	at *= bone.CFrame.Rotation
	rests[index] = at
end
-- Blender's x, y, z is -x, z, y in the mesh.
local foreAxis, asideAxis = -Vector3.xAxis, Vector3.new(0, -math.sin(LEAN), -math.cos(LEAN))

local clip = Instance.new("KeyframeSequence")
clip.Name = "RodLineSway"
clip.Loop = true
clip.Priority = Enum.AnimationPriority.Idle
for step = 0, STEPS do
	local keyframe = Instance.new("Keyframe")
	keyframe.Time = SECONDS * step / STEPS
	local a = math.pi * 2 * step / STEPS
	local parent: Instance = Instance.new("Pose") -- the importer puts the armature on top too
	parent.Name = "RodLineBones"
	parent.Parent = keyframe
	for index, name in names do
		local pose = Instance.new("Pose")
		pose.Name = name
		if index > 1 then
			local i = index - 1
			local late, size = 0.42 * i, 1 + 0.42 * i
			local fore = size * (math.sin(a - late) + 0.35 * math.sin(2 * a - late * 1.6))
			local aside = size * 0.7 * math.sin(a - late + 1.9)
			if name == "Bobber" then
				fore, aside = fore * -1.2, aside * -1.2
			end
			local turn = CFrame.fromAxisAngle(foreAxis, math.rad(fore)) * CFrame.fromAxisAngle(asideAxis, math.rad(aside))
			pose.CFrame = rests[index]:Inverse() * turn * rests[index]
		end
		pose.Parent = parent
		parent = pose
	end
	keyframe.Parent = clip
end

if UPDATE == "" and GROUP == 0 then
	clip.Parent = game.ServerStorage
	return "In ServerStorage"
end
local options = if UPDATE ~= ""
	then { UpdateTarget = UPDATE }
	else {
		Name = "RodLineSway",
		Description = "The string and bobber of the fishing rods",
		CreatorId = GROUP,
		CreatorType = Enum.AssetCreatorType.Group,
	}
local result, id = game:GetService("AssetService"):CreatePlatformContentAsync(clip, Enum.AssetType.Animation, options)
return `{result} {id}`

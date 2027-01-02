--!strict
-- How players hold a big fish: both arms up, with the fish over their head. Everyone sees it.
-- BackpackService puts the fish there and the tag on the Tool. Every held fish hides while its owner fishes or trains.
-- The camera never changes for it (asked for by Kai). The fish always stays solid too.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local FISH_TAG = "HeldFish"
-- Straight up and a little to the outside. The other joints of the arms are straight.
local POSE = {
	RightShoulder = CFrame.Angles(math.rad(172), 0, math.rad(12)),
	LeftShoulder = CFrame.Angles(math.rad(172), 0, math.rad(-12)),
	RightElbow = CFrame.identity,
	LeftElbow = CFrame.identity,
	RightWrist = CFrame.identity,
	LeftWrist = CFrame.identity,
}

type Held = { Player: Player, Joints: { [any]: CFrame }, Model: Model? }
local localPlayer = Players.LocalPlayer
local held: { [Instance]: Held } = {}

local function add(tool: Instance)
	local character = tool.Parent
	local player = character and Players:GetPlayerFromCharacter(character :: Model)
	if not character or not player then
		return
	end
	local joints = {}
	for _, joint in character:GetDescendants() do
		if tool:GetAttribute("Overhead") and POSE[joint.Name] and (joint:IsA("Motor6D") or joint:IsA("AnimationConstraint")) then
			joints[joint] = POSE[joint.Name]
		end
	end
	held[tool] = { Player = player, Joints = joints, Model = tool:FindFirstChildWhichIsA("Model") }
end

local function remove(tool: Instance)
	held[tool] = nil
end

-- The Animator writes the arm pose before PreSimulation, so change it here.
RunService.PreSimulation:Connect(function()
	for tool, hold in held do
		local busy = hold.Player:GetAttribute("IsTraining") or (hold.Player == localPlayer and hold.Player:GetAttribute("InScene"))
		hold.Model = hold.Model or tool:FindFirstChildWhichIsA("Model")
		if hold.Model then
			local parent = if busy then nil else tool
			if hold.Model.Parent ~= parent then
				hold.Model.Parent = parent
			end
		end
		if not busy then
			for joint, pose in hold.Joints do
				joint.Transform = pose
			end
		end
	end
end)

CollectionService:GetInstanceAddedSignal(FISH_TAG):Connect(add)
CollectionService:GetInstanceRemovedSignal(FISH_TAG):Connect(remove)
for _, tool in CollectionService:GetTagged(FISH_TAG) do
	add(tool)
end

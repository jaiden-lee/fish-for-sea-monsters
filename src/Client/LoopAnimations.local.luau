--!strict
-- Plays every Animation with the LoopAnimation tag on a loop, such as ButtonSwim inside Button.
-- The Animation sits next to the Animator, inside the model's AnimationController. A copy of the model plays by itself too.
-- Creatures out of view pause, so a full server stays fast.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local GameConfig = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("GameConfig"))
local Sight = require(script.Parent:WaitForChild("Sight"))

local TAG = "LoopAnimation"
local random = Random.new()

type Playing = { Track: AnimationTrack?, Model: Model?, Radius: number, Paused: boolean }
local playing: { [Instance]: Playing } = {}

local function play(animation: Instance)
	-- Animations only play in Workspace, not in storage or in pictures on the screen.
	local controller = animation.Parent
	if playing[animation] or not animation:IsA("Animation") or not controller or not animation:IsDescendantOf(Workspace) then
		return
	end
	local mine: Playing = { Radius = 0, Paused = false }
	playing[animation] = mine
	local animator = controller:WaitForChild("Animator", 10)
	if playing[animation] ~= mine or not animator or not animator:IsA("Animator") or not animator:IsDescendantOf(Workspace) then
		if playing[animation] == mine then
			playing[animation] = nil
		end
		return
	end
	local track = animator:LoadAnimation(animation)
	mine.Track = track
	track.Looped = true
	track:Play(0)
	-- Start somewhere random, so copies of one fish don't move in step. The length is 0 until it's loaded.
	while track.Length == 0 and playing[animation] == mine do
		task.wait(0.1)
	end
	if playing[animation] ~= mine then
		return
	end
	track.TimePosition = random:NextNumber() * track.Length
	local model = controller.Parent
	if model and model:IsA("Model") then
		mine.Radius = model:GetExtentsSize().Magnitude / 2
		mine.Model = model -- from now on it can pause
	end
end

-- Also when it only leaves Workspace for a while, like a held fish does while its owner fishes. It starts again when it's back.
local function stop(animation: Instance)
	local old = playing[animation]
	playing[animation] = nil
	if old and old.Track then
		old.Track:Stop(0)
		old.Track:Destroy()
	end
end

CollectionService:GetInstanceAddedSignal(TAG):Connect(play)
CollectionService:GetInstanceRemovedSignal(TAG):Connect(stop)
for _, animation in CollectionService:GetTagged(TAG) do
	task.spawn(play, animation)
end

while true do
	task.wait(GameConfig.Sight.PauseEvery)
	Sight.look()
	for _, item in playing do
		if item.Model and item.Track then
			local paused = not Sight.isSeen(item.Model:GetPivot().Position, item.Radius)
			if paused ~= item.Paused then
				item.Paused = paused
				item.Track:AdjustSpeed(if paused then 0 else 1)
			end
		end
	end
end

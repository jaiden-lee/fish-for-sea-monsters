--!strict
-- Plays every Animation with the LoopAnimation tag on a loop, such as ButtonSwim inside Button.
-- The Animation sits next to the Animator, inside the model's AnimationController. A copy of the model plays by itself too.

local CollectionService = game:GetService("CollectionService")
local Workspace = game:GetService("Workspace")

local TAG = "LoopAnimation"
local random = Random.new()

local function play(animation: Instance)
	-- Animations only play in Workspace, not in storage or in pictures on the screen.
	local controller = animation.Parent
	if not animation:IsA("Animation") or not controller or not animation:IsDescendantOf(Workspace) then
		return
	end
	local animator = controller:WaitForChild("Animator", 10)
	if not animator or not animator:IsA("Animator") or not animator:IsDescendantOf(Workspace) then
		return
	end
	local track = animator:LoadAnimation(animation)
	track.Looped = true
	track:Play(0)
	-- Start somewhere random, so copies of one fish don't move in step. The length is 0 until it's loaded.
	while track.Length == 0 and animation:IsDescendantOf(Workspace) do
		task.wait(0.1)
	end
	track.TimePosition = random:NextNumber() * track.Length
end

CollectionService:GetInstanceAddedSignal(TAG):Connect(play)
for _, animation in CollectionService:GetTagged(TAG) do
	task.spawn(play, animation)
end

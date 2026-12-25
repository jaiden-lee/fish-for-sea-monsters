--!strict
-- Shows the rod's dice while the hook sinks. They all roll, and land one by one while the
-- luck number climbs. The server already rolled them, this only plays it.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local Luck = require(Shared:WaitForChild("Luck"))
local Palette = require(Shared:WaitForChild("Palette"))

local settings = GameConfig.Luck

-- Which of the 9 dots show for each number, counted from the top left.
local DOTS = {
	{ 5 },
	{ 1, 9 },
	{ 1, 5, 9 },
	{ 1, 3, 7, 9 },
	{ 1, 3, 5, 7, 9 },
	{ 1, 3, 4, 6, 7, 9 },
}

local LuckRoll = {}

local function showFace(die: any, number: number)
	for dot = 1, 9 do
		die.Face[`Dot{dot}`].Visible = table.find(DOTS[number], dot) ~= nil
	end
end

-- Shows the dice of a cast. frame is LuckRoll in FishingGui, and sinkTime is how long the
-- hook would sink without dice. Returns how long it has to sink, and a function that
-- shows how the dice look after that many seconds.
function LuckRoll.start(frame: any, rodId: string, rolls: { number }, sinkTime: number): (number, (number) -> ())
	local kinds = GameConfig.Rods[rodId].Dice
	local duration = math.max(sinkTime, #kinds * settings.MinTimePerDie + settings.CountTime)
	local timePerDie = (duration - settings.CountTime) / #kinds

	local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	frame.Skip.Text = if touch then "TAP TO SKIP" else "CLICK TO SKIP"

	for _, child in frame.Dice:GetChildren() do
		if child:IsA("Frame") then
			child:Destroy()
		end
	end
	local dice = {}
	for index, kind in kinds do
		local die = frame.DieTemplate:Clone()
		die.Name = `Die{index}`
		die.LayoutOrder = index
		die.Face.BackgroundColor3 = Palette.Dice[kind]
		die.Multiplier.Text = `x{rolls[index]}`
		die.Visible = true
		die.Parent = frame.Dice
		table.insert(dice, die)
	end

	local lastFace = -1
	local function show(elapsed: number)
		local face = math.floor(elapsed / settings.FaceTime)
		local luck = 1
		local pop = 1
		for index, die in dice do
			local sinceLanding = elapsed - index * timePerDie
			local landed = sinceLanding >= 0
			die.Multiplier.Visible = landed
			if landed then
				local alpha = math.min(sinceLanding / settings.CountTime, 1)
				local size = 1 + settings.PopSize * math.sin(alpha * math.pi)
				showFace(die, rolls[index])
				die.Face.Rotation = 0
				die.Pop.Scale = size
				pop = math.max(pop, size)
				luck *= 1 + (rolls[index] - 1) * alpha
			else
				if face ~= lastFace then
					local range = settings.Dice[kinds[index]]
					showFace(die, math.random(range.Min, range.Max))
				end
				die.Face.Rotation = math.sin(elapsed * settings.RollTiltSpeed + index) * settings.RollTilt
			end
		end
		lastFace = face
		frame.Skip.Visible = elapsed < duration
		frame.Amount.Text = `Luck {Luck.format(luck)}`
		frame.Amount.Pop.Scale = pop
	end
	show(0)
	frame.Visible = true
	return duration, show
end

return LuckRoll

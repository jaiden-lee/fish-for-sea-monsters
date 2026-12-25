--!strict
-- Shows the rod's dice landing one by one while the luck number climbs.
-- The server already rolled them, this only plays it.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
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

local skipped = false

local function showFace(die: any, number: number)
	for dot = 1, 9 do
		die.Face[`Dot{dot}`].Visible = table.find(DOTS[number], dot) ~= nil
	end
end

-- Calls onStep with 0 to 1 every frame. A skip jumps to the end.
local function animate(duration: number, onStep: (number) -> ())
	local elapsed = 0
	while elapsed < duration and not skipped do
		elapsed += RunService.PreRender:Wait()
		onStep(math.min(elapsed / duration, 1))
	end
	onStep(1)
end

function LuckRoll.skip()
	skipped = true
end

-- frame is LuckRoll in FishingGui. Returns when the player has seen the result.
function LuckRoll.play(frame: any, rodId: string, rolls: { number }, luck: number)
	skipped = false
	local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	frame.Skip.Text = if touch then "TAP TO SKIP" else "CLICK TO SKIP"
	frame.Amount.Text = `Luck {Luck.format(1)}`

	for _, child in frame.Dice:GetChildren() do
		if child:IsA("Frame") then
			child:Destroy()
		end
	end
	local dice = {}
	for index, kind in GameConfig.Rods[rodId].Dice do
		local die = frame.DieTemplate:Clone()
		die.Name = `Die{index}`
		die.LayoutOrder = index
		die.Face.BackgroundColor3 = Palette.Dice[kind]
		die.Multiplier.Visible = false
		showFace(die, GameConfig.Luck.Dice[kind].Max)
		die.Visible = true
		die.Parent = frame.Dice
		table.insert(dice, die)
	end
	frame.Visible = true

	local shown = 1
	for index, die in dice do
		local range = settings.Dice[GameConfig.Rods[rodId].Dice[index]]
		local lastFace = 0
		animate(settings.RollTime, function(alpha)
			local face = math.floor(alpha * settings.RollTime / settings.FaceTime)
			if face ~= lastFace then
				lastFace = face
				showFace(die, math.random(range.Min, range.Max))
			end
			die.Face.Rotation = math.sin(alpha * math.pi * 4) * 14 * (1 - alpha)
		end)
		showFace(die, rolls[index])
		die.Multiplier.Text = `x{rolls[index]}`
		die.Multiplier.Visible = true

		local from = shown
		local to = if index == #dice then luck else from * rolls[index]
		animate(settings.CountTime, function(alpha)
			frame.Amount.Text = `Luck {Luck.format(from + (to - from) * alpha)}`
			frame.Amount.Pop.Scale = 1 + settings.PopSize * math.sin(alpha * math.pi)
			die.Pop.Scale = 1 + settings.PopSize * math.sin(alpha * math.pi)
		end)
		shown = to
	end

	task.wait(settings.ResultTime) -- not skipped, so the final number is always readable
	frame.Visible = false
end

return LuckRoll

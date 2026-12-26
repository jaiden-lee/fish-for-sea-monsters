--!strict
-- Rolls the rod's dice on the screen. They all tumble, and land one by one while the luck
-- number climbs. The server already rolled them, this only plays it.
-- LuckScene plays what happens in the water at the same time.

local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local Luck = require(Shared:WaitForChild("Luck"))
local Palette = require(Shared:WaitForChild("Palette"))

local Sfx = require(script.Parent:WaitForChild("Sfx"))
local UiStyle = require(script.Parent:WaitForChild("UiStyle"))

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
local LOWEST_STRENGTH = 0.2 -- even the worst roll does something
local CLOVER_GAP = 0.06 -- from the luck text, a share of its box
local OFF_SCREEN = 2.2 -- how far below its place a die starts, in dice

type Spark = { gui: any, position: Vector2, velocity: Vector2, age: number }

local LuckRoll = {}

local function showFace(die: any, number: number)
	for dot = 1, 9 do
		die.Face[`Dot{dot}`].Visible = table.find(DOTS[number], dot) ~= nil
	end
end

local function clear(frame: any)
	for _, child in frame:GetChildren() do
		if child.Name == "Spark" then
			child:Destroy()
		end
	end
	for _, child in frame.Dice:GetChildren() do
		if child:IsA("Frame") then
			child:Destroy()
		end
	end
end

-- How strong the effects are for this much luck, from 0 to 1.
local function strengthOf(luck: number): number
	return math.clamp(LOWEST_STRENGTH + (1 - LOWEST_STRENGTH) * math.log(luck) / math.log(settings.FullStrengthLuck), 0, 1)
end

-- Plays the dice of a cast, and returns when they're gone. frame is LuckRoll in FishingGui.
-- onLand gets how strong the effects should be and how far along the dice are, both 0 to 1.
-- Once isSkipped returns true, all dice land at once.
function LuckRoll.play(
	frame: any,
	rodId: string,
	rolls: { number },
	isSkipped: () -> boolean,
	onLand: (number, number) -> ()
)
	local kinds = GameConfig.Rods[rodId].Dice
	local count = #kinds
	local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	local calm = GuiService.ReducedMotionEnabled
	local amount, rays = frame.Amount, frame.Rays

	clear(frame)
	local dice = {}
	local landTimes: { number } = {}
	for index, kind in kinds do
		local die = frame.DieTemplate:Clone()
		die.Name = `Die{index}`
		die.LayoutOrder = index
		UiStyle.setIcon(die.Face, `Die{kind}`)
		die.Multiplier.Text = `x{rolls[index]}`
		die.Multiplier.Visible = false
		die.Visible = true
		die.Parent = frame.Dice
		dice[index] = die
		local extra = if index == count and count > 1 then settings.LastDieExtraTime else 0
		landTimes[index] = settings.FirstDieTime + (index - 1) * settings.TimePerDie + extra
	end

	amount.Rainbow.Enabled = false
	amount.TextColor3 = Palette.Ui.Text
	amount.Position = UDim2.fromScale(0.5, amount.Position.Y.Scale)
	rays.Visible = false
	frame.Skip.Text = if touch then "TAP TO SKIP" else "CLICK TO SKIP"
	frame.Skip.Visible = true
	frame.Position = UDim2.fromScale(0.5, 0.5)
	frame.Visible = true
	local rolling = Sfx.loop("DiceRoll", frame)
	-- Also stops when a cast is cut short, which hides the frame.
	frame:GetPropertyChangedSignal("Visible"):Once(function()
		rolling:Destroy()
	end)

	local elapsed = 0
	local landed = 0
	local lastLanding = -math.huge
	local luck, shownLuck, countFrom = 1, 1, 1
	local strength = 0
	local lastFace = -1
	local sparks: { Spark } = {}

	local function throwSparks(die: any)
		local corner: Vector2 = frame.AbsolutePosition
		local center = die.Face.AbsolutePosition - corner + die.Face.AbsoluteSize / 2
		local unit = frame.AbsoluteSize.Y
		for _ = 1, math.floor(5 + 11 * strength) do
			local spark = frame.SparkTemplate:Clone()
			spark.Name = "Spark"
			spark.BackgroundColor3 = if math.random() < 0.5 then Palette.Ui.Text else Palette.Ui.Fills.Gold.Color
			spark.Visible = true
			spark.Parent = frame
			local turn = math.rad(math.random(200, 340)) -- upwards
			local speed = unit * (0.25 + math.random() * 0.55)
			table.insert(sparks, {
				gui = spark,
				position = center,
				velocity = Vector2.new(math.cos(turn), math.sin(turn)) * speed,
				age = 0,
			})
		end
	end

	local function moveSparks(dt: number)
		for index = #sparks, 1, -1 do
			local spark = sparks[index]
			spark.age += dt
			if spark.age > 0.7 then
				spark.gui:Destroy()
				table.remove(sparks, index)
				continue
			end
			spark.velocity += Vector2.new(0, frame.AbsoluteSize.Y * 1.8 * dt)
			spark.position += spark.velocity * dt
			spark.gui.Position = UDim2.fromOffset(spark.position.X, spark.position.Y)
			spark.gui.Rotation = spark.age * 500
			spark.gui.BackgroundTransparency = spark.age / 0.7
			spark.gui.Stroke.Transparency = spark.age / 0.7
		end
	end

	local function land(index: number)
		local die = dice[index]
		landed = index
		landTimes[index] = elapsed
		showFace(die, rolls[index])
		die.Face.Rotation = 0
		die.Multiplier.Visible = true
		die.Ring.Visible = true
		luck *= rolls[index]
		strength = strengthOf(luck)
		throwSparks(die)
	end

	while true do
		local dt = RunService.PreRender:Wait()
		elapsed += dt

		-- Landings
		local skip = isSkipped()
		local before = landed
		while landed < count and (skip or elapsed >= landTimes[landed + 1]) do
			land(landed + 1)
		end
		if landed > before then
			countFrom = shownLuck
			lastLanding = elapsed
			-- Every die sounds higher than the last, and hits harder with more luck.
			Sfx.play("DieLand", 1, 1 + 0.4 * (landed - 1) / math.max(count - 1, 1))
			Sfx.play("DieBoom", strength)
			if landed == count then
				rolling:Destroy()
				Sfx.play("LuckDone", strength)
			end
			onLand(strength, landed / count)
		end
		local done = landed == count
		if done and elapsed - lastLanding >= (if skip then settings.SkippedFinalTime else settings.FinalTime) then
			break
		end

		-- Dice
		local face = math.floor(elapsed / settings.FaceTime)
		for index, die in dice do
			local drop = math.clamp((elapsed - (index - 1) * settings.DropDelay) / settings.DropTime, 0, 1)
			local up = TweenService:GetValue(drop, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
			die.Face.Position = UDim2.fromScale(0.5, 0.5 + (1 - up) * OFF_SCREEN)
			if index <= landed then
				local since = elapsed - landTimes[index]
				local alpha = math.min(since / settings.CountTime, 1)
				die.Face.Pop.Scale = 1 + settings.PopSize * (1 - alpha) ^ 2
				die.Face.White.BackgroundTransparency = alpha
				local ringAlpha = math.min(since / 0.4, 1)
				local out = 1 - (1 - ringAlpha) ^ 3
				die.Ring.Size = UDim2.fromScale(1 + out, 1 + out)
				die.Ring.Stroke.Transparency = ringAlpha
			else
				if face ~= lastFace then
					local range = settings.Dice[kinds[index]]
					showFace(die, math.random(range.Min, range.Max))
				end
				-- The next die to land swells and shakes harder.
				local tense = 0
				if index == landed + 1 then
					tense = math.clamp(1 - (landTimes[index] - elapsed) / settings.TenseTime, 0, 1)
				end
				die.Face.Pop.Scale = 1 + 0.15 * tense
				die.Face.Rotation = math.sin(elapsed * settings.RollTiltSpeed * (1 + tense) + index)
					* settings.RollTilt
					* (1 + tense * 0.5)
			end
		end
		lastFace = face
		moveSparks(dt)

		-- Luck number
		local since = elapsed - lastLanding
		local alpha = math.clamp(since / settings.CountTime, 0, 1)
		shownLuck = countFrom + (luck - countFrom) * alpha
		amount.Text = `Luck {Luck.format(shownLuck)}`
		-- A clover on each side of the text.
		local reach = amount.TextBounds.X / amount.AbsoluteSize.X / 2 + CLOVER_GAP
		amount.CloverLeft.Position = UDim2.fromScale(0.5 - reach, 0.5)
		amount.CloverRight.Position = UDim2.fromScale(0.5 + reach, 0.5)
		local grown = 1 + 0.25 * strength
		amount.Pop.Scale = grown + settings.PopSize * (1 - alpha) ^ 2 * (if landed > 0 then 1 else 0)
		amount.TextColor3 = Palette.Ui.Text:Lerp(Palette.Ui.Fills.Gold.Color, strength)
		if done then
			if luck >= settings.RainbowLuck then
				amount.TextColor3 = Color3.new(1, 1, 1) -- the gradient multiplies this
				amount.Rainbow.Enabled = true
				amount.Rainbow.Offset = Vector2.new(math.sin(elapsed * 3) * 0.3, 0)
			end
			frame.Skip.Visible = false
			local open = TweenService:GetValue(math.min(since / 0.35, 1), Enum.EasingStyle.Back, Enum.EasingDirection.Out)
			-- A luck of 1 gets no rays.
			local size = 1.2 * math.sqrt((strength - LOWEST_STRENGTH) / (1 - LOWEST_STRENGTH)) * open
			rays.Visible = true
			rays.Size = UDim2.fromScale(size, size)
			rays.Rotation = if calm then 0 else elapsed * 25
		end

		-- The whole screen part jolts, and settles again.
		local jolt = if landed > 0 and not calm then 0.02 * strength * math.exp(-since * 9) else 0
		frame.Position = UDim2.fromScale(
			0.5 + math.noise(elapsed * 20, 0.5) * jolt,
			0.5 + math.noise(0.5, elapsed * 20) * jolt
		)
	end

	-- Dice fall away and the number shrinks.
	local left = 0
	while left < 1 do
		local dt = RunService.PreRender:Wait()
		left = math.min(left + dt / settings.LeaveTime, 1)
		moveSparks(dt)
		for _, die in dice do
			die.Face.Position = UDim2.fromScale(0.5, 0.5 + left * left * OFF_SCREEN)
			die.Multiplier.Visible = false
			die.Ring.Visible = false
		end
		amount.Pop.Scale = (1 + 0.25 * strength) * (1 - left)
		rays.Size = UDim2.fromScale(rays.Size.X.Scale * (1 - left), rays.Size.Y.Scale * (1 - left))
	end
	frame.Visible = false
	clear(frame)
end

return LuckRoll

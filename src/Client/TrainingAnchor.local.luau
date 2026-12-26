--!strict
-- Moves the anchor and rope of every pond's training spot, and the arms of its owner
-- while they pull it. A boost speeds up only that owner's anchor. An anchor waits at
-- the top while its owner isn't training.
--
-- The hole is only a flat black shape. The anchor passes through it into the ground.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local Palette = require(Shared:WaitForChild("Palette"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))

local settings = GameConfig.Training
local ROUND_TIME = settings.DropTime + settings.DeepTime + settings.PullTime + settings.TopTime
-- The rope is made of pieces in two colors so you can see it move. Shorter pieces
-- would seem to run backwards when it's fast.
local PIECE = 3 -- studs
local ROPE_WIDTH = 0.35
local UP = Vector3.yAxis

local ponds = ReplicatedStorage:WaitForChild("Ponds")
local pondModels = Workspace:WaitForChild("Map"):WaitForChild("Ponds")

local folder = Instance.new("Folder")
folder.Name = "TrainingRopes"
folder.Parent = Workspace

-- Rope ----------------------------------------------------------------------

local function newRope(length: number): { Part }
	local pieces = {}
	for index = 1, math.ceil(length / PIECE) + 2 do
		local piece = Instance.new("Part")
		piece.Name = "Rope"
		piece.Color = if index % 2 == 0 then Palette.Map.Rope else Palette.Map.Beam
		piece.Material = Enum.Material.SmoothPlastic
		piece.Anchored = true
		piece.CanCollide = false
		piece.CanQuery = false
		piece.CanTouch = false
		piece.CastShadow = false
		piece.Parent = folder
		table.insert(pieces, piece)
	end
	return pieces
end

-- Lays the pieces from one point to another. shift slides them toward the end.
local function layRope(pieces: { Part }, from: Vector3, to: Vector3, shift: number)
	local length = (to - from).Magnitude
	local direction = (to - from).Unit
	local start = shift % (PIECE * 2) - PIECE * 2
	for index, piece in pieces do
		local first = math.max(start + (index - 1) * PIECE, 0)
		local last = math.min(start + index * PIECE, length)
		if last - first > 0.01 then
			piece.Size = Vector3.new(ROPE_WIDTH, ROPE_WIDTH, last - first)
			local middle = from + direction * (first + last) / 2
			piece.CFrame = CFrame.lookAt(middle, middle + direction, Vector3.xAxis)
			piece.Transparency = 0
		else
			piece.Transparency = 1
		end
	end
end

-- How far down the anchor is in studs, and how much rope was pulled in this round.
local function anchorAt(clock: number): (number, number)
	local t = clock % ROUND_TIME
	if t < settings.DropTime then
		local alpha = TweenService:GetValue(t / settings.DropTime, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		return settings.Travel * alpha, 0
	end
	t -= settings.DropTime + settings.DeepTime
	if t < 0 then
		return settings.Travel, 0
	end
	-- Pulled up in tugs, one for each hand.
	local alpha = 1 - (1 - math.min(t / settings.PullTime, 1)) ^ settings.PullSlowdown
	local tugs = settings.Travel / settings.PullLength * 2
	local pulled = settings.Travel * (alpha - math.sin(alpha * tugs * math.pi * 2) / (tugs * math.pi * 2) * 0.8)
	return settings.Travel - pulled, pulled
end

-- The sound that belongs to this part of the round, or "".
local function partAt(clock: number): string
	local t = clock % ROUND_TIME
	if t < settings.DropTime then
		return "AnchorDrop"
	end
	t -= settings.DropTime + settings.DeepTime
	return if t >= 0 and t < settings.PullTime then "AnchorPull" else ""
end

-- Arms ----------------------------------------------------------------------

type Arm = { Target: Attachment, Control: IKControl, Offset: number }

local function holdRope(character: Model, grip: BasePart): { Arm }
	local list = {}
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	if not humanoid then
		return list
	end
	for index, side in { "Right", "Left" } do
		local hand = character:FindFirstChild(side .. "Hand")
		local upperArm = character:FindFirstChild(side .. "UpperArm")
		if hand and upperArm then
			local target = Instance.new("Attachment")
			target.Name = side .. "HandOnRope"
			target.Parent = grip
			local control = Instance.new("IKControl")
			control.Type = Enum.IKControlType.Position
			control.ChainRoot = upperArm
			control.EndEffector = hand
			control.Target = target
			control.SmoothTime = 0.05
			control.Parent = humanoid
			table.insert(list, { Target = target, Control = control, Offset = (index - 1) / 2 })
		end
	end
	return list
end

local function releaseRope(arms: { Arm })
	for _, arm in arms do
		arm.Control:Destroy()
		arm.Target:Destroy()
	end
	table.clear(arms)
end

-- Each hand pulls the rope down, lets go and reaches back up, while the other one pulls.
local function moveHands(arms: { Arm }, grip: BasePart, ropeStart: Vector3, pulled: number)
	local ropeDown = (grip.Position - ropeStart).Unit
	for _, arm in arms do
		local phase = (pulled / settings.PullLength + arm.Offset) % 1
		local along, away
		if phase < 0.5 then
			along, away = phase * 2, 0
		else
			along, away = 2 - phase * 2, math.sin((phase - 0.5) * math.pi * 2) * 0.5
		end
		arm.Target.WorldPosition = grip.Position
			+ ropeDown * (along - 0.5) * settings.PullLength / 2
			- grip.CFrame.LookVector * away
	end
end

-- Spots ---------------------------------------------------------------------

-- The character of a pond's owner while they train, or nil.
local function trainingOwner(pond: Instance): (Player?, Model?)
	local owner = Players:GetPlayerByUserId(pond:GetAttribute("OwnerId") :: number)
	if owner and owner:GetAttribute("IsTraining") then
		return owner, owner.Character
	end
	return nil, nil
end

local function runSpot(pond: Instance)
	local spot = pondModels:WaitForChild(pond.Name):WaitForChild("TrainingSpot")
	local anchor = spot:WaitForChild("Anchor") :: Model
	local pulley = spot:WaitForChild("Pulley") :: BasePart -- the rope goes over this
	local coil = spot:WaitForChild("Coil") :: BasePart -- the loose end lies here
	local grip = spot:WaitForChild("Grip") :: BasePart -- where the player holds the rope

	local topPivot = anchor:GetPivot()
	local anchorSide = pulley.Position + pulley.CFrame.LookVector * pulley.Size.Z / 2
	local playerSide = pulley.Position - pulley.CFrame.LookVector * pulley.Size.Z / 2
	local anchorRope = newRope((anchorSide - topPivot.Position).Magnitude + settings.Travel + PIECE * 2)
	local handRope = newRope((playerSide - coil.Position).Magnitude + PIECE * 2)
	local looseRope = newRope((grip.Position - coil.Position).Magnitude + PIECE * 2)

	local puller: Model? = nil -- the character that holds the rope
	local arms: { Arm } = {}
	local clock = 0 -- seconds of animation played since they started
	local isResting = false
	local lastPart = "" -- of the round, to play each sound once

	RunService.PreRender:Connect(function(dt)
		local owner, character = trainingOwner(pond)
		if character ~= puller then
			releaseRope(arms)
			puller = character
			clock = 0
			lastPart = ""
			if character then
				arms = holdRope(character, grip)
			end
		end

		if not owner or not character then
			if not isResting then
				isResting = true
				anchor:PivotTo(topPivot)
				anchor:SetAttribute("Down", 0)
				layRope(anchorRope, topPivot.Position, anchorSide, 0)
				layRope(handRope, playerSide, coil.Position, 0)
				for _, piece in looseRope do
					piece.Transparency = 1
				end
			end
			return
		end
		isResting = false

		local isBoosted = Workspace:GetServerTimeNow() < (owner:GetAttribute("BoostEnds") :: number? or 0)
		clock += dt * (if isBoosted then settings.Boost.Multiplier else 1)
		if owner == Players.LocalPlayer then
			local part = partAt(clock)
			if part ~= lastPart then
				lastPart = part
				if part ~= "" then
					Sfx.play(part)
				end
			end
		end
		local down, pulled = anchorAt(clock)
		local pivot = topPivot - UP * down
		anchor:PivotTo(pivot)
		anchor:SetAttribute("Down", down) -- studs, for the camera
		layRope(anchorRope, pivot.Position, anchorSide, 0)
		layRope(handRope, playerSide, grip.Position, -down)
		layRope(looseRope, grip.Position, coil.Position, -down)
		moveHands(arms, grip, playerSide, pulled)
	end)
end

for _, pond in ponds:GetChildren() do
	task.spawn(runSpot, pond)
end

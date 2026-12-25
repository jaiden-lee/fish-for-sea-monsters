--!strict
-- Moves the training anchor, its rope and the arms of whoever is pulling it.
-- Every client plays it at its own pace, so a boost speeds it up on that player's screen.
-- The anchor waits at the top while nobody trains.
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

local settings = GameConfig.Training
local ROUND_TIME = settings.DropTime + settings.DeepTime + settings.PullTime + settings.TopTime
-- The rope is made of pieces in two colors so you can see it move. Shorter pieces
-- would seem to run backwards when it's fast.
local PIECE = 3 -- studs
local ROPE_WIDTH = 0.35
local UP = Vector3.yAxis

local localPlayer = Players.LocalPlayer
local spot = Workspace:WaitForChild("Map"):WaitForChild("TrainingSpot") :: any
local anchor = spot:WaitForChild("Anchor") :: Model
local pulley = spot:WaitForChild("Pulley") :: BasePart -- the rope goes over this
local coil = spot:WaitForChild("Coil") :: BasePart -- the loose end lies here
local grip = spot:WaitForChild("Grip") :: BasePart -- where the player holds the rope

local topPivot = anchor:GetPivot()
local folder = Instance.new("Folder")
folder.Name = "TrainingRope"
folder.Parent = Workspace

local function newRope(length: number): { Part }
	local pieces = {}
	for index = 1, math.ceil(length / PIECE) + 2 do
		local piece = Instance.new("Part")
		piece.Name = "Rope"
		piece.Color = if index % 2 == 0 then Palette.Pearl else Palette.World.Wood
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

local anchorSide = pulley.Position + pulley.CFrame.LookVector * pulley.Size.Z / 2
local playerSide = pulley.Position - pulley.CFrame.LookVector * pulley.Size.Z / 2
local anchorRope = newRope((anchorSide - topPivot.Position).Magnitude + settings.Travel + PIECE * 2)
local handRope = newRope((playerSide - coil.Position).Magnitude + PIECE * 2)
local looseRope = newRope((grip.Position - coil.Position).Magnitude + PIECE * 2)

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

-- Arms ----------------------------------------------------------------------

type Arm = { Target: Attachment, Control: IKControl, Offset: number }
local arms: { [Player]: { Arm } } = {}

local function releaseRope(player: Player)
	for _, arm in arms[player] or {} do
		arm.Control:Destroy()
		arm.Target:Destroy()
	end
	arms[player] = nil
end

local function holdRope(player: Player)
	releaseRope(player)
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not character or not humanoid then
		return
	end
	local list = {}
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
	arms[player] = list
end

-- Each hand pulls the rope down, lets go and reaches back up, while the other one pulls.
local function moveHands(list: { Arm }, pulled: number)
	local ropeDown = (grip.Position - playerSide).Unit
	for _, arm in list do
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

local function watch(player: Player)
	local function refresh()
		if player:GetAttribute("IsTraining") then
			holdRope(player)
		else
			releaseRope(player)
		end
	end
	player:GetAttributeChangedSignal("IsTraining"):Connect(refresh)
	refresh()
end
Players.PlayerAdded:Connect(watch)
Players.PlayerRemoving:Connect(releaseRope)
for _, player in Players:GetPlayers() do
	watch(player)
end

-- Faster while boosted. Someone who only watches sees the pace of anyone who is boosted.
local function paceNow(): number
	local now = Workspace:GetServerTimeNow()
	local function isBoosted(player: Player): boolean
		return now < (player:GetAttribute("BoostEnds") :: number? or 0)
	end
	local boosted = false
	if arms[localPlayer] then
		boosted = isBoosted(localPlayer)
	else
		for player in arms do
			boosted = boosted or isBoosted(player)
		end
	end
	return if boosted then settings.Boost.Multiplier else 1
end

local wasMoving: boolean? = nil
local clock = 0 -- seconds of animation played since someone started

RunService.PreRender:Connect(function(dt)
	local isMoving = next(arms) ~= nil
	if not isMoving and wasMoving == false then
		return -- already waiting at the top
	end
	wasMoving = isMoving

	local down, pulled = 0, 0
	if isMoving then
		clock += dt * paceNow()
		down, pulled = anchorAt(clock)
	else
		clock = 0
	end
	local pivot = topPivot - UP * down
	anchor:PivotTo(pivot)
	anchor:SetAttribute("Down", down) -- studs, for the camera
	layRope(anchorRope, pivot.Position, anchorSide, 0)
	if isMoving then
		layRope(handRope, playerSide, grip.Position, -down)
		layRope(looseRope, grip.Position, coil.Position, -down)
	else
		layRope(handRope, playerSide, coil.Position, 0)
		for _, piece in looseRope do
			piece.Transparency = 1
		end
	end
	for _, list in arms do
		moveHands(list, pulled)
	end
end)

--!strict
-- Turns the reel of every fishing rod in Workspace, and moves its rings, needle, crystal and glow. Only for looks.
-- It also keeps the bobber on the end of the swaying string, and turns the pieces of every bobber.
--
-- The numbers are RodMotion in GameConfig. The ReelSpeed attribute on a rod is how many turns a second its reel makes,
-- for example while the line runs out. Without it the reel turns slowly.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local RodModel = require(Shared:WaitForChild("RodModel"))

local settings = GameConfig.RodMotion

type Joint = { Weld: Weld, Base: CFrame, Move: GameConfig.RodMove? } -- no Move is the reel
type Lamp = { Part: BasePart, Color: Color3, Late: number }
type Hanging = { Weld: Weld, Rod: BasePart, Bone: Bone, Offset: CFrame } -- a bobber on a string
type Moving = {
	Body: BasePart,
	IsBobber: boolean,
	Joints: { Joint },
	Lamps: { Lamp },
	Glow: GameConfig.RodGlow?,
	Speed: number,
	Turn: number,
	Hanging: Hanging?,
}

local rods: { [Instance]: Moving } = {}

-- The last bone of the string, and where the bobber is from there. nil for the bobber of a throw.
local function findHanging(bobber: Model, body: BasePart): Hanging?
	local weld = body:FindFirstChild("Joint")
	if not (weld and weld:IsA("Weld") and weld.Part0) then
		return nil
	end
	local line = (bobber.Parent :: Instance):WaitForChild("Line", 5)
	local bone = line and line:FindFirstChildWhichIsA("Bone")
	if not (line and line:IsA("BasePart") and bone) then
		return nil
	end
	local nextBone = bone:FindFirstChildWhichIsA("Bone")
	while nextBone do
		bone = nextBone
		nextBone = bone:FindFirstChildWhichIsA("Bone")
	end
	-- Where the bone rests, without the animation.
	local rest = bone.CFrame
	local parent = bone.Parent
	while parent and parent:IsA("Bone") do
		rest = parent.CFrame * rest
		parent = parent.Parent
	end
	local fromRod = weld.Part0.CFrame:ToObjectSpace(line.CFrame) * rest
	return { Weld = weld, Rod = weld.Part0, Bone = bone, Offset = fromRod:ToObjectSpace(weld.C0) }
end

local function add(rod: Instance)
	if not rod:IsA("Model") or not rod:IsDescendantOf(Workspace) then
		return
	end
	-- A rod that another player just took out may still be loading.
	local body = rod:WaitForChild("Body", 10)
	task.wait()
	if not body or not body:IsA("BasePart") or not rod:IsDescendantOf(Workspace) then
		return
	end
	local isBobber = rod:HasTag(RodModel.BOBBER_TAG)
	local rodId = if isBobber then rod:GetAttribute("Rod") :: string else rod.Name
	local moves = if isBobber then settings.BobberMoves else settings.Moves[rodId] or {}
	local moving: Moving = {
		Body = body,
		IsBobber = isBobber,
		Joints = {},
		Lamps = {},
		Glow = settings.Glow[rodId],
		Speed = settings.LazySpeed,
		Turn = 0,
		Hanging = if isBobber then findHanging(rod, body) else nil,
	}
	for _, part in rod:GetChildren() do
		if not part:IsA("BasePart") then
			continue
		end
		local weld = part:FindFirstChild("Joint")
		local kind = part:GetAttribute("Kind") -- the part without the name of its glow, such as Ring1
		if weld and weld:IsA("Weld") and (kind == "Reel" or moves[kind]) then
			table.insert(moving.Joints, { Weld = weld, Base = weld.C0, Move = moves[kind] })
		end
		if part.Material == Enum.Material.Neon and part.Name ~= "Body_Tip" then -- the tip of a bobber always shines
			table.insert(moving.Lamps, { Part = part, Color = part.Color, Late = #moving.Lamps })
		end
	end
	rods[rod] = moving
end

local function brightness(glow: GameConfig.RodGlow, time: number, late: number): number
	local wave = 0.5 + 0.5 * math.sin((time * glow.Speed - late * (glow.Late or 0)) * math.pi * 2)
	if glow.Flicker then
		wave = math.clamp(0.5 + math.noise(time * glow.Speed, late * 7.3) * 1.4, 0, 1)
	end
	return 1 - glow.Dim * wave
end

local function step(dt: number)
	local eye = Workspace.CurrentCamera.CFrame.Position
	local time = os.clock()
	for rod, moving in rods do
		if (moving.Body.Position - eye).Magnitude > settings.MaxDistance then
			continue
		end
		local wanted = rod:GetAttribute("ReelSpeed")
		local goal = if typeof(wanted) == "number" then wanted else settings.LazySpeed
		moving.Speed += (goal - moving.Speed) * (1 - math.exp(-settings.SpeedChange * dt))
		moving.Turn = (moving.Turn + moving.Speed * dt) % 1
		local hanging = moving.Hanging
		if hanging then
			hanging.Weld.C0 = hanging.Rod.CFrame:ToObjectSpace(hanging.Bone.TransformedWorldCFrame) * hanging.Offset
		end
		for _, joint in moving.Joints do
			local move = joint.Move
			-- The bobber of a throw changes size, and its welds with it.
			local base = if moving.IsBobber then joint.Base.Rotation + joint.Weld.C0.Position else joint.Base
			if not move then
				joint.Weld.C0 = base * CFrame.Angles(-moving.Turn * math.pi * 2, 0, 0)
			else
				local angle = if move.Swing
					then math.rad(move.Swing) * math.sin(time * move.Speed * math.pi * 2)
					else (time * move.Speed % 1) * math.pi * 2
				local rise = (move.Bob or 0) * math.sin(time * settings.BobSpeed * math.pi * 2)
				joint.Weld.C0 = base * CFrame.new(0, rise, 0) * CFrame.fromAxisAngle(move.Axis, angle)
			end
		end
		local glow = moving.Glow
		if glow then
			for _, lamp in moving.Lamps do
				lamp.Part.Color = Color3.new():Lerp(lamp.Color, brightness(glow, time, lamp.Late))
			end
		end
	end
end

for _, tag in { RodModel.TAG, RodModel.BOBBER_TAG } do
	CollectionService:GetInstanceAddedSignal(tag):Connect(add)
	CollectionService:GetInstanceRemovedSignal(tag):Connect(function(rod)
		rods[rod] = nil
	end)
	for _, rod in CollectionService:GetTagged(tag) do
		task.spawn(add, rod)
	end
end
RunService.PreRender:Connect(step)

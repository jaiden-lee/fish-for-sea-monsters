--!strict
-- Turns the reel of every fishing rod in Workspace, and moves its rings, needle, crystal and glow. Only for looks.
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
type Moving = { Body: BasePart, Joints: { Joint }, Lamps: { Lamp }, Glow: GameConfig.RodGlow?, Speed: number, Turn: number }

local rods: { [Instance]: Moving } = {}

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
	local moves = settings.Moves[rod.Name] or {}
	local moving: Moving = { Body = body, Joints = {}, Lamps = {}, Glow = settings.Glow[rod.Name], Speed = settings.LazySpeed, Turn = 0 }
	for _, part in rod:GetChildren() do
		if not part:IsA("BasePart") then
			continue
		end
		local weld = part:FindFirstChild("Joint")
		local kind = part:GetAttribute("Kind") -- the part without the name of its glow, such as Ring1
		if weld and weld:IsA("Weld") and (kind == "Reel" or moves[kind]) then
			table.insert(moving.Joints, { Weld = weld, Base = weld.C0, Move = moves[kind] })
		end
		if part.Material == Enum.Material.Neon then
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
		for _, joint in moving.Joints do
			local move = joint.Move
			if not move then
				joint.Weld.C0 = joint.Base * CFrame.Angles(-moving.Turn * math.pi * 2, 0, 0)
			else
				local angle = if move.Swing
					then math.rad(move.Swing) * math.sin(time * move.Speed * math.pi * 2)
					else (time * move.Speed % 1) * math.pi * 2
				local rise = (move.Bob or 0) * math.sin(time * settings.BobSpeed * math.pi * 2)
				joint.Weld.C0 = joint.Base * CFrame.new(0, rise, 0) * CFrame.fromAxisAngle(move.Axis, angle)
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

CollectionService:GetInstanceAddedSignal(RodModel.TAG):Connect(function(rod)
	add(rod)
end)
CollectionService:GetInstanceRemovedSignal(RodModel.TAG):Connect(function(rod)
	rods[rod] = nil
end)
for _, rod in CollectionService:GetTagged(RodModel.TAG) do
	task.spawn(add, rod)
end
RunService.PreRender:Connect(step)

--!strict
-- Moves the living parts of the Beacon Falls map: palms, water, waterfalls, foam, floats, the beacon and what swims in the hole.
-- It's only for looks and only on this player's screen. Nothing that moves here can be touched or stood on.
-- Parts are found by their tags, which .claude/skills/build-map/ puts on them.

local CollectionService = game:GetService("CollectionService")
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local GameConfig = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("GameConfig"))
local config = GameConfig.MapMotion
local map = Workspace:WaitForChild("Map"):WaitForChild("BeaconFalls", math.huge) :: Model
local origin = map:GetPivot() -- the middle of the hole, at the water surface

type Moving = { part: BasePart, home: CFrame, offset: number, move: (Moving, number) -> CFrame }
local moving: { [BasePart]: Moving } = {}

local shadowAt: Vector3? = nil -- where the dark shape is, from the middle of the hole
local shadowTurn = 0

local function wave(time: number, length: number, offset: number): number
	return math.sin((time / length + offset) * 2 * math.pi)
end

type River = { points: { Vector3 }, length: number }
local rivers: { [string]: River } = {}

-- A path is written as "z,y;z,y;...", from the top of the river to the end.
local function readRiver(path: string): River
	local known = rivers[path]
	if known then
		return known
	end
	local river: River = { points = {}, length = 0 }
	for _, spot in path:split(";") do
		local z, y = table.unpack(spot:split(","))
		local point = Vector3.new(0, tonumber(y) :: number, tonumber(z) :: number)
		local last = river.points[#river.points]
		if last then
			river.length += (point - last).Magnitude
		end
		table.insert(river.points, point)
	end
	rivers[path] = river
	return river
end

local function pointOn(river: River, along: number): Vector3
	local points = river.points
	for i = 2, #points do
		local step = points[i] - points[i - 1]
		if along <= step.Magnitude or i == #points then
			return points[i - 1] + step.Unit * along
		end
		along -= step.Magnitude
	end
	return points[1]
end

local function bob(rise: number, length: number): (Moving, number) -> CFrame
	return function(item, time)
		return item.home + Vector3.yAxis * rise * wave(time, length, item.offset)
	end
end

local moves: { [string]: (Moving, number) -> CFrame } = {
	MapFloat = bob(config.Float.Rise, config.Float.Time),
	MapFoam = bob(config.Foam.Rise, config.Foam.Time),

	MapPalm = function(item, time)
		if GuiService.ReducedMotionEnabled then
			return item.home
		end
		local length = config.Palm.Time * (0.85 + 0.3 * item.offset) -- every palm at its own speed
		local sway = math.rad(config.Palm.Sway)
		return item.home * CFrame.Angles(sway * wave(time, length, item.offset), 0, sway * wave(time, length * 1.3, item.offset))
	end,

	-- The slabs of a river follow its path one after another. The last one starts over inside the rock, so the water never ends.
	MapWaterRow = function(item, time)
		local part = item.part
		local river = readRiver(part:GetAttribute("Path") :: string)
		local row = (part:GetAttribute("Row") :: number) + 0.5
		local along = (row / (part:GetAttribute("Rows") :: number) * river.length + time * config.River.Speed) % river.length
		-- Halfway between a spot behind and a spot ahead, which rounds the corners.
		local back = pointOn(river, math.max(along - 0.9, 0))
		local front = pointOn(river, along + 0.9)
		local flow = (front - back).Unit
		local at = (back + front) / 2 + Vector3.xAxis * (part:GetAttribute("X") :: number)
		-- The importer turned the mesh around, and this turns it back.
		local turn = CFrame.Angles(0, math.rad((part:GetAttribute("MeshTurn") or 0) :: number), 0)
		return origin * CFrame.fromMatrix(at, Vector3.xAxis, flow:Cross(Vector3.xAxis), flow) * turn
	end,

	MapBeam = function(item, time)
		local side = item.part:GetAttribute("Side") :: number
		local middle = item.home * CFrame.new(-side * 38, 0, 0) -- the lens
		return middle * CFrame.Angles(0, time / config.Beam.TurnTime * 2 * math.pi, 0) * middle:ToObjectSpace(item.home)
	end,

	-- A tiny fish keeps its place in the school, and flees from the dark shape.
	MapFish = function(item, time)
		local school = config.School
		local angle = time / school.LapTime * 2 * math.pi
		local middle = Vector3.new(math.cos(angle) * school.Radius, school.Height, math.sin(angle) * school.Radius)
		local place = item.offset * 2 * math.pi
		local spread = Vector3.new(math.cos(place * 7) * 3.4, 0, math.sin(place * 5) * 2.4) + Vector3.new(0, 0, wave(time, 2.4, item.offset) * 0.3)
		local at = middle + spread
		if shadowAt then
			local away = (at - shadowAt) * Vector3.new(1, 0, 1)
			local fear = math.clamp(1 - away.Magnitude / school.FleeAt, 0, 1)
			at += away.Unit * fear * school.FleeBy
		end
		-- The fish is long in X, so X points along the circle.
		return origin * CFrame.new(at) * CFrame.Angles(0, -angle - math.pi / 2, 0)
	end,

	MapShadow = function(item, _time)
		local at = shadowAt or Vector3.zero
		return origin * CFrame.new(at) * CFrame.Angles(0, shadowTurn, 0) * origin:ToObjectSpace(item.home)
	end,
}

local function add(tag: string, part: Instance)
	if part:IsA("BasePart") and part:IsDescendantOf(map) then
		moving[part] = { part = part, home = part.CFrame, offset = math.random(), move = moves[tag] }
		if tag == "MapShadow" then
			part.LocalTransparencyModifier = 1
		end
	end
end

for tag in moves do
	CollectionService:GetInstanceAddedSignal(tag):Connect(function(part)
		add(tag, part)
	end)
	CollectionService:GetInstanceRemovedSignal(tag):Connect(function(part)
		moving[part :: BasePart] = nil
	end)
	for _, part in CollectionService:GetTagged(tag) do
		add(tag, part)
	end
end

-- Every so often the dark shape crosses the hole, each time from another side.
local function moveShadow(time: number)
	local shadow = config.Shadow
	local since = time - shadow.First
	local crossing = math.floor(since / shadow.Every)
	local done = since % shadow.Every / shadow.CrossTime
	local shown = 0
	if since < 0 or done >= 1 then
		shadowAt = nil
	else
		shadowTurn = math.rad(20 + crossing * 137) -- it swims toward its own +X
		local forward = CFrame.Angles(0, shadowTurn, 0).RightVector
		shadowAt = forward * (done * 2 - 1) * shadow.Reach
		shown = math.clamp(math.min(done, 1 - done) / shadow.FadeAt, 0, 1)
	end
	for _, part in CollectionService:GetTagged("MapShadow") do
		(part :: BasePart).LocalTransparencyModifier = 1 - shown
	end
end

-- Sheets of water: every bone drifts a little along a slow swirl, which bends the stud picture, and rises on a soft wave.
type Sheet = { bones: { { bone: Bone, x: number, z: number, turn: CFrame } } }
local sheets: { [MeshPart]: Sheet } = {}

local function addSheet(part: Instance)
	if not part:IsA("MeshPart") or not part:IsDescendantOf(map) then
		return
	end
	local sheet: Sheet = { bones = {} }
	for _, bone in part:GetDescendants() do
		if bone:IsA("Bone") and bone.Name:sub(1, 4) == "Flow" then
			-- "At" is the middle of the water this bone moves. The bone itself can be somewhere else.
			local at = origin:PointToObjectSpace(part.CFrame:PointToWorldSpace(bone:GetAttribute("At") :: Vector3))
			-- Moves are planned in the map's directions. This turns them into the bone's own.
			local turn = bone.WorldCFrame.Rotation:Inverse() * origin.Rotation
			table.insert(sheet.bones, { bone = bone, x = at.X, z = at.Z, turn = turn })
		end
	end
	sheets[part] = sheet
end

CollectionService:GetInstanceAddedSignal("MapWater"):Connect(addSheet)
CollectionService:GetInstanceRemovedSignal("MapWater"):Connect(function(part)
	sheets[part :: MeshPart] = nil
end)
for _, part in CollectionService:GetTagged("MapWater") do
	addSheet(part)
end

local function moveWater(time: number)
	local water = config.Water
	local rise, bend = time / water.RiseTime * 2 * math.pi, time / water.BendTime * 2 * math.pi
	local k = 2 * math.pi / water.WaveLength
	for _, sheet in sheets do
		for _, item in sheet.bones do
			local x, z = item.x * k, item.z * k
			local move = Vector3.new(
				math.sin(bend + z * 1.7 + math.sin(x)) * water.Bend,
				(math.sin(rise + x + z * 0.6) + math.sin(rise * 0.7 - z * 1.3)) / 2 * water.Rise,
				math.cos(bend * 0.9 + x * 1.5 + math.sin(z)) * water.Bend
			)
			item.bone.Transform = CFrame.new(item.turn:VectorToWorldSpace(move))
		end
	end
end

local started = os.clock()
RunService.PreRender:Connect(function()
	local camera = Workspace.CurrentCamera
	if not camera or (camera.CFrame.Position - origin.Position).Magnitude > config.ShowDistance then
		return
	end
	local time = os.clock() - started
	moveShadow(time)
	moveWater(time)
	local parts, frames = {}, {}
	for part, item in moving do
		table.insert(parts, part)
		table.insert(frames, item.move(item, time))
	end
	Workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
end)

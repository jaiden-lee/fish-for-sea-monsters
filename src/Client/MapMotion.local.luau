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
local Power = require(script.Parent:WaitForChild("Power"))
local config = GameConfig.MapMotion
local map = Workspace:WaitForChild("Map"):WaitForChild("BeaconFalls", math.huge) :: Model
local origin = map:GetPivot() -- the middle of the hole, at the water surface
local scale = map:GetScale() -- all sizes in the config and in attributes are for a map of scale 1

-- What a slab of a river needs, worked out once.
type Row = { river: River, start: number, side: Vector3, turn: CFrame }
type Moving = {
	part: BasePart,
	home: CFrame,
	offset: number,
	small: boolean,
	odd: number, -- which of its frames it moves on, so they take turns
	every: number, -- it moves once in this many frames
	middle: Vector3, -- it never leaves the ball with this middle and radius
	radius: number,
	pivot: CFrame?,
	row: Row?,
	move: (Moving, number) -> CFrame,
}
local moving: { [BasePart]: Moving } = {}
local SMALL = { MapFloat = true, MapFoam = true, MapFlowers = true } -- these rest when the camera is far away

local STAYS = { MapPalm = true, MapFlowers = true, MapFloat = true, MapFoam = true } -- these only lean or bob

-- WeatherController makes the wind stronger in a storm.
local windStrength = 1
Workspace:GetAttributeChangedSignal("WindStrength"):Connect(function()
	windStrength = Workspace:GetAttribute("WindStrength") :: number? or 1
end)

local shadowAt: Vector3? = nil -- where the dark shape is, from the middle of the hole
local shadowTurn = 0
local shadowShown = 0 -- 0 to 1

local function wave(time: number, length: number, offset: number): number
	return math.sin((time / length + offset) * 2 * math.pi)
end

type River = { points: { Vector3 }, steps: { Vector3 }, lengths: { number }, length: number } -- steps[i] is the direction from point i to the next
local rivers: { [string]: River } = {}

-- A path is written as "z,y;z,y;...", from the top of the river to the end.
local function readRiver(path: string): River
	local known = rivers[path]
	if known then
		return known
	end
	local river: River = { points = {}, steps = {}, lengths = {}, length = 0 }
	for _, spot in path:split(";") do
		local z, y = table.unpack(spot:split(","))
		local point = Vector3.new(0, tonumber(y) :: number, tonumber(z) :: number) * scale
		local last = river.points[#river.points]
		if last then
			local step = point - last
			table.insert(river.steps, step.Unit)
			table.insert(river.lengths, step.Magnitude)
			river.length += step.Magnitude
		end
		table.insert(river.points, point)
	end
	rivers[path] = river
	return river
end

local function pointOn(river: River, along: number): Vector3
	local lengths = river.lengths
	local i = 1
	while i < #lengths and along > lengths[i] do
		along -= lengths[i]
		i += 1
	end
	return river.points[i] + river.steps[i] * along
end

local function bob(rise: number, length: number): (Moving, number) -> CFrame
	return function(item, time)
		return item.home + Vector3.yAxis * rise * scale * wave(time, length, item.offset)
	end
end

-- Leans a plant in the wind. "root" is the height of the spot that stays still, in halves of the part: -1 is the bottom, 1 the top.
local function lean(config: { Sway: number, Time: number }, root: number): (Moving, number) -> CFrame
	local sway = math.rad(config.Sway)
	return function(item, time)
		if GuiService.ReducedMotionEnabled then
			return item.home
		end
		local sway = sway * windStrength
		local main = wave(time, config.Time, -item.offset)
		local flutter = wave(time, config.Time * 0.43, -item.offset * 1.7) * 0.25
		local pivot = item.pivot or CFrame.new(0, item.part.Size.Y / 2 * root, 0)
		item.pivot = pivot
		return item.home * pivot * CFrame.Angles(sway * (main + flutter), 0, sway * 0.6 * wave(time, config.Time * 1.3, -item.offset)) * pivot:Inverse()
	end
end

local moves: { [string]: (Moving, number) -> CFrame } = {
	MapFloat = bob(config.Float.Rise, config.Float.Time),
	MapFoam = bob(config.Foam.Rise, config.Foam.Time),

	MapPalm = lean(config.Palm, 0),
	MapFlowers = lean(config.Flowers, -1),

	-- The slabs of a river follow its path one after another. The last one starts over inside the rock, so the water never ends.
	MapWaterRow = function(item, time)
		local row = item.row
		if not row then
			local part = item.part
			local river = readRiver(part:GetAttribute("Path") :: string)
			row = {
				river = river,
				start = ((part:GetAttribute("Row") :: number) + 0.5) / (part:GetAttribute("Rows") :: number) * river.length,
				side = Vector3.xAxis * (part:GetAttribute("X") :: number) * scale,
				-- The importer turned the mesh around, and this turns it back.
				turn = CFrame.Angles(0, math.rad((part:GetAttribute("MeshTurn") or 0) :: number), 0),
			} :: Row
			item.row = row
		end
		assert(row)
		local river = row.river
		local along = (row.start + time * config.River.Speed * scale) % river.length
		-- Halfway between a spot behind and a spot ahead, which rounds the corners.
		local back = pointOn(river, math.max(along - 0.9 * scale, 0))
		local front = pointOn(river, along + 0.9 * scale)
		local flow = (front - back).Unit
		return origin * CFrame.fromMatrix((back + front) / 2 + row.side, Vector3.xAxis, flow:Cross(Vector3.xAxis), flow) * row.turn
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
			local fear = math.clamp(1 - away.Magnitude / school.FleeAt, 0, 1) ^ 2 * shadowShown -- grows and fades softly
			at += away.Unit * fear * school.FleeBy
		end
		-- The fish is long in X, so X points along the circle.
		local wiggle = math.rad(school.Wiggle) * wave(time, school.WiggleTime, item.offset)
		return origin * CFrame.new(at * scale) * CFrame.Angles(0, -angle - math.pi / 2 + wiggle, 0)
	end,

	-- The dark shape is made of blocks on a spine that points to +X. A wave runs down the spine, small at the head and big at the tail.
	MapShadow = function(item, time)
		local shadow = config.Shadow
		local rest = origin:ToObjectSpace(item.home).Position / scale
		local k = 2 * math.pi / shadow.SwingLength
		local size = shadow.Swing * math.clamp((17 - rest.X) / 32, 0.08, 1)
		local phase = time / shadow.SwingTime * 2 * math.pi + rest.X * k
		local side, slope = math.sin(phase) * size, math.cos(phase) * size * k
		return origin
			* CFrame.new((shadowAt or Vector3.zero) * scale)
			* CFrame.Angles(0, shadowTurn, 0)
			* CFrame.new(rest.X * scale, rest.Y * scale, side * scale)
			* CFrame.Angles(0, -math.atan(slope), 0)
			* CFrame.new(0, 0, rest.Z * scale)
	end,
}

local dirty = true -- the list below needs to be made again
local nextOdd = 0

local function add(tag: string, part: Instance)
	if part:IsA("BasePart") and part:IsDescendantOf(map) then
		local offset = math.random()
		if tag == "MapPalm" or tag == "MapFlowers" then -- the wind reaches plants one after another
			local at = origin:PointToObjectSpace(part.Position)
			offset = (at.X * 0.8 + at.Z * 0.6) / (config.Wind.Length * scale) + offset * config.Wind.Mix
		end
		local middle, radius = part.Position, math.huge
		if STAYS[tag] then -- these stay where they are. The extra is for how far they lean or bob
			radius = part.Size.Magnitude / 2 + 4 * scale
		elseif tag == "MapWaterRow" then
			local river = readRiver(part:GetAttribute("Path") :: string)
			local low, high = river.points[1], river.points[1]
			for _, point in river.points do
				low, high = low:Min(point), high:Max(point)
			end
			middle = origin * ((low + high) / 2 + Vector3.xAxis * (part:GetAttribute("X") :: number) * scale)
			radius = (high - low).Magnitude / 2 + part.Size.Magnitude
		end
		nextOdd += 1
		moving[part] = {
			part = part,
			home = part.CFrame,
			offset = offset,
			small = SMALL[tag] == true,
			odd = if tag == "MapWaterRow" then 0 else nextOdd, -- the slabs of a river move together, or gaps would show
			every = 1,
			middle = middle,
			radius = radius,
			move = moves[tag],
		}
		dirty = true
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
		dirty = true
	end)
	for _, part in CollectionService:GetTagged(tag) do
		add(tag, part)
	end
end

-- Every so often the dark shape crosses the hole, each time from another side.
local function moveShadow(time: number)
	local before = shadowShown
	local shadow = config.Shadow
	local since = time - shadow.First
	local crossing = math.floor(since / shadow.Every)
	local done = since % shadow.Every / shadow.CrossTime
	if since < 0 or done >= 1 then
		shadowAt = nil
		shadowShown = 0
	else
		shadowTurn = math.rad(20 + crossing * 137) -- it swims toward its own +X
		local forward = CFrame.Angles(0, shadowTurn, 0).RightVector
		shadowAt = forward * (done * 2 - 1) * shadow.Reach
		local shown = math.clamp(math.min(done, 1 - done) / shadow.FadeAt, 0, 1)
		shadowShown = shown * shown * (3 - 2 * shown)
	end
	if shadowShown == before then
		return
	end
	if before == 0 or shadowShown == 0 then
		dirty = true -- it only moves while it can be seen
	end
	for _, part in CollectionService:GetTagged("MapShadow") do
		(part :: BasePart).LocalTransparencyModifier = 1 - shadowShown
	end
end

-- Sheets of water: every bone drifts a little along a slow swirl, which bends the stud picture, and rises on a soft wave.
-- a to d are where a bone is in each of the four waves, worked out once.
type Sheet = { odd: boolean, bones: { { bone: Bone, a: number, b: number, c: number, d: number, turn: CFrame } } }
local sheets: { [MeshPart]: Sheet } = {}

local function addSheet(part: Instance)
	if not part:IsA("MeshPart") or not part:IsDescendantOf(map) then
		return
	end
	local sheet: Sheet = { odd = part.Name == "SeaWater", bones = {} }
	local k = 2 * math.pi / config.Water.WaveLength / scale
	for _, bone in part:GetDescendants() do
		if bone:IsA("Bone") and bone.Name:sub(1, 4) == "Flow" then
			-- "At" is the middle of the water this bone moves. The bone itself can be somewhere else.
			local at = origin:PointToObjectSpace(part.CFrame:PointToWorldSpace(bone:GetAttribute("At") :: Vector3))
			-- Moves are planned in the map's directions. This turns them into the bone's own.
			local turn = bone.WorldCFrame.Rotation:Inverse() * origin.Rotation
			local x, z = at.X * k, at.Z * k
			table.insert(sheet.bones, { bone = bone, a = z * 1.7 + math.sin(x), b = x + z * 0.6, c = -z * 1.3, d = x * 1.5 + math.sin(z), turn = turn })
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

-- The sea and the other water take turns, every second frame, or every fourth on a phone. It's so slow that nobody can see it.
local function moveWater(time: number, eye: Vector3, look: Vector3, frame: number)
	local every = if Power.isLight() then 4 else 2
	if frame % (every / 2) ~= 0 then
		return
	end
	local odd = frame % every == 0
	local water = config.Water
	local rise, bend = time / water.RiseTime * 2 * math.pi, time / water.BendTime * 2 * math.pi
	local bendSize, riseSize = water.Bend * scale, water.Rise * scale / 2
	for part, sheet in sheets do
		if sheet.odd ~= odd then
			continue
		end
		local away = part.Position - eye
		if away:Dot(look) < -part.Size.X then -- behind the camera
			continue
		elseif part.Size.X < 100 * scale and away.Magnitude > config.SmallDistance then
			continue
		end
		for _, item in sheet.bones do
			local move = Vector3.new(
				math.sin(bend + item.a) * bendSize,
				(math.sin(rise + item.b) + math.sin(rise * 0.7 + item.c)) * riseSize,
				math.cos(bend * 0.9 + item.d) * bendSize
			)
			item.bone.Transform = CFrame.new(item.turn:VectorToWorldSpace(move))
		end
	end
end

-- What moves right now. Small things far from the camera are left out.
local active: { Moving } = {}
local listedAt = 0

local function list(eye: Vector3, now: number)
	if not dirty and now - listedAt < 0.5 then
		return
	end
	dirty, listedAt = false, now
	table.clear(active)
	local light = Power.isLight()
	local nearer = if light then GameConfig.Power.Nearer else 1
	for _, item in moving do
		local distance = (item.middle - eye).Magnitude
		if item.small and distance > config.SmallDistance * nearer then
			continue
		elseif item.move == moves.MapShadow and shadowShown == 0 then
			continue
		end
		if item.move == moves.MapFish or item.move == moves.MapShadow then
			item.every = if light then 2 else 1
		else
			-- From the closest it can be. Plants and floats are so slow that a phone never moves them every frame.
			local close = if item.radius < math.huge then distance - item.radius else distance
			item.every = if close < config.SmoothDistance * nearer then 1 elseif close < config.FarDistance * nearer then 2 else 4
			if light and item.move ~= moves.MapWaterRow then
				item.every = math.max(item.every, 2)
			end
		end
		table.insert(active, item)
	end
end

local started = os.clock()
local frame = 0
local parts: { BasePart } = {}
local frames: { CFrame } = {}
RunService.PreRender:Connect(function()
	local camera = Workspace.CurrentCamera
	if not camera then
		return
	end
	local eye, look = camera.CFrame.Position, camera.CFrame.LookVector
	if (eye - origin.Position).Magnitude > config.ShowDistance then
		return
	end
	local now = os.clock()
	local time = now - started
	moveShadow(time)
	frame += 1
	moveWater(time, eye, look, frame)
	list(eye, now)
	local count = 0
	for _, item in active do
		if (frame + item.odd) % item.every == 0 and (item.middle - eye):Dot(look) > -item.radius then -- not behind the camera
			count += 1
			parts[count], frames[count] = item.part, item.move(item, time)
		end
	end
	for i = #parts, count + 1, -1 do -- left over from the last frame
		parts[i], frames[i] = nil, nil
	end
	Workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
end)

-- Puts invisible walls along the shore, so players can't step into the hole, the streams or the sea. The pens stay open.
-- Run it with execute_luau in Edit mode, after studio_connect_map.luau, and again after any change to the map.
-- It looks straight down on the map, finds the edge of the land that is connected to the spawn, and replaces Map.WaterWalls.

local map = workspace.Map
local center = map.BeaconFalls:GetPivot().Position
local DRY = 0.3 -- studs above the sea that count as land
local REACH = 212 -- studs from the middle of the hole to look at
local BOTTOM, TOP = -4, 75 -- studs from the sea. The highest place to stand is 32
local THICK = 1
local TOLERANCE = 1.1 -- studs a straight wall may be away from the real shore. Lower makes far more walls

-- Things that lean over the water. They aren't ground.
local ignore = {}
for _, part in map:GetDescendants() do
	local name = part.Name
	if name == "PalmTrunk" or name == "StationHitbox" or name == "Ladder" or name == "PostCap" or name == "Lantern" or name == "FishLimitSign" or name == "TrainingSign" or name == "Bollard" then
		table.insert(ignore, part)
	end
end
for _, name in { "WaterWalls", "FishingLayers", "FarIsles", "BlockClouds" } do
	table.insert(ignore, map:FindFirstChild(name))
end
local params = RaycastParams.new()
params.FilterDescendantsInstances = ignore
params.RespectCanCollide = true

local SIDE = REACH * 2
local land = {}
local function id(x, z) return z * SIDE + x end
for z = 0, SIDE - 1 do
	for x = 0, SIDE - 1 do
		local from = center + Vector3.new(x - REACH + 0.5, 100, z - REACH + 0.5)
		local hit = workspace:Raycast(from, Vector3.new(0, -140, 0), params)
		local height = if hit then hit.Position.Y - center.Y else -100
		-- The streams under the two bridges by the lighthouse run over the land of these two sectors.
		local stream = hit and (hit.Instance.Name == "Island12" or hit.Instance.Name == "Island13") and height < 7.5
		land[id(x, z)] = height > DRY and not stream
	end
	if z % 10 == 0 then task.wait() end
end

-- Only the land that players can walk to.
local spawnAt = map.MapSpawn.Position - center
local first = id(math.floor(spawnAt.X + REACH), math.floor(spawnAt.Z + REACH))
local walkable, queue = { [first] = true }, { first }
while #queue > 0 do
	local cell = table.remove(queue)
	for _, step in { 1, -1, SIDE, -SIDE } do
		if land[cell + step] and not walkable[cell + step] then
			walkable[cell + step] = true
			table.insert(queue, cell + step)
		end
	end
end

-- The edges between land and water, with the land always on the same side, joined into loops.
local nextOf, count = {}, 0
local function edge(x1, z1, x2, z2)
	local from = z1 * (SIDE + 1) + x1
	nextOf[from] = nextOf[from] or {}
	table.insert(nextOf[from], Vector2.new(x2, z2))
	count += 1
end
for cell in walkable do
	local x, z = cell % SIDE, cell // SIDE
	if not walkable[cell - SIDE] then edge(x, z, x + 1, z) end
	if not walkable[cell + 1] then edge(x + 1, z, x + 1, z + 1) end
	if not walkable[cell + SIDE] then edge(x + 1, z + 1, x, z + 1) end
	if not walkable[cell - 1] then edge(x, z + 1, x, z) end
end
local loops = {}
for from in nextOf do
	while nextOf[from] and #nextOf[from] > 0 do
		local loop, at = {}, from
		while nextOf[at] and #nextOf[at] > 0 do
			local point = table.remove(nextOf[at])
			table.insert(loop, point)
			at = point.Y * (SIDE + 1) + point.X
		end
		table.insert(loops, loop)
	end
end

-- Straightens the small steps.
local function straighten(points, a, b, keep)
	local line, worst, far = points[b] - points[a], TOLERANCE, nil
	for i = a + 1, b - 1 do
		local away = points[i] - points[a]
		local distance = if line.Magnitude > 0 then math.abs(line.X * away.Y - line.Y * away.X) / line.Magnitude else away.Magnitude
		if distance > worst then worst, far = distance, i end
	end
	if far then
		straighten(points, a, far, keep)
		keep[far] = true
		straighten(points, far, b, keep)
	end
end

-- Only players hit the walls. In the normal group they would also block clicks on signs behind them.
-- src/Server/WaterGuard.server.luau puts every character in the group "Players".
local PhysicsService = game:GetService("PhysicsService")
for _, name in { "WaterWalls", "Players" } do
	if not PhysicsService:IsCollisionGroupRegistered(name) then
		PhysicsService:RegisterCollisionGroup(name)
	end
end
PhysicsService:CollisionGroupSetCollidable("Default", "WaterWalls", false)

local walls = Instance.new("Model")
walls.Name = "WaterWalls"
local function addWall(size, cframe)
	local wall = Instance.new("Part")
	wall.Name = "Wall"
	wall.Anchored, wall.CanTouch, wall.CastShadow, wall.Transparency = true, false, false, 1
	wall.CustomPhysicalProperties = PhysicalProperties.new(1, 0, 0) -- slide along it
	wall.CollisionGroup = "WaterWalls"
	wall.Size, wall.CFrame = size, cframe
	wall.Parent = walls
end
-- The middle of a wall, from a point of the grid.
local function place(point)
	return center + Vector3.new(point.X - REACH, (BOTTOM + TOP) / 2, point.Y - REACH)
end
for _, loop in loops do
	if #loop < 12 then -- a puddle too small for walls gets one block
		local low, high = loop[1], loop[1]
		for _, point in loop do
			low, high = low:Min(point), high:Max(point)
		end
		addWall(Vector3.new(high.X - low.X, TOP - BOTTOM, high.Y - low.Y), CFrame.new(place((low + high) / 2)))
	else
		local half = #loop // 2
		local keep = { [1] = true, [half] = true, [#loop] = true }
		straighten(loop, 1, half, keep)
		straighten(loop, half, #loop, keep)
		local corners = {}
		for i, point in loop do
			if keep[i] then table.insert(corners, point) end
		end
		for i, a in corners do
			local b = corners[i % #corners + 1]
			local line = b - a
			if line.Magnitude > 0.01 then
				local along = Vector3.new(line.X, 0, line.Y).Unit
				local toWater = Vector3.new(along.Z, 0, -along.X)
				addWall(Vector3.new(THICK, TOP - BOTTOM, line.Magnitude + THICK), CFrame.lookAlong(place((a + b) / 2) + toWater * THICK / 2, along))
			end
		end
	end
end
local old = map:FindFirstChild("WaterWalls")
if old then old:Destroy() end
walls.Parent = map

-- A straight wall can cut a corner and leave a bit of water open. Those spots get a small block.
local onlyWalls = OverlapParams.new()
onlyWalls.FilterType = Enum.RaycastFilterType.Include
onlyWalls.FilterDescendantsInstances = { walls }
onlyWalls.CollisionGroup = "Players"
local plugs = {}
for cell in walkable do
	for _, step in { 1, -1, SIDE, -SIDE } do
		local water = cell + step
		local at = place(Vector2.new(water % SIDE + 0.5, water // SIDE + 0.5))
		if not walkable[water] and #workspace:GetPartBoundsInBox(CFrame.new(at), Vector3.new(1.4, 1, 1.4), onlyWalls) == 0 then
			plugs[water] = at
		end
	end
end
for _, at in plugs do
	addWall(Vector3.new(1.4, TOP - BOTTOM, 1.4), CFrame.new(at))
end
return `{#walls:GetChildren()} walls in {#loops} loops, {count} edges`

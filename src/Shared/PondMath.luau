--!strict
-- Pond rules that the server and the client both need.
--
-- A pond's Frame is the middle of its water surface, facing the entrance (-Z).
-- Fish positions are X and Z in that frame, so they fit in any pond.

local GameConfig = require(script.Parent.GameConfig)

local PondMath = {}

local random = Random.new()

-- True when a character's position is above the water. margin is in studs.
function PondMath.isInPond(frame: CFrame, size: Vector3, position: Vector3, margin: number): boolean
	local offset = frame:PointToObjectSpace(position)
	return math.abs(offset.X) <= size.X / 2 + margin
		and math.abs(offset.Z) <= size.Z / 2 + margin
		and offset.Y >= -margin
		and offset.Y <= 12 + margin
end

-- Ponds have eight equal sides. True when a spot is inside one that is reach studs from the middle to each side.
local function isInside(reach: number, x: number, z: number): boolean
	x, z = math.abs(x), math.abs(z)
	return x <= reach and z <= reach and x + z <= reach * math.sqrt(2)
end

-- True when a spot is in the water.
function PondMath.isInWater(size: Vector3, x: number, z: number): boolean
	return isInside(size.X / 2, x, z)
end

-- Any spot where a fish can be.
function PondMath.randomSpot(size: Vector3): (number, number)
	local reach = size.X / 2 - GameConfig.Pond.EdgeMargin
	local x, z
	repeat
		x, z = random:NextNumber(-reach, reach), random:NextNumber(-reach, reach)
	until isInside(reach, x, z)
	return x, z
end

-- The closest spot where a fish can be, so it never gets too close to the edge.
function PondMath.clampSpot(size: Vector3, x: number, z: number): (number, number)
	local reach = size.X / 2 - GameConfig.Pond.EdgeMargin
	x, z = math.clamp(x, -reach, reach), math.clamp(z, -reach, reach)
	local tooFar = math.max(0, math.abs(x) + math.abs(z) - reach * math.sqrt(2)) / 2 -- past a slanted side
	return x - math.sign(x) * tooFar, z - math.sign(z) * tooFar
end

return PondMath

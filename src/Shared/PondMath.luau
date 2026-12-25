--!strict
-- Pond rules that the server and the client both need.
--
-- A pond's Frame is the middle of its water surface, facing the entrance (-Z).
-- Fish positions are X and Z in that frame, so they fit in any pond.

local GameConfig = require(script.Parent.GameConfig)

local PondMath = {}

local random = Random.new()

-- Doubloons per second.
function PondMath.incomeOf(fishId: string): number
	local fish = GameConfig.Fish[fishId]
	return GameConfig.Income.ByRarity[fish.Rarity] * GameConfig.Income.RegionMultiplier ^ (fish.Region - 1)
end

-- True when a character's position is above the water. margin is in studs.
function PondMath.isInPond(frame: CFrame, size: Vector3, position: Vector3, margin: number): boolean
	local offset = frame:PointToObjectSpace(position)
	return math.abs(offset.X) <= size.X / 2 + margin
		and math.abs(offset.Z) <= size.Z / 2 + margin
		and offset.Y >= -margin
		and offset.Y <= 12 + margin
end

-- How far from the middle a fish can be, so it never gets too close to the fence.
local function limits(size: Vector3): (number, number)
	return size.X / 2 - GameConfig.Pond.EdgeMargin, size.Z / 2 - GameConfig.Pond.EdgeMargin
end

-- Any spot where a fish can be.
function PondMath.randomSpot(size: Vector3): (number, number)
	local maxX, maxZ = limits(size)
	return random:NextNumber(-maxX, maxX), random:NextNumber(-maxZ, maxZ)
end

-- The closest spot where a fish can be.
function PondMath.clampSpot(size: Vector3, x: number, z: number): (number, number)
	local maxX, maxZ = limits(size)
	return math.clamp(x, -maxX, maxX), math.clamp(z, -maxZ, maxZ)
end

return PondMath

--!strict
-- Fishing rules that the server and the client both need.

local GameConfig = require(script.Parent.GameConfig)

local FishingMath = {}

-- power is how high the marker was on the meter, from 0 to 1.
-- playerDepth is the player's Depth stat, which a perfect throw reaches.
function FishingMath.depthFromPower(power: number, playerDepth: number): number
	local fishing = GameConfig.Fishing
	local deepest = math.clamp(playerDepth, fishing.MinDepth, fishing.MaxDepth)
	return fishing.MinDepth + (deepest - fishing.MinDepth) * math.clamp(power, 0, 1)
end

function FishingMath.regionAt(depth: number): number
	local index = 1
	for i, region in GameConfig.Regions do
		if depth >= region.StartDepth then
			index = i
		end
	end
	return index
end

-- Returns the region index and how far through that region the depth is, from 0 to 1.
function FishingMath.regionProgress(depth: number): (number, number)
	local index = FishingMath.regionAt(depth)
	local top = GameConfig.Regions[index].StartDepth
	local nextRegion = GameConfig.Regions[index + 1]
	local bottom = if nextRegion then nextRegion.StartDepth else GameConfig.Fishing.MaxDepth
	return index, math.clamp((depth - top) / math.max(bottom - top, 1), 0, 1)
end

-- How much bigger everything around the hook is in a region.
function FishingMath.layerScale(regionIndex: number): number
	return GameConfig.Regions[regionIndex].Room / GameConfig.LayerView.NormalRoom
end

-- Where the hook stops in a layer. top is the middle of its top, and progress is how far through
-- the region it is. It keeps some room above and below for the fish.
function FishingMath.hookPosition(top: Vector3, height: number, regionIndex: number, progress: number): Vector3
	local margin = GameConfig.LayerView.EndMargin * FishingMath.layerScale(regionIndex)
	return top - Vector3.yAxis * (margin + (height - 2 * margin) * progress)
end

-- True when a character's position is above a zone, such as the green area. margin is in studs.
function FishingMath.isInZone(zone: BasePart, position: Vector3, margin: number): boolean
	local offset = zone.CFrame:PointToObjectSpace(position)
	local half = zone.Size / 2
	return math.abs(offset.X) <= half.X + margin
		and math.abs(offset.Z) <= half.Z + margin
		and offset.Y >= -margin
		and offset.Y <= 8 + margin
end

-- zones is a model or folder with only zones in it.
function FishingMath.isInAnyZone(zones: Instance, position: Vector3, margin: number): boolean
	for _, zone in zones:GetChildren() do
		if FishingMath.isInZone(zone :: BasePart, position, margin) then
			return true
		end
	end
	return false
end

return FishingMath

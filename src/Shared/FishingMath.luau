--!strict
-- Fishing rules that the server and the client both need.

local GameConfig = require(script.Parent.GameConfig)

local FishingMath = {}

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

local function bottomOf(index: number): number
	local nextRegion = GameConfig.Regions[index + 1]
	return if nextRegion then nextRegion.StartDepth else GameConfig.Fishing.MaxDepth
end

-- The meter only covers one region, from its top to its bottom, or to the player's own Depth when that's less.
-- power is how high the marker was on the meter, from 0 to 1.
function FishingMath.depthFromPower(power: number, playerDepth: number, regionIndex: number): number
	local top = math.max(GameConfig.Regions[regionIndex].StartDepth, GameConfig.Fishing.MinDepth)
	local bottom = bottomOf(regionIndex)
	if regionIndex < #GameConfig.Regions then
		bottom -= 1 -- the bottom itself already belongs to the next region
	end
	local deepest = math.max(math.min(playerDepth, bottom), top)
	return top + (deepest - top) * math.clamp(power, 0, 1)
end

-- The Depth after some training. Every region needs its own amount, and what's left over counts for the next one.
function FishingMath.depthAfterTraining(depth: number, training: number): number
	for index = FishingMath.regionAt(depth), #GameConfig.Regions do
		local region = GameConfig.Regions[index]
		local bottom = bottomOf(index)
		local perMeter = region.TrainingNeeded / (bottom - region.StartDepth)
		local left = (bottom - depth) * perMeter
		if training < left then
			return depth + training / perMeter
		end
		training -= left
		depth = bottom
	end
	return GameConfig.Fishing.MaxDepth
end

-- All the training it takes to get from 0 m to a depth.
function FishingMath.trainingAt(depth: number): number
	local index, progress = FishingMath.regionProgress(depth)
	local total = progress * GameConfig.Regions[index].TrainingNeeded
	for i = 1, index - 1 do
		total += GameConfig.Regions[i].TrainingNeeded
	end
	return total
end

-- The light at a depth, faded into the light of the region above or below when it's close to the border.
function FishingMath.lightAt(depth: number): GameConfig.RegionLight
	local lights = GameConfig.RegionLights
	local index, progress = FishingMath.regionProgress(depth)
	local light = lights[index]
	local fade = GameConfig.RegionLightFade
	local other = if progress < fade then lights[index - 1] elseif progress > 1 - fade then lights[index + 1] else nil
	if not other then
		return light
	end
	local alpha = 0.5 * (1 - math.min(progress, 1 - progress) / fade) -- both regions are half and half at the border
	local function mix(a: number, b: number): number
		return a + (b - a) * alpha
	end
	return {
		Colors = {
			Shade = light.Colors.Shade:Lerp(other.Colors.Shade, alpha),
			Fog = light.Colors.Fog:Lerp(other.Colors.Fog, alpha),
			Tint = light.Colors.Tint:Lerp(other.Colors.Tint, alpha),
			Sun = light.Colors.Sun:Lerp(other.Colors.Sun, alpha),
			Lamp = light.Colors.Lamp:Lerp(other.Colors.Lamp, alpha),
		},
		Sun = mix(light.Sun, other.Sun),
		FogStart = mix(light.FogStart, other.FogStart),
		FogEnd = mix(light.FogEnd, other.FogEnd),
		Saturation = mix(light.Saturation, other.Saturation),
		Contrast = mix(light.Contrast, other.Contrast),
		Bloom = mix(light.Bloom, other.Bloom),
		Lamp = mix(light.Lamp, other.Lamp),
		FishOutline = mix(light.FishOutline, other.FishOutline),
	}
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

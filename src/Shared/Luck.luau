--!strict
-- One luck number for a whole cast: every die of the rod times each other.
-- The numbers are Luck, Rods and Regions in GameConfig.
--
-- What counts is power: the luck compared to what the region needs, and how deep in the region the hook is.
-- Every region gets better on the way down, and the top of the next one is harder again.

local GameConfig = require(script.Parent.GameConfig)
local FishingMath = require(script.Parent.FishingMath)

local Luck = {}

local random = Random.new()

-- What each die of a rod landed on, in order.
function Luck.rollDice(rodId: string): { number }
	local rolls = {}
	for _, kind in GameConfig.Rods[rodId].Dice do
		local die = GameConfig.Luck.Dice[kind]
		table.insert(rolls, random:NextInteger(die.Min, die.Max))
	end
	return rolls
end

function Luck.total(rolls: { number }): number
	local luck = 1
	for _, roll in rolls do
		luck *= roll
	end
	return luck
end

-- 1 with exactly the luck the region needs, at its top.
function Luck.power(luck: number, depth: number): number
	local settings = GameConfig.Luck
	local index, progress = FishingMath.regionProgress(depth)
	local power = luck / GameConfig.Regions[index].LuckNeeded * settings.BottomMultiplier ^ progress
	return if power < 1 then power ^ settings.WeakPower else power
end

-- What the normal chance of a Secret is multiplied by.
function Luck.rarestBoost(power: number): number
	return if power < 1 then power else power ^ GameConfig.CatchChance.RarestGrowth
end

-- What the normal chance of a Forgotten fish is multiplied by. Deeper is always better, with any rod.
function Luck.forgottenBoost(luck: number, depth: number): number
	local settings = GameConfig.CatchChance.Forgotten
	local index, progress = FishingMath.regionProgress(depth)
	local deep = (index - 1 + progress) / #GameConfig.Regions
	return (luck / settings.NormalLuck) ^ settings.LuckGrowth * settings.DeepestBoost ^ deep
end

-- Which of the six steps of its region a catch is, if it isn't Secret or Forgotten. 1 is the most common.
function Luck.rollStep(power: number): number
	local steps = GameConfig.CatchChance.BySteps
	local total = 0
	for _, step in steps do
		total += step.Weight * power ^ step.Growth
	end
	local roll = random:NextNumber() * total
	for index, step in steps do
		roll -= step.Weight * power ^ step.Growth
		if roll < 0 then
			return index
		end
	end
	return 1
end

-- The deepest region where the rod's average luck is enough for the normal chances at its top.
function Luck.bestRegion(rodId: string): number
	local average = 1
	for _, kind in GameConfig.Rods[rodId].Dice do
		local die = GameConfig.Luck.Dice[kind]
		average *= (die.Min + die.Max) / 2
	end
	local best = 1
	for index, region in GameConfig.Regions do
		if average >= region.LuckNeeded then
			best = index
		end
	end
	return best
end

-- 1296 -> "x1,296"
function Luck.format(luck: number): string
	local digits = tostring(math.floor(luck + 0.5))
	local withCommas = string.gsub(string.reverse(digits), "(%d%d%d)", "%1,")
	return "x" .. string.gsub(string.reverse(withCommas), "^,", "")
end

return Luck

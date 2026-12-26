--!strict
-- One luck number for a whole cast: every die of the rod times each other.
-- The numbers are Luck, Rods and Regions in GameConfig.
--
-- Luck gets huge fast, so it never multiplies a chance directly. boost() turns it into
-- a small number, and that is what makes rarer fish, bigger sizes and mutations likelier.
-- Deeper regions need more luck for the same boost, so players have to get better rods.

local GameConfig = require(script.Parent.GameConfig)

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

-- 1 with exactly the luck the region needs. Above that, every time luck doubles adds the
-- same small step. Below it, the boost drops toward 0, and good catches get rarer.
function Luck.boost(luck: number, regionIndex: number): number
	local effective = luck / GameConfig.Regions[regionIndex].LuckNeeded
	if effective < 1 then
		return math.sqrt(effective)
	end
	return 1 + math.log(effective, 2) * GameConfig.Luck.BoostPerDoubling
end

-- The deepest region where the rod's average luck is enough for the normal chances.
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

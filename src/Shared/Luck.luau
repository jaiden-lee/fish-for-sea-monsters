--!strict
-- One luck number for a whole cast: every die of the rod times each other, times the bait.
-- The numbers are Luck and Rods in GameConfig.
--
-- Luck gets huge fast, so it never multiplies a chance directly. boost() turns it into
-- a small number, and that is what makes rarer fish, bigger sizes and mutations likelier.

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

function Luck.total(rolls: { number }, baitMultiplier: number): number
	local luck = baitMultiplier
	for _, roll in rolls do
		luck *= roll
	end
	return luck
end

-- Every time luck doubles, the boost goes up by the same small step.
function Luck.boost(luck: number): number
	return 1 + math.log(math.max(luck, 1), 2) * GameConfig.Luck.BoostPerDoubling
end

-- 1296 -> "x1,296"
function Luck.format(luck: number): string
	local digits = tostring(math.floor(luck + 0.5))
	local withCommas = string.gsub(string.reverse(digits), "(%d%d%d)", "%1,")
	return "x" .. string.gsub(string.reverse(withCommas), "^,", "")
end

return Luck

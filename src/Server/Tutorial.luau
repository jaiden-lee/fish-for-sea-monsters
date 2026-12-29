--!strict
-- The tutorial of new players: which step they are at, and what they get along the way.
-- GameConfig.Tutorial has the steps and numbers. TutorialGuide in src/Client shows them.
--
-- A step is done as soon as the save says so, whatever way the player did it. The step is saved, so a
-- player who leaves goes on where they were, and gets the bonus only once.
-- The player's TutorialStep attribute is the name of the step, "" when it's over, or nil until their save is loaded.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared.GameConfig)
local FishingMath = require(Shared.FishingMath)
local PlayerData = require(script.Parent:WaitForChild("PlayerData"))

local settings = GameConfig.Tutorial

local Tutorial = {}

export type Catch = {
	FishId: string,
	DiceRod: string?, -- rolls the dice of this rod instead of their own
	Keep: boolean, -- can never be sold
}

local function hasFish(data: PlayerData.Data, inPond: boolean?, keep: boolean?): boolean
	for _, fish in data.Fish do
		if (inPond == nil or fish.InPond == inPond) and (keep == nil or (fish.Keep == true) == keep) then
			return true
		end
	end
	return false
end

local IS_DONE: { [string]: (PlayerData.Data) -> boolean } = {
	Catch = function(data)
		return next(data.Caught) ~= nil
	end,
	Place = function(data)
		return hasFish(data, true)
	end,
	Rod = function(data)
		return data.OwnedRods[settings.Rod] == true
	end,
	Anchor = function(data)
		return data.AnchorLevel > GameConfig.NewPlayer.AnchorLevel
	end,
	Train = function(data)
		return FishingMath.regionAt(data.MaxDepth) > 1
	end,
	Lucky = function(data)
		return hasFish(data, nil, true)
	end,
	PlaceLucky = function(data)
		return hasFish(data, true, true)
	end,
}

-- The name of their step, or "" without one.
function Tutorial.stepOf(player: Player): string
	local data = PlayerData.get(player)
	return if data and not data.TutorialDone then settings.Steps[data.TutorialStep] or "" else ""
end

-- What their next cast has to catch, or nil for a normal catch.
function Tutorial.nextCatch(player: Player): Catch?
	local step = Tutorial.stepOf(player)
	if step == "Catch" then
		return { FishId = settings.FirstFish, Keep = false }
	elseif step == "Lucky" then
		return { FishId = settings.LuckyFish, DiceRod = settings.LuckyDiceRod, Keep = true }
	end
	return nil
end

local function check(player: Player)
	local data = PlayerData.get(player)
	if not data then
		return
	end
	while not data.TutorialDone do
		local step = settings.Steps[data.TutorialStep]
		if not step then
			data.TutorialDone = true
		elseif IS_DONE[step](data) then
			data.TutorialStep += 1
			if step == "Place" then
				PlayerData.addDoubloons(player, settings.Bonus)
			end
		else
			break
		end
	end
	player:SetAttribute("TutorialStep", Tutorial.stepOf(player))
end

PlayerData.onChange(check)
PlayerData.onLoad(function(player, data)
	-- Someone who already played before there was a tutorial.
	if data.TutorialStep == 1 and next(data.Caught) then
		data.TutorialDone = true
	end
	check(player)
end)

return Tutorial

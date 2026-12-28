--!strict
-- Which weather it is, for the server and the clients. Nothing is sent: everyone works it out from the same clock,
-- so every server has the same weather at the same time. The numbers are Weather in GameConfig.

local Workspace = game:GetService("Workspace")

local GameConfig = require(script.Parent.GameConfig)

local settings = GameConfig.Weather

export type Now = {
	Kind: string, -- key in GameConfig.Weather.Kinds: the weather right now, or the next one
	IsOn: boolean,
	StartsAt: number, -- seconds on the server's clock
	EndsAt: number,
}

local Weather = {}

-- Every round of hours is a shuffled copy of the list, always shuffled the same way.
local function kindOf(index: number): string
	local round = table.clone(settings.Round)
	Random.new(index // #round):Shuffle(round)
	return round[index % #round + 1]
end

local function during(index: number): Now
	local start = index * settings.Every
	local minutes = Random.new(index):NextInteger(settings.MinMinutes, settings.MaxMinutes)
	return { Kind = kindOf(index), IsOn = false, StartsAt = start, EndsAt = start + minutes * 60 }
end

function Weather.time(): number
	return Workspace:GetServerTimeNow()
end

function Weather.now(): Now
	local time = Weather.time()
	-- The /weather command of TestRods, only in Studio.
	local test = Workspace:GetAttribute("TestWeather") :: string?
	local testEnd = Workspace:GetAttribute("TestWeatherEnd") :: number?
	if test and testEnd and time < testEnd then
		return { Kind = test, IsOn = true, StartsAt = 0, EndsAt = testEnd }
	end
	local index = time // settings.Every
	local current = during(index)
	if time < current.EndsAt then
		current.IsOn = true
		return current
	end
	return during(index + 1)
end

-- The weather right now, or nil without any.
function Weather.kindNow(): string?
	local now = Weather.now()
	return if now.IsOn then now.Kind else nil
end

return Weather

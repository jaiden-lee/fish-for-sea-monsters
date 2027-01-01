--!strict
-- What makes two fish of the same kind different: size, mutation and weather. All three can come together.
-- The numbers are FishSize, Mutations and WeatherMutations in GameConfig.
--
-- Size is a number from 1 to 100. Its name (Normal, Big, ...) always comes from the number.
-- Mutation is a key in GameConfig.Mutations, or NO_MUTATION.
-- Weather is a key in GameConfig.WeatherMutations, or NO_MUTATION. Only fish caught during that weather can have it.

local GameConfig = require(script.Parent.GameConfig)
local Palette = require(script.Parent.Palette)

local FishTraits = {}

FishTraits.NO_MUTATION = "None" -- this word is in saves, so don't change it

local random = Random.new()

-- Picks one key of the list by its weight. none is the weight of picking nothing. power comes from Luck.power.
local function pick(list: { [any]: GameConfig.Chance }, power: number, none: number): any?
	local total = none
	for _, chance in list do
		total += chance.Weight * power ^ chance.Growth
	end
	local roll = random:NextNumber() * total
	for key, chance in list do
		roll -= chance.Weight * power ^ chance.Growth
		if roll < 0 then
			return key
		end
	end
	return nil
end

-- Most fish are normal sized, and small ones of every size name are more common than big ones.
function FishTraits.rollSize(power: number): number
	local names = GameConfig.FishSize.Names
	local step = names[pick(names :: any, power, 0) or 1]
	local size = step.From + (step.To - step.From) * random:NextNumber() ^ 2
	return math.floor(size * 10 + 0.5) / 10
end

-- kind is the weather right now, a key in GameConfig.Weather.Kinds, or nil without any. Some mutations need one.
function FishTraits.rollMutation(kind: string?, power: number): string
	local list = {}
	for id, look in GameConfig.Mutations do
		if not look.Weather or look.Weather == kind then
			list[id] = look
		end
	end
	return pick(list :: any, power, 1) or FishTraits.NO_MUTATION
end

function FishTraits.rollWeather(kind: string?, power: number): string
	if not kind then
		return FishTraits.NO_MUTATION
	end
	local id = GameConfig.Weather.Kinds[kind].Mutation
	return pick({ [id] = GameConfig.WeatherMutations[id] } :: any, power, 1) or FishTraits.NO_MUTATION
end

function FishTraits.sizeName(size: number): string
	local names = GameConfig.FishSize.Names
	local name = names[1].Name
	for _, step in names do
		if size >= step.From then
			name = step.Name
		end
	end
	return name
end

-- How much bigger the model is. It grows less than the number, so every fish fits in a pond.
function FishTraits.modelScale(size: number): number
	return size ^ GameConfig.FishSize.ModelGrowth
end

-- How rare it is in its region: 1 is the most common rarity there and 6 the rarest. nil for Secret and Forgotten.
function FishTraits.step(fishId: string): number?
	local fish = GameConfig.Fish[fishId]
	return if fish.Region then table.find(GameConfig.Regions[fish.Region].Rarities, fish.Rarity) else nil
end

-- Doubloons per second without its size and mutations.
function FishTraits.baseIncome(fishId: string): number
	local fish, settings = GameConfig.Fish[fishId], GameConfig.Income
	local step = FishTraits.step(fishId)
	return fish.Income or (if step then settings.BySteps[step] else settings.Secret) * settings.RegionMultiplier ^ ((fish.Region or 1) - 1)
end

-- Doubloons per second.
function FishTraits.income(fishId: string, size: number, mutation: string, weather: string): number
	local look = GameConfig.Mutations[mutation]
	local sky = GameConfig.WeatherMutations[weather]
	local income = FishTraits.baseIncome(fishId)
		* size
		* (if look then look.Income else 1)
		* (if sky then sky.Income else 1)
	return math.floor(income + 0.5)
end

-- The kind, size, mutation and weather of a fish's Folder. Inventory says what else is on it.
function FishTraits.of(fish: Instance): (string, number, string, string)
	return fish:GetAttribute("FishId") :: string,
		fish:GetAttribute("Size") :: number,
		fish:GetAttribute("Mutation") :: string,
		(fish:GetAttribute("Weather") or FishTraits.NO_MUTATION) :: string
end

function FishTraits.incomeOf(fish: Instance): number
	return FishTraits.income(FishTraits.of(fish))
end

-- Doubloons for selling it.
function FishTraits.sellPriceOf(fish: Instance): number
	return FishTraits.incomeOf(fish) * GameConfig.Shops.SellSeconds
end

-- The mutation and weather that a fish really has, so without NO_MUTATION. Each one has a color in Palette.Mutation.
function FishTraits.mutationWords(mutation: string, weather: string): { string }
	local words = {}
	for _, word in { mutation, weather } do
		if Palette.Mutation[word] then
			table.insert(words, word)
		end
	end
	return words
end

-- "Ruby Rainy", each word in its own color, or "" for a fish without either. The label needs RichText.
-- change can make every word big, such as string.upper.
function FishTraits.richMutations(mutation: string, weather: string, change: ((string) -> string)?): string
	local words = {}
	for _, word in FishTraits.mutationWords(mutation, weather) do
		table.insert(words, `<font color="#{Palette.Mutation[word]:ToHex()}">{if change then change(word) else word}</font>`)
	end
	return table.concat(words, " ")
end

-- "Ruby Rainy Pip". The label needs RichText. change can make every word big, such as string.upper.
function FishTraits.richName(fishId: string, mutation: string, weather: string, change: ((string) -> string)?): string
	local words = FishTraits.richMutations(mutation, weather, change)
	local name = GameConfig.Fish[fishId].Name
	if change then
		name = change(name)
	end
	return if words == "" then name else `{words} {name}`
end

-- "Normal", or "Huge (4.7)" for a fish that isn't normal sized.
function FishTraits.sizeLabel(size: number): string
	local name = FishTraits.sizeName(size)
	return if name == GameConfig.FishSize.Names[1].Name then name else `{name} ({size})`
end

-- "Common", or "Common, Huge (4.7)" for a fish that isn't normal sized.
function FishTraits.details(fishId: string, size: number): string
	local rarity = GameConfig.Fish[fishId].Rarity
	local name = FishTraits.sizeName(size)
	return if name == GameConfig.FishSize.Names[1].Name then rarity else `{rarity}, {name} ({size})`
end

-- For text about a mutation, or nil for a fish without one.
function FishTraits.mutationColor(mutation: string): Color3?
	return Palette.Mutation[mutation]
end

return FishTraits

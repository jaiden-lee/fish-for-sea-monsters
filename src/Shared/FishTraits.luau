--!strict
-- What makes two fish of the same kind different: size and mutation.
-- The numbers are FishSize and Mutations in GameConfig.
--
-- Size is a number from 1 to 10. Its name (Normal, Big, ...) always comes from the number.
-- Mutation is a key in GameConfig.Mutations, or NO_MUTATION.

local GameConfig = require(script.Parent.GameConfig)
local Palette = require(script.Parent.Palette)

local FishTraits = {}

FishTraits.NO_MUTATION = "None" -- this word is in saves, so don't change it

local random = Random.new()

-- Most fish are close to the smallest size. power comes from Luck.power.
function FishTraits.rollSize(power: number): number
	local settings = GameConfig.FishSize
	local rareness = settings.Rareness / power ^ settings.Growth
	local size = settings.Min + (settings.Max - settings.Min) * random:NextNumber() ^ rareness
	return math.floor(size * 10 + 0.5) / 10
end

function FishTraits.rollMutation(power: number): string
	local total = 1 -- no mutation
	for _, mutation in GameConfig.Mutations do
		total += mutation.Weight * power ^ mutation.Growth
	end
	local roll = random:NextNumber() * total
	for id, mutation in GameConfig.Mutations do
		roll -= mutation.Weight * power ^ mutation.Growth
		if roll < 0 then
			return id
		end
	end
	return FishTraits.NO_MUTATION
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

-- Doubloons per second.
function FishTraits.income(fishId: string, size: number, mutation: string): number
	local fish = GameConfig.Fish[fishId]
	local look = GameConfig.Mutations[mutation]
	local base = fish.Income or GameConfig.Income.ByRarity[fish.Rarity] * GameConfig.Income.RegionMultiplier ^ ((fish.Region or 1) - 1)
	local income = base
		* size
		* (if look then look.Income else 1)
	return math.floor(income + 0.5)
end

-- The size and mutation of a fish's Folder. Inventory says what else is on it.
function FishTraits.of(fish: Instance): (string, number, string)
	return fish:GetAttribute("FishId") :: string,
		fish:GetAttribute("Size") :: number,
		fish:GetAttribute("Mutation") :: string
end

function FishTraits.incomeOf(fish: Instance): number
	return FishTraits.income(FishTraits.of(fish))
end

-- Doubloons for selling it.
function FishTraits.sellPriceOf(fish: Instance): number
	local rarity = GameConfig.Fish[(FishTraits.of(fish))].Rarity
	return FishTraits.incomeOf(fish) * GameConfig.Shops.SellSeconds[rarity]
end

-- "Gold Minnow"
function FishTraits.fullName(fishId: string, mutation: string): string
	local name = GameConfig.Fish[fishId].Name
	return if GameConfig.Mutations[mutation] then `{mutation} {name}` else name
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

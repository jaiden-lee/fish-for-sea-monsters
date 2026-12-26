--!strict
-- Fills in the card of a fish the player owns, in My Creatures and the sell shop.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CoinText = require(Shared:WaitForChild("CoinText"))
local FishTraits = require(Shared:WaitForChild("FishTraits"))
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local Palette = require(Shared:WaitForChild("Palette"))
local ItemPicture = require(script.Parent:WaitForChild("ItemPicture"))
local UiStyle = require(script.Parent:WaitForChild("UiStyle"))

local FishCard = {}

-- Copies the template into list and shows the fish on it.
function FishCard.new(template: any, fish: Instance, list: Instance): any
	local fishId, size, mutation = FishTraits.of(fish)
	local mutationColor = FishTraits.mutationColor(mutation)
	local kind = GameConfig.Fish[fishId]

	local card = template:Clone()
	card.Name = fish.Name
	UiStyle.fill(card.Square, Palette.Ui.Rarity[kind.Rarity])
	ItemPicture.set(card.Square.Picture, fishId, mutation)
	-- Size and mutation only show when they're special.
	card.Info.Mutation.Text = mutation
	card.Info.Mutation.Visible = mutationColor ~= nil
	if mutationColor then
		card.Info.Mutation.TextColor3 = mutationColor
	end
	card.Info.CreatureName.Text = kind.Name
	card.Info.CreatureName.TextColor3 = GameConfig.RarityColors[kind.Rarity]
	card.Info.Details.Text = FishTraits.details(fishId, size)
	CoinText.setRow(card.Info.Money, `{CoinText.format(FishTraits.incomeOf(fish))}/s`)
	card.Visible = true
	card.Parent = list
	return card
end

return FishCard

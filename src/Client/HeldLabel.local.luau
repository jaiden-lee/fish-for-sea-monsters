--!strict
-- The text over a fish in a player's hand: mutation, name, size and income. Everyone sees it.
-- BackpackService puts the tag and the attributes on the Tool.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CoinText = require(Shared:WaitForChild("CoinText"))
local FishTraits = require(Shared:WaitForChild("FishTraits"))
local GameConfig = require(Shared:WaitForChild("GameConfig"))

local FISH_TAG = "HeldFish"

local gui = Players.LocalPlayer:WaitForChild("PlayerGui"):WaitForChild("CollectionGui")
local template = gui:WaitForChild("HeldLabel") :: BillboardGui

local function add(tool: Instance)
	local fishId, size, mutation, weather = FishTraits.of(tool)
	local mutations = FishTraits.richMutations(mutation, weather, string.upper)

	local label = template:Clone() :: any
	label.Lines.Mutation.RichText = true
	label.Lines.Mutation.Text = mutations
	label.Lines.Mutation.Visible = mutations ~= ""
	label.Lines.Title.Text = GameConfig.Fish[fishId].Name
	label.Lines.SizeName.Text = string.upper(FishTraits.sizeLabel(size))
	CoinText.setRow(label.Lines.Money, `{CoinText.format(FishTraits.incomeOf(tool))}/s`)

	-- The lines are at the bottom of the label, so it starts right over the fish.
	local rise = (tool:GetAttribute("Top") :: number) + GameConfig.Backpack.HeldLabelGap + label.Size.Y.Scale / 2
	label.StudsOffsetWorldSpace = Vector3.new(0, rise, 0)
	label.Adornee = tool:WaitForChild("Handle")
	label.Enabled = true
	label.Parent = tool -- so it goes away with the fish
end

CollectionService:GetInstanceAddedSignal(FISH_TAG):Connect(add)
for _, tool in CollectionService:GetTagged(FISH_TAG) do
	task.spawn(add, tool)
end

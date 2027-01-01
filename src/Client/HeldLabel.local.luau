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
local PondSigns = require(script.Parent:WaitForChild("PondSigns"))

local FISH_TAG = "HeldFish"

local gui = Players.LocalPlayer:WaitForChild("PlayerGui"):WaitForChild("CollectionGui")
local template = gui:WaitForChild("HeldLabel") :: BillboardGui
local labels: { [Instance]: any } = {}

local function add(tool: Instance)
	local fishId, size, mutation, weather = FishTraits.of(tool)
	local mutations = FishTraits.richMutations(mutation, weather, string.upper)
	local character = tool.Parent
	local holder = if tool:GetAttribute("Overhead")
		then character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
		else tool:WaitForChild("Handle") :: BasePart
	if not holder or not tool:IsDescendantOf(game) then
		return -- put away already
	end
	-- The lines are at the bottom of the label, so it starts right over the fish.
	local rise = (tool:GetAttribute("Top") :: number) + GameConfig.Backpack.HeldLabelGap + template.Size.Y.Scale / 2

	-- Drawn on the screen like the pond signs, or those would cover it.
	local label = PondSigns.add(template, function()
		return holder.Position + Vector3.yAxis * rise
	end)
	labels[tool] = label
	label.Lines.Mutation.RichText = true
	label.Lines.Mutation.Text = mutations
	label.Lines.Mutation.Visible = mutations ~= ""
	label.Lines.Title.Text = GameConfig.Fish[fishId].Name
	label.Lines.SizeName.Text = string.upper(FishTraits.sizeLabel(size))
	CoinText.setRow(label.Lines.Money, `{CoinText.format(FishTraits.incomeOf(tool))}/s`)
end

local function remove(tool: Instance)
	if labels[tool] then
		PondSigns.remove(labels[tool])
		labels[tool] = nil
	end
end

CollectionService:GetInstanceAddedSignal(FISH_TAG):Connect(add)
CollectionService:GetInstanceRemovedSignal(FISH_TAG):Connect(remove)
for _, tool in CollectionService:GetTagged(FISH_TAG) do
	task.spawn(add, tool)
end

--!strict
-- Fades every Rainbow fish smoothly through the colors, in ponds, hands, menus and the reveal.
-- To stay fast, only fish on the screen change. Close ones change every frame, and the others a few times a second.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local FishModel = require(Shared:WaitForChild("FishModel"))
local GameConfig = require(Shared:WaitForChild("GameConfig"))

local settings = GameConfig.Rainbow
local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")

type Fish = {
	Model: Model,
	Targets: { any }, -- what gets the color
	Offset: number, -- so two fish next to each other don't have the same color
	InWorld: boolean,
	NextTime: number,
}
local fishes: { [Model]: Fish } = {}
local shown: { Fish } = {} -- the ones that could be on the screen
local nextRefresh = 0

-- Is this picture in a menu that's open, and not scrolled away?
local function isOnScreen(model: Model): boolean
	local object = model:FindFirstAncestorWhichIsA("GuiObject")
	if not object then
		return false
	end
	local from, to = object.AbsolutePosition, object.AbsolutePosition + object.AbsoluteSize
	local parent: Instance? = object
	while parent and parent ~= playerGui do
		if parent:IsA("GuiObject") then
			local first, last = parent.AbsolutePosition, parent.AbsolutePosition + parent.AbsoluteSize
			if not parent.Visible or (parent.ClipsDescendants and (to.X < first.X or to.Y < first.Y or from.X > last.X or from.Y > last.Y)) then
				return false
			end
		elseif parent:IsA("ScreenGui") and not parent.Enabled then
			return false
		end
		parent = parent.Parent
	end
	return parent == playerGui
end

-- The slow part, so it only runs twice a second.
local function refresh()
	table.clear(shown)
	for model, fish in fishes do
		fish.InWorld = model:IsDescendantOf(Workspace)
		if fish.InWorld or isOnScreen(model) then
			fish.Targets = FishModel.colorTargets(model)
			table.insert(shown, fish)
		end
	end
end

local function add(model: Instance)
	fishes[model :: Model] = {
		Model = model :: Model,
		Targets = {},
		Offset = math.random(),
		InWorld = false,
		NextTime = 0,
	}
	nextRefresh = 0 -- so a new one never shows its first color
end

CollectionService:GetInstanceAddedSignal(FishModel.RAINBOW_TAG):Connect(add)
CollectionService:GetInstanceRemovedSignal(FishModel.RAINBOW_TAG):Connect(function(model)
	fishes[model :: Model] = nil
end)
for _, model in CollectionService:GetTagged(FishModel.RAINBOW_TAG) do
	add(model)
end

RunService.PreRender:Connect(function()
	local time = os.clock()
	if time > nextRefresh then
		nextRefresh = time + settings.RefreshEvery
		refresh()
	end
	local camera = Workspace.CurrentCamera :: Camera
	for _, fish in shown do
		if time < fish.NextTime then
			continue
		end
		local wait = settings.FarEvery
		if fish.InWorld then
			local place, isVisible = camera:WorldToViewportPoint(fish.Model:GetPivot().Position)
			if place.Z < settings.NearDistance then
				wait = 0 -- also when its middle is just off the screen, because big fish still show then
			elseif not isVisible then
				continue
			end
		end
		fish.NextTime = time + wait
		local color = FishModel.rainbowColor(time / settings.CycleTime + fish.Offset)
		for _, target in fish.Targets do
			target.Color = color
		end
	end
end)

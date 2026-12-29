--!strict
-- Handles moving items around, and shows what a player holds to everyone.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared.GameConfig)
local FishModel = require(Shared.FishModel)
local FishTraits = require(Shared.FishTraits)
local RodModel = require(Shared.RodModel)
local Inventory = require(script.Parent:WaitForChild("Inventory"))

local TOOL_NAME = "HeldItem"
local FISH_TAG = "HeldFish" -- HeldLabel shows text over every Tool with this tag
local lastAction: { [Player]: number } = {}

-- A Tool, because Roblox then does the arm pose and shows it to other players.
local function buildTool(player: Player): Tool?
	local held = Inventory.folderOf(player):GetAttribute("Held")
	local model: Model
	local offset: CFrame
	local isRod = held == Inventory.ROD
	local tool = Instance.new("Tool")
	tool.Name = TOOL_NAME
	tool.CanBeDropped = false
	if isRod then
		model = RodModel.make(player:GetAttribute("EquippedRod") :: string?, true)
		offset = CFrame.Angles(math.rad(-40), 0, 0) -- the rod model points up, so lean it forward
	else
		local fish = Inventory.heldFish(player)
		if not fish then
			return nil
		end
		local fishId, fishSize, mutation, weather = FishTraits.of(fish)
		local made = FishModel.make(fishId, mutation, 1, weather)
		if not made then
			return nil
		end
		model = made
		-- For the text over it: what FishTraits.of reads, and how high the fish reaches above the hand.
		tool:SetAttribute("FishId", fishId)
		tool:SetAttribute("Size", fishSize)
		tool:SetAttribute("Mutation", mutation)
		tool:SetAttribute("Weather", weather)
		CollectionService:AddTag(tool, FISH_TAG)
		local size = model:GetExtentsSize()
		local longest = FishModel.heldLength(fishId, fishSize)
		local scale = longest / math.max(size.X, size.Y, size.Z)
		model:ScaleTo(model:GetScale() * scale)
		local spot = GameConfig.Backpack
		offset = CFrame.new(0, size.Y * scale * spot.HeldRise, -size.Z * scale * spot.HeldForward)
		local cloud = if GameConfig.WeatherMutations[weather] then longest * GameConfig.FishAuras.LabelRise else 0
		tool:SetAttribute("Top", size.Y * scale * (0.5 + spot.HeldRise) + cloud)
	end

	local handle = Instance.new("Part")
	handle.Name = "Handle"
	handle.Size = Vector3.one * 0.2
	handle.Transparency = 1
	handle.CanCollide = false
	handle.CanQuery = false
	handle.CanTouch = false
	handle.Massless = true
	handle.Parent = tool

	model:PivotTo(handle.CFrame * offset)
	for _, part in model:GetDescendants() do
		-- A rod has its own joints, so its reel can turn. Only its body is held.
		if part:IsA("BasePart") and (not isRod or part == model.PrimaryPart) then
			part.Anchored = false
			part.CanCollide = false
			part.CanQuery = false
			part.CanTouch = false
			part.Massless = true
			local weld = Instance.new("WeldConstraint")
			weld.Part0 = handle
			weld.Part1 = part
			weld.Parent = part
		end
	end
	model.Parent = tool
	return tool
end

local function refreshHeld(player: Player)
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not character or not humanoid then
		return
	end
	for _, container in { character :: Instance, player:FindFirstChildOfClass("Backpack") :: Instance } do
		for _, child in container:GetChildren() do
			if child:IsA("Tool") and child.Name == TOOL_NAME then
				child:Destroy()
			end
		end
	end
	if humanoid.Health > 0 then
		local tool = buildTool(player)
		if tool then
			humanoid:EquipTool(tool)
		end
	end
end

local function onPlayer(player: Player)
	Inventory.folderOf(player):GetAttributeChangedSignal("Held"):Connect(function()
		refreshHeld(player)
	end)
	player:GetAttributeChangedSignal("EquippedRod"):Connect(function()
		if Inventory.folderOf(player):GetAttribute("Held") == Inventory.ROD then
			refreshHeld(player)
		end
	end)
	player.CharacterAppearanceLoaded:Connect(function()
		refreshHeld(player)
	end)
	refreshHeld(player)
end

local function tooFast(player: Player): boolean
	local now = os.clock()
	local previous = lastAction[player]
	if previous and now - previous < GameConfig.Backpack.MinSecondsBetweenActions then
		return true
	end
	lastAction[player] = now
	return false
end

local moveRemote = Instance.new("RemoteEvent")
moveRemote.Name = "MoveItem"
moveRemote.OnServerEvent:Connect(function(player: Player, itemId: unknown, slot: unknown)
	if typeof(itemId) == "string" and typeof(slot) == "number" and not tooFast(player) then
		Inventory.move(player, itemId, slot)
	end
end)

local holdRemote = Instance.new("RemoteEvent")
holdRemote.Name = "HoldItem"
holdRemote.OnServerEvent:Connect(function(player: Player, itemId: unknown)
	if typeof(itemId) == "string" and not tooFast(player) then
		Inventory.hold(player, itemId)
	end
end)

Players.PlayerAdded:Connect(onPlayer)
for _, player in Players:GetPlayers() do
	onPlayer(player)
end
Players.PlayerRemoving:Connect(function(player)
	lastAction[player] = nil
end)

moveRemote.Parent = ReplicatedStorage
holdRemote.Parent = ReplicatedStorage

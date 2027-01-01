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
-- A big fish is as big as in the pond and held up over the head, and HeldPose in src/Client raises both arms. Smaller ones are in the hand.
local function buildTool(player: Player, character: Model): Tool?
	local held = Inventory.folderOf(player):GetAttribute("Held")
	local model: Model
	local offset: CFrame
	local holder: BasePart? = nil -- a big fish is fixed to the body, and everything else to the hand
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
		-- For the text over it: what FishTraits.of reads, and how high the fish reaches above the body or hand that holds it.
		tool:SetAttribute("FishId", fishId)
		tool:SetAttribute("Size", fishSize)
		tool:SetAttribute("Mutation", mutation)
		tool:SetAttribute("Weather", weather)
		CollectionService:AddTag(tool, FISH_TAG)
		local spot = GameConfig.Backpack
		local size = model:GetExtentsSize()
		local longest = FishModel.pondLength(fishId, fishSize)
		local overhead = longest >= spot.HeldOverhead
		if not overhead then
			longest = spot.HeldSize * (longest / spot.HeldFrom) ^ spot.HeldGrowth
		end
		local scale = longest / math.max(size.X, size.Y, size.Z)
		model:ScaleTo(model:GetScale() * scale)
		local top: number
		if overhead then
			local root, head = character:FindFirstChild("HumanoidRootPart") :: BasePart?, character:FindFirstChild("Head") :: BasePart?
			if not root or not head then
				return nil
			end
			holder = root
			local low = root.CFrame:PointToObjectSpace(head.Position).Y + head.Size.Y / 2 + spot.HeldGap
			offset = CFrame.new(0, low + size.Y * scale / 2, 0) * CFrame.Angles(0, -math.pi / 2, 0) -- sideways, so everyone sees all of it
			top = low + size.Y * scale
		else
			offset = CFrame.new(0, size.Y * scale * spot.HeldRise, -size.Z * scale * spot.HeldForward)
			top = size.Y * scale * (0.5 + spot.HeldRise)
		end
		local cloud = if GameConfig.WeatherMutations[weather] then longest * GameConfig.FishAuras.LabelRise else 0
		tool:SetAttribute("Top", top + cloud)
		tool:SetAttribute("Overhead", overhead)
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

	local base = holder or handle
	-- From the middle of the model, which isn't always its pivot.
	local middle = if not isRod then model:GetBoundingBox():ToObjectSpace(model:GetPivot()) else CFrame.identity
	model:PivotTo(base.CFrame * offset * middle)
	for _, part in model:GetDescendants() do
		-- A rod has its own joints, so its reel can turn. Only its body is held.
		if part:IsA("BasePart") and (not isRod or part == model.PrimaryPart) then
			part.Anchored = false
			part.CanCollide = false
			part.CanQuery = false
			part.CanTouch = false
			part.Massless = true
			local weld = Instance.new("Weld")
			weld.C0 = base.CFrame:ToObjectSpace(part.CFrame)
			weld.Part0 = base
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
		local tool = buildTool(player, character)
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

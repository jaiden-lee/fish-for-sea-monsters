--!strict
-- Shows the fish in every pond, and runs this player's fish screen: what they
-- carry, placing it in their pond and picking it up again.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local PondFish = require(script.Parent:WaitForChild("PondFish"))

local player = Players.LocalPlayer
local fishModels = ReplicatedStorage:WaitForChild("FishModels")
local ponds = ReplicatedStorage:WaitForChild("Ponds")
local placeRemote = ReplicatedStorage:WaitForChild("PlaceFish") :: RemoteFunction
local pickUpRemote = ReplicatedStorage:WaitForChild("PickUpFish") :: RemoteFunction
local inventory = player:WaitForChild("Inventory")

local gui = player:WaitForChild("PlayerGui"):WaitForChild("CollectionGui") :: any
local openButton = gui:WaitForChild("OpenButton")
local panel = gui:WaitForChild("Panel")
local list = panel:WaitForChild("List")
local hint = panel:WaitForChild("Hint")
local cardTemplate = gui:WaitForChild("CardTemplate")
local labelTemplate = gui:WaitForChild("FishLabel") :: BillboardGui

local world = Instance.new("Folder")
world.Name = "PondFish"
world.Parent = Workspace

local shown: { [Instance]: PondFish.PondFish } = {}
local prompts: { [Instance]: ProximityPrompt } = {}
local cards: { [string]: any } = {}
local targetSlot: number? = nil -- the spot the player chose, or nil for the first empty one
local busy = false

local function myPond(): Instance?
	for _, pond in ponds:GetChildren() do
		if pond:GetAttribute("OwnerId") == player.UserId then
			return pond
		end
	end
	return nil
end

-- Why the player can't place a fish right now, or nil when they can.
local function placeProblem(): string?
	local pond = myPond()
	if not pond then
		return "All ponds are taken. You get one when a player leaves."
	end
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root or (root.Position - pond:GetAttribute("Center") :: Vector3).Magnitude > GameConfig.Pond.Reach then
		return "Go to your pond to place a fish."
	end
	for _, slot in pond:GetChildren() do
		if not slot:GetAttribute("FishId") then
			return nil
		end
	end
	return "Your pond is full. Pick up a fish first."
end

local function refreshPanel()
	local total = 0
	for _, count in inventory:GetAttributes() do
		total += count :: number
	end
	openButton.Count.Text = tostring(total)
	panel.Empty.Visible = total == 0

	if panel.Visible then
		local problem = placeProblem()
		hint.Text = problem or (if total > 0 then "Pick a fish for your pond!" else "")
		for _, card in cards do
			card.Place.Visible = problem == nil
		end
	end
end

local function closePanel()
	panel.Visible = false
	openButton.Visible = not player:GetAttribute("IsFishing")
	targetSlot = nil
end

local function openPanel(slotIndex: number?)
	targetSlot = slotIndex
	panel.Visible = true
	openButton.Visible = false
	refreshPanel()
end

local function place(fishId: string)
	if busy then
		return
	end
	busy = true
	local ok, placed = pcall(function()
		return placeRemote:InvokeServer(fishId, targetSlot)
	end)
	busy = false
	if ok and placed then
		closePanel() -- so the player sees it land
	else
		targetSlot = nil
		refreshPanel()
	end
end

local function makeCard(fishId: string): any
	local fish = GameConfig.Fish[fishId]
	local card = cardTemplate:Clone()
	card.Name = fishId
	card.FishName.Text = fish.Name
	card.Rarity.Text = fish.Rarity
	card.Rarity.TextColor3 = GameConfig.RarityColors[fish.Rarity]
	card.LayoutOrder = fish.Region

	local model = (fishModels:WaitForChild(fishId) :: Model):Clone()
	model:PivotTo(CFrame.new())
	model.Parent = card.Picture
	local camera = Instance.new("Camera")
	camera.FieldOfView = 30
	camera.CFrame = CFrame.lookAt(Vector3.new(-1, 0.35, -1).Unit * model:GetExtentsSize().Magnitude * 1.7, Vector3.zero)
	camera.Parent = card.Picture
	card.Picture.CurrentCamera = camera

	card.Place.Activated:Connect(function()
		place(fishId)
	end)
	card.Visible = true
	card.Parent = list
	return card
end

local function refreshInventory()
	for fishId in GameConfig.Fish do
		local count = inventory:GetAttribute(fishId) :: number?
		if count then
			cards[fishId] = cards[fishId] or makeCard(fishId)
			cards[fishId].Count.Text = `x{count}`
		elseif cards[fishId] then
			cards[fishId]:Destroy()
			cards[fishId] = nil
		end
	end
	refreshPanel()
end

local function refreshPrompt(slot: Instance)
	local prompt = prompts[slot]
	local fishId = slot:GetAttribute("FishId") :: string?
	prompt.Enabled = slot.Parent == myPond() and not player:GetAttribute("IsFishing")
	prompt.ActionText = if fishId then "Pick up" else "Place a fish"
	prompt.ObjectText = if fishId then GameConfig.Fish[fishId].Name else ""
end

local function watchSlot(slot: Instance)
	local index = tonumber(string.match(slot.Name, "%d+")) :: number
	local home = slot:GetAttribute("Home") :: CFrame

	local anchor = Instance.new("Part")
	anchor.Name = "PromptAnchor"
	anchor.Size = Vector3.one
	anchor.Transparency = 1
	anchor.Anchored = true
	anchor.CanCollide = false
	anchor.CanQuery = false
	anchor.CanTouch = false
	anchor.Position = home.Position + Vector3.new(0, 2, 0)
	anchor.Parent = world

	local prompt = Instance.new("ProximityPrompt")
	prompt.MaxActivationDistance = 9
	prompt.RequiresLineOfSight = false
	prompt.Parent = anchor
	prompts[slot] = prompt
	prompt.Triggered:Connect(function()
		if slot:GetAttribute("FishId") then
			pcall(function()
				pickUpRemote:InvokeServer(index)
			end)
		else
			openPanel(index)
		end
	end)

	local function refresh()
		if shown[slot] then
			shown[slot]:destroy()
			shown[slot] = nil
		end
		local fishId = slot:GetAttribute("FishId") :: string?
		if fishId then
			shown[slot] = PondFish.new(fishId, home, index, labelTemplate, world)
		end
		refreshPrompt(slot)
		refreshPanel()
	end
	slot:GetAttributeChangedSignal("FishId"):Connect(refresh)
	refresh()
end

local function watchPond(pond: Instance)
	local anchor = Instance.new("Part")
	anchor.Name = "SignAnchor"
	anchor.Size = Vector3.one
	anchor.Transparency = 1
	anchor.Anchored = true
	anchor.CanCollide = false
	anchor.CanQuery = false
	anchor.CanTouch = false
	anchor.Position = pond:GetAttribute("SignPosition") :: Vector3
	anchor.Parent = world

	local sign = labelTemplate:Clone() :: any
	sign.MaxDistance = 200
	sign.Subtitle.Text = ""
	sign.Adornee = anchor
	sign.Enabled = true
	sign.Parent = anchor

	local function refresh()
		local ownerId = pond:GetAttribute("OwnerId") :: number
		local owner = Players:GetPlayerByUserId(ownerId)
		sign.Title.Text = if ownerId == player.UserId
			then "Your pond"
			elseif owner then `{owner.DisplayName}'s pond`
			else "Free pond"
		for _, slot in pond:GetChildren() do
			if prompts[slot] then
				refreshPrompt(slot)
			end
		end
		refreshPanel()
	end
	for _, slot in pond:GetChildren() do
		watchSlot(slot)
	end
	pond:GetAttributeChangedSignal("OwnerId"):Connect(refresh)
	refresh()
end

openButton.Activated:Connect(function()
	openPanel(nil)
end)
panel.Close.Activated:Connect(closePanel)

local function refreshFishing()
	closePanel()
	for slot in prompts do
		refreshPrompt(slot)
	end
end

closePanel()
for _, pond in ponds:GetChildren() do
	watchPond(pond)
end
inventory.AttributeChanged:Connect(refreshInventory)
refreshInventory()
player:GetAttributeChangedSignal("IsFishing"):Connect(refreshFishing)
refreshFishing()

RunService.PreRender:Connect(function()
	for _, fish in shown do
		fish:step()
	end
end)

-- The hint depends on where the player stands.
while true do
	task.wait(0.25)
	if panel.Visible then
		refreshPanel()
	end
end

--!strict
-- Shows the fish in every pond, and lets this player place the fish they hold in
-- their own pond and pick it up again.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local PondFish = require(script.Parent:WaitForChild("PondFish"))

local player = Players.LocalPlayer
local ponds = ReplicatedStorage:WaitForChild("Ponds")
local placeRemote = ReplicatedStorage:WaitForChild("PlaceFish") :: RemoteFunction
local pickUpRemote = ReplicatedStorage:WaitForChild("PickUpFish") :: RemoteFunction
local inventory = player:WaitForChild("Inventory")

local gui = player:WaitForChild("PlayerGui"):WaitForChild("CollectionGui") :: any
local labelTemplate = gui:WaitForChild("FishLabel") :: BillboardGui

local world = Instance.new("Folder")
world.Name = "PondFish"
world.Parent = Workspace

local shown: { [Instance]: PondFish.PondFish } = {}
local prompts: { [Instance]: ProximityPrompt } = {}

local function myPond(): Instance?
	for _, pond in ponds:GetChildren() do
		if pond:GetAttribute("OwnerId") == player.UserId then
			return pond
		end
	end
	return nil
end

-- The name of the fish in the player's hand, or nil when it isn't a fish.
local function heldFishName(): string?
	local item = inventory:FindFirstChild(inventory:GetAttribute("Held") :: string)
	local fishId = item and item:GetAttribute("FishId") :: string?
	return if fishId then GameConfig.Fish[fishId].Name else nil
end

local function refreshPrompt(slot: Instance)
	local prompt = prompts[slot]
	local fishId = slot:GetAttribute("FishId") :: string?
	prompt.Enabled = slot.Parent == myPond() and not player:GetAttribute("IsFishing")
	prompt.ActionText = if fishId then "Pick up" else "Place"
	prompt.ObjectText = if fishId then GameConfig.Fish[fishId].Name else heldFishName() or "Choose a fish"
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
		elseif heldFishName() then
			pcall(function()
				placeRemote:InvokeServer(index)
			end)
		else
			player:SetAttribute("BackpackOpen", true) -- so they can choose one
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
	end
	for _, slot in pond:GetChildren() do
		watchSlot(slot)
	end
	pond:GetAttributeChangedSignal("OwnerId"):Connect(refresh)
	refresh()
end

local function refreshPrompts()
	for slot in prompts do
		refreshPrompt(slot)
	end
end

for _, pond in ponds:GetChildren() do
	watchPond(pond)
end
inventory:GetAttributeChangedSignal("Held"):Connect(refreshPrompts)
player:GetAttributeChangedSignal("IsFishing"):Connect(refreshPrompts)

RunService.PreRender:Connect(function()
	for _, fish in shown do
		fish:step()
	end
end)

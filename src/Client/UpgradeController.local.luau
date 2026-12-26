--!strict
-- The buy buttons on the signs in front of this player's own pond. UpgradeService sets
-- what they show and decides if a purchase counts. A button is grey without enough doubloons.
--
-- The buttons are tagged UpgradeButton, because the map streams in and out.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local MyPond = require(script.Parent:WaitForChild("MyPond"))
local UiStyle = require(script.Parent:WaitForChild("UiStyle"))

local TAG = "UpgradeButton"

local player = Players.LocalPlayer
local ponds = ReplicatedStorage:WaitForChild("Ponds")
local buyRemote = ReplicatedStorage:WaitForChild("BuyUpgrade") :: RemoteFunction
local isBuying = false

local function isMine(button: Instance): boolean
	local pond = MyPond.get()
	local model = pond and workspace.Map.Ponds:FindFirstChild(pond.Name)
	return model ~= nil and button:IsDescendantOf(model)
end

local function isTooExpensive(button: Instance): boolean
	local price = button:GetAttribute("Price") :: number?
	local money = player:GetAttribute("Doubloons") :: number? or 0
	return isMine(button) and price ~= nil and money < price
end

local function refresh(button: any)
	UiStyle.paint(button, if isTooExpensive(button) then "Gray" else "Green")
end

local function refreshAll()
	for _, button in CollectionService:GetTagged(TAG) do
		if button:IsDescendantOf(workspace) then
			refresh(button)
		end
	end
end

local function watch(button: Instance)
	if not button:IsA("GuiButton") or not button:IsDescendantOf(workspace) then
		return
	end
	-- Its children can stream in a moment later.
	button:WaitForChild("Shadow")
	button:WaitForChild("Face"):WaitForChild("Money"):WaitForChild("Amount"):WaitForChild("Stroke")
	button:GetAttributeChangedSignal("Price"):Connect(function()
		refresh(button)
	end)
	button.Activated:Connect(function()
		if isBuying or not isMine(button) then
			return
		elseif isTooExpensive(button) then
			UiStyle.refuse(button)
			return
		end
		isBuying = true
		pcall(function()
			buyRemote:InvokeServer(button:GetAttribute("Upgrade"))
		end)
		isBuying = false
	end)
	refresh(button)
end

CollectionService:GetInstanceAddedSignal(TAG):Connect(watch)
for _, button in CollectionService:GetTagged(TAG) do
	task.spawn(watch, button)
end
player:GetAttributeChangedSignal("Doubloons"):Connect(refreshAll)
for _, pond in ponds:GetChildren() do
	pond:GetAttributeChangedSignal("OwnerId"):Connect(refreshAll)
end

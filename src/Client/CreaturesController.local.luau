--!strict
-- The My Creatures panel: what's in the player's pond, to pick up or swap for the best.
-- The tab on its edge slides it in and out.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterGui = game:GetService("StarterGui")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CoinText = require(Shared:WaitForChild("CoinText"))
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local FishTraits = require(Shared:WaitForChild("FishTraits"))
local ItemPicture = require(script.Parent:WaitForChild("ItemPicture"))
local MyPond = require(script.Parent:WaitForChild("MyPond"))

local settings = GameConfig.Creatures
local player = Players.LocalPlayer
local ponds = ReplicatedStorage:WaitForChild("Ponds")
local pickUpRemote = ReplicatedStorage:WaitForChild("PickUpFish") :: RemoteFunction
local equipBestRemote = ReplicatedStorage:WaitForChild("EquipBest") :: RemoteFunction

local gui = player:WaitForChild("PlayerGui"):WaitForChild("CreaturesGui") :: any
local panel = gui:WaitForChild("Panel")
local list = panel:WaitForChild("List")
local cardTemplate = gui:WaitForChild("CardTemplate")

local cards: { [Instance]: any } = {}
local isOpen = false
local isAsking = false
local openPosition = panel.Position

-- One request at a time, so a double tap doesn't count twice.
local function ask(remote: RemoteFunction, ...: any)
	if isAsking then
		return
	end
	isAsking = true
	pcall(remote.InvokeServer, remote, ...)
	isAsking = false
end

-- The list ------------------------------------------------------------------

local function makeCard(creature: Instance): any
	local fishId, size, mutation = FishTraits.of(creature)
	local mutationColor = FishTraits.mutationColor(mutation)
	local fish = GameConfig.Fish[fishId]
	local rarityColor = GameConfig.RarityColors[fish.Rarity]

	local card = cardTemplate:Clone()
	card.Name = creature.Name
	card.Square.BackgroundColor3 = rarityColor
	ItemPicture.set(card.Square.Picture, fishId, mutation)
	-- Size and mutation only show when they're special.
	card.Info.Mutation.Text = mutation
	card.Info.Mutation.Visible = mutationColor ~= nil
	if mutationColor then
		card.Info.Mutation.TextColor3 = mutationColor
	end
	card.Info.CreatureName.Text = fish.Name
	card.Info.CreatureName.TextColor3 = rarityColor
	card.Info.Details.Text = FishTraits.details(fishId, size)
	CoinText.setRow(card.Info.Money, `{CoinText.format(FishTraits.incomeOf(creature))}/s`)
	card.PickUp.Activated:Connect(function()
		ask(pickUpRemote, creature.Name)
	end)
	card.Visible = true
	card.Parent = list
	return card
end

local function refresh()
	local pond = MyPond.get()
	local creatures = if pond then pond:GetChildren() else {}
	for creature, card in cards do
		if creature.Parent ~= pond then
			card:Destroy()
			cards[creature] = nil
		end
	end
	-- Best first.
	table.sort(creatures, function(a, b)
		local incomeA = FishTraits.incomeOf(a)
		local incomeB = FishTraits.incomeOf(b)
		return if incomeA == incomeB then a.Name < b.Name else incomeA > incomeB
	end)
	for index, creature in creatures do
		local card = cards[creature] or makeCard(creature)
		cards[creature] = card
		card.LayoutOrder = index
	end
	panel.Count.Text = if pond then MyPond.countText(pond) else ""
	panel.Empty.Text = if pond then "No creatures here yet" else "Waiting for a free pond"
	panel.Empty.Visible = #creatures == 0
end

-- Equip best moves many creatures at once, so refresh once at the end.
local refreshQueued = false
local function queueRefresh()
	if not refreshQueued then
		refreshQueued = true
		task.defer(function()
			refreshQueued = false
			refresh()
		end)
	end
end

-- Opening and closing -------------------------------------------------------

-- On small screens there's no room for this and the backpack.
local function isNarrow(): boolean
	return gui.AbsoluteSize.X < settings.NarrowScreenWidth
end

local function slide(time: number)
	local target = if isOpen
		then openPosition
		else UDim2.new(1, panel.Size.X.Offset * panel.Scale.Scale + settings.HiddenGap, openPosition.Y.Scale, 0)
	TweenService:Create(panel, TweenInfo.new(time, Enum.EasingStyle.Quad), { Position = target }):Play()
end

local function setOpen(open: boolean)
	if open == isOpen then
		return
	end
	isOpen = open
	panel.Tab.Arrow.Text = if open then ">" else "<"
	slide(settings.SlideTime)
	-- Roblox's player list is in the same corner.
	pcall(function()
		StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.PlayerList, not open)
	end)
	if open and isNarrow() then
		player:SetAttribute("BackpackOpen", false)
		player:SetAttribute("OpenShop", "")
	end
end

local function resize()
	local height = gui.AbsoluteSize.Y
	local isTouch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	local minScale = if isTouch then settings.MinTouchScale else settings.MinScale
	local scale = math.clamp(height / settings.FullSizeScreenHeight, minScale, 1)
	panel.Scale.Scale = scale
	local room = (height - settings.ScreenMargin * 2) / scale
	panel.Size = UDim2.fromOffset(panel.Size.X.Offset, math.min(settings.MaxHeight, room))
	slide(0)
end

panel.Tab.Activated:Connect(function()
	setOpen(not isOpen)
end)
panel.EquipBest.Activated:Connect(function()
	ask(equipBestRemote)
end)
player:GetAttributeChangedSignal("BackpackOpen"):Connect(function()
	if player:GetAttribute("BackpackOpen") and isNarrow() then
		setOpen(false)
	end
end)
player:GetAttributeChangedSignal("OpenShop"):Connect(function()
	if player:GetAttribute("OpenShop") ~= "" and isNarrow() then
		setOpen(false)
	end
end)
player:GetAttributeChangedSignal("InScene"):Connect(function()
	local inScene = player:GetAttribute("InScene") == true
	if inScene then
		setOpen(false)
	end
	gui.Enabled = not inScene
end)
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(resize)
UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(resize)

for _, pond in ponds:GetChildren() do
	pond.ChildAdded:Connect(queueRefresh)
	pond.ChildRemoved:Connect(queueRefresh)
	pond:GetAttributeChangedSignal("OwnerId"):Connect(queueRefresh)
	pond:GetAttributeChangedSignal("FishLimit"):Connect(queueRefresh)
end

panel.Tab.Arrow.Text = "<"
resize()
refresh()
gui.Enabled = player:GetAttribute("InScene") ~= true -- off in Studio, so it never shows before it is ready

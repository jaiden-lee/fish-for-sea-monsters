--!strict
-- The sell shop and the rod shop. Stepping into a shop's Zone opens its panel, and leaving
-- closes it. After closing it with the X, it stays closed until the player steps out.
--
-- The OpenShop attribute on the player, only on this client, is the name of the open shop,
-- or "". Other menus set it to "" to close the shop.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CoinText = require(Shared:WaitForChild("CoinText"))
local FishingMath = require(Shared:WaitForChild("FishingMath"))
local FishTraits = require(Shared:WaitForChild("FishTraits"))
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local Luck = require(Shared:WaitForChild("Luck"))
local Palette = require(Shared:WaitForChild("Palette"))
local ItemPicture = require(script.Parent:WaitForChild("ItemPicture"))

local settings = GameConfig.Shops
local player = Players.LocalPlayer
local inventory = player:WaitForChild("Inventory")
local ownedRods = player:WaitForChild("OwnedRods") -- the server makes it when the save is loaded
local shops = Workspace:WaitForChild("Map"):WaitForChild("Shops")

local sellRemote = ReplicatedStorage:WaitForChild("SellFish") :: RemoteFunction
local sellAllRemote = ReplicatedStorage:WaitForChild("SellAllFish") :: RemoteFunction
local buyRodRemote = ReplicatedStorage:WaitForChild("BuyRod") :: RemoteFunction
local equipRodRemote = ReplicatedStorage:WaitForChild("EquipRod") :: RemoteFunction

local playerGui = player:WaitForChild("PlayerGui")
local sellGui = playerGui:WaitForChild("SellGui") :: any
local rodGui = playerGui:WaitForChild("RodShopGui") :: any
local sellPanel = sellGui:WaitForChild("Panel")
local rodPanel = rodGui:WaitForChild("Panel")

local isAsking = false

-- One request at a time, so a double tap doesn't count twice.
local function ask(remote: RemoteFunction, ...: any)
	if isAsking then
		return
	end
	isAsking = true
	pcall(remote.InvokeServer, remote, ...)
	isAsking = false
end

local function setButton(button: any, text: string, color: Color3, textColor: Color3)
	button.BackgroundColor3 = color
	button.Label.Text = text
	button.Label.TextColor3 = textColor
	button.Label.Stroke.Enabled = textColor ~= Palette.Ink
end

-- Sell shop -----------------------------------------------------------------

local fishCards: { [Instance]: any } = {}

local function makeFishCard(fish: Instance): any
	local fishId, size, mutation = FishTraits.of(fish)
	local mutationColor = FishTraits.mutationColor(mutation)
	local info = GameConfig.Fish[fishId]
	local rarityColor = GameConfig.RarityColors[info.Rarity]

	local card = sellGui.CardTemplate:Clone()
	card.Name = fish.Name
	card.Square.BackgroundColor3 = rarityColor
	ItemPicture.set(card.Square.Picture, fishId, mutation)
	card.Info.Mutation.Text = mutation
	card.Info.Mutation.Visible = mutationColor ~= nil
	if mutationColor then
		card.Info.Mutation.TextColor3 = mutationColor
	end
	card.Info.CreatureName.Text = info.Name
	card.Info.CreatureName.TextColor3 = rarityColor
	card.Info.Details.Text = FishTraits.details(fishId, size)
	CoinText.setRow(card.Info.Money, `{CoinText.format(FishTraits.incomeOf(fish))}/s`)
	CoinText.setRow(card.Price, CoinText.format(FishTraits.sellPriceOf(fish)))
	card.Sell.Activated:Connect(function()
		ask(sellRemote, fish.Name)
	end)
	card.Visible = true
	card.Parent = sellPanel.List
	return card
end

local function refreshSell()
	for fish, card in fishCards do
		if fish.Parent ~= inventory then
			card:Destroy()
			fishCards[fish] = nil
		end
	end

	-- Most valuable first.
	local fishes = inventory:GetChildren()
	table.sort(fishes, function(a, b)
		local priceA, priceB = FishTraits.sellPriceOf(a), FishTraits.sellPriceOf(b)
		return if priceA == priceB then a.Name < b.Name else priceA > priceB
	end)
	local held = inventory:GetAttribute("Held")
	local value, count = 0, 0
	for index, fish in fishes do
		local card = fishCards[fish] or makeFishCard(fish)
		fishCards[fish] = card
		card.LayoutOrder = index
		if fish.Name == held then
			setButton(card.Sell, "In hand", Palette.Muted, Palette.Pearl)
		else
			setButton(card.Sell, "Sell", Palette.Player.Red, Palette.Pearl)
			value += FishTraits.sellPriceOf(fish)
			count += 1
		end
	end
	CoinText.setRow(sellPanel.Value.Money, CoinText.format(value))
	setButton(sellPanel.Value.SellAll, `Sell all ({count})`, if count > 0 then Palette.Player.Green else Palette.Muted, Palette.Pearl)
	sellPanel.Count.Text = tostring(#fishes)
	sellPanel.Empty.Visible = #fishes == 0
end

sellPanel.Value.SellAll.Activated:Connect(function()
	ask(sellAllRemote)
end)

-- Rod shop ------------------------------------------------------------------

local rodCards: { [string]: any } = {}

local function refreshRods()
	local doubloons = player:GetAttribute("Doubloons") :: number? or 0
	local equipped = player:GetAttribute("EquippedRod")
	for rodId, card in rodCards do
		local price = GameConfig.Rods[rodId].Price
		local isEquipped = rodId == equipped
		local isForSale = not isEquipped and not ownedRods:GetAttribute(rodId)
		card.Border.Color = if isEquipped then Palette.Pearl else Palette.Ink
		card.Buy.Label.Visible = not isForSale
		card.Buy.Money.Visible = isForSale
		if isForSale then
			local canAfford = doubloons >= price
			card.Buy.BackgroundColor3 = if canAfford then Palette.Butter else Palette.Muted
			card.Buy.Money.Amount.TextColor3 = if canAfford then Palette.Ink else Palette.Pearl
			card.Buy.Money.Amount.Stroke.Enabled = not canAfford
		elseif isEquipped then
			setButton(card.Buy, "Equipped", Palette.Player.Blue, Palette.Pearl)
		else
			setButton(card.Buy, "Equip", Palette.Pearl, Palette.Ink)
		end
	end
end

local function makeRodCard(rodId: string, rod: GameConfig.Rod)
	local region = GameConfig.Regions[Luck.bestRegion(rodId)]
	local card = rodGui.CardTemplate:Clone()
	card.Name = rodId
	card.LayoutOrder = rod.Price
	card.BackgroundColor3 = GameConfig.RarityColors[rod.Rarity]
	card.RodName.Text = rod.Name
	card.Rarity.Text = rod.Rarity
	ItemPicture.set(card.Picture, ItemPicture.ROD)
	card.BestFor.BackgroundColor3 = region.Water
	card.BestFor.Label.Text = `Best for {region.Name}`
	for index, kind in rod.Dice do
		local die = rodGui.DieTemplate:Clone()
		die.LayoutOrder = index
		die.BackgroundColor3 = Palette.Dice[kind]
		die.Visible = true
		die.Parent = card.Dice
	end
	CoinText.setRow(card.Buy.Money, CoinText.format(rod.Price))
	card.Buy.Activated:Connect(function()
		if ownedRods:GetAttribute(rodId) then
			ask(equipRodRemote, rodId)
		else
			ask(buyRodRemote, rodId)
		end
	end)
	card.Visible = true
	card.Parent = rodPanel.List
	rodCards[rodId] = card
end

for rodId, rod in GameConfig.Rods do
	makeRodCard(rodId, rod)
end

-- Opening and closing -------------------------------------------------------

type Shop = { Gui: any, Refresh: () -> () }

-- The names are the models in Workspace.Map.Shops.
local SHOPS: { [string]: Shop } = {
	SellShop = { Gui = sellGui, Refresh = refreshSell },
	RodShop = { Gui = rodGui, Refresh = refreshRods },
}

-- Many things can change at once, so refresh once at the end.
local refreshQueued = false
local function queueRefresh()
	if refreshQueued or player:GetAttribute("OpenShop") == "" then
		return
	end
	refreshQueued = true
	task.defer(function()
		refreshQueued = false
		local shop = SHOPS[player:GetAttribute("OpenShop") :: string]
		if shop then
			shop.Refresh()
		end
	end)
end

local function resize(gui: any)
	local room = gui.AbsoluteSize - Vector2.one * settings.ScreenMargin * 2
	local size = gui.Panel.Size
	gui.Panel.Scale.Scale = math.min(room.X / size.X.Offset, room.Y / size.Y.Offset, settings.MaxScale)
end

-- The shop the player stands in, or "".
local function shopHere(): string
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not root or not root:IsA("BasePart") or not humanoid or humanoid.Health <= 0 then
		return ""
	end
	for name in SHOPS do
		local model = shops:FindFirstChild(name)
		local zone = model and model:FindFirstChild("Zone")
		if zone and zone:IsA("BasePart") and FishingMath.isInZone(zone, root.Position, 0) then
			return name
		end
	end
	return ""
end

player:SetAttribute("OpenShop", "")
player:GetAttributeChangedSignal("OpenShop"):Connect(function()
	local open = player:GetAttribute("OpenShop")
	for name, shop in SHOPS do
		if name == open then
			shop.Refresh()
		end
		shop.Gui.Enabled = name == open
	end
	if open ~= "" then
		player:SetAttribute("BackpackOpen", false)
	end
end)

local function close()
	player:SetAttribute("OpenShop", "")
end

for _, shop in SHOPS do
	shop.Gui.Enabled = false
	-- TouchArea covers the X and is bigger, so it's easy to tap on a phone.
	shop.Gui.Panel.Header.Close.TouchArea.Activated:Connect(close)
	shop.Gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
		resize(shop.Gui)
	end)
	resize(shop.Gui)
end
player:GetAttributeChangedSignal("BackpackOpen"):Connect(function()
	if player:GetAttribute("BackpackOpen") then
		close()
	end
end)

inventory.ChildAdded:Connect(queueRefresh)
inventory.ChildRemoved:Connect(queueRefresh)
inventory:GetAttributeChangedSignal("Held"):Connect(queueRefresh)
ownedRods.AttributeChanged:Connect(queueRefresh)
player:GetAttributeChangedSignal("EquippedRod"):Connect(queueRefresh)
player:GetAttributeChangedSignal("Doubloons"):Connect(function()
	if player:GetAttribute("OpenShop") == "RodShop" then
		queueRefresh()
	end
end)

local lastShop = ""
RunService.Heartbeat:Connect(function()
	-- Only changes when walking in or out, so a shop closed with the X stays closed.
	local here = shopHere()
	if here ~= lastShop then
		lastShop = here
		player:SetAttribute("OpenShop", here)
	end
end)

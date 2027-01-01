--!strict
-- The sell shop and the rod shop. Stepping into a shop's Zone opens its panel, and leaving
-- closes it. After closing it with the X, it stays closed until the player steps out.
--
-- The OpenShop attribute on the player, only on this client, is the name of the open shop,
-- or "". Other menus set it to "" to close the shop. ShowRod is the rod its list scrolls to when it opens.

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
local FishCard = require(script.Parent:WaitForChild("FishCard"))
local ItemPicture = require(script.Parent:WaitForChild("ItemPicture"))
local TutorialGuide = require(script.Parent:WaitForChild("TutorialGuide"))
local UiStyle = require(script.Parent:WaitForChild("UiStyle"))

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

-- Asks to sell, and lets coins fly out of the button. They start right away, because the
-- button is gone once the fish is sold.
local function sell(button: any, coins: number, remote: RemoteFunction, ...: any)
	if not isAsking then
		UiStyle.flyCoins(button, coins)
	end
	ask(remote, ...)
end

-- Sell shop -----------------------------------------------------------------

local fishCards: { [Instance]: any } = {}
local canSellAll = false

-- The lucky fish of the tutorial can't be sold, and nothing can until the tutorial is over.
local function mustKeep(fish: Instance): boolean
	return fish:GetAttribute("Keep") == true or TutorialGuide.isActive()
end

local function makeFishCard(fish: Instance): any
	local card = FishCard.new(sellGui.CardTemplate, fish, sellPanel.List)
	CoinText.setRow(card.Price, CoinText.format(FishTraits.sellPriceOf(fish)))
	card.Sell.Activated:Connect(function()
		if fish.Name == inventory:GetAttribute("Held") or mustKeep(fish) then
			UiStyle.refuse(card.Sell)
		else
			sell(card.Sell, 5, sellRemote, fish.Name)
		end
	end)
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
		if mustKeep(fish) then
			UiStyle.setButton(card.Sell, "Keep it", "Gray")
		elseif fish.Name == held then
			UiStyle.setButton(card.Sell, "In hand", "Gray")
		else
			UiStyle.setButton(card.Sell, "Sell", "Red")
			value += FishTraits.sellPriceOf(fish)
			count += 1
		end
	end
	CoinText.setRow(sellPanel.Value.Money, CoinText.format(value))
	UiStyle.setButton(sellPanel.Value.SellAll, `Sell all ({count})`, if count > 0 then "Red" else "Gray")
	canSellAll = count > 0
	sellPanel.Count.Text = tostring(#fishes)
	sellPanel.Empty.Visible = #fishes == 0
end

sellPanel.Value.SellAll.Activated:Connect(function()
	if canSellAll then
		sell(sellPanel.Value.SellAll, 12, sellAllRemote)
	else
		UiStyle.refuse(sellPanel.Value.SellAll)
	end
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
		card.EquippedOutline.Enabled = isEquipped
		card.Buy.Face.Label.Visible = not isForSale
		card.Buy.Face.Money.Visible = isForSale
		if isForSale then
			UiStyle.paint(card.Buy, if doubloons >= price then "Green" else "Gray")
		elseif isEquipped then
			UiStyle.setButton(card.Buy, "Equipped", "Wood")
		else
			UiStyle.setButton(card.Buy, "Equip", "Green")
		end
	end
end

local function makeRodCard(rodId: string, rod: GameConfig.Rod, order: number)
	local region = GameConfig.Regions[Luck.bestRegion(rodId)]
	local card = rodGui.CardTemplate:Clone()
	card.Name = rodId
	card.LayoutOrder = order
	UiStyle.fill(card, Palette.Ui.Rarity[rod.Rarity])
	card.RodName.Text = rod.Name
	card.Rarity.Text = rod.Rarity
	ItemPicture.set(card.Picture, ItemPicture.ROD, rodId)
	card.BestFor.Label.Text = `Best for {region.Name}`
	-- Up to six dice have to fit next to each other. Its square shape keeps a die from getting wider than high.
	local gap = card.Dice.UIListLayout.Padding.Scale
	local dieWidth = (1 - gap * (#rod.Dice - 1)) / #rod.Dice
	for index, kind in rod.Dice do
		local die = rodGui.DieTemplate:Clone()
		die.LayoutOrder = index
		die.Size = UDim2.fromScale(dieWidth, die.Size.Y.Scale)
		UiStyle.setIcon(die, `Die{kind}`)
		die.Visible = true
		die.Parent = card.Dice
	end
	CoinText.setRow(card.Buy.Face.Money, CoinText.format(rod.Price))
	card.Buy.Activated:Connect(function()
		if ownedRods:GetAttribute(rodId) then
			ask(equipRodRemote, rodId)
		elseif (player:GetAttribute("Doubloons") :: number? or 0) < rod.Price then
			UiStyle.refuse(card.Buy)
		else
			ask(buyRodRemote, rodId)
			if ownedRods:GetAttribute(rodId) then
				UiStyle.burst(card.Picture, "Sparkle", Palette.Ui.Fills.Gold.Color, 14)
			end
		end
	end)
	card.Visible = true
	card.Parent = rodPanel.List
	rodCards[rodId] = card
end

-- Cheapest first. The price itself can't be the LayoutOrder, which ends at about 2 billion.
local rodIds: { string } = {}
for rodId in GameConfig.Rods do
	table.insert(rodIds, rodId)
end
table.sort(rodIds, function(a, b)
	return GameConfig.Rods[a].Price < GameConfig.Rods[b].Price
end)
for order, rodId in rodIds do
	makeRodCard(rodId, GameConfig.Rods[rodId], order)
end

-- Puts the rod that a message was about in the middle of the list.
local function scrollToWanted()
	local card = rodCards[player:GetAttribute("ShowRod") :: string? or ""]
	player:SetAttribute("ShowRod", nil)
	if not card then
		return
	end
	task.wait(0.4) -- the panel pops open, and UiEffects measures the list
	local list = rodPanel.List
	local middle = card.AbsolutePosition.X + card.AbsoluteSize.X / 2 - list.AbsolutePosition.X
	list.CanvasPosition += Vector2.new(middle - list.AbsoluteWindowSize.X / 2, 0)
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
		UiStyle.setOpen(shop.Gui, name == open)
	end
	if open ~= "" then
		player:SetAttribute("BackpackOpen", false)
	end
	if open == "RodShop" then
		task.spawn(scrollToWanted)
	end
end)

local function close()
	player:SetAttribute("OpenShop", "")
end

for _, shop in SHOPS do
	shop.Gui.Panel.Header.Close.Activated:Connect(close)
	shop.Gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
		UiStyle.fit(shop.Gui)
	end)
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
player:GetAttributeChangedSignal("TutorialStep"):Connect(queueRefresh)
player:GetAttributeChangedSignal("Doubloons"):Connect(function()
	if player:GetAttribute("OpenShop") == "RodShop" then
		queueRefresh()
	end
end)

local lastShop = ""
RunService.Heartbeat:Connect(function()
	-- Only changes when walking in or out, so a shop closed with the X stays closed.
	-- The Welcome Back message comes first.
	local here = if player:GetAttribute("InWelcome") then "" else shopHere()
	if here ~= lastShop then
		lastShop = here
		player:SetAttribute("OpenShop", here)
	end
end)

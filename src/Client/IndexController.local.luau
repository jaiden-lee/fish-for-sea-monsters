--!strict
-- The Creature Index: every fish in the game, by region. Ones the player hasn't caught
-- are black shapes named "???". It never shows size or mutation, only the kind of fish.
-- The Index button on the left of the screen opens and closes it.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local FishTraits = require(Shared:WaitForChild("FishTraits"))
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local Palette = require(Shared:WaitForChild("Palette"))
local ItemPicture = require(script.Parent:WaitForChild("ItemPicture"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local UiStyle = require(script.Parent:WaitForChild("UiStyle"))

local settings = GameConfig.Index
-- A region's section, in design pixels.
local SECTION_WIDTH = 660
local CARDS_PER_ROW = 4
local CARD_SIZE = Vector2.new(118, 128)
local CARD_GAP = 12
local BAR_HEIGHT = 28
local ANY_DEPTH = "Any depth" -- the last section, for fish without a region

local player = Players.LocalPlayer
-- PlayerData on the server sets an attribute here for every kind of fish they ever caught.
local discovered = player:WaitForChild("Discovered")

local playerGui = player:WaitForChild("PlayerGui")
local gui = playerGui:WaitForChild("IndexGui") :: any
local panel = gui:WaitForChild("Panel")
local list = panel:WaitForChild("List")
local selected = panel:WaitForChild("Selected")
local regionTemplate = gui:WaitForChild("RegionTemplate")
local cardTemplate = gui:WaitForChild("CardTemplate")
local openButton = (playerGui:WaitForChild("MenuGui") :: any):WaitForChild("Root"):WaitForChild("IndexButton")

type Section = { Frame: any, FishIds: { string } }

local sections: { Section } = {}
local cards: { [string]: any } = {}
local selectedId: string? = nil

-- square is a card's face or the big picture's frame, and its color shows the rarity.
local function showFish(square: any, nameLabel: any, rarityLabel: any, fishId: string)
	local fish = GameConfig.Fish[fishId]
	local isFound = discovered:GetAttribute(fishId) == true
	ItemPicture.set(square.Picture, fishId)
	square.Picture.ImageColor3 = if isFound then Color3.new(1, 1, 1) else Color3.new(0, 0, 0)
	nameLabel.Text = if isFound then fish.Name else "???"
	UiStyle.fill(square, if settings.ShowRarity then Palette.Ui.Rarity[fish.Rarity] else Palette.Ui.Fills.Gray)
	rarityLabel.Text = fish.Rarity
	rarityLabel.Visible = settings.ShowRarity
end

local function setBar(bar: any, count: number, total: number, text: string)
	bar.Level.Size = UDim2.fromScale(count / math.max(total, 1), 1)
	bar.Level.Visible = count > 0
	bar.Amount.Text = text
end

local function refresh()
	local allFound, allTotal = 0, 0
	for _, section in sections do
		local found, total = 0, #section.FishIds
		for _, fishId in section.FishIds do
			local card = cards[fishId]
			showFish(card.Face, card.Face.CreatureName, card.Face.Rarity, fishId)
			card.Face.SelectedOutline.Enabled = fishId == selectedId
			if discovered:GetAttribute(fishId) then
				found += 1
			end
		end
		setBar(section.Frame.Progress, found, total, `{found}/{total}`)
		section.Frame.Tile.Percent.Text = `{math.floor(found / total * 100)}%`
		allFound += found
		allTotal += total
	end
	setBar(panel.Total, allFound, allTotal, `Found: {allFound}/{allTotal}`)
	if selectedId then
		showFish(selected.Square, selected.CreatureName, selected.Rarity, selectedId)
		local fish = GameConfig.Fish[selectedId]
		selected.Rarity.TextColor3 = GameConfig.RarityColors[fish.Rarity]
		selected.Region.Label.Text = if fish.Region then GameConfig.Regions[fish.Region].Name else ANY_DEPTH
	end
end

-- Makes a region as tall as its rows of cards and the bar below them need.
local function setRows(frame: any, rows: number)
	local cardsWidth = frame.Cards.Size.X.Scale * SECTION_WIDTH
	local cardsHeight = rows * (CARD_SIZE.Y + CARD_GAP) - CARD_GAP
	local height = cardsHeight + CARD_GAP + BAR_HEIGHT
	frame.Shape.AspectRatio = SECTION_WIDTH / height
	frame.Cards.Size = UDim2.fromScale(frame.Cards.Size.X.Scale, cardsHeight / height)
	frame.Cards.Position = UDim2.fromScale(frame.Cards.Position.X.Scale, cardsHeight / height / 2)
	frame.Cards.Grid.CellSize = UDim2.fromScale(CARD_SIZE.X / cardsWidth, CARD_SIZE.Y / cardsHeight)
	frame.Cards.Grid.CellPadding = UDim2.fromScale(CARD_GAP / cardsWidth, CARD_GAP / cardsHeight)
	frame.Progress.Size = UDim2.fromScale(frame.Progress.Size.X.Scale, BAR_HEIGHT / height)
	frame.Progress.Position = UDim2.fromScale(frame.Progress.Position.X.Scale, 1 - BAR_HEIGHT / height / 2)
end

-- Built the first time it opens, because every picture is a small 3D view.
local function build()
	for index = 1, #GameConfig.Regions + 1 do
		local region = GameConfig.Regions[index]
		local fishIds = {}
		for fishId, fish in GameConfig.Fish do
			if (fish.Region or #GameConfig.Regions + 1) == index then
				table.insert(fishIds, fishId)
			end
		end
		if #fishIds == 0 then
			continue
		end
		table.sort(fishIds, function(a, b)
			local incomeA, incomeB = FishTraits.baseIncome(a), FishTraits.baseIncome(b)
			return if incomeA == incomeB then a < b else incomeA < incomeB
		end)

		local frame = regionTemplate:Clone()
		frame.Name = `Region{index}`
		frame.LayoutOrder = index
		setRows(frame, math.ceil(#fishIds / CARDS_PER_ROW))
		frame.Tile.RegionName.Text = if region then region.Name else ANY_DEPTH
		frame.Visible = true
		for order, fishId in fishIds do
			local card = cardTemplate:Clone()
			card.Name = fishId
			card.LayoutOrder = order
			card.Visible = true
			card.Parent = frame.Cards
			card.Activated:Connect(function()
				Sfx.play("Click")
				selectedId = fishId
				refresh()
				UiStyle.pop(selected.Square.Picture, 0.7)
			end)
			cards[fishId] = card
			selectedId = selectedId or fishId
		end
		frame.Parent = list
		table.insert(sections, { Frame = frame, FishIds = fishIds })
	end
end

local function setOpen(open: boolean)
	if open then
		if #sections == 0 then
			build()
		end
		refresh()
		openButton.NewBadge.Visible = false
		player:SetAttribute("BackpackOpen", false)
		player:SetAttribute("OpenShop", "")
	end
	UiStyle.setOpen(gui, open)
	player:SetAttribute("IndexOpen", open) -- the region panel closes, and My Creatures on small screens
end

openButton.Activated:Connect(function()
	setOpen(not UiStyle.isOpen(gui))
end)
panel.Header.Close.Activated:Connect(function()
	setOpen(false)
end)
player:GetAttributeChangedSignal("BackpackOpen"):Connect(function()
	if player:GetAttribute("BackpackOpen") then
		setOpen(false)
	end
end)
player:GetAttributeChangedSignal("OpenShop"):Connect(function()
	if player:GetAttribute("OpenShop") ~= "" then
		setOpen(false)
	end
end)
-- My Creatures needs the room on small screens.
player:GetAttributeChangedSignal("IndexOpen"):Connect(function()
	if not player:GetAttribute("IndexOpen") then
		setOpen(false)
	end
end)
player:GetAttributeChangedSignal("InScene"):Connect(function()
	local inScene = player:GetAttribute("InScene") == true
	if inScene then
		setOpen(false)
	end
end)
discovered.AttributeChanged:Connect(function()
	if UiStyle.isOpen(gui) then
		refresh()
	elseif player:GetAttribute("InScene") then
		-- A new catch, and not the save loading. The button only shows again after the catch.
		openButton.NewBadge.Visible = true
	end
end)
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
	UiStyle.fit(gui)
end)

--!strict
-- The Creature Index: every fish in the game, by region. Ones the player hasn't caught
-- are black shapes named "???". It never shows size or mutation, only the kind of fish.
-- The Index button on the left of the screen, above the depth, opens and closes it.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local Palette = require(Shared:WaitForChild("Palette"))
local ItemPicture = require(script.Parent:WaitForChild("ItemPicture"))

local settings = GameConfig.Index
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
local openButton = (playerGui:WaitForChild("StatsGui") :: any):WaitForChild("Root"):WaitForChild("IndexButton")

type Section = { Frame: any, FishIds: { string } }

local sections: { Section } = {}
local cards: { [string]: any } = {}
local selectedId: string? = nil

-- square is a card or the big picture's frame, and its color shows the rarity.
local function showFish(square: any, picture: any, nameLabel: any, rarityLabel: any, fishId: string)
	local fish = GameConfig.Fish[fishId]
	local isFound = discovered:GetAttribute(fishId) == true
	local rarityColor = GameConfig.RarityColors[fish.Rarity]
	ItemPicture.set(picture, fishId)
	picture.ImageColor3 = if isFound then Color3.new(1, 1, 1) else Color3.new(0, 0, 0)
	nameLabel.Text = if isFound then fish.Name else "???"
	square.BackgroundColor3 = if settings.ShowRarity then rarityColor else Palette.Muted
	rarityLabel.Text = fish.Rarity
	rarityLabel.Visible = settings.ShowRarity
end

local function setBar(bar: any, count: number, total: number, text: string)
	bar.Fill.Size = UDim2.fromScale(count / math.max(total, 1), 1)
	bar.Fill.Visible = count > 0
	bar.Amount.Text = text
end

local function refresh()
	local allFound, allTotal = 0, 0
	for _, section in sections do
		local found, total = 0, #section.FishIds
		for _, fishId in section.FishIds do
			local card = cards[fishId]
			showFish(card, card.Picture, card.CreatureName, card.Rarity, fishId)
			card.Border.Color = if fishId == selectedId then Palette.Pearl else Palette.Ink
			if discovered:GetAttribute(fishId) then
				found += 1
			end
		end
		setBar(section.Frame.Content.Progress, found, total, `{found}/{total}`)
		section.Frame.Tile.Percent.Text = `{math.floor(found / total * 100)}%`
		allFound += found
		allTotal += total
	end
	setBar(panel.Total, allFound, allTotal, `Found: {allFound}/{allTotal}`)
	if selectedId then
		showFish(selected.Square, selected.Square.Picture, selected.CreatureName, selected.Rarity, selectedId)
	end
end

-- Built the first time it opens, because every picture is a small 3D view.
local function build()
	local income = GameConfig.Income.ByRarity -- also puts the rarities in order
	for index, region in GameConfig.Regions do
		local fishIds = {}
		for fishId, fish in GameConfig.Fish do
			if fish.Region == index then
				table.insert(fishIds, fishId)
			end
		end
		if #fishIds == 0 then
			continue
		end
		table.sort(fishIds, function(a, b)
			local incomeA = income[GameConfig.Fish[a].Rarity]
			local incomeB = income[GameConfig.Fish[b].Rarity]
			return if incomeA == incomeB then a < b else incomeA < incomeB
		end)

		local frame = regionTemplate:Clone()
		frame.Name = `Region{index}`
		frame.LayoutOrder = index
		frame.Tile.BackgroundColor3 = region.Water
		frame.Tile.RegionName.Text = region.Name
		frame.Visible = true
		for order, fishId in fishIds do
			local card = cardTemplate:Clone()
			card.Name = fishId
			card.LayoutOrder = order
			card.Visible = true
			card.Parent = frame.Content.Cards
			card.Activated:Connect(function()
				selectedId = fishId
				refresh()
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
		player:SetAttribute("BackpackOpen", false)
		player:SetAttribute("OpenShop", "")
	end
	gui.Enabled = open
end

local function resize()
	local screen = gui.AbsoluteSize
	local room = screen - Vector2.one * settings.ScreenMargin * 2
	panel.Scale.Scale = math.min(room.X / panel.Size.X.Offset, room.Y / panel.Size.Y.Offset, 1)
end

openButton.Activated:Connect(function()
	setOpen(not gui.Enabled)
end)
-- TouchArea covers the X and is bigger, so it's easy to tap on a phone.
panel.Header.Close.TouchArea.Activated:Connect(function()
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
player:GetAttributeChangedSignal("InScene"):Connect(function()
	local inScene = player:GetAttribute("InScene") == true
	openButton.Visible = not inScene
	if inScene then
		setOpen(false)
	end
end)
discovered.AttributeChanged:Connect(function()
	if gui.Enabled then
		refresh()
	end
end)
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(resize)

openButton.Visible = player:GetAttribute("InScene") ~= true
resize()

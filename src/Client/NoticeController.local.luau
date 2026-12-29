--!strict
-- The message at the top when the player can afford a better rod, or their next training upgrade.
-- GET teleports them there. The shop and the sign do the selling.
--
-- A message comes once, when something becomes affordable. If they spend the money on something
-- else, it can come again later. It waits while they fish, train, have a big panel open or do the tutorial.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CoinText = require(Shared:WaitForChild("CoinText"))
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local Palette = require(Shared:WaitForChild("Palette"))
local ItemPicture = require(script.Parent:WaitForChild("ItemPicture"))
local MyPond = require(script.Parent:WaitForChild("MyPond"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local Travel = require(script.Parent:WaitForChild("Travel"))
local TutorialGuide = require(script.Parent:WaitForChild("TutorialGuide"))
local UiStyle = require(script.Parent:WaitForChild("UiStyle"))

local settings = GameConfig.Notices
local player = Players.LocalPlayer
local ownedRods = player:WaitForChild("OwnedRods") -- the server makes it when the save is loaded
local ponds = ReplicatedStorage:WaitForChild("Ponds")
local gui = player:WaitForChild("PlayerGui"):WaitForChild("NoticeGui") :: any
local panel = gui:WaitForChild("Panel")
local shownPosition = panel.Position
local hiddenPosition = UDim2.fromScale(shownPosition.X.Scale, -0.6)

type Kind = "Rod" | "Training"

local waiting: { [Kind]: boolean } = {}
local toldRodPrice = 0 -- of the best rod they were told about and can still afford
local couldTrain = false
local shown: Kind? = nil
local shownRod = ""
local timeLeft = 0
local nextAt = os.clock() + settings.FirstDelay

local function money(): number
	return player:GetAttribute("Doubloons") :: number? or 0
end

-- The best rod the player can afford, if it's better than every rod they own.
local function bestRod(): string?
	local best: string? = nil
	local bestPrice = 0
	for rodId, rod in GameConfig.Rods do
		if ownedRods:GetAttribute(rodId) then
			if rod.Price >= bestPrice then
				best, bestPrice = nil, rod.Price
			end
		elseif rod.Price <= money() and rod.Price > bestPrice then
			best, bestPrice = rodId, rod.Price
		end
	end
	return best
end

local function trainingPrice(): number?
	local pond = MyPond.get()
	return if pond then pond:GetAttribute("TrainingPrice") :: number? else nil
end

local function canTrain(): boolean
	local price = trainingPrice()
	return price ~= nil and price <= money()
end

local function isBusy(): boolean
	return player:GetAttribute("InScene") == true or UiStyle.isAnyOpen() or TutorialGuide.step() ~= ""
end

local function hide()
	if not shown then
		return
	end
	shown = nil
	nextAt = os.clock() + settings.Gap
	UiStyle.tween(panel, settings.SlideTime, Enum.EasingStyle.Quad, { Position = hiddenPosition }).Completed:Once(function()
		if not shown then
			gui.Enabled = false
		end
	end)
end

local function fill(kind: Kind, title: string, fill: string, name: string, price: number)
	UiStyle.fill(panel.Header, Palette.Ui.Fills[fill])
	panel.Header.Title.Text = title
	panel.ItemName.Text = name
	CoinText.setRow(panel.Money, CoinText.format(price))
	panel.Square.Icon.Visible = kind == "Training"
	panel.Square.Picture.Visible = kind == "Rod"
end

local function show(kind: Kind)
	waiting[kind] = nil
	if kind == "Rod" then
		local rodId = bestRod()
		if not rodId then
			return
		end
		local rod = GameConfig.Rods[rodId]
		shownRod = rodId
		fill(kind, "New rod!", "Green", rod.Name, rod.Price)
		UiStyle.fill(panel.Square, Palette.Ui.Rarity[rod.Rarity])
		ItemPicture.set(panel.Square.Picture, ItemPicture.ROD, rodId)
	else
		local pond = MyPond.get()
		local price = trainingPrice()
		if not pond or not price or not canTrain() then
			return
		end
		fill(kind, "Better training!", "Blue", `{pond:GetAttribute("TrainingOffer")} training`, price)
		UiStyle.fill(panel.Square, Palette.Ui.Fills.Blue)
	end
	shown = kind
	timeLeft = settings.ShowTime
	gui.Enabled = true
	panel.Position = hiddenPosition
	UiStyle.tween(
		panel,
		settings.SlideTime,
		if UiStyle.isCalm() then Enum.EasingStyle.Quad else Enum.EasingStyle.Back,
		{ Position = shownPosition }
	)
	Sfx.play("Notice")
end

-- Finds what just became affordable, and takes back what no longer is.
local function check()
	if player:GetAttribute("Doubloons") == nil then
		return -- the save is still loading
	end
	local rodId = bestRod()
	local price = if rodId then GameConfig.Rods[rodId].Price else 0
	if price > toldRodPrice then
		waiting.Rod = true
	elseif price == 0 then
		waiting.Rod = nil
	end
	toldRodPrice = price

	local trains = canTrain()
	if trains and not couldTrain then
		waiting.Training = true
	elseif not trains then
		waiting.Training = nil
	end
	couldTrain = trains

	if (shown == "Rod" and rodId ~= shownRod) or (shown == "Training" and not trains) then
		hide()
	end
end

panel.Get.Activated:Connect(function()
	local kind = shown
	if kind == "Rod" then
		player:SetAttribute("ShowRod", shownRod)
		if Travel.go(panel.Get, "RodShop") then
			-- Already set when they walked in, unless they closed the panel and never left.
			player:SetAttribute("OpenShop", "RodShop")
			hide()
		else
			player:SetAttribute("ShowRod", nil)
		end
	elseif kind == "Training" and Travel.go(panel.Get, "Training") then
		hide()
	end
end)
panel.Header.Close.Activated:Connect(hide)

local function resize()
	local design: Vector2 = panel:GetAttribute("Design")
	local screen = gui.AbsoluteSize
	local scale = math.clamp(screen.Y / settings.FullSizeScreenHeight, settings.MinScale, 1.4)
	UiStyle.size(panel, design.Y * math.min(scale, screen.X * 0.95 / design.X))
end

player:GetAttributeChangedSignal("Doubloons"):Connect(check)
ownedRods.AttributeChanged:Connect(check)
for _, pond in ponds:GetChildren() do
	pond:GetAttributeChangedSignal("OwnerId"):Connect(check)
	pond:GetAttributeChangedSignal("TrainingPrice"):Connect(check)
end
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(resize)

RunService.Heartbeat:Connect(function(dt)
	if shown then
		if isBusy() then
			-- Comes back afterwards, unless they are in the shop it was about.
			if shown == "Training" or player:GetAttribute("OpenShop") ~= "RodShop" then
				waiting[shown] = true
			end
			hide()
			return
		end
		timeLeft -= dt
		panel.Time.Level.Size = UDim2.fromScale(math.clamp(timeLeft / settings.ShowTime, 0, 1), 1)
		if timeLeft <= 0 then
			hide()
		end
	elseif os.clock() >= nextAt and not isBusy() then
		if waiting.Rod then
			show("Rod")
		elseif waiting.Training then
			show("Training")
		end
	elseif player:GetAttribute("OpenShop") == "RodShop" then
		waiting.Rod = nil -- they are looking at the rods already
	end
end)

resize()
check()

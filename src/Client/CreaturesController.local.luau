--!strict
-- The My Creatures panel: what's in the player's pond, to pick up or swap for the best.
-- The square button on its edge slides it in and out.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterGui = game:GetService("StarterGui")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local FishTraits = require(Shared:WaitForChild("FishTraits"))
local FishCard = require(script.Parent:WaitForChild("FishCard"))
local MyPond = require(script.Parent:WaitForChild("MyPond"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local UiStyle = require(script.Parent:WaitForChild("UiStyle"))

local settings = GameConfig.Creatures
-- The parts of the panel, in design pixels.
local TOP_HEIGHT = 98
local BOTTOM_HEIGHT = 80
local BUTTON_HEIGHT = 58
local TAB_HEIGHT = 92
local TAB_GAP = 24 -- between the button and the panel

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
local openX, closedX = 0, 0 -- where the middle of the panel is, in shares of the screen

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
	local card = FishCard.new(cardTemplate, creature, list)
	card.PickUp.Activated:Connect(function()
		ask(pickUpRemote, creature.Name)
	end)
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
	panel.Top.Count.Text = if pond then MyPond.countText(pond) else ""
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

-- On small screens there's no room for this and another panel.
local function isNarrow(): boolean
	return gui.AbsoluteSize.X < settings.NarrowScreenWidth
end

local function slide(time: number)
	local style = if isOpen and not UiStyle.isCalm() then Enum.EasingStyle.Back else Enum.EasingStyle.Quad
	UiStyle.tween(panel, time, style, { Position = UDim2.fromScale(if isOpen then openX else closedX, 0.5) })
end

local function setOpen(open: boolean)
	if open == isOpen then
		return
	end
	isOpen = open
	Sfx.play(if open then "Open" else "Close")
	panel.Tab.Face.Icon.Visible = not open
	panel.Tab.Face.CloseIcon.Visible = open
	slide(settings.SlideTime)
	-- Roblox's player list is in the same corner.
	pcall(function()
		StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.PlayerList, not open)
	end)
	if open and isNarrow() then
		player:SetAttribute("BackpackOpen", false)
		player:SetAttribute("OpenShop", "")
		player:SetAttribute("IndexOpen", false)
	end
end

-- The panel is shorter on small screens, so its list gets the height that's left.
local function resize()
	local screen = gui.AbsoluteSize
	local design: Vector2 = panel:GetAttribute("Design")
	local isTouch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	local minScale = if isTouch then settings.MinTouchScale else settings.MinScale
	local scale = math.clamp(screen.Y / settings.FullSizeScreenHeight, minScale, 1.4)
	local height = math.min(settings.MaxHeight, (screen.Y - settings.ScreenMargin * 2) / scale)
	panel.Size = UDim2.fromScale(design.X * scale / screen.X, height * scale / screen.Y)

	-- In design pixels, from the top.
	local function place(part: GuiObject, y: number, partHeight: number)
		part.Size = UDim2.fromScale(part.Size.X.Scale, partHeight / height)
		part.Position = UDim2.fromScale(part.Position.X.Scale, (y + partHeight / 2) / height)
	end
	place(panel.Top, 0, TOP_HEIGHT)
	place(panel.List, TOP_HEIGHT, height - TOP_HEIGHT - BOTTOM_HEIGHT)
	place(panel.EquipBest, height - BOTTOM_HEIGHT + 8, BUTTON_HEIGHT)
	place(panel.Empty, TOP_HEIGHT + 32, 24)
	-- The button is smaller than the panel on phones, like the other buttons around the screen, and in the middle of it.
	local tab = TAB_HEIGHT * UiStyle.hudScale() / scale
	panel.Tab.Size = UDim2.fromScale(tab / design.X, tab / height)
	panel.Tab.Position = UDim2.fromScale(-(TAB_GAP + tab / 2) / design.X, 0.5 + (UiStyle.middle(gui) - 0.5) * screen.Y / (height * scale))

	local half = panel.Size.X.Scale / 2
	openX = 1 - half - settings.ScreenMargin / screen.X
	closedX = 1 + half + settings.HiddenGap / screen.X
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
player:GetAttributeChangedSignal("IndexOpen"):Connect(function()
	if player:GetAttribute("IndexOpen") and isNarrow() then
		setOpen(false)
	end
end)
local function refreshVisible()
	if UiStyle.isExtraHidden() then
		setOpen(false)
	end
	gui.Enabled = not UiStyle.isExtraHidden()
end
player:GetAttributeChangedSignal("InScene"):Connect(refreshVisible)
player:GetAttributeChangedSignal("InWelcome"):Connect(refreshVisible)
player:GetAttributeChangedSignal("TutorialStep"):Connect(refreshVisible)
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(resize)
UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(resize)

for _, pond in ponds:GetChildren() do
	pond.ChildAdded:Connect(queueRefresh)
	pond.ChildRemoved:Connect(queueRefresh)
	pond:GetAttributeChangedSignal("OwnerId"):Connect(queueRefresh)
	pond:GetAttributeChangedSignal("FishLimit"):Connect(queueRefresh)
end

resize()
refresh()
refreshVisible() -- off in Studio, so it never shows before it is ready

--!strict
-- The hotbar, the backpack above it and the backpack button in the top bar.
-- The server decides where every item is. This only shows it and asks for moves.
--
-- Two attributes on the player, only on this client, connect it to other scripts:
--   BackpackOpen  set it to open or close the backpack
--   InScene       everything here hides while it's true

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterGui = game:GetService("StarterGui")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CoinText = require(Shared:WaitForChild("CoinText"))
local FishTraits = require(Shared:WaitForChild("FishTraits"))
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local Palette = require(Shared:WaitForChild("Palette"))
local ItemPicture = require(script.Parent:WaitForChild("ItemPicture"))
local UiStyle = require(script.Parent:WaitForChild("UiStyle"))

local ROD = ItemPicture.ROD
local SLOTS = GameConfig.Backpack.HotbarSlots
local settings = GameConfig.Backpack
local SLOT_SEE_THROUGH = 0.35
local GHOST_SIZE = 1.5 -- of a dragged fish, compared to a slot
local GHOST_TILT = -8 -- degrees

local player = Players.LocalPlayer
local inventory = player:WaitForChild("Inventory")
local moveRemote = ReplicatedStorage:WaitForChild("MoveItem") :: RemoteEvent
local holdRemote = ReplicatedStorage:WaitForChild("HoldItem") :: RemoteEvent

local playerGui = player:WaitForChild("PlayerGui")
local gui = playerGui:WaitForChild("BackpackGui") :: any
local root = gui:WaitForChild("Root")
local hotbar = root:WaitForChild("Hotbar")
local panel = root:WaitForChild("Panel")
local list = panel:WaitForChild("List")
local search = panel:WaitForChild("SearchBox"):WaitForChild("Search")
local slotTemplate = gui:WaitForChild("SlotTemplate")
local cardTemplate = gui:WaitForChild("CardTemplate")
local topbarGui = playerGui:WaitForChild("TopbarGui") :: any
local topbarButton = topbarGui:WaitForChild("BackpackButton")

local inputContext = ReplicatedStorage:WaitForChild("Inputs"):WaitForChild("BackpackContext") :: InputContext

local slots: { any } = {}
local cards: { [Instance]: any } = {}

type Press = {
	Input: InputObject,
	Start: Vector2,
	ItemId: string,
	Source: GuiObject,
	Ghost: any, -- the picture that follows the finger, once it's a drag
	MustWait: boolean, -- a finger on a list that scrolls has to rest before it drags
}
local press: Press? = nil

local function isOpen(): boolean
	return player:GetAttribute("BackpackOpen") == true
end

local function isInScene(): boolean
	return player:GetAttribute("InScene") == true
end

local function toggleBackpack()
	if not UiStyle.isHudHidden() then
		player:SetAttribute("BackpackOpen", not isOpen())
	end
end

-- Showing the inventory -----------------------------------------------------

local function itemInSlot(slot: number): Instance?
	for _, item in inventory:GetChildren() do
		if item:GetAttribute("Slot") == slot then
			return item
		end
	end
	return nil
end

local function itemIdInSlot(slot: number): string?
	if slot == 1 then
		return ROD
	end
	local item = itemInSlot(slot)
	return if item then item.Name else nil
end

local function toggleHold(itemId: string)
	holdRemote:FireServer(if inventory:GetAttribute("Held") == itemId then "" else itemId)
end

local startPress: (InputObject, string, GuiObject) -> ()

local function incomeText(item: Instance): string
	return `{CoinText.format(FishTraits.incomeOf(item))}/s`
end

-- word is a mutation or weather, or nil for nothing.
local function writeWord(label: any, word: string?)
	label.Text = if word then string.upper(word) else ""
	label.TextColor3 = if word then Palette.Mutation[word] else Palette.Ui.Text
end

local function makeCard(item: Instance): any
	local card = cardTemplate:Clone()
	local fishId, _, mutation, weather = FishTraits.of(item)
	local fish = GameConfig.Fish[fishId]
	card.Name = item.Name
	UiStyle.fill(card.Face, Palette.Ui.Rarity[fish.Rarity])
	local words = FishTraits.mutationWords(mutation, weather)
	writeWord(card.Face.Mutation, words[1])
	writeWord(card.Face.MutationBelow, words[2])
	card.Face.FishName.Text = fish.Name
	CoinText.setRow(card.Face.Money, incomeText(item))
	-- What the search box looks through.
	card:SetAttribute("Words", string.lower(`{table.concat(words, " ")} {fish.Name}`))
	ItemPicture.set(card.Face.Picture, fishId, mutation)
	card.InputBegan:Connect(function(input)
		startPress(input, item.Name, card)
	end)
	card.Parent = list
	return card
end

-- The income at the top of a slot, and its mutation and weather at the bottom, one per line.
local function writeSlot(face: any, item: Instance?)
	local words = {}
	if item then
		local _, _, mutation, weather = FishTraits.of(item)
		words = FishTraits.mutationWords(mutation, weather)
	end
	face.Income.Text = if item then incomeText(item) else ""
	-- With only one word it goes on the lowest line.
	writeWord(face.Mutation, words[#words])
	writeWord(face.MutationAbove, if #words > 1 then words[1] else nil)
end

local function refresh()
	local held = inventory:GetAttribute("Held")

	for index, slot in slots do
		local itemId = itemIdInSlot(index)
		local item = if index > 1 then itemInSlot(index) else nil
		writeSlot(slot.Face, item)
		if item then
			local fishId, _, mutation = FishTraits.of(item)
			ItemPicture.set(slot.Face.Picture, fishId, mutation)
			UiStyle.fill(slot.Face, Palette.Ui.Rarity[GameConfig.Fish[fishId].Rarity])
		else
			local rodId = player:GetAttribute("EquippedRod") :: string?
			ItemPicture.set(slot.Face.Picture, if index == 1 then ROD else nil, if index == 1 then rodId else nil)
			UiStyle.fill(slot.Face, if index == 1 then Palette.Ui.Fills.Wood else Palette.Ui.Fills.Panel)
		end
		slot.Face.BackgroundTransparency = if itemId then 0.05 else SLOT_SEE_THROUGH
		local isHeld = itemId ~= nil and held == itemId
		if isHeld and not slot.Face.HeldOutline.Enabled then
			UiStyle.pop(slot.Face, 1.2)
		end
		slot.Face.HeldOutline.Enabled = isHeld
		-- Empty slots only show while the backpack is open, to drop fish into.
		slot.Visible = itemId ~= nil or isOpen()
	end

	local query = string.lower(search.Text)
	local count = 0
	for item, card in cards do
		if item.Parent ~= inventory or item:GetAttribute("Slot") ~= 0 then
			card:Destroy()
			cards[item] = nil
		end
	end
	for _, item in inventory:GetChildren() do
		if item:GetAttribute("Slot") == 0 then
			count += 1
			-- Cards are only made once the backpack is opened.
			if isOpen() then
				local card = cards[item] or makeCard(item)
				cards[item] = card
				card.LayoutOrder = item:GetAttribute("Order") :: number
				card.Visible = string.find(card:GetAttribute("Words"), query, 1, true) ~= nil
				card.Face.HeldOutline.Enabled = held == item.Name
			end
		end
	end
	panel.Count.Text = `Fish: {count}`
end

-- Many attributes can change at once, so refresh once at the end.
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

local function watchItem(item: Instance)
	item.AttributeChanged:Connect(queueRefresh)
	queueRefresh()
end

-- Dragging ------------------------------------------------------------------

local function isInside(object: GuiObject, position: Vector2): boolean
	local offset = position - object.AbsolutePosition
	return offset.X >= 0 and offset.Y >= 0 and offset.X <= object.AbsoluteSize.X and offset.Y <= object.AbsoluteSize.Y
end

-- The hotbar slot under a position, 0 for the backpack, or nil for neither.
local function targetAt(position: Vector2): number?
	for index, slot in slots do
		if slot.Visible and isInside(slot, position) then
			return index
		end
	end
	return if isOpen() and isInside(panel, position) then 0 else nil
end

local function positionOf(input: InputObject): Vector2
	return Vector2.new(input.Position.X, input.Position.Y)
end

local function showTarget(target: number?)
	for index, slot in slots do
		slot.Face.DropOutline.Enabled = target == index and index > 1
	end
end

local function endPress()
	if press then
		if press.Ghost then
			press.Ghost:Destroy()
			list.ScrollingEnabled = true
		end
		press = nil
	end
	showTarget(nil)
end

local function moveGhost(position: Vector2)
	if press and press.Ghost then
		-- The ghost is outside Root, so its position is a share of the whole screen.
		local offset = (position - gui.AbsolutePosition) / gui.AbsoluteSize
		press.Ghost.Position = UDim2.fromScale(offset.X, offset.Y)
		showTarget(targetAt(position))
	end
end

local function startDrag(position: Vector2)
	if not press or press.Ghost or press.ItemId == ROD then
		return
	end
	local item = inventory:FindFirstChild(press.ItemId)
	if not item then
		return
	end
	list.ScrollingEnabled = false
	local ghost = slotTemplate.Face.Picture:Clone()
	local ghostSize = slots[1].AbsoluteSize * GHOST_SIZE / gui.AbsoluteSize
	ghost.Size = UDim2.fromScale(ghostSize.X, ghostSize.Y)
	ghost.Rotation = if UiStyle.isCalm() then 0 else GHOST_TILT
	ghost.ZIndex = 100
	local fishId, _, mutation = FishTraits.of(item)
	ItemPicture.set(ghost, fishId, mutation)
	ghost.Parent = gui
	press.Ghost = ghost
	moveGhost(position)
end

startPress = function(input, itemId, source)
	local isTouch = input.UserInputType == Enum.UserInputType.Touch
	if press or not (isTouch or input.UserInputType == Enum.UserInputType.MouseButton1) then
		return
	end
	local canScroll = list.AbsoluteCanvasSize.Y > list.AbsoluteWindowSize.Y
	local thisPress: Press = {
		Input = input,
		Start = positionOf(input),
		ItemId = itemId,
		Source = source,
		Ghost = nil,
		MustWait = isTouch and canScroll and source.Parent == list,
	}
	press = thisPress
	if thisPress.MustWait then
		task.delay(settings.TouchHoldTime, function()
			if press == thisPress then
				startDrag(positionOf(input))
			end
		end)
	end
end

UserInputService.InputChanged:Connect(function(input)
	if not press then
		return
	end
	local isMine = input == press.Input
		or (input.UserInputType == Enum.UserInputType.MouseMovement and press.Input.UserInputType == Enum.UserInputType.MouseButton1)
	if not isMine then
		return
	end
	local position = positionOf(input)
	if press.Ghost then
		moveGhost(position)
	elseif (position - press.Start).Magnitude > settings.DragDistance then
		if press.MustWait then
			endPress() -- the finger is scrolling the list
		else
			startDrag(position)
		end
	end
end)

UserInputService.InputEnded:Connect(function(input)
	if not press or input ~= press.Input then
		return
	end
	local position = positionOf(input)
	local itemId = press.ItemId
	local wasDrag = press.Ghost ~= nil
	local source = press.Source
	endPress()
	if wasDrag then
		local target = targetAt(position)
		-- Slot 1 belongs to the rod.
		if target and target ~= 1 then
			moveRemote:FireServer(itemId, target)
		end
	elseif isInside(source, position) then
		toggleHold(itemId)
	end
end)

-- Layout --------------------------------------------------------------------

-- Sizes everything to the screen height. On a touch screen it also keeps the slots
-- big enough to tap, and fits between the thumbstick and the jump button.
local function resize()
	local width = gui.AbsoluteSize.X
	local isTouch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	local room = if isTouch and width > gui.AbsoluteSize.Y then width - settings.TouchControlsWidth else width - 20
	local wanted = (Workspace.CurrentCamera :: Camera).ViewportSize.Y * settings.WidthPerScreenHeight
	local design: Vector2 = root:GetAttribute("Design")
	local scale = wanted / design.X
	if isTouch then
		scale = math.max(scale, settings.MinTouchSlot / (slotTemplate.Size.X.Scale * design.X))
	end
	UiStyle.size(root, design.Y * math.clamp(math.min(scale, room / design.X), 0.4, 2))
end

local function refreshVisible()
	local isHidden = UiStyle.isHudHidden()
	if isHidden and isOpen() then
		player:SetAttribute("BackpackOpen", false)
		return -- this runs again for that change
	end
	endPress()
	root.Visible = not isHidden
	topbarButton.Visible = not isHidden
	inputContext.Enabled = not isHidden
	if isOpen() and not panel.Visible then
		UiStyle.pop(panel, 0.85)
	end
	panel.Visible = isOpen()
	topbarButton.IconOff.Visible = not isOpen()
	topbarButton.IconOn.Visible = isOpen()
	if not isOpen() then
		search.Text = ""
		search:ReleaseFocus()
	end
	refresh()
end

-- Setup ---------------------------------------------------------------------

for index = 1, SLOTS do
	local slot = slotTemplate:Clone()
	slot.Name = `Slot{index}`
	slot.Face.Number.Text = tostring(index % 10) -- the tenth slot is key 0
	slot.LayoutOrder = index
	slot.Visible = true
	slot.Parent = hotbar
	slots[index] = slot
	slot.InputBegan:Connect(function(input)
		local itemId = itemIdInSlot(index)
		if itemId then
			startPress(input, itemId, slot)
		end
	end)

	local action = inputContext:WaitForChild(`Slot{index}`) :: InputAction
	action.Pressed:Connect(function()
		local itemId = itemIdInSlot(index)
		if itemId and not UserInputService:GetFocusedTextBox() then
			toggleHold(itemId)
		end
	end)
end

local toggleAction = inputContext:WaitForChild("Toggle") :: InputAction
toggleAction.Pressed:Connect(function()
	if not UserInputService:GetFocusedTextBox() then
		toggleBackpack()
	end
end)
topbarButton.Activated:Connect(toggleBackpack)
panel.Close.Activated:Connect(function()
	player:SetAttribute("BackpackOpen", false)
end)
search:GetPropertyChangedSignal("Text"):Connect(queueRefresh)

inventory.ChildAdded:Connect(watchItem)
inventory.ChildRemoved:Connect(queueRefresh)
inventory:GetAttributeChangedSignal("Held"):Connect(queueRefresh)
player:GetAttributeChangedSignal("EquippedRod"):Connect(queueRefresh)
for _, item in inventory:GetChildren() do
	watchItem(item)
end

player:GetAttributeChangedSignal("BackpackOpen"):Connect(refreshVisible)
player:GetAttributeChangedSignal("InWelcome"):Connect(refreshVisible)
player:GetAttributeChangedSignal("InScene"):Connect(function()
	-- The cutscene has its own rod, so put the held one away while it plays.
	-- After a catch, the new fish comes out instead, even when it had to go in the backpack.
	holdRemote:FireServer(if isInScene() then "" else player:GetAttribute("NewCatch") or ROD)
	player:SetAttribute("NewCatch", nil)
	refreshVisible()
end)
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(resize)
UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(resize)
GuiService.MenuOpened:Connect(endPress)

resize()
refreshVisible()

-- Ours replaces Roblox's own backpack. This can fail until Roblox's menus have loaded.
while not pcall(function()
	StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.Backpack, false)
end) do
	task.wait(0.2)
end

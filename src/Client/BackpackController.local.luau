--!strict
-- The hotbar, the backpack above it and the backpack button in the top bar.
-- The server decides where every item is. This only shows it and asks for moves.
--
-- Two attributes on the player, only on this client, connect it to other scripts:
--   BackpackOpen  set it to open or close the backpack
--   IsFishing     everything here hides while it's true

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterGui = game:GetService("StarterGui")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared:WaitForChild("GameConfig"))

local ROD = "Rod"
local SLOTS = GameConfig.Backpack.HotbarSlots
local settings = GameConfig.Backpack

local player = Players.LocalPlayer
local inventory = player:WaitForChild("Inventory")
local moveRemote = ReplicatedStorage:WaitForChild("MoveItem") :: RemoteEvent
local holdRemote = ReplicatedStorage:WaitForChild("HoldItem") :: RemoteEvent
local fishModels = ReplicatedStorage:WaitForChild("FishModels")
local rodModel = ReplicatedStorage:WaitForChild("ToolModels"):WaitForChild("Rod") :: Model

local playerGui = player:WaitForChild("PlayerGui")
local gui = playerGui:WaitForChild("BackpackGui") :: any
local root = gui:WaitForChild("Root")
local hotbar = root:WaitForChild("Hotbar")
local panel = root:WaitForChild("Panel")
local list = panel:WaitForChild("List")
local search = panel:WaitForChild("Search")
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

local function isFishing(): boolean
	return player:GetAttribute("IsFishing") == true
end

local function toggleBackpack()
	if not isFishing() then
		player:SetAttribute("BackpackOpen", not isOpen())
	end
end

-- Pictures ------------------------------------------------------------------

-- Fills a ViewportFrame with a rod or a fish. Does nothing if it already shows it.
local function setPicture(picture: any, kind: string?)
	if picture:GetAttribute("Kind") == kind then
		return
	end
	picture:SetAttribute("Kind", kind)
	picture:ClearAllChildren()
	if not kind then
		return
	end
	local isRod = kind == ROD
	local template = if isRod then rodModel else fishModels:WaitForChild(kind) :: Model
	local model = template:Clone()
	-- Center it, whatever its pivot is.
	local box = model:GetBoundingBox()
	model:PivotTo(CFrame.new(-box.Position) * model:GetPivot())
	model.Parent = picture

	local size = model:GetExtentsSize()
	local camera = Instance.new("Camera")
	camera.FieldOfView = 20
	if isRod then
		-- Seen from the side and turned, so it fills the square corner to corner.
		camera.CFrame = CFrame.lookAt(Vector3.new(size.Y * 2.35, 0, 0), Vector3.zero) * CFrame.Angles(0, 0, math.rad(45))
	else
		camera.CFrame = CFrame.lookAt(Vector3.new(-1, 0.35, -1).Unit * size.Magnitude * 2.3, Vector3.zero)
	end
	camera.Parent = picture
	picture.CurrentCamera = camera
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

local function makeCard(item: Instance): any
	local card = cardTemplate:Clone()
	local fish = GameConfig.Fish[item:GetAttribute("FishId") :: string]
	card.Name = item.Name
	card.FishName.Text = fish.Name
	card.FishName.TextColor3 = GameConfig.RarityColors[fish.Rarity]
	card.Info.Text = fish.Rarity
	setPicture(card.Picture, item:GetAttribute("FishId") :: string)
	card.InputBegan:Connect(function(input)
		startPress(input, item.Name, card)
	end)
	card.Parent = list
	return card
end

local function refresh()
	local held = inventory:GetAttribute("Held")

	for index, slot in slots do
		local itemId = itemIdInSlot(index)
		local item = if index > 1 then itemInSlot(index) else nil
		setPicture(slot.Picture, if index == 1 then ROD elseif item then item:GetAttribute("FishId") :: string else nil)
		slot.HeldOutline.Enabled = itemId ~= nil and held == itemId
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
				card.Visible = string.find(string.lower(card.FishName.Text), query, 1, true) ~= nil
				card.HeldOutline.Enabled = held == item.Name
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
		slot.DropOutline.Enabled = target == index and index > 1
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
		-- The ghost is outside Root, so its position is in pixels from the gui's corner.
		local offset = position - gui.AbsolutePosition
		press.Ghost.Position = UDim2.fromOffset(offset.X, offset.Y)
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
	local ghost = slotTemplate.Picture:Clone()
	ghost.AnchorPoint = Vector2.new(0.5, 0.5)
	ghost.Size = UDim2.fromOffset(slots[1].AbsoluteSize.X * 1.2, slots[1].AbsoluteSize.Y * 1.2)
	ghost.ZIndex = 100
	setPicture(ghost, item:GetAttribute("FishId") :: string)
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
	local scale = wanted / root.Size.X.Offset
	if isTouch then
		scale = math.max(scale, settings.MinTouchSlot / slotTemplate.Size.Y.Offset)
	end
	root.Scale.Scale = math.clamp(math.min(scale, room / root.Size.X.Offset), 0.4, 1.5)
end

local function refreshVisible()
	local fishing = isFishing()
	if fishing and isOpen() then
		player:SetAttribute("BackpackOpen", false)
		return -- this runs again for that change
	end
	endPress()
	root.Visible = not fishing
	topbarButton.Visible = not fishing
	inputContext.Enabled = not fishing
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
	slot.Number.Text = tostring(index % 10) -- the tenth slot is key 0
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
-- TouchArea covers the X and is bigger, so it's easy to tap on a phone.
panel.Close.TouchArea.Activated:Connect(function()
	player:SetAttribute("BackpackOpen", false)
end)
search:GetPropertyChangedSignal("Text"):Connect(queueRefresh)

inventory.ChildAdded:Connect(watchItem)
inventory.ChildRemoved:Connect(queueRefresh)
inventory:GetAttributeChangedSignal("Held"):Connect(queueRefresh)
for _, item in inventory:GetChildren() do
	watchItem(item)
end

player:GetAttributeChangedSignal("BackpackOpen"):Connect(refreshVisible)
player:GetAttributeChangedSignal("IsFishing"):Connect(function()
	-- The cutscene has its own rod, so put the held one away while it plays.
	holdRemote:FireServer(if isFishing() then "" else ROD)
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

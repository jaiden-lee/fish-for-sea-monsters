--!strict
-- Moves everything in the menus that moves by itself or under a finger. It finds them by tag,
-- so a new button only needs the tag. The tags are:
--   UiButton  a button with a Face and a Shadow. It grows, tilts, and presses down on its shadow
--   UiSweep   a UIGradient on a white frame. A band of light slides over it now and then
--   UiPulse   a UIScale that breathes, for the one thing to press on a screen
--   UiSpin    turns slowly, such as sun rays
--   UiList    a ScrollingFrame that scrolls just far enough for everything in it

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Sfx = require(script.Parent:WaitForChild("Sfx"))
local UiStyle = require(script.Parent:WaitForChild("UiStyle"))

local HOVER_SCALE = 1.06
local HOVER_TILT = 2 -- degrees
local PRESS_SCALE = 0.92
local PRESS_DOWN = 0.54 -- the face's place, 0.5 is up
local MOVE_TIME = 0.15 -- seconds
local PRESS_TIME = 0.06

local SWEEP_EVERY = 4.5 -- seconds
local SWEEP_TIME = 0.9
local PULSE_TIME = 1.1
local PULSE_SIZE = 0.035
local SPIN_SPEED = 18 -- degrees per second

local SCROLL_FROM = 1.03 -- how many times its own size a list has to be before it scrolls

local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")

local function watchButton(button: any)
	local face = button:WaitForChild("Face")
	local scale = face:WaitForChild("Pop")
	local wasPressed = false
	button:GetPropertyChangedSignal("GuiState"):Connect(function()
		local state = button.GuiState
		local isPressed = state == Enum.GuiState.Press
		local isHovered = state == Enum.GuiState.Hover
		if isPressed then
			Sfx.play("Click")
		elseif isHovered and not wasPressed then
			Sfx.play("Hover")
		end
		wasPressed = isPressed
		local calm = UiStyle.isCalm()
		local time = if isPressed then PRESS_TIME else MOVE_TIME
		local style = if isPressed or calm then Enum.EasingStyle.Quad else Enum.EasingStyle.Back
		UiStyle.tween(scale, time, style, {
			Scale = if calm then 1 elseif isPressed then PRESS_SCALE elseif isHovered then HOVER_SCALE else 1,
		})
		UiStyle.tween(face, time, style, {
			Position = UDim2.fromScale(0.5, if isPressed then PRESS_DOWN else 0.5),
			Rotation = if isHovered and not calm then HOVER_TILT else 0,
		})
	end)
end

-- Only the copies on this player's own screen, not the ones in StarterGui.
local function eachTagged(tag: string, onAdded: (any) -> ())
	local function add(object: Instance)
		if object:IsDescendantOf(playerGui) or object:IsDescendantOf(workspace) then
			task.spawn(onAdded, object)
		end
	end
	CollectionService:GetInstanceAddedSignal(tag):Connect(add)
	for _, object in CollectionService:GetTagged(tag) do
		add(object)
	end
end

local function isShown(object: Instance): boolean
	local gui = object:FindFirstAncestorWhichIsA("LayerCollector")
	return gui ~= nil and gui.Enabled
end

-- Everything with a tag, kept in a list so nothing is looked up every frame.
local function listOf(tag: string): { [any]: boolean }
	local list: { [any]: boolean } = {}
	eachTagged(tag, function(object)
		list[object] = true
	end)
	CollectionService:GetInstanceRemovedSignal(tag):Connect(function(object)
		list[object] = nil
	end)
	return list
end

-- AutomaticCanvasSize comes out too short for cards that keep their shape, so the last ones could
-- never be reached. This measures the cards instead. Gaps and padding are shares of the canvas,
-- so they shrink as it grows. Everything is a share, so it also holds while a panel pops open.
local function watchList(list: any)
	local isAcross = list.ScrollingDirection == Enum.ScrollingDirection.X
	local axis = if isAcross then "X" else "Y"
	local layout = list:FindFirstChildWhichIsA("UIGridStyleLayout")
	local isGrid = layout:IsA("UIGridLayout")
	local padding = list:FindFirstChildWhichIsA("UIPadding")
	local first = if isAcross then "PaddingLeft" else "PaddingTop"
	local last = if isAcross then "PaddingRight" else "PaddingBottom"
	local gapShare = if isGrid then layout.CellPadding.Y.Scale else layout.Padding.Scale
	local firstShare, lastShare = padding[first].Scale, padding[last].Scale
	local isScrolling = false
	local isQueued = false

	local function fit()
		isQueued = false
		local window = list.AbsoluteWindowSize[axis]
		local parentSize = list.Parent.AbsoluteSize[axis]
		if window <= 0 or parentSize <= 0 then
			return
		end
		local count, total = 0, 0
		if isGrid then
			count = layout.AbsoluteCellCount.Y
			total = count * layout.AbsoluteCellSize.Y
		else
			for _, card in list:GetChildren() do
				if card:IsA("GuiObject") and card.Visible then
					count += 1
					total += card.AbsoluteSize[axis]
				end
			end
		end
		local share = total / window + gapShare * math.max(count - 1, 0) + firstShare + lastShare
		-- The scroll bar makes the cards a bit smaller. Without two limits it could flicker on and off.
		isScrolling = share > (if isScrolling then 1 else SCROLL_FROM)
		share = if isScrolling then share else 1
		local canvas = share * window / parentSize
		list.CanvasSize = if isAcross then UDim2.fromScale(canvas, 0) else UDim2.fromScale(0, canvas)
		if isGrid then
			layout.CellPadding = UDim2.fromScale(layout.CellPadding.X.Scale, gapShare / share)
		else
			layout.Padding = UDim.new(gapShare / share, 0)
		end
		padding[first] = UDim.new(firstShare / share, 0)
		padding[last] = UDim.new(lastShare / share, 0)
	end
	local function queue()
		if not isQueued then
			isQueued = true
			task.defer(fit)
		end
	end
	layout:GetPropertyChangedSignal("AbsoluteContentSize"):Connect(queue)
	list:GetPropertyChangedSignal("AbsoluteWindowSize"):Connect(queue)
	queue()
end

eachTagged("UiButton", watchButton)
eachTagged("UiList", watchList)
local sweeps = listOf("UiSweep")
local pulses = listOf("UiPulse")
local spins = listOf("UiSpin")

RunService.PreRender:Connect(function(dt)
	local calm = UiStyle.isCalm()
	local now = os.clock()
	local sweep = math.min(now % SWEEP_EVERY / SWEEP_TIME, 1)
	for gradient in sweeps do
		if isShown(gradient) then
			gradient.Offset = Vector2.new(if calm then 1.5 else -1.5 + 3 * sweep, 0)
		end
	end
	local pulse = if calm then 1 else 1 + PULSE_SIZE * math.sin(now * math.pi * 2 / PULSE_TIME)
	for scale in pulses do
		if isShown(scale) then
			scale.Scale = pulse
		end
	end
	for object in spins do
		if not calm and isShown(object) then
			object.Rotation = (object.Rotation + SPIN_SPEED * dt) % 360
		end
	end
end)

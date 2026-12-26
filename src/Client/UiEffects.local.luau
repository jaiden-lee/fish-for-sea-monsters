--!strict
-- Moves everything in the menus that moves by itself or under a finger. It finds them by tag,
-- so a new button only needs the tag. The tags are:
--   UiButton  a button with a Face and a Shadow. It grows, tilts, and presses down on its shadow
--   UiSweep   a UIGradient on a white frame. A band of light slides over it now and then
--   UiPulse   a UIScale that breathes, for the one thing to press on a screen
--   UiSpin    turns slowly, such as sun rays

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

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

local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")

local function watchButton(button: any)
	local face = button:WaitForChild("Face")
	local scale = face:WaitForChild("Pop")
	button:GetPropertyChangedSignal("GuiState"):Connect(function()
		local state = button.GuiState
		local isPressed = state == Enum.GuiState.Press
		local isHovered = state == Enum.GuiState.Hover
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

eachTagged("UiButton", watchButton)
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

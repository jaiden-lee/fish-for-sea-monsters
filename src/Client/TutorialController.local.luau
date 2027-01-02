--!strict
-- Shows the current step of the tutorial: a line of text at the top, and arrows on the ground that lead to the
-- spot. SpotMarker puts the ring and icon there. TutorialGuide says what the step is.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local Palette = require(Shared:WaitForChild("Palette"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local TutorialGuide = require(script.Parent:WaitForChild("TutorialGuide"))
local UiStyle = require(script.Parent:WaitForChild("UiStyle"))
local Vfx = require(script.Parent:WaitForChild("Vfx"))

local settings = GameConfig.Tutorial
local arrows = settings.Arrows
local player = Players.LocalPlayer
local playerGui = player:WaitForChild("PlayerGui")
local gui = playerGui:WaitForChild("TutorialGui") :: any
local panel = gui:WaitForChild("Panel")
local travelRoot = (playerGui:WaitForChild("TravelGui") :: any):WaitForChild("Root") :: GuiObject
local depthButton = (playerGui:WaitForChild("StatsGui") :: any):WaitForChild("Root"):WaitForChild("Depth") :: GuiObject
local map = Workspace:WaitForChild("Map")
local center = map:WaitForChild("FishingLayers"):GetAttribute("Center") :: Vector3 -- of the hole

-- Text ----------------------------------------------------------------------

local shownStep = ""

local function stepNumber(step: string): string
	local index = table.find(settings.Steps, step)
	return if index then `{index}/{#settings.Steps}` else ""
end

local function refreshText()
	local step = TutorialGuide.step()
	local isTraining = player:GetAttribute("IsTraining") == true
	gui.Enabled = step ~= ""
		and (isTraining or not UiStyle.isHudHidden())
		and not UiStyle.isAnyOpen()
	if not gui.Enabled then
		return
	end
	panel.Line.Text = TutorialGuide.text()
	panel.Step.Text = stepNumber(step)
	-- The teleport buttons are only there after the last step. Until then this has their place.
	local below = travelRoot.AbsolutePosition.Y - gui.AbsolutePosition.Y
	if travelRoot.Visible then
		below += travelRoot.AbsoluteSize.Y
	end
	-- Training has its own things at the top, so there it goes above the Leave button.
	if isTraining then
		panel.Position = UDim2.fromScale(0.5, settings.TrainingTextAt)
	else
		-- On a small phone the depth button is next to it, so it moves to the right.
		local top = below + settings.TextGap
		local isBeside = depthButton.AbsolutePosition.Y + depthButton.AbsoluteSize.Y > panel.AbsolutePosition.Y
			and depthButton.AbsolutePosition.Y < panel.AbsolutePosition.Y + panel.AbsoluteSize.Y
		local left = if isBeside
			then depthButton.AbsolutePosition.X + depthButton.AbsoluteSize.X + settings.TextGap - gui.AbsolutePosition.X
			else 0
		panel.Position = UDim2.fromOffset(math.max(gui.AbsoluteSize.X / 2, left + panel.AbsoluteSize.X / 2), top)
	end
	if step ~= shownStep then
		if shownStep == "Place" then
			UiStyle.flyCoins(panel, 12) -- the bonus
		elseif shownStep ~= "" then
			Sfx.play("Notice")
		end
		shownStep = step
		UiStyle.pop(panel, 0.6)
	end
end

local function resize()
	local design: Vector2 = panel:GetAttribute("Design")
	local height = math.max(design.Y * UiStyle.hudScale(), settings.MinTextHeight)
	UiStyle.size(panel, math.min(height, gui.AbsoluteSize.X * 0.95 * design.Y / design.X))
end
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(resize)
resize()

-- Arrows --------------------------------------------------------------------

type Arrow = { BasePart } -- its two halves

local pool: { Arrow } = {}
for _ = 1, arrows.Count do
	local arrow = {}
	for half = 1, 2 do
		local part = Instance.new("Part")
		part.Name = "TutorialArrow"
		part.Size = Vector3.new(arrows.Thick, 0.15, arrows.Length)
		part.Color = Palette.MarkerOnYellow -- most of the way is sand
		part.Material = Enum.Material.Neon
		part.Anchored = true
		part.CanCollide = false
		part.CanQuery = false
		part.CanTouch = false
		part.CastShadow = false
		part.Transparency = 1
		part.Parent = Vfx.folder()
		arrow[half] = part
	end
	pool[#pool + 1] = arrow
end

local function hideArrow(arrow: Arrow)
	for _, part in arrow do
		part.Transparency = 1
	end
end

local ground = RaycastParams.new()
ground.FilterType = Enum.RaycastFilterType.Include
ground.FilterDescendantsInstances = { map }
ground.RespectCanCollide = true

-- The way there. The hole is in the middle of the map, so a long way follows the round path instead of crossing it.
local function wayTo(from: Vector3, to: Vector3): { Vector3 }
	local a, b = from - center, to - center
	local start, goal = math.atan2(a.Z, a.X), math.atan2(b.Z, b.X)
	local turn = (goal - start + math.pi) % (2 * math.pi) - math.pi -- the shortest way around
	local points = { from }
	if math.abs(turn) > math.rad(arrows.StraightBelow) then
		local steps = math.ceil(math.abs(turn) / math.rad(5))
		for index = 0, steps do
			local angle = start + turn * index / steps
			table.insert(points, center + Vector3.new(math.cos(angle), 0, math.sin(angle)) * arrows.PathRadius)
		end
	end
	table.insert(points, to)
	return points
end

local function refreshArrows()
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local spot = if TutorialGuide.step() ~= "" and not UiStyle.isHudHidden() then TutorialGuide.spot() else nil
	if not spot or not root or not root:IsA("BasePart") then
		for _, arrow in pool do
			hideArrow(arrow)
		end
		return
	end

	local flat = Vector3.new(1, 0, 1)
	local way = wayTo(root.Position * flat, spot.Place.Position * flat)
	local total = 0
	for index = 2, #way do
		total += (way[index] - way[index - 1]).Magnitude
	end
	local flow = if UiStyle.isCalm() then 0 else os.clock() * arrows.Speed % arrows.Gap
	local leg, passed = 2, 0
	for index, arrow in pool do
		local at = arrows.First + (index - 1) * arrows.Gap + flow
		if at > total - arrows.Last then
			hideArrow(arrow)
			continue
		end
		while leg < #way and passed + (way[leg] - way[leg - 1]).Magnitude < at do
			passed += (way[leg] - way[leg - 1]).Magnitude
			leg += 1
		end
		local direction = (way[leg] - way[leg - 1]).Unit
		local place = way[leg - 1] + direction * (at - passed)
		local hit = Workspace:Raycast(Vector3.new(place.X, root.Position.Y + 2, place.Z), Vector3.yAxis * -10, ground)
		if not hit then
			hideArrow(arrow)
			continue
		end
		local frame = CFrame.lookAlong(hit.Position + Vector3.yAxis * 0.15, direction)
		-- Fades in at the player and out at the far end.
		local share = (index - 1 + flow / arrows.Gap) / arrows.Count
		local transparency = 1 - math.clamp(math.min(share, 1 - share) * 6, 0, 1)
		for half, part in arrow do
			local side = if half == 1 then 1 else -1
			part.CFrame = frame * CFrame.Angles(0, side * math.rad(arrows.Bend), 0) * CFrame.new(0, 0, arrows.Length / 2)
			part.Transparency = transparency
		end
	end
end

RunService.PreRender:Connect(function()
	refreshText()
	refreshArrows()
end)

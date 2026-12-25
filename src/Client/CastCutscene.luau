--!strict
-- Plays the cast on this player's own screen: rod, hook, camera and water.
-- Nothing here is seen by other players, so casts never get in each other's way.

local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared.GameConfig)
local FishingMath = require(Shared.FishingMath)
local Palette = require(Shared.Palette)

local ROD_LENGTH = 7
local LINE_LENGTH = 3
local CAMERA_STEP = "FishingCamera"
local UP = Vector3.yAxis

local timing = GameConfig.Fishing

local CastCutscene = {}
CastCutscene.__index = CastCutscene

local function ease(alpha: number, style: Enum.EasingStyle, direction: Enum.EasingDirection): number
	return TweenService:GetValue(alpha, style, direction)
end

-- Calls onStep with 0 to 1 every frame, and returns when it's done.
local function animate(duration: number, onStep: (number) -> ())
	local elapsed = 0
	while elapsed < duration do
		elapsed += RunService.PreRender:Wait()
		onStep(math.min(elapsed / duration, 1))
	end
end

local function makePart(name: string, size: Vector3, color: Color3, parent: Instance): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Size = size
	part.Color = color
	part.Material = Enum.Material.SmoothPlastic
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.CastShadow = false
	part.Parent = parent
	return part
end

local function makeBall(name: string, size: number, color: Color3, parent: Instance): Part
	local ball = makePart(name, Vector3.one * size, color, parent)
	ball.Shape = Enum.PartType.Ball
	return ball
end

local function waterColorAt(depth: number): Color3
	local index, progress = FishingMath.regionProgress(depth)
	local nextRegion = GameConfig.Regions[index + 1]
	local below = if nextRegion then nextRegion.Water else GameConfig.DeepestWater
	return GameConfig.Regions[index].Water:Lerp(below, progress)
end

-- onFlash(alpha) covers the screen: 0 is clear and 1 is fully covered.
function CastCutscene.new(character: Model, zone: BasePart, hole: Model, onFlash: (number) -> ())
	local root = character:WaitForChild("HumanoidRootPart") :: BasePart
	local water = hole:WaitForChild("Water") :: BasePart
	local shaft = hole:WaitForChild("Shaft")

	local folder = Instance.new("Folder")
	folder.Name = "FishingCutscene"
	folder.Parent = Workspace

	local self = setmetatable({
		root = root,
		shaft = shaft,
		folder = folder,
		onFlash = onFlash,
		waterY = water.Position.Y + 0.2,
		wasAnchored = root.Anchored,
		rodAngle = 35,
		hanging = true, -- the hook hangs from the rod until it's thrown
		hookPosition = root.Position,
		lineTop = nil :: Vector3?, -- where the line goes, when it isn't the rod
		cameraGoal = CFrame.identity,
		cameraSpeed = 8,
		bubblesOn = false,
		savedLighting = nil :: { [Instance]: { [string]: any } }?,
		connections = {} :: { RBXScriptConnection },
		bubbles = {} :: { Part },
		rod = makePart("Rod", Vector3.new(0.25, 0.25, ROD_LENGTH), Palette.World.WoodDark, folder),
		tip = makePart("RodTip", Vector3.one * 0.2, Color3.new(1, 1, 1), folder),
		bobber = makeBall("Bobber", 0.8, Palette.Lure, folder),
		bait = makeBall("Bait", 0.6, Palette.World.CoralPink, folder),
		destroyed = false,
	}, CastCutscene)

	self.tip.Transparency = 1
	self.bobber.Material = Enum.Material.Neon -- keeps its color in dark water

	local tipAttachment = Instance.new("Attachment")
	tipAttachment.Parent = self.tip
	local hookAttachment = Instance.new("Attachment")
	hookAttachment.Parent = self.bobber
	local line = Instance.new("Beam")
	line.Attachment0 = tipAttachment
	line.Attachment1 = hookAttachment
	line.Width0 = 0.1
	line.Width1 = 0.1
	line.FaceCamera = true
	line.LightInfluence = 0
	line.Color = ColorSequence.new(Palette.Pearl)
	line.Transparency = NumberSequence.new(0.1)
	line.Parent = self.bobber

	-- Face the hole and hold still.
	local target = Vector3.new(water.Position.X, root.Position.Y, water.Position.Z)
	root.Anchored = true
	root.CFrame = CFrame.lookAt(root.Position, target)

	-- A character that is held still keeps its walk animation, so stop it.
	local animator = character:FindFirstChildWhichIsA("Animator", true)
	if animator then
		for _, track in animator:GetPlayingAnimationTracks() do
			track:Stop(0.15)
		end
	end
	self.hookPosition = root.Position

	local look = root.CFrame.LookVector
	local cameraFrom = (root.CFrame * CFrame.new(3, 3.5, 11)).Position
	self.cameraGoal = CFrame.lookAt(cameraFrom, cameraFrom + look * 20 - UP * 3)

	local camera = Workspace.CurrentCamera
	camera.CameraType = Enum.CameraType.Scriptable

	-- The Animator writes the arm pose before PreSimulation, so change it here.
	local shoulder = character:FindFirstChild("RightShoulder", true)
	if shoulder and (shoulder:IsA("Motor6D") or shoulder:IsA("AnimationConstraint")) then
		local joint = shoulder :: any
		table.insert(self.connections, RunService.PreSimulation:Connect(function()
			joint.Transform = CFrame.Angles(math.rad(105 - self.rodAngle * 0.9), 0, 0)
		end))
	end

	RunService:BindToRenderStep(CAMERA_STEP, Enum.RenderPriority.Camera.Value + 1, function(dt)
		self:_step(dt)
	end)
	return self
end

export type CastCutscene = typeof(CastCutscene.new(...))

function CastCutscene._step(self: any, dt: number)
	local root: BasePart = self.root
	local character = root.Parent
	if not character then
		return
	end

	-- Rod
	local hand = character:FindFirstChild("RightHand") or character:FindFirstChild("Right Arm")
	local base = if hand then hand.Position else (root.CFrame * CFrame.new(1.5, 0, -1)).Position
	local angle = math.rad(self.rodAngle)
	local direction = UP * math.cos(angle) + root.CFrame.LookVector * math.sin(angle)
	self.rod.CFrame = CFrame.lookAt(base, base + direction, root.CFrame.RightVector)
		* CFrame.new(0, 0, 0.7 - ROD_LENGTH / 2)
	local tip = base + direction * (ROD_LENGTH - 0.7)
	self.tip.Position = self.lineTop or tip

	-- Hook
	if self.hanging then
		self.hookPosition = tip - UP * LINE_LENGTH
	end
	self.bobber.Position = self.hookPosition
	self.bait.Position = self.hookPosition - UP * 1.1

	-- Bubbles rise past the hook and start again from below.
	if self.bubblesOn then
		for _, bubble in self.bubbles do
			local position = bubble.Position + UP * dt * (4 + bubble.Size.Y * 5)
			local offset = position.Y - self.hookPosition.Y
			if offset > 22 then
				position -= UP * 44
			elseif offset < -22 then
				position += UP * 44
			end
			bubble.Position = position
		end
	end

	-- Camera
	local camera = Workspace.CurrentCamera
	camera.CFrame = camera.CFrame:Lerp(self.cameraGoal, 1 - math.exp(-self.cameraSpeed * dt))
end

function CastCutscene._cutCamera(self: any, goal: CFrame)
	self.cameraGoal = goal
	Workspace.CurrentCamera.CFrame = goal
end

function CastCutscene._splash(self: any, position: Vector3, size: number)
	for i = 1, 12 do
		local drop = makeBall("Drop", size * (0.5 + math.random() * 0.6), Palette.World.Foam, self.folder)
		local turn = i / 12 * math.pi * 2
		local velocity = Vector3.new(math.cos(turn), 0, math.sin(turn)) * (6 + math.random() * 6) * size
			+ UP * (14 + math.random() * 12)
		task.spawn(function()
			animate(0.8, function(alpha)
				local t = alpha * 0.8
				drop.Position = position + velocity * t - UP * 25 * t * t
				drop.Transparency = alpha
			end)
			drop:Destroy()
		end)
	end
end

function CastCutscene._layer(self: any, regionIndex: number): BasePart
	return self.shaft:WaitForChild(`Layer{regionIndex}`):WaitForChild("Bounds")
end

-- Where a depth in meters is inside the shaft.
function CastCutscene._shaftPosition(self: any, depth: number): Vector3
	local index, progress = FishingMath.regionProgress(depth)
	local bounds = self:_layer(index)
	return bounds.Position + UP * bounds.Size.Y * (0.5 - progress)
end

function CastCutscene._setWaterLighting(self: any, depth: number)
	local atmosphere = Lighting:FindFirstChildOfClass("Atmosphere")
	local blur = Lighting:FindFirstChildOfClass("DepthOfFieldEffect")

	if not self.savedLighting then
		local saved: { [Instance]: { [string]: any } } = {
			[Lighting] = { Ambient = Lighting.Ambient, OutdoorAmbient = Lighting.OutdoorAmbient },
		}
		if atmosphere then
			saved[atmosphere] = {
				Density = atmosphere.Density,
				Color = atmosphere.Color,
				Decay = atmosphere.Decay,
				Haze = atmosphere.Haze,
				Glare = atmosphere.Glare,
			}
		end
		if blur then
			saved[blur] = { Enabled = blur.Enabled }
		end
		self.savedLighting = saved
	end

	local color = waterColorAt(depth)
	local light = color:Lerp(Color3.new(1, 1, 1), 0.55)
	Lighting.Ambient = light
	Lighting.OutdoorAmbient = light
	if atmosphere then
		atmosphere.Density = 0.36
		atmosphere.Color = color
		atmosphere.Decay = color
		atmosphere.Haze = 0
		atmosphere.Glare = 0
	end
	if blur then
		blur.Enabled = false
	end
end

function CastCutscene._restoreLighting(self: any)
	if self.savedLighting then
		for instance, properties in self.savedLighting do
			for name, value in properties do
				(instance :: any)[name] = value
			end
		end
		self.savedLighting = nil
	end
end

-- Swing the rod and follow the hook until it hits the water.
function CastCutscene.throw(self: any)
	animate(timing.WindUpTime, function(alpha)
		self.rodAngle = 35 - 90 * ease(alpha, Enum.EasingStyle.Quad, Enum.EasingDirection.InOut)
	end)
	animate(timing.ThrowTime, function(alpha)
		self.rodAngle = -55 + 120 * alpha
	end)

	local look = self.root.CFrame.LookVector
	local from: Vector3 = self.hookPosition
	local ground = self.root.Position + look * timing.CastDistance
	local to = Vector3.new(ground.X, self.waterY, ground.Z)

	self.hanging = false
	self.cameraSpeed = 6
	animate(timing.FlightTime, function(alpha)
		local position = from:Lerp(to, alpha) + UP * 4 * alpha * (1 - alpha) * 12
		self.hookPosition = position
		self.cameraGoal = CFrame.lookAt(position - look * 11 + UP * 5, position + look * 4)
	end)

	self:_splash(to, 1)
	animate(0.4, function(alpha)
		self.hookPosition = to - UP * 3 * alpha
		self.cameraGoal = CFrame.lookAt(to - look * 7 + UP * 4, to)
		self.onFlash(alpha)
	end)
end

-- How long the hook takes to sink to a depth, unless something else needs more time.
function CastCutscene.sinkTime(depth: number): number
	return timing.MinSinkTime + (timing.MaxSinkTime - timing.MinSinkTime) * depth / timing.MaxDepth
end

-- Sink from the surface to the depth. onStep gets the current depth in meters and the
-- seconds that have passed. Once isSkipped returns true, the rest goes by much faster.
function CastCutscene.sink(
	self: any,
	depth: number,
	duration: number,
	isSkipped: () -> boolean,
	onStep: (number, number) -> ()
)
	local top = self:_shaftPosition(0)
	self.lineTop = top + UP * 10
	self.hookPosition = top - UP * 6
	self.bubblesOn = true
	for _ = 1, 24 do
		local bubble = makeBall("Bubble", 0.3 + math.random() * 0.7, Palette.World.Foam, self.folder)
		bubble.Transparency = 0.35
		bubble.Position = self.hookPosition
			+ Vector3.new(math.random(-18, 18), math.random(-22, 22), math.random(-22, 10))
		table.insert(self.bubbles, bubble)
	end

	local function follow(currentDepth: number)
		local position = self:_shaftPosition(currentDepth)
		self.hookPosition = Vector3.new(position.X, math.min(position.Y, top.Y - 6), position.Z)
		self.cameraGoal = CFrame.lookAt(self.hookPosition + Vector3.new(0, 4, 24), self.hookPosition - UP * 2)
		self:_setWaterLighting(currentDepth)
	end

	self.cameraSpeed = 30 -- stay close, so the hook isn't hidden behind the dice
	follow(0)
	onStep(0, 0)
	self:_cutCamera(self.cameraGoal)
	task.spawn(animate, 0.4, function(alpha)
		self.onFlash(1 - alpha)
	end)

	local elapsed = 0
	while elapsed < duration do
		local speed = if isSkipped() then duration / GameConfig.Luck.SkippedSinkTime else 1
		elapsed = math.min(elapsed + RunService.PreRender:Wait() * speed, duration)
		local currentDepth = depth * ease(elapsed / duration, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
		follow(currentDepth)
		onStep(currentDepth, elapsed)
	end
	self.cameraSpeed = 6

	local rest = self.hookPosition
	animate(timing.WaitForBiteTime, function(alpha)
		self.hookPosition = rest + UP * math.sin(alpha * math.pi * 2) * 0.6
	end)
	self.hookPosition = rest
end

-- shadow is a new model of the fish. It turns dark, swims in and takes the hook,
-- fights for a moment, and is pulled up.
function CastCutscene.bite(self: any, shadow: Model, onBite: () -> ())
	for _, part in shadow:GetDescendants() do
		if part:IsA("BasePart") then
			part.Color = Palette.Ink
			part.Material = Enum.Material.SmoothPlastic
		end
	end
	shadow.Parent = self.folder

	-- Fish models face -Z, so the mouth is half the model's length in front.
	local reach = shadow:GetExtentsSize().Z / 2
	local hook: Vector3 = self.hookPosition - UP
	local from = hook + Vector3.new(-34, -14, -8)
	local to = hook - Vector3.new(reach + 0.5, 0, 0)
	local pullBack = math.clamp(reach * 3.2, 24, 40) -- the shaft is 45 studs to each side
	animate(timing.BiteTime, function(alpha)
		local position = from:Lerp(to, ease(alpha, Enum.EasingStyle.Quad, Enum.EasingDirection.In))
		shadow:PivotTo(CFrame.lookAt(position, position + Vector3.xAxis + UP * 0.3 * (1 - alpha)))
		self.cameraGoal = CFrame.lookAt(self.hookPosition + Vector3.new(0, 4, pullBack), self.hookPosition - UP * 2)
	end)

	onBite()
	local caughtAt: Vector3 = self.hookPosition
	local grip = shadow:GetPivot()
	animate(timing.FightTime, function(alpha)
		local time = alpha * timing.FightTime
		local shake = Vector3.new(math.sin(time * 55), math.cos(time * 48), 0) * 0.7 * (1 - alpha * 0.7)
		self.hookPosition = caughtAt + shake
		shadow:PivotTo(grip + shake)
	end)

	animate(timing.ReelTime, function(alpha)
		local rise = UP * 45 * ease(alpha, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		self.hookPosition = caughtAt + rise
		shadow:PivotTo(CFrame.lookAt(grip.Position + rise, grip.Position + rise + Vector3.xAxis + UP * alpha))
		self.onFlash(math.max(0, alpha * 2 - 1))
	end)
	shadow:Destroy()
end

-- Back at the surface, the fish (a new model) leaps out and hangs above the player.
-- It starts at its normal size and grows by growth, which is 1 for a fish that isn't big.
function CastCutscene.reveal(self: any, fish: Model, growth: number)
	self.bubblesOn = false
	for _, bubble in self.bubbles do
		bubble:Destroy()
	end
	table.clear(self.bubbles)
	self:_restoreLighting()
	self.lineTop = nil
	self.rodAngle = 5
	self.bait.Transparency = 1
	self.bobber.Transparency = 1

	local root: BasePart = self.root
	local look = root.CFrame.LookVector
	local size = fish:GetExtentsSize()
	local biggest = math.max(size.X, size.Y, size.Z)
	local fullScale = fish:GetScale()
	fish.Parent = self.folder

	local hold = root.Position + look * 1.5 + UP * (5.5 + size.Y / 2)
	local from = root.Position + look * 16
	from = Vector3.new(from.X, self.waterY - size.Y, from.Z)

	-- Look back at the player from over the water.
	local middle = root.Position + UP * (4.5 + size.Y / 2)
	local distance = 13 + biggest * 0.9
	self:_cutCamera(CFrame.lookAt(
		root.Position + look * distance + root.CFrame.RightVector * 3 + UP * 4,
		middle
	))

	local function place(position: Vector3, spin: number)
		fish:PivotTo(CFrame.new(position) * root.CFrame.Rotation * CFrame.Angles(0, spin, 0))
		self.hookPosition = position + UP * (size.Y / 2 + 0.2)
	end

	place(from, 0)
	self:_splash(Vector3.new(from.X, self.waterY, from.Z), 1.4)
	task.spawn(animate, 0.3, function(alpha)
		self.onFlash(1 - alpha)
	end)
	animate(timing.LeapTime, function(alpha)
		local position = from:Lerp(hold, ease(alpha, Enum.EasingStyle.Quad, Enum.EasingDirection.Out))
			+ UP * 4 * alpha * (1 - alpha) * 5
		fish:ScaleTo(fullScale / growth ^ (1 - alpha))
		place(position, alpha * math.pi * 2 + math.rad(60) * alpha)
	end)

	-- Keep turning slowly until the player closes the card.
	local spin = math.rad(60)
	table.insert(self.connections, RunService.PreRender:Connect(function(dt)
		spin += dt * 0.7
		place(hold, spin)
	end))
end

function CastCutscene.destroy(self: any)
	if self.destroyed then
		return
	end
	self.destroyed = true
	RunService:UnbindFromRenderStep(CAMERA_STEP)
	for _, connection in self.connections do
		connection:Disconnect()
	end
	self:_restoreLighting()
	self.onFlash(0)
	self.folder:Destroy()
	self.root.Anchored = self.wasAnchored
	Workspace.CurrentCamera.CameraType = Enum.CameraType.Custom
end

return CastCutscene

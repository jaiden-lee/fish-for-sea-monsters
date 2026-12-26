--!strict
-- Plays the cast on this player's own screen: rod, hook, camera and water.
-- Nothing here is seen by other players, so casts never get in each other's way.

local GuiService = game:GetService("GuiService")
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared.GameConfig)
local FishingMath = require(Shared.FishingMath)
local Palette = require(Shared.Palette)
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local UiStyle = require(script.Parent:WaitForChild("UiStyle"))

local ROD_LENGTH = 7
local LINE_LENGTH = 3
local CAMERA_STEP = "FishingCamera"
local UP = Vector3.yAxis

local timing = GameConfig.Fishing
local reveal = GameConfig.CatchReveal
local SHAKE_FADE = 6 -- higher settles faster
local ZOOM_FADE = 7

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

-- From a point to the closest spot on a block.
local function distanceTo(part: BasePart, point: Vector3): number
	local half = part.Size / 2
	local offset = part.CFrame:PointToObjectSpace(point)
	return (offset - offset:Max(-half):Min(half)).Magnitude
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
		waterY = water.Position.Y + 0.2,
		wasAnchored = root.Anchored,
		rodAngle = 35,
		hanging = true, -- the hook hangs from the rod until it's thrown
		hookPosition = root.Position,
		lineTop = nil :: Vector3?, -- where the line goes, when it isn't the rod
		cameraGoal = CFrame.identity,
		cameraAt = Workspace.CurrentCamera.CFrame, -- without the shake, so it doesn't add up
		normalFieldOfView = Workspace.CurrentCamera.FieldOfView,
		fieldOfView = Workspace.CurrentCamera.FieldOfView,
		fieldOfViewGoal = Workspace.CurrentCamera.FieldOfView,
		shaking = 0,
		zoom = 0,
		onStep = nil :: ((number) -> ())?, -- runs every frame before the camera moves
		cameraSpeed = 8,
		bubblesOn = false,
		savedLighting = nil :: { [Instance]: { [string]: any } }?,
		connections = {} :: { RBXScriptConnection },
		bubbles = {} :: { Part },
		scenery = {} :: { BasePart }, -- can be in the way of the reveal, so some of it is hidden
		rod = makePart("Rod", Vector3.new(0.25, 0.25, ROD_LENGTH), Palette.World.WoodDark, folder),
		tip = makePart("RodTip", Vector3.one * 0.2, Color3.new(1, 1, 1), folder),
		bobber = makeBall("Bobber", 0.8, Palette.Lure, folder),
		bait = makeBall("Bait", 0.6, Palette.World.CoralPink, folder),
		destroyed = false,
	}, CastCutscene) :: any

	-- A flash that is still fading must not show after the scene was closed.
	self.onFlash = function(alpha: number)
		if not self.destroyed then
			onFlash(alpha)
		end
	end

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
	self.line = line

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

	if self.onStep then
		self.onStep(dt)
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
	self.cameraAt = self.cameraAt:Lerp(self.cameraGoal, 1 - math.exp(-self.cameraSpeed * dt))
	self.fieldOfView += (self.fieldOfViewGoal - self.fieldOfView) * (1 - math.exp(-4 * dt))
	self.shaking *= math.exp(-SHAKE_FADE * dt)
	self.zoom *= math.exp(-ZOOM_FADE * dt)
	local time = os.clock() * 22
	camera.CFrame = self.cameraAt
		* CFrame.new(math.noise(time, 0.5) * self.shaking * 2, math.noise(0.5, time) * self.shaking * 2, 0)
		* CFrame.Angles(0, 0, math.noise(time, time) * self.shaking * 0.07)
	camera.FieldOfView = self.fieldOfView - self.zoom
end

-- Shakes the camera and zooms in for a moment. zoom is in degrees.
function CastCutscene.shake(self: any, power: number, zoom: number)
	local amount = CastCutscene.effectAmount()
	self.shaking = math.max(self.shaking, power * amount)
	self.zoom = math.max(self.zoom, zoom * amount)
end

-- How strong shakes and flashes are: 1, or less for players who turned on Reduce Motion.
function CastCutscene.effectAmount(): number
	return if GuiService.ReducedMotionEnabled then GameConfig.LuckScene.ReducedMotion else 1
end

-- Bubbles shoot out in every direction and float up.
function CastCutscene.burst(self: any, position: Vector3, count: number)
	for _ = 1, count do
		local bubble = makeBall("BurstBubble", 0.3 + math.random() * 0.7, Palette.World.Foam, self.folder)
		local velocity = Random.new():NextUnitVector() * (8 + math.random() * 16)
		local duration = 0.6 + math.random() * 0.5
		task.spawn(function()
			animate(duration, function(alpha)
				local out = 1 - (1 - alpha) ^ 2
				bubble.Position = position + velocity * out * duration + UP * 5 * alpha * alpha
				bubble.Transparency = 0.15 + 0.85 * alpha
			end)
			bubble:Destroy()
		end)
	end
end

-- A see-through ball of water that grows from the hook and fades. size is in studs.
function CastCutscene.wave(self: any, position: Vector3, size: number)
	local wave = makeBall("Wave", 1, Palette.World.Foam, self.folder)
	wave.Position = position
	task.spawn(function()
		animate(0.5, function(alpha)
			local out = 1 - (1 - alpha) ^ 3
			wave.Size = Vector3.one * (1 + (size - 1) * out)
			wave.Transparency = 0.7 + 0.3 * alpha
		end)
		wave:Destroy()
	end)
end

function CastCutscene._cutCamera(self: any, goal: CFrame)
	self.cameraGoal = goal
	self.cameraAt = goal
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
				Offset = atmosphere.Offset,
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
		atmosphere.Offset = 0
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
	Sfx.play("Throw")
	animate(timing.ThrowTime, function(alpha)
		self.rodAngle = -55 + 120 * alpha
	end)

	local look = self.root.CFrame.LookVector
	local from: Vector3 = self.hookPosition
	local ground = self.root.Position + look * timing.CastDistance
	local to = Vector3.new(ground.X, self.waterY, ground.Z)

	self.hanging = false
	self.cameraSpeed = 6
	Sfx.play("LineOut")
	animate(timing.FlightTime, function(alpha)
		local position = from:Lerp(to, alpha) + UP * 4 * alpha * (1 - alpha) * 12
		self.hookPosition = position
		self.cameraGoal = CFrame.lookAt(position - look * 11 + UP * 5, position + look * 4)
	end)

	self:_splash(to, 1)
	Sfx.play("Splash")
	animate(0.4, function(alpha)
		self.hookPosition = to - UP * 3 * alpha
		self.cameraGoal = CFrame.lookAt(to - look * 7 + UP * 4, to)
		self.onFlash(alpha)
	end)
end

-- Sink from the surface to the depth. onDepth gets the current depth in meters.
function CastCutscene.sink(self: any, depth: number, onDepth: (number) -> ())
	local top = self:_shaftPosition(0)
	self.lineTop = top + UP * 10
	self.hookPosition = top - UP * 6
	self.bubblesOn = true
	Sfx.loop("Underwater", self.folder) -- until the cutscene is destroyed
	local bubbling = Sfx.loop("Bubbles", self.folder)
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

	self.cameraSpeed = 6
	follow(0)
	onDepth(0)
	self:_cutCamera(self.cameraGoal)
	task.spawn(animate, 0.4, function(alpha)
		self.onFlash(1 - alpha)
	end)

	local duration = timing.MinSinkTime + (timing.MaxSinkTime - timing.MinSinkTime) * depth / timing.MaxDepth
	animate(duration, function(alpha)
		local currentDepth = depth * ease(alpha, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
		follow(currentDepth)
		onDepth(currentDepth)
	end)
	bubbling:Destroy()
end

-- The dark fish is on the hook. It fights for a moment, side on so players can guess
-- what it is, and the screen turns white.
function CastCutscene.fight(self: any, shadow: Model)
	-- Fish models face -Z, so the mouth is half the model's length in front.
	local reach = shadow:GetExtentsSize().Z / 2
	local hook: Vector3 = self.hookPosition - UP
	-- It stays on the side it bit from.
	local forward = if shadow:GetPivot().X > hook.X then -Vector3.xAxis else Vector3.xAxis
	local center = hook - forward * (reach + 0.5)
	shadow:PivotTo(CFrame.lookAt(center, center + forward))
	local pullBack = math.clamp(reach * 3.2, 24, 40) -- the shaft is 45 studs to each side
	self:_cutCamera(CFrame.lookAt(self.hookPosition + Vector3.new(0, 4, pullBack), self.hookPosition - UP * 2))

	local caughtAt: Vector3 = self.hookPosition
	local grip = shadow:GetPivot()
	Sfx.play("Reel")
	animate(timing.FightTime, function(alpha)
		local time = alpha * timing.FightTime
		local shake = Vector3.new(math.sin(time * 55), math.cos(time * 48), 0) * 0.7 * (1 - alpha * 0.7)
		self.hookPosition = caughtAt + shake
		shadow:PivotTo(grip + shake)
	end)

	animate(timing.FlashTime, function(alpha)
		self.onFlash(alpha)
	end)
	shadow:Destroy()
end

-- Everything in the shaft that the circling camera could end up behind.
function CastCutscene._sceneryNear(self: any, center: Vector3, radius: number): { BasePart }
	local near = {}
	for _, part in self.shaft:GetDescendants() do
		if part:IsA("BasePart") and part.Transparency < 1 and distanceTo(part, center) < radius then
			table.insert(near, part)
		end
	end
	return near
end

-- Fades out the scenery between the camera and the fish, only on this player's screen.
function CastCutscene._clearView(self: any, scenery: { BasePart }, center: Vector3, camera: Vector3, width: number, dt: number)
	for _, part in scenery do
		local goal = 0
		for _, along in { 0.45, 0.7, 1 } do
			-- The view gets narrower towards the camera.
			if distanceTo(part, center:Lerp(camera, along)) < 2 + width * (1 - along) then
				goal = 1
				break
			end
		end
		local now = part.LocalTransparencyModifier
		part.LocalTransparencyModifier = now + (goal - now) * (1 - math.exp(-10 * dt))
	end
end

-- Where the dark shape was, the real fish (a new model) hangs still and the camera circles it.
-- It starts at its normal size and grows by growth, which is 1 for a fish that isn't big.
-- rayColor is for the light behind it. The screen is still white from the fight.
function CastCutscene.reveal(self: any, fish: Model, growth: number, rayColor: Color3)
	self.bobber.Transparency = 1
	self.bait.Transparency = 1
	self.line.Enabled = false

	local size = fish:GetExtentsSize()
	local biggest = math.max(size.X, size.Y, size.Z)
	local fullScale = fish:GetScale()
	local distance = math.min(reveal.Distance.Base + reveal.Distance.PerStud * biggest, reveal.Distance.Max)

	-- Keep all of it, and the camera, between the surface and the floor.
	local top, bottom = self:_shaftPosition(0), self:_shaftPosition(timing.MaxDepth)
	local room = size.Y / 2 + 5
	local hook: Vector3 = self.hookPosition
	local center = Vector3.new(hook.X, math.clamp(hook.Y, bottom.Y + room, top.Y - room), hook.Z)
	self.hookPosition = center -- the bubbles follow it
	self.scenery = self:_sceneryNear(center, distance + 3)

	fish:PivotTo(CFrame.new(center))
	fish.Parent = self.folder

	local raysPart = makePart("Rays", Vector3.one * 0.1, Color3.new(), self.folder)
	raysPart.Transparency = 1
	local rays = Instance.new("BillboardGui")
	rays.Size = UDim2.fromScale(distance * reveal.RaysSize, distance * reveal.RaysSize) -- studs
	rays.LightInfluence = 0
	rays.Parent = raysPart
	local image = Instance.new("ImageLabel")
	image.BackgroundTransparency = 1
	image.Size = UDim2.fromScale(1, 1)
	image.Image = UiStyle.Images.Rays
	image.ImageColor3 = rayColor
	image.ImageTransparency = 0.35
	image.Parent = rays

	-- Fits the fish between the lines of text.
	local across = math.max(size.Y * reveal.ViewPerHeight, math.max(size.X, size.Z) * reveal.ViewPerLength)
	local view = math.deg(2 * math.atan(across / distance))
	self.fieldOfViewGoal = math.clamp(view, reveal.FieldOfView.Min, reveal.FieldOfView.Max)
	self.fieldOfView = self.fieldOfViewGoal

	local time = 0
	local function circle(dt: number)
		time += dt
		local arrived = ease(math.min(time / reveal.ArriveTime, 1), Enum.EasingStyle.Quint, Enum.EasingDirection.Out)
		local away = distance * (reveal.StartDistance + (1 - reveal.StartDistance) * arrived)
		away = math.min(away, 38) -- the walls are at 45
		-- Fish models face -Z, so angle 0 looks at its face.
		local angle = math.rad(reveal.StartAngle + reveal.TurnSpeed * time)
		local direction = Vector3.new(math.sin(angle), reveal.CameraHeight, -math.cos(angle))
		local camera = center + direction * away
		self:_cutCamera(CFrame.lookAt(camera, center))
		self:_clearView(self.scenery, center, camera, biggest / 2, dt)
		raysPart.Position = center - direction.Unit * (biggest / 2 + 1)
		image.Rotation = time * reveal.RaysSpeed
	end
	circle(1) -- long enough to hide what's in the way at once
	time = 0
	self.onStep = circle

	self:burst(center, 26)
	self:wave(center, biggest * 1.6)
	task.spawn(animate, reveal.ClearTime, function(alpha)
		self.onFlash(1 - alpha)
	end)
	if growth > 1 then
		task.spawn(animate, reveal.GrowTime, function(alpha)
			if not self.destroyed then
				fish:ScaleTo(fullScale / growth ^ (1 - ease(alpha, Enum.EasingStyle.Back, Enum.EasingDirection.Out)))
				fish:PivotTo(CFrame.new(center))
			end
		end)
	end
end

function CastCutscene.destroy(self: any)
	if self.destroyed then
		return
	end
	self.onFlash(0)
	self.destroyed = true
	RunService:UnbindFromRenderStep(CAMERA_STEP)
	for _, connection in self.connections do
		connection:Disconnect()
	end
	self:_restoreLighting()
	for _, part in self.scenery do
		part.LocalTransparencyModifier = 0
	end
	self.folder:Destroy()
	self.root.Anchored = self.wasAnchored
	Workspace.CurrentCamera.FieldOfView = self.normalFieldOfView
	Workspace.CurrentCamera.CameraType = Enum.CameraType.Custom
end

return CastCutscene

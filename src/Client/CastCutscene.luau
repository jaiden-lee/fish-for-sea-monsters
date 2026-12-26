--!strict
-- Plays the cast on this player's own screen: rod, hook, camera and water.
-- CastLaunch plays the throw with it, and LuckScene the dice.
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

-- onFlash(alpha) covers the screen: 0 is clear and 1 is fully covered.
function CastCutscene.new(character: Model, hole: Model, onFlash: (number) -> ())
	local root = character:WaitForChild("HumanoidRootPart") :: BasePart
	local landing = hole:WaitForChild("Landing") :: BasePart

	local folder = Instance.new("Folder")
	folder.Name = "FishingCutscene"
	folder.Parent = Workspace

	local self = setmetatable({
		root = root,
		folder = folder,
		landing = landing.Position, -- where the hook hits the water
		scale = 1, -- of everything around the hook. Bigger in deeper layers, see LayerView in GameConfig
		room = GameConfig.LayerView.NormalRoom, -- studs around the hook without scenery
		layerTops = {} :: { Vector3 }, -- middle of the top of every layer the hook falls through
		layerHeight = 0, -- of the last one
		stand = nil :: CFrame?, -- where the character stood before the swing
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
		rod = makePart("Rod", Vector3.new(0.25, 0.25, ROD_LENGTH), Palette.World.WoodDark, folder),
		tip = makePart("RodTip", Vector3.one * 0.2, Color3.new(1, 1, 1), folder),
		lamp = makePart("Lamp", Vector3.one * 0.2, Color3.new(1, 1, 1), folder), -- its light follows the camera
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
	self.lamp.Transparency = 1
	local lampLight = Instance.new("PointLight")
	lampLight.Range = 60
	lampLight.Brightness = 0 -- until it's under water
	lampLight.Parent = self.lamp
	self.lampLight = lampLight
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
	local target = Vector3.new(landing.Position.X, root.Position.Y, landing.Position.Z)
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
	self.bait.Position = self.hookPosition - UP * 1.1 * self.scale

	-- Bubbles rise past the hook and start again from below.
	if self.bubblesOn then
		for _, bubble in self.bubbles do
			local position = bubble.Position + UP * dt * (4 * self.scale + bubble.Size.Y * 5)
			local offset = position.Y - self.hookPosition.Y
			local reach = 22 * self.scale
			if math.abs(offset) > reach then
				position = Vector3.new(position.X, self.hookPosition.Y + (offset + reach) % (2 * reach) - reach, position.Z)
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
		* CFrame.new(math.noise(time, 0.5) * self.shaking * 2 * self.scale, math.noise(0.5, time) * self.shaking * 2 * self.scale, 0)
		* CFrame.Angles(0, 0, math.noise(time, time) * self.shaking * 0.07)
	camera.FieldOfView = self.fieldOfView - self.zoom

	-- Between the hook and the camera, so it lights the side of the fish that you see.
	self.lamp.Position = self.hookPosition:Lerp(self.cameraAt.Position, 0.45) + UP * 4 * self.scale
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
		local bubble = makeBall("BurstBubble", (0.3 + math.random() * 0.7) * self.scale, Palette.World.Foam, self.folder)
		local velocity = Random.new():NextUnitVector() * (8 + math.random() * 16) * self.scale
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

-- A see-through ball of water that grows from the hook and fades. size is in studs, before the scale of the layer.
function CastCutscene.wave(self: any, position: Vector3, size: number)
	local wave = makeBall("Wave", 1, Palette.World.Foam, self.folder)
	wave.Position = position
	task.spawn(function()
		animate(0.5, function(alpha)
			local out = 1 - (1 - alpha) ^ 3
			wave.Size = Vector3.one * (1 + (size - 1) * out) * self.scale
			wave.Transparency = 0.7 + 0.3 * alpha
		end)
		wave:Destroy()
	end)
end

function CastCutscene._cutCamera(self: any, goal: CFrame)
	self.cameraGoal = goal
	self.cameraAt = goal
end

-- Makes the hook and the bubbles fit a deeper, bigger layer.
function CastCutscene.setScale(self: any, scale: number)
	local growth = scale / self.scale
	self.scale = scale
	self.bobber.Size *= growth
	self.bait.Size *= growth
	self.line.Width0 *= growth
	self.line.Width1 *= growth
	for _, bubble in self.bubbles do
		bubble.Size *= growth
		bubble.Position = self.hookPosition + (bubble.Position - self.hookPosition) * growth
	end
end

-- Call this while the screen is white, before the hook falls through the layers. tops has the middle of
-- the top of each one, and height is of the last. Returns when they have loaded, or after a few seconds.
function CastCutscene.enterWater(self: any, tops: { Vector3 }, height: number)
	self.layerTops, self.layerHeight = tops, height
	self.room = GameConfig.Regions[#tops].Room
	local layers = Workspace:WaitForChild("Map"):WaitForChild("FishingLayers")
	local deadline = os.clock() + GameConfig.LayerView.LoadTime
	for index = 1, #tops do
		local name = GameConfig.Regions[index].Layer
		if not layers:WaitForChild(name, math.max(deadline - os.clock(), 0.1)) then
			warn(`{name} didn't load in time`)
		end
	end
end

-- Where the hook stops at a depth in meters, in the last layer.
function CastCutscene.depthPosition(self: any, depth: number): Vector3
	local index, progress = FishingMath.regionProgress(depth)
	return FishingMath.hookPosition(self.layerTops[index], self.layerHeight, index, progress)
end

-- Every region has its own light, RegionLights in GameConfig.
function CastCutscene._setWaterLighting(self: any, depth: number)
	local grade = Lighting:FindFirstChildOfClass("ColorCorrectionEffect")
	local bloom = Lighting:FindFirstChildOfClass("BloomEffect")

	if not self.savedLighting then
		local saved: { [Instance]: { [string]: any } } = {
			[Lighting] = {
				Ambient = Lighting.Ambient,
				OutdoorAmbient = Lighting.OutdoorAmbient,
				Brightness = Lighting.Brightness,
				ColorShift_Top = Lighting.ColorShift_Top,
				EnvironmentDiffuseScale = Lighting.EnvironmentDiffuseScale,
				FogColor = Lighting.FogColor,
				FogStart = Lighting.FogStart,
				FogEnd = Lighting.FogEnd,
			},
		}
		if grade then
			saved[grade] = { Saturation = grade.Saturation, Contrast = grade.Contrast, TintColor = grade.TintColor }
		end
		if bloom then
			saved[bloom] = { Intensity = bloom.Intensity }
		end
		local blur = Lighting:FindFirstChildOfClass("DepthOfFieldEffect")
		if blur then
			saved[blur] = { Enabled = blur.Enabled }
			blur.Enabled = false
		end
		-- An Atmosphere mixes the day sky into everything far away and turns off the plain fog.
		local atmosphere = Lighting:FindFirstChildOfClass("Atmosphere")
		if atmosphere then
			saved[atmosphere] = { Parent = Lighting }
			atmosphere.Parent = nil
		end
		Lighting.EnvironmentDiffuseScale = 0 -- no light from the sky
		self.savedLighting = saved
	end

	local light = FishingMath.lightAt(depth)
	Lighting.Ambient = light.Colors.Shade
	Lighting.OutdoorAmbient = light.Colors.Shade
	Lighting.Brightness = light.Sun
	Lighting.ColorShift_Top = light.Colors.Sun
	Lighting.FogColor = light.Colors.Fog
	Lighting.FogStart = light.FogStart
	Lighting.FogEnd = light.FogEnd
	if grade then
		grade.Saturation = light.Saturation
		grade.Contrast = light.Contrast
		grade.TintColor = light.Colors.Tint
	end
	if bloom then
		bloom.Intensity = light.Bloom
	end
	self.lampLight.Color = light.Colors.Lamp
	self.lampLight.Brightness = light.Lamp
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

-- Bubbles that rise past the hook from now on.
function CastCutscene.addBubbles(self: any, around: Vector3)
	self.hookPosition = around
	self.bubblesOn = true
	for _ = 1, 24 do
		local bubble = makeBall("Bubble", (0.3 + math.random() * 0.7) * self.scale, Palette.World.Foam, self.folder)
		bubble.Transparency = 0.35
		bubble.Position = around + Vector3.new(math.random(-18, 18), math.random(-22, 22), math.random(-22, 10)) * self.scale
		table.insert(self.bubbles, bubble)
	end
end

-- The dark fish is on the hook. It fights for a moment, side on so players can guess
-- what it is, and the screen turns white.
function CastCutscene.fight(self: any, shadow: Model)
	-- Fish models face -Z, so the mouth is half the model's length in front.
	local reach = shadow:GetExtentsSize().Z / 2
	local scale: number = self.scale
	local hook: Vector3 = self.hookPosition - UP * scale
	-- It stays on the side it bit from.
	local forward = if shadow:GetPivot().X > hook.X then -Vector3.xAxis else Vector3.xAxis
	local center = hook - forward * (reach + 0.5 * scale)
	shadow:PivotTo(CFrame.lookAt(center, center + forward))
	local pullBack = math.min(math.max(reach * 3.2, 24 * scale), self.room)
	self:_cutCamera(CFrame.lookAt(self.hookPosition + Vector3.new(0, 4 * scale, pullBack), self.hookPosition - UP * 2 * scale))

	local caughtAt: Vector3 = self.hookPosition
	local grip = shadow:GetPivot()
	Sfx.play("Reel")
	animate(timing.FightTime, function(alpha)
		local time = alpha * timing.FightTime
		local shake = Vector3.new(math.sin(time * 55), math.cos(time * 48), 0) * 0.7 * scale * (1 - alpha * 0.7)
		self.hookPosition = caughtAt + shake
		shadow:PivotTo(grip + shake)
	end)

	-- Fully white for a moment, so nobody misses it.
	animate(timing.FlashTime, function(alpha)
		self.onFlash(alpha)
	end)
	shadow:Destroy()
	task.wait(timing.FlashHoldTime)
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
	local scale: number = self.scale
	local distance = math.min(reveal.Distance.Base * scale + reveal.Distance.PerStud * biggest, reveal.Distance.Max * scale)
	local center: Vector3 = self.hookPosition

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
		away = math.min(away, self.room - 2)
		-- Fish models face -Z, so angle 0 looks at its face.
		local angle = math.rad(reveal.StartAngle + reveal.TurnSpeed * time)
		local direction = Vector3.new(math.sin(angle), reveal.CameraHeight, -math.cos(angle))
		local camera = center + direction * away
		self:_cutCamera(CFrame.lookAt(camera, center))
		raysPart.Position = center - direction.Unit * (biggest / 2 + 1)
		image.Rotation = time * reveal.RaysSpeed
	end
	circle(0)
	self.onStep = circle

	self:burst(center, 26)
	self:wave(center, biggest * 1.6 / scale)
	task.spawn(animate, reveal.ClearTime, function(alpha)
		self.onFlash(1 - ease(alpha, Enum.EasingStyle.Quad, Enum.EasingDirection.In))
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
	self.folder:Destroy()
	if self.stand then
		self.root.CFrame = self.stand
	end
	self.root.Anchored = self.wasAnchored
	Workspace.CurrentCamera.FieldOfView = self.normalFieldOfView
	Workspace.CurrentCamera.CameraType = Enum.CameraType.Custom
end

return CastCutscene

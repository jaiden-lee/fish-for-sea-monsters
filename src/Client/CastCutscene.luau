--!strict
-- Plays the cast on this player's own screen: rod, hook, camera and water.
-- CastLaunch plays the throw with it, and LuckScene the dice.
-- Nothing here is seen by other players, so casts never get in each other's way.

local GuiService = game:GetService("GuiService")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared.GameConfig)
local FishingMath = require(Shared.FishingMath)
local Palette = require(Shared.Palette)
local RodModel = require(Shared:WaitForChild("RodModel"))
local Sounds = require(Shared:WaitForChild("Sounds"))
local LayerLoader = require(script.Parent:WaitForChild("LayerLoader"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local UiStyle = require(script.Parent:WaitForChild("UiStyle"))
local Vfx = require(script.Parent:WaitForChild("Vfx"))

local CAMERA_STEP = "FishingCamera"
local UP = Vector3.yAxis

local timing = GameConfig.Fishing
local reveal = GameConfig.CatchReveal
local lineSettings = GameConfig.CastLine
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

-- Moves an offset like a weight on a spring. Exact for any frame time, so it's the same at every frame rate.
-- damping has to be below 1. Returns the new offset and velocity.
local function spring(offset: Vector3, velocity: Vector3, goal: Vector3, damping: number, dt: number): (Vector3, Vector3)
	local speed = lineSettings.Bounce * 2 * math.pi
	local swing = speed * math.sqrt(1 - damping * damping)
	local slowing = damping * speed
	local fade = math.exp(-slowing * dt)
	local cos, sin = math.cos(swing * dt), math.sin(swing * dt)
	local from = offset - goal
	return goal + (from * cos + (velocity + from * slowing) * (sin / swing)) * fade,
		(velocity * cos - (velocity * slowing + from * speed * speed) * (sin / swing)) * fade
end

local function limit(offset: Vector3, longest: number): Vector3
	return if offset.Magnitude > longest then offset.Unit * longest else offset
end

-- A Beam bends along the X axis of its attachments, so this turns X to a direction.
local function xAlong(direction: Vector3): CFrame
	local up = if math.abs(direction.Unit.Y) > 0.95 then Vector3.zAxis else UP
	return CFrame.lookAlong(Vector3.zero, direction, up) * CFrame.Angles(0, math.pi / 2, 0)
end

-- The bobber of the player's own rod.
local function makeFloat(parent: Instance): Model
	local float = RodModel.makeBobber(Players.LocalPlayer:GetAttribute("EquippedRod") :: string?)
	float.Parent = parent
	return float
end

-- The player's own rod, without its hanging line. The second value is its main part, seen from the grip.
local function makeRod(parent: Instance): (Model, CFrame)
	local rod = RodModel.make(Players.LocalPlayer:GetAttribute("EquippedRod") :: string?, false)
	local main = rod.PrimaryPart :: BasePart
	main.Anchored = true -- all other parts are welded to it
	rod.Parent = parent
	return rod, rod:GetPivot():ToObjectSpace(main.CFrame)
end

-- onFlash(alpha) covers the screen: 0 is clear and 1 is fully covered.
function CastCutscene.new(character: Model, hole: Model, onFlash: (number) -> ())
	local root = character:WaitForChild("HumanoidRootPart") :: BasePart
	local landing = hole:WaitForChild("Landing") :: BasePart

	local folder = Instance.new("Folder")
	folder.Name = "FishingCutscene"
	folder.Parent = Workspace
	local rod, rodOffset = makeRod(folder)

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
		landed = false, -- the hook is in the water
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
		savedLighting = nil :: { [Instance]: { [string]: any } }?,
		connections = {} :: { RBXScriptConnection },
		rod = rod,
		rodOffset = rodOffset,
		lastTip = nil :: Vector3?,
		swing = Vector3.zero, -- how far the hanging hook is from right below the tip
		swingVelocity = Vector3.zero,
		lineMiddle = nil :: Vector3?, -- in the last frame. nil makes the line start over
		bow = Vector3.zero, -- how far the middle of the line is from straight
		bowVelocity = Vector3.zero,
		tip = makePart("RodTip", Vector3.one * 0.2, Color3.new(1, 1, 1), folder),
		lamp = makePart("Lamp", Vector3.one * 0.2, Color3.new(1, 1, 1), folder), -- its light follows the camera
		bobber = makePart("Hook", Vector3.one * 0.8, Color3.new(1, 1, 1), folder), -- invisible. Effects follow it, and its size is the size of the float
		float = makeFloat(folder), -- the bobber you see
		floatUp = UP, -- where its top points
		floatTurn = 0, -- radians around the line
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
	self.bobber.Transparency = 1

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
	line.Segments = lineSettings.Segments
	line.Parent = self.bobber
	self.line = line
	self.tipAttachment = tipAttachment
	self.hookAttachment = hookAttachment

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
	local direction = (UP * math.cos(angle) + root.CFrame.LookVector * math.sin(angle)).Unit
	-- The rod's top is up, its reel in front (-Z) and its crank on the right.
	local right = root.CFrame.RightVector
	local grip = CFrame.fromMatrix(base, right, direction, right:Cross(direction))
	self.rod.PrimaryPart.CFrame = grip * self.rodOffset
	local tip = grip * RodModel.TIP
	self.tip.Position = self.lineTop or tip

	-- Hook
	if self.hanging then
		self:_swingHook(tip, dt)
	end
	self.bobber.CFrame = CFrame.new(self.hookPosition) -- not Position, or effects on it stay behind
	self:_moveFloat(dt)
	self:_bendLine(dt)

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

-- With Reduce Motion the line settles almost without bouncing.
local function lineDamping(): number
	return math.min(1 - (1 - lineSettings.Damping) * CastCutscene.effectAmount(), 0.98)
end

-- Before the throw the hook hangs from the tip, and stays behind when the rod moves.
function CastCutscene._swingHook(self: any, tip: Vector3, dt: number)
	local moved = tip - (self.lastTip or tip)
	self.lastTip = tip
	local behind = Vector3.new(moved.X, 0, moved.Z) * lineSettings.HangLag * CastCutscene.effectAmount()
	local swing, velocity = spring(self.swing - behind, self.swingVelocity, Vector3.zero, lineDamping(), dt)
	swing = limit(swing, lineSettings.HangSwing)
	self.swing, self.swingVelocity = swing, velocity
	-- It swings on a circle, so the line keeps its length.
	local down = math.sqrt(lineSettings.HangLength ^ 2 - swing:Dot(swing))
	self.hookPosition = tip + swing - UP * down
end

-- The bobber hangs from the line, and rights itself in the water.
function CastCutscene._moveFloat(self: any, dt: number)
	local toRod: Vector3 = self.tip.Position - self.hookPosition
	local goal = if self.landed or toRod.Magnitude < 0.01 then UP else toRod.Unit
	if self.lineTop then
		local sway = math.rad(lineSettings.FloatSway) * CastCutscene.effectAmount()
		local time = os.clock() * lineSettings.DeepSway
		goal = Vector3.new(math.sin(time) * sway, 1, math.cos(time * 0.7) * sway).Unit
		self.floatTurn += dt * lineSettings.FloatSpin * 2 * math.pi
	end
	local up = self.floatUp:Lerp(goal, 1 - math.exp(-lineSettings.FloatTurnSpeed * dt))
	up = if up.Magnitude > 0.05 then up.Unit else goal -- it can't turn through its own middle
	self.floatUp = up

	local size = self.bobber.Size.X * lineSettings.FloatScale
	if math.abs(self.float:GetScale() - size) > 0.001 then
		self.float:ScaleTo(size)
	end
	-- Its front looks away from the player, so the hook shows from the side.
	local side = self.root.CFrame.RightVector
	side = side - up * side:Dot(up)
	local right = if side.Magnitude > 0.05 then side.Unit else self.root.CFrame.LookVector
	self.float:PivotTo(CFrame.fromMatrix(self.hookPosition, right, up) * CFrame.Angles(0, self.floatTurn, 0))
	self.hookAttachment.Position = up * self.float:GetAttribute("Top") * size
end

-- Hides the bobber and the line, before the fish shows.
function CastCutscene.hideHook(self: any)
	for _, part in self.float:GetChildren() do
		if part:IsA("BasePart") then
			part.Transparency = 1
		end
	end
	self.line.Enabled = false
end

-- Bends the line between the tip and the hook. Its middle is on a spring and stays behind when the line moves.
function CastCutscene._bendLine(self: any, dt: number)
	local from: Vector3, to: Vector3 = self.tip.Position, self.hookPosition + self.hookAttachment.Position
	local straight = to - from
	local length = straight.Magnitude
	if length < 0.01 then
		return
	end

	local goal: Vector3
	if self.lineTop then
		-- The camera looks along Z here, so it bends to the side.
		local sway = math.sin(os.clock() * lineSettings.DeepSway) * CastCutscene.effectAmount()
		goal = Vector3.xAxis * length * lineSettings.DeepBow * (1 + sway) / 2
	elseif self.hanging then
		goal = -self.root.CFrame.LookVector * length * lineSettings.HangBow
	elseif self.landed then
		goal = -UP * length * lineSettings.WaterSag
	else
		goal = UP * length * lineSettings.FlyBow
	end

	local middle = (from + to) / 2
	if self.lineMiddle then
		local moved: Vector3 = middle - self.lineMiddle
		local along = straight / length
		local behind = (moved - along * moved:Dot(along)) * lineSettings.Lag * CastCutscene.effectAmount()
		local bow, velocity = spring(self.bow - behind, self.bowVelocity, goal, lineDamping(), dt)
		self.bow, self.bowVelocity = limit(bow, length * lineSettings.MaxBow), velocity
	else
		self.bow, self.bowVelocity = goal, Vector3.zero
	end
	self.lineMiddle = middle

	-- A Beam is a curve with two control points, each CurveSize studs from its end: ahead of the first attachment,
	-- and behind the second. The middle of the curve moves 3/4 as far as they do.
	local push = self.bow / 0.75
	local first, second = straight / 3 + push, straight / 3 - push
	self.tipAttachment.CFrame = xAlong(first)
	self.hookAttachment.CFrame = xAlong(second) + self.hookAttachment.Position
	self.line.CurveSize0 = first.Magnitude
	self.line.CurveSize1 = second.Magnitude
end

-- Call this when the hook jumps to another place, or the line would whip after it.
function CastCutscene.resetLine(self: any)
	self.lineMiddle = nil
end

-- Turns per second, or nil for its normal slow turning.
function CastCutscene.setReelSpeed(self: any, speed: number?)
	self.rod:SetAttribute("ReelSpeed", speed)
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

-- Plays an effect at the size of the layer. It goes away with the cutscene.
function CastCutscene.effect(self: any, name: string, at: Vector3 | CFrame, options: Vfx.Options?)
	local given: Vfx.Options = options or {}
	Vfx.play(name, at, {
		Scale = (given.Scale or 1) * self.scale,
		Amount = given.Amount,
		Color = given.Color,
		On = given.On,
		Parent = self.folder,
	})
end

function CastCutscene._cutCamera(self: any, goal: CFrame)
	self.cameraGoal = goal
	self.cameraAt = goal
end

-- Makes the hook fit a deeper, bigger layer.
function CastCutscene.setScale(self: any, scale: number)
	local growth = scale / self.scale
	self.scale = scale
	self.bobber.Size *= growth
	self.line.Width0 *= growth
	self.line.Width1 *= growth
end

-- Call this while the screen is white, before the hook falls through the layers. tops has the middle of
-- the top of each one, and height is of the last. Returns when they can be shown, or after a few seconds.
function CastCutscene.enterWater(self: any, tops: { Vector3 }, height: number)
	self.layerTops, self.layerHeight = tops, height
	self.room = GameConfig.Regions[#tops].Room
	local deadline = os.clock() + GameConfig.LayerView.LoadTime
	for index = 1, #tops do
		local name = GameConfig.Regions[index].Layer
		if not LayerLoader.waitFor(name, deadline) then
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

-- The dark fish is on the hook, side on so players can guess what it is. It pulls harder and
-- harder while the reel winds in. Then the screen turns white and everything is quiet.
-- pullsWater is for the rarest ones.
function CastCutscene.fight(self: any, shadow: Model, pullsWater: boolean)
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
	Sfx.play("Fight")
	Sfx.play("ReelIn")
	Sfx.fadeMusic(0, 0.4)
	self:setReelSpeed(lineSettings.ReelIn)
	local effects = { Vfx.start("Thrash", self.bobber, { Scale = scale }) }
	if pullsWater then
		table.insert(effects, Vfx.start("PullIn", self.bobber, { Scale = scale }))
	end
	local wide: number = self.fieldOfViewGoal
	local close = wide * (1 - (1 - timing.FightZoom) * CastCutscene.effectAmount())
	local tug, pulledAt, strength = 1, 0, 0
	animate(timing.FightTime, function(alpha)
		local time = alpha * timing.FightTime
		if timing.Tugs[tug] and time >= timing.Tugs[tug] then
			strength = tug / #timing.Tugs
			pulledAt = time
			tug += 1
			Sfx.moment("Tug", 0.4 + 0.6 * strength, 1.2 - 0.3 * strength)
			self:shake(timing.TugShake * strength, 5 * strength)
			self:effect("Bite", caughtAt, { Scale = 0.3 + 0.3 * strength })
		end
		-- A pull drags it down and back, and it springs up again.
		local pull = strength * math.exp(-9 * (time - pulledAt))
		local shake = Vector3.new(math.sin(time * 55), math.cos(time * 48), 0) * (0.15 + 0.4 * alpha) * scale
		shake -= (forward * 0.6 + UP) * 2.2 * pull * scale
		self.hookPosition = caughtAt + shake
		shadow:PivotTo(grip + shake)
		self.fieldOfViewGoal = wide + (close - wide) * alpha
	end)

	-- Fully white for a moment, so nobody misses it.
	Sfx.moment("Haul")
	animate(timing.FlashTime, function(alpha)
		self.onFlash(alpha)
	end)
	-- Only the whoosh of Haul is left, so the hit after it feels bigger.
	for _, name in { "Fight", "ReelIn", "BiteBoom", "Splash" } do
		Sfx.stop(name, 0.15)
	end
	self.hookPosition = caughtAt
	self.fieldOfViewGoal = wide
	shadow:Destroy()
	for _, effect in effects do
		effect.stop()
	end
	self:setReelSpeed(nil)
	task.wait(timing.FlashHoldTime)
end

-- Where the dark shape was, the real fish (a new model) hangs still and the camera circles it.
-- It starts at its normal size and grows by growth, which is 1 for a fish that isn't big.
-- glow is its mutation or rarity color. The screen is still white from the fight or from CatchShow.
-- around, if there is one, runs every frame and moves what CatchShow left around the fish.
function CastCutscene.reveal(self: any, fish: Model, growth: number, rarity: string, glow: Color3, around: ((number) -> ())?, weather: string)
	self:hideHook()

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
	image.ImageColor3 = glow:Lerp(Palette.Ui.Text, 0.5)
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
		if around then
			around(dt)
		end
	end
	circle(0)
	self.onStep = circle

	-- The big hit, right as the white clears.
	local impact = reveal.Impact[rarity]
	Sfx.moment("Catch", impact)
	for _, extra in Sounds.CatchExtras[rarity] or {} do
		Sfx.moment(extra)
	end
	if growth > 1.35 then -- Big and up
		Sfx.moment("Grow", math.min(0.6 + 0.2 * growth, 1.3))
	end
	self:shake(reveal.ImpactShake * impact, reveal.ImpactZoom * impact)
	task.delay(reveal.MusicBack, function()
		if not self.destroyed then
			Sfx.fadeMusic(Sounds.Music.SceneVolume, 1.5)
		end
	end)

	local effectScale = biggest * reveal.EffectPerStud
	task.delay(reveal.EffectDelay, function()
		if not self.destroyed then
			Vfx.play(`Catch{rarity}`, center, { Scale = effectScale, Color = glow, Parent = self.folder })
			if GameConfig.WeatherMutations[weather] then
				Vfx.play(`Catch{weather}`, center, { Scale = effectScale, Color = Palette.Mutation[weather], Parent = self.folder })
			end
			local shine = reveal.Shine[rarity]
			if shine then
				Vfx.start(shine, self.bobber, { Scale = effectScale, Color = glow })
			end
		end
	end)
	task.spawn(animate, reveal.ClearTime, function(alpha)
		self.onFlash(1 - ease(alpha, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut))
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
	Sfx.fadeAll(Sounds.LeaveFade, self.folder) -- the catch and the water die out softly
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

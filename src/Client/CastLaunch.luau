--!strict
-- The first half of a cast: a big swing, the hook shoots off with the camera racing after it,
-- crashes into the water, plunges down and brakes hard. LuckScene takes over from there.
-- The numbers are CastLaunch in GameConfig, and CastLine for the line, bobber and reel.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local FishingMath = require(Shared:WaitForChild("FishingMath"))
local Palette = require(Shared:WaitForChild("Palette"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local Vfx = require(script.Parent:WaitForChild("Vfx"))

local UP = Vector3.yAxis
local LINE_ABOVE = 180 -- studs of line above the hook under water, more than the camera sees
local FEET = CFrame.new(0, -3, 0) -- from the middle of the character

local settings = GameConfig.CastLaunch
local lineSettings = GameConfig.CastLine

local CastLaunch = {}

local function lerp(from: number, to: number, alpha: number): number
	return from + (to - from) * alpha
end

local function ease(alpha: number, style: Enum.EasingStyle, direction: Enum.EasingDirection): number
	return TweenService:GetValue(alpha, style, direction)
end

-- Calls onStep with 0 to 1 and the frame time, every frame, and returns when it's done.
local function animate(duration: number, onStep: (number, number) -> ())
	local elapsed = 0
	while elapsed < duration do
		local dt = RunService.PreRender:Wait()
		elapsed += dt
		onStep(math.min(elapsed / duration, 1), dt)
	end
end

local lineMesh = ReplicatedStorage:WaitForChild("VfxMeshes"):WaitForChild("SpeedLine") :: MeshPart

local function makeLine(parent: Instance): MeshPart
	local line = lineMesh:Clone()
	line.Color = Palette.World.Foam
	line.Material = Enum.Material.Neon -- stays bright in dark water
	line.Parent = parent
	return line
end

-- Long thin needles that stand still in the world, so they streak past the camera.
-- Returns a function that moves them along with the hook. scale makes everything bigger, for deeper layers.
local function speedLines(folder: Instance): (Vector3, Vector3, number, number, number) -> ()
	local lines = {}
	for index = 1, settings.Lines do
		lines[index] = {
			Mesh = makeLine(folder),
			Along = (math.random() * 2 - 1) * settings.LineReach,
			Angle = math.random() * math.pi * 2,
			Radius = lerp(settings.LineInner, settings.LineOuter, math.random()),
		}
	end
	return function(center: Vector3, direction: Vector3, speed: number, dt: number, scale: number)
		local up = if math.abs(direction.Y) > 0.95 then Vector3.xAxis else UP
		local frame = CFrame.lookAt(center, center + direction, up)
		local scaledSpeed = speed / scale
		local strength = math.clamp(scaledSpeed / settings.FullSpeed, 0, 1)
		local size = Vector3.new(settings.LineWidth, 1 + settings.LineLength * strength, settings.LineWidth) * scale
		local eye = frame:PointToObjectSpace((Workspace.CurrentCamera :: Camera).CFrame.Position) / scale
		for _, line in lines do
			line.Along -= scaledSpeed * dt
			if line.Along < -settings.LineReach then
				line.Along = settings.LineReach - (-line.Along) % settings.LineReach
				line.Angle = math.random() * math.pi * 2
			end
			local offset = Vector3.new(math.cos(line.Angle) * line.Radius, math.sin(line.Angle) * line.Radius, -line.Along)
			line.Mesh.Size = size
			-- One that would pass right by the camera is left out, or it fills half the screen.
			local gap = Vector2.new(offset.X - eye.X, offset.Y - eye.Y).Magnitude
			local shown = math.clamp((gap - settings.LineGap) / settings.LineGap, 0, 1)
			line.Mesh.Transparency = 1 - 0.7 * strength * shown
			line.Mesh.CFrame = frame * CFrame.new(offset * scale) * CFrame.Angles(-math.pi / 2, 0, 0) -- its top is the front
		end
	end
end

local function removeLines(folder: Instance)
	for _, child in folder:GetChildren() do
		if child.Name == "SpeedLine" then
			child:Destroy()
		end
	end
end

-- The glowing tail behind the hook.
local function addTrail(bobber: BasePart): Trail
	local top, bottom = Instance.new("Attachment"), Instance.new("Attachment")
	top.Position = UP * 0.7
	bottom.Position = -UP * 0.7
	top.Parent = bobber
	bottom.Parent = bobber
	local trail = Instance.new("Trail")
	trail.Attachment0 = top
	trail.Attachment1 = bottom
	trail.FaceCamera = true
	trail.LightInfluence = 0
	trail.Lifetime = settings.TrailTime
	trail.Color = ColorSequence.new(Palette.Pearl, Palette.Lure)
	trail.Transparency = NumberSequence.new(0.1, 1)
	trail.WidthScale = NumberSequence.new(1, 0)
	trail.Parent = bobber
	return trail
end

-- Swings the rod and follows the hook until it's in the water. Ends with a white screen.
function CastLaunch.throw(cutscene: any)
	local root: BasePart = cutscene.root
	local folder: Folder = cutscene.folder
	local bobber: BasePart = cutscene.bobber
	local stand = root.CFrame
	cutscene.stand = stand -- put back if the cast is cut short
	local look = stand.LookVector
	local effect = cutscene.effectAmount()
	local normalView: number = cutscene.normalFieldOfView

	local function lean(degrees: number)
		root.CFrame = stand * FEET * CFrame.Angles(math.rad(degrees), 0, 0) * FEET:Inverse()
	end

	-- Wind-up: the camera comes in close and everything tightens.
	cutscene:setReelSpeed(lineSettings.ReelWindUp)
	cutscene.cameraSpeed = 6
	cutscene.cameraGoal = CFrame.lookAt((stand * CFrame.new(5, 0.5, 9)).Position, (stand * CFrame.new(-1, 4, -5)).Position)
	cutscene.fieldOfViewGoal = normalView - settings.WindUpZoom * effect
	animate(settings.WindUpTime, function(alpha)
		local back = ease(alpha, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
		cutscene.rodAngle = lerp(35, -settings.SwingBack, back)
		lean(settings.LeanBack * back)
		cutscene:shake(0.2 * alpha * alpha, 0)
	end)

	Sfx.play("Throw")
	-- The crescent lies flat, so turn it up, next to the player.
	cutscene:effect("RodSwing", stand * CFrame.new(1.5, 1, 0) * CFrame.Angles(0, 0, math.rad(90)))
	animate(settings.SwingTime, function(alpha)
		cutscene.rodAngle = lerp(-settings.SwingBack, settings.SwingForward, alpha)
		lean(lerp(settings.LeanBack, -settings.LeanForward, alpha))
	end)

	-- Release
	local from: Vector3 = cutscene.hookPosition
	local to: Vector3 = cutscene.landing
	local corner = from:Lerp(to, 0.65) + UP * settings.ArcHeight
	cutscene.hanging = false
	cutscene:setReelSpeed(lineSettings.ReelOut) -- until it brakes under water
	bobber.Size = Vector3.one * settings.HookSize
	addTrail(bobber)
	Sfx.play("LineOut")
	Sfx.play("DieBoom")
	cutscene.fieldOfViewGoal = normalView + settings.FlightZoom * effect
	cutscene.fieldOfView = normalView + settings.FlightZoom * effect * 0.6
	cutscene:shake(settings.ReleaseShake, 0)
	local away = CFrame.lookAt(from, corner) * CFrame.Angles(-math.pi / 2, 0, 0) -- its top points where the hook goes
	cutscene:effect("CastRelease", away)
	local tail = Vfx.start("HookTrail", bobber)

	-- The camera starts behind and has to catch up, so the hook really shoots away.
	cutscene.cameraSpeed = settings.ChaseSpeed
	local moveLines = speedLines(folder)
	local last = from
	animate(settings.FlightTime, function(alpha, dt)
		local position = from:Lerp(corner, alpha):Lerp(corner:Lerp(to, alpha), alpha)
		local moved = position - last
		last = position
		cutscene.hookPosition = position
		if moved.Magnitude < 0.01 then
			return
		end
		local direction = moved.Unit
		cutscene.cameraGoal = CFrame.lookAt(position - direction * 9 + UP * 2.5, position + direction * 8)
		cutscene:shake(settings.FlightShake, 0)
		moveLines(position, direction, moved.Magnitude / dt, dt, 1)
	end)
	removeLines(folder)
	tail.stop()

	-- The hook hits the water, and the camera dives in after it.
	cutscene.landed = true
	Sfx.play("Splash")
	Sfx.play("DieBoom", 1.3, 0.8)
	cutscene:shake(settings.SplashShake, 10)
	cutscene:effect("CastSplash", to)
	cutscene.cameraSpeed = 14
	cutscene.cameraGoal = CFrame.lookAt(to - look * 9 + UP * 7, to - UP * 2)
	local diveTime = settings.DiveTime + lineSettings.ExtraDiveTime
	animate(diveTime, function(alpha)
		local time = alpha * diveTime
		local height: number
		if time < lineSettings.BobTime then
			-- Down, up above the water, and back to it.
			local wave = -math.sin(time / lineSettings.BobTime * math.pi * 2)
			height = wave * effect * (if wave < 0 then lineSettings.DipDepth else lineSettings.PopHeight)
		else
			height = -5 * (time - lineSettings.BobTime) / (diveTime - lineSettings.BobTime)
		end
		cutscene.hookPosition = to + UP * height
		cutscene.onFlash(math.max((time - lineSettings.ExtraDiveTime) / settings.DiveTime, 0) ^ 4) -- the splash shows first
	end)
	root.CFrame = stand
end

-- Every region the hook falls through, from the top of the water to where it stops.
type Stretch = { From: Vector3, To: Vector3, FromDepth: number, ToDepth: number, FromScale: number, ToScale: number }

local function stretchesTo(cutscene: any, depth: number): { Stretch }
	local tops: { Vector3 } = cutscene.layerTops
	local stretches = {}
	for index, top in tops do
		local isLast = index == #tops
		local scale = FishingMath.layerScale(index)
		stretches[index] = {
			From = if index == 1 then top - UP * 6 else top,
			To = if isLast then cutscene:depthPosition(depth) else tops[index + 1],
			FromDepth = GameConfig.Regions[index].StartDepth,
			ToDepth = if isLast then depth else GameConfig.Regions[index + 1].StartDepth,
			FromScale = if index == 1 then scale else FishingMath.layerScale(index - 1),
			ToScale = scale,
		}
	end
	return stretches
end

-- Shoots down from the surface to the depth, through every region on the way.
-- onDepth gets the current depth in meters. Call enterWater of the cutscene first.
function CastLaunch.plunge(cutscene: any, depth: number, onDepth: (number) -> ())
	local folder: Folder = cutscene.folder
	local bobber: BasePart = cutscene.bobber
	local effect = cutscene.effectAmount()
	local normalView: number = cutscene.normalFieldOfView
	local stretches = stretchesTo(cutscene, depth)
	local top = stretches[1].From
	cutscene.hookPosition = top
	Sfx.loop("Underwater", folder) -- until the cutscene is destroyed
	local bubbling = Sfx.loop("Bubbles", folder)

	-- The hook jumps to the water below the map, and its tail must not stretch along with it.
	local trail = bobber:FindFirstChildOfClass("Trail")
	if trail then
		trail.Enabled = false
		trail:Clear()
	end

	-- done is 0 at the surface, 1 at the bottom of the first region, and #stretches where it stops.
	local function placeHook(done: number): Vector3
		local index = math.clamp(math.floor(done) + 1, 1, #stretches)
		local stretch, alpha = stretches[index], done - (index - 1)
		local currentDepth = lerp(stretch.FromDepth, stretch.ToDepth, alpha)
		local hook = stretch.From:Lerp(stretch.To, alpha)
		cutscene:setScale(lerp(stretch.FromScale, stretch.ToScale, alpha))
		cutscene.hookPosition = hook
		cutscene.lineTop = hook + UP * LINE_ABOVE
		cutscene:_setWaterLighting(currentDepth)
		onDepth(currentDepth)
		return hook
	end

	-- fast is 1 at full speed and 0 when it stops. The camera looks down after the hook,
	-- and swings level as it slows down.
	local function placeCamera(hook: Vector3, fast: number)
		local scale: number = cutscene.scale
		local away = Vector3.new(0, 4, 24):Lerp(Vector3.new(0, 19, 8), fast)
		local camera = hook + away * scale
		camera = Vector3.new(camera.X, math.min(camera.Y, top.Y + 4), camera.Z)
		cutscene:_cutCamera(CFrame.lookAt(camera, hook - UP * lerp(2, 14, fast) * scale))
		cutscene.fieldOfView = normalView + settings.PlungeZoom * effect * fast
		cutscene.fieldOfViewGoal = cutscene.fieldOfView
	end

	local moveLines = speedLines(folder)
	local goal = stretches[#stretches].To
	local deep = math.min((top - goal).Magnitude / settings.FullPlungeDepth, 1) -- a short way down doesn't need to look down
	local last = placeHook(0)
	cutscene:resetLine()
	local region = 1
	local tail = Vfx.start("PlungeTrail", bobber, { Scale = cutscene.scale })
	placeCamera(last, deep)
	Sfx.play("Lunge", 1.4, 0.8)
	task.spawn(animate, settings.ClearTime, function(alpha)
		cutscene.onFlash(1 - alpha)
	end)

	local _, progress = FishingMath.regionProgress(depth)
	local duration = settings.MinPlungeTime + settings.PlungeTimePerRegion * (#stretches - 1 + progress)
	animate(duration, function(alpha, dt)
		local done = #stretches * (1 - (1 - alpha) ^ settings.PlungeSlowdown)
		local hook = placeHook(done)
		local entered = math.min(math.floor(done) + 1, #stretches)
		if entered > region then
			region = entered
			-- It falls along with the hook. If it stayed behind, the camera would fly through it.
			cutscene:effect("RegionGate", bobber.Position, { Color = GameConfig.Regions[region].Water:Lerp(Palette.World.Foam, 0.35), On = bobber })
			tail.stop()
			tail = Vfx.start("PlungeTrail", bobber, { Scale = cutscene.scale })
		end
		local speed = (last - hook).Magnitude / dt
		last = hook
		local fast = (1 - alpha ^ 3) * deep
		placeCamera(hook, fast)
		cutscene:shake(settings.FlightShake * fast, 0)
		moveLines(hook, -UP, speed, dt, cutscene.scale)
		if trail and not trail.Enabled then
			trail.Enabled = true
		end
	end)
	removeLines(folder)
	tail.stop()
	bubbling:Destroy()

	-- It stops so hard that the line pulls it back up a bit.
	local scale: number = cutscene.scale
	Sfx.play("DieBoom", 1.2, 0.7)
	cutscene:shake(settings.BrakeShake, 9)
	cutscene:effect("HookBrake", last)
	cutscene:effect("BubbleBurst", last, { Amount = settings.BrakeAmount })
	-- What drifts through the water here, until the player is back at the surface. "1_CoralReef" plays CoralReef.
	Vfx.start((GameConfig.Regions[#stretches].Layer:gsub("^%d+_", "")), bobber, { Scale = scale })
	Vfx.start("WaterBubbles", bobber, { Scale = scale })
	animate(settings.BrakeTime, function(alpha)
		cutscene.hookPosition = last + UP * math.sin(alpha * math.pi) * 3 * scale * (1 - alpha)
		bobber.Size = Vector3.one * lerp(settings.HookSize, settings.HookRestSize, alpha) * scale
	end)
	cutscene.hookPosition = last
	cutscene:setReelSpeed(0) -- until the fish fights
	if trail then
		trail.Enabled = false
	end
end

return CastLaunch

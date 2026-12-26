--!strict
-- The first half of a cast: a big swing, the hook shoots off with the camera racing after it,
-- crashes into the water, plunges down and brakes hard. LuckScene takes over from there.
-- The numbers are CastLaunch in GameConfig.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local Palette = require(Shared:WaitForChild("Palette"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))

local UP = Vector3.yAxis
local FEET = CFrame.new(0, -3, 0) -- from the middle of the character

local settings = GameConfig.CastLaunch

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

local function makeBlock(name: string, color: Color3, parent: Instance): Part
	local block = Instance.new("Part")
	block.Name = name
	block.Color = color
	block.Material = Enum.Material.Neon -- stays bright in dark water
	block.Anchored = true
	block.CanCollide = false
	block.CanQuery = false
	block.CanTouch = false
	block.CastShadow = false
	block.Parent = parent
	return block
end

-- A small cube that flies off and shrinks away.
local function spark(folder: Instance, position: Vector3, velocity: Vector3, gravity: number)
	local colors = { Palette.World.Foam, Palette.Pearl, Palette.Butter }
	local block = makeBlock("Spark", colors[math.random(#colors)], folder)
	local size = 0.25 + math.random() * 0.45
	local duration = 0.3 + math.random() * 0.4
	local turn = CFrame.Angles(math.random() * 6, math.random() * 6, 0)
	block.Size = Vector3.one * size
	block.CFrame = turn + position
	task.spawn(function()
		animate(duration, function(alpha)
			local time = alpha * duration
			block.Size = Vector3.one * math.max(size * (1 - alpha), 0.05)
			block.CFrame = turn + position + velocity * time - UP * gravity * time * time / 2
		end)
		block:Destroy()
	end)
end

-- Long thin blocks that stand still in the world, so they streak past the camera.
-- Returns a function that moves them along with the hook.
local function speedLines(folder: Instance): (Vector3, Vector3, number, number) -> ()
	local lines = {}
	for index = 1, settings.Lines do
		lines[index] = {
			Block = makeBlock("SpeedLine", Palette.World.Foam, folder),
			Along = (math.random() * 2 - 1) * settings.LineReach,
			Angle = math.random() * math.pi * 2,
			Radius = lerp(settings.LineInner, settings.LineOuter, math.random()),
		}
	end
	return function(center: Vector3, direction: Vector3, speed: number, dt: number)
		local up = if math.abs(direction.Y) > 0.95 then Vector3.xAxis else UP
		local frame = CFrame.lookAt(center, center + direction, up)
		local strength = math.clamp(speed / settings.FullSpeed, 0, 1)
		local size = Vector3.new(settings.LineWidth, settings.LineWidth, 1 + settings.LineLength * strength)
		for _, line in lines do
			line.Along -= speed * dt
			if line.Along < -settings.LineReach then
				line.Along = settings.LineReach - (-line.Along) % settings.LineReach
				line.Angle = math.random() * math.pi * 2
			end
			line.Block.Size = size
			line.Block.Transparency = 1 - 0.7 * strength
			line.Block.CFrame = frame
				* CFrame.new(math.cos(line.Angle) * line.Radius, math.sin(line.Angle) * line.Radius, -line.Along)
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
	animate(settings.SwingTime, function(alpha)
		cutscene.rodAngle = lerp(-settings.SwingBack, settings.SwingForward, alpha)
		lean(lerp(settings.LeanBack, -settings.LeanForward, alpha))
	end)

	-- Release
	local from: Vector3 = cutscene.hookPosition
	local to: Vector3 = cutscene.landing
	local corner = from:Lerp(to, 0.65) + UP * settings.ArcHeight
	cutscene.hanging = false
	bobber.Size = Vector3.one * settings.HookSize
	addTrail(bobber)
	Sfx.play("LineOut")
	Sfx.play("DieBoom")
	cutscene.fieldOfViewGoal = normalView + settings.FlightZoom * effect
	cutscene.fieldOfView = normalView + settings.FlightZoom * effect * 0.6
	cutscene:shake(settings.ReleaseShake, 0)
	cutscene:wave(from, 16)
	for _ = 1, settings.ReleaseSparks do
		spark(folder, from, look * (25 + math.random() * 45) + Random.new():NextUnitVector() * 18, 20)
	end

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
		moveLines(position, direction, moved.Magnitude / dt, dt)
		for _ = 1, math.random(1, 3) do
			spark(folder, position, Random.new():NextUnitVector() * 7 - direction * 12, 0)
		end
	end)
	removeLines(folder)

	-- The hook hits the water, and the camera dives in after it.
	Sfx.play("Splash")
	Sfx.play("DieBoom", 1.3, 0.8)
	cutscene:shake(settings.SplashShake, 10)
	cutscene:wave(to, 34)
	for index = 1, settings.SplashSparks do
		local turn = index / settings.SplashSparks * math.pi * 2
		local out = Vector3.new(math.cos(turn), 0, math.sin(turn)) * (6 + math.random() * 22)
		spark(folder, to, out + UP * (20 + math.random() * 40), 70)
	end
	cutscene.cameraSpeed = 14
	cutscene.cameraGoal = CFrame.lookAt(to - look * 9 + UP * 7, to - UP * 2)
	animate(settings.DiveTime, function(alpha)
		cutscene.hookPosition = to - UP * 5 * alpha
		cutscene.onFlash(alpha * alpha)
	end)
	root.CFrame = stand
end

-- Shoots down from the surface to the depth. onDepth gets the current depth in meters.
function CastLaunch.plunge(cutscene: any, depth: number, onDepth: (number) -> ())
	local folder: Folder = cutscene.folder
	local bobber: BasePart = cutscene.bobber
	local effect = cutscene.effectAmount()
	local normalView: number = cutscene.normalFieldOfView
	local top: Vector3 = cutscene:_shaftPosition(0)
	cutscene.lineTop = top + UP * 10
	cutscene:addBubbles(top - UP * 6)
	Sfx.loop("Underwater", folder) -- until the cutscene is destroyed
	local bubbling = Sfx.loop("Bubbles", folder)

	-- The hook jumps to the shaft, and its tail must not stretch along with it.
	local trail = bobber:FindFirstChildOfClass("Trail")
	if trail then
		trail.Enabled = false
		trail:Clear()
	end

	local function placeHook(currentDepth: number): Vector3
		local position: Vector3 = cutscene:_shaftPosition(currentDepth)
		local hook = Vector3.new(position.X, math.min(position.Y, top.Y - 6), position.Z)
		cutscene.hookPosition = hook
		cutscene:_setWaterLighting(currentDepth)
		onDepth(currentDepth)
		return hook
	end

	-- fast is 1 at full speed and 0 when it stops. The camera looks down after the hook,
	-- and swings level as it slows down.
	local function placeCamera(hook: Vector3, fast: number)
		local away = Vector3.new(0, 4, 24):Lerp(Vector3.new(0, 19, 8), fast)
		local camera = hook + away
		camera = Vector3.new(camera.X, math.min(camera.Y, top.Y - 2), camera.Z)
		cutscene:_cutCamera(CFrame.lookAt(camera, hook - UP * lerp(2, 14, fast)))
		cutscene.fieldOfView = normalView + settings.PlungeZoom * effect * fast
		cutscene.fieldOfViewGoal = cutscene.fieldOfView
	end

	local moveLines = speedLines(folder)
	local last = placeHook(0)
	placeCamera(last, math.min(depth / settings.FullPlungeDepth, 1))
	Sfx.play("Lunge", 1.4, 0.8)
	task.spawn(animate, settings.ClearTime, function(alpha)
		cutscene.onFlash(1 - alpha)
	end)

	local duration = lerp(settings.MinPlungeTime, settings.MaxPlungeTime, depth / GameConfig.Fishing.MaxDepth)
	local deep = math.min(depth / settings.FullPlungeDepth, 1) -- a short way down doesn't need to look down
	animate(duration, function(alpha, dt)
		local hook = placeHook(depth * (1 - (1 - alpha) ^ 1.3))
		local speed = (last - hook).Magnitude / dt
		last = hook
		local fast = (1 - alpha ^ 3) * deep
		placeCamera(hook, fast)
		cutscene:shake(settings.FlightShake * fast, 0)
		moveLines(hook, -UP, speed, dt)
		if trail and not trail.Enabled then
			trail.Enabled = true
		end
		if math.random() < fast * 1.2 then
			spark(folder, hook, Random.new():NextUnitVector() * 9 + UP * 14, 0)
		end
	end)
	removeLines(folder)
	bubbling:Destroy()

	-- It stops so hard that the line pulls it back up a bit.
	Sfx.play("DieBoom", 1.2, 0.7)
	cutscene:shake(settings.BrakeShake, 9)
	cutscene:burst(last, settings.BrakeBubbles)
	cutscene:wave(last, 30)
	animate(settings.BrakeTime, function(alpha)
		cutscene.hookPosition = last + UP * math.sin(alpha * math.pi) * 3 * (1 - alpha)
		bobber.Size = Vector3.one * lerp(settings.HookSize, 0.8, alpha)
	end)
	cutscene.hookPosition = last
	if trail then
		trail.Enabled = false
	end
end

return CastLaunch

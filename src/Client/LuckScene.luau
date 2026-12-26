--!strict
-- The cinematic part of a cast, once the hook has stopped sinking. A dark fish circles behind
-- the hook while the luck dice roll in front. Every die that lands shakes the scene and
-- brings the fish closer. Then it stares at the hook, lunges and bites.
-- All numbers are GameConfig.LuckScene.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local FishingMath = require(Shared.FishingMath)
local Palette = require(Shared:WaitForChild("Palette"))
local LuckRoll = require(script.Parent:WaitForChild("LuckRoll"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))

local settings = GameConfig.LuckScene
local UP = Vector3.yAxis
local BAR_SIZE = 0.11 -- part of the screen height

local LuckScene = {}

local function lerp(from: number, to: number, alpha: number): number
	return from + (to - from) * alpha
end

local function approach(from: number, to: number, speed: number, dt: number): number
	return lerp(from, to, 1 - math.exp(-speed * dt))
end

local function animate(duration: number, onStep: (number) -> ())
	local elapsed = 0
	while elapsed < duration do
		elapsed += RunService.PreRender:Wait()
		onStep(math.min(elapsed / duration, 1))
	end
end

-- Takes everything off the screen. Also used when a cast is cut short.
function LuckScene.hide(cinema: any, luckFrame: any)
	cinema.Enabled = false
	luckFrame.Visible = false
end

-- shadow is a new model of the fish at its normal size. Returns right after it bites.
function LuckScene.play(
	cutscene: any,
	cinema: any,
	luckFrame: any,
	shadow: Model,
	depth: number,
	rodId: string,
	rolls: { number },
	isSkipped: () -> boolean
)
	for _, part in shadow:GetDescendants() do
		if part:IsA("SurfaceAppearance") then
			part:Destroy()
		elseif part:IsA("BasePart") then
			if part:IsA("MeshPart") then
				part.TextureID = ""
			end
			part.Color = Palette.Ink
			part.Material = Enum.Material.SmoothPlastic
		end
	end
	-- Its outline lights up right before it bites. In dark regions there's a faint one from the start.
	local faint: number = FishingMath.lightAt(depth).FishOutline
	local outline = Instance.new("Highlight")
	outline.FillTransparency = 1
	outline.OutlineColor = Palette.Glow
	outline.OutlineTransparency = faint
	outline.DepthMode = Enum.HighlightDepthMode.Occluded
	outline.Parent = shadow

	local scale: number = cutscene.scale -- all distances here are for a scale of 1
	local size = shadow:GetExtentsSize()
	local reach = size.Z / 2 -- fish models face -Z
	local radius = math.max(size.X, size.Z) / 2
	local rest: Vector3 = cutscene.hookPosition
	local hook = rest - UP * scale

	local time = 0
	local bars = 0
	local white = 0
	local pulse = 0 -- brightens the water after a hit
	local jolt = 0 -- kicks the hook around after a hit

	-- The circling fish
	local circling = true
	local phase = math.pi -- starts on the left
	local closeness, closenessGoal = 0, 0
	local dart = 0
	local interest = 0 -- 1 while it looks at the hook
	local facing = Vector3.xAxis
	local position = hook + Vector3.new(-settings.FarWidth, settings.RiseFrom, -settings.FarBack) * scale
	local cameraDistance = settings.CameraDistance * scale

	-- The folder is destroyed with the cutscene, so nothing here outlives it.
	local grade = Instance.new("ColorCorrectionEffect")
	grade.Name = "LuckSceneGrade"
	grade.Parent = workspace.CurrentCamera
	cutscene.folder.Destroying:Once(function()
		grade:Destroy()
	end)
	local light = Instance.new("PointLight")
	light.Color = Palette.Glow
	light.Range = math.min(22 * scale, 60)
	light.Brightness = 0
	light.Parent = cutscene.bobber

	local function swim(dt: number)
		dart = approach(dart, 0, 2.2, dt)
		interest = approach(interest, 0, 1.3, dt)
		closeness = approach(closeness, closenessGoal, 2.5, dt)
		phase += dt * (settings.CircleSpeed + dart)

		local width = lerp(settings.FarWidth * scale, settings.NearWidth * scale + radius, closeness)
		local back = lerp(settings.FarBack * scale, settings.NearBack * scale + radius, closeness)
		local rise = TweenService:GetValue(
			math.min(time / settings.RiseTime, 1),
			Enum.EasingStyle.Quad,
			Enum.EasingDirection.Out
		)
		local goal = hook
			+ Vector3.new(
				math.cos(phase) * width,
				(math.sin(phase * 0.7) * 3 + settings.RiseFrom * (1 - rise)) * scale,
				-back - math.sin(phase) * settings.CircleDepth * scale
			)
		local moved = goal - position
		position = goal
		if moved.Magnitude > 0.001 then
			local ahead = Vector3.new(moved.X, moved.Y * 0.5, moved.Z).Unit
			local toHook = (hook - position).Unit
			local wanted = ahead:Lerp(toHook, interest * 0.7)
			local turned = facing:Lerp(wanted, 1 - math.exp(-7 * dt))
			if turned.Magnitude > 0.05 then
				facing = turned.Unit
			end
		end
		local wiggle = math.rad(settings.WiggleAngle) * math.sin(time * settings.WiggleSpeed)
		shadow:PivotTo(CFrame.lookAt(position, position + facing) * CFrame.Angles(0, wiggle, 0))
	end

	cinema.White.BackgroundTransparency = 1
	cinema.BiteText.Visible = false
	cinema.Enabled = true
	Sfx.play("SceneStart")
	cutscene.fieldOfViewGoal = settings.FieldOfView
	cutscene.cameraSpeed = 3

	local function step(dt: number)
		time += dt
		bars = approach(bars, 1, 6, dt)
		white = math.max(0, white - dt / settings.WhiteFadeTime)
		pulse = approach(pulse, 0, 5, dt)
		jolt = approach(jolt, 0, 5, dt)

		cinema.BarTop.Size = UDim2.fromScale(1, BAR_SIZE * bars)
		cinema.BarBottom.Size = UDim2.fromScale(1, BAR_SIZE * bars)
		for _, edge in cinema.Vignette:GetChildren() do
			edge.BackgroundTransparency = 1 - 0.75 * bars
		end
		cinema.White.BackgroundTransparency = 1 - white
		grade.Brightness = -settings.Darkness * bars + 0.25 * pulse
		grade.Contrast = 0.12 * bars
		light.Brightness = 1 + 6 * pulse

		if circling then
			swim(dt)
			cutscene.hookPosition = rest
				+ UP * math.sin(time * 2) * 0.35 * scale
				+ Vector3.new(math.sin(time * 40), math.cos(time * 34), 0) * jolt * 0.7 * scale
			cameraDistance = approach(
				cameraDistance,
				lerp(settings.CameraDistance, settings.CloseCameraDistance, closenessGoal) * scale,
				2,
				dt
			)
			local sway = Vector3.new(math.sin(time * 0.7) * 2 * scale, (3 + math.cos(time * 0.5) * 0.8) * scale, cameraDistance)
			cutscene.cameraGoal = CFrame.lookAt(rest + sway, hook)
		end
	end
	swim(0)
	shadow.Parent = cutscene.folder
	cutscene.onStep = step

	local effect = cutscene.effectAmount()
	local function hit(strength: number, progress: number)
		local by = settings.Hit
		cutscene:shake(by.Shake + by.ShakePerStrength * strength, by.Zoom + by.ZoomPerStrength * strength)
		cutscene:effect("BubbleBurst", hook, { Amount = by.Bubbles + by.BubblesPerStrength * strength })
		cutscene:effect("DiceHit", hook, {
			Scale = by.Effect + by.EffectPerStrength * strength,
			Amount = 0.5 + strength,
			Color = Palette.World.Foam:Lerp(Palette.Ui.Fills.Gold.Color, strength),
		})
		white = (by.White + by.WhitePerStrength * strength) * effect
		pulse = strength * effect
		jolt = strength
		closenessGoal = progress
		dart = settings.DartSpeed * (0.4 + 0.6 * strength)
		interest = 1
	end

	task.wait(settings.EnterTime)
	LuckRoll.play(luckFrame, rodId, rolls, isSkipped, hit)

	-- Stare: it stops on the side it was on, turns to the hook, and its outline lights up.
	circling = false
	Sfx.play("Stare")
	local side = if position.X < hook.X then -1 else 1
	local away = Vector3.new(side * 0.8, 0.1, -0.6).Unit
	local function placeFrom(distance: number)
		return hook + away * (reach + distance * scale)
	end
	local from = shadow:GetPivot()
	local stare = CFrame.lookAt(placeFrom(settings.StareDistance), hook)
	cutscene.fieldOfViewGoal = settings.StareFieldOfView
	-- Aim between the hook and the fish, far enough away to see both.
	local middle = hook + away * (settings.StareDistance * scale + reach) * 0.5
	local distance = math.clamp(reach * 2 + 9 * scale, 15 * scale, 30 * scale)
	cutscene.cameraGoal = CFrame.lookAt(middle + Vector3.new(-side * 3 * scale, 2 * scale, distance), middle)
	animate(settings.StareTime, function(alpha)
		local moved = TweenService:GetValue(math.min(alpha * 1.5, 1), Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
		shadow:PivotTo(from:Lerp(stare, moved))
		cutscene.hookPosition = cutscene.hookPosition:Lerp(rest, 0.1)
		cutscene:shake(0.12 * alpha, 0)
		outline.OutlineTransparency = lerp(faint, 0, alpha)
	end)

	animate(settings.WindUpTime, function(alpha)
		local out = TweenService:GetValue(alpha, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
		shadow:PivotTo(CFrame.lookAt(placeFrom(settings.StareDistance + settings.WindUpDistance * out), hook))
	end)
	Sfx.play("Lunge")
	animate(settings.LungeTime, function(alpha)
		local start = settings.StareDistance + settings.WindUpDistance
		shadow:PivotTo(CFrame.lookAt(placeFrom(lerp(start, 0.5, alpha * alpha)), hook))
	end)

	-- Bite. The flash hides the cut to the side view.
	local bite = settings.Bite
	Sfx.play("Bite")
	Sfx.play("BiteBoom")
	cutscene.hookPosition = rest
	white = bite.White * effect
	pulse = effect
	cutscene.fieldOfViewGoal = settings.FieldOfView
	cutscene:shake(bite.Shake, bite.Zoom)
	cutscene:effect("Bite", hook)
	local text = cinema.BiteText
	text.Visible = true
	task.spawn(animate, 0.3, function(alpha)
		text.Pop.Scale = 0.5 + 0.5 * TweenService:GetValue(alpha, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
	end)
end

-- Ends the scene, once the fish has fought. The black bars stay for the reveal.
function LuckScene.finish(cutscene: any, cinema: any, luckFrame: any)
	cutscene.onStep = nil
	luckFrame.Visible = false
	cinema.BiteText.Visible = false
	cinema.White.BackgroundTransparency = 1
	for _, edge in cinema.Vignette:GetChildren() do
		edge.BackgroundTransparency = 1
	end
	local grade = workspace.CurrentCamera:FindFirstChild("LuckSceneGrade")
	if grade then
		grade:Destroy()
	end
end

return LuckScene

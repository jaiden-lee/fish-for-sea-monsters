--!strict
-- What the weather looks and sounds like, only on this player's screen: light, clouds, rain, gusts, snow, lightning and falling stars.
-- src/Shared/Weather.luau says which one it is. The numbers are WeatherSky in GameConfig, and the effects are in Effects.
-- Under water there is no weather, so it never shows in a cutscene.

local GuiService = game:GetService("GuiService")
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local Palette = require(Shared:WaitForChild("Palette"))
local Weather = require(Shared:WaitForChild("Weather"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local Vfx = require(script.Parent:WaitForChild("Vfx"))

local settings = GameConfig.WeatherSky
local meshes = ReplicatedStorage:WaitForChild("VfxMeshes")
local map = Workspace:WaitForChild("Map"):WaitForChild("BeaconFalls", math.huge) :: Model
local middle = map:GetPivot().Position -- of the hole, at the water surface
local WIND = Vector3.new(0.8, 0, 0.6) -- the way MapMotion's wind blows
local WHITE = Color3.new(1, 1, 1)

local random = Random.new()

-- Light -----------------------------------------------------------------------

local grade = Instance.new("ColorCorrectionEffect")
grade.Name = "WeatherGrade" -- in the camera, because the cutscenes change the one in Lighting

local atmosphere = Lighting:WaitForChild("Atmosphere") :: Atmosphere
local clearSky = { Color = atmosphere.Color, Decay = atmosphere.Decay, Density = atmosphere.Density, Haze = atmosphere.Haze }

local function tween(object: Instance, time: number, goal: { [string]: any })
	TweenService:Create(object, TweenInfo.new(time, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut), goal):Play()
end

local function setLight(kind: string?)
	local colors = if kind then Palette.Weather[kind] else nil
	local look = if kind then settings.Kinds[kind] else nil
	tween(grade, settings.ChangeTime, {
		TintColor = if colors then colors.Tint else WHITE,
		Brightness = if look then look.Brightness else 0,
		Saturation = if look then look.Saturation else 0,
	})
	tween(atmosphere, settings.ChangeTime, {
		Color = if colors then colors.Sky else clearSky.Color,
		Decay = if colors then colors.Sky else clearSky.Decay,
		Density = if look then look.Density else clearSky.Density,
		Haze = if look then look.Haze else clearSky.Haze,
	})
end

-- Clouds ----------------------------------------------------------------------

type Cloud = { Model: Model, Blocks: { { Part: BasePart, Offset: CFrame } }, Angle: number, Radius: number, Height: number }

local folder = Instance.new("Folder")
folder.Name = "Weather"

-- Fades the blocks of a cloud.
local function fade(cloud: Cloud, transparency: number)
	for _, block in cloud.Model:GetChildren() do
		tween(block, settings.ChangeTime, { Transparency = transparency })
	end
end

local function newClouds(kind: string): { Cloud }
	local clouds = {}
	local count = settings.Kinds[kind].Clouds
	for index = 1, count do
		local model = (meshes:WaitForChild("StudCloud") :: Model):Clone() -- the same blocks as the clouds of the map
		model:ScaleTo(random:NextNumber(settings.Cloud.MinWide, settings.Cloud.MaxWide) / model:GetExtentsSize().Z)
		local color = Palette.Weather[kind].Cloud:Lerp(WHITE, random:NextNumber(0, 0.12))
		local pivot = model:GetPivot()
		local blocks = {}
		for _, block in model:GetChildren() :: { any } do
			table.insert(blocks, { Part = block, Offset = pivot:ToObjectSpace(block.CFrame) })
			block.SurfaceAppearance.Color = color
			block.Transparency = 1
		end
		model.Parent = folder
		local cloud: Cloud = {
			Model = model,
			Blocks = blocks,
			Angle = (index + random:NextNumber(-0.3, 0.3)) / count * math.pi * 2,
			Radius = random:NextNumber(settings.Cloud.MinRadius, settings.Cloud.MaxRadius),
			Height = random:NextNumber(settings.Cloud.MinHeight, settings.Cloud.MaxHeight),
		}
		fade(cloud, 0)
		table.insert(clouds, cloud)
	end
	return clouds
end

-- One weather -------------------------------------------------------------------

type Running = {
	Kind: string,
	Clouds: { Cloud },
	Fall: BasePart?, -- what falls comes out of this. It moves along with the camera
	Falling: Vfx.Lasting?,
	Sound: AudioPlayer?,
	NextHit: number,
	NextMoment: number,
}
local running: Running? = nil
local shown = true -- false under water

-- A spot near the camera where something can land, on the ground or on the water.
local function landing(distance: number): Vector3
	local camera = (Workspace.CurrentCamera :: Camera).CFrame
	local ahead = camera.Position + camera.LookVector * Vector3.new(1, 0, 1) * distance * 0.6
	local spot = ahead + Vector3.new(random:NextNumber(-1, 1), 0, random:NextNumber(-1, 1)) * distance
	local hit = Workspace:Raycast(Vector3.new(spot.X, middle.Y + 90, spot.Z), Vector3.yAxis * -120)
	-- The floor of the sea is below its surface.
	return Vector3.new(spot.X, math.max(if hit then hit.Position.Y else middle.Y, middle.Y) + 0.15, spot.Z)
end

-- A spot in the hole or out at sea, where a big thing hits without scaring anyone.
local function farLanding(): Vector3
	local angle = random:NextNumber(0, math.pi * 2)
	local radius = if random:NextNumber() < 0.4 then random:NextNumber(0, 45) else random:NextNumber(230, 330)
	return middle + Vector3.new(math.cos(angle) * radius, 0, math.sin(angle) * radius)
end

local function strike()
	local spot = farLanding()
	Vfx.play("StormBolt", spot, { Scale = settings.BoltScale, Color = Palette.Mutation.Lightning })
	if not GuiService.ReducedMotionEnabled then
		-- One soft flash of the whole sky.
		grade.Brightness = settings.FlashBrightness
		tween(grade, settings.FlashTime, { Brightness = settings.Kinds.Thunder.Brightness })
	end
	local far = (spot - (Workspace.CurrentCamera :: Camera).CFrame.Position).Magnitude
	task.delay(far / settings.SoundSpeed, function()
		if shown then
			Sfx.play("Thunder", math.clamp(1.1 - far / 500, 0.35, 0.9), random:NextNumber(0.8, 1.05))
		end
	end)
end

local function dropStar()
	local spot = farLanding()
	local from = spot + Vector3.new(random:NextNumber(-90, 90), 150, random:NextNumber(-90, 90))
	local star = (meshes:WaitForChild("Star") :: MeshPart):Clone()
	star.Size *= settings.StarSize / star.Size.X
	star.Material = Enum.Material.Neon
	star.Color = if random:NextNumber() < 0.5 then Palette.Butter else Palette.Mutation.Starry
	star.CFrame = CFrame.new(from)
	star.Parent = folder
	local trail = Vfx.start("StarTrail", star, { Color = Palette.Mutation.Starry })
	local fall = TweenService:Create(star, TweenInfo.new(settings.StarTime, Enum.EasingStyle.Quad, Enum.EasingDirection.In), {
		CFrame = CFrame.new(spot) * CFrame.Angles(0, 0, math.pi * 1.5),
	})
	fall:Play()
	fall.Completed:Wait()
	trail.stop()
	star.Transparency = 1
	if shown then
		Vfx.play("StarLand", spot, { Scale = 3, Color = Palette.Mutation.Starry })
		Sfx.play("StarLand", 0.6, random:NextNumber(0.9, 1.3))
	end
	task.wait(1.5) -- until the trail is gone
	star:Destroy()
end

local MOMENTS: { [string]: () -> () } = {
	Thunder = strike,
	Stars = dropStar,
	Wind = function()
		local at = landing(45) + Vector3.yAxis * random:NextNumber(4, 16) - WIND * 25
		-- The top of a gust points where it blows.
		Vfx.play("Gust", CFrame.lookAlong(at, WIND) * CFrame.Angles(-math.pi / 2, 0, 0))
	end,
}

local function start(kind: string)
	local look = settings.Kinds[kind]
	local fall: Part? = nil
	local falling: Vfx.Lasting? = nil
	if look.Falls then
		local part = Instance.new("Part")
		part.Name = "Fall"
		part.Size = Vector3.new(settings.FallWide, 1, if kind == "Wind" then settings.FallWide / 3 else settings.FallWide)
		part.Transparency = 1
		part.Anchored = true
		part.CanCollide = false
		part.CanQuery = false
		part.CanTouch = false
		part.CFrame = (Workspace.CurrentCamera :: Camera).CFrame
		part.Parent = folder
		fall = part
		falling = Vfx.start(look.Falls, part, { Amount = look.Amount })
	end
	local sound = if look.Sound then Sfx.loop(look.Sound, script) else nil
	if sound then
		sound.Volume = 0
	end
	running = {
		Kind = kind,
		Clouds = newClouds(kind),
		Fall = fall,
		Falling = falling,
		Sound = sound,
		NextHit = 0,
		NextMoment = os.clock() + settings.ChangeTime,
	}
	Workspace:SetAttribute("WindStrength", look.Wind)
	setLight(kind)
end

local function stop()
	local old = running
	running = nil
	if not old then
		return
	end
	setLight(nil)
	Workspace:SetAttribute("WindStrength", 1)
	if old.Falling then
		old.Falling.stop()
	end
	if old.Sound then
		tween(old.Sound, settings.ChangeTime, { Volume = 0 })
	end
	for _, cloud in old.Clouds do
		fade(cloud, 1)
	end
	task.delay(settings.ChangeTime + 1, function()
		for _, cloud in old.Clouds do
			cloud.Model:Destroy()
		end
		if old.Fall then
			old.Fall:Destroy()
		end
		if old.Sound then
			old.Sound:Destroy()
		end
	end)
end

local cloudsWait = 0 -- seconds since the clouds moved
RunService.PreRender:Connect(function(dt)
	local camera = Workspace.CurrentCamera :: Camera
	grade.Parent = camera
	local at = camera.CFrame.Position
	-- Secret and other rare catches show in an empty place high up. There is no weather there either.
	local isAbove = at.Y > middle.Y - settings.UnderWater and at.Y < middle.Y + settings.ShowDistance and ((at - middle) * Vector3.new(1, 0, 1)).Magnitude < settings.ShowDistance
	if isAbove ~= shown then
		shown = isAbove
		folder.Parent = if shown then Workspace else nil
		grade.Enabled = shown
	end
	local now = running
	if not now then
		return
	end
	local look = settings.Kinds[now.Kind]
	if now.Sound then
		-- Comes and goes softly.
		local wanted = if shown then look.Volume or 0 else 0
		now.Sound.Volume += (wanted - now.Sound.Volume) * math.min(dt * 1.5, 1)
	end
	if not shown then
		return
	end
	cloudsWait += dt
	local moved: { BasePart }, frames: { CFrame } = {}, {}
	for _, cloud in if cloudsWait >= settings.CloudEvery then now.Clouds else {} do
		cloud.Angle += cloudsWait * math.rad(settings.Cloud.Speed) * look.Wind
		local out = Vector3.new(math.cos(cloud.Angle), 0, math.sin(cloud.Angle))
		local place = middle + out * cloud.Radius + Vector3.yAxis * cloud.Height
		local frame = CFrame.lookAlong(place, Vector3.yAxis:Cross(out)) -- its long side faces the island
		for _, block in cloud.Blocks do
			table.insert(moved, block.Part)
			table.insert(frames, frame * block.Offset)
		end
	end
	if #moved > 0 then
		cloudsWait = 0
		Workspace:BulkMoveTo(moved, frames, Enum.BulkMoveMode.FireCFrameChanged)
	end
	if now.Fall then
		local ahead = at + camera.CFrame.LookVector * Vector3.new(1, 0, 1) * settings.FallWide * 0.3
		now.Fall.CFrame = if now.Kind == "Wind"
			then CFrame.lookAlong(ahead - WIND * settings.FallWide * 0.6, WIND) * CFrame.Angles(-math.pi / 2, 0, 0)
			else CFrame.new(ahead + Vector3.yAxis * settings.FallHeight)
	end
	local time = os.clock()
	if look.Hits and time > now.NextHit then
		now.NextHit = time + settings.HitEvery / (look.Amount or 1)
		Vfx.play(look.Hits, landing(30))
	end
	local moment = MOMENTS[now.Kind]
	if moment and time > now.NextMoment then
		now.NextMoment = time + look.MomentEvery * random:NextNumber(0.6, 1.4)
		task.spawn(moment)
	end
end)

folder.Parent = Workspace
while true do
	local kind = Weather.kindNow()
	if (if running then running.Kind else nil) ~= kind then
		stop()
		if kind then
			start(kind)
		end
	end
	task.wait(1)
end

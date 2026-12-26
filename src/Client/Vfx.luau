--!strict
-- Plays the effects in src/Shared/Effects.luau, on this player's own screen only.
--
--   Vfx.play("CastSplash", position)
--   Vfx.play("DiceHit", CFrame.new(position), { Scale = 2, Color = gold, Parent = folder })
--   local bubbles = Vfx.start("Thrash", hook)    bubbles.stop()
--
-- Straight up in an effect is the top of the CFrame. An effect cleans itself up, and also when its Parent is destroyed.
-- Far away effects have fewer layers or don't play. The distances are Vfx in GameConfig.

local ContentProvider = game:GetService("ContentProvider")
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local Effects = require(Shared:WaitForChild("Effects"))

type Layer = Effects.Layer
export type Options = {
	Scale: number?, -- makes everything bigger
	Amount: number?, -- times as many bits
	Color: Color3?, -- for layers with the color "Main"
	Parent: Instance?, -- the effect goes away with it
}
export type Lasting = { stop: () -> () }

local settings = GameConfig.Vfx
local WHITE = Color3.new(1, 1, 1)
local TINY = 0.05 -- the smallest part that can be drawn

local Vfx = {}

local meshes = ReplicatedStorage:WaitForChild("VfxMeshes")
local warned: { [string]: boolean } = {}

local function warnOnce(message: string)
	if not warned[message] then
		warned[message] = true
		warn(message)
	end
end

local function folder(): Instance
	local found = Workspace:FindFirstChild("Vfx")
	if not found then
		found = Instance.new("Folder")
		found.Name = "Vfx"
		found.Parent = Workspace
	end
	return found
end

-- A missing effect must never stop a cast, so it only warns.
local function layersOf(name: string): { Layer }
	local layers = Effects.List[name]
	if not layers then
		warnOnce(`There is no effect named {name}`)
	end
	return layers or {}
end

local function colorOf(color: Effects.Color?, main: Color3?): Color3
	if typeof(color) == "Color3" then
		return color
	end
	return if color == "Main" then main or WHITE else WHITE
end

-- Spreads numbers evenly from the start to the end of a bit's life.
local function curve(values: { number }, scale: number, vary: number): NumberSequence
	local keys = {}
	for index, value in values do
		local time = if #values == 1 then 0 else (index - 1) / (#values - 1)
		table.insert(keys, NumberSequenceKeypoint.new(time, value * scale, math.min(vary, value) * scale))
	end
	if #keys == 1 then
		table.insert(keys, NumberSequenceKeypoint.new(1, values[1] * scale, math.min(vary, values[1]) * scale))
	end
	return NumberSequence.new(keys)
end

local function range(values: { number }?, scale: number): NumberRange
	if not values then
		return NumberRange.new(0)
	end
	return NumberRange.new(math.min(values[1], values[2]) * scale, math.max(values[1], values[2]) * scale)
end

local function quiet(part: BasePart)
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.CastShadow = false
end

local function newHost(at: CFrame, size: number, parent: Instance): Part
	local host = Instance.new("Part")
	host.Name = "Effect"
	host.Transparency = 1
	host.Size = Vector3.one * size
	host.CFrame = at
	quiet(host)
	host.Parent = parent
	return host
end

local function newEmitter(layer: Layer, options: Options): ParticleEmitter?
	local picture = Effects.Pictures[layer.Bits :: string]
	if not picture or picture.Id == 0 then
		warnOnce(`The effect picture {layer.Bits} isn't uploaded`)
		return nil
	end
	local scale = options.Scale or 1
	local color = colorOf(layer.Color, options.Color)
	local emitter = Instance.new("ParticleEmitter")
	emitter.Enabled = false
	emitter.Texture = `rbxassetid://{picture.Id}`
	if picture.Frames > 1 then
		emitter.FlipbookLayout = if picture.Frames == 2 then Enum.ParticleFlipbookLayout.Grid2x2 else Enum.ParticleFlipbookLayout.Grid4x4
		emitter.FlipbookBlendFrames = false
		if picture.Animated then
			emitter.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
		else
			emitter.FlipbookMode = Enum.ParticleFlipbookMode.Loop
			emitter.FlipbookStartRandom = true
			emitter.FlipbookFramerate = NumberRange.new(if picture.Twinkles then 10 else 0)
		end
	end
	emitter.Color = ColorSequence.new(color, if layer.ColorEnd then colorOf(layer.ColorEnd, options.Color) else color)
	emitter.Lifetime = range(layer.Life or { 1, 1 }, 1)
	emitter.Size = curve(layer.Size or { 1 }, scale, layer.Vary or 0)
	emitter.Transparency = curve(layer.Clear or { 0 }, 1, 0)
	emitter.Speed = range(layer.Speed, scale)
	emitter.SpreadAngle = Vector2.one * (layer.Spread or 0)
	emitter.Acceleration = Vector3.yAxis * -(layer.Gravity or 0) * scale
	emitter.Drag = layer.Drag or 0
	local angle = layer.Angle or { 0, 0 }
	local turn = if layer.Along then -90 else 0 -- or the side of the picture would point ahead, not its top
	emitter.Rotation = range({ angle[1] + turn, angle[2] + turn }, 1)
	emitter.RotSpeed = range(layer.Spin, 1)
	emitter.LightEmission = layer.Glow or 0
	emitter.LightInfluence = 0 -- keeps its colors in dark water
	emitter.ZOffset = (layer.Forward or 0) * scale
	emitter.EmissionDirection = Enum.NormalId.Top
	if layer.Along then
		emitter.Orientation = Enum.ParticleOrientation.VelocityParallel
	elseif layer.Flat then
		emitter.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
	end
	if layer.Radius then
		emitter.Shape = Enum.ParticleEmitterShape.Sphere
		emitter.ShapeStyle = if layer.Surface then Enum.ParticleEmitterShapeStyle.Surface else Enum.ParticleEmitterShapeStyle.Volume
	end
	return emitter
end

local function playMesh(layer: Layer, at: CFrame, options: Options, host: Instance)
	local template = meshes:FindFirstChild(layer.Mesh :: string) :: MeshPart?
	if not template then
		warnOnce(`The effect mesh {layer.Mesh} isn't in ReplicatedStorage.VfxMeshes`)
		return
	end
	local scale = options.Scale or 1
	local from, to = layer.From or { 1, 1, 1 }, layer.To or { 1, 1, 1 }
	-- The spot of the effect isn't always the middle of the mesh. Origin is where it is, as a share of the size.
	local origin: Vector3 = template:GetAttribute("Origin") or Vector3.zero
	local function sizeOf(by: { number }): Vector3
		return (template.Size * Vector3.new(by[1], by[2], by[3]) * scale):Max(Vector3.one * TINY)
	end
	local frame = at * CFrame.Angles(math.rad(layer.Tilt or 0), 0, 0)
	local first, last = sizeOf(from), sizeOf(to)
	local clear = layer.Clear or { 0, 1 }
	local time = layer.Time or 0.5

	local part = template:Clone()
	part.Color = colorOf(layer.Color, options.Color)
	part.Material = if layer.Neon then Enum.Material.Neon else Enum.Material.SmoothPlastic
	part.Transparency = clear[1]
	part.Size = first
	part.CFrame = frame * CFrame.new(Vector3.yAxis * (layer.Rise or 0) * scale) * CFrame.new(-origin * first)
	part.Parent = host
	TweenService:Create(part, TweenInfo.new(time, layer.Ease or Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		Size = last,
		CFrame = frame
			* CFrame.new(Vector3.yAxis * (layer.Rise or 0) * scale)
			* CFrame.Angles(0, math.rad(layer.Turn or 0), 0)
			* CFrame.new(-origin * last),
	}):Play()
	-- Stays solid while it's fast, then goes quickly.
	TweenService:Create(part, TweenInfo.new(time, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Transparency = clear[2] }):Play()
end

local function playLight(layer: Layer, options: Options, host: Instance)
	local light = Instance.new("PointLight")
	light.Color = colorOf(layer.Color, options.Color)
	light.Range = math.min((layer.Light :: number) * (options.Scale or 1), 60)
	light.Brightness = layer.Power or 3
	light.Parent = host
	TweenService:Create(light, TweenInfo.new(layer.Time or 0.5, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Brightness = 0 }):Play()
end

-- How much of an effect shows: 2 is everything, 1 leaves out Extra layers, 0 is nothing.
local function detailAt(position: Vector3, scale: number): number
	local distance = (Workspace.CurrentCamera.CFrame.Position - position).Magnitude / math.max(scale, 1)
	return if distance > settings.HideFrom then 0 elseif distance > settings.LessFrom then 1 else 2
end

local function shows(layer: Layer, detail: number): boolean
	return not (layer.Extra and detail < 2) and not (layer.Flash and GuiService.ReducedMotionEnabled)
end

-- Plays an effect once.
function Vfx.play(name: string, at: Vector3 | CFrame, given: Options?)
	local layers = layersOf(name)
	local options: Options = given or {}
	local scale = options.Scale or 1
	local frame = if typeof(at) == "CFrame" then at else CFrame.new(at :: Vector3)
	local detail = detailAt(frame.Position, scale)
	if detail == 0 then
		return
	end

	local host = newHost(frame, TINY, options.Parent or folder())
	local longest = 0
	for _, layer in layers do
		if not shows(layer, detail) then
			continue
		end
		local delay = layer.At or 0
		longest = math.max(longest, delay + (if layer.Bits then (layer.Life or { 1, 1 })[2] else layer.Time or 0.5))
		local function run()
			if not host.Parent then
				return -- cut short
			end
			if layer.Mesh then
				playMesh(layer, frame, options, host)
			elseif layer.Light then
				playLight(layer, options, host)
			else
				local emitter = newEmitter(layer, options)
				if emitter then
					emitter.Parent = if layer.Radius then newHost(frame, layer.Radius * 2 * scale, host) else host
					emitter:Emit(math.max(math.round((layer.Count or 1) * (if (layer.Count or 1) > 3 then options.Amount or 1 else 1)), 1))
				end
			end
		end
		if delay > 0 then
			task.delay(delay, run)
		else
			run()
		end
	end
	task.delay(longest + 0.1, function()
		host:Destroy()
	end)
end

-- Starts an effect that lasts, on a part. It follows the part until stop is called or the part is destroyed.
-- Move the part with its CFrame, not its Position, or layers with a Radius stay behind.
function Vfx.start(name: string, on: BasePart, given: Options?): Lasting
	local layers = layersOf(name)
	local options: Options = given or {}
	local scale = options.Scale or 1
	local detail = detailAt(on.Position, scale)
	local emitters: { ParticleEmitter } = {}
	local hosts: { Part } = {}
	local longest = 0
	for _, layer in layers do
		local emitter = if layer.Bits and shows(layer, detail) then newEmitter(layer, options) else nil
		if not emitter then
			continue
		end
		local host: BasePart = on
		if layer.Radius then
			local ball = newHost(on.CFrame, layer.Radius * 2 * scale, on)
			ball.Anchored = false
			ball.Massless = true
			local weld = Instance.new("WeldConstraint")
			weld.Part0 = on
			weld.Part1 = ball
			weld.Parent = ball
			table.insert(hosts, ball)
			host = ball
		end
		emitter.Rate = (layer.Rate or 0) * (options.Amount or 1)
		emitter.Enabled = true
		emitter.Parent = host
		longest = math.max(longest, (layer.Life or { 1, 1 })[2])
		table.insert(emitters, emitter)
	end
	local stopped = false
	return {
		stop = function()
			if stopped then
				return
			end
			stopped = true
			for _, emitter in emitters do
				emitter.Enabled = false
			end
			task.delay(longest, function()
				for _, emitter in emitters do
					emitter:Destroy()
				end
				for _, host in hosts do
					host:Destroy()
				end
			end)
		end,
	}
end

-- Loads everything ahead of time, so the first splash isn't empty.
task.spawn(function()
	local assets: { any } = meshes:GetChildren()
	for _, picture in Effects.Pictures do
		if picture.Id ~= 0 then
			local decal = Instance.new("Decal") -- a plain ID often fails to load ahead
			decal.Texture = `rbxassetid://{picture.Id}`
			table.insert(assets, decal)
		end
	end
	ContentProvider:PreloadAsync(assets)
end)

return Vfx

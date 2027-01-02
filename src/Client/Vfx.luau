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
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local Effects = require(Shared:WaitForChild("Effects"))
local Power = require(script.Parent:WaitForChild("Power"))

type Layer = Effects.Layer
export type Options = {
	Scale: number?, -- makes everything bigger
	Amount: number?, -- times as many bits
	Color: Color3?, -- for layers with the color "Main"
	Parent: Instance?, -- the effect goes away with it
	On: BasePart?, -- a Mesh that grows moves along with this part
}
export type Lasting = { stop: () -> (), set: (isOn: boolean) -> () } -- set pauses it, and starts it again

local settings = GameConfig.Vfx
local WHITE = Color3.new(1, 1, 1)
local TINY = 0.05 -- the smallest part that can be drawn

local Vfx = {}

local meshes = ReplicatedStorage:WaitForChild("VfxMeshes")
local rigs = ReplicatedStorage:WaitForChild("VfxRigs") -- meshes with bones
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

-- Where everything goes that isn't part of something else.
Vfx.folder = folder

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
	emitter.Transparency = curve(layer.Clear or { 0, 0, 0.15, 1 }, 1, 0) -- fades out softly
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
		emitter.Squash = NumberSequence.new(0.9) -- longer and thinner
	elseif layer.Flat then
		emitter.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
	end
	if layer.Radius then
		emitter.Shape = Enum.ParticleEmitterShape.Sphere
		emitter.ShapeStyle = if layer.Surface then Enum.ParticleEmitterShapeStyle.Surface else Enum.ParticleEmitterShapeStyle.Volume
	end
	return emitter
end

-- Where a list of numbers is after a share of the life.
local function along(values: { number }, alpha: number): number
	local spot = alpha * (#values - 1)
	local index = math.min(math.floor(spot) + 1, math.max(#values - 1, 1))
	local first = values[index]
	return first + ((values[index + 1] or first) - first) * (spot - index + 1)
end

-- The same, but in one soft curve through all of them, without a kink at every number.
local function flow(values: { number }, alpha: number): number
	local spot = alpha * (#values - 1)
	local index = math.min(math.floor(spot) + 1, math.max(#values - 1, 1))
	local t = spot - index + 1
	local b, c = values[index], values[index + 1] or values[index]
	local a, d = values[index - 1] or 2 * b - c, values[index + 2] or 2 * c - b
	return b + 0.5 * t * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a)))
end

-- Pieces that are moved every frame instead of by a tween. All of them share one connection.
type Live = { Part: BasePart, Age: number, Time: number, Move: (alpha: number) -> () }
local live: { Live } = {}
local liveMoving: RBXScriptConnection? = nil

local function moveLive(dt: number)
	for index = #live, 1, -1 do
		local piece = live[index]
		piece.Age += dt
		if piece.Age >= piece.Time or not piece.Part.Parent then
			piece.Part.Transparency = 1 -- its host destroys it
			live[index] = live[#live]
			table.remove(live)
		else
			piece.Move(piece.Age / piece.Time)
		end
	end
	if #live == 0 and liveMoving then
		liveMoving:Disconnect()
		liveMoving = nil
	end
end

local function addLive(part: BasePart, time: number, move: (alpha: number) -> ())
	move(0)
	table.insert(live, { Part = part, Age = 0, Time = time, Move = move })
	if not liveMoving then
		liveMoving = RunService.PreRender:Connect(moveLive)
	end
end

-- A splash with bones, F1_1 to F1_3 in its first finger and so on. It comes up out of the water, every finger curls over at its own moment,
-- and it falls back in.
local function playRig(layer: Layer, at: CFrame, options: Options, host: Instance)
	local template = rigs:FindFirstChild(layer.Rig :: string) :: MeshPart?
	if not template then
		warnOnce(`The effect mesh {layer.Rig} isn't in ReplicatedStorage.VfxRigs`)
		return
	end
	local scale = options.Scale or 1
	local model = Instance.new("Model")
	local part = template:Clone()
	part.Color = colorOf(layer.Color, options.Color)
	part.Parent = model
	model.PrimaryPart = part
	local pivot = part:GetPivot()
	local bones = {}
	for _, bone in part:GetDescendants() do
		local finger, link = string.match(bone.Name, "^F(%d+)_(%d+)$")
		if bone:IsA("Bone") and finger then
			local place = bone.TransformedWorldCFrame
			local out = pivot:PointToObjectSpace(place.Position) * Vector3.new(1, 0, 1)
			local own = pivot:ToObjectSpace(place).Rotation:Inverse() -- which way its own axes point
			table.insert(bones, {
				Bone = bone,
				Axis = own * Vector3.yAxis:Cross(out.Unit),
				Up = own * Vector3.yAxis,
				Finger = tonumber(finger) :: number,
				Link = tonumber(link) :: number,
			})
		end
	end
	local late, more = {}, {}
	for finger = 1, 20 do
		late[finger], more[finger] = math.random() * 0.16, 0.75 + math.random() * 0.5
	end
	local sizes, lifts, curls = layer.Size or { 1 }, layer.Lift or { 0 }, layer.Curl or { 0 }
	local clear = layer.Clear or { 0, 1 }
	local spin = math.random() * 360
	addLive(part, layer.Time or 0.5, function(alpha)
		local by = math.max(flow(sizes, alpha) * scale, 0.01)
		model:ScaleTo(by)
		model:PivotTo(at * CFrame.new(0, flow(lifts, alpha) * by, 0) * CFrame.Angles(0, math.rad(spin + (layer.Turn or 0) * alpha), 0))
		part.Transparency = along(clear, alpha)
		for _, link in bones do
			-- The tip follows a bit after the foot, so it whips over.
			local own = math.clamp(alpha - late[link.Finger] * alpha - (link.Link - 1) * 0.05, 0, 1)
			local bend = flow(curls, own) * more[link.Finger] * (0.15 + 0.2 * link.Link)
			local stretch = if link.Link > 1 then (more[link.Finger] - 0.8) * 2.4 * math.sin(alpha * math.pi) * by else 0
			link.Bone.Transform = CFrame.new(link.Up * stretch) * CFrame.fromAxisAngle(link.Axis, math.rad(bend))
		end
	end)
	model.Parent = host
end

-- Neon can't have a picture, so the glowing ones lose theirs.
local function dress(part: MeshPart, layer: Layer, options: Options)
	part.Color = colorOf(layer.Color, options.Color)
	part.Material = if layer.Neon then Enum.Material.Neon else Enum.Material.SmoothPlastic
	local look = part:FindFirstChildWhichIsA("SurfaceAppearance")
	if layer.Neon and look then
		look:Destroy()
	end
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
	dress(part, layer, options)
	part.Transparency = clear[1]
	if layer.Steps then
		-- It goes through all its sizes, such as up and back down, and is moved every frame.
		local steps = layer.Steps
		local wide, high, deep = {}, {}, {}
		for index, step in steps do
			wide[index], high[index], deep[index] = step[1], step[2], step[3]
		end
		addLive(part, time, function(alpha)
			local size = sizeOf({ flow(wide, alpha), flow(high, alpha), flow(deep, alpha) })
			part.Size = size
			part.CFrame = frame * CFrame.Angles(0, math.rad((layer.Turn or 0) * alpha), 0) * CFrame.new(-origin * size)
			part.Transparency = along(clear, alpha)
		end)
		part.Parent = host
		return
	end
	local on = options.On
	if on then
		local offset = frame.Position - on.Position
		addLive(part, time, function(alpha)
			local grown = TweenService:GetValue(alpha, layer.Ease or Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
			local size = first:Lerp(last, grown)
			part.Size = size
			part.CFrame = CFrame.new(on.Position + offset) * frame.Rotation * CFrame.new(-origin * size)
			part.Transparency = along(clear, alpha)
		end)
		part.Parent = host
		return
	end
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
	if #clear > 2 then
		addLive(part, time, function(alpha)
			part.Transparency = along(clear, alpha)
		end)
		return
	end
	-- Stays solid while it's fast, then goes quickly.
	TweenService:Create(part, TweenInfo.new(time, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Transparency = clear[2] }):Play()
end

-- Meshes that are thrown, such as drops. They follow a formula, so there's no physics. All of them share one connection.
type Thrown = {
	Part: MeshPart,
	Layer: Layer,
	From: Vector3,
	Speed: Vector3,
	Turn: CFrame, -- how it's turned at the start
	Spin: Vector3,
	Studs: Vector3, -- its size when Size is 1
	Scale: number,
	Life: number,
	Age: number,
}
local thrown: { Thrown } = {}
local pace, paceUntil = 1, 0
local moving: RBXScriptConnection? = nil

local function between(values: { number }?, otherwise: number): number
	if not values then
		return otherwise
	end
	return values[1] + (values[2] - values[1]) * math.random()
end

-- Slows down everything that is thrown, for slow motion. Call it every frame. It wears off by itself.
function Vfx.setPace(to: number)
	pace, paceUntil = to, os.clock() + 0.2
end

local function moveThrown(dt: number)
	if os.clock() < paceUntil then
		dt *= pace
	end
	for index = #thrown, 1, -1 do
		local bit = thrown[index]
		bit.Age += dt
		if bit.Age >= bit.Life or not bit.Part.Parent then
			bit.Part:Destroy()
			thrown[index] = thrown[#thrown]
			table.remove(thrown)
			continue
		end
		local layer, age = bit.Layer, bit.Age
		local drag = math.max(layer.Drag or 0, 0.01)
		local slowed = math.exp(-drag * age)
		local fall = Vector3.yAxis * (layer.Gravity or 0) * bit.Scale
		local position = bit.From + bit.Speed * (1 - slowed) / drag - fall * age * age / 2
		local alpha = age / bit.Life
		bit.Part.Size = (bit.Studs * along(layer.Size or { 1 }, alpha)):Max(Vector3.one * TINY)
		-- Fades in the last part of its life, on top of its own Clear.
		local clear = if layer.Clear then along(layer.Clear, alpha) else 0
		bit.Part.Transparency = clear + (1 - clear) * math.max((alpha - 0.7) / 0.3, 0) ^ 2
		local speed = bit.Speed * slowed - fall * age
		if layer.Along and speed.Magnitude > 0.1 then
			-- Its top points where it flies.
			bit.Part.CFrame = CFrame.lookAlong(position, speed) * CFrame.Angles(math.rad(between(layer.Angle, 0) - 90), 0, 0)
		else
			local spin = bit.Spin * age
			bit.Part.CFrame = CFrame.new(position) * CFrame.Angles(spin.X, spin.Y, spin.Z) * bit.Turn
		end
	end
	if #thrown == 0 and moving then
		moving:Disconnect()
		moving = nil
	end
end

local function throwMesh(layer: Layer, at: CFrame, options: Options, host: Instance)
	local template = meshes:FindFirstChild(layer.Mesh :: string) :: MeshPart?
	if not template then
		warnOnce(`The effect mesh {layer.Mesh} isn't in ReplicatedStorage.VfxMeshes`)
		return
	end
	local scale = options.Scale or 1
	local widest = math.max(template.Size.X, template.Size.Y, template.Size.Z)
	local count = math.min(math.round((layer.Count :: number) * (options.Amount or 1) * Power.amount()), settings.MaxThrown - #thrown)
	for _ = 1, count do
		local lean = math.rad(layer.Spread or 0)
		-- Evenly over the part of a ball that Spread reaches, so they don't bunch up in the middle.
		local up = 1 - math.random() * (1 - math.cos(lean))
		local side, around = math.sqrt(1 - up * up), math.random() * math.pi * 2
		local direction = at:VectorToWorldSpace(Vector3.new(math.cos(around) * side, up, math.sin(around) * side))
		local spin = math.rad(between(layer.Spin, 0))
		local part = template:Clone()
		dress(part, layer, options)
		part.Size = Vector3.one * TINY
		part.CFrame = at
		part.Parent = host
		table.insert(thrown, {
			Part = part,
			Layer = layer,
			From = at.Position + direction * (layer.Radius or 0) * scale,
			Speed = direction * between(layer.Speed, 0) * scale,
			Turn = CFrame.Angles(math.random() * 6, math.random() * 6, math.random() * 6),
			Spin = Vector3.new(spin, spin * 0.7, spin * 0.4),
			Studs = template.Size / widest * scale * (1 + (math.random() * 2 - 1) * (layer.Vary or 0)),
			Scale = scale,
			Life = between(layer.Life, 1),
			Age = 0,
		})
	end
	if not moving and #thrown > 0 then
		moving = RunService.PreRender:Connect(moveThrown)
	end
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
		longest = math.max(longest, delay + (if layer.Bits or layer.Count then (layer.Life or { 1, 1 })[2] else layer.Time or 0.5))
		local function run()
			if not host.Parent then
				return -- cut short
			end
			if layer.Mesh and layer.Count then
				throwMesh(layer, frame, options, host)
			elseif layer.Rig then
				playRig(layer, frame, options, host)
			elseif layer.Mesh then
				playMesh(layer, frame, options, host)
			elseif layer.Light then
				playLight(layer, options, host)
			else
				local emitter = newEmitter(layer, options)
				if emitter then
					emitter.Parent = if layer.Radius then newHost(frame, layer.Radius * 2 * scale, host) else host
					emitter:Emit(math.max(math.round((layer.Count or 1) * (if (layer.Count or 1) > 3 then (options.Amount or 1) * Power.amount() else 1)), 1))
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
		emitter.Rate = (layer.Rate or 0) * (options.Amount or 1) * Power.amount()
		emitter.Enabled = true
		emitter.Parent = host
		longest = math.max(longest, (layer.Life or { 1, 1 })[2])
		table.insert(emitters, emitter)
	end
	local stopped = false
	return {
		set = function(isOn)
			for _, emitter in emitters do
				emitter.Enabled = isOn and not stopped
			end
		end,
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
	table.move(rigs:GetChildren(), 1, #rigs:GetChildren(), #assets + 1, assets)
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

--!strict
-- The animation before a special catch is shown. Epic has the first one, and every rarity after that is longer and bigger:
--   Epic       a bubble that beats like a heart and bursts
--   Legendary  small clams give their pearls to a golden one, until it opens
--   Mythic     tentacles crush a giant crystal in a thunderstorm
--   Ascended   it climbs through rings to the light
--   Divine     two wings open around it
--   Celestial  planets line up and fall into it
--   Eternal    a clock counts to twelve, then time runs back
--   Secret     three rings lock into a gate, and something comes out of it
--   Forgotten  the world breaks like glass, and then each creature has its own
-- It starts and ends behind the white flash, so CastCutscene.reveal follows it. Times are CatchShow in GameConfig.
--
-- A show is a function that makes its models and returns a Show. Its Update puts everything where it belongs at a
-- moment. It only depends on the time, so it's smooth at any frame rate.
-- Everything is measured in units. The fish is always 10 units long, so a show fits every fish. -Z is where it looks.

local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local Effects = require(Shared:WaitForChild("Effects"))
local Palette = require(Shared:WaitForChild("Palette"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local Vfx = require(script.Parent:WaitForChild("Vfx"))

local settings = GameConfig.CatchShow
local meshes = ReplicatedStorage:WaitForChild("VfxMeshes") :: any
local rigs = ReplicatedStorage:WaitForChild("VfxRigs") :: any -- meshes with bones
local Style, Direction = Enum.EasingStyle, Enum.EasingDirection
local TINY = 0.05
local FISH_UNITS = 10
local SEA_TILE = 50.4 -- units that the picture of the sea covers. Swell in make_vfx_meshes.py has the same: 36 studs of 1.4
local INK, PEARL, BUTTER, FOAM = Palette.Ink, Palette.Pearl, Palette.Butter, Palette.Map.Foam
local GOLD = Palette.Rarity.Legendary

type Piece = { Part: MeshPart, Size: Vector3, Origin: Vector3, Now: Vector3? } -- Now is the size it has on the screen
type Rig = { Model: Model, Part: MeshPart, Bones: { { Bone: Bone, In: Vector3, Side: Vector3 } }, By: number }
type Ribbon = { Beam: Beam, From: Attachment, To: Attachment }
type Show = {
	Length: number, -- seconds
	Hits: { { number } }, -- the big moments, and how strongly time bends around each. See speedAt
	Cues: { { At: number, Run: () -> () } }, -- things that happen once, such as sounds and effects, in order
	Update: (number) -> (),
	After: ((number) -> ())?, -- like Update, for what stays around the fish while its name shows
	Leave: (() -> ())?, -- leaves the world, for a show that was skipped before it did
}

local CatchShow = {}

-- 0 before from, 1 after to, and a smooth way between.
local function smooth(time: number, from: number, to: number, style: Enum.EasingStyle?, direction: Enum.EasingDirection?): number
	return TweenService:GetValue(math.clamp((time - from) / (to - from), 0, 1), style or Style.Sine, direction or Direction.InOut)
end

local function mix(from: number, to: number, alpha: number): number
	return from + (to - from) * alpha
end

-- Jumps to 1 at a moment and dies out. A higher fade is shorter.
local function kick(time: number, at: number, fade: number): number
	return if time < at then 0 else math.exp(-(time - at) * fade)
end

-- What stays around the catch lasts for a moment and then goes: 0 while it's there and 1 when it's gone.
local function gone(time: number): number
	return smooth(time, settings.StayTime, settings.StayTime + settings.GoTime)
end

local function turn(x: number, y: number, z: number): CFrame
	return CFrame.Angles(math.rad(x), math.rad(y), math.rad(z))
end

-- Slow right before a hit, fast through it, then normal again. All of it is one smooth curve, so nothing jerks.
local function speedAt(hits: { { number } }, time: number): number
	local speed = 1
	for _, hit in hits do
		local before = (time - hit[1] + settings.SlowTime * 0.6) / settings.SlowTime
		local after = (time - hit[1] - settings.RushTime) / settings.RushTime
		speed += hit[2] * (settings.RushBy * math.exp(-after * after) - settings.SlowTo * math.exp(-before * before))
	end
	return math.max(speed, settings.SlowestSpeed)
end

-- How see-through a spreading ring is. It comes up softly, is never solid, and fades out as it grows.
local function waveClear(age: number): number
	return 1 - 0.5 * smooth(age, 0, 0.12) * (1 - age) ^ 1.3
end

local Stage = {}
Stage.__index = Stage

local function newStage(cutscene: any, shape: Model, glow: Color3): any
	local size = shape:GetExtentsSize()
	local parts = {}
	for _, part in shape:GetDescendants() do
		if part:IsA("BasePart") then
			table.insert(parts, part)
		end
	end
	return setmetatable({
		cutscene = cutscene,
		folder = cutscene.folder,
		shape = shape,
		shapeParts = parts,
		shapeScale = shape:GetScale(),
		shapeBy = 1,
		glow = glow,
		center = cutscene.hookPosition :: Vector3,
		unit = math.max(size.X, size.Y, size.Z) / FISH_UNITS, -- studs
		calm = cutscene.effectAmount(), -- lower with Reduce Motion
		pieces = {} :: { Piece },
		ribbons = {} :: { Ribbon },
	}, Stage)
end

function Stage.piece(self: any, mesh: string, color: Color3, neon: boolean?, clear: number?): Piece
	local part = meshes[mesh]:Clone() :: MeshPart
	local piece = { Part = part, Size = part.Size, Origin = part:GetAttribute("Origin") or Vector3.zero }
	part.Color = color
	part.Material = if neon then Enum.Material.Neon else Enum.Material.SmoothPlastic
	local look = part:FindFirstChildWhichIsA("SurfaceAppearance")
	if neon and look then
		look:Destroy() -- it would stop the glow
	end
	part.Transparency = clear or 0
	part.Size = Vector3.one * TINY
	part.CFrame = CFrame.new(self.center)
	part.LocalTransparencyModifier = 1
	part.Parent = self.folder
	table.insert(self.pieces, piece)
	return piece
end

function Stage.pieceList(self: any, count: number, mesh: string, color: Color3, neon: boolean?, clear: number?): { Piece }
	local list = {}
	for index = 1, count do
		list[index] = self:piece(mesh, color, neon, clear)
	end
	return list
end

function Stage.putWorld(_self: any, piece: Piece, world: CFrame, growth: Vector3)
	local part = piece.Part
	if math.min(growth.X, growth.Y, growth.Z) < 0.002 then
		part.LocalTransparencyModifier = 1
		return
	end
	part.LocalTransparencyModifier = 0
	local size = (piece.Size * growth):Max(Vector3.one * TINY)
	if piece.Now ~= size then -- most pieces only move, and a new size costs much more
		piece.Now = size
		part.Size = size
	end
	part.CFrame = world * CFrame.new(-piece.Origin * size)
end

-- Puts a piece at a place in units. by is how many times its own size, and 0 hides it.
function Stage.put(self: any, piece: Piece, frame: CFrame, by: number | Vector3)
	local growth = if typeof(by) == "number" then Vector3.one * by else by :: Vector3
	self:putWorld(piece, CFrame.new(self.center + frame.Position * self.unit) * frame.Rotation, growth * self.unit)
end

-- A mesh with a chain of bones, B1 at its base. It grows up, and its front is -X.
function Stage.rig(self: any, name: string, color: Color3): Rig
	local model = Instance.new("Model")
	local part = rigs[name]:Clone() :: MeshPart
	part.Color = color
	part.LocalTransparencyModifier = 1
	part.Parent = model
	model.PrimaryPart = part
	local bones = {}
	for index = 1, 99 do
		local bone = part:FindFirstChild(`B{index}`, true) :: Bone?
		if not bone then
			break
		end
		-- Which way its own axes point, so it can bend to the front and to the side.
		local facing = part.CFrame:ToObjectSpace(bone.TransformedWorldCFrame).Rotation:Inverse()
		bones[index] = { Bone = bone, In = facing * Vector3.zAxis, Side = facing * Vector3.xAxis }
	end
	model.Parent = self.folder
	local rig = { Model = model, Part = part, Bones = bones, By = 1 }
	table.insert(self.pieces, rig)
	return rig
end

-- bend gets where a bone is, from 0 at the base to 1 at the tip, and returns how many degrees it bends to the front and to the side.
function Stage.putRig(self: any, rig: Rig, frame: CFrame, by: number, bend: (number) -> (number, number))
	by *= self.unit
	if by < 0.02 then
		rig.Part.LocalTransparencyModifier = 1
		return
	end
	rig.Part.LocalTransparencyModifier = 0
	if math.abs(by / rig.By - 1) > 0.002 then
		rig.By = by
		rig.Model:ScaleTo(by)
	end
	rig.Model:PivotTo(CFrame.new(self.center + frame.Position * self.unit) * frame.Rotation)
	for index, link in rig.Bones do
		local front, side = bend((index - 1) / (#rig.Bones - 1))
		link.Bone.Transform = CFrame.fromAxisAngle(link.In, math.rad(front)) * CFrame.fromAxisAngle(link.Side, math.rad(side))
	end
end

function Stage.hideAll(self: any)
	for _, piece in self.pieces do
		piece.Part.LocalTransparencyModifier = 1
	end
	for _, ribbon in self.ribbons do
		ribbon.Beam.Enabled = false
	end
end

-- An invisible spot in the middle that holds ribbons and lasting effects.
function Stage.holder(self: any): Part
	if not self.held then
		local held = Instance.new("Part")
		held.Anchored, held.CanCollide, held.CanQuery, held.CanTouch = true, false, false, false
		held.Transparency = 1
		held.Size = Vector3.one
		held.Parent = self.folder
		self.held = held
	end
	self.held.CFrame = CFrame.new(self.center)
	return self.held
end

-- A flat band with a picture that slides along it, for waterfalls and light. long is how many units one picture covers, and speed how many
-- pictures pass by in a second.
function Stage.ribbon(self: any, picture: string, color: Color3, clear: NumberSequence, long: number, speed: number): Ribbon
	local holder = self:holder()
	local beam, from, to = Instance.new("Beam"), Instance.new("Attachment"), Instance.new("Attachment")
	from.Parent, to.Parent = holder, holder
	beam.Attachment0, beam.Attachment1 = from, to
	beam.Texture = `rbxassetid://{Effects.Pictures[picture].Id}`
	beam.TextureMode = Enum.TextureMode.Wrap
	beam.TextureLength = long * self.unit
	beam.TextureSpeed = speed
	beam.Color = ColorSequence.new(color)
	beam.Transparency = clear
	beam.LightInfluence = 0
	beam.Segments = 24
	beam.Enabled = false
	beam.Parent = holder
	local ribbon = { Beam = beam, From = from, To = to }
	table.insert(self.ribbons, ribbon)
	return ribbon
end

-- It leaves from along its X axis, arrives along that of to, and is wide along their Y axis. bend is how far it keeps to those directions.
function Stage.putRibbon(self: any, ribbon: Ribbon, from: CFrame, to: CFrame, wide: number, wideEnd: number, bend: number, bendEnd: number)
	local beam, unit = ribbon.Beam, self.unit
	beam.Enabled = wide > 0.01
	ribbon.From.WorldCFrame = CFrame.new(self.center + from.Position * unit) * from.Rotation
	ribbon.To.WorldCFrame = CFrame.new(self.center + to.Position * unit) * to.Rotation
	beam.Width0, beam.Width1 = wide * unit, wideEnd * unit
	beam.CurveSize0, beam.CurveSize1 = bend * unit, bendEnd * unit
end

-- A sea up to the horizon with the same stud picture as the sea of the map, darker by tint. The part around the fish is a mesh with bones, so
-- the water itself can swell and roll. Returns what moves it: its height, and wave(distance, angle), how high the water stands there in units.
-- wave has to be 0 or more, and 0 from 58 units on.
function Stage.sea(self: any, tint: Color3): (number, (number, number) -> number) -> ()
	local sheet = Instance.new("Part")
	sheet.Anchored, sheet.CanCollide, sheet.CanQuery, sheet.CanTouch, sheet.CastShadow = true, false, false, false, false
	sheet.Material = Enum.Material.SmoothPlastic
	sheet.Color = Palette.Map.OpenWater:Lerp(INK, 0.42)
	sheet.Size = Vector3.new(2040, 1, 2040) -- the sky ball cuts off its corners, so the horizon is round
	local picture = Instance.new("Texture")
	picture.Texture = `rbxassetid://{Effects.Pictures.StudSea.Id}`
	picture.Face = Enum.NormalId.Top
	picture.Color3 = tint
	local tile = SEA_TILE * self.unit
	picture.StudsPerTileU, picture.StudsPerTileV = tile, tile
	picture.OffsetStudsU, picture.OffsetStudsV = -1020 % tile, -1020 % tile -- a corner of the picture is under the fish, like on the mesh
	picture.Parent = sheet

	local model = Instance.new("Model")
	local part = rigs.Swell:Clone() :: MeshPart
	part.Color = sheet.Color
	local look = part:FindFirstChildWhichIsA("SurfaceAppearance")
	if look then
		look.Color = tint
	end
	part.Parent = model
	model.PrimaryPart = part
	local pivot = part:GetPivot()
	local bones = {}
	for _, bone in part:GetDescendants() do
		if bone:IsA("Bone") and string.match(bone.Name, "^W") then
			local place = pivot:ToObjectSpace(bone.TransformedWorldCFrame)
			local out = place.Position * Vector3.new(1, 0, 1)
			local own = place.Rotation:Inverse() -- which way its own axes point
			local side = if out.Magnitude > 0.5 then out.Unit:Cross(Vector3.yAxis) else Vector3.xAxis
			table.insert(bones, { Bone = bone, Far = out.Magnitude, Angle = math.atan2(out.Z, out.X), Up = own * Vector3.yAxis, Side = own * side })
		end
	end
	model:ScaleTo(self.unit)
	table.insert(self.pieces, { Part = part })
	return function(level: number, wave: (number, number) -> number)
		local unit = self.unit
		sheet.CFrame = CFrame.new(self.center + Vector3.new(0, level * unit - 0.5, 0))
		model:PivotTo(CFrame.new(self.center + Vector3.new(0, (level + 0.05) * unit, 0)))
		part.LocalTransparencyModifier = 0
		for _, link in bones do
			local slope = if link.Far > 0.5 then (wave(link.Far + 1, link.Angle) - wave(link.Far - 1, link.Angle)) / 2 else 0
			link.Bone.Transform = CFrame.new(link.Up * wave(link.Far, link.Angle) * unit) * CFrame.fromAxisAngle(link.Side, math.atan(slope))
		end
		if not sheet.Parent then
			sheet.Parent = self.folder
			model.Parent = self.folder
		end
	end
end

-- Moves the dark fish. heat goes from black to its glowing color.
function Stage.fish(self: any, frame: CFrame, by: number, heat: number)
	by = math.max(by, 0.01)
	if math.abs(by - self.shapeBy) > 0.001 then
		self.shapeBy = by
		self.shape:ScaleTo(self.shapeScale * by)
	end
	self.shape:PivotTo(CFrame.new(self.center + frame.Position * self.unit) * frame.Rotation)
	local hot = math.clamp(heat, 0, 1)
	for _, part in self.shapeParts do
		part.Color = INK:Lerp(self.glow, hot)
		part.Material = if hot > 0.04 then Enum.Material.Neon else Enum.Material.SmoothPlastic
	end
end

function Stage.zoom(self: any, view: number)
	view = math.clamp(view, 5, 100)
	self.cutscene.fieldOfView, self.cutscene.fieldOfViewGoal = view, view
end

-- yaw 0 looks at the face of the fish. half is how many units fit between the middle and the top of the screen.
-- near below 1 brings the camera closer, which makes everything look deeper.
function Stage.look(self: any, yaw: number, height: number, half: number, aim: Vector3?, near: number?)
	local cutscene = self.cutscene
	local away = math.min(settings.CameraUnits * self.unit * (near or 1), cutscene.room - 2)
	local angle = math.rad(yaw)
	local direction = Vector3.new(math.sin(angle), height, -math.cos(angle)).Unit
	local target = self.center + (aim or Vector3.zero) * self.unit
	cutscene:_cutCamera(CFrame.lookAt(target + direction * away, target))
	self:zoom(math.deg(2 * math.atan(half * self.unit / away)))
end

function Stage.shake(self: any, power: number, zoom: number)
	self.cutscene:shake(power, zoom)
end

function Stage.effect(self: any, name: string, place: Vector3, scale: number, color: Color3?, facing: CFrame?)
	Vfx.play(name, CFrame.new(self.center + place * self.unit) * (facing or CFrame.identity), {
		Scale = scale * self.unit,
		Color = color or self.glow,
		Parent = self.folder,
	})
end

-- Dims the water around the scene. 0 is normal and 1 hides everything outside the free room.
function Stage.dim(self: any, alpha: number, color: Color3)
	if not self.normal then
		self.normal = { Color = Lighting.FogColor, From = Lighting.FogStart, To = Lighting.FogEnd }
	end
	local normal, room = self.normal, self.cutscene.room
	Lighting.FogColor = normal.Color:Lerp(color, alpha)
	Lighting.FogStart = mix(normal.From, room * 0.8, alpha)
	Lighting.FogEnd = mix(normal.To, room * 1.8, alpha)
end

-- Leaves the world for an empty place of one color, far away from the map. The cutscene puts the light back when it ends.
-- clouds is the color of the studded clouds painted on its sky, and clear how see-through they are. Returns how far it moved.
function Stage.void(self: any, color: Color3, shade: Color3, clouds: Color3?, clear: number?): Vector3
	local cutscene = self.cutscene
	-- Always the same height. Counted from the hook, a deep cast would end up inside the island.
	local offset = Vector3.yAxis * (settings.VoidHeight - self.center.Y)
	self.center += offset
	cutscene.hookPosition = self.center
	cutscene.room = settings.VoidRoom
	Workspace.CurrentCamera.CFrame += offset -- effects check how far away the camera is
	Lighting.FogStart, Lighting.FogEnd = 1e5, 1e5
	Lighting.Ambient, Lighting.OutdoorAmbient = shade, shade
	Lighting.Brightness = settings.VoidSun
	Lighting.ColorShift_Top = Color3.new()
	self.sky = self:piece("Globe", color, true)
	self.skyClouds = {}
	if clouds then
		for third = 1, 3 do -- of a circle. Each has the picture twice, so there's no seam
			local band = self:ribbon("StudSky", clouds, NumberSequence.new(clear or 0.75), 1, 0.006)
			band.Beam.TextureMode, band.Beam.TextureLength = Enum.TextureMode.Stretch, 2
			self.skyClouds[third] = band
		end
	end
	self:showSky()
	return offset
end

function Stage.showSky(self: any)
	if self.sky then
		self:putWorld(self.sky, CFrame.new(self.center), Vector3.one * settings.VoidSize)
		local far = math.min(134, 740 / self.unit) -- just inside of that
		for third, band in self.skyClouds do
			local from = CFrame.Angles(0, math.rad(third * 120), 0) * CFrame.new(0, 0, far)
			local to = CFrame.Angles(0, math.rad(third * 120 + 120), 0) * CFrame.new(0, 0, far)
			self:putRibbon(band, from, to, 1.04 * far, 1.04 * far, 0.77 * far, 0.77 * far)
		end
	end
end

-- Straight behind the fish, seen from the camera, and turned to it.
function Stage.behind(self: any, far: number): CFrame
	local ahead: Vector3 = self.cutscene.cameraAt.LookVector
	return CFrame.new(ahead * far) * CFrame.lookAt(Vector3.zero, -ahead)
end

function Stage.caption(self: any, text: string?)
	self.onCaption(text)
end

-- A copy of the player's own character, about 3 units tall.
function Stage.playerCopy(self: any): { put: (CFrame) -> (), remove: () -> () }?
	local character = Players.LocalPlayer.Character
	if not character then
		return nil
	end
	local archivable = character.Archivable
	character.Archivable = true
	local copy = character:Clone()
	character.Archivable = archivable
	for _, thing in copy:GetDescendants() do
		if thing:IsA("LuaSourceContainer") or thing:IsA("Tool") or thing:IsA("BillboardGui") or thing:IsA("Sound") then
			thing:Destroy()
		elseif thing:IsA("BasePart") then
			thing.CanCollide, thing.CanQuery, thing.CanTouch, thing.CastShadow = false, false, false, false
			thing.Anchored = true
		end
	end
	local humanoid = copy:FindFirstChildOfClass("Humanoid")
	if humanoid then
		humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
		humanoid.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
		humanoid.EvaluateStateMachine = false
	end
	copy:ScaleTo(copy:GetScale() * 3 * self.unit / copy:GetExtentsSize().Y)
	return {
		put = function(frame: CFrame)
			copy:PivotTo(CFrame.new(self.center + frame.Position * self.unit) * frame.Rotation)
			if copy.Parent ~= self.folder then
				copy.Parent = self.folder
			end
		end,
		remove = function()
			copy:Destroy()
		end,
	}
end

local SHOWS: { [string]: (any) -> Show } = {}

---------------------------------------------------------------------------
-- Epic: something is inside a bubble. It beats three times, swells up and bursts.
function SHOWS.Epic(stage: any): Show
	local bubble = stage:piece("Globe", stage.glow, false, 0.6)
	local ribbons = { stage:piece("Helix", stage.glow:Lerp(INK, 0.35), true, 0.1), stage:piece("Helix", PEARL, true, 0.45) }
	local stars = stage:pieceList(6, "Star", BUTTER, true)
	local BEATS = { 1, 1.5, 1.95 }
	local function beat(index: number)
		return function()
			stage:effect("ShowBeat", Vector3.zero, 0.8 + index * 0.15)
			stage:shake(0.2 + index * 0.15, 2 + index * 2)
			Sfx.play("DieBoom", 0.7 + index * 0.25, 0.8 + index * 0.15)
			Sfx.play("Lunge", 0.5 + index * 0.2, 0.9 + index * 0.15)
		end
	end
	return {
		Length = 2.7,
		Hits = { { BEATS[3], 0.4 }, { 2.45, 1 } },
		Cues = {
			{ At = 0.05, Run = function()
				Sfx.play("Rise", 1, 1.4)
				stage:effect("ShowBubbles", Vector3.new(0, -4, 0), 1)
			end },
			{ At = BEATS[1], Run = beat(1) },
			{ At = BEATS[2], Run = beat(2) },
			{ At = BEATS[3], Run = beat(3) },
			{ At = 2.45, Run = function()
				stage:effect("ShowBurst", Vector3.zero, 1)
				stage:shake(0.8, 10)
				Sfx.play("BiteBoom", 0.8, 1.2)
				Sfx.play("Splash", 0.8, 1.1)
			end },
		},
		Update = function(t)
			local pulse = kick(t, BEATS[1], 7) + 1.3 * kick(t, BEATS[2], 7) + 1.7 * kick(t, BEATS[3], 7)
			local swell = smooth(t, 2.1, 2.7, Style.Quint, Direction.In)
			local size = 1.3 * smooth(t, 0, 0.6, Style.Back, Direction.Out) * (1 + 0.05 * pulse + 0.7 * swell)
			local wobble = 0.03 * math.sin(t * 7)
			stage:put(bubble, CFrame.identity, Vector3.new(size * (1 + wobble), size * (1 - wobble), size * (1 + wobble)))
			bubble.Part.Transparency = 0.6 - 0.12 * math.min(pulse, 1) + 0.35 * smooth(t, 2.45, 2.7)
			stage:fish(CFrame.new(0, 0.4 * math.sin(t * 3), 0) * turn(10 * math.sin(t * 2.2), 40 - 40 * smooth(t, 0, 2.4), 0), 1 + 0.03 * pulse, 0.12 * pulse + swell)

			local spin = 130 * t + 200 * t * t
			local tight = smooth(t, 0.2, 2.2)
			for index, ribbon in ribbons do
				local high = 0.95 * smooth(t, 0.15 * index, 0.8 + 0.15 * index, Style.Quint, Direction.Out)
				local wide = mix(2.7, 1.75, tight) + 0.2 * index + 1.5 * swell
				stage:put(ribbon, CFrame.new(0, -5 * high, 0) * turn(0, (if index == 1 then spin else 90 - spin * 0.7) * stage.calm, 0), Vector3.new(wide, high, wide))
			end
			for index, star in stars do
				local angle = math.rad(index * 60 + spin * 0.5 * stage.calm)
				local far = mix(13, 8.5, tight) + 8 * swell
				local grown = 0.28 * smooth(t, 0.3 + index * 0.07, 0.7 + index * 0.07, Style.Back, Direction.Out)
				stage:put(star, CFrame.new(math.cos(angle) * far, 3 * math.sin(angle * 2 + t), math.sin(angle) * far) * turn(0, t * 200 + index * 40, 0), grown)
			end
			stage:look(mix(35 - 100 * stage.calm, 35, smooth(t, 0, 2.6, Style.Quad, Direction.Out)), 0.2, mix(15, 10, smooth(t, 0, 2.2)), nil, 1.7)
		end,
		After = function(t)
			for index, star in stars do
				local angle = math.rad(index * 60 + t * 40)
				stage:put(star, CFrame.new(math.cos(angle) * 8, 2.5 * math.sin(angle * 2 + t), math.sin(angle) * 8) * turn(0, t * 90 + index * 40, 0), 0.16 * smooth(t, 0.2, 0.9) * (1 - gone(t)))
			end
		end,
	}
end

---------------------------------------------------------------------------
-- Legendary: a golden clam rises on its own little reef. Three small clams open and give it their pearls. Each one shakes it and more light
-- leaks out, until it opens and all the pearls dance around the fish.
function SHOWS.Legendary(stage: any): Show
	local DEEP = Palette.Map.DeepWater:Lerp(INK, 0.55)
	local shells, linings = stage:pieceList(2, "Shell", Palette.Map.Lantern), stage:pieceList(8, "ShellInside", PEARL:Lerp(Palette.World.CoralPink, 0.35))
	table.move(stage:pieceList(6, "Shell", Palette.World.CoralPink), 1, 6, 3, shells) -- the small ones
	local light = stage:piece("Globe", BUTTER, true)
	local rays = { stage:piece("RayFan", BUTTER, true, 0.76), stage:piece("RayFan", PEARL, true, 0.92) }
	local beams = stage:pieceList(4, "LightCone", BUTTER, true, 0.9)
	local ribbons = { stage:piece("Helix", BUTTER, true, 0.5), stage:piece("Helix", PEARL, true, 0.72) }
	local rock, sand = stage:piece("IsleRock", Palette.Map.Cliff:Lerp(INK, 0.35)), stage:piece("IsleGrass", Palette.Map.Sand:Lerp(INK, 0.2))
	local pearls = stage:pieceList(12, "Globe", PEARL, true)
	local corals = {}
	local HUES = { Palette.World.CoralPink, Palette.Map.Shallows, Palette.Map.Lantern } -- never stage.glow, or it gives the mutation away
	-- Around the clam: angle, distance and size. The camera comes from about 25 degrees, so the front stays low and open.
	local REEF = { { 122, 13, 1.25 }, { 150, 14, 1.7 }, { 178, 13, 1.35 }, { 205, 14, 1.75 }, { 232, 13.5, 1.3 }, { 258, 13, 1.05 }, { 285, 14, 0.8 }, { 100, 14.5, 0.8 }, { 0, 13.5, 0.5 }, { 58, 14.5, 0.5 } }
	for index in REEF do
		corals[index] = stage:piece("Coral", HUES[index % 3 + 1])
	end
	local GIVERS = { { 84, 12.5 }, { -36, 12.5 }, { 27, 13.5 } } -- where the small clams sit
	local SHAKES, OPEN, FLY = { 1.6, 2.2, 2.75 }, 3.35, 0.5
	local BIG = 1.6

	-- number 1 is the giant one. open is in degrees, around the hinge at its back.
	local function clam(number: number, hinge: CFrame, open: number, size: number)
		local flip = turn(0, 180, 0)
		local bottom, top = hinge * turn(-open * 0.12, 0, 0) * flip, hinge * turn(open * 0.88, 0, 0) * flip * turn(0, 0, 180)
		stage:put(shells[number * 2 - 1], bottom, size)
		stage:put(shells[number * 2], top, size)
		local raised = CFrame.new(0, 0.3 * size, 0) -- so no gold shows through the lining
		stage:put(linings[number * 2 - 1], bottom * raised, size)
		stage:put(linings[number * 2], top * raised, size)
	end
	local function around(angle: number, far: number, height: number): CFrame -- looks away from the middle
		return turn(0, -angle, 0) * CFrame.new(0, height, -far)
	end
	-- All pearls on two leaning rings around the fish.
	local function orbit(index: number, t: number, far: number): CFrame
		local lean = if index % 2 == 0 then 24 else -24
		return turn(lean, 0, lean * 0.6) * turn(0, index * 30 + t * (if index % 2 == 0 then 70 else -55) * stage.calm, 0) * CFrame.new(far, 0, 0)
	end
	local function shake(index: number)
		return function()
			stage:shake(0.35 + 0.2 * index, 3 + 2 * index)
			stage:effect("ShowLeak", Vector3.new(0, 0, -7), 0.8 + 0.25 * index)
			Sfx.play("DieBoom", 0.8 + 0.3 * index, 0.7 + 0.12 * index)
			Sfx.play("DieLand", 0.6, 0.6 + 0.15 * index)
			Sfx.play("Creak", 0.5 + 0.2 * index, 0.75 + 0.12 * index)
		end
	end
	local function give(index: number)
		return function()
			local spot = around(GIVERS[index][1], GIVERS[index][2], -4)
			stage:effect("ShowBeat", spot.Position, 0.35, BUTTER)
			Sfx.play("LinePop", 0.8, 0.9 + 0.15 * index)
			Sfx.play("Lunge", 0.5, 1.1 + 0.12 * index)
		end
	end
	return {
		Length = 4.8,
		Hits = { { SHAKES[3], 0.5 }, { OPEN, 1.1 }, { 4.45, 0.5 } },
		Cues = {
			{ At = 0.05, Run = function()
				Sfx.play("SceneStart")
				Sfx.play("Rise", 1, 0.95)
				Sfx.play("Surge", 0.6, 0.8)
				stage:effect("ShowBubbles", Vector3.new(0, -14, 0), 2.4)
			end },
			{ At = 0.75, Run = function()
				stage:effect("ShowBubbles", Vector3.new(0, -5, 0), 2)
			end },
			{ At = SHAKES[1] - FLY, Run = give(1) },
			{ At = SHAKES[1], Run = shake(1) },
			{ At = SHAKES[2] - FLY, Run = give(2) },
			{ At = SHAKES[2], Run = shake(2) },
			{ At = SHAKES[3] - FLY, Run = give(3) },
			{ At = SHAKES[3], Run = shake(3) },
			{ At = OPEN - 0.35, Run = function()
				stage:effect("ShowInhale", Vector3.zero, 1.2)
			end },
			{ At = OPEN, Run = function()
				stage:shake(1.2, 12)
				stage:effect("ShowOpen", Vector3.zero, 1.3)
				stage:effect("ShowBubbles", Vector3.new(0, -3, 0), 2.2)
				Sfx.play("BiteBoom")
				Sfx.play("LuckDone")
				Sfx.play("Creak", 1.2, 0.6)
				Sfx.play("Sweep", 0.8, 1.2)
			end },
			{ At = 4.45, Run = function()
				stage:effect("ShowBurst", Vector3.new(0, 4, 0), 1.3)
				stage:shake(1, 8)
				Sfx.play("BiteBoom", 0.8, 1.2)
			end },
		},
		Update = function(t)
			stage:dim(0.85 * smooth(t, 0, 0.9), DEEP)
			local rise = smooth(t, 0, 1.15, Style.Back, Direction.Out)
			local wide = smooth(t, OPEN, OPEN + 0.7, Style.Back, Direction.Out)
			local sink = smooth(t, OPEN, OPEN + 0.9)
			local hold = smooth(t, OPEN - 0.4, OPEN - 0.02, Style.Quad, Direction.In) * (1 - wide) -- it presses shut right before
			local open, shiver = 0, 0.9 * hold
			for index, at in SHAKES do
				open += (4 + 4 * index) * kick(t, at, 5)
				shiver += (0.6 + 0.25 * index) * kick(t, at, 5)
			end
			open = (open + 1.5 + math.sin(t * 5)) * (1 - hold) * (1 - wide) + 100 * wide
			local swing = mix(-70 * stage.calm, 0, smooth(t, 0, 1.4, Style.Quad, Direction.Out))
			local reef = turn(0, swing, 0) + Vector3.new(0, mix(-40, -1, rise) - 5 * sink, 0)
			local base = reef * CFrame.new(math.sin(t * 60) * 0.25 * shiver, 0, 0) * turn(0, 0, math.sin(t * 47) * 2 * shiver)
			clam(1, base * CFrame.new(0, 0, 7.5), open, BIG * (1 - 0.05 * hold))
			-- Light fills the closed clam, so nothing shows through it, and leaves with the fish.
			stage:put(light, base * CFrame.new(0, 0.3, 0), Vector3.new(1.95, 0.42, 1.2) * (1 - smooth(t, OPEN, OPEN + 0.25)))

			local ground = reef * CFrame.new(0, -8.6, 0)
			stage:put(rock, ground, Vector3.new(3.1, 2.2, 3.1))
			stage:put(sand, ground, Vector3.new(3.1, 1.6, 3.1))
			for index, spot in REEF do
				local grown = smooth(t, 0.35 + index * 0.06, 1 + index * 0.06, Style.Back, Direction.Out)
				local blown = kick(t, OPEN, 2.5) * 16 -- the opening pushes them away for a moment
				stage:put(corals[index], ground * around(spot[1], spot[2], 1.2) * turn(-blown + 3 * math.sin(t * 1.6 + index), index * 75, 3 * math.sin(t * 1.3 + index * 2)), spot[3] * grown)
			end
			for index, spot in GIVERS do
				local at = SHAKES[index] - FLY
				local grown = smooth(t, 0.55 + index * 0.1, 1.1 + index * 0.1, Style.Back, Direction.Out)
				local gape = 75 * smooth(t, at - 0.12, at + 0.25, Style.Back, Direction.Out) + 5 * math.sin(t * 3 + index * 2)
				local seat = ground * around(spot[1], spot[2], 4.1) * CFrame.new(0, 0, 2)
				clam(index + 1, seat, math.max(gape, 0), 0.5 * grown)
				-- Its pearl jumps in a high arc into the big clam.
				if t < OPEN then
					local flown = smooth(t, at, SHAKES[index], Style.Quad, Direction.In)
					local from, to = (seat * CFrame.new(0, 0.2, -2)).Position, (base * CFrame.new(0, 0, -4)).Position
					stage:put(pearls[index], CFrame.new(from:Lerp(to, flown) + Vector3.new(0, 9 * math.sin(math.pi * flown), 0)), if flown < 1 then 0.22 * grown else 0)
				end
			end

			local out = smooth(t, OPEN + 0.15, 4.6, Style.Quint, Direction.Out)
			local middle = Vector3.new(0, mix(base.Y, 2.5, out), 0)
			stage:fish(CFrame.new(middle) * turn(0, 360 * stage.calm * (1 - out) + 20, 0), mix(0.35, 1, out) * smooth(t, OPEN - 0.05, OPEN + 0.2), smooth(t, 4.2, 4.8, Style.Quad, Direction.In))
			if t >= OPEN then
				for index, pearl in pearls do
					local thrown = smooth(t, OPEN + index * 0.015, OPEN + 0.7 + index * 0.015, Style.Quint, Direction.Out)
					stage:put(pearl, CFrame.new(middle) * orbit(index, t, 11 * thrown), (0.12 + 0.03 * (index % 3)) * thrown)
				end
			end
			for index, ribbon in ribbons do
				local high = 1.5 * smooth(t, OPEN + 0.1 * index, OPEN + 0.6 + 0.1 * index, Style.Quint, Direction.Out)
				local width = 1.9 + 0.35 * index + 1.2 * smooth(t, 4.2, 4.8, Style.Quad, Direction.In)
				stage:put(ribbon, base * turn(0, t * (if index == 1 then 260 else -200) * stage.calm, 0), if high > 0 then Vector3.new(width, high, width) else 0)
			end
			for index, beam in beams do -- sunlight from above, behind everything
				local side = index * 13 - 32
				local grown = smooth(t, 0.2 + index * 0.12, 1.2 + index * 0.12)
				stage:put(beam, turn(0, -24, 0) * CFrame.new(side, 25, 17 + 2 * (index % 2)) * turn(0, 0, 180 + side * 0.25 + 5 * math.sin(t * 0.9 + index * 2)), Vector3.new(1.5, 3.4, 0.5) * grown)
			end
			for index, fan in rays do
				-- So long that their ends are never in the picture.
				local grown = (if index == 1 then 15 else 13) * smooth(t, OPEN, OPEN + 0.5, Style.Back, Direction.Out)
				stage:put(fan, stage:behind(18 + index) * turn(0, 0, t * (if index == 1 then 25 else -35)), grown)
			end
			local near = smooth(t, 1.1, 3.2)
			local back = smooth(t, OPEN, 4.5, Style.Quint, Direction.Out)
			stage:look(mix(64 * stage.calm, 22, smooth(t, 0, 3.3)), mix(0.1, 0.32, near), mix(18, 12.5, near) + 6 * back, Vector3.new(0, mix(-5, -1, rise) + 2.5 * back, 0), 1.7)
		end,
		-- The open clam waits under the fish, closes a bit and sinks. The pearls keep circling until then.
		After = function(t)
			local sink = gone(t)
			stage:dim(0.55 * (1 - sink), DEEP)
			clam(1, CFrame.new(0, -8 + 0.3 * math.sin(t * 1.2) - 26 * sink * sink, 6.5), 118 + 2 * math.sin(t * 1.5) - 80 * sink, if sink < 1 then 1.05 else 0)
			for index, pearl in pearls do
				stage:put(pearl, orbit(index, t, 10), (0.1 + 0.02 * (index % 3)) * (1 - sink))
			end
		end,
	}
end

---------------------------------------------------------------------------
-- Mythic: it's locked in a giant crystal. Tentacles come out of a whirlpool and crush it while lightning strikes.
function SHOWS.Mythic(stage: any): Show
	local NIGHT = Palette.WaterLight.TheAbyss.Fog:Lerp(INK, 0.6)
	local crystal, core = stage:piece("Cocoon", stage.glow, false, 0.45), stage:piece("Cocoon", stage.glow, true, 1)
	local whirl = { stage:piece("Vortex", stage.glow, true, 0.15), stage:piece("Vortex", PEARL, true, 0.35) }
	local tentacles = {}
	for index = 1, 6 do
		tentacles[index] = stage:rig("Tentacle", INK:Lerp(stage.glow, 0.22))
	end
	local bolts = stage:pieceList(3, "Lightning", PEARL, true)
	local cracks = stage:pieceList(3, "Crack", PEARL, true)
	local shards = stage:pieceList(12, "Shard", stage.glow, true)
	local STRIKES, GRAB, BREAK = { 2.75, 3.4, 4.05 }, 2.2, 5.2

	local function strike(index: number)
		return function()
			stage:shake(0.8 + 0.3 * index, 5 + 3 * index)
			stage:effect("ShowStrike", Vector3.new(0, 9, 0), 0.9 + 0.2 * index)
			Sfx.play("Thunder", 0.6 + 0.2 * index, 1.3 - 0.12 * index)
			Sfx.play("IceCrack", 0.5 + 0.2 * index, 1.25 - 0.12 * index)
			Sfx.play("Crack", 0.4 + 0.2 * index, 1.1 - 0.1 * index)
		end
	end
	return {
		Length = 5.75,
		Hits = { { GRAB, 0.8 }, { STRIKES[3], 0.5 }, { BREAK, 1.2 } },
		Cues = {
			{ At = 0.05, Run = function()
				Sfx.play("SceneStart", 1.2, 0.8)
				Sfx.play("RiseLong", 1, 1.15)
			end },
			{ At = 0.5, Run = function()
				stage:effect("ShowBubbles", Vector3.new(0, -8, 0), 2.2)
			end },
			{ At = 1.1, Run = function()
				Sfx.play("Splash", 0.6, 0.6)
				Sfx.play("Surge", 0.7, 0.8)
			end },
			{ At = GRAB, Run = function()
				stage:shake(0.9, 6)
				Sfx.play("DieBoom", 1.6, 0.6)
				Sfx.play("Crunch", 1, 0.7)
				Sfx.play("Creak", 0.9, 0.55)
				stage:effect("ShowBeat", Vector3.zero, 1.4)
			end },
			{ At = STRIKES[1], Run = strike(1) },
			{ At = STRIKES[2], Run = strike(2) },
			{ At = STRIKES[3], Run = strike(3) },
			{ At = 4.45, Run = function()
				Sfx.play("Stare", 1.2, 1.2)
				Sfx.play("IceCracks", 0.9, 1.3)
				stage:effect("ShowInhale", Vector3.zero, 1.4)
			end },
			{ At = BREAK, Run = function()
				stage:shake(2, 16)
				stage:effect("ShowShatter", Vector3.zero, 1.4)
				Sfx.play("Shatter", 1.1, 0.8)
				Sfx.play("Shards", 1, 0.9)
				Sfx.play("BiteBoom", 1.3, 0.8)
			end },
		},
		Update = function(t)
			stage:dim(0.9 * smooth(t, 0, 1.2), NIGHT)
			local rise = smooth(t, 0.1, 1.5, Style.Quint, Direction.Out)
			local squeeze = smooth(t, GRAB - 0.25, GRAB, Style.Quad, Direction.In)
			local hit = 0
			for _, at in STRIKES do
				hit += kick(t, at, 8)
			end
			local hold = smooth(t, 4.4, BREAK, Style.Quad, Direction.In) -- everything is still, and it lights up
			local broken = smooth(t, BREAK, BREAK + 0.5, Style.Quint, Direction.Out)
			local rattle = (0.35 * hit + 0.18 * squeeze * (1 - hold) + 0.12 * hold) * stage.calm
			local place = CFrame.new(math.sin(t * 61) * rattle, mix(-30, 0, rise), math.cos(t * 53) * rattle) * turn(0, 40 * (1 - rise) + 8 * t, 0)
			local size = Vector3.new(1.65, 1.15, 1.65) * (1 - 0.05 * squeeze) * (if t < BREAK then 1 else 0)
			stage:put(crystal, place, size)
			stage:put(core, place, size * 1.02)
			core.Part.Transparency = 1 - 0.55 * math.min(hit, 1) - 0.75 * hold
			stage:fish(CFrame.new(place.Position) * turn(6 * math.sin(t * 1.5), 25 * math.sin(t * 0.8), 0), 0.95 + 0.15 * broken, 0.35 * math.min(hit, 1) + 0.7 * hold + broken)

			for index, piece in whirl do
				local grown = (if index == 1 then 3.4 else 2.5) * smooth(t, 0.2, 1.4, Style.Quint, Direction.Out)
				stage:put(piece, CFrame.new(0, -13, 0) * turn(0, -t * (if index == 1 then 150 else 220) * stage.calm, 0), Vector3.new(grown, 1.2, grown))
			end
			-- They rise one after another, lean back, grab the crystal, and are thrown off when it breaks.
			for index, tentacle in tentacles do
				local up = smooth(t, 0.9 + index * 0.09, 1.8 + index * 0.09, Style.Back, Direction.Out)
				local size = (1.35 + 0.15 * (index % 2)) * up
				local lean = mix(-20, 4, squeeze) + 5 * math.sin(t * 1.7 + index * 1.7) * (1 - squeeze) - 22 * broken
				stage:putRig(tentacle, turn(0, index * 60 + 12 * t * stage.calm, 0) * CFrame.new(mix(12, 10, squeeze) + 4 * broken, -14, 0) * turn(0, 0, lean), size, function(share)
					-- A wave runs up to the tip. The tip is always a bit later than the base, like a whip.
					local wave = math.sin(t * 2.6 - share * 4.5 + index * 1.7) * (3 + 8 * share)
					local grab = smooth(t, GRAB - 0.3 + 0.16 * share, GRAB + 0.05 + 0.2 * share, Style.Back, Direction.Out)
					local thrown = smooth(t, BREAK + 0.12 * share, BREAK + 0.45 + 0.12 * share, Style.Quint, Direction.Out)
					local front = mix(2 + 15 * share * share + wave, 3 + 17 * share + wave * 0.12 + 2.5 * hit, grab)
					return mix(front, -11 + 6 * share, thrown), mix(wave * 0.4, 7 * share, grab) * (1 - thrown)
				end)
			end
			for index, bolt in bolts do
				local age = t - STRIKES[index]
				stage:put(bolt, CFrame.new(0, 9.5, 0) * turn(0, index * 70, (index - 2) * 14), if age >= 0 and age < 0.4 then 2.1 else 0)
				bolt.Part.Transparency = smooth(age, 0.08, 0.4)
				-- A crack on the side of the crystal that the camera sees.
				local grown = if t < BREAK then 0.6 * smooth(t, STRIKES[index], STRIKES[index] + 0.15, Style.Quint, Direction.Out) else 0
				stage:put(cracks[index], CFrame.new(place.Position) * turn(0, -20 + (index - 2) * 32, 0) * CFrame.new(0, 5 - 3.4 * index, -6.3) * turn(0, 0, index * 50), 0.65 * grown)
			end
			local near = smooth(t, 1.6, 4.4)
			local yaw = mix(35 - 130 * stage.calm, 20, smooth(t, 0, 4.4, Style.Sine, Direction.Out))
			stage:look(yaw, mix(-0.12, 0.16, smooth(t, 0, 3)), mix(20, 14, near) - 3.5 * hold + 9 * broken, Vector3.new(0, -2 + 1.5 * near, 0))
		end,
		-- Pieces of the crystal float around it, over the whirlpool.
		After = function(t)
			local left = gone(t)
			stage:dim(0.6 * (1 - left), NIGHT)
			local out = smooth(t, 0, 1.4, Style.Quint, Direction.Out)
			for index, shard in shards do
				local angle = math.rad(index * 30 + t * 26)
				local far = (8.5 + 1.8 * (index % 3)) * out
				stage:put(shard, CFrame.new(math.cos(angle) * far, 4.2 * math.sin(index * 2.4) + 0.5 * math.sin(t * 1.4 + index), math.sin(angle) * far) * turn(t * 30 + index * 50, t * 22, index * 40), (0.16 + 0.06 * (index % 3)) * (1 - 0.6 * left))
			end
			for index, piece in whirl do
				local grown = if index == 1 then 3.2 else 2.4
				piece.Part.Transparency = 0.5 + 0.5 * left
				stage:put(piece, CFrame.new(0, -12, 0) * turn(0, -t * (if index == 1 then 60 else 90), 0), Vector3.new(grown, 1, grown))
			end
			for index, tentacle in tentacles do
				stage:putRig(tentacle, turn(0, index * 60 + 8 * t, 0) * CFrame.new(15, -15 - 26 * left, 0) * turn(0, 0, -16), if left < 1 then 1.4 else 0, function(share)
					local wave = math.sin(t * 1.8 - share * 4.5 + index * 1.7)
					return 1 + 15 * share * share + wave * (3 + 8 * share), math.cos(t * 1.5 - share * 4 + index) * 5 * share
				end)
			end
		end,
	}
end

--------------------------------------------------------------------------
-- Ascended: it climbs to the light. Rings come down one after another, and every one it swims through becomes a step below it.
-- All of it is in an empty place with a sky of its own, so floating islands and ruins can pass by while the night turns into a pink sky.
function SHOWS.Ascended(stage: any): Show
	local NIGHT, DUSK = Palette.Map.DeepWater:Lerp(INK, 0.45), Palette.World.CoralPink:Lerp(INK, 0.44)
	local FIRE = Palette.Rarity.Ascended:Lerp(INK, 0.4) -- darker, or Neon turns yellow
	local PASS, HOLD, BOOM, LAST = { 1.2, 1.9, 2.5, 2.95, 3.3 }, 3.65, 4.1, 4.98
	local FALL = 1.1 -- seconds a ring takes to reach the fish
	local VIEW = 28 -- where the camera ends. The clouds are on the other side of the fish
	local ENDS = { -16, -13.5, -11, 9, 12.5 } -- how high every ring is at the end. None of them is in front of the fish or the sun
	local sun, halo = stage:piece("Globe", GOLD:Lerp(INK, 0.3), true), stage:piece("Globe", FIRE, true, 0.6)
	local rays = stage:pieceList(10, "LightCone", BUTTER, true, 0.92)
	local beams = { stage:piece("LightCone", Palette.World.Sky, true, 1), stage:piece("LightCone", PEARL, true, 1) }
	local rings = stage:pieceList(#PASS, "OrbitRing", FIRE, true)
	local lines = stage:pieceList(16, "SpeedLine", FOAM, true, 0.5)
	local clouds = stage:pieceList(12, "StudBank", Palette.World.CoralPink:Lerp(PEARL, 0.55))

	-- The world it climbs through. Angles go around the fish, and 0 is straight behind it, seen from its face. All of it is farther away than the
	-- camera, so nothing comes between the two. High is where it ends, in units, and Drop is how far it falls past the fish on the way there.
	local PINK = Palette.World.CoralPink
	local isles, ISLES = {}, {
		{ Angle = 2, Far = 60, High = 9, Size = 1.4, Drop = 62, Tree = true },
		{ Angle = -68, Far = 52, High = -3, Size = 1.25, Drop = 74, Tree = false },
		{ Angle = 42, Far = 72, High = 15, Size = 1.5, Drop = 52, Tree = true },
		{ Angle = 110, Far = 50, High = -5, Size = 1.2, Drop = 74, Tree = false },
		{ Angle = 165, Far = 64, High = 10, Size = 1.5, Drop = 60, Tree = true },
		{ Angle = 235, Far = 54, High = 0, Size = 1.3, Drop = 70, Tree = false },
	}
	for index, spot in ISLES do
		isles[index] = {
			Rock = stage:piece("IsleRock", Palette.Map.Cliff:Lerp(PINK, 0.4)),
			Grass = stage:piece("IsleGrass", Palette.Map.Lantern:Lerp(PINK, 0.35)),
			Trunk = if spot.Tree then stage:piece("IsleTrunk", Palette.World.WoodDark) else nil,
			Bloom = if spot.Tree then stage:piece("IsleBloom", PINK:Lerp(PEARL, 0.45)) else nil,
		}
	end
	-- Broken columns of a temple in the sky. Lean is in degrees, and around 180 it's a stump on its base.
	local columns, COLUMNS = stage:pieceList(10, "Column", PEARL:Lerp(PINK, 0.22)), {
		{ Angle = -52, Far = 76, High = 9, Lean = 12, Drop = 50 },
		{ Angle = 20, Far = 50, High = -7, Lean = -15, Drop = 76 },
		{ Angle = -90, Far = 60, High = 10, Lean = 20, Drop = 64 },
		{ Angle = 64, Far = 52, High = 4, Lean = -10, Drop = 72 },
		{ Angle = 88, Far = 74, High = -2, Lean = 165, Drop = 52 },
		{ Angle = 138, Far = 56, High = 6, Lean = 14, Drop = 68 },
		{ Angle = 196, Far = 50, High = -6, Lean = -160, Drop = 76 },
		-- It leaves these three far below
		{ Angle = -12, Far = 56, High = -92, Lean = 24, Drop = 118 },
		{ Angle = -44, Far = 50, High = -80, Lean = -18, Drop = 112 },
		{ Angle = 30, Far = 58, High = -100, Lean = 150, Drop = 136 },
	}
	local banks = stage:pieceList(8, "StudBank", PINK:Lerp(PEARL, 0.3)) -- a row at the horizon
	local stars, random = {}, Random.new(3) -- always the same sky
	for index = 1, 10 do
		stars[index] = {
			Piece = stage:piece("Star", if index % 3 == 0 then BUTTER else PEARL, true),
			Angle = index * 36 + random:NextNumber(-12, 12),
			High = random:NextNumber(12, 70),
			Size = random:NextNumber(0.5, 1),
		}
	end

	local function around(angle: number, far: number, high: number): CFrame
		return turn(0, angle, 0) * CFrame.new(0, high, far)
	end
	local settled: string? = nil -- the part of the show that the still things were put in their place for
	-- close is how close the light is, from 0 to 1. Everything falls with it, a big step for every ring.
	local function world(t: number, close: number, part: string)
		local climb = 1 - close
		local reach = math.min(1, 700 / (115 * stage.unit)) -- a giant fish would push it out of the sky
		for index, isle in isles do
			local spot = ISLES[index]
			local place = around(spot.Angle, spot.Far * reach, (spot.High + spot.Drop * climb + 0.7 * math.sin(t * 0.8 + index * 1.9)) * reach)
				* turn(2 * math.sin(t * 0.6 + index), index * 70, 2 * math.cos(t * 0.5 + index))
			local size = spot.Size * reach
			stage:put(isle.Rock, place, size)
			stage:put(isle.Grass, place, size)
			if isle.Trunk and isle.Bloom then
				stage:put(isle.Trunk, place, size * 1.25)
				stage:put(isle.Bloom, place, size * 1.3)
			end
		end
		if climb > 0.001 then
			settled = nil
		elseif settled == part then
			return -- the rest stands still now
		else
			settled = part
		end
		local color = NIGHT:Lerp(DUSK, close)
		local sky = stage.sky
		if sky then
			sky.Part.Color = color
			stage:showSky()
		end
		-- Far things fade into the color of the sky.
		Lighting.FogColor, Lighting.FogStart, Lighting.FogEnd = color, 55 * stage.unit, 260 * stage.unit
		local shade = PINK:Lerp(PEARL, 0.45):Lerp(INK, mix(0.55, 0.22, close))
		Lighting.Ambient, Lighting.OutdoorAmbient = shade, shade
		for index, column in columns do
			local spot = COLUMNS[index]
			local lean = turn(0, index * 50, spot.Lean + 14 * climb) -- they tip slowly while they pass
			stage:put(column, around(spot.Angle, spot.Far * reach, (spot.High + spot.Drop * climb) * reach) * lean, 1.5 * reach)
		end
		for index, bank in banks do
			stage:put(bank, around(index * 45 + 8, 104 * reach, (-25 + 5 * (index % 2) + 34 * climb) * reach), Vector3.new(5.5, 3.6, 3.4) * reach)
		end
		for index, star in stars do -- they go out as it gets light
			local size = star.Size * (1 - smooth(close, 0.3, 0.72)) * (1 + 0.3 * math.sin(t * 2.5 + index * 2))
			stage:put(star.Piece, around(star.Angle, 112 * reach, (star.High + 14 * climb) * reach), size * reach)
		end
	end
	local function leave()
		stage:void(NIGHT, PINK:Lerp(INK, 0.5), PINK:Lerp(PEARL, 0.55), 0.6)
	end

	-- How close the light is, from 0 to 1. Every ring brings it a big step closer, and the last step is the biggest.
	local function closeness(t: number): number
		local close = 0
		for index, at in PASS do
			close += (0.08 + 0.02 * index) * smooth(t, at - 0.1, at + 0.55, Style.Quint, Direction.Out)
		end
		return close + 0.3 * smooth(t, BOOM - 0.05, BOOM + 0.45, Style.Quint, Direction.Out)
	end

	local cues = {
		{ At = 0, Run = leave },
		{ At = 0.05, Run = function()
			Sfx.play("SceneStart", 1, 1.1)
			Sfx.play("RiseLong", 1.1, 1.3)
			stage:effect("ShowBubbles", Vector3.new(0, -8, 0), 2)
		end },
	}
	for index, at in PASS do
		table.insert(cues, { At = at, Run = function()
			stage:shake(0.25 + 0.12 * index, 2 + 1.5 * index)
			stage:effect("ShowLeak", Vector3.new(0, 1, 0), 0.6 + 0.1 * index, FIRE, turn(180, 0, 0)) -- it stays behind, so it flies down
			Sfx.play("BoostTake", 0.5 + 0.1 * index, 0.7 + 0.1 * index) -- every step sounds higher
			Sfx.play("DieBoom", 0.6 + 0.2 * index, 0.7 + 0.08 * index)
			Sfx.play("Lunge", 0.6, 1 + 0.08 * index)
		end })
	end
	table.insert(cues, { At = HOLD, Run = function()
		stage:effect("ShowInhale", Vector3.zero, 1.4, FIRE)
	end })
	table.insert(cues, { At = BOOM, Run = function()
		stage:shake(1.6, 14)
		stage:effect("ShowOpen", Vector3.new(0, -8, 0), 1.5, FIRE) -- low, so its rings don't cross the fish
		stage:effect("ShowEmbers", Vector3.new(0, -4, 0), 1.5, FIRE)
		Vfx.start("ShowPetals", stage:holder(), { Scale = stage.unit, Color = PINK:Lerp(PEARL, 0.4) }) -- from the trees on the islands
		Sfx.play("BiteBoom", 1.3, 0.85)
		Sfx.play("Blast", 0.7, 0.9)
		Sfx.play("Sweep", 1.2, 0.9)
		Sfx.play("LuckDone", 1, 1)
	end })
	table.insert(cues, { At = LAST, Run = function()
		stage:shake(1, 8)
		stage:effect("ShowBurst", Vector3.zero, 1.6, FIRE)
		Sfx.play("BiteBoom", 0.9, 1.1)
	end })
	return {
		Length = 5.3,
		Leave = leave,
		Hits = { { PASS[1], 0.3 }, { PASS[5], 0.5 }, { BOOM, 1.1 }, { LAST, 0.3 } },
		Cues = cues,
		Update = function(t)
			local close = closeness(t)
			local boom = smooth(t, BOOM, BOOM + 0.45, Style.Quint, Direction.Out)
			local hold = smooth(t, HOLD, BOOM, Style.Quad, Direction.In) * (1 - boom)
			-- The dark water turns into a pink sky.
			world(t, close, "climb")
			-- First it looks up to the light, then down on the steps and clouds.
			local yaw = mix(VIEW - 60 * stage.calm, VIEW, smooth(t, 0, PASS[5])) + 8 * smooth(t, BOOM, 5.3) * stage.calm
			stage:look(yaw, mix(-0.3, 0.16, smooth(t, 0.3, 2.6)), mix(18, 14, smooth(t, 0.5, PASS[5])) - 2 * hold + 5 * boom, Vector3.new(0, 1, 0), 1.7)

			local pulse, leap = 0, 0
			for index, at in PASS do
				pulse += kick(t, at, 7)
				leap += smooth(t, at - 0.25, at + 0.05) * (1 - smooth(t, at + 0.05, at + 0.6))
				local below = #PASS - index
				local low = -5.5 - 2.3 * below -- where it waits as a step
				local y = if t < at then mix(34, 0, smooth(t, at - FALL, at, Style.Quad, Direction.In)) else mix(0, low, smooth(t, at, at + 0.7, Style.Quint, Direction.Out))
				local size = (1.25 + 0.5 * kick(t, at, 5) + 0.12 * below * smooth(t, at, at + 0.7)) * smooth(t, at - FALL, at - FALL + 0.3)
				-- At the end the last two shoot up over it, so fast that they hardly cross it. The others open wide below.
				local flown = smooth(t, BOOM - 0.06 + 0.03 * below, BOOM + 0.34 + 0.03 * below, Style.Quint, Direction.Out)
				local lean = if ENDS[index] > 0 then flown else 0
				local side = if index % 2 == 0 then 1 else -1
				y = mix(y - 1.5 * hold, ENDS[index] + 1.2 * smooth(t, BOOM, 5.3), flown)
				size = mix(size, 2, flown)
				stage:put(rings[index], CFrame.new(0, y, 0) * turn(7 * side * lean, 0, 5 * side * lean) * turn(0, t * 60 * side * stage.calm, 0), Vector3.new(size, 1.3, size))
			end
			pulse = math.min(pulse, 1)

			-- It glows a bit in the dark, and is a black shape in front of the sun at the end.
			local climb = smooth(t, 0.3, 1.2) * (1 - smooth(t, HOLD, BOOM + 0.1))
			local lit = smooth(t, 0, 0.6) * (1 - smooth(t, PASS[5], BOOM - 0.05))
			stage:fish(CFrame.new(0, 0.4 * math.sin(t * 2.5) + 1.3 * leap, 0) * turn(55 * climb, mix(20, 48, boom) + 12 * math.sin(t * 7) * climb, 8 * math.sin(t * 4.3) * (1 - boom)), 1 + 0.06 * pulse + 0.15 * boom, (0.14 + 0.3 * pulse) * lit)

			-- The sun starts as a small light far up, and ends right behind the fish. It's flat and looks at the camera.
			local up = mix(15, 0, close)
			local across = (mix(0.35, 1.9, close) + 0.12 * pulse - 0.15 * hold) * smooth(t, 0, 0.8)
			local wide = across * (1.28 + 0.04 * math.sin(t * 3))
			stage:put(sun, stage:behind(13) * CFrame.new(0, up, 0), Vector3.new(across, across, 0.03))
			stage:put(halo, stage:behind(14) * CFrame.new(0, up, 0), Vector3.new(wide, wide, 0.03))
			-- They lean to the camera, so their ends are outside of the picture.
			for index, ray in rays do
				local broad = if index % 2 == 0 then 1.5 else 0.9
				stage:put(ray, stage:behind(15) * CFrame.new(0, up, 0) * turn(0, 0, index * 36 + t * 12) * turn(-45, 0, 0), Vector3.new(broad, 3.5, 0.3) * boom)
			end
			for index, beam in beams do -- its light falls on the fish, until the sun itself is there
				local broad = (if index == 1 then 2.8 else 1.5) * smooth(t, 0, 1) * (1 + 0.2 * pulse)
				beam.Part.Transparency = mix(0.9, 1, smooth(close, 0.3, 0.7))
				stage:put(beam, stage:behind(14.5 + 0.5 * index) * CFrame.new(0, up, 0) * turn(0, 0, 180 + 3 * math.sin(t * 0.8 + index)), Vector3.new(broad, 5, 0.3))
			end

			local far = turn(0, -VIEW, 0) -- Z goes away from the camera
			-- Clouds fall past it like the rings do, and lie below it when it reaches the sun.
			for index, cloud in clouds do
				local back = index <= 6
				local at = 1.5 + 0.19 * ((index * 5) % 12)
				local x = if back then (index - 3.5) * 14 else (index - 9.5) * 13 + 5
				local low = (if back then -11 else -12) - 1.2 * (index % 2) + 0.3 * math.sin(t * 1.5 + index)
				local y = mix(42, low, smooth(t, at - 0.8, at + 0.5)) - 1.5 * hold
				local size = (if back then 3 else 2.4) * smooth(t, at - 0.8, at - 0.5)
				stage:put(cloud, far * CFrame.new(x * (1 + 0.12 * boom) + 0.6 * t, y, if back then 20 else 9), size)
			end
			-- The water rushes down past it, faster and faster. Never between it and the camera.
			local way = 18 * t + 9 * t * t
			for index, line in lines do
				local share = ((way + index * 11.7) % 54) / 54
				local angle = math.rad(-5 + 190 * ((index * 0.382) % 1))
				local out = 13 + 3.5 * (index % 4)
				stage:put(line, turn(0, -yaw, 0) * CFrame.new(math.cos(angle) * out, mix(28, -26, share), math.sin(angle) * out) * turn(180, 0, 0), Vector3.new(0.15, 0.5 + 0.14 * t, 0.15) * math.sin(math.pi * share) * smooth(t, 0.2, 1) * (1 - boom))
			end
		end,
		-- A soft sun low behind it, over a row of clouds and two of its steps. All of it stays behind the fish, so the text has room.
		-- The islands and the pink sky stay.
		After = function(t)
			local left = gone(t)
			world(5.3 + t, 1, "after")
			sun.Part.Transparency, halo.Part.Transparency = mix(0.55, 1, left), mix(0.82, 1, left)
			local low = stage:behind(26) * CFrame.new(0, -0.5 - 5 * left, 0)
			stage:put(sun, low, Vector3.new(2.4, 2.4, 0.03))
			stage:put(halo, low * CFrame.new(0, 0, 1), Vector3.new(3, 3, 0.03) * (1 + 0.02 * math.sin(t * 2)))
			local ahead = stage:behind(1).Position * Vector3.new(1, 0, 1)
			local level = CFrame.lookAt(Vector3.zero, -ahead) -- Z goes away from the camera, and Y straight up
			for index = 1, 2 do
				local own = smooth(left, 0.2 * index - 0.2, 0.4 + 0.2 * index)
				local size = (0.9 + 0.4 * index) * (1 - own)
				stage:put(rings[index], level * CFrame.new(0, -11.5 - 2 * index - 6 * own + 0.25 * math.sin(t * 1.4 + index), 17) * turn(0, t * (if index == 2 then 24 else -24), 0), Vector3.new(size, 1 - own, size))
			end
			for index = 1, 8 do
				local x = (index - 4.5) * 10 + 0.6 * t
				clouds[index].Part.Transparency = smooth(left, 0.2, 1)
				stage:put(clouds[index], level * CFrame.new(x, -14 - index % 2 + 0.3 * math.sin(t * 1.2 + index) - 6 * left, 21 - 0.006 * x * x), if left < 1 then 2.2 else 0)
			end
		end,
	}
end

---------------------------------------------------------------------------
-- Divine: two big wings are closed around it. They flinch three times, then open wide on a halo of light.
function SHOWS.Divine(stage: any): Show
	-- Neon makes colors stronger, so the sky is a greyish violet here, and the light is darker or it turns yellow.
	local DUSK, LIGHT = Palette.Water.MidnightZone:Lerp(INK, 0.75):Lerp(Palette.World.CoralPink, 0.24), BUTTER:Lerp(INK, 0.28)
	local KNOCKS, OPEN, FLAP, BOOM = { 1.3, 1.9, 2.4 }, 3.1, 4, 4.7
	-- Every wing has three rows, from the long golden one at the back to the short one in front. Long is for its first and last feather while
	-- it's open, and Shut while it's closed. They aren't Neon, so the light gives every feather its own edge.
	local LAYERS = {
		{ Count = 9, Long = { 1.75, 0.9 }, Shut = 1.05, Wide = 2.8, Color = GOLD:Lerp(Palette.Map.Lantern, 0.6):Lerp(INK, 0.24) },
		{ Count = 7, Long = { 1.15, 0.7 }, Shut = 0.72, Wide = 3, Color = PEARL:Lerp(INK, 0.32) },
		{ Count = 5, Long = { 0.65, 0.45 }, Shut = 0.42, Wide = 2.8, Color = PEARL:Lerp(INK, 0.24) },
	}
	local feathers = {}
	for side = -1, 1, 2 do
		for row, layer in LAYERS do
			for number = 1, layer.Count do
				local color = layer.Color:Lerp(INK, if number % 2 == 0 then 0.1 else 0) -- two shades take turns
				table.insert(feathers, { Piece = stage:piece("Feather", color), Side = side, Layer = layer, Share = (number - 1) / (layer.Count - 1), Back = 0.55 * (1 - row) - 0.14 * (number - 1) })
			end
		end
	end
	local halo, rim = stage:piece("OrbitRing", LIGHT, true), stage:piece("RippleRing", PEARL:Lerp(INK, 0.3), true, 0.5)
	local rays = { stage:piece("RayFan", LIGHT, true, 0.88), stage:piece("RayFan", PEARL:Lerp(INK, 0.3), true, 0.94) }
	local beam = stage:piece("LightCone", LIGHT, true, 0.93)
	local glows = { stage:piece("Globe", LIGHT, true), stage:piece("Globe", LIGHT, true, 0.74), stage:piece("Globe", LIGHT, true, 0.88) } -- flat, one behind the other
	local clouds = stage:pieceList(20, "StudBank", PEARL:Lerp(Palette.World.Sky, 0.6):Lerp(DUSK, 0.15))

	-- The ruins of a temple stand on a ring of clouds, and islands float behind them. Angles go around the fish, and 0 is straight behind it,
	-- seen from its face. All of it is farther away than the camera, so nothing comes between the two.
	local MARBLE = PEARL:Lerp(Palette.World.Sky, 0.3)
	local GATES = { -42, 52, 175 } -- two columns with a third one across. The second one has fallen down
	local SINGLES = { -- High is of its middle. Lean is in degrees, and 180 is a stump on its base
		{ Angle = -12, Far = 62, High = -17, Lean = 3 },
		{ Angle = 24, Far = 60, High = -17, Lean = 184 },
		{ Angle = 95, Far = 59, High = -16, Lean = -5 },
		{ Angle = 130, Far = 62, High = -19, Lean = 14 },
		{ Angle = 225, Far = 59, High = -17, Lean = 4 },
		{ Angle = 262, Far = 61, High = -15, Lean = 177 },
	}
	local CLOUDS = { -42, 52, 175, -12, 24, 95, 130, 225, 262, 298 } -- one under every ruin
	local columns = stage:pieceList(3 * #GATES + #SINGLES, "Column", MARBLE)
	local arches, ARCHES = stage:pieceList(2, "SeaArch", MARBLE:Lerp(DUSK, 0.15)), { { Angle = -74, Far = 72 }, { Angle = 76, Far = 74 } }
	local isles, ISLES = {}, {
		{ Angle = -30, Far = 92, High = 13, Size = 1.5, Tree = true },
		{ Angle = 38, Far = 84, High = 20, Size = 1.35, Tree = true },
		{ Angle = 205, Far = 88, High = 12, Size = 1.5, Tree = false },
	}
	for index, spot in ISLES do
		isles[index] = {
			Rock = stage:piece("IsleRock", Palette.Map.Stone:Lerp(MARBLE, 0.45)),
			Grass = stage:piece("IsleGrass", GOLD:Lerp(PEARL, 0.25)),
			Trunk = if spot.Tree then stage:piece("IsleTrunk", Palette.World.WoodDark) else nil,
			Bloom = if spot.Tree then stage:piece("IsleBloom", PEARL:Lerp(Palette.World.CoralPink, 0.2)) else nil,
		}
	end
	local stars, random = {}, Random.new(5) -- always the same sky
	for index = 1, 8 do
		stars[index] = {
			Piece = stage:piece("Star", if index % 2 == 0 then LIGHT else PEARL:Lerp(INK, 0.25), true),
			Angle = index * 45 + random:NextNumber(-15, 15),
			High = random:NextNumber(26, 62),
			Size = random:NextNumber(0.5, 1),
		}
	end
	local loose = stage:pieceList(5, "Feather", PEARL:Lerp(INK, 0.3)) -- they come off when it opens, and sail down beside it

	local function leave()
		stage:void(DUSK, Palette.World.Sky:Lerp(INK, 0.18), Palette.World.CoralPink:Lerp(PEARL, 0.3), 0.52)
	end
	-- fold gets where a feather is, from 0 at the top to 1 at the bottom, and returns 0 for open and 1 for closed in front of the fish.
	-- Closed, they hang from an arch and their tips meet in the middle. They open like a fan, around the outside. beat swings them to the front.
	local function wings(frame: CFrame, size: number, beat: number, fold: (number) -> number)
		for _, feather in feathers do
			local share, side, layer = feather.Share, feather.Side, feather.Layer
			local shut = fold(share)
			local arch = math.rad(mix(68, -18, share))
			local closed = Vector3.new(6.3 * math.cos(arch), 2 + 7 * math.sin(arch), -1.5)
			local root = Vector3.new(mix(6, 1.8, share), mix(6, 0.5, share), 7):Lerp(closed, shut)
			local lean = math.deg(math.asin((closed.X - 0.5) / 8.4)) -- so its tip ends at the gap in the middle
			local angle = mix(mix(55, 130, share), 180 + lean, shut) -- from straight up to the outside
			local long = mix(mix(layer.Long[1], layer.Long[2], share), layer.Shut, shut)
			stage:put(
				feather.Piece,
				frame * CFrame.new(side * root.X * size, root.Y * size, (root.Z + feather.Back) * size) * turn(0, side * (mix(12, -36, shut) + beat * (1 - 0.5 * share)), 0) * turn(0, 0, -side * angle) * CFrame.new(0, 5 * long * size, 0),
				Vector3.new(layer.Wide / 2.8 * (1 - 0.2 * share), long, 0.8) * size -- a feather is 2.8 wide
			)
		end
	end
	local function around(angle: number, far: number, high: number): CFrame
		return turn(0, angle, 0) * CFrame.new(0, high, far)
	end
	local settled: string? = nil -- the part of the show that the still things were put in their place for
	-- Rings of clouds far below, all the way around, with the ruins on the first one.
	local function sky(t: number, part: string)
		local reach = math.min(1, 700 / (115 * stage.unit)) -- a giant fish would push it out of the sky
		for index = 11, 20 do
			stage:put(clouds[index], around(index * 36 + 12 + t * 0.6, 82 * reach, (-23 + 0.5 * math.sin(t * 0.8 + index * 2)) * reach), Vector3.new(5, 4.2, 3.6) * reach)
		end
		for index, isle in isles do
			local spot = ISLES[index]
			local place = around(spot.Angle, spot.Far * reach, (spot.High + 0.8 * math.sin(t * 0.7 + index * 2)) * reach) * turn(1.5 * math.sin(t * 0.5 + index), index * 80, 1.5 * math.cos(t * 0.6 + index))
			local size = spot.Size * reach
			stage:put(isle.Rock, place, size)
			stage:put(isle.Grass, place, size)
			if isle.Trunk and isle.Bloom then
				stage:put(isle.Trunk, place, size * 1.25)
				stage:put(isle.Bloom, place, size * 1.3)
			end
		end
		for index, star in stars do
			stage:put(star.Piece, around(star.Angle, 112 * reach, star.High * reach), star.Size * reach * (1 + 0.3 * math.sin(t * 2.2 + index * 2)))
		end
		if settled == part then
			return -- the rest stands still
		end
		settled = part
		stage:showSky()
		-- Far things fade into the color of the sky.
		Lighting.FogColor, Lighting.FogStart, Lighting.FogEnd = DUSK, 70 * stage.unit, 330 * stage.unit
		for index, angle in CLOUDS do
			stage:put(clouds[index], around(angle, 56 * reach, (if index % 2 == 0 then -28 else -26.5) * reach), (if index <= #GATES then Vector3.new(5.4, 5, 3.6) else Vector3.new(3.8, 4.8, 3.4)) * reach)
		end
		local big = 1.5 * reach
		for index, angle in GATES do
			local isBroken = index == 2
			local first = 3 * index - 2
			stage:put(columns[first], around(angle - 9.6, 60 * reach, -17 * reach) * turn(0, 20, if isBroken then 5 else 0), big)
			stage:put(columns[first + 1], around(angle + 9.6, 60 * reach, (if isBroken then -25 else -17) * reach) * turn(0, 60, if isBroken then -9 else 0), big)
			-- It lies on top of both, or leans against the one that still stands.
			stage:put(columns[first + 2], if isBroken then around(angle + 1, 58 * reach, -14 * reach) * turn(0, 0, 52) else around(angle, 59 * reach, -2.6 * reach) * turn(0, 0, 91), big)
		end
		for index, spot in SINGLES do
			stage:put(columns[3 * #GATES + index], around(spot.Angle, spot.Far * reach, spot.High * reach) * turn(0, index * 40, spot.Lean), big)
		end
		for index, arch in arches do
			local spot = ARCHES[index]
			stage:put(arch, around(spot.Angle, spot.Far * reach, -25 * reach) * turn(0, 25, 0), 2.9 * reach)
		end
	end
	-- They swing from side to side as they sink. Always in front of the clouds and beside the wings, never over the fish.
	local function drop(t: number)
		for index, feather in loose do
			local age = (t - OPEN - 0.12 * index) / 2.4
			local side = if index % 2 == 0 then 1 else -1
			local swing = math.sin(t * 3.2 + index * 2) * stage.calm
			local out = (9 + 2.4 * index) * smooth(age, 0, 0.35, Style.Quint, Direction.Out)
			local size = if age > 0 and age < 1 then 0.3 * smooth(age, 0, 0.1) * (1 - smooth(age, 0.75, 1)) else 0
			stage:put(feather, stage:behind(4 + index) * CFrame.new(side * out + 1.4 * swing, mix(9 - index, -11, age), 0) * turn(25 * swing, 30 * index, 90 + 35 * swing), size)
		end
	end
	local function crown(frame: CFrame, size: number, t: number)
		local top = frame * turn(-20, 0, 0) -- its front is lower, so you look into it
		stage:put(halo, top * turn(0, t * 50 * stage.calm, 0), Vector3.new(size, 1.6 * size, size))
		stage:put(rim, top, 1.1 * size)
	end
	local function knock(index: number)
		return function()
			stage:shake(0.3 + 0.2 * index, 3 + 2 * index)
			stage:effect("ShowBeat", Vector3.zero, 0.5 + 0.15 * index, LIGHT)
			Sfx.play("DieBoom", 0.8 + 0.3 * index, 0.75 - 0.07 * index) -- deeper every time
			Sfx.play("Throw", 0.5 + 0.2 * index, 0.9 - 0.08 * index)
			Sfx.play("BoostTake", 0.4 + 0.15 * index, 0.7 + 0.1 * index)
		end
	end
	return {
		Length = 5.15,
		Hits = { { KNOCKS[3], 0.4 }, { OPEN, 1.1 }, { BOOM, 0.9 } },
		Leave = leave,
		Cues = {
			{ At = 0, Run = function()
				leave()
				stage:effect("ShowStars", Vector3.zero, 1.2, BUTTER)
				stage:effect("ShowEmbers", Vector3.zero, 1.6, BUTTER)
				Sfx.play("SceneStart", 1, 0.9)
				Sfx.play("Rise", 1.1, 0.9)
			end },
			{ At = KNOCKS[1], Run = knock(1) },
			{ At = KNOCKS[2], Run = knock(2) },
			{ At = KNOCKS[3], Run = knock(3) },
			{ At = OPEN - 0.4, Run = function()
				stage:effect("ShowInhale", Vector3.zero, 1.2, LIGHT)
			end },
			{ At = OPEN, Run = function()
				stage:shake(1.4, 13)
				stage:effect("ShowOpen", Vector3.zero, 1.5, LIGHT)
				Sfx.play("Sweep", 1.3, 0.8)
				Sfx.play("LuckDone", 1.1, 0.9)
				Sfx.play("BiteBoom", 1.1, 0.8)
			end },
			{ At = FLAP, Run = function()
				stage:shake(0.5, 5)
				Sfx.play("Sweep", 1, 1.2)
				Sfx.play("Throw", 1.2, 0.6)
			end },
			{ At = BOOM, Run = function()
				stage:shake(1.5, 14)
				stage:effect("ShowBurst", Vector3.zero, 1.8, LIGHT)
				Sfx.play("BiteBoom", 1.3, 0.9)
				Sfx.play("LuckDone", 0.8, 1.1)
			end },
		},
		Update = function(t)
			local come = smooth(t, 0, 1.2, Style.Quint, Direction.Out)
			local open = smooth(t, OPEN, OPEN + 0.7, Style.Quint, Direction.Out)
			local boom = smooth(t, BOOM, BOOM + 0.4, Style.Quint, Direction.Out)
			local hold = smooth(t, OPEN - 0.45, OPEN - 0.02, Style.Quad, Direction.In) * (1 - open) -- it presses shut right before
			local flinch, warm = 0, 0
			for index, at in KNOCKS do
				flinch += (0.03 + 0.035 * index) * smooth(t, at, at + 0.07) * kick(t, at, 4.5)
				warm += smooth(t, at, at + 0.25, Style.Back, Direction.Out) / 3
			end
			-- The camera first, because the light stands behind the fish from there.
			local near = smooth(t, 0.6, 2.8)
			local yaw = mix(26 * stage.calm, 0, smooth(t, 0, 2.6)) - 7 * smooth(t, OPEN, 5.6)
			stage:look(yaw, mix(0.28, 0.09, near), mix(17, 12.5, near) - 0.7 * hold + 4.5 * open + 1.5 * boom, Vector3.new(0, mix(-0.5, 2, open), 0), 1.8)
			sky(t, "show")
			drop(t)

			local stroke = smooth(t, FLAP - 0.4, FLAP + 0.45)
			local beat = 3 * math.sin(t * 2.2) - 30 * math.sin(2 * math.pi * stroke) -- one big flap: back, then to the front
			local body = CFrame.new(0, mix(24, 0, come) + 0.35 * math.sin(t * 1.8), 0)
			wings(body, 1 - 0.05 * hold + 0.12 * boom, beat, function(share)
				return 1 - flinch * (1 - hold) - smooth(t, OPEN + 0.14 * share, OPEN + 0.7 + 0.14 * share, Style.Back, Direction.Out) * (1 - flinch)
			end)
			local lift = 1.2 * open + 0.9 * math.sin(math.pi * stroke) -- the flap carries it up a bit
			stage:fish(body * CFrame.new(0, lift, 0) * turn(4 * math.sin(t * 1.5), 32 + 6 * math.sin(t * 1.1), 0), mix(0.75, 1.3, open) + 0.1 * boom, 0.35 * hold + smooth(t, BOOM - 0.3, BOOM + 0.1, Style.Quad, Direction.In))

			local crowned = smooth(t, OPEN + 0.3, OPEN + 0.9, Style.Back, Direction.Out)
			crown(body * CFrame.new(0, mix(20, 8.9, crowned), 0), 0.85 * crowned * (1 + 0.4 * boom), t)
			-- Closed, the light fills the space between the wings and shines out of the gap. Then it stands behind the fish.
			local pulse = 1 + 0.03 * math.sin(t * 3)
			for index, glow in glows do
				local place = stage:behind(mix(4.5, 12, open) + index) + Vector3.new(0, body.Y + lift, 0)
				if index == 1 then
					glow.Part.Transparency = mix(0.1, 0.5, open)
					stage:put(glow, place, Vector3.new(mix(0.85, 1.35, open), mix(1.25, 1.35, open), 0.03) * pulse * (1 + 0.5 * boom))
				else
					local wide = mix(0.3 + (0.9 + 0.4 * index) * warm, 0.9 + 0.75 * index, open) * pulse * (1 - 0.15 * hold) * (1 + 0.5 * boom)
					stage:put(glow, place, Vector3.new(wide, wide, 0.03))
				end
			end
			for index, fan in rays do
				-- So long that their ends are never in the picture.
				local grown = 20 * smooth(t, OPEN, OPEN + 0.5, Style.Quint, Direction.Out)
				stage:put(fan, stage:behind(20 + index) * turn(0, 0, t * (if index == 1 then 9 else -13) * stage.calm), grown)
			end
			local wide = 2.4 * come * (1 + 0.3 * open)
			stage:put(beam, CFrame.new(stage:behind(18).Position * Vector3.new(1, 0, 1) + Vector3.new(0, 55, 0)) * turn(0, 0, 180), Vector3.new(wide, 9, wide))
		end,
		-- The wings stay behind it and beat slowly, then fold down and shrink away. The clouds, ruins and a faint light stay.
		After = function(t)
			sky(5.15 + t, "after")
			local left = gone(t)
			local out = smooth(t, 0, 0.9, Style.Back, Direction.Out)
			wings(stage:behind(9) * CFrame.new(0, -1, 0), 0.9 * (1 - left), 10 * math.sin(t * 2.4), function(share)
				return 0.5 * (1 - out) + 0.45 * smooth(left, 0.3 * (1 - share), 0.7 + 0.3 * (1 - share))
			end)
			crown(stage:behind(8) * CFrame.new(0, 8 + 0.3 * math.sin(t * 1.5), 0), 0.75 * out * (1 - left), t)
			for index = 2, 3 do
				glows[index].Part.Transparency = 0.7 + 0.08 * index
				local wide = (0.3 + 0.7 * index) * out * (1 + 0.03 * math.sin(t * 2 + index))
				stage:put(glows[index], stage:behind(18 + index) * CFrame.new(0, 1, 0), Vector3.new(wide, wide, 0.03))
			end
		end,
	}
end

---------------------------------------------------------------------------
-- Celestial: it's the dark sun of its own little world. The planets line up one by one, fall into it, and it lights up.
function SHOWS.Celestial(stage: any): Show
	local VIOLET = Palette.Rarity.Celestial
	local SPACE = Palette.Water.TheAbyss:Lerp(Palette.Water.TheVoid, 0.5):Lerp(INK, 0.3)
	local FIRE = Palette.Rarity.Ascended:Lerp(GOLD, 0.3):Lerp(INK, 0.38) -- darker, or Neon turns yellow
	-- How far from the sun, how big, how fast, when it takes its place in the line, and its color.
	local PLANETS = {
		{ Far = 8.5, Big = 0.17, Turns = 620, Set = 2.5, Color = Palette.World.CoralPink },
		{ Far = 11.5, Big = 0.24, Turns = -500, Set = 2.85, Color = Palette.Map.Lantern },
		{ Far = 15, Big = 0.3, Turns = 430, Set = 3.15, Color = Palette.Map.Shallows },
		{ Far = 19.5, Big = 0.44, Turns = -360, Set = 3.4, Color = Palette.Rarity.Celestial },
		{ Far = 25, Big = 0.34, Turns = 300, Set = 3.6, Color = Palette.Map.Grass },
	}
	local LINE, FALL, BOOM = 200, 4.1, 5.1 -- where the line points, in degrees, and when they fall in
	local LEAN = turn(8, 0, 10)
	local globes, trails = {}, {}
	for index, planet in PLANETS do
		globes[index] = stage:piece("Planet", planet.Color) -- with studs
		-- Three arcs of light that follow each planet, thinner and fainter to the end.
		trails[index] = {}
		for part, clear in { { 0.15, 0.5 }, { 0.5, 0.75 }, { 0.75, 1 } } do
			local trail = stage:ribbon("Glow", planet.Color, NumberSequence.new(clear[1], clear[2]), 1, 0)
			trail.Beam.Texture = "" -- a plain line
			trail.Beam.FaceCamera = true
			trails[index][part] = trail
		end
	end
	local belt, marks = stage:piece("RippleRing", BUTTER:Lerp(INK, 0.3), true, 0.25), stage:piece("MoonMarks", PLANETS[3].Color:Lerp(INK, 0.25))
	local smallMarks, moon = stage:piece("MoonMarks", PLANETS[5].Color:Lerp(INK, 0.3)), stage:piece("Planet", PEARL:Lerp(INK, 0.12)) -- the last one has craters and a moon
	local flames = { stage:piece("Corona", FIRE, true, 0.12), stage:piece("Corona", VIOLET:Lerp(INK, 0.35), true, 0.45) }
	local halo = stage:ribbon("Glow", VIOLET:Lerp(PEARL, 0.3), NumberSequence.new(0), 1, 0) -- behind the fish, so its outline shows
	local FACING = turn(-90, 0, 0) -- turns something flat to the camera
	local light = stage:piece("SpeedLine", PEARL, true, 0.2)

	-- Far away: two bands of colored dust all the way around, and a few big stars.
	local bands, stars = {}, {}
	for index, color in { VIOLET:Lerp(INK, 0.3), Palette.Rarity.Epic:Lerp(Palette.World.CoralPink, 0.35):Lerp(INK, 0.35) } do
		bands[index] = {
			Arcs = {},
			Plane = if index == 1 then turn(0, -20, 0) * turn(14, 0, 0) else turn(0, 60, 0) * turn(18, 0, 0),
			Wide = if index == 1 then 62 else 40,
			Speed = if index == 1 then 1.6 else -2.4, -- degrees per second
		}
		for part = 1, 3 do
			bands[index].Arcs[part] = stage:ribbon("Aurora", color, NumberSequence.new(0.45), 90, 0)
		end
	end
	local random = Random.new(8) -- always the same sky
	for index = 1, 16 do
		local up, around = math.rad(random:NextNumber(-42, 24)), math.rad(index * 22.5 + random:NextNumber(-8, 8))
		stars[index] = {
			Piece = stage:piece("Star", (if index % 3 == 0 then BUTTER else PEARL):Lerp(INK, 0.25), true),
			To = Vector3.new(math.sin(around) * math.cos(up), math.sin(up), math.cos(around) * math.cos(up)),
			Size = random:NextNumber(0.45, 1),
			Speed = random:NextNumber(1.5, 3.5),
		}
	end

	local still = {} -- these stay where they are, so they are placed only once
	for index = 1, 12 do
		local up, around = math.rad(random:NextNumber(-48, 30)), math.rad(index * 30 + random:NextNumber(-12, 12))
		still[index] = {
			Piece = stage:piece("Star", PEARL:Lerp(VIOLET, 0.35):Lerp(INK, 0.3), true),
			At = CFrame.lookAt(Vector3.new(math.sin(around) * math.cos(up), math.sin(up), math.cos(around) * math.cos(up)) * 1.02, Vector3.zero),
			Size = Vector3.one * random:NextNumber(0.25, 0.5),
		}
	end

	-- A giant planet with rings, left of the sun at the end. It's far, so it's a bit the color of space.
	local GIANT = turn(0, 18, 0) * turn(15, 0, 0) * CFrame.new(0, 0, 0.92) * turn(28, 0, 20)
	table.insert(still, { Piece = stage:piece("PlanetBig", Palette.World.CoralPink:Lerp(VIOLET, 0.5):Lerp(SPACE, 0.3)), At = GIANT, Size = Vector3.one * 3.8 })
	table.insert(still, { Piece = stage:piece("RippleRing", BUTTER:Lerp(INK, 0.45), true, 0.15), At = GIANT, Size = Vector3.new(5.8, 1, 5.8) })
	table.insert(still, { Piece = stage:piece("RippleRing", VIOLET:Lerp(INK, 0.35), true, 0.35), At = GIANT, Size = Vector3.new(6.9, 1, 6.9) })
	local giantMoon = stage:piece("Planet", Palette.Map.Shallows:Lerp(SPACE, 0.35))
	local placedIn = "" -- the part of the scene that they were placed in

	-- A belt of rocks farther out than the camera, so none of them comes between it and the fish.
	local rocks = {}
	for index = 1, 22 do
		local color = (if index % 3 == 0 then VIOLET elseif index % 3 == 1 then Palette.Map.Stone else Palette.World.CoralPink):Lerp(SPACE, 0.35)
		rocks[index] = {
			Piece = stage:piece("Meteor", color),
			Angle = index * 360 / 22 + random:NextNumber(-6, 6),
			Far = random:NextNumber(64, 80),
			High = random:NextNumber(-4, 4),
			Size = Vector3.new(random:NextNumber(0.9, 1.2), random:NextNumber(0.8, 1), 1) * random:NextNumber(0.28, 0.62),
			Turn = random:NextNumber(0, 360),
			Spin = random:NextNumber(-40, 40), -- degrees per second
		}
	end

	-- Two comets cross behind everything. Angles go around the fish, and 0 is behind it.
	local COMETS_EVERY = 6.2
	local comets = {
		{ At = 0.7, Time = 2.6, From = Vector2.new(95, -4), To = Vector2.new(-15, -34), Color = Palette.Mutation.Frozen },
		{ At = 2.7, Time = 2.3, From = Vector2.new(-75, -6), To = Vector2.new(30, -26), Color = BUTTER },
	}
	for _, comet in comets :: { any } do
		comet.Head, comet.Tail = stage:piece("Star", comet.Color:Lerp(INK, 0.15), true), stage:piece("SpeedLine", comet.Color:Lerp(INK, 0.3), true, 0.45)
	end

	-- Bends a ribbon around the middle of a plane, from one angle on.
	local function arc(ribbon: any, plane: CFrame, far: number, from: number, sweep: number, wide: number, wideEnd: number)
		local along = if sweep < 0 then 90 else -90
		local bend = far * 4 / 3 * math.tan(math.rad(math.abs(sweep) / 4))
		local function spot(angle: number): CFrame
			return plane * turn(0, -angle, 0) * CFrame.new(far, 0, 0) * turn(0, along, 0)
		end
		stage:putRibbon(ribbon, spot(from), spot(from + sweep), wide, wideEnd, bend, bend)
	end
	-- pull is how many times as far away the rocks are. They spin faster while it's below 1. place says which part of the scene this is.
	local function backdrop(t: number, pull: number, place: string)
		stage:showSky()
		local far = math.min(130, 700 / stage.unit) -- a giant fish would push it out of the sky
		local by = far / 130
		if placedIn ~= place then
			placedIn = place
			for _, item in still do
				stage:put(item.Piece, CFrame.new(item.At.Position * far) * item.At.Rotation, item.Size * by)
			end
		end
		stage:put(giantMoon, CFrame.new(GIANT.Position * far) * GIANT.Rotation * turn(0, 200 - t * 9, 0) * CFrame.new(43 * by, 3 * by, 0), 0.75 * by)
		for _, rock in rocks do
			local out = CFrame.new(rock.Far * pull * by, rock.High * by, 0)
			stage:put(rock.Piece, LEAN * turn(0, rock.Angle - t * 2.5 - 90 * (1 - pull), 0) * out * turn(rock.Turn + t * rock.Spin, rock.Turn * 2, 0), rock.Size * by)
		end
		for _, comet in comets :: { any } do
			local way = ((t - comet.At) % COMETS_EVERY) / comet.Time
			local shown = if t > comet.At and way < 1 then math.sin(math.pi * way) ^ 0.6 * by else 0
			local function spot(share: number): Vector3
				local angle, up = mix(comet.From.X, comet.To.X, share), mix(comet.From.Y, comet.To.Y, share)
				return (turn(0, angle, 0) * turn(-up, 0, 0) * CFrame.new(0, 0, 108 * by)).Position
			end
			local at = spot(way)
			local ahead = (spot(way + 0.02) - at).Unit
			stage:put(comet.Head, CFrame.lookAt(at, Vector3.zero) * turn(0, 0, t * 160), 0.8 * shown)
			stage:put(comet.Tail, CFrame.lookAlong(at - ahead * 17 * shown, ahead) * turn(-90, 0, 0), Vector3.new(2.6, 3.6, 2.6) * shown)
		end
		for _, band in bands do
			for part, ribbon in band.Arcs do
				ribbon.Beam.TextureLength = far * stage.unit * math.pi * 2 / 9 -- three pictures in every arc, so they join
				arc(ribbon, band.Plane, far, part * 120 + t * band.Speed, 120, band.Wide * far / 130, band.Wide * far / 130)
			end
		end
		for index, star in stars do
			stage:put(star.Piece, CFrame.lookAt(star.To * far, Vector3.zero), star.Size * far / 130 * (1 + 0.3 * math.sin(t * star.Speed + index)))
		end
	end

	local function leave()
		stage:void(SPACE, Palette.WaterLight.TheVoid.Shade, VIOLET, 0.62)
		stage:holder() -- takes the ribbons along
	end
	local cues = {
		{ At = 0, Run = function()
			leave()
			-- Two clouds of small stars behind everything, so none of them comes close to the camera.
			stage:effect("ShowStars", Vector3.new(-25, -5, 45), 0.85, VIOLET)
			stage:effect("ShowStars", Vector3.new(45, -8, 20), 0.85, VIOLET)
			Sfx.play("SceneStart", 1, 0.7)
			Sfx.play("RiseLong", 1.1, 1.05)
		end },
		{ At = 0.35, Run = function()
			stage:effect("ShowBurst", Vector3.zero, 0.8, VIOLET)
			stage:shake(0.7, 7)
			Sfx.play("Blast", 0.7, 1.1)
		end },
	}
	for index, planet in PLANETS do
		table.insert(cues, { At = planet.Set, Run = function()
			stage:shake(0.2 + 0.12 * index, 2 + index)
			local out = LEAN * turn(0, -LINE, 0) * CFrame.new(planet.Far, 0, 0)
			stage:effect("ShowBeat", out.Position, if index == #PLANETS then 0.38 else 0.08 + 0.4 * planet.Big, planet.Color, LEAN)
			Sfx.play("Clunk", 0.5 + 0.1 * index, 1.5 - 0.15 * index) -- every planet is heavier than the last
			Sfx.play("BoostTake", 0.5, 0.7 + 0.16 * index)
		end })
	end
	table.insert(cues, { At = FALL, Run = function()
		stage:effect("ShowInhale", Vector3.zero, 1.2, VIOLET)
		Sfx.play("Sweep", 1.1, 0.7)
		Sfx.play("Rise", 1.1, 1.8)
	end })
	for index in PLANETS do
		table.insert(cues, { At = FALL + 0.45 + 0.1 * index, Run = function() -- the sun swallows one
			stage:shake(0.3 + 0.08 * index, 0)
			Sfx.play("DieBoom", 0.6 + 0.15 * index, 1.2 - 0.1 * index)
		end })
	end
	table.insert(cues, { At = BOOM, Run = function()
		stage:shake(2, 18)
		stage:effect("ShowBurst", Vector3.zero, 2, BUTTER)
		stage:effect("ShowOpen", Vector3.zero, 1.9, VIOLET)
		Sfx.play("Blast", 1.2, 0.75)
		Sfx.play("BiteBoom", 1.4, 0.7)
		Sfx.play("LuckDone", 1, 0.8)
	end })
	return {
		Length = 5.6,
		Hits = { { 0.35, 0.3 }, { PLANETS[5].Set, 0.5 }, { BOOM, 1.2 } },
		Leave = leave,
		Cues = cues,
		Update = function(t)
			local boom = smooth(t, BOOM, BOOM + 0.4, Style.Quint, Direction.Out)
			-- The sun pulls at the rocks too, and then throws them back.
			backdrop(t, 1 - 0.1 * stage.calm * smooth(t, FALL, BOOM, Style.Quad, Direction.In) * (1 - boom) + 0.12 * boom, "Show")
			local eaten = 0
			for index, planet in PLANETS do
				local out = smooth(t, 0.35 + 0.08 * index, 1.2 + 0.1 * index, Style.Back, Direction.Out)
				-- Fast at first, and it glides into its place in the line. Later it falls in around the far side, so it never covers the fish.
				local angle = LINE + planet.Turns * stage.calm * (1 - smooth(t, 0, planet.Set, Style.Sine, Direction.Out))
				local falls = smooth(t, FALL + 0.1 * index, FALL + 0.45 + 0.1 * index, Style.Quad, Direction.In)
				eaten += kick(t, FALL + 0.45 + 0.1 * index, 6)
				local spot = LEAN * turn(0, -angle + 160 * falls, 0) * CFrame.new(planet.Far * out * (1 - falls), 0, 0)
				local big = planet.Big * out * (1 + 0.35 * kick(t, planet.Set, 5)) * (1 - 0.75 * falls) * (if falls < 1 then 1 else 0)
				stage:put(globes[index], spot * turn(0, t * 60, 0), big)
				if index == 4 then
					stage:put(belt, spot * turn(24, 0, 12), Vector3.new(big * 1.6, big * 1.5, big * 1.6))
				elseif index == 3 then
					stage:put(marks, spot * turn(0, t * 60, 0), big * 1.02)
				elseif index == 5 then
					stage:put(smallMarks, spot * turn(0, t * 60, 0), big * 1.02)
					stage:put(moon, spot * turn(20, t * 190 * stage.calm, 0) * CFrame.new(9 * big, 0, 0), big * 0.3)
				end
				local drawn = smooth(t, 0.5 + 0.08 * index, 1.7 + 0.08 * index, Style.Quad, Direction.Out)
				local wide = 0.34 * drawn * (1 - smooth(falls, 0, 0.6))
				local sweep = 120 * drawn * math.sign(planet.Turns)
				for part, trail in trails[index] do
					arc(trail, LEAN, planet.Far * out * (1 - falls), angle - 160 * falls + sweep * (part - 1), sweep, wide * (1.15 - 0.25 * part), wide * (0.9 - 0.25 * part))
				end
			end
			-- A line of light shoots out through all planets when the last one is in place.
			local shine = smooth(t, PLANETS[5].Set, PLANETS[5].Set + 0.2, Style.Quint, Direction.Out) * (1 - smooth(t, FALL + 0.1, FALL + 0.6))
			stage:put(light, LEAN * turn(0, -LINE, 0) * CFrame.new(5 + 11 * shine, 0, 0) * turn(0, 0, -90), Vector3.new(0.4, 2.2, 0.4) * shine)
			stage:fish(turn(6 * math.sin(t * 1.3), 45 + 18 * math.sin(t * 0.7), 0), 0.75 + 0.1 * math.min(eaten, 2) + 0.25 * smooth(t, FALL, BOOM) + 0.15 * boom, 0.3 * math.min(eaten, 1.5) + boom)
			for index, flame in flames do
				local flicker = 1 + 0.03 * math.sin(t * 6 + index * 2)
				local grown = flicker * ((if index == 1 then 1.5 else 1.85) * smooth(t, 0.35, 1, Style.Back, Direction.Out) + 0.35 * eaten + 0.25 * kick(t, PLANETS[5].Set, 4)) * (1 + 1.4 * boom)
				stage:put(flame, stage:behind(7 + index) * FACING * turn(0, t * (if index == 1 then 22 else -16), 0), Vector3.new(grown, 1, grown))
			end
			-- Seen through the hole in the flames. It goes out when the fish itself lights up.
			local wide, back = 30 * smooth(t, 0.35, 1.1, Style.Back, Direction.Out) + 5 * eaten, stage:behind(10)
			halo.Beam.TextureLength = math.max(wide, TINY) * stage.unit -- the picture exactly once
			halo.Beam.Transparency = NumberSequence.new(0.05 + 0.7 * smooth(t, BOOM - 0.15, BOOM + 0.15))
			stage:putRibbon(halo, back * CFrame.new(-wide / 2, 0, 0), back * CFrame.new(wide / 2, 0, 0), wide, wide, 0, 0)
			local turned = smooth(t, 0, 4)
			stage:look(mix(20 - 90 * stage.calm, 20, turned), mix(0.34, 0.5, smooth(t, 0.3, 2.8)) - 0.35 * smooth(t, FALL, BOOM), mix(12, 20, smooth(t, 0.3, 1.8)) - 7 * smooth(t, FALL, BOOM, Style.Quad, Direction.In) + 6 * boom, nil, 2.4)
		end,
		-- The planets come back out on one wide orbit behind it, low enough to stay away from the text.
		After = function(t)
			backdrop(6 + t, 1.12, "Catch")
			local left = gone(t)
			local out = smooth(t, 0, 1.1, Style.Back, Direction.Out)
			for index, planet in PLANETS do
				local angle = math.rad(index * 72 + t * 24)
				local spot = stage:behind(15) * CFrame.new(math.cos(angle) * 16 * out, math.sin(angle) * 4 * out, math.sin(angle) * 5 * out)
				local big = planet.Big * 0.75 * out * (1 - smooth(left, 0.1 * index, 0.5 + 0.1 * index))
				stage:put(globes[index], spot, big)
				if index == 4 then
					stage:put(belt, spot * turn(60, 0, 15), Vector3.new(big * 1.6, big * 1.5, big * 1.6))
				elseif index == 3 then
					stage:put(marks, spot, big * 1.02)
				elseif index == 5 then
					stage:put(smallMarks, spot, big * 1.02)
					stage:put(moon, spot * turn(20, t * 120, 0) * CFrame.new(9 * big, 0, 0), big * 0.3)
				end
			end
			for index, flame in flames do
				local grown = (if index == 1 then 1.6 else 2) * out * (1 - left)
				flame.Part.Transparency = 0.2 + 0.2 * index
				stage:put(flame, stage:behind(23 + index) * FACING * turn(0, t * (if index == 1 then 14 else -10), 0), Vector3.new(grown, 1, grown))
			end
		end,
	}
end

---------------------------------------------------------------------------
-- Eternal: a giant clock counts to twelve, faster and faster, while the fish grows up. Time stops, runs backwards and breaks.
function SHOWS.Eternal(stage: any): Show
	local NIGHT = Palette.WaterLight.Unknown.Fog:Lerp(INK, 0.2) -- light enough to see the dark fish
	local LIGHT = Palette.Rarity.Eternal:Lerp(Palette.Map.Leaf, 0.35):Lerp(INK, 0.25) -- darker, or Neon turns yellow
	local DIM, BRASS, WHITE = LIGHT:Lerp(INK, 0.72), BUTTER:Lerp(INK, 0.4), PEARL:Lerp(INK, 0.25)
	local TEAL = Palette.Map.Shallows:Lerp(INK, 0.45) -- only the clock itself is lime
	local TWELVE, BACK, BOOM = 3.75, 4.4, 5.35
	local HOUR = {}
	for hour = 1, 12 do
		HOUR[hour] = 0.6 + (TWELVE - 0.6) * ((hour - 1) / 11) ^ 0.62
	end
	local FACING = turn(-90, 0, 0) -- turns something flat to the camera

	-- The clock: its marks, rims and hands, and soft light on its face, so the dark fish in front of it is easy to see.
	local marks = stage:pieceList(12, "Shard", DIM, true)
	local rims = { stage:piece("RippleRing", LIGHT, true), stage:piece("OrbitRing", BRASS, true), stage:piece("RippleRing", TEAL, true, 0.3) }
	local RIMS = { 3.3, 2.85, 1.75 } -- how wide
	local hands = { stage:piece("SpeedLine", WHITE, true), stage:piece("SpeedLine", BRASS, true) }
	local ghosts = stage:pieceList(4, "SpeedLine", LIGHT, true, 0.6)
	local FACES = { { Wide = 3, Clear = 0.9 }, { Wide = 2.1, Clear = 0.87 }, { Wide = 1.3, Clear = 0.82 } }
	local faces, panes = {}, {}
	for index, face in FACES do
		faces[index] = stage:piece("Globe", TEAL, true, face.Clear)
	end
	for index = 1, 12 do
		panes[index] = stage:piece("Pane", if index % 3 == 0 then BRASS else LIGHT, true) -- what is left of the rim
	end

	-- Dark wheels far behind it, left and right of the clock. Side and High are seen from the camera, and Turns is how fast it turns with the long hand.
	local WHEELS = {
		{ Side = 50, High = 15, Far = 50, Size = 3.2, Turns = 0.5, Light = 0.11 },
		{ Side = -51, High = -14, Far = 50, Size = 3.4, Turns = -0.5, Light = 0.11 },
		{ Side = -58, High = 27, Far = 75, Size = 3, Turns = 0.5, Light = 0.06 },
		{ Side = 57, High = -32, Far = 75, Size = 2.9, Turns = -0.5, Light = 0.06 },
	}
	local wheels: { { [string]: any } } = {}
	for index, wheel in WHEELS do
		local color = NIGHT:Lerp(Palette.Map.Shallows, wheel.Light) -- only a bit lighter than the sky
		wheels[index] = {
			Teeth = stage:pieceList(2, "OrbitRing", color, true),
			Rim = stage:piece("RippleRing", color, true),
			Needle = stage:piece("SpeedLine", NIGHT:Lerp(BRASS, 2.5 * wheel.Light), true),
		}
	end
	local stars = {}
	for index = 1, 14 do
		stars[index] = stage:piece("Star", if index % 3 == 0 then LIGHT else WHITE, true)
	end

	-- A world that lives by the clock: islands that float in big gears, more gears, ruins, clouds and green light in the sky. Its trees grow
	-- up with the hours and get young again when time runs back. Angles go around the fish, positive to the left, and 0 is behind the clock.
	local function hazy(color: Color3, by: number): Color3 -- farther things are more the color of the sky
		return color:Lerp(NIGHT, by)
	end
	-- Angle, how far, how high, size, and how much its gear leans, or nil for none
	local ISLES: { { any } } = { { -50, 58, 12, 1.1, 9 }, { 47, 58, -15, 1.25, -7 }, { 104, 62, 8, 1.35 }, { -108, 60, -9, 1.2, 8 }, { 168, 78, 14, 1.45 } }
	local isles: { { [string]: any } } = {}
	for index, spot in ISLES do
		isles[index] = {
			Rock = stage:piece("IsleRock", hazy(Palette.Map.Cliff:Lerp(INK, 0.15), 0.3)),
			Grass = stage:piece("IsleGrass", hazy(Palette.Map.Leaf, 0.25)),
			Trunk = stage:piece("IsleTrunk", hazy(Palette.World.WoodDark, 0.2)),
			Bloom = stage:piece("IsleBloom", hazy(Palette.Map.Shallows:Lerp(PEARL, 0.35), 0.4)),
			Gear = if spot[5] then stage:piece("Cog", hazy(Palette.Map.Lantern:Lerp(INK, 0.3), 0.3)) else nil,
		}
	end
	-- Angle, how far, how high, size, how fast it turns with the long hand, and how it leans
	local GEARS = { { 24, 88, 34, 2.3, 0.5, -70 }, { -27, 92, -32, 2.5, -0.5, -110 }, { 78, 84, 27, 2.1, -0.5, -60 }, { -84, 86, 30, 2.4, 0.5, -75 }, { 205, 90, -14, 2.3, 0.5, -95 } }
	local gears = {}
	for index in GEARS do
		gears[index] = stage:piece("Cog", hazy((if index % 2 == 0 then Palette.Map.Lantern else Palette.Map.Iron):Lerp(INK, 0.25), 0.5))
	end
	-- Angle, how far, how high, size, and how it's turned
	local RUINS = { { -70, 104, -20, 2.9, 25 }, { 66, 108, 2, 2.6, -40 }, { 140, 104, -16, 3, 70 }, { -150, 106, 6, 2.8, 10 } }
	local ruins = stage:pieceList(#RUINS, "SeaArch", hazy(Palette.Map.Cliff, 0.66))
	local mists = stage:pieceList(8, "StudBank", NIGHT:Lerp(Palette.Map.Shallows, 0.14))
	local lights = {}
	for index, color in { TEAL, Palette.Glow:Lerp(TEAL, 0.5), TEAL } do
		local clear = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.3, 0.55), NumberSequenceKeypoint.new(0.7, 0.55), NumberSequenceKeypoint.new(1, 1) })
		lights[index] = stage:ribbon("Aurora", color, clear, 95, 0.02)
	end

	local function leave()
		stage:void(NIGHT, Palette.WaterLight.Unknown.Shade, TEAL, 0.62)
		stage:holder() -- takes the ribbons along
	end
	-- Always the same number from 0 to 1 for a piece, so they all differ.
	local function own(index: number, by: number): number
		return (index * by) % 1
	end
	-- Where the long hand is, in degrees. It jumps to every hour, and later runs all the way back.
	local function hand(t: number): number
		local angle = 0
		for _, at in HOUR do
			angle += 30 * smooth(t, at - 0.02, at + 0.14, Style.Back, Direction.Out)
		end
		return angle - 1080 * stage.calm * smooth(t, BACK, BOOM, Style.Quad, Direction.In)
	end
	-- A place on the clock: angle clockwise, and far from its middle. When it breaks, the piece there flies past the camera, always around the fish.
	local function thrown(angle: number, far: number, age: number, out: number, ahead: number): CFrame
		local way = 1 - math.exp(-1.8 * age) + 0.12 * age
		return turn(0, 0, angle) * CFrame.new(0, far + out * way, -ahead * way) * turn(ahead * 6 * way * stage.calm, ahead * 3.5 * way * stage.calm, out * 9 * way * stage.calm)
	end
	-- The clock stands behind the fish. frame looks at the camera, and age is how long ago it broke. With outside, the hands stay out of the middle.
	local function clock(frame: CFrame, size: number, angle: number, age: number, shiver: (number) -> number, glow: (number) -> number, outside: boolean?)
		for hour, mark in marks do
			local on = glow(hour)
			local wide = (if hour % 3 == 0 then 0.62 else 0.42) * (1 + 0.2 * on) * size
			mark.Part.Color = DIM:Lerp(LIGHT, math.clamp(on, 0, 1))
			stage:put(mark, frame * thrown(hour * 30, 12.5 * size + shiver(hour), age, mix(2, 12, own(hour, 0.377)), mix(32, 75, own(hour, 0.618))), wide)
		end
		for index, pointer in hands do
			local long = (if index == 1 then 1.05 else 0.7) * size
			-- Both point up at twelve.
			local way = if index == 1 then angle else (angle - 360) / 6
			if outside then
				pointer.Part.Color = (if index == 1 then WHITE else BRASS):Lerp(INK, 0.3)
				local short = if index == 1 then 0.38 else 0.26
				stage:put(pointer, frame * CFrame.new(0, 0, -0.3 * index) * turn(0, 0, way) * CFrame.new(0, (6.8 + 5 * short) * size, 0), Vector3.new(0.9, short, 0.5) * size)
			else
				stage:put(pointer, frame * CFrame.new(0, 0, -0.3 * index) * thrown(way, 4 * long, age, 22, 32 + 4 * index), Vector3.new(1.3, long, 0.6) * (if size > 0.01 then 1 else 0))
			end
		end
	end
	local function face(frame: CFrame, size: number, clear: number)
		for index, disc in faces do
			local wide = FACES[index].Wide * size
			disc.Part.Transparency = mix(FACES[index].Clear, 1, clear)
			stage:put(disc, frame * CFrame.new(0, 0, 4.9 - 1.1 * index), if clear < 0.98 then Vector3.new(wide, wide, 0.1) else 0)
		end
	end
	-- Everything far away turns with the long hand. The wheels stay beside the clock, wide times as far from it. shift turns the stars around the fish.
	local function clockwork(t: number, angle: number, shift: number, grown: (number) -> number, wide: number)
		for index, wheel in WHEELS do
			local size = wheel.Size * grown(index)
			local place = stage:behind(wheel.Far) * CFrame.new(wheel.Side * wide, wheel.High * wide + 0.6 * math.sin(t * 0.8 + index), 0) * turn(0, 0, angle * wheel.Turns + 2 * t)
			for number, teeth in wheels[index].Teeth do
				stage:put(teeth, place * turn(0, 0, number * 30) * FACING, size)
			end
			stage:put(wheels[index].Rim, place * FACING, size * 1.03)
			stage:put(wheels[index].Needle, place * CFrame.new(0, 0, -0.5), Vector3.new(1.8, 0.9 * size, 0.6) * math.min(size, 1))
		end
		for index, star in stars do
			local far = mix(48, 92, own(index, 0.618)) * wide
			local place = turn(0, -206 - shift - (index - 7.5) * 11 - (angle - 360) * 0.04, 0) * CFrame.new(0, far * mix(-0.34, 0.36, own(index, 0.377)) + math.sin(t + index), -far)
			stage:put(star, place * turn(0, 0, t * 25 + index * 40), mix(0.24, 0.5, own(index, 0.731)) * (1 + 0.3 * math.sin(t * 2.6 + index * 2)) * grown(index % 4 + 1))
		end
	end

	-- lead turns all of it around the fish, angle is where the long hand is, age is how old the trees are, from 0 to 1, grown how big
	-- everything is, and apart how many times as far away.
	local function world(t: number, lead: number, angle: number, age: number, grown: number, apart: number)
		local by = math.min(1, 700 / stage.unit / 130) -- a giant fish would push it out of the sky
		local lean = (apart - 1) * 60
		local shift = lead - (angle - 360) * 0.012
		local function around(at: number, far: number, high: number): CFrame
			return turn(0, at + shift, 0) * CFrame.new(0, high * apart * by, far * apart * by)
		end
		for index, isle in isles do
			local spot = ISLES[index]
			local size = spot[4] * grown * by
			local ground = around(spot[1], spot[2], spot[3] + 0.7 * math.sin(t * 0.8 + index * 1.9)) * turn(2 * math.sin(t * 0.6 + index) + lean, spot[1] * 2, 2 * math.cos(t * 0.5 + index) - lean * 0.7)
			stage:put(isle.Rock, ground, size)
			stage:put(isle.Grass, ground, size)
			-- The tree keeps standing in the ground while it grows.
			local tree = size * 1.25 * mix(0.35, 1, age)
			local foot = ground * CFrame.new(0, 0.6 * size * (1 - age), 0)
			stage:put(isle.Trunk, foot, tree)
			stage:put(isle.Bloom, foot * turn(1.5 * math.sin(t * 1.3 + index), 0, 1.5 * math.sin(t * 1.1)), tree)
			if isle.Gear then
				stage:put(isle.Gear, ground * CFrame.new(0, -2.6 * size, 0) * turn(spot[5], 0, spot[5] * 0.6) * turn(0, -angle * 0.5 - 3 * t, 0), 2 * size / spot[4])
			end
		end
		for index, gear in gears do
			local spot = GEARS[index]
			stage:put(gear, around(spot[1], spot[2], spot[3] + 0.6 * math.sin(t * 0.7 + index * 2)) * turn(spot[6] + lean, 0, 0) * turn(0, angle * spot[5] + 2 * t, 0), spot[4] * grown * by)
		end
		for index, ruin in ruins do
			local spot = RUINS[index]
			stage:put(ruin, around(spot[1], spot[2], spot[3] + 0.8 * math.sin(t * 0.5 + index)) * turn(lean * 0.6, spot[5], 8 - lean * 0.5), spot[4] * grown * by)
		end
		for index, mist in mists do
			local low = index % 2 == 0
			local place = turn(0, lead + index * 45 + 10 + t * (if low then 1.2 else 0.8), 0) * CFrame.new(0, (if low then -40 else -33) * by, (if low then 104 else 118) * by)
			stage:put(mist, place, Vector3.new(7.5, 3.4, 3) * by)
		end
		for index, light in lights do
			-- They follow the round sky from one end to the other.
			local from = index * 120 - 75 + 4 * math.sin(t * 0.3 + index * 2)
			local function spot(at: number): CFrame
				return turn(0, lead + at, 0) * CFrame.new(0, 34 * by, 126 * by)
			end
			stage:putRibbon(light, spot(from), spot(from + 105), 44 * grown * by, 44 * grown * by, 83 * by, 83 * by)
		end
	end

	local cues = {
		{ At = 0, Run = function()
			leave()
			stage:effect("ShowStars", Vector3.zero, 1.2, LIGHT)
			Sfx.play("SceneStart", 1.1, 0.65)
			Sfx.play("RiseLong", 1, 1.1)
		end },
	}
	for hour, at in HOUR do
		table.insert(cues, { At = at, Run = function()
			-- Tick, tock, higher and louder every time.
			Sfx.play("Clunk", 0.35 + 0.05 * hour, (if hour % 2 == 0 then 1.5 else 1.25) + 0.05 * hour)
			Sfx.play("DieLand", 0.5 + 0.04 * hour, 0.7 + 0.07 * hour)
			stage:shake(0.05 + 0.03 * hour, 0.5 + 0.25 * hour)
			if hour == 12 then
				stage:effect("ShowBeat", Vector3.zero, 1.7, LIGHT)
				stage:shake(1.1, 10)
				Sfx.play("DieBoom", 2, 0.5)
				Sfx.play("LuckDone", 0.9, 0.6) -- a deep bell
				Sfx.play("Thunder", 0.5, 0.7)
			end
		end })
	end
	table.insert(cues, { At = BACK, Run = function()
		stage:effect("ShowInhale", Vector3.zero, 1.6, LIGHT)
		Sfx.play("Sweep", 1.1, 0.8)
		Sfx.play("Rise", 1.2, 2.2)
	end })
	table.insert(cues, { At = BOOM, Run = function()
		stage:shake(2.2, 18)
		stage:effect("ShowShatter", Vector3.zero, 1.5, LIGHT)
		stage:effect("ShowBurst", Vector3.zero, 0.9, LIGHT) -- small, so the pieces stay easy to see
		Sfx.play("Shatter", 1, 0.75)
		Sfx.play("Shards", 1, 0.9)
		Sfx.play("BiteBoom", 1.4, 0.65)
		Sfx.play("Blast", 1, 0.8)
	end })
	table.insert(cues, { At = BOOM + 0.3, Run = function()
		Sfx.play("Lunge", 1.2, 0.6) -- the pieces fly past
	end })
	return {
		Length = 6.5,
		Hits = { { TWELVE, 0.9 }, { BOOM, 1.2 } },
		Leave = leave,
		Cues = cues,
		Update = function(t)
			stage:showSky()
			local turned = smooth(t, 0, BACK)
			local boom = smooth(t, BOOM, BOOM + 0.4, Style.Quint, Direction.Out)
			local back = smooth(t, BACK, BOOM, Style.Quad, Direction.In)
			local rush = back * (1 - boom)
			local yaw = mix(22 - 50 * stage.calm, 22, turned) + 8 * stage.calm * smooth(t, TWELVE, 6.5)
			stage:look(yaw, mix(0.25, 0.04, turned), mix(20, 16.5, turned) - 1.5 * rush + 5 * boom, nil, 2.2)

			local tick, age = 0, 0
			for _, at in HOUR do
				tick = math.max(tick, kick(t, at, 9))
				age += smooth(t, at, at + 0.2, Style.Back, Direction.Out) / 12
			end
			local strike = kick(t, TWELVE, 2.5) * smooth(t, TWELVE, TWELVE + 0.06)
			local come = smooth(t, 0, 0.7, Style.Back, Direction.Out)
			local size = come * (1 + 0.03 * tick + 0.05 * rush)
			local frame, angle = stage:behind(9), hand(t)
			clock(frame, size, angle, math.max(t - BOOM, 0), function(hour)
				return 0.35 * rush * stage.calm * math.sin(t * 55 + hour * 2.4) -- it shakes before it breaks
			end, function(hour)
				if t >= BOOM then
					return 1
				end
				local on = smooth(t, HOUR[hour] - 0.06, HOUR[hour] + 0.02) + strike * (if hour == 12 then 3 else 1)
				return on * (1 - smooth(back, 0.075 * (12 - hour), 0.075 * (12 - hour) + 0.1))
			end)
			-- The rims are whole until it breaks. Then splinters are in their place.
			local whole = if t < BOOM then size else 0
			for index, rim in rims do
				local wide = RIMS[index] * whole
				stage:put(rim, frame * CFrame.new(0, 0, 0.5) * FACING * turn(0, if index == 2 then -angle * 0.25 else 0, 0), Vector3.new(wide, math.min(wide, 1), wide))
			end
			for index, pane in panes do
				local broken = if t < BOOM then 0 else mix(0.5, 0.95, own(index, 0.731))
				stage:put(pane, frame * thrown(index * 30 - 15, 15.3, t - BOOM, mix(2, 11, own(index, 0.618)), mix(28, 78, own(index, 0.377))), broken)
			end
			face(frame, size * (1 + 0.7 * boom), 0.85 * boom - 0.9 * strike * (1 - boom))
			-- Copies of the long hand trail behind it when time runs back.
			for index, ghost in ghosts do
				stage:put(ghost, frame * turn(0, 0, angle + index * 14) * CFrame.new(0, 4, 0), Vector3.new(1.1, 1, 0.5) * rush * (1 - 0.15 * index))
			end
			clockwork(t, angle + 120 * boom * stage.calm, 0, function(index)
				return smooth(t, 0.12 * index, 0.7 + 0.14 * index, Style.Back, Direction.Out)
			end, 1 + 0.3 * boom)
			-- It turns along with the camera for the most part, so the islands stay beside the clock.
			world(t, 0.7 * (22 - yaw) - 22, angle, age * (1 - back), smooth(t, 0, 0.8, Style.Quint, Direction.Out), 1 + 0.18 * boom)
			-- It grows up with the hours and gets younger again, until the clock breaks.
			local grown = mix(0.25, 1, age) * smooth(t, 0.1, 0.6) - 0.35 * back * (1 - boom)
			stage:fish(CFrame.new(0, 0.3 * math.sin(t * 1.7), 0) * turn(0, 25 + 12 * math.sin(t * 0.9), 0), grown + 0.03 * tick + 0.12 * boom, 0.06 + 0.06 * tick + 0.3 * rush + boom)
		end,
		-- A calm clock turns behind it, and goes out hour by hour.
		After = function(t)
			stage:showSky()
			local left = gone(t)
			local out = smooth(t, 0, 1, Style.Back, Direction.Out)
			local frame = stage:behind(13)
			clock(frame, 0.95 * out * (1 - smooth(left, 0.6, 1)), t * 40, 0, function()
				return 0
			end, function(hour)
				return 1 - smooth(left, 0.05 * hour, 0.05 * hour + 0.2)
			end, true)
			for index, rim in rims do
				local wide = RIMS[index] * 0.97 * out * (1 - left)
				stage:put(rim, frame * CFrame.new(0, 0, 0.5) * FACING * turn(0, if index == 2 then -t * 10 else 0, 0), Vector3.new(wide, 1 - left, wide))
			end
			face(frame, 0.95 * out, mix(0.3, 1, left))
			-- The camera starts on another side here, and circles on.
			clockwork(t, 360 + t * 40, 40, function(index)
				return out * (1 - smooth(left, 0.08 * index, 0.5 + 0.08 * index))
			end, 1.2) -- the camera is closer here
			world(7 + t, 0, 360 + t * 40, smooth(t, 0, 1.2, Style.Back, Direction.Out), 1, 1.05) -- time is whole again, and the trees are back
		end,
	}
end

---------------------------------------------------------------------------
-- Secret: the world is gone. Three rings spin around a star, lock one by one, and open a gate. Something swims out of it.
function SHOWS.Secret(stage: any): Show
	local star = stage:piece("Star", PEARL, true)
	local rings = { stage:piece("OrbitRing", stage.glow, true), stage:piece("OrbitRing", BUTTER, true), stage:piece("OrbitRing", PEARL, true) }
	local arms = { stage:piece("Vortex", stage.glow, true, 0.1), stage:piece("Vortex", PEARL, true, 0.3), stage:piece("Vortex", BUTTER, true, 0.45) }
	local beam = stage:piece("LightCone", stage.glow, true, 0.85)
	local waves = stage:pieceList(5, "RippleRing", stage.glow, true, 0.3)
	local SIZES, LOCKS = { 1.7, 2.3, 2.9 }, { 2.3, 3, 3.7 }
	local OPEN, HOLD, BOOM = 4.2, 6.55, 7
	local FACING = turn(-90, 0, 0) -- turns something flat to the camera

	local function leave()
		stage:void(Palette.Water.Unknown:Lerp(INK, 0.5), Palette.WaterLight.MidnightZone.Shade, Palette.Rarity.Secret, 0.76)
	end
	local function lock(index: number)
		return function()
			stage:shake(0.5 + 0.25 * index, 4 + 2 * index)
			stage:effect("ShowLock", Vector3.zero, SIZES[index], nil, FACING)
			Sfx.play("DieBoom", 1.2 + 0.2 * index, 0.5 + 0.12 * index)
			Sfx.play("DieLand", 1, 0.5 + 0.2 * index)
			Sfx.play("Clunk", 0.7 + 0.15 * index, 0.65 + 0.12 * index)
		end
	end
	-- How each ring turns while it's free.
	local function free(index: number, t: number): CFrame
		return turn(t * (70 + 25 * index), t * (55 - 30 * index) + index * 60, index * 50)
	end
	return {
		Length = 7.35,
		Hits = { { 1.1, 0.4 }, { LOCKS[3], 0.6 }, { OPEN, 1 }, { BOOM, 1.1 } },
		Leave = leave,
		Cues = {
			{ At = 0, Run = function()
				leave()
				stage:effect("ShowStars", Vector3.zero, 1)
				Sfx.play("SceneStart", 1, 0.6)
				Sfx.play("RiseLong", 1.1, 0.9)
			end },
			{ At = 0.5, Run = function()
				Sfx.play("BoostTake", 1, 0.7)
			end },
			{ At = 1.1, Run = function()
				stage:effect("ShowBeat", Vector3.zero, 1.2)
				stage:shake(0.4, 5)
				Sfx.play("DieBoom", 1, 0.7)
			end },
			{ At = LOCKS[1], Run = lock(1) },
			{ At = LOCKS[2], Run = lock(2) },
			{ At = LOCKS[3], Run = lock(3) },
			{ At = OPEN, Run = function()
				stage:shake(1.4, 12)
				stage:effect("ShowOpen", Vector3.zero, 1.6)
				stage:effect("ShowStars", Vector3.zero, 1)
				Sfx.play("Thunder", 0.8, 0.8)
				Sfx.play("Sweep", 1, 0.9)
				Sfx.play("LuckDone", 1, 0.8)
			end },
			{ At = 5, Run = function()
				Sfx.play("Rise", 1.2, 1.5)
			end },
			{ At = HOLD, Run = function()
				stage:effect("ShowInhale", Vector3.zero, 1.6)
			end },
			{ At = BOOM, Run = function()
				stage:shake(2.2, 18)
				stage:effect("ShowBurst", Vector3.zero, 2)
				stage:effect("ShowOpen", Vector3.zero, 2)
				Sfx.play("BiteBoom", 1.4, 0.7)
				Sfx.play("Blast", 0.8, 0.9)
			end },
		},
		Update = function(t)
			stage:showSky()
			local fall = smooth(t, 0.1, 1.1, Style.Quad, Direction.In)
			stage:put(star, CFrame.new(0, mix(26, 0, fall), 0) * turn(0, t * 240 * stage.calm, 0), (0.45 + 0.08 * math.sin(t * 9) + 0.6 * kick(t, 1.1, 5)) * (1 - smooth(t, OPEN, OPEN + 0.3)))

			local boom = smooth(t, BOOM, BOOM + 0.35, Style.Quint, Direction.Out)
			local pinch = smooth(t, HOLD, BOOM - 0.05, Style.Quad) * (1 - boom)
			for index, ring in rings do
				local grown = SIZES[index] * smooth(t, 1.05 + 0.12 * index, 1.9 + 0.12 * index, Style.Back, Direction.Out)
				local set = smooth(t, LOCKS[index] - 0.35, LOCKS[index], Style.Back, Direction.In)
				local spin = turn(0, (if index == 2 then -1 else 1) * smooth(t, LOCKS[index], 7, Style.Quad, Direction.In) * 420 * stage.calm, 0)
				local size = grown * (1 + 0.16 * kick(t, LOCKS[index], 6) - 0.3 * pinch + 1.6 * boom)
				stage:put(ring, free(index, t * stage.calm + 1):Lerp(FACING * spin, set), Vector3.new(size, size * 1.6, size))
			end
			local open = smooth(t, OPEN, OPEN + 0.8, Style.Back, Direction.Out) * (1 - 0.35 * pinch) * (1 - boom)
			for index, arm in arms do
				local grown = (2.1 - 0.35 * index) * open
				stage:put(arm, CFrame.new(0, 0, 0.4 * index) * FACING * turn(0, -t * (90 + 60 * index) * stage.calm, 0), Vector3.new(grown, 2.6 * open, grown))
			end
			stage:put(beam, CFrame.new(0, 0, 10) * FACING, Vector3.new(2.4, 2.2, 2.4) * open)
			-- Rings of light run out of the gate, over and over.
			for index, wave in waves do
				local age = (t * 0.7 + index / 5) % 1
				stage:put(wave, CFrame.new(0, 0, mix(12, -12, age)) * FACING, mix(0.4, 2.6, age) * open)
				wave.Part.Transparency = waveClear(age)
			end
			-- From a dot far away to right in front of you.
			local come = smooth(t, OPEN + 0.35, HOLD, Style.Quad)
			local by = if t < OPEN + 0.35 then 0 else mix(0.08, 1, come)
			stage:fish(CFrame.new(math.sin(come * 7) * 3 * (1 - come), math.cos(come * 6) * 2 * (1 - come), mix(16, -1, come)) * turn(0, 0, (1 - come) * 540 * stage.calm), by + 0.25 * boom, smooth(t, HOLD, BOOM, Style.Quad, Direction.In))

			local yaw = mix(70 * stage.calm, 0, smooth(t, 0, LOCKS[3])) + 9 * math.sin(math.max(t - LOCKS[3], 0) * 0.9) * stage.calm
			local half = mix(11, 18, smooth(t, 0.9, 2.2)) - 3 * smooth(t, OPEN, HOLD) - 3 * pinch + 6 * boom
			stage:look(yaw, mix(0.35, 0.02, smooth(t, 0, LOCKS[3])), half, nil, 2.2)
		end,
		After = function(t)
			stage:showSky()
			local out = smooth(t, 0, 1.2, Style.Back, Direction.Out)
			for index, ring in rings do
				-- Behind the fish, so nothing crosses it.
				local tilt = turn(24 * math.sin(t * 0.7 + index * 2), 24 * math.cos(t * 0.6 + index * 2), 0)
				stage:put(ring, stage:behind(15) * tilt * FACING * turn(0, t * (if index == 2 then -16 else 16), 0), (0.9 + 0.55 * index) * out)
			end
			for index, arm in arms do
				local grown = (4.6 - 0.8 * index) * out
				arm.Part.Transparency = mix(0.15 * index, 1, gone(t))
				stage:put(arm, stage:behind(22 + index) * FACING * turn(0, -t * (12 + 9 * index), 0), Vector3.new(grown, 1, grown))
			end
		end,
	}
end

---------------------------------------------------------------------------
-- Forgotten: it looks like a normal catch, until the picture itself cracks and falls apart. Behind it is the real show.
local BREAK_TIME = 2.5

local function afterTheWorldBreaks(stage: any, sky: Color3, shade: Color3, act: Show): Show
	local CRACKS = { 0.75, 1.3, 1.85 }
	-- Which moment, where on the screen, and how far it reaches. 1 is from the middle to the top.
	local PLACES = {
		{ 1, 0.35, 0.2, 0.75 },
		{ 2, -0.95, -0.3, 0.85 },
		{ 2, 1.3, 0.45, 0.7 },
		{ 3, -1.45, 0.45, 0.95 },
		{ 3, 0.95, -0.5, 1 },
		{ 3, -0.3, 0.6, 0.7 },
		{ 3, 1.95, -0.15, 0.9 },
	}
	local cracks = stage:pieceList(#PLACES, "Crack", PEARL, true)
	local breakAt, breakSize = CFrame.identity, 1
	local cues = {}
	for index, at in CRACKS do
		table.insert(cues, { At = at, Run = function()
			stage:shake(0.3 + 0.3 * index, 2 * index)
			-- Every crack is deeper and louder than the last, and the last one keeps spreading.
			Sfx.play("Crack", 0.55 + 0.2 * index, 1.3 - 0.15 * index)
			Sfx.play("DieBoom", 0.5 + 0.3 * index, 0.7)
			if index > 1 then
				Sfx.play("IceCrack", 0.3 + 0.2 * index, 1.4 - 0.15 * index)
			end
			if index == #CRACKS then
				Sfx.play("IceCracks", 1, 1.4)
			end
		end })
	end
	local function leave(): Vector3
		return stage:void(sky, shade)
	end
	table.insert(cues, { At = BREAK_TIME, Run = function()
		local offset = leave()
		-- The pieces fall in front of the new place.
		Vfx.play("ShowWorldBreak", breakAt * turn(90, 0, 0) + offset, { Scale = breakSize, Color = FOAM, Parent = stage.folder })
		stage:shake(2.4, 18)
		Sfx.play("Shatter", 1.2, 0.75)
		Sfx.play("Shards", 1.1, 0.8)
		Sfx.play("Thunder", 1, 0.7)
		Sfx.play("BiteBoom", 1.4, 0.6)
	end })
	for _, cue in act.Cues do
		table.insert(cues, { At = cue.At + BREAK_TIME, Run = cue.Run })
	end
	local hits = { { BREAK_TIME, 1 } }
	for _, hit in act.Hits do
		table.insert(hits, { hit[1] + BREAK_TIME, hit[2] })
	end
	return {
		Length = act.Length + BREAK_TIME,
		Hits = hits,
		Leave = function()
			leave()
		end,
		Cues = cues,
		Update = function(t)
			if stage.sky then
				stage:showSky()
				for _, crack in cracks do
					stage:put(crack, CFrame.identity, 0)
				end
				act.Update(t - BREAK_TIME)
				return
			end
			stage:look(35, 0.15, 12 - 1.5 * smooth(t, 0, BREAK_TIME))
			stage:fish(CFrame.new(0, 0.4 * math.sin(t * 2), 0) * turn(0, 20, 0), 1, 0)
			local view: CFrame = stage.cutscene.cameraAt
			local far = (view.Position - stage.center).Magnitude * 0.35
			local half = far * math.tan(math.rad(stage.cutscene.fieldOfView / 2))
			breakAt, breakSize = view * CFrame.new(0, 0, -far), half / 10
			for index, place in PLACES do
				local at = CRACKS[place[1]]
				-- It jumps open, and then keeps creeping on.
				local grown = place[4] * (smooth(t, at, at + 0.12, Style.Quint, Direction.Out) + 0.35 * smooth(t, at, BREAK_TIME)) * half / 8.5
				stage:putWorld(cracks[index], view * CFrame.new(place[2] * half, place[3] * half, -far) * turn(0, 0, index * 77), Vector3.new(grown, grown, 0.1))
			end
		end,
		After = function(t)
			stage:showSky()
			if act.After then
				act.After(t)
			end
		end,
	}
end

-- "A huge golden lion shape appears underwater, then shrinks into a tiny golden shrimp."
function SHOWS.KrillLion(stage: any): Show
	stage.glow = GOLD
	local DARK, RED = INK:Lerp(GOLD, 0.05), Palette.Rarity.Mythic
	local ORANGE, BROWN, CREAM = Palette.Ui.Fills.Orange.Color, Palette.Map.BeamDark, BUTTER:Lerp(PEARL, 0.7)
	local face, eyes = stage:piece("LionFace", INK), stage:piece("LionEyes", BUTTER, true)
	-- Every part, and its color in the light.
	local still = {
		{ Piece = stage:piece("LionHead", DARK), Color = GOLD },
		{ Piece = stage:piece("LionMuzzle", DARK), Color = CREAM },
		{ Piece = stage:piece("LionMouth", DARK), Color = RED:Lerp(INK, 0.75) },
		{ Piece = stage:piece("LionFangs", DARK), Color = PEARL },
	}
	local onJaw = {
		{ Piece = stage:piece("LionJaw", DARK), Color = GOLD:Lerp(CREAM, 0.5) },
		{ Piece = stage:piece("LionTongue", DARK), Color = Palette.World.CoralPink:Lerp(RED, 0.4) },
		{ Piece = stage:piece("LionFangsLow", DARK), Color = PEARL },
	}
	-- Four layers of hair on each side, from the top of the head down to the beard. Every lock moves on its own.
	local MANE = {
		{ Count = 7, Radius = 1.8, Back = -0.45, Long = 0.5, Tilt = 30, Color = GOLD:Lerp(ORANGE, 0.2) },
		{ Count = 7, Radius = 2.05, Back = 0.25, Long = 0.74, Tilt = 30, Color = GOLD:Lerp(ORANGE, 0.65) },
		{ Count = 8, Radius = 2.2, Back = 0.95, Long = 0.98, Tilt = 28, Color = ORANGE:Lerp(RED, 0.15) },
		{ Count = 8, Radius = 2, Back = 1.7, Long = 1.25, Tilt = 24, Color = BROWN:Lerp(RED, 0.25) },
	}
	local random = Random.new(3) -- so no two locks are the same, but always the same lion
	local locks = {}
	for ring, row in MANE do
		for side = -1, 1, 2 do
			for index = 1, row.Count do
				local down = (index - 0.65 + 0.3 * (ring % 2)) / row.Count -- 0 is the top of the head, 1 the beard
				local wide = row.Long * random:NextNumber(1.02, 1.22)
				local long = row.Long * (0.85 + 0.45 * down * down) * random:NextNumber(0.84, 1.16)
				table.insert(locks, {
					Piece = stage:piece(if side > 0 then "ManeLock" else "ManeLockLeft", DARK),
					Ring = ring,
					Side = side,
					Down = down,
					Around = turn(0, 0, side * (down * 180 + random:NextNumber(-5, 5))) * CFrame.new(0, row.Radius, row.Back),
					Tilt = row.Tilt + random:NextNumber(-8, 8),
					Size = Vector3.new(wide, long, wide),
					Color = row.Color,
				})
			end
		end
	end
	local rays = stage:piece("RayFan", GOLD:Lerp(ORANGE, 0.5), true, 0.72)
	local waves = stage:pieceList(4, "RippleRing", BUTTER, true, 0.2)
	local spark = stage:piece("Star", PEARL, true)
	local WAKE, ROAR, SHRINK, SMALL = 1.5, 2.7, 4.3, 5.5
	-- light goes from a dark shape to gold, look from closed eyes to open ones, and open is the jaw in degrees.
	-- blown is how far the roar blows the mane back, for each ring.
	local function lion(frame: CFrame, size: number, t: number, light: number, look: number, open: number, blown: (number) -> number)
		stage:put(face, frame, size)
		stage:put(eyes, frame * CFrame.new(0, 0.98 * size * (1 - look), 0), Vector3.new(size, size * look, size))
		local hinge = frame * CFrame.new(0, -1.2 * size, -0.55 * size) * turn(-open, 0, 0)
		for _, part in still do
			part.Piece.Part.Color = DARK:Lerp(part.Color, light)
			stage:put(part.Piece, frame, size)
		end
		for _, part in onJaw do
			part.Piece.Part.Color = DARK:Lerp(part.Color, light)
			stage:put(part.Piece, hinge, size)
		end
		local middle = frame * CFrame.new(0, 0.4 * size, 0)
		for _, lock in locks do
			local wind = blown(lock.Ring)
			-- A slow wave runs down the mane and a faster one back up, so it moves like hair under water.
			local wave = math.sin(t * 2.2 - lock.Down * 5 + lock.Ring * 0.8) + 0.5 * math.sin(t * 3.7 + lock.Down * 7 + lock.Ring)
			lock.Piece.Part.Color = DARK:Lerp(lock.Color:Lerp(BUTTER, 0.3 * math.clamp(wind, 0, 1)), light)
			stage:put(
				lock.Piece,
				middle * (lock.Around.Rotation + lock.Around.Position * size) * turn(lock.Tilt + 4 * wave + 26 * wind, 0, lock.Side * 3.5 * wave),
				lock.Size * Vector3.new(1, 1 + 0.04 * wave + 0.35 * wind, 1) * size
			)
		end
	end
	return afterTheWorldBreaks(stage, Palette.World.WoodDark:Lerp(INK, 0.75), Palette.World.Sky, {
		Length = 7.4,
		Hits = { { ROAR, 1.2 }, { SMALL, 0.8 } },
		Cues = {
			{ At = 0.6, Run = function()
				Sfx.play("Stare", 1.3, 0.8)
			end },
			{ At = WAKE, Run = function()
				Sfx.play("RiseLong", 1, 1.4)
				Sfx.play("Growl", 1, 0.7)
				stage:effect("ShowEmbers", Vector3.new(0, 0, -6), 2.6, GOLD)
			end },
			{ At = ROAR, Run = function()
				stage:shake(3, 20)
				stage:effect("ShowRoar", Vector3.new(0, -2, -10), 2.8, GOLD, turn(-90, 0, 0))
				Sfx.play("Roar", 1.4, 0.8)
				Sfx.play("Sweep", 0.9, 0.8)
				Sfx.play("Thunder", 0.8, 0.7)
			end },
			{ At = ROAR + 0.55, Run = function()
				stage:shake(2.2, 8)
				stage:effect("ShowEmbers", Vector3.new(0, 0, -8), 3, GOLD)
			end },
			{ At = SHRINK, Run = function()
				Sfx.play("Rise", 1.2, 1.9)
				stage:effect("ShowInhale", Vector3.zero, 2.4, GOLD)
			end },
			{ At = SMALL, Run = function()
				Sfx.play("DieLand", 1, 2)
				stage:caption("You're one in a Krillion.")
			end },
			{ At = 7.05, Run = function()
				stage:effect("ShowBurst", Vector3.zero, 1.6, GOLD)
				stage:shake(1.6, 14)
				Sfx.play("BiteBoom", 1.4, 0.8)
			end },
		},
		Update = function(t)
			local wake = smooth(t, WAKE, ROAR - 0.1)
			-- Two eyes open in the dark first, and blink. Then the lion lights up.
			local look = smooth(t, 0.35, 0.7, Style.Back, Direction.Out) * (1 - smooth(t, 1, 1.08)) + smooth(t, 1.12, 1.3)
			-- It breathes in, and then it roars with its whole head.
			local breath = smooth(t, ROAR - 0.8, ROAR - 0.1) * (1 - smooth(t, ROAR - 0.1, ROAR))
			local loud = smooth(t, ROAR - 0.08, ROAR + 0.1, Style.Back, Direction.Out) * (1 - smooth(t, ROAR + 1, SHRINK - 0.1))
			local roar = loud * (0.85 + 0.15 * math.sin(t * 38))
			local small = smooth(t, SHRINK, SMALL, Style.Quint, Direction.In)
			local size = mix(3.1, 3.7, smooth(t, 0, ROAR)) * (1 + 0.1 * roar) * (1 - small)
			local lunge = -8 * smooth(t, ROAR - 0.5, ROAR - 0.05) + 13 * smooth(t, ROAR - 0.05, ROAR + 0.12) -- back first, then out
			local shake = 5 * loud * math.sin((t - ROAR) * 9) * stage.calm
			local frame = CFrame.new(0, 0.6 * math.sin(t * 1.6), 6 - lunge) * turn(lunge * 1.4 + 9 * loud, 14 * math.sin(t * 0.9) * (1 - loud) * stage.calm, shake + 900 * small * stage.calm)
			lion(frame, size, t, wake, look, 3 + 7 * breath + 34 * roar, function(ring)
				local late = 0.07 * ring -- the wind reaches the back later
				return smooth(t, ROAR + late, ROAR + 0.18 + late, Style.Back, Direction.Out) * (1 - smooth(t, ROAR + 0.8 + late, SHRINK)) - 0.25 * breath
			end)
			stage:put(rays, stage:behind(26) * turn(0, 0, t * 20), 30 * smooth(t, ROAR, ROAR + 0.3, Style.Back, Direction.Out) * (1 - small))
			for index, wave in waves do
				local age = math.clamp((t - ROAR - index * 0.16) / 0.9, 0, 1)
				local grown = if age > 0 and age < 1 then mix(1, 9, smooth(age, 0, 1, Style.Quad, Direction.Out)) else 0
				stage:put(wave, CFrame.new(0, -3, -8 - 6 * age) * turn(90, 0, 0), grown)
				wave.Part.Transparency = waveClear(age)
			end
			-- All that's left is a glint. Then a very small shrimp turns up.
			stage:put(spark, turn(0, t * 260 * stage.calm, 0), 0.3 * kick(t, SMALL - 0.1, 3))
			stage:fish(CFrame.new(0, 0.5 * math.sin(t * 6), 0) * turn(0, 65, 0), 0.32 * smooth(t, SMALL + 0.1, SMALL + 0.5, Style.Back, Direction.Out) + 0.68 * smooth(t, 6.8, 7.4, Style.Back, Direction.In), 0.8 + 0.2 * smooth(t, 6.9, 7.3))
			stage:look(18 * math.sin(t * 0.5) * stage.calm, 0, mix(30, 24, smooth(t, 0, ROAR)) + 4 * roar - 12 * smooth(t, SMALL - 0.4, SMALL + 0.6), nil, 1.2)
		end,
		-- The spirit of the lion stays behind the shrimp, big and dim.
		After = function(t)
			local left = gone(t)
			local size = 2.4 * smooth(t, 0, 0.8, Style.Back, Direction.Out) * (1 - smooth(left, 0, 1, Style.Back, Direction.In)) * (1 + 0.02 * math.sin(t * 1.8))
			lion(stage:behind(22) * CFrame.new(0, 5, 0), size, t, 0.45, 1, 5 + 3 * math.sin(t * 1.8), function()
				return 0.1 * math.sin(t * 1.8)
			end)
		end,
	})
end

-- "The ocean goes perfectly still, then a whole miniature world rises from the water."
function SHOWS.TheFirstTide(stage: any): Show
	local AQUA, SEA = Palette.Map.Shallows, Palette.Map.OpenWater
	stage.glow = Palette.Mutation.Frozen
	local drop = stage:piece("Droplet", PEARL, true)
	local ripples = stage:pieceList(5, "RippleRing", FOAM, true)
	local tides = { stage:piece("TideWave", AQUA, false, 0.2), stage:piece("TideWave", SEA, false, 0.26) }
	local spouts, laces = stage:pieceList(6, "Spout", AQUA, false, 0.12), stage:pieceList(6, "SpoutLace", FOAM, false, 0.08)
	local tops, foams = stage:pieceList(6, "SpoutTop", AQUA:Lerp(FOAM, 0.35), false, 0.12), stage:pieceList(6, "SpoutFoam", FOAM, false, 0.06)
	local sprays: { [number]: Vfx.Lasting } = {}
	local crowns = { stage:piece("TideCrown", AQUA, false, 0.25), stage:piece("TideCrown", AQUA:Lerp(FOAM, 0.45), false, 0.32) }
	local halo = stage:piece("OrbitRing", BUTTER, true)
	local LEVEL = -7 -- of the water
	local LAND, RUMBLE, RISE, STILL = 1.9, 2.9, 4, 6.5

	-- The world around it: a sea up to the horizon, a big moon, clouds, rocks and northern lights. Angles go around the fish, and 0 is the
	-- side of the moon. Everything is far enough away that the camera can go all the way around.
	local HAZE = SEA:Lerp(INK, 0.5)
	local PINK = Palette.World.CoralPink
	local moveSea = stage:sea(FOAM:Lerp(INK, 0.32))
	local moon, marks, moonRing = stage:piece("Globe", PEARL:Lerp(SEA, 0.36), true), stage:piece("MoonMarks", PEARL:Lerp(SEA, 0.55), true), stage:piece("OrbitRing", BUTTER, true)
	local random = Random.new(7) -- always the same world
	-- Angle, how far, how high above the water, size
	local isles, ISLES = {}, {
		{ -36, 58, 15, 1.25 },
		{ 30, 50, 11, 1 },
		{ 68, 62, 21, 1.5 },
		{ 112, 46, 12, 0.95 },
		{ 158, 60, 18, 1.45 },
		{ 208, 48, 12, 1 },
		{ 262, 60, 20, 1.35 },
	}
	for index, spot in ISLES do
		isles[index] = {
			Rock = stage:piece("IsleRock", Palette.Map.Cliff:Lerp(INK, 0.15)),
			Grass = stage:piece("IsleGrass", Palette.Map.Leaf:Lerp(Palette.Map.Grass, 0.55)),
			Trunk = stage:piece("IsleTrunk", Palette.World.WoodDark),
			Bloom = stage:piece("IsleBloom", PINK:Lerp(PEARL, 0.25)),
			Foam = stage:piece("SpoutFoam", FOAM, false, 0.06),
			Fall = stage:ribbon("StudFall", FOAM:Lerp(INK, 0.12), NumberSequence.new(0.05, 0.12), 6, 0.85),
			Facing = turn(0, spot[1] + random:NextNumber(-25, 25), 0),
		}
	end
	local rocks, clouds, stars, lights = {}, {}, {}, {}
	for index, spot in { { -14, 84, 2.6 }, { 48, 92, 3.4 }, { 92, 80, 2.2 }, { 135, 95, 3.6 }, { 186, 82, 2.6 }, { 235, 94, 3.3 }, { 292, 84, 2.8 } } do
		rocks[index] = { Piece = stage:piece("SeaArch", Palette.Map.Cliff:Lerp(HAZE, 0.55)), Spot = spot, Turn = random:NextNumber(0, 360) }
	end
	for index = 1, 16 do
		local low = index % 2 == 0 -- a low row at the horizon, and some that float higher
		clouds[index] = {
			Piece = stage:piece("CloudBank", if low then HAZE:Lerp(FOAM, 0.35) else HAZE:Lerp(PINK:Lerp(PEARL, 0.5), 0.5), false, if low then 0 else 0.12),
			Angle = index * 22.5 + random:NextNumber(-7, 7),
			Far = if low then 125 else 108,
			High = if low then random:NextNumber(0, 3) else random:NextNumber(26, 48),
			Size = Vector3.new(random:NextNumber(6, 9), if low then 3.6 else 2.4, 3) * (if low then 1.1 else 0.75),
			Speed = if low then 0.35 else random:NextNumber(0.7, 1.2), -- degrees per second
		}
	end
	for index = 1, 40 do
		local up = math.rad(random:NextNumber(12, 68))
		local around = math.rad(random:NextNumber(0, 360))
		stars[index] = {
			Piece = stage:piece("Star", if index % 3 == 0 then BUTTER else PEARL, true),
			At = Vector3.new(math.sin(around) * math.cos(up), math.sin(up), math.cos(around) * math.cos(up)) * 150,
			Size = random:NextNumber(0.35, 1),
			Speed = random:NextNumber(1.5, 4),
		}
	end
	for index, spot in { { -75, 5, AQUA:Lerp(Palette.Glow, 0.6) }, { 30, 118, Palette.Glow }, { 140, 215, AQUA:Lerp(PINK, 0.45) } } do
		local clear = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.25, 0.15), NumberSequenceKeypoint.new(0.75, 0.15), NumberSequenceKeypoint.new(1, 1) })
		lights[index] = { Ribbon = stage:ribbon("Aurora", spot[3] :: Color3, clear, 95, 0.02 + 0.008 * index), From = spot[1] :: number, To = spot[2] :: number }
	end
	local path = stage:ribbon("SeaLight", BUTTER:Lerp(PEARL, 0.4), NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.35, 0.25), NumberSequenceKeypoint.new(1, 1) }), 22, 0.05) -- moonlight on the water
	local petals: Vfx.Lasting? = nil

	local function around(angle: number, far: number, high: number): CFrame
		return turn(0, angle, 0) * CFrame.new(0, high, far)
	end
	-- Low rolling waves. They lie down before the end of the mesh.
	local function rolling(far: number, angle: number, t: number): number
		return 0.32 * (1 + math.sin(0.42 * far - 2.4 * t + 1.2 * math.sin(3 * angle + 0.6 * t))) * (1 - smooth(far, 34, 52))
	end
	-- One ring of water that stands high at a distance from the middle.
	local function roller(far: number, at: number, wide: number): number
		return math.exp(-((far - at) / wide) ^ 2) * (1 - smooth(far, 44, 56))
	end
	-- risen says for every island how far it came out of the sea, and glow is how bright the northern lights are.
	local function world(t: number, level: number, wave: (number, number) -> number, glow: number, risen: (number) -> number)
		Lighting.FogColor, Lighting.FogStart, Lighting.FogEnd = HAZE, 40 * stage.unit, 230 * stage.unit
		moveSea(level, wave)
		local sky = around(0, 100, 31)
		stage:put(moon, sky, 3.4)
		stage:put(marks, sky * turn(0, t * 1.5, 0), 3.42)
		stage:put(moonRing, sky * turn(70, 0, 12) * turn(0, t * 6, 0), 5.4)
		stage:putRibbon(path, around(0, 118, level + 0.7) * turn(0, 90, 0) * turn(90, 0, 0), around(0, 6, level + 0.7) * turn(0, 90, 0) * turn(90, 0, 0), 34, 8, 0, 0)
		for _, rock in rocks do
			stage:put(rock.Piece, around(rock.Spot[1], rock.Spot[2], level - 0.5) * turn(0, rock.Turn, 0), rock.Spot[3])
		end
		for _, cloud in clouds do
			stage:put(cloud.Piece, around(cloud.Angle + t * cloud.Speed, cloud.Far, level + cloud.High), cloud.Size)
		end
		for _, star in stars do
			stage:put(star.Piece, CFrame.new(star.At), star.Size * (1 + 0.35 * math.sin(t * star.Speed + star.At.X)))
		end
		for index, light in lights do
			local sway = 4 * math.sin(t * 0.3 + index * 2)
			-- It follows the round sky from one end to the other.
			stage:putRibbon(light.Ribbon, around(light.From + sway, 138, 31), around(light.To + sway, 138, 31), 62 * glow, 62 * glow, 70, 70)
		end
		for index, isle in isles do
			local spot, out = ISLES[index], risen(index)
			local size = spot[4]
			local high = mix(-14 * size, spot[3] + 0.6 * math.sin(t * 0.8 + index * 1.9), out)
			local place = around(spot[1], spot[2], level + high)
			local ground = place * isle.Facing * turn(2 * math.sin(t * 0.6 + index), 0, 2 * math.cos(t * 0.5 + index))
			local shown = if out > 0 then size else 0
			stage:put(isle.Rock, ground, shown)
			stage:put(isle.Grass, ground, shown)
			stage:put(isle.Trunk, ground, shown * 1.25)
			-- The tree sways a little more than its island.
			stage:put(isle.Bloom, ground * turn(1.5 * math.sin(t * 1.3 + index), 0, 1.5 * math.sin(t * 1.1)), shown * 1.25 * Vector3.new(1.1, 1 + 0.02 * math.sin(t * 1.7 + index), 1.1))
			-- Its waterfall runs over the edge that looks at the fish.
			local wide = 2.6 * size * smooth(out, 0.35, 0.8)
			local edge, foot = place * CFrame.new(0, 0.95 * size, -4.4 * size), around(spot[1], spot[2] - 7.4 * size, level)
			stage:putRibbon(isle.Fall, edge * turn(0, 90, 0) * turn(90, 0, 0), foot * turn(0, 90, 0) * turn(0, 0, -90) * turn(90, 0, 0), wide, wide * 1.35, 2.6 * size, 0.7 * high)
			local foam = 0.55 * wide * (1 + 0.06 * math.sin(t * 5 + index))
			stage:put(isle.Foam, foot * turn(0, t * 40, 0), Vector3.new(foam, foam * (0.8 + 0.2 * math.sin(t * 6.1 + index)), foam))
		end
	end
	-- Its surface is a screw, so turning it looks like water that rushes up. Every part turns at its own speed.
	local function fountain(index: number, level: number, far: number, wide: number, high: number, t: number, around: number?)
		local angle = math.rad(around or index * 60 + 30)
		local time = t + index * 1.3
		local place = CFrame.new(math.cos(angle) * far, level, math.sin(angle) * far)
		local lean = turn(3 * math.sin(time * 1.9), 0, 3 * math.cos(time * 1.5))
		high = math.max(high, 0) * (1 + 0.05 * math.sin(time * 3.1) + 0.03 * math.sin(time * 5.3))
		local thin = wide * math.min(high * 3, 1)
		stage:put(spouts[index], place * lean * turn(0, time * 260, 0), Vector3.new(thin, wide * high, thin))
		stage:put(laces[index], place * lean * turn(0, time * 340, 0), Vector3.new(thin, wide * high, thin) * 1.02)
		local spill = thin * smooth(high, 0.25, 0.8)
		stage:put(tops[index], place * lean * CFrame.new(0, 11.5 * wide * high, 0) * turn(0, time * 150, 0), Vector3.new(spill, spill * (1 + 0.14 * math.sin(time * 6.5)), spill))
		local foam = thin * (1 + 0.07 * math.sin(time * 4))
		stage:put(foams[index], place * turn(0, time * -45, 0), Vector3.new(foam, foam * (1 + 0.2 * math.sin(time * 5.7)), foam))
		if high > 0.4 and not sprays[index] then
			sprays[index] = Vfx.start("SpoutSpray", tops[index].Part, { Scale = stage.unit * wide })
		elseif high < 0.35 and sprays[index] then
			sprays[index].stop()
			sprays[index] = nil
		end
	end
	return afterTheWorldBreaks(stage, Palette.Map.DeepWater:Lerp(INK, 0.55), Palette.WaterLight.CoralReef.Shade, {
		Length = 7.7,
		Hits = { { LAND, 1 }, { RISE, 1.2 }, { STILL, 0.4 } },
		Cues = {
			-- No sound at all until the drop lands.
			{ At = LAND, Run = function()
				stage:effect("ShowDrop", Vector3.new(0, LEVEL, 0), 1)
				Sfx.play("Place", 1.4, 0.7)
				Sfx.play("BoostTake", 0.8, 0.5)
			end },
			{ At = RUMBLE, Run = function()
				Sfx.play("Thunder", 0.8, 0.5)
				Sfx.play("RiseLong", 1.2, 1)
				Sfx.play("Creak", 0.7, 0.45)
				stage:shake(0.8, 4)
			end },
			{ At = RUMBLE + 0.5, Run = function()
				stage:shake(1, 0)
				Sfx.play("Splash", 0.7, 0.6)
			end },
			{ At = RISE, Run = function()
				stage:shake(2.4, 16)
				stage:effect("ShowTide", Vector3.new(0, LEVEL, 0), 1.6, AQUA)
				Sfx.play("Splash", 1.5, 0.5)
				Sfx.play("Surge", 1.2, 0.75)
				Sfx.play("BiteBoom", 1.5, 0.6)
			end },
			{ At = RISE + 0.6, Run = function()
				Sfx.play("Geyser", 1)
				petals = petals or Vfx.start("ShowPetals", stage:holder(), { Scale = stage.unit, Color = PINK:Lerp(PEARL, 0.35) })
				stage:shake(1.4, 0)
				stage:effect("ShowTide", Vector3.new(0, LEVEL, 0), 1.1, FOAM)
				Sfx.play("Splash", 1, 0.8)
			end },
			{ At = STILL, Run = function()
				Sfx.play("LuckDone", 1.2, 0.7)
				stage:effect("ShowInhale", Vector3.zero, 1.6)
			end },
			{ At = 7.35, Run = function()
				stage:shake(2, 16)
				stage:effect("ShowBurst", Vector3.zero, 2)
				Sfx.play("BiteBoom", 1.4, 0.8)
			end },
		},
		Update = function(t)
			local swell = smooth(t, RUMBLE, RISE, Style.Quad, Direction.In)
			local burst = smooth(t, RISE, RISE + 0.7, Style.Quint, Direction.Out)
			local rise = smooth(t, RISE - 0.1, STILL - 0.2, Style.Quint, Direction.Out)
			-- The sea is a mirror until the drop lands. Then it swells into a hill that trembles, which breaks and rolls away as two rings.
			local awake = smooth(t, LAND, RUMBLE + 0.6)
			local fallen = math.max(t - LAND, 0)
			local tremble = swell * (1 - burst)
			local runs = { smooth(t, RISE + 0.05, STILL + 0.4, Style.Quad, Direction.Out), smooth(t, RISE + 0.45, STILL + 0.9, Style.Quad, Direction.Out) }
			local function wave(from: number, angle: number): number
				local high = awake * rolling(from, angle, t)
				if t > LAND then
					high += 0.9 * math.exp(-1.1 * fallen) * roller(from, 11 * fallen, 3.5)
				end
				if tremble > 0 then
					high += tremble * (9.5 * math.exp(-(from / 11) ^ 2) + 0.5 * math.exp(-(from / 18) ^ 2) * (1 + math.sin(t * 34 - from * 0.9 + 2 * math.sin(angle * 3))))
				end
				for index, run in runs do
					if run > 0 and run < 1 then
						high += (7 - 2 * index) * math.sin(math.pi * run ^ 0.55) * roller(from, mix(8, 50, run), 5 + 3 * run)
					end
				end
				return high
			end
			world(t, LEVEL, wave, 0.55 + 0.45 * smooth(t, RISE, STILL), function(index)
				return smooth(t, RISE + 0.12 * index, RISE + 1.6 + 0.14 * index, Style.Back, Direction.Out)
			end)
			-- One drop
			stage:put(drop, CFrame.new(0, mix(17, LEVEL, smooth(t, 1.1, LAND, Style.Quad, Direction.In)), 0), if t > 0.9 and t < LAND then 0.5 else 0)
			for index, ripple in ripples do
				local age = math.clamp((t - LAND - (index - 1) * 0.22) / 2, 0, 1)
				local grown = if age > 0 and age < 1 then mix(0.1, 7, smooth(age, 0, 1, Style.Quad, Direction.Out)) else 0
				stage:put(ripple, CFrame.new(0, LEVEL + 0.7, 0), Vector3.new(grown, 0.5, grown))
				ripple.Part.Transparency = waveClear(age)
			end
			-- Two crowns, one after the other. They keep opening while they fall, and turn against each other.
			for index, crown in crowns do
				local late = 0.22 * (index - 1)
				local open = smooth(t, RISE + late, STILL - 0.3 + late, Style.Quint, Direction.Out)
				local high = smooth(t, RISE + late, RISE + 0.55 + late, Style.Back, Direction.Out) * (1 - smooth(t, RISE + 0.45 + late, STILL - 0.4 + late, Style.Sine))
				local across = mix(1.6, 4.6 - 1.2 * index, open) * (1 + 0.02 * math.sin(t * 7 + index))
				stage:put(crown, CFrame.new(0, LEVEL + 5.5 * tremble, 0) * turn(0, (if index == 1 then 26 else -34) * t, 0), Vector3.new(across, (4.2 - 0.9 * index) * high, across))
			end
			for index, tide in tides do
				local run = smooth(t, RISE + 0.1 * index, STILL + 0.4, Style.Quad, Direction.Out)
				local grown = mix(2, 9.5 - 2.2 * index, run)
				stage:put(tide, CFrame.new(0, LEVEL, 0) * turn(0, 30 * index + t * 10, 0), Vector3.new(grown, 1.7 * math.sin(math.pi * run) * (1.3 - 0.3 * index), grown))
			end
			for index = 1, #spouts do
				local start = RISE + 0.45 + index * 0.13
				fountain(index, LEVEL, 15, 0.9, 1.1 * smooth(t, start, start + 0.5, Style.Back, Direction.Out) * (1 - smooth(t, STILL - 0.5, STILL + 0.3, Style.Quad, Direction.In)), t)
			end
			stage:fish(CFrame.new(0, mix(-24, 1.5, rise), 0) * turn(-24 * (1 - rise), 30 - 90 * (1 - rise) * stage.calm, 0), if t > RUMBLE then 1.5 else 0, 0.5 * rise + smooth(t, STILL + 0.2, 7.4, Style.Quad, Direction.In))
			-- Slow and still, then thrown back by the wave.
			local calm = smooth(t, 0, RUMBLE)
			local thrown = smooth(t, RISE - 0.05, RISE + 0.9, Style.Quint, Direction.Out)
			stage:look(
				mix(-14, 0, calm) + 32 * smooth(t, RISE, 7.4) * stage.calm,
				mix(0.1, 0.2, calm) + 0.12 * thrown,
				mix(17, 11, calm) + 9 * thrown - 7 * smooth(t, STILL - 0.4, 7.3),
				Vector3.new(0, mix(-3, -5, calm) + 5 * thrown, 0),
				1.3
			)
		end,
		After = function(t)
			local LOW = -8
			world(8 + t, LOW, function(from, angle)
				return rolling(from, angle, 8 + t)
			end, 1, function()
				return 1
			end)
			for index, ripple in ripples do
				local age = (t * 0.22 + index / 5) % 1
				local grown = mix(0.6, 6, age)
				stage:put(ripple, CFrame.new(0, LOW + 0.7, 0), Vector3.new(grown, 0.5, grown))
				ripple.Part.Transparency = waveClear(age)
			end
			-- In a half circle behind it, so none of them comes between it and the camera.
			local ahead = stage:behind(1).Position
			local middle = math.deg(math.atan2(ahead.Z, ahead.X))
			for index = 1, #spouts do
				local high = smooth(t, 0.3 + index * 0.1, 1 + index * 0.1, Style.Back, Direction.Out) * (0.8 + 0.06 * math.sin(t * 2 + index)) * (1 - gone(t))
				fountain(index, LOW, 20, 0.8, high * 1.2, t, middle + (index - 3.5) * 30)
			end
			stage:put(halo, stage:behind(17) * turn(-90, 0, 0) * turn(0, t * 20, 0), 2.4)
		end,
	})
end

-- "A solar eclipse begins, chains rise from the depths, and the creature reels the player in."
function SHOWS.LastCast(stage: any): Show
	local RED = Palette.Rarity.Mythic
	stage.glow = RED
	local sun, shadow = stage:piece("Globe", BUTTER, true), stage:piece("Globe", Color3.new(), true)
	local coronas = { stage:piece("Corona", RED, true), stage:piece("Corona", BUTTER, true) }
	local chains = {}
	for index = 1, 4 do
		chains[index] = stage:pieceList(13, "ChainLink", GOLD)
	end
	local hook, line = stage:piece("BigHook", RED, true), stage:pieceList(14, "ChainLink", GOLD)
	local player = stage:playerCopy()
	local COVER, CHAIN, HOOKED = 1.7, 2.2, 4.1
	local PULLS, EAT = { 4.6, 5.4, 6.2 }, 7.1

	local function eclipse(facing: CFrame, size: number, covered: number, t: number)
		stage:put(sun, facing, size * 0.98 * (1 - 0.06 * covered))
		stage:put(shadow, facing * CFrame.new(mix(12, 0, covered) * size, mix(4, 0, covered) * size, -4 * size), size)
		sun.Part.Color = BUTTER:Lerp(RED, 0.7 * covered)
		for index, corona in coronas do
			-- Two rings of flames turn against each other.
			local grown = size * (if index == 1 then 1.7 else 1.35) * smooth(covered, 0.9, 1, Style.Back, Direction.Out) * (1 + 0.04 * math.sin(t * 5 + index * 2))
			stage:put(corona, facing * CFrame.new(0, 0, -0.5 * index) * turn(90, 0, 0) * turn(0, t * (if index == 1 then 8 else -13), 0), Vector3.new(grown, 1, grown))
		end
	end
	local function chain(list: { Piece }, from: Vector3, to: Vector3, shown: number, t: number)
		local facing = CFrame.lookAt(from, to).Rotation * turn(90, 0, 0)
		local size = (to - from).Magnitude / #list / 3.4
		for index, link in list do
			local spot = (index - 0.5) / #list
			local sag = math.sin(math.pi * spot) * 0.8 * math.sin(t * 2.2 + from.X)
			stage:put(link, CFrame.new(from:Lerp(to, spot) + Vector3.new(sag, 0, 0)) * facing * turn(0, index % 2 * 90, 0), if spot < shown then size else 0)
		end
	end
	-- Four big ones around the fish, from far below to far above.
	local function allChains(shown: (number) -> number, t: number)
		for index, list in chains do
			local side = if index % 2 == 0 then 1 else -1
			local front = if index > 2 then 1 else -1
			chain(list, Vector3.new(side * 11, -26, front * 9), Vector3.new(side * 15, 24, front * 12 + 6), shown(index), t)
		end
	end
	-- How far the player was pulled, from 0 to 1.
	local function pulled(t: number): number
		local far = 0
		for _, at in PULLS do
			far += 0.24 * smooth(t, at, at + 0.45, Style.Quint, Direction.Out)
		end
		return far + 0.28 * smooth(t, EAT - 0.35, EAT + 0.2, Style.Quad, Direction.In)
	end
	local function pull(index: number)
		return function()
			stage:shake(1.2 + 0.5 * index, 6 + 3 * index)
			Sfx.play("Reel", 1.2, 0.7 + 0.15 * index)
			Sfx.play("DieBoom", 1.6, 0.5)
			Sfx.play("AnchorDrop", 1.2, 1.1)
			Sfx.play("Clunk", 0.9, 0.9 - 0.1 * index)
		end
	end
	return afterTheWorldBreaks(stage, Palette.Water.TheVoid:Lerp(INK, 0.55), Palette.WaterLight.VolcanicTrench.Shade, {
		Length = 7.5,
		Hits = { { COVER, 0.6 }, { HOOKED, 0.9 }, { PULLS[3], 0.4 }, { EAT, 1.1 } },
		Cues = {
			{ At = 0.1, Run = function()
				Sfx.play("SceneStart", 1.3, 0.5)
			end },
			{ At = COVER, Run = function()
				stage:shake(1.5, 10)
				stage:effect("ShowEmbers", Vector3.new(0, 4, 10), 3)
				Sfx.play("Thunder", 1.1, 0.6)
			end },
			{ At = CHAIN, Run = function()
				Sfx.play("AnchorDrop", 2, 0.7)
				stage:shake(0.8, 0)
			end },
			{ At = CHAIN + 0.6, Run = function()
				Sfx.play("AnchorDrop", 2, 0.55)
				stage:shake(0.9, 0)
			end },
			{ At = HOOKED, Run = function()
				stage:shake(1.2, 10)
				Sfx.play("Bite", 1.3, 0.8)
				Sfx.play("Clunk", 1.3, 0.6)
				stage:caption("It caught you.")
			end },
			{ At = PULLS[1], Run = pull(1) },
			{ At = PULLS[2], Run = pull(2) },
			{ At = PULLS[3], Run = pull(3) },
			{ At = EAT - 0.4, Run = function()
				Sfx.play("Roar", 1.5, 0.55)
				Sfx.play("Lunge", 1.5, 0.6)
				stage:caption(nil)
			end },
			{ At = EAT, Run = function()
				stage:shake(3, 22)
				stage:effect("ShowRoar", Vector3.new(0, 0, -6), 2.4, RED, turn(-90, 0, 0))
				Sfx.play("BiteBoom", 1.6, 0.6)
				Sfx.play("Crunch", 1.1, 0.5)
				Sfx.play("Blast", 1, 0.7)
			end },
		},
		Update = function(t)
			eclipse(CFrame.new(0, 9, 45), 3.2, smooth(t, 0.1, COVER), t)
			allChains(function(index)
				return smooth(t, CHAIN + 0.18 * index, CHAIN + 0.9 + 0.18 * index, Style.Quad, Direction.Out)
			end, t)
			-- It comes up in front of the black sun, far away. Then it's you who comes closer.
			local appear = smooth(t, CHAIN + 0.7, HOOKED, Style.Quint, Direction.Out)
			local eat = smooth(t, EAT - 0.35, EAT + 0.3, Style.Quad, Direction.In)
			stage:fish(CFrame.new(0, mix(-26, 1 + 0.5 * math.sin(t * 1.4), appear), 0) * turn(-14 * eat, 6 * math.sin(t), 0), 1 + 0.1 * eat, 0.55 * appear * (0.75 + 0.25 * math.sin(t * 6)) + 0.45 * smooth(t, EAT, 7.5))

			local far = pulled(t)
			local spot = Vector3.new(0, mix(-2.5, 0, far), mix(-44, -7, far))
			-- The hook swings in from above and catches the player.
			local swing = 1 - smooth(t, HOOKED - 0.7, HOOKED, Style.Quad, Direction.In)
			local shown = if t > HOOKED - 0.7 then 1 else 0
			local eye = spot + Vector3.new(9 * swing, 16 * swing + 3.2, 0.6)
			stage:put(hook, CFrame.new(eye) * turn(0, 90, 25 * swing), 0.3 * shown)
			chain(line, eye, Vector3.new(0, 2, -4), shown, t)
			local yank = 0
			for _, at in PULLS do
				yank += kick(t, at, 4)
			end
			if player then
				player.put(CFrame.new(spot) * turn(-35 * yank - 60 * eat, 180 + 12 * math.sin(t * 9) * (0.3 + yank), 14 * math.sin(t * 7) * smooth(t, HOOKED, HOOKED + 0.2)))
			end

			-- The camera follows right behind the player.
			local early = smooth(t, HOOKED - 1.3, HOOKED - 0.4)
			local from = spot + Vector3.new(mix(26 * stage.calm, 4.5, smooth(t, 0, HOOKED - 0.4)), mix(3, 2.4, early), mix(-16, -14, early) + 8 * eat)
			local aim = Vector3.new(0, mix(4, 1, early), 0)
			stage.cutscene:_cutCamera(CFrame.lookAt(stage.center + from * stage.unit, stage.center + aim * stage.unit))
			stage:zoom(mix(58, 46, smooth(t, 0, 3)) + 16 * math.min(yank, 1) * stage.calm + 14 * eat)
		end,
		After = function(t)
			if player then
				player.remove()
			end
			eclipse(stage:behind(34) + Vector3.new(0, 3, 0), 2.1, 1, t)
			local left = gone(t)
			allChains(function(index)
				return 1 - smooth(left, 0.12 * (index - 1), 0.64 + 0.12 * (index - 1))
			end, t)
		end,
	})
end

---------------------------------------------------------------------------

-- Plays the show of a creature or its rarity, and returns when the screen is white again. shape is the dark fish, a new model.
-- Returns what has to run every frame while the catch shows, or nil when this rarity has no show.
function CatchShow.play(
	cutscene: any,
	fishId: string,
	rarity: string,
	shape: Model,
	glow: Color3,
	fullSize: number, -- studs, the longest side of the real catch
	pace: number, -- times as fast as normal
	onCaption: (string?) -> (),
	isSkipped: () -> boolean
): ((number) -> ())?
	local make = SHOWS[fishId] or SHOWS[rarity]
	if not make then
		shape:Destroy()
		return nil
	end
	cutscene:hideHook()

	local stage = newStage(cutscene, shape, glow)
	stage.onCaption = onCaption
	local made, show = pcall(make, stage)
	if not made then
		warn(`No catch animation for {fishId}: {show}`) -- the catch still shows
		stage:hideAll()
		shape:Destroy()
		return nil
	end
	local time, cue = 0, 1
	local speed = settings.Speed * pace
	local whiteTime = settings.WhiteTime * speed
	local whiteFrom = show.Length - whiteTime
	shape.Parent = cutscene.folder

	-- It keeps moving until the screen is fully white, so it never stands still.
	cutscene.onStep = function(dt: number)
		local pace = speedAt(show.Hits, time)
		time += math.min(dt, settings.LongestFrame) * speed * pace
		Vfx.setPace(math.min(pace, 1)) -- thrown bits slow down with it
		if time > settings.SkipAfter and isSkipped() then
			whiteFrom = math.min(whiteFrom, time)
		end
		while show.Cues[cue] and time >= show.Cues[cue].At do
			cue += 1
			show.Cues[cue - 1].Run()
		end
		show.Update(time)
		local clearing = 1 - smooth(time, 0, settings.ClearTime, Style.Quad, Direction.Out)
		cutscene.onFlash(math.max(clearing, smooth(time, whiteFrom, whiteFrom + whiteTime)))
	end
	while time < whiteFrom + whiteTime do
		RunService.PreRender:Wait()
	end

	-- White now, for the cut to the real fish.
	cutscene.onStep = nil
	onCaption(nil)
	shape:Destroy()
	stage:hideAll()
	if show.Leave and not stage.sky then
		show.Leave()
	end
	task.wait(settings.HoldTime)

	stage.unit = fullSize / FISH_UNITS
	local after = 0
	return function(dt: number)
		after += dt
		if show.After then
			show.After(after)
		end
	end
end

return CatchShow

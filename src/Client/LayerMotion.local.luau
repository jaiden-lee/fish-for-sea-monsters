--!strict
-- Moves the living parts of the underwater layers: plants, fish schools, jellyfish, glowing things and light rays.
-- It's only for looks and only on this player's screen. A layer rests unless the camera is in it or right next to it.
-- Parts are found by their Layer tags, which studio_finish_layers.luau in the build-map skill puts on them.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local GameConfig = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("GameConfig"))
local Power = require(script.Parent:WaitForChild("Power"))
local config = GameConfig.LayerMotion
local layers = Workspace:WaitForChild("Map"):WaitForChild("FishingLayers", math.huge) :: Model

local TAGS = { "LayerSway", "LayerHang", "LayerFloat", "LayerSpin", "LayerPulse", "LayerRay", "LayerFish", "GiantLid" }

type Item = { part: BasePart, home: CFrame, color: Color3 }
-- Parts that move as one, such as a jellyfish and its glow.
type Group = { tag: string, items: { Item }, low: Vector3, high: Vector3, offset: number, scale: number }

local known: { [BasePart]: { tag: string, item: Item, layer: Instance, offset: number } } = {}
local groups: { [Instance]: { Group } } = {} -- by layer
local dirty = true

local function wave(time: number, length: number, offset: number): number
	return math.sin((time / length + offset) * 2 * math.pi)
end

-- Each returns how far a group moved, as a CFrame around the world's middle.
local function turnAround(point: Vector3, turn: CFrame): CFrame
	return CFrame.new(point) * turn * CFrame.new(-point)
end

local function sway(group: Group, time: number, holdY: number): CFrame
	local settings = config.Sway
	local middle, size = (group.low + group.high) / 2, group.high - group.low
	local most = math.min(math.rad(settings.Angle), settings.Reach * group.scale / math.max(size.Y, 1)) -- tall plants lean less
	local side = wave(time, settings.Time * group.scale ^ 0.5, group.offset)
	local front = wave(time, settings.Time * 1.6 * group.scale ^ 0.5, group.offset * 3)
	return turnAround(Vector3.new(middle.X, holdY, middle.Z), CFrame.Angles(front * most * 0.4, 0, side * most))
end

local moves: { [string]: (Group, number) -> CFrame } = {
	LayerSway = function(group, time)
		return sway(group, time, group.low.Y)
	end,
	LayerHang = function(group, time)
		return sway(group, time, group.high.Y)
	end,
	LayerFloat = function(group, time)
		local settings = config.Float
		return CFrame.new(
			wave(time, settings.Time * 1.7, group.offset * 5) * settings.Side * group.scale,
			wave(time, settings.Time, group.offset) * settings.Rise * group.scale,
			0
		)
	end,
	LayerSpin = function(group, time)
		local tilt = CFrame.Angles(math.rad(14), 0, 0) * CFrame.Angles(0, 0, math.rad(16)) -- how the planet's ring lies in the_void.py
		return turnAround((group.low + group.high) / 2, tilt * CFrame.Angles(0, time / config.SpinTime * 2 * math.pi, 0) * tilt:Inverse())
	end,
	LayerRay = function(group, time)
		return CFrame.new(wave(time, config.Ray.Time, group.offset) * config.Ray.Side * group.scale, 0, 0)
	end,
	-- A school swims in a long loop and turns with it.
	LayerFish = function(group, time)
		local settings = config.Fish
		local angle = (time / settings.LapTime + group.offset) * 2 * math.pi
		local at = Vector3.new(math.cos(angle) * settings.Long, wave(time, 5, group.offset) * settings.Rise, math.sin(angle) * settings.Wide) * group.scale
		local ahead = Vector3.new(-math.sin(angle) * settings.Long, 0, math.cos(angle) * settings.Wide)
		-- Schools with an odd number look to +X, the others to -X.
		local number = group.items[1].part:GetAttribute("Together")
		local looks = if type(number) == "number" and number % 2 == 0 then math.pi else 0
		local middle = (group.low + group.high) / 2
		return turnAround(middle, CFrame.new(at) * CFrame.Angles(0, math.atan2(-ahead.Z, ahead.X) + looks, 0))
	end,
	-- The giant in the last layer blinks slowly.
	GiantLid = function(_, time)
		local settings = config.Blink
		local since = time % settings.Every / settings.Time
		local closed = if since < 1 then math.sin(since * math.pi) ^ 0.6 else 0
		return CFrame.new(settings.Move * closed)
	end,
}

local function add(tag: string, part: Instance)
	if not part:IsA("BasePart") or not part:IsDescendantOf(layers) then
		return
	end
	known[part] = {
		tag = tag,
		item = { part = part, home = part.CFrame, color = part.Color },
		layer = part.Parent :: Instance,
		offset = math.random(),
	}
	dirty = true
end

for _, tag in TAGS do
	CollectionService:GetInstanceAddedSignal(tag):Connect(function(part)
		add(tag, part)
	end)
	CollectionService:GetInstanceRemovedSignal(tag):Connect(function(part)
		known[part :: BasePart] = nil
		dirty = true
	end)
	for _, part in CollectionService:GetTagged(tag) do
		add(tag, part)
	end
end

local function regroup()
	dirty = false
	table.clear(groups)
	local byKey: { [string]: Group } = {}
	for part, info in known do
		local together = part:GetAttribute("Together")
		local key = if together ~= nil then `{info.layer.Name} {info.tag} {together}` else nil
		local group = if key then byKey[key] else nil
		local half = part.ExtentsSize / 2
		local low, high = info.item.home.Position - half, info.item.home.Position + half
		if group then
			table.insert(group.items, info.item)
			group.low, group.high = group.low:Min(low), group.high:Max(high)
			continue
		end
		local new: Group = {
			tag = info.tag,
			items = { info.item },
			low = low,
			high = high,
			offset = info.offset,
			scale = info.layer:GetAttribute("Scale") :: number? or 1,
		}
		if key then
			byKey[key] = new
		end
		groups[info.layer] = groups[info.layer] or {}
		table.insert(groups[info.layer], new)
	end
end

local parts: { BasePart } = {}
local frames: { CFrame } = {}
local odd = false
RunService.PreRender:Connect(function()
	odd = not odd
	if odd and Power.isLight() then -- it's all slow, so a phone moves it every second frame
		return
	end
	local camera = Workspace.CurrentCamera
	local eye = if camera then camera.CFrame.Position else Vector3.zero
	table.clear(parts)
	table.clear(frames)
	local time = os.clock()
	for _, layer in layers:GetChildren() do
		local top, height = layer:GetAttribute("Top") :: number?, layer:GetAttribute("Height") :: number?
		if not top or not height or eye.Y > top + config.Near or eye.Y < top - height - config.Near then
			continue
		end
		if dirty then
			regroup()
		end
		for _, group in groups[layer] or {} do
			if group.tag == "LayerPulse" then
				local dim = (0.5 + 0.5 * wave(time, config.Pulse.Time, group.offset)) * config.Pulse.Dim
				for _, item in group.items do
					item.part.Color = item.color:Lerp(Color3.new(), dim)
				end
				continue
			end
			local moved = moves[group.tag](group, time)
			for _, item in group.items do
				table.insert(parts, item.part)
				table.insert(frames, moved * item.home)
			end
		end
	end
	if #parts > 0 then
		Workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
	end
end)

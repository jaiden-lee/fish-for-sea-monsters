--!strict
-- One fish in a pond, drawn on this player's own screen.
-- It rides high in the water so most of it shows, and swims in a circle around its own spot.
-- Movement follows the server's clock, so everyone sees roughly the same thing.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CoinText = require(Shared:WaitForChild("CoinText"))
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local Palette = require(Shared:WaitForChild("Palette"))
local FishModel = require(Shared:WaitForChild("FishModel"))
local FishTraits = require(Shared:WaitForChild("FishTraits"))
local Sight = require(script.Parent:WaitForChild("Sight"))
local Vfx = require(script.Parent:WaitForChild("Vfx"))

local settings = GameConfig.Pond

local PondFish = {}
PondFish.__index = PondFish

-- Fills in a copy of the FishLabel template.
function PondFish.setLabel(label: any, fish: Instance)
	local fishId, size, mutation, weather = FishTraits.of(fish)
	label.Title.RichText = true
	label.Title.Text = FishTraits.richName(fishId, mutation, weather)
	label.Subtitle.Text = FishTraits.details(fishId, size)
	label.Subtitle.TextColor3 = GameConfig.RarityColors[GameConfig.Fish[fishId].Rarity]
	CoinText.setRow(label.Money, `{CoinText.format(FishTraits.incomeOf(fish))}/s`)
end

-- The middle of the circle a fish swims, in the pond's frame. Big fish near the fence move toward the middle, so they stay inside.
local function circleMiddle(fish: Instance, pondSize: Vector3, radius: number, length: number): Vector3
	local spot = Vector3.new(fish:GetAttribute("X") :: number, 0, fish:GetAttribute("Z") :: number)
	local reach = math.sqrt(radius ^ 2 + (length / 2) ^ 2) -- how far its nose and tail get from the middle
	local farthest = math.max(pondSize.X / 2 - settings.SwimMargin - reach, 0)
	return if spot.Magnitude > farthest then spot.Unit * farthest else spot
end

function PondFish.new(fish: Instance, pond: Instance, seed: number, labelTemplate: BillboardGui, parent: Instance)
	local fishId, fishSize, mutation, weather = FishTraits.of(fish)
	local look = GameConfig.Fish[fishId].Pond

	local model = FishModel.make(fishId, mutation, FishModel.pondScale(fishId, fishSize), weather) :: Model
	local pivot = model:GetPivot()
	local parts: { { Part: BasePart, Offset: CFrame } } = {}
	for _, part in model:GetDescendants() do
		if part:IsA("BasePart") then
			table.insert(parts, { Part = part, Offset = pivot:ToObjectSpace(part.CFrame) })
			part.Anchored = true
			part.CanCollide = false
			part.CanQuery = false
			part.CanTouch = false
		end
	end
	local size = model:GetExtentsSize()
	local length = math.max(size.X, size.Z)
	local radius = math.max(settings.SwimRadius, length * settings.SwimRadiusPerLength)
	local middle = circleMiddle(fish, pond:GetAttribute("Size") :: Vector3, radius, length)
	model.Parent = parent

	local ripple = Instance.new("Part")
	ripple.Name = "Ripple"
	ripple.Shape = Enum.PartType.Cylinder
	ripple.Size = Vector3.new(0.1, size.Z + 1, size.Z + 1)
	ripple.Color = Palette.World.Foam
	ripple.Material = Enum.Material.SmoothPlastic
	ripple.Transparency = 0.6
	ripple.Anchored = true
	ripple.CanCollide = false
	ripple.CanQuery = false
	ripple.CanTouch = false
	ripple.CastShadow = false
	ripple.Parent = parent

	local label = labelTemplate:Clone() :: any
	PondFish.setLabel(label, fish)
	-- The ripple is a cylinder on its side, so its X axis points up.
	local cloud = if GameConfig.WeatherMutations[weather] then length * GameConfig.FishAuras.LabelRise else 0
	label.StudsOffsetWorldSpace = Vector3.new(size.Y * (1 - look.Sink) + 2.5 + cloud, 0, 0)
	label.Adornee = ripple
	label.Enabled = true
	label.Parent = ripple

	return setmetatable({
		model = model,
		parts = parts,
		reach = radius + length / 2, -- studs around home that it can be in
		movedAt = os.clock() - math.random(), -- so they don't all move on the same frames
		ripple = ripple,
		home = (pond:GetAttribute("Frame") :: CFrame) * CFrame.new(middle), -- at the water surface
		radius = radius,
		height = size.Y * (0.5 - look.Sink), -- from the surface to the middle of the fish
		seed = seed,
		placedAt = os.clock(),
		splash = size.Z / GameConfig.Vfx.PondFishStuds,
		inAir = true, -- it falls in when it's placed
	}, PondFish)
end

export type PondFish = typeof(PondFish.new(...))

-- Adds where its parts go to two lists, so all fish can move together. Fish that are far away or out of view move less often.
function PondFish.step(self: PondFish, clock: number, moved: { BasePart }, frames: { CFrame })
	if not self.inAir and clock - self.movedAt < Sight.every(self.home.Position, self.reach) then
		return
	end
	self.movedAt = clock
	local now = Workspace:GetServerTimeNow() % 100000 + self.seed * 2.3
	local lift = math.sin(now * 2) * settings.BobHeight
	local drop = 1 - math.min((os.clock() - self.placedAt) / settings.DropTime, 1)
	local inAir = drop > 0

	local angle = now * settings.SwimSpeed / self.radius
	local offset = Vector3.new(math.cos(angle), 0, math.sin(angle)) * self.radius
	-- Fish models face -Z. Look along the circle, with a little wiggle that is slower for big ones.
	local wiggle = math.sin(now * 9 * settings.SwimRadius / self.radius) * 0.12
	local turn = CFrame.Angles(0, math.pi - angle + wiggle, 0)

	lift += drop * settings.DropHeight

	local spot = self.home * CFrame.new(offset)
	local place = spot * CFrame.new(0, self.height + lift, 0) * turn
	for _, item in self.parts do
		table.insert(moved, item.Part)
		table.insert(frames, place * item.Offset)
	end
	table.insert(moved, self.ripple)
	table.insert(frames, spot * CFrame.Angles(0, 0, math.pi / 2))

	-- A splash when it lands in the water.
	if inAir ~= self.inAir then
		self.inAir = inAir
		Vfx.play("PondSplash", spot.Position, { Scale = self.splash })
	end
end

function PondFish.destroy(self: PondFish)
	self.model:Destroy()
	self.ripple:Destroy()
end

return PondFish

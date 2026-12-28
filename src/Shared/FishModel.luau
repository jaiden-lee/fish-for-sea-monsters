--!strict
-- Makes the model of a fish, with its mutation. Every mutation works on every fish,
-- because it only recolors the parts and never needs its own model or texture.
--
-- Textured models: put the texture in a SurfaceAppearance, not in TextureID. A tint only
-- multiplies, so a mutation swaps it for a grey copy from ReplicatedStorage.FishSkins first.
-- Then the whole fish gets the color, and the drawn studs and dark eyes stay. Without a
-- grey copy it tints the normal texture. A TextureID can't be tinted, so it's removed and
-- that part gets one flat color.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local GameConfig = require(script.Parent.GameConfig)
local Palette = require(script.Parent.Palette)
local FishTraits = require(script.Parent.FishTraits)

local fishModels = ReplicatedStorage:WaitForChild("FishModels")
local greySkins = ReplicatedStorage:WaitForChild("FishSkins") -- one SurfaceAppearance for each fish, with its name

-- These parts keep their own look, so the face stays easy to read.
local FACE_PARTS = { Eye = true, Pupil = true, Mouth = true, MouthIn = true, Tooth = true }

local FishModel = {}

FishModel.RAINBOW_TAG = "RainbowFish" -- RainbowFish in src/Client moves the colors of these
FishModel.AURA_TAG = "AuraFish" -- FishAuras in src/Client puts effects around these

local function setColor(part: BasePart, color: Color3)
	part.Color = color
	local surface = part:FindFirstChildOfClass("SurfaceAppearance")
	if surface then
		surface.Color = color
	end
end

-- Everything that has to change to give the fish another color: its textures, and the parts without one.
function FishModel.colorTargets(model: Instance): { any }
	local targets = {}
	for _, part in model:GetDescendants() do
		if part:IsA("BasePart") and not FACE_PARTS[part.Name] then
			table.insert(targets, part:FindFirstChildOfClass("SurfaceAppearance") or part)
		end
	end
	return targets
end

-- The color of a Rainbow fish. Every whole number is once through all colors.
function FishModel.rainbowColor(shift: number): Color3
	return Color3.fromHSV(shift % 1, GameConfig.Rainbow.Saturation, 1)
end

local function mutate(model: Model, mutation: string, grey: Instance?)
	local look = GameConfig.Mutations[mutation]
	if not look then
		return
	end
	local hue, saturation, brightness = Palette.Mutation[mutation]:ToHSV()
	for _, part in model:GetDescendants() do
		if part:IsA("BasePart") and not FACE_PARTS[part.Name] then
			-- Dark parts stay darker than light ones, so the fish keeps its pattern.
			local _, _, light = part.Color:ToHSV()
			local surface = part:FindFirstChildOfClass("SurfaceAppearance")
			if surface and grey then
				surface:Destroy()
				grey:Clone().Parent = part
				light = 1 -- the pattern is in the picture
			elseif part:IsA("MeshPart") and not surface then
				part.TextureID = ""
			end
			setColor(part, Color3.fromHSV(hue, saturation, brightness * (0.55 + 0.45 * light)))
			part.Material = look.Material
			part.Reflectance = look.Reflectance
			part.Transparency = math.max(part.Transparency, look.Transparency)
		end
	end
	if mutation == "Rainbow" then
		CollectionService:AddTag(model, FishModel.RAINBOW_TAG)
	end
end

-- Returns nil when the fish has no model. scale is compared to the model as it was made.
-- weather is its weather mutation. It never changes the colors, so it goes with every other mutation.
function FishModel.make(fishId: string, mutation: string, scale: number, weather: string?): Model?
	local template = fishModels:FindFirstChild(fishId)
	if not template then
		return nil
	end
	local model = (template :: Model):Clone()
	model:ScaleTo(model:GetScale() * scale)
	mutate(model, mutation, greySkins:FindFirstChild(fishId))
	local look = GameConfig.Mutations[mutation]
	if (weather and GameConfig.WeatherMutations[weather]) or (look and look.Twinkle) then
		model:SetAttribute("Mutation", mutation)
		model:SetAttribute("Weather", weather)
		CollectionService:AddTag(model, FishModel.AURA_TAG)
	end
	return model
end

-- Turns a model into a flat dark shape, so players can guess what it is.
function FishModel.darken(model: Model)
	for _, part in model:GetDescendants() do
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
end

local function longestSide(size: Vector3): number
	return math.max(size.X, size.Y, size.Z)
end

-- How many studs long a fish of this size is in a pond.
function FishModel.pondLength(fishId: string, size: number): number
	local fish, settings = GameConfig.Fish[fishId], GameConfig.PondSize
	local length = fish.Pond.Longest or settings.ByRarity[fish.Rarity] * settings.RegionGrowth ^ ((fish.Region or 1) - 1)
	return math.min(length * FishTraits.modelScale(size), settings.Max)
end

-- The same, compared to the model as it was made.
function FishModel.pondScale(fishId: string, size: number): number
	local template = fishModels:WaitForChild(fishId) :: Model
	return FishModel.pondLength(fishId, size) / longestSide(template:GetExtentsSize())
end

-- How many studs long it is in a player's hand. Big fish are bigger there too, but not as much.
function FishModel.heldLength(fishId: string, size: number): number
	local settings = GameConfig.Backpack
	return settings.HeldSize * (FishModel.pondLength(fishId, size) / settings.HeldFrom) ^ settings.HeldGrowth
end

return FishModel
